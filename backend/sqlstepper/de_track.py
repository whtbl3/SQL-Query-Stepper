"""The Data Engineer track (spec 066): its questions, and checking an answer on the server.

The browser gets `datasets/de_track/catalog.json` (no answers). The answers and explanations
stay in `private/grading/de-track/answers.json`; both come from scripts/build_de_track.py.
"""

import json
from functools import cache
from pathlib import Path

from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "datasets/de_track/catalog.json"
ANSWERS = ROOT / "private/grading/de-track/answers.json"
# A first right answer: XP by level, and one chalk.
XP = {"Junior": 10, "Middle": 20, "Senior": 30}
CHALK = 1


def _stamp(path: Path) -> float:
    return path.stat().st_mtime if path.is_file() else 0.0


@cache
def _load(path: Path, stamp: float) -> dict:
    if not stamp:
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def catalog() -> dict:
    return _load(CATALOG, _stamp(CATALOG)) or {"schema_version": 1, "levels": [], "items": []}


def answers() -> dict:
    return _load(ANSWERS, _stamp(ANSWERS))


def item(item_id: str) -> dict:
    found = next((i for i in catalog()["items"] if i["id"] == item_id), None)
    if found is None or item_id not in answers():
        raise HTTPException(404, {"message": "No such question."})
    return found


def _permutation(value, size: int) -> list[int] | None:
    if not isinstance(value, list) or len(value) != size:
        return None
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in value):
        return None
    return value if sorted(value) == list(range(size)) else None


def check(item_id: str, body: dict) -> dict:
    """Whether an answer is right. Matching and ordering also say how many are in place;
    nothing says which ones, so the answer itself is never given away by a wrong try."""
    shown = item(item_id)
    key = answers()[item_id]
    kind = shown["kind"]
    if kind == "mcq":
        choice = body.get("choice")
        if not isinstance(choice, list) or not all(
            isinstance(c, int) and not isinstance(c, bool) and 0 <= c < len(shown["options"])
            for c in choice
        ):
            raise HTTPException(422, {"message": "Pick at least one option."})
        if not choice:
            raise HTTPException(422, {"message": "Pick at least one option."})
        return {"correct": sorted(set(choice)) == key["correct"]}
    if kind == "matching":
        pairs = _permutation(body.get("pairs"), len(shown["left"]))
        if pairs is None:
            raise HTTPException(422, {"message": "Pair every item once."})
        placed = sum(a == b for a, b in zip(pairs, key["pairs"], strict=True))
        return {"correct": placed == len(pairs), "placed": placed, "total": len(pairs)}
    if kind == "ordering":
        order = _permutation(body.get("order"), len(shown["steps"]))
        if order is None:
            raise HTTPException(422, {"message": "Place every step once."})
        placed = sum(a == b for a, b in zip(order, key["order"], strict=True))
        return {"correct": placed == len(order), "placed": placed, "total": len(order)}
    raise HTTPException(400, {"message": "This item is not a question."})


def answer(item_id: str) -> dict:
    """The answer and its explanation, for a viewer who solved or opened it."""
    item(item_id)
    key = answers()[item_id]
    return {k: v for k, v in key.items() if k != "kind"}
