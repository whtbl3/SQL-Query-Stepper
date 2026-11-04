"""Sign-in for one local account (spec 043).

The account's name and password come from the environment (`STEPWISE_USER`,
`STEPWISE_PASSWORD`), admin / admin when unset. A correct sign-in opens a session: a random
token kept in this process's memory, sent to the browser as an HTTP-only cookie. A server
restart closes every session, which is fine for one learner on one machine.
"""

import os
import secrets
import threading

COOKIE = "stepwise_session"
# A readable hint of who signed in, so the page can open at once; it proves nothing: the
# API trusts only the HTTP-only session cookie.
HINT = "stepwise_user"

_sessions: dict[str, str] = {}
_lock = threading.Lock()


def _account() -> tuple[str, str]:
    return os.environ.get("STEPWISE_USER") or "admin", os.environ.get(
        "STEPWISE_PASSWORD"
    ) or "admin"


def check(name: str, password: str) -> bool:
    """Whether the name and password are the account's; both are compared in full."""
    user, word = _account()
    same_name = secrets.compare_digest(name.encode(), user.encode())
    same_word = secrets.compare_digest(password.encode(), word.encode())
    return same_name and same_word


def open_session(name: str) -> str:
    token = secrets.token_urlsafe(32)
    with _lock:
        _sessions[token] = name
    return token


def name_of(token: str | None) -> str | None:
    if not token:
        return None
    with _lock:
        return _sessions.get(token)


def close(token: str | None) -> None:
    if token:
        with _lock:
            _sessions.pop(token, None)


def reset() -> None:
    """Closes every session (tests)."""
    with _lock:
        _sessions.clear()
