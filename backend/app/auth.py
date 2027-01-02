"""Username + password accounts for the prototype.

- Passwords are never stored or logged: only a per-user random salt and an scrypt hash.
- With DATABASE_URL set, accounts and sessions live in Postgres (Neon), schema `app`.
  Without it they fall back to data/users.json (in .gitignore) and server memory,
  which is what the tests use.
- Sessions are random tokens; only their SHA-256 is stored in Postgres. The browser gets
  an HttpOnly, SameSite=Strict cookie.
- No CAPTCHA and no memory puzzle (WCAG 2.2 3.3.8 Accessible Authentication): password
  managers and paste must keep working.
This is a prototype login, not a production identity system (no password reset, no
e-mail verification, single server process).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import threading
import time
import unicodedata
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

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


class FileStore:
    """Users in a local JSON file, sessions in memory (tests and offline runs)."""

    def __init__(self):
        self._sessions: dict[str, tuple[str, float]] = {}

    def _load(self) -> dict:
        p = users_file()
        if not p.exists():
            return {}
        # A corrupt file must fail loudly: silently treating it as empty would let
        # someone re-register an existing username.
        return json.loads(p.read_text(encoding="utf-8"))

    def _write(self, users: dict) -> None:
        p = users_file()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, p)

    def add_user(self, name: str, salt: bytes, digest: bytes, created: int) -> bool:
        users = self._load()
        if name in users:
            return False
        users[name] = {"salt": salt.hex(), "hash": digest.hex(), "created": created}
        self._write(users)
        return True

    def save_chat(self, name: str, state: dict) -> None:
        users = self._load()
        if name in users:
            users[name]["chat"] = state
            self._write(users)

    def load_chat(self, name: str) -> Optional[dict]:
        u = self._load().get(name)
        return u.get("chat") if u else None

    def get_user(self, name: str) -> Optional[tuple[bytes, bytes]]:
        u = self._load().get(name)
        return (bytes.fromhex(u["salt"]), bytes.fromhex(u["hash"])) if u else None

    def add_session(self, token: str, name: str, expires: float) -> None:
        self._sessions[token] = (name, expires)

    def get_session(self, token: str) -> Optional[tuple[str, float]]:
        return self._sessions.get(token)

    def drop_session(self, token: str) -> None:
        self._sessions.pop(token, None)


_SCHEMA = (
    "CREATE SCHEMA IF NOT EXISTS app",
    """CREATE TABLE IF NOT EXISTS app.users (
         username   text PRIMARY KEY,
         salt       bytea NOT NULL,
         hash       bytea NOT NULL,
         created_at timestamptz NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS app.sessions (
         token_hash bytea PRIMARY KEY,
         username   text NOT NULL REFERENCES app.users ON DELETE CASCADE,
         expires_at double precision NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS app.chats (
         username   text PRIMARY KEY REFERENCES app.users ON DELETE CASCADE,
         state      jsonb NOT NULL,
         updated_at timestamptz NOT NULL DEFAULT now())""",
)


def _digest(token: str) -> bytes:
    return hashlib.sha256(token.encode("utf-8")).digest()


class PostgresStore:
    """Users and sessions in Postgres. Every query is parameterised. A database failure is
    reported to the user; it never falls back to the local file."""

    def __init__(self, url: str):
        self._url = url
        self._pool = None
        self._init_lock = threading.Lock()

    def _open(self):
        with self._init_lock:
            if self._pool is None:
                from psycopg_pool import ConnectionPool

                # prepare_threshold=None: the Neon pooled host runs PgBouncer in transaction mode.
                pool = ConnectionPool(self._url, min_size=0, max_size=5, timeout=15, open=True,
                                      kwargs={"prepare_threshold": None, "connect_timeout": 10},
                                      check=ConnectionPool.check_connection)
                try:
                    with pool.connection() as conn:
                        for statement in _SCHEMA:
                            conn.execute(statement)
                except Exception:
                    pool.close()
                    raise
                self._pool = pool
        return self._pool

    def _run(self, sql: str, params: tuple, fetch: bool = False):
        try:
            with self._open().connection() as conn:
                cur = conn.execute(sql, params)
                return cur.fetchone() if fetch else cur.rowcount
        except Exception as e:
            log.error("database error: %s", type(e).__name__)  # never the URL or the values
            raise AuthError("מסד הנתונים לא זמין כרגע. נסו שוב בעוד רגע.", None, 503) from None

    def add_user(self, name: str, salt: bytes, digest: bytes, created: int) -> bool:
        return self._run("INSERT INTO app.users VALUES (%s, %s, %s, to_timestamp(%s)) ON CONFLICT DO NOTHING",
                         (name, salt, digest, created)) == 1

    def get_user(self, name: str) -> Optional[tuple[bytes, bytes]]:
        row = self._run("SELECT salt, hash FROM app.users WHERE username = %s", (name,), fetch=True)
        return (bytes(row[0]), bytes(row[1])) if row else None

    def save_chat(self, name: str, state: dict) -> None:
        self._run("INSERT INTO app.chats (username, state) VALUES (%s, %s::jsonb) "
                  "ON CONFLICT (username) DO UPDATE SET state = EXCLUDED.state, updated_at = now()",
                  (name, json.dumps(state, ensure_ascii=False)))

    def load_chat(self, name: str) -> Optional[dict]:
        row = self._run("SELECT state FROM app.chats WHERE username = %s", (name,), fetch=True)
        return row[0] if row else None

    def add_session(self, token: str, name: str, expires: float) -> None:
        self._run("INSERT INTO app.sessions VALUES (%s, %s, %s)", (_digest(token), name, expires))

    def get_session(self, token: str) -> Optional[tuple[str, float]]:
        return self._run("SELECT username, expires_at FROM app.sessions WHERE token_hash = %s",
                         (_digest(token),), fetch=True)

    def drop_session(self, token: str) -> None:
        self._run("DELETE FROM app.sessions WHERE token_hash = %s", (_digest(token),))


class AuthService:
    def __init__(self, clock=time.time, database_url: Optional[str] = None):
        self._clock = clock
        self._lock = threading.Lock()
        self._store = PostgresStore(database_url) if database_url else FileStore()
        self._failures: dict[str, tuple[int, float]] = {}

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
        salt = secrets.token_bytes(16)
        with self._lock:
            if not self._store.add_user(name, salt, _hash(password, salt), int(self._clock())):
                raise AuthError("שם המשתמש הזה כבר תפוס. אפשר לבחור שם אחר, או להתחבר.", "username", 409)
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
        user = self._store.get_user(name)
        # Hash even for unknown users so response time does not reveal which names exist.
        salt = user[0] if user else b"\0" * 16
        candidate = _hash(password[:MAX_PASSWORD], salt)
        if not user or not hmac.compare_digest(candidate, user[1]):
            count += 1
            self._failures[name] = (0, now + LOCK_SECONDS) if count >= MAX_FAILURES else (count, 0.0)
            raise AuthError("שם המשתמש או הסיסמה שגויים.", None, 401)
        self._failures.pop(name, None)
        return name

    # -- the profile chat, saved under the username ----------------------------------
    def save_chat(self, name: str, state: dict) -> None:
        with self._lock:
            self._store.save_chat(name, state)

    def load_chat(self, name: str) -> Optional[dict]:
        return self._store.load_chat(name)

    # -- sessions ----------------------------------------------------------------
    def start_session(self, name: str) -> str:
        token = secrets.token_urlsafe(32)
        self._store.add_session(token, name, self._clock() + SESSION_SECONDS)
        return token

    def user_for(self, token: Optional[str]) -> Optional[str]:
        item = self._store.get_session(token) if token else None
        if not item:
            return None
        name, expires = item
        if expires <= self._clock():
            self._store.drop_session(token)
            return None
        return name

    def end_session(self, token: Optional[str]) -> None:
        if token:
            self._store.drop_session(token)
