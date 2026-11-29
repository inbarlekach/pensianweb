"""Sign-up, sign-in and the API gate."""
import pytest
from fastapi.testclient import TestClient

from app import auth
from app.main import app

AUTH = pytest.mark.cat("15 הרשמה וכניסה")
CRIT = pytest.mark.critical
GOOD = "abcd1234"


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("PENSION_USERS_FILE", str(tmp_path / "users.json"))
    monkeypatch.setattr(auth, "ITERATIONS", 1_000)  # speed only
    auth._sessions.clear()
    auth._failures.clear()


@pytest.fixture
def client():
    return TestClient(app)


def creds(username="demo_user", password=GOOD):
    return {"username": username, "password": password}


@AUTH
@CRIT
@pytest.mark.parametrize("path", ["/api/profile", "/api/sources", "/api/assumptions"])
def test_api_is_closed_before_sign_in(client, path):
    assert client.get(path).status_code == 401


@AUTH
@CRIT
def test_register_signs_in_and_logout_closes_again(client):
    assert client.post("/api/auth/register", json=creds()).status_code == 200
    assert client.get("/api/auth/me").json() == {"username": "demo_user"}
    assert client.get("/api/assumptions").status_code == 200
    client.post("/api/auth/logout")
    assert client.get("/api/assumptions").status_code == 401


@AUTH
@CRIT
def test_password_is_not_stored_in_clear(client):
    client.post("/api/auth/register", json=creds())
    assert GOOD not in auth.users_path().read_text(encoding="utf-8")


@AUTH
def test_cookie_is_httponly_and_strict(client):
    cookie = client.post("/api/auth/register", json=creds()).headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie


@AUTH
def test_login_wrong_and_right_password(client):
    client.post("/api/auth/register", json=creds())
    client.post("/api/auth/logout")
    assert client.post("/api/auth/login", json=creds(password="wrong1234")).status_code == 401
    assert client.post("/api/auth/login", json=creds(username="DEMO_USER")).status_code == 200


@AUTH
def test_duplicate_username_is_rejected_ignoring_case(client):
    client.post("/api/auth/register", json=creds())
    r = client.post("/api/auth/register", json=creds(username="Demo_User"))
    assert r.status_code == 409 and r.json()["field"] == "username"


@AUTH
@pytest.mark.parametrize("body,field", [
    (creds(username="ab"), "username"), (creds(username="has space"), "username"),
    (creds(password="short1"), "password"), (creds(password="onlyletters"), "password"),
    (creds(password="12345678"), "password"),
])
def test_invalid_input_names_the_field(client, body, field):
    r = client.post("/api/auth/register", json=body)
    assert r.status_code == 400 and r.json()["field"] == field


@AUTH
def test_hebrew_username(client):
    assert client.post("/api/auth/register", json=creds(username="עידו_1")).status_code == 200


@AUTH
def test_repeated_failures_wait_then_allow_again():
    auth.register("demo_user", GOOD)
    for _ in range(auth.MAX_FAILURES):
        with pytest.raises(auth.AuthError):
            auth.login("demo_user", "wrong1234", now=100.0)
    with pytest.raises(auth.AuthError) as e:
        auth.login("demo_user", GOOD, now=101.0)
    assert e.value.status == 429
    assert auth.login("demo_user", GOOD, now=100.0 + auth.LOCK_SECONDS + 1) == "demo_user"
