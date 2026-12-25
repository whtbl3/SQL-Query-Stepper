"""Sign-in (spec 043, spec 059): the shared account, or a learner's Google account.

The shared account's name and password come from the environment (`STEPWISE_USER`,
`STEPWISE_PASSWORD`), admin / admin when unset. A Google account is found by its stable
Google ID (`sub`). Either way a sign-in opens a session: a random token sent to the browser
as an HTTP-only cookie, kept on the server only as its SHA-256, in a small SQLite file
(`CHALKLINE_ACCOUNTS_DB`, default `.local/accounts.sqlite3`), so a restart keeps it.

A Google account also keeps its learning progress here (spec 059), as a JSON object of the
browser's progress keys; the shared account keeps none, since many people use it.
"""

import hashlib
import json
import os
import secrets
import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

COOKIE = "stepwise_session"
# A readable hint of who signed in, so the page can open at once; it proves nothing: the
# API trusts only the HTTP-only session cookie.
HINT = "stepwise_user"

# A Google account's session lasts 30 days; the shared account's lasts until the browser
# closes (its cookie has no max-age), and the server forgets it after the same 30 days.
SESSION_SECONDS = 30 * 24 * 3600

# The browser keys an account's progress is made of (spec 059), and the most kept.
PROGRESS_KEYS = ("sqlstepper.progress", "sqlstepper.days", "chalkline.interviews.passed")
PROGRESS_BYTES = 256 * 1024

_APP_DIR = Path(__file__).resolve().parents[2]
_lock = threading.Lock()
_ready: set[str] = set()


@dataclass(frozen=True)
class Account:
    name: str
    # A Google account's row; None for the shared account.
    user_id: int | None

    @property
    def personal(self) -> bool:
        return self.user_id is not None


def _path() -> str:
    return os.environ.get("CHALKLINE_ACCOUNTS_DB") or str(_APP_DIR / ".local" / "accounts.sqlite3")


@contextmanager
def _db() -> Iterator[sqlite3.Connection]:
    """One short connection, in autocommit, closed after use."""
    connection = _connect()
    try:
        yield connection
    finally:
        connection.close()


