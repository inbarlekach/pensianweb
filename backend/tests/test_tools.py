"""The "what if" calculation and the ready message to the fund (category 17)."""
import re

import pytest
from fastapi.testclient import TestClient

from app import main
from app.auth import AuthService
from app.tools import ToolError, what_if

from .helpers import ASSUMPTIONS, IDO, analyze, fund, profile, snapshot

TOOLS = pytest.mark.cat("17 כלים: מה אם והודעה לקרן")
CRIT = pytest.mark.critical


def closed_form(p, dep_fee, acc_fee, annual):
    """Expected balance, computed without the engine (geometric series, no salary growth)."""
    n = (p["planned_retirement_age"] - p["age"]) * 12
    g = (1 + annual) ** (1 / 12) * (1 - acc_fee / 1200)
    d = p["gross_monthly_salary"] * 0.185 * (1 - dep_fee / 100)
    return p["accumulated_balance"] * g ** n + d * g * (g ** n - 1) / (g - 1)


@TOOLS
@CRIT
@pytest.mark.parametrize("dep,acc", [(1.0, 0.10), (0, 0), (2.0, 0.30), (3.5, 0.45)])
def test_what_if_matches_an_independent_formula(dep, acc):
    """מה אם ← הצבירה בכל תרחיש תואמת נוסחה סגורה שחושבה בנפרד מהמנוע"""
    r = what_if(profile(), dep, acc, ASSUMPTIONS)
    for s, annual in zip(r["scenarios"], (0.02, 0.035, 0.05)):
        now, then = closed_form(IDO, 2.0, 0.30, annual), closed_form(IDO, dep, acc, annual)
        assert s["what_if_final"] == pytest.approx(then, abs=1)
        assert s["gap"] == pytest.approx(then - now, abs=1)


@TOOLS
@CRIT
def test_what_if_agrees_with_the_report():
    """מה אם עם תנאי הקרן הזולה ← אותם מספרים כמו בדוח"""
    c = {k: v["value"] for k, v in analyze()["calcs"].items()}
    r = what_if(profile(), c["alt1_dep"], c["alt1_acc"], ASSUMPTIONS)
    assert r["first_year_saving"] == c["alt1_y1"]
    assert {s["scenario"]: s["gap"] for s in r["scenarios"]} == {
        k: c[f"alt1_gap_{k}"] for k in ("conservative", "central", "optimistic")}


@TOOLS
def test_same_fees_give_no_gap_and_higher_fees_give_a_loss():
    """מה אם ← אותם תנאים: הפרש אפס. תנאים יקרים יותר: הפרש שלילי"""
    assert all(s["gap"] == 0 for s in what_if(profile(), 2.0, 0.30, ASSUMPTIONS)["scenarios"])
    worse = what_if(profile(), 4.0, 0.40, ASSUMPTIONS)
    assert worse["first_year_saving"] < 0 and all(s["gap"] < 0 for s in worse["scenarios"])


@TOOLS
@pytest.mark.parametrize("dep,acc,field", [
    (None, 0.1, "deposit_fee_pct"), ("1", 0.1, "deposit_fee_pct"), (True, 0.1, "deposit_fee_pct"),
    (-1, 0.1, "deposit_fee_pct"), (6.1, 0.1, "deposit_fee_pct"), (float("nan"), 0.1, "deposit_fee_pct"),
    (1, None, "accumulation_fee_pct"), (1, 0.51, "accumulation_fee_pct")])
def test_what_if_rejects_bad_fees_and_names_the_field(dep, acc, field):
    """מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה"""
    with pytest.raises(ToolError) as e:
        what_if(profile(), dep, acc, ASSUMPTIONS)
    assert e.value.field == field


@TOOLS
def test_what_if_endpoint(tmp_path, monkeypatch):
    """הנתיב ← תוצאה למחובר, ו-400 עם שם השדה או הודעה כללית כשהקלט שגוי"""
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(main, "auth", AuthService())
    client = TestClient(main.app)
    client.post("/api/auth/register", json={"username": "tester", "password": "x9-long-enough"})
    ok = client.post("/api/what-if", json={"profile": IDO, "deposit_fee_pct": 1, "accumulation_fee_pct": 0.1})
    assert ok.status_code == 200 and ok.json()["status"] == "ok"
    bad = client.post("/api/what-if", json={"profile": IDO, "deposit_fee_pct": 9, "accumulation_fee_pct": 0.1})
    assert bad.status_code == 400 and bad.json()["field"] == "deposit_fee_pct"
    for broken in (None, "x", {}, {**IDO, "planned_retirement_age": 50, "age": 60}):
        r = client.post("/api/what-if", json={"profile": broken, "deposit_fee_pct": 1, "accumulation_fee_pct": 0.1})
        assert r.status_code == 400 and r.json()["error"]


@TOOLS
@CRIT
def test_message_quotes_only_backed_numbers():
    """הודעה לקרן ← כל אחוז בה הוא דמי הניהול של המשתמש או הממוצע שפורסם, בלי סכומי הערכה"""
    r = analyze()
    body, c = r["fund_message"]["body"], r["calcs"]
    found = sorted(float(x) for x in re.findall(r"(\d+\.\d+)%", body))
    assert found == sorted(c[k]["value"] for k in ("cur_acc", "cur_dep", "median_acc", "median_dep"))
    assert "₪" not in body and "09/2026" in body


@TOOLS
@pytest.mark.parametrize("kw", [
    {"snap": None, "manifest": None},
    {"prof": profile(deposit_fee_pct=0.5, accumulation_fee_pct=0.05)},
    {"snap": snapshot([fund("קרן א", 1.0, 0.18, period=202601)], period=202601)}])
def test_no_message_without_a_reason_to_ask(kw):
    """אין נתוני שוק, הנתונים ישנים או שאין פער ← לא מוצעת הודעה"""
    assert analyze(**kw)["fund_message"] is None
