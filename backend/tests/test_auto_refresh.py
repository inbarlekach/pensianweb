"""Daily market-data refresh inside the backend (category 06). No real network and no real waiting."""
import asyncio
import json
from datetime import datetime, timedelta, timezone

import pytest

from app import scheduler
from app.market import load_current_snapshot
from scripts.refresh_market_data import refresh

from .test_refresh import client

ING = pytest.mark.cat("06 כשלים באיסוף נתונים")
UTC = timezone.utc
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)


def collect(d, **kw):
    """The real collection, with a mocked data.gov.il."""
    return lambda market_dir: refresh(client(**kw), market_dir)


def write_manifest(d, history, current="snapshot_20260101T000000Z.json"):
    (d / "manifest.json").write_text(json.dumps({"current_snapshot": current, "history": history}), encoding="utf-8")


@ING
@pytest.mark.parametrize("now,expected_hours", [
    (datetime(2026, 11, 20, 3, 0, tzinfo=UTC), 1),     # before 04:00: today
    (datetime(2026, 11, 20, 5, 0, tzinfo=UTC), 23),    # after: tomorrow
    (datetime(2026, 11, 20, 4, 0, tzinfo=UTC), 24),    # exactly 04:00: tomorrow, not a second run now
])
def test_seconds_until_next_run(now, expected_hours):
    """השעה הבאה להרצה ← היום לפני 04:00 UTC, אחרת מחר"""
    assert scheduler.seconds_until(now, 4) == expected_hours * 3600


@ING
def test_off_by_default_and_env_switches_it_on(monkeypatch):
    """בלי משתנה סביבה ← כבוי (הרצה מקומית לא משכתבת את ה-snapshot). עם PENSION_AUTO_REFRESH=1 ← פועל"""
    monkeypatch.delenv("PENSION_AUTO_REFRESH", raising=False)
    monkeypatch.setattr(scheduler, "setting", lambda name: None)
    assert scheduler.enabled() is False
    monkeypatch.setattr(scheduler, "setting", lambda name: {"PENSION_AUTO_REFRESH": "1"}.get(name))
    assert scheduler.enabled() is True


@ING
@pytest.mark.parametrize("raw,expected", [(None, 4), ("6", 6), ("0", 0), ("24", 4), ("-1", 4), ("בוקר", 4)])
def test_run_hour_falls_back_on_bad_value(monkeypatch, raw, expected):
    """שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC"""
    monkeypatch.setattr(scheduler, "setting", lambda name: raw)
    assert scheduler.run_hour() == expected


@ING
def test_collects_when_there_is_no_previous_success(tmp_path):
    """אין איסוף מוצלח קודם ← מבצעים איסוף"""
    r = scheduler.refresh_if_due(tmp_path, collect(tmp_path), NOW)
    assert r["status"] == "success"
    assert load_current_snapshot(tmp_path)[1]["funds"]


@ING
def test_skips_when_collected_recently(tmp_path):
    """איסוף מוצלח לפני פחות מ-20 שעות (למשל הפעלה מחדש אחרי פריסה) ← לא אוספים שוב"""
    write_manifest(tmp_path, [{"at": (NOW - timedelta(hours=3)).isoformat(), "status": "success"}])
    assert scheduler.refresh_if_due(tmp_path, collect(tmp_path), NOW) is None
    assert not list(tmp_path.glob("snapshot_*.json"))


@ING
def test_collects_when_last_success_is_old(tmp_path):
    """איסוף מוצלח אחרון לפני יותר מיום ← אוספים. כישלון אחרון לא נחשב הצלחה"""
    write_manifest(tmp_path, [{"at": (NOW - timedelta(days=2)).isoformat(), "status": "success"},
                              {"at": (NOW - timedelta(hours=1)).isoformat(), "status": "failed"}])
    assert scheduler.refresh_if_due(tmp_path, collect(tmp_path), NOW)["status"] == "success"


@ING
@pytest.mark.critical
def test_failed_collection_keeps_previous_snapshot(tmp_path):
    """השרת של data.gov.il נכשל ← ה-snapshot הקודם נשאר, ה-manifest מסומן failed, ולא מוחקים כלום"""
    first = refresh(client(), tmp_path)
    old = first["snapshot"]
    r = scheduler.refresh_if_due(tmp_path, collect(tmp_path, status=503), datetime.now(UTC) + timedelta(days=2))
    assert r["status"] == "failed"
    m, s = load_current_snapshot(tmp_path)
    assert m["current_snapshot"] == old and m["last_attempt"]["status"] == "failed" and s["funds"]
    assert (tmp_path / old).exists()


@ING
def test_prune_keeps_newest_and_the_current_snapshot(tmp_path):
    """15 קבצי snapshot ← נשארים 10 החדשים, וה-snapshot הנוכחי לעולם לא נמחק"""
    names = [f"snapshot_202611{d:02d}T040000Z.json" for d in range(1, 16)]
    for n in names:
        (tmp_path / n).write_text("{}", encoding="utf-8")
    write_manifest(tmp_path, [], current=names[0])           # an old file is still the current one
    removed = scheduler.prune(tmp_path, keep=10)
    left = sorted(p.name for p in tmp_path.glob("snapshot_*.json"))
    assert names[0] in left and names[-1] in left and len(left) == 11 and len(removed) == 4


@ING
def test_loop_runs_at_start_then_daily_and_survives_a_crash(tmp_path):
    """הלולאה: איסוף בהפעלה, איסוף יומי, וקריסה באיסוף אחד לא עוצרת את הלולאה"""
    calls, sleeps = [], []
    clock = lambda: datetime(2026, 11, 20, 3, 0, tzinfo=UTC)

    def job(market_dir):
        calls.append(market_dir)
        if len(calls) == 1:
            raise RuntimeError("boom")
        return {"status": "success"}

    async def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 3:
            raise asyncio.CancelledError

    async def go():
        with pytest.raises(asyncio.CancelledError):
            await scheduler.run_forever(tmp_path, job, 4, sleep=fake_sleep, clock=clock)

    asyncio.run(go())
    assert len(calls) == 3 and sleeps == [3600, 3600, 3600]


@ING
def test_app_does_not_start_scheduler_by_default(monkeypatch):
    """הפעלת האפליקציה בלי PENSION_AUTO_REFRESH ← לא נוצרת משימת רקע"""
    from fastapi.testclient import TestClient
    from app import main
    started = []
    monkeypatch.setattr(main.scheduler, "enabled", lambda: False)
    monkeypatch.setattr(main.scheduler, "run_forever", lambda *a, **k: started.append(1))
    with TestClient(main.app) as c:
        assert c.get("/health").status_code == 200
    assert started == []
