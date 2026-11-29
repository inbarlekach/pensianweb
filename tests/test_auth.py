"""Login and registration tests (category 14). Passwords are random per run and the users
file is a temporary one; nothing real is created."""
import json
import secrets

import pytest
from fastapi.testclient import TestClient

from app import main
from app.auth import COOKIE_NAME, LOCK_SECONDS, MAX_FAILURES, SESSION_SECONDS, AuthError, AuthService

AUTH = pytest.mark.cat("14 התחברות והרשאות")
CRIT = pytest.mark.critical
PW = secrets.token_urlsafe(12)


class Clock:
    t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def env(tmp_path, monkeypatch):
    path = tmp_path / "users.json"
    monkeypatch.setenv("PENSION_USERS_FILE", str(path))
    clock = Clock()
    monkeypatch.setattr(main, "auth", AuthService(clock=clock))
    return TestClient(main.app), path, clock


def register(client, name="tester", pw=PW):
    return client.post("/api/auth/register", json={"username": name, "password": pw})


def _protected_routes():
    out = []
    for r in main.app.routes:
        path = getattr(r, "path", "")
        if path.startswith("/api/") and not path.startswith("/api/auth/"):
            out += [(m, path) for m in r.methods]
    return out


@AUTH
def test_protected_route_list_is_not_empty():
    """רשימת הנתיבים המוגנים ← כוללת את נתיבי הנתונים (אחרת הבדיקה הבאה הייתה עוברת בלי לבדוק כלום)"""
    paths = {p for _, p in _protected_routes()}
    assert {"/api/profile", "/api/analyze", "/api/interview", "/api/sources", "/api/assumptions"} <= paths


@AUTH
@CRIT
@pytest.mark.parametrize("method,path", _protected_routes())
def test_every_api_requires_login(env, method, path):
    """כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר"""
    client, _, _ = env
    assert client.request(method, path, json={}).status_code == 401


@AUTH
@CRIT
def test_register_signs_in_and_opens_api(env):
    """הרשמה ← מחובר, וה-API נפתח"""
    client, _, _ = env
    assert register(client).json()["authenticated"] is True
    assert client.get("/api/profile").status_code == 200
    assert client.get("/api/auth/me").json() == {"authenticated": True, "username": "tester"}


@AUTH
@CRIT
def test_password_is_never_stored_in_clear_text(env):
    """קובץ המשתמשים ← מלח ו-hash בלבד, בלי הסיסמה"""
    client, path, _ = env
    register(client)
    raw = path.read_text(encoding="utf-8")
    assert PW not in raw
    assert set(json.loads(raw)["tester"]) == {"salt", "hash", "created"}


@AUTH
def test_session_cookie_flags(env):
    """עוגיית ההתחברות ← HttpOnly ו-SameSite=Strict"""
    client, _, _ = env
    cookie = register(client).headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie


@AUTH
@CRIT
def test_logout_ends_session_on_server(env):
    """אחרי התנתקות, גם עוגייה שנשמרה בצד ← 401"""
    client, _, _ = env
    register(client)
    old = client.cookies.get(COOKIE_NAME)
    client.post("/api/auth/logout")
    client.cookies.set(COOKIE_NAME, old)
    assert client.get("/api/profile").status_code == 401


@AUTH
def test_session_limit_is_longer_than_20_hours():
    """מגבלת הזמן של החיבור ← מעל 20 שעות (חריג WCAG 2.2.1)"""
    assert SESSION_SECONDS > 20 * 60 * 60


@AUTH
def test_session_expires(env):
    """אחרי פקיעת הזמן ← 401"""
    client, _, clock = env
    register(client)
    clock.t += SESSION_SECONDS + 1
    assert client.get("/api/profile").status_code == 401


@AUTH
def test_forged_cookie_rejected(env):
    """עוגייה מומצאת ← 401"""
    client, _, _ = env
    client.cookies.set(COOKIE_NAME, "not-a-real-token")
    assert client.get("/api/profile").status_code == 401


@AUTH
@CRIT
def test_wrong_password_and_unknown_user_look_the_same(env):
    """סיסמה שגויה ומשתמש לא קיים ← אותה הודעה ואותו קוד"""
    client, _, _ = env
    register(client)
    a = client.post("/api/auth/login", json={"username": "tester", "password": PW + "x"})
    b = client.post("/api/auth/login", json={"username": "nobody", "password": PW})
    assert (a.status_code, a.json()) == (b.status_code, b.json()) == (401, a.json())


@AUTH
def test_login_after_logout_is_case_insensitive_on_username(env):
    """התחברות עם אותיות גדולות בשם המשתמש ← מצליחה"""
    client, _, _ = env
    register(client)
    client.post("/api/auth/logout")
    assert client.post("/api/auth/login", json={"username": " TESTER ", "password": PW}).status_code == 200


@AUTH
def test_duplicate_username_rejected(env):
    """שם משתמש תפוס ← 409 והשדה מסומן"""
    client, _, _ = env
    register(client)
    r = register(client, "Tester")
    assert r.status_code == 409 and r.json()["field"] == "username"


@AUTH
@pytest.mark.parametrize("name,pw,field", [
    ("ab", PW, "username"), ("has space", PW, "username"), ("<script>", PW, "username"),
    ("", PW, "username"), ("tester", "1234567", "password"), ("tester", "x" * 129, "password"),
    ("longname1", "longname1", "password"),
])
def test_invalid_registration_names_the_field(env, name, pw, field):
    """קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש"""
    client, _, _ = env
    r = register(client, name, pw)
    assert r.status_code == 400 and r.json()["field"] == field and r.json()["error"]


@AUTH
def test_hebrew_username_and_spaces_in_password_allowed(env):
    """שם משתמש בעברית וסיסמה עם רווחים ← מותר"""
    client, _, _ = env
    assert register(client, "משתמשת", "ארבע מילים עם רווחים").status_code == 200


@AUTH
def test_non_string_credentials_rejected(env):
    """ערכים שאינם טקסט ← 400 ולא קריסה"""
    client, _, _ = env
    assert client.post("/api/auth/login", json={"username": ["a"], "password": 1}).status_code == 400


@AUTH
@CRIT
def test_lock_after_repeated_failures_and_release(env):
    """5 ניסיונות כושלים ← נעילה זמנית גם עם סיסמה נכונה; אחרי ההמתנה ← מצליח"""
    client, _, clock = env
    register(client)
    client.post("/api/auth/logout")
    for _ in range(MAX_FAILURES):
        client.post("/api/auth/login", json={"username": "tester", "password": "wrong-password"})
    good = {"username": "tester", "password": PW}
    assert client.post("/api/auth/login", json=good).status_code == 429
    clock.t += LOCK_SECONDS + 1
    assert client.post("/api/auth/login", json=good).status_code == 200


@AUTH
def test_corrupt_users_file_fails_loudly(env):
    """קובץ משתמשים פגום ← שגיאה, ולא 'אין משתמשים'"""
    _, path, _ = env
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError):
        AuthService().register("tester", PW)


@AUTH
def test_users_file_is_not_committed():
    """data/users.json ← ב-.gitignore"""
    from pathlib import Path
    assert "data/users.json" in (Path(__file__).resolve().parents[1] / ".gitignore").read_text(encoding="utf-8")
