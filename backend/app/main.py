"""Backend entry point (API only; the site is served by ../frontend/server.py).
Run from the backend folder: ..\\.venv\\Scripts\\python -m uvicorn app.main:app --port 8001

Profiles entered in the chat are never stored on the server: the browser keeps them
(sessionStorage) and sends them with each request.
"""
from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Any, Optional

from fastapi import Body, FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from . import intake, orchestrator, rules, scheduler, tools
from .agents import get_agent
from .auth import COOKIE_NAME, SESSION_SECONDS, AuthError, AuthService
from .agents.interviewer import InterviewState, get_interviewer, sanitize
from .calc.fees import monthly_deposit
from .config import setting
from .market import load_current_snapshot
from .models import Profile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Starts the daily market-data refresh when PENSION_AUTO_REFRESH is on (off by default)."""
    task = None
    if scheduler.enabled():
        from scripts.refresh_market_data import refresh   # operator script, also used by the scheduler
        task = asyncio.create_task(scheduler.run_forever(DATA / "market", refresh, scheduler.run_hour()))
    try:
        yield
    finally:
        if task:
            task.cancel()


app = FastAPI(title="Pension fee demo", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
auth = AuthService(database_url=setting("DATABASE_URL"))


@app.exception_handler(AuthError)
def auth_error(request: Request, e: AuthError):
    return JSONResponse({"error": e.message, "field": e.field}, status_code=e.status)


@app.middleware("http")
async def require_login(request: Request, call_next):
    """Every API except the login endpoints requires a signed-in user. The check is here,
    on the server, so a new endpoint is protected by default."""
    path = request.url.path
    if path.startswith("/api/") and not path.startswith("/api/auth/"):
        try:
            user = await run_in_threadpool(auth.user_for, request.cookies.get(COOKIE_NAME))
        except AuthError as e:
            return JSONResponse({"detail": e.message}, status_code=e.status)
        if not user:
            return JSONResponse({"detail": "נדרשת התחברות"}, status_code=401)
        request.state.user = user
    response = await call_next(request)
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def _signed_in(request: Request, name: str) -> JSONResponse:
    auth.end_session(request.cookies.get(COOKIE_NAME))
    response = JSONResponse({"authenticated": True, "username": name})
    response.set_cookie(COOKIE_NAME, auth.start_session(name), max_age=SESSION_SECONDS, httponly=True,
                        samesite="strict", secure=request.url.scheme == "https", path="/")
    return response


def _auth_action(request: Request, body: dict, action) -> JSONResponse:
    username, password = body.get("username"), body.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return JSONResponse({"error": "יש להזין שם משתמש וסיסמה.", "field": "username"}, status_code=400)
    try:
        name = action(username, password)
    except AuthError as e:
        return JSONResponse({"error": e.message, "field": e.field}, status_code=e.status)
    return _signed_in(request, name)


@app.post("/api/auth/register")
def register(request: Request, body: dict = Body(...)):
    return _auth_action(request, body, auth.register)


@app.post("/api/auth/login")
def login(request: Request, body: dict = Body(...)):
    return _auth_action(request, body, auth.authenticate)


@app.post("/api/auth/logout")
def logout(request: Request):
    auth.end_session(request.cookies.get(COOKIE_NAME))
    response = JSONResponse({"authenticated": False})
    response.delete_cookie(COOKIE_NAME, path="/")
    return response


@app.get("/api/auth/me")
def me(request: Request):
    name = auth.user_for(request.cookies.get(COOKIE_NAME))
    return {"authenticated": bool(name), "username": name}


def _json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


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


def _funds() -> list[str]:
    _, snapshot = load_current_snapshot(DATA / "market")
    return [f["parent_company"] for f in (snapshot or {}).get("funds", []) if f.get("comparable")]


@app.post("/api/interview")
def interview(request: Request, body: dict = Body(default={})):
    try:
        state = sanitize(InterviewState.model_validate(body.get("state") or {}))
    except ValidationError:
        state = InterviewState()
    turn = get_interviewer(_funds()).step(state, body.get("message"))
    # Everything the user writes in the chat is kept under their user name (the state holds the answers).
    auth.save_chat(request.state.user, turn.state.model_dump(mode="json"))
    return turn.model_dump(mode="json")


@app.get("/api/my-chat")
def my_chat(request: Request):
    """The saved chat of the signed-in user: a returning user continues from it, or updates it."""
    raw = auth.load_chat(request.state.user)
    try:
        state = InterviewState.model_validate(raw) if raw else None
    except ValidationError:
        state = None
    if not state or state.phase == "start":
        return {"saved": False}
    turn = get_interviewer(_funds()).resume(state)
    profile = intake.build_profile(state.answers, state.missing) if state.phase == "done" else None
    return {"saved": True, "turn": turn.model_dump(mode="json"), "profile": profile}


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


@app.post("/api/what-if")
def what_if(body: dict[str, Any] = Body(...)):
    try:
        return tools.what_if(body.get("profile"), body.get("deposit_fee_pct"), body.get("accumulation_fee_pct"),
                             _json(DATA / "assumptions.json"))
    except tools.ToolError as e:
        return JSONResponse({"status": "invalid_input", "error": e.message, "field": e.field}, status_code=400)


@app.post("/api/fee-slider")
def fee_slider(body: dict[str, Any] = Body(...)):
    try:
        return tools.fee_slider(body.get("profile"), body.get("deposit_fee_pct"), body.get("accumulation_fee_pct"),
                                _json(DATA / "assumptions.json"))
    except tools.ToolError as e:
        return JSONResponse({"status": "invalid_input", "error": e.message, "field": e.field}, status_code=400)


@app.get("/health")
def health():
    return {"status": "ok"}
