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
    """הנתיב ← תוצאה למחובר, 401 בלי התחברות, ו-400 כשהקלט שגוי"""
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(main, "auth", AuthService())
    client = TestClient(main.app)
    good = {"profile": IDO, "deposit_fee_pct": 1, "accumulation_fee_pct": 0.1}
    assert client.post("/api/what-if", json=good).status_code == 401
    client.post("/api/auth/register", json={"username": "tester", "password": "x9-long-enough"})
    ok = client.post("/api/what-if", json=good)
    assert ok.status_code == 200 and ok.json()["status"] == "ok"
    bad = client.post("/api/what-if", json={**good, "deposit_fee_pct": 9})
    assert bad.status_code == 400 and bad.json()["field"] == "deposit_fee_pct"
    for broken in (None, "x", {}, {**IDO, "planned_retirement_age": 50, "age": 60}):
        r = client.post("/api/what-if", json={**good, "profile": broken})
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


# ---------------- the money race ----------------
@TOOLS
@CRIT
def test_race_coins_match_the_gap_of_the_report():
    """מרוץ ← מספר המטבעות כפול הערך שלהם לא עולה על הפער, וחסר בו פחות ממטבע אחד"""
    for item in analyze()["scenarios"]["items"]:
        r = item["race"]
        worth = len(r["drop_ages"]) * r["unit_ils"]
        assert worth <= item["gap"] + 1 < worth + r["unit_ils"] + 1
        assert 3 <= len(r["drop_ages"]) <= 20


@TOOLS
@CRIT
def test_each_coin_drops_at_the_first_age_the_gap_reaches_it():
    """מרוץ ← כל מטבע נופל בגיל הראשון שבו הפער מגיע לערך שלו"""
    from app.tools import money_race
    r = money_race([0, 0, 0, 0], [900, 1500, 2600, 5100], 60)
    assert r == {"unit_ils": 500, "drop_ages": [61, 62, 62, 63, 63, 64, 64, 64, 64, 64], "last_decade": 10}


@TOOLS
@pytest.mark.parametrize("cur,alt", [([], []), ([10, 20], [10, 20]), ([0, 5000], [0, 0]), ([0, 0], [0, 1400])])
def test_no_race_without_a_clear_gap(cur, alt):
    """מרוץ ← אין פער, פער שלילי או פער זעיר: לא מוצג"""
    from app.tools import money_race
    assert money_race(cur, alt, 40) is None

@TOOLS
def test_fee_slider_positions_are_the_what_if_of_each_step():
    """מחוון ← כל מקום הוא ה״מה אם״ של אותם דמי ניהול; המקום הראשון הוא התנאים של המשתמש והאחרון היעד"""
    from app.tools import SLIDER_STEPS, fee_slider
    r = fee_slider(IDO, 0.5, 0.1, ASSUMPTIONS)
    assert r["status"] == "ok" and len(r["points"]) == SLIDER_STEPS + 1
    first, last = r["points"][0], r["points"][-1]
    assert (first["deposit_fee_pct"], first["accumulation_fee_pct"]) == (IDO["deposit_fee_pct"], IDO["accumulation_fee_pct"])
    assert first["gap"] == 0 and first["gap_yearly"][-1] == 0
    assert (last["deposit_fee_pct"], last["accumulation_fee_pct"]) == (0.5, 0.1)
    for i in (0, 7, 13, SLIDER_STEPS):
        pt = r["points"][i]
        w = what_if(IDO, pt["deposit_fee_pct"], pt["accumulation_fee_pct"], ASSUMPTIONS)
        mid = next(s for s in w["scenarios"] if s["scenario"] == "central")
        assert pt["gap"] == mid["gap"] and pt["final"] == mid["what_if_final"] and pt["yearly"] == w["yearly"]["what_if"]
        assert pt["gap_yearly"] == [a - b for a, b in zip(pt["yearly"], r["current_yearly"])]
    gaps = [pt["gap"] for pt in r["points"]]
    assert gaps == sorted(gaps) and gaps[-1] > 0     # cheaper fees never give less
    assert r["gap_range"] == [0, last["gap_yearly"][-1]]


@TOOLS
@pytest.mark.parametrize("dep,acc,field", [(9, 0.1, "deposit_fee_pct"), (0.5, None, "accumulation_fee_pct"),
                                           ("x", 0.1, "deposit_fee_pct"), (0.5, 9, "accumulation_fee_pct")])
def test_fee_slider_rejects_bad_targets(dep, acc, field):
    """מחוון ← יעד חסר, לא מספרי או מעל התקרה נדחה, עם שם השדה"""
    from app.tools import fee_slider
    with pytest.raises(ToolError) as e:
        fee_slider(IDO, dep, acc, ASSUMPTIONS)
    assert e.value.field == field


@TOOLS
def test_fee_slider_endpoint(tmp_path, monkeypatch):
    """הנתיב ← 401 בלי התחברות, תוצאה למחובר, ו-400 לקלט שגוי"""
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(main, "auth", AuthService())
    client = TestClient(main.app)
    body = {"profile": IDO, "deposit_fee_pct": 0.5, "accumulation_fee_pct": 0.1}
    assert client.post("/api/fee-slider", json=body).status_code == 401
    client.post("/api/auth/register", json={"username": "tester", "password": "x9-long-enough"})
    ok = client.post("/api/fee-slider", json=body)
    assert ok.status_code == 200 and ok.json()["status"] == "ok"
    bad = client.post("/api/fee-slider", json={**body, "profile": None})
    assert bad.status_code == 400 and bad.json()["error"]
