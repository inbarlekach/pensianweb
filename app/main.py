"""Web entry point. Run: .venv\\Scripts\\python -m uvicorn app.main:app --port 8000

Profiles entered in the chat are never stored on the server: the browser keeps them
(sessionStorage) and sends them with each request.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Optional

from fastapi import Body, FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from . import auth, orchestrator, rules
from .agents import get_agent
from .agents.interviewer import InterviewState, get_interviewer
from .calc.fees import monthly_deposit
from .market import load_current_snapshot
from .models import Profile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
STATIC = Path(__file__).parent / "static"

app = FastAPI(title="Pension fee demo", docs_url=None, redoc_url=None)


def _json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


@app.middleware("http")
async def require_sign_in(request: Request, call_next):
    """Every API call needs a signed-in user. The static page itself is public: it holds the
    sign-in form and the accessibility statement, and no data."""
    path = request.url.path
    if path.startswith("/api/") and not path.startswith("/api/auth/") \
            and not auth.session_user(request.cookies.get(auth.COOKIE)):
        return JSONResponse({"error": "צריך להיכנס עם שם משתמש וסיסמה"}, status_code=401)
    return await call_next(request)


def _signed_in(request: Request, username: str) -> JSONResponse:
    res = JSONResponse({"username": username})
    # No max_age: the cookie ends with the browser session.
    res.set_cookie(auth.COOKIE, auth.start_session(username), httponly=True, samesite="strict",
                   secure=request.url.scheme == "https", path="/")
    return res


def _auth(request: Request, action, body: dict):
    username, password = body.get("username"), body.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return JSONResponse({"error": "צריך למלא שם משתמש וסיסמה", "field": "username"}, status_code=400)
    try:
        return _signed_in(request, action(username, password))
    except auth.AuthError as e:
        return JSONResponse({"error": str(e), "field": e.field}, status_code=e.status)


# Plain `def` routes: FastAPI runs them in a thread pool, so password hashing does not block.
@app.post("/api/auth/register")
def auth_register(request: Request, body: dict = Body(...)):
    return _auth(request, auth.register, body)


@app.post("/api/auth/login")
def auth_login(request: Request, body: dict = Body(...)):
    return _auth(request, auth.login, body)


@app.post("/api/auth/logout")
def auth_logout(request: Request):
    auth.end_session(request.cookies.get(auth.COOKIE))
    res = JSONResponse({"username": None})
    res.delete_cookie(auth.COOKIE, path="/")
    return res


@app.get("/api/auth/me")
def auth_me(request: Request):
    return {"username": auth.session_user(request.cookies.get(auth.COOKIE))}


def _with_derived(p: dict) -> dict:
    """Adds code-computed display values and validation problems to a profile."""
    a = _json(DATA / "assumptions.json")
    rate = a["contribution_rate"]["value"]
    out = dict(p)
    errors: list[str] = []
    try:
        model = Profile.model_validate(p)
        caps = {k: a["legal_fee_caps_pct"][k] for k in ("deposit", "accumulation")}
        errors += rules.check_profile(model, caps)
    except ValidationError as e:
        errors += [f"שדה חסר או לא תקין: {orchestrator.field_label('.'.join(map(str, er['loc'])))}" for er in e.errors()]
    salary, age, ret = p.get("gross_monthly_salary"), p.get("age"), p.get("planned_retirement_age")
    out["derived"] = {
        "monthly_deposit": round(monthly_deposit(salary, rate), 2) if isinstance(salary, (int, float)) and salary > 0 else None,
        "contribution_rate": rate,
        "contribution_rate_status": a["contribution_rate"]["status"],
        "years_to_retirement": (ret - age) if isinstance(age, int) and isinstance(ret, int) else None,
    }
    out["validation_errors"] = errors
    return out


@app.get("/api/profile")
def demo_profile():
    return _with_derived(_json(DATA / "profile_ido.json"))


@app.post("/api/profile/preview")
def profile_preview(body: dict = Body(...)):
    return _with_derived(body.get("profile") or {})


@app.post("/api/interview")
def interview(body: dict = Body(default={})):
    try:
        state = InterviewState.model_validate(body.get("state") or {})
    except ValidationError:
        state = InterviewState()
    turn = get_interviewer().step(state, body.get("message"))
    return turn.model_dump(mode="json")


@app.get("/api/assumptions")
def assumptions():
    return _json(DATA / "assumptions.json")


@app.get("/api/sources")
def sources():
    manifest, snapshot = load_current_snapshot(DATA / "market")
    return {
        "manifest": manifest,
        "snapshot": None if snapshot is None else {
            k: snapshot.get(k) for k in ("snapshot_id", "collected_at", "resource_last_modified",
                                         "latest_report_period", "coverage", "funds", "rejected")},
    }


@app.post("/api/analyze")
def analyze(body: Optional[dict[str, Any]] = Body(default=None)):
    manifest, snapshot = load_current_snapshot(DATA / "market")
    try:
        agent = get_agent()
    except RuntimeError as e:
        return JSONResponse({"status": "failed", "error": str(e), "steps": [], "findings": []}, status_code=500)
    profile = (body or {}).get("profile") or _json(DATA / "profile_ido.json")
    return orchestrator.run(profile, _json(DATA / "assumptions.json"), manifest, snapshot, agent, date.today())


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
