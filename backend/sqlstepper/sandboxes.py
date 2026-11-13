"""One Sandbox database per browser (2026-11-12, hosting for a class).

The Sandbox's tables used to live in one DuckDB connection for everybody: a table one
learner added or dropped changed everyone's Sandbox. Each browser now gets its own engine,
found by an HTTP-only cookie the server sets on the first request. Engines left alone for
IDLE_SECONDS are closed, and at most MAX_ENGINES are kept (the least recently used goes
first), so memory stays bounded however many people come by. Nothing is kept on disk: a
server restart, like an idle timeout, gives the learner a fresh, empty Sandbox, and the
page loads the sample tables again.
"""

import secrets
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field

from sqlstepper.engine import Engine

COOKIE = "chalkline_sandbox"
IDLE_SECONDS = 30 * 60
MAX_ENGINES = 200


@dataclass
class Sandbox:
    engine: Engine
    # One request at a time on a connection; different learners run side by side.
    lock: threading.RLock = field(default_factory=threading.RLock)
    used: float = field(default_factory=time.monotonic)


_sandboxes: OrderedDict[str, Sandbox] = OrderedDict()
_lock = threading.Lock()


def new_id() -> str:
    return secrets.token_urlsafe(24)


def valid_id(value: str | None) -> bool:
    """A cookie value new_id could have made (URL-safe base64), nothing longer."""
    if value is None or not 16 <= len(value) <= 64:
        return False
    return value.replace("-", "").replace("_", "").isalnum()


def _close(box: Sandbox) -> None:
    # A request still running on it keeps its lock; close once it is done.
    with box.lock:
        box.engine.con.close()


def get(sandbox_id: str) -> Sandbox:
    """The browser's Sandbox, made on first use; closes the ones left idle."""
    now = time.monotonic()
    closing: list[Sandbox] = []
    with _lock:
        while _sandboxes:
            oldest_id, oldest = next(iter(_sandboxes.items()))
            if now - oldest.used < IDLE_SECONDS and len(_sandboxes) < MAX_ENGINES:
                break
            if oldest_id == sandbox_id:
                break
            closing.append(_sandboxes.pop(oldest_id))
        box = _sandboxes.get(sandbox_id)
        if box is None:
            engine = Engine()
            # A learner's tables are small (1 MB per load); one query cannot take the host.
            engine.con.execute("SET memory_limit = '256MB'")
            engine.con.execute("SET threads = 1")
            box = _sandboxes[sandbox_id] = Sandbox(engine)
        box.used = now
        _sandboxes.move_to_end(sandbox_id)
    for old in closing:
        _close(old)
    return box


def count() -> int:
    with _lock:
        return len(_sandboxes)


def reset() -> None:
    """Closes every Sandbox (tests)."""
    with _lock:
        boxes = list(_sandboxes.values())
        _sandboxes.clear()
    for box in boxes:
        _close(box)
