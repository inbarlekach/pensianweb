"""Username + password accounts for the prototype.

- Passwords are never stored or logged: only a per-user random salt and an scrypt hash.
- The users file lives outside version control (data/users.json is in .gitignore).
- Sessions are random tokens kept in server memory; the browser gets an HttpOnly,
  SameSite=Strict cookie. Restarting the server signs everyone out.
- No CAPTCHA and no memory puzzle (WCAG 2.2 3.3.8 Accessible Authentication): password
  managers and paste must keep working.
This is a prototype login, not a production identity system (no password reset, no
e-mail verification, single server process).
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
import unicodedata
from pathlib import Path
from typing import Optional

COOKIE_NAME = "pension_session"
# Longer than 20 hours, so the time limit falls under the WCAG 2.2.1 "20 hour exception".
SESSION_SECONDS = 24 * 60 * 60
MIN_PASSWORD, MAX_PASSWORD = 8, 128
MAX_FAILURES, LOCK_SECONDS = 5, 60
USERNAME_RE = re.compile(r"^[A-Za-z0-9א-ת._-]{3,30}$")
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}


class AuthError(Exception):
    """`field` says which input to mark as invalid ("username", "password" or None)."""

    def __init__(self, message: str, field: Optional[str] = None, status: int = 400):
        super().__init__(message)
        self.message, self.field, self.status = message, field, status


def users_file() -> Path:
    default = Path(__file__).resolve().parents[1] / "data" / "users.json"
    return Path(os.environ.get("PENSION_USERS_FILE", default))


def normalize_username(username: str) -> str:
    return unicodedata.normalize("NFC", (username or "").strip()).casefold()


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(unicodedata.normalize("NFC", password).encode("utf-8"), salt=salt, **_SCRYPT)


class AuthService:
    def __init__(self, clock=time.time):
        self._clock = clock
        self._lock = threading.Lock()
        self._sessions: dict[str, tuple[str, float]] = {}
        self._failures: dict[str, tuple[int, float]] = {}

    # -- storage ---------------------------------------------------------------
    def _load(self) -> dict:
        p = users_file()
        if not p.exists():
            return {}
        # A corrupt file must fail loudly: silently treating it as empty would let
        # someone re-register an existing username.
        return json.loads(p.read_text(encoding="utf-8"))

    def _save(self, users: dict) -> None:
        p = users_file()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, p)

    # -- accounts ---------------------------------------------------------------
    def register(self, username: str, password: str) -> str:
        name = normalize_username(username)
        if not name:
            raise AuthError("יש להזין שם משתמש.", "username")
        if not USERNAME_RE.match(name):
            raise AuthError("שם המשתמש צריך להיות באורך 3 עד 30 תווים: אותיות, ספרות, נקודה, מקף או קו תחתון, בלי רווחים.", "username")
        password = password or ""
        if len(password) < MIN_PASSWORD:
            raise AuthError(f"הסיסמה קצרה מדי: צריך לפחות {MIN_PASSWORD} תווים.", "password")
        if len(password) > MAX_PASSWORD:
            raise AuthError(f"הסיסמה ארוכה מדי: עד {MAX_PASSWORD} תווים.", "password")
        if password.casefold() == name:
            raise AuthError("הסיסמה לא יכולה להיות זהה לשם המשתמש.", "password")
        with self._lock:
            users = self._load()
            if name in users:
                raise AuthError("שם המשתמש הזה כבר תפוס. אפשר לבחור שם אחר, או להתחבר.", "username", 409)
            salt = secrets.token_bytes(16)
            users[name] = {"salt": salt.hex(), "hash": _hash(password, salt).hex(), "created": int(self._clock())}
            self._save(users)
        return name

    def authenticate(self, username: str, password: str) -> str:
        name = normalize_username(username)
        if not name:
            raise AuthError("יש להזין שם משתמש.", "username")
        if not password:
            raise AuthError("יש להזין סיסמה.", "password")
        now = self._clock()
        count, until = self._failures.get(name, (0, 0.0))
        if until > now:
            raise AuthError(f"היו יותר מדי ניסיונות. אפשר לנסות שוב בעוד {int(until - now) + 1} שניות.", None, 429)
        user = self._load().get(name)
        # Hash even for unknown users so response time does not reveal which names exist.
        salt = bytes.fromhex(user["salt"]) if user else b"\0" * 16
        candidate = _hash(password[:MAX_PASSWORD], salt)
        if not user or not hmac.compare_digest(candidate, bytes.fromhex(user["hash"])):
            count += 1
            self._failures[name] = (0, now + LOCK_SECONDS) if count >= MAX_FAILURES else (count, 0.0)
            raise AuthError("שם המשתמש או הסיסמה שגויים.", None, 401)
        self._failures.pop(name, None)
        return name

    # -- sessions ----------------------------------------------------------------
    def start_session(self, name: str) -> str:
        token = secrets.token_urlsafe(32)
        self._sessions[token] = (name, self._clock() + SESSION_SECONDS)
        return token

    def user_for(self, token: Optional[str]) -> Optional[str]:
        item = self._sessions.get(token or "")
        if not item:
            return None
        name, expires = item
        if expires <= self._clock():
            self._sessions.pop(token, None)
            return None
        return name

    def end_session(self, token: Optional[str]) -> None:
        self._sessions.pop(token or "", None)
