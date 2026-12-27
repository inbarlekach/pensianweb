"""The frontend service against the real backend app, connected in memory."""
import httpx
import pytest
from starlette.testclient import TestClient

from app import main
from app.auth import AuthService
from server import MAX_BODY, create_app

pytestmark = pytest.mark.cat("16 frontend ו-backend")

PW = "a-long-test-password"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(main, "auth", AuthService())
    with TestClient(create_app("http://backend", httpx.ASGITransport(app=main.app))) as c:
        yield c


def test_static_site(client):
    """הדף והקבצים הסטטיים מוגשים מה-frontend"""
    assert 'dir="rtl"' in client.get("/").text
    for name in ("app.js", "a11y-menu.js", "styles.css"):
        r = client.get(f"/static/{name}")
        assert r.status_code == 200 and r.headers["cache-control"] == "no-cache"
    assert client.get("/health").status_code == 200
    assert client.get("/static/../server.py").status_code == 404


def test_login_through_proxy(client):
    """התחברות, קריאה מוגנת והתנתקות עוברות דרך ה-proxy"""
    assert client.get("/api/profile").status_code == 401
    r = client.post("/api/auth/register", json={"username": "tester", "password": PW})
    assert r.status_code == 200
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    assert client.get("/api/profile").status_code == 200
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/profile").status_code == 401


@pytest.mark.critical
def test_one_visitors_login_never_reaches_another(client):
    """מבקר אחד מתחבר ← מבקר אחר, בלי עוגייה, לא מחובר ולא רואה נתונים"""
    assert client.post("/api/auth/register", json={"username": "tester", "password": PW}).status_code == 200
    assert client.get("/api/auth/me").json()["username"] == "tester"
    client.cookies.clear()   # the same server, now without the first visitor's cookie
    assert client.get("/api/auth/me").json()["authenticated"] is False
    assert client.get("/api/profile").status_code == 401


def test_backend_down():
    """backend לא זמין ← הודעה בעברית, בלי פרטים פנימיים"""
    def fail(request):
        raise httpx.ConnectError("secret-internal-host")

    with TestClient(create_app("http://backend", httpx.MockTransport(fail))) as c:
        r = c.get("/api/auth/me")
    assert r.status_code == 502 and "לא זמין" in r.json()["error"]
    assert "secret-internal-host" not in r.text


def test_body_limit(client):
    """גוף בקשה גדול מדי נדחה"""
    assert client.post("/api/interview", content=b"x" * (MAX_BODY + 1)).status_code == 413
