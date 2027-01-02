"""The profile chat is saved under the user name, and a returning user can only update it (category 18)."""
import pytest
from fastapi.testclient import TestClient

from app import main
from app.agents.interviewer import CONFIRM, UPDATE, InterviewState, ScriptedInterviewer, sanitize
from app.auth import AuthService

SAVED = pytest.mark.cat("18 שמירת שיחה")
BOT = ScriptedInterviewer()
IDO_ANSWERS = ["עידו", "38", "18,000", "420 אלף", "2%", "0.3", "נשוי", "36", "2", "67", "לבדוק דמי ניהול"]


def chat_state(answers, confirm=True) -> dict:
    t = BOT.step(InterviewState(), None)
    for a in answers:
        t = BOT.step(t.state, a)
    if confirm:
        t = BOT.step(t.state, CONFIRM)
    return t.state.model_dump(mode="json")


@pytest.fixture
def web(tmp_path, monkeypatch):
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(main, "auth", AuthService())
    return TestClient(main.app), tmp_path / "users.json"


def sign_up(client, name):
    r = client.post("/api/auth/register", json={"username": name, "password": "x9-long-enough"})
    assert r.status_code == 200


def type_in_chat(client, state, message="כל הודעה"):
    r = client.post("/api/interview", json={"state": state, "message": message})
    assert r.status_code == 200
    return r.json()


@SAVED
def test_chat_is_saved_and_a_returning_user_can_only_update(web):
    """שיחה שהסתיימה נשמרת על שם המשתמש ← בחזרה: הפרופיל, הסיכום, ורק האפשרות ״עדכון נתונים״"""
    client, _ = web
    sign_up(client, "dana")
    type_in_chat(client, chat_state(IDO_ANSWERS))
    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"username": "dana", "password": "x9-long-enough"})
    back = client.get("/api/my-chat").json()
    assert back["saved"] is True
    assert back["turn"]["quick_replies"] == [UPDATE]
    assert back["turn"]["state"]["phase"] == "done"
    assert back["turn"]["summary"] and "ברוכים השבים" in back["turn"]["messages"][0]
    assert back["profile"]["name"] == "עידו" and back["profile"]["age"] == 38


@SAVED
def test_each_user_sees_only_their_own_chat(web):
    """שני משתמשים ← כל אחד רואה את השיחה שלו בלבד"""
    client, path = web
    sign_up(client, "dana")
    type_in_chat(client, chat_state(IDO_ANSWERS))
    client.post("/api/auth/logout")
    sign_up(client, "ron")
    assert client.get("/api/my-chat").json() == {"saved": False}
    type_in_chat(client, chat_state(["רון", "50"], confirm=False))
    assert client.get("/api/my-chat").json()["turn"]["state"]["answers"]["name"] == "רון"
    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"username": "dana", "password": "x9-long-enough"})
    assert client.get("/api/my-chat").json()["turn"]["state"]["answers"]["name"] == "עידו"
    import json
    stored = json.loads(path.read_text(encoding="utf-8"))
    assert set(stored) == {"dana", "ron"} and "chat" in stored["dana"] and "chat" in stored["ron"]


@SAVED
def test_saved_chat_survives_a_server_restart(web, monkeypatch):
    """אתחול השרת ← השיחה נשארת (נשמרת בקובץ, לא בזיכרון)"""
    client, _ = web
    sign_up(client, "dana")
    type_in_chat(client, chat_state(IDO_ANSWERS))
    assert AuthService().load_chat("dana")["phase"] == "done"


@SAVED
def test_update_reopens_the_summary_for_correction_and_confirmation():
    """״עדכון נתונים״ ← הסיכום נפתח עם תיקון לכל שדה ואישור מחדש; אחרי אישור הפרופיל חוזר"""
    done = InterviewState.model_validate(chat_state(IDO_ANSWERS))
    t = BOT.step(done, UPDATE)
    assert t.state.phase == "confirm" and t.summary and CONFIRM in t.quick_replies
    t = BOT.step(t.state, "לתקן: גיל")
    assert t.state.phase == "ask" and t.state.current == "age"
    t = BOT.step(t.state, "40")
    assert t.state.phase == "confirm" and t.state.answers["age"] == 40
    t = BOT.step(t.state, CONFIRM)
    assert t.state.phase == "done" and t.profile["age"] == 40


@SAVED
def test_done_chat_offers_only_update():
    """שיחה שהסתיימה, הודעה אחרת ← רק ״עדכון נתונים״, בלי התחלה מחדש"""
    done = InterviewState.model_validate(chat_state(IDO_ANSWERS))
    assert BOT.step(done, "שלום").quick_replies == [UPDATE]


@SAVED
def test_unfinished_chat_resumes_where_it_stopped(web):
    """שיחה שנעצרה באמצע ← בחזרה ממשיכים מהשאלה הבאה"""
    client, _ = web
    sign_up(client, "dana")
    half = chat_state(["עידו", "38"], confirm=False)
    type_in_chat(client, half, message="18,000")
    back = client.get("/api/my-chat").json()
    assert back["profile"] is None and back["turn"]["state"]["phase"] == "ask"
    assert back["turn"]["state"]["answers"]["age"] == 38 and back["turn"]["state"]["answers"]["gross_monthly_salary"] == 18000
    assert back["turn"]["state"]["current"] == "accumulated_balance"


@SAVED
def test_restart_replaces_the_saved_chat(web):
    """״התחל מחדש״ ← השמור הוא השיחה החדשה"""
    client, _ = web
    sign_up(client, "dana")
    type_in_chat(client, chat_state(IDO_ANSWERS))
    type_in_chat(client, chat_state(IDO_ANSWERS), message="התחל מחדש")
    assert client.get("/api/my-chat").json()["turn"]["state"]["answers"] == {}


@SAVED
def test_saved_chat_needs_login(web):
    """בלי התחברות ← אין קריאה ואין שמירה"""
    client, path = web
    assert client.get("/api/my-chat").status_code == 401
    assert client.post("/api/interview", json={"state": {}, "message": None}).status_code == 401
    assert not path.exists()


@SAVED
def test_state_from_the_browser_is_cleaned_before_saving():
    """מצב מהדפדפן ← שדות לא מוכרים נזרקים, ומצב ענק מתאפס"""
    dirty = InterviewState(phase="ask", current="age", answers={"name": "עידו", "evil": "x", "age": 38}, missing=["nope"])
    clean = sanitize(dirty)
    assert clean.answers == {"name": "עידו", "age": 38} and clean.missing == []
    huge = InterviewState(phase="ask", current="age", answers={"name": "א" * 50_000})
    assert sanitize(huge) == InterviewState()
    assert sanitize(InterviewState(phase="ask", current="unknown")).current is None
