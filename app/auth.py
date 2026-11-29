"""Username + password sign-up and sign-in for the demo. Standard library only.

- Passwords are never stored: only a PBKDF2-SHA256 hash with a random salt per user.
- Users live in a local JSON file (data/users.json, git-ignored). PENSION_USERS_FILE overrides
  the path (used by the tests).
- Sessions are random tokens kept in server memory: restarting the server signs everyone out.
  There is no idle timeout, so a slow reader is never signed out mid-task (accessibility).
- No CAPTCHA or puzzle. Repeated wrong passwords cause a short wait instead.

This is a study prototype, not production identity management.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
from pathlib import Path
from typing import Optional

COOKIE = "pension_session"
ITERATIONS = 600_000
USERNAME_RE = re.compile(r"[A-Za-z0-9א-ת_.\-]{3,30}")
PASSWORD_MIN, PASSWORD_MAX = 8, 128
MAX_FAILURES, LOCK_SECONDS = 5, 60

_lock = threading.Lock()
_sessions: dict[str, str] = {}
_failures: dict[str, tuple[int, float]] = {}


class AuthError(Exception):
    """A user-facing error. `field` tells the form which input to mark."""

    def __init__(self, message: str, field: Optional[str] = None, status: int = 400):
        super().__init__(message)
        self.field, self.status = field, status


def users_path() -> Path:
    return Path(os.environ.get("PENSION_USERS_FILE") or Path(__file__).resolve().parents[1] / "data" / "users.json")


def _load() -> dict:
    p = users_path()
    # A damaged file raises: overwriting it with an empty one would delete every account.
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _store(users: dict) -> None:
    p = users_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)


def _hash(password: str, salt: bytes, iterations: int) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations).hex()


def check_username(username: str) -> str:
    name = (username or "").strip()
    if not USERNAME_RE.fullmatch(name):
        raise AuthError("שם המשתמש צריך להכיל 3 עד 30 תווים: אותיות בעברית או באנגלית, ספרות, נקודה, מקף או קו תחתון, בלי רווחים.", "username")
    return name


def check_password(password: str) -> str:
    pw = password or ""
    if not PASSWORD_MIN <= len(pw) <= PASSWORD_MAX:
        raise AuthError(f"הסיסמה צריכה להכיל לפחות {PASSWORD_MIN} תווים (ועד {PASSWORD_MAX}).", "password")
    if not any(c.isalpha() for c in pw) or not any(c.isdigit() for c in pw):
        raise AuthError("הסיסמה צריכה להכיל לפחות אות אחת וספרה אחת.", "password")
    return pw


def register(username: str, password: str) -> str:
    name = check_username(username)
    pw = check_password(password)
    salt = secrets.token_bytes(16)
    record = {"username": name, "salt": salt.hex(), "iterations": ITERATIONS, "hash": _hash(pw, salt, ITERATIONS)}
    with _lock:
        users = _load()
        if name.casefold() in users:
            raise AuthError("שם המשתמש כבר תפוס. אפשר לבחור שם אחר, או להיכנס אם זה החשבון שלך.", "username", 409)
        users[name.casefold()] = record
        _store(users)
    return name


def login(username: str, password: str, now: Optional[float] = None) -> str:
    now = time.monotonic() if now is None else now
    key = (username or "").strip().casefold()
    count, since = _failures.get(key, (0, 0.0))
    if count >= MAX_FAILURES:
        if now - since < LOCK_SECONDS:
            raise AuthError(f"היו יותר מדי ניסיונות שגויים. אפשר לנסות שוב בעוד {int(LOCK_SECONDS - (now - since)) + 1} שניות.", None, 429)
        count = 0
    user = _load().get(key)
    # Hash even for an unknown user, so response time does not reveal which names exist.
    salt = bytes.fromhex(user["salt"]) if user else b"\0" * 16
    digest = _hash((password or "")[:PASSWORD_MAX], salt, user["iterations"] if user else ITERATIONS)
    if not user or not hmac.compare_digest(digest, user["hash"]):
        _failures[key] = (count + 1, now)
        raise AuthError("שם המשתמש או הסיסמה שגויים.", "password", 401)
    _failures.pop(key, None)
    return user["username"]


def start_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    _sessions[token] = username
    return token


def session_user(token: Optional[str]) -> Optional[str]:
    return _sessions.get(token) if token else None


def end_session(token: Optional[str]) -> None:
    if token:
        _sessions.pop(token, None)