def _connect() -> sqlite3.Connection:
    path = _path()
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5, isolation_level=None)
    connection.execute("PRAGMA foreign_keys=ON")
    if path not in _ready:
        with _lock:
            connection.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS users (
                  id INTEGER PRIMARY KEY,
                  google_sub TEXT UNIQUE NOT NULL,
                  email TEXT,
                  name TEXT NOT NULL,
                  created_at INTEGER NOT NULL,
                  seen_at INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                  token_hash TEXT PRIMARY KEY,
                  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                  name TEXT NOT NULL,
                  expires_at INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS sessions_user_expires
                  ON sessions (user_id, expires_at);
                CREATE TABLE IF NOT EXISTS progress (
                  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
                  data TEXT NOT NULL,
                  updated_at INTEGER NOT NULL
                );
                -- Spec 063: Premium periods, gift codes (hashed), what was redeemed, failures.
                CREATE TABLE IF NOT EXISTS premium_periods (
                  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
                  ends_at INTEGER NOT NULL,
                  updated_at INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS premium_codes (
                  code_hash TEXT PRIMARY KEY,
                  hint TEXT NOT NULL,
                  months INTEGER NOT NULL,
                  max_uses INTEGER NOT NULL,
                  uses INTEGER NOT NULL DEFAULT 0,
                  expires_at INTEGER,
                  disabled INTEGER NOT NULL DEFAULT 0,
                  note TEXT,
                  created_at INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS premium_redemptions (
                  id INTEGER PRIMARY KEY,
                  code_hash TEXT,
                  user_id INTEGER NOT NULL,
                  months INTEGER NOT NULL,
                  ends_at INTEGER NOT NULL,
                  at INTEGER NOT NULL,
                  note TEXT
                );
                CREATE INDEX IF NOT EXISTS premium_redemptions_code
                  ON premium_redemptions (code_hash, user_id);
                CREATE TABLE IF NOT EXISTS premium_failures (
                  key TEXT NOT NULL,
                  at INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS premium_failures_key ON premium_failures (key, at);
                -- Spec 065: what a Google account earned (once per item) and spent chalk on.
                CREATE TABLE IF NOT EXISTS reward_events (
                  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                  kind TEXT NOT NULL,
                  item TEXT NOT NULL,
                  at INTEGER NOT NULL,
                  xp INTEGER NOT NULL,
                  chalk INTEGER NOT NULL,
                  PRIMARY KEY (user_id, kind, item)
                );
                CREATE INDEX IF NOT EXISTS reward_events_user_at
                  ON reward_events (user_id, at);
                CREATE TABLE IF NOT EXISTS reward_unlocks (
                  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                  item TEXT NOT NULL,
                  what TEXT NOT NULL,
                  cost INTEGER NOT NULL,
                  at INTEGER NOT NULL,
                  PRIMARY KEY (user_id, item, what)
                );
                """
            )
            _ready.add(path)
    return connection


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _account() -> tuple[str, str]:
    return os.environ.get("STEPWISE_USER") or "admin", os.environ.get(
        "STEPWISE_PASSWORD"
    ) or "admin"


def check(name: str, password: str) -> bool:
    """Whether the name and password are the shared account's; both are compared in full."""
    user, word = _account()
    same_name = secrets.compare_digest(name.encode(), user.encode())
    same_word = secrets.compare_digest(password.encode(), word.encode())
    return same_name and same_word


def open_session(name: str, user_id: int | None = None) -> str:
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    with _db() as db:
        # Forgotten sessions are swept as new ones open.
        db.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
        db.execute(
            "INSERT INTO sessions (token_hash, user_id, name, expires_at) VALUES (?, ?, ?, ?)",
            (_hash(token), user_id, name, now + SESSION_SECONDS),
        )
    return token


def account_of(token: str | None) -> Account | None:
    if not token:
        return None
    with _db() as db:
        row = db.execute(
            "SELECT name, user_id FROM sessions WHERE token_hash = ? AND expires_at >= ?",
            (_hash(token), int(time.time())),
        ).fetchone()
    return Account(name=row[0], user_id=row[1]) if row else None


def name_of(token: str | None) -> str | None:
    account = account_of(token)
    return account.name if account else None


def close(token: str | None) -> None:
    if token:
        with _db() as db:
            db.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash(token),))


def google_user(sub: str, email: str | None, name: str) -> int:
    """The row of a Google account, made on its first sign-in; its name and email kept fresh."""
    now = int(time.time())
    with _db() as db:
        db.execute(
            """INSERT INTO users (google_sub, email, name, created_at, seen_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT (google_sub) DO UPDATE
               SET email = excluded.email, name = excluded.name, seen_at = excluded.seen_at""",
            (sub, email, name, now, now),
        )
        return db.execute("SELECT id FROM users WHERE google_sub = ?", (sub,)).fetchone()[0]


def profile_of(user_id: int) -> dict | None:
    """A Google account's name, email and first sign-in (unix seconds), for its own page."""
    with _db() as db:
        row = db.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    return dict(zip(("name", "email", "since"), row, strict=True)) if row else None


def progress_of(user_id: int) -> dict[str, str]:
    with _db() as db:
        row = db.execute("SELECT data FROM progress WHERE user_id = ?", (user_id,)).fetchone()
    if not row:
        return {}
    try:
        data = json.loads(row[0])
    except ValueError:
        return {}
    return {k: v for k, v in data.items() if k in PROGRESS_KEYS and isinstance(v, str)}


def save_progress(user_id: int, data: dict[str, str]) -> None:
    kept = {k: v for k, v in data.items() if k in PROGRESS_KEYS}
    text = json.dumps(kept, separators=(",", ":"))
    if len(text.encode()) > PROGRESS_BYTES:
        raise ValueError("progress too large")
    with _db() as db:
        db.execute(
            """INSERT INTO progress (user_id, data, updated_at) VALUES (?, ?, ?)
               ON CONFLICT (user_id) DO UPDATE
               SET data = excluded.data, updated_at = excluded.updated_at""",
            (user_id, text, int(time.time())),
        )


def reset() -> None:
    """Forgets every session, account and progress (tests)."""
    with _db() as db:
        db.execute("DELETE FROM sessions")
        db.execute("DELETE FROM progress")
        db.execute("DELETE FROM reward_events")
        db.execute("DELETE FROM reward_unlocks")
        db.execute("DELETE FROM users")
