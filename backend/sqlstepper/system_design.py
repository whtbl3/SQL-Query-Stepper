"""System Design (spec 067): its nodes and questions, and grading an answer on the server.

The browser gets `datasets/system/catalog.json` (no answers). The answers stay in
`private/grading/system/answers.json`; both come from scripts/build_system.py. A submitted
answer, right or wrong, comes back with the whole explanation: this is practice, and the
point of a wrong try is to read why it fails.
"""

import json
from functools import cache
from pathlib import Path

from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "datasets/system/catalog.json"
ANSWERS = ROOT / "private/grading/system/answers.json"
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
    return _load(CATALOG, _stamp(CATALOG)) or {"schema_version": 1, "nodes": [], "items": []}


def answers() -> dict:
    return _load(ANSWERS, _stamp(ANSWERS))


def item(item_id: str) -> dict:
    found = next((i for i in catalog()["items"] if i["id"] == item_id), None)
    if found is None or item_id not in answers():
        raise HTTPException(404, {"message": "No such question."})
    return found


def _indices(value, size: int) -> list[int] | None:
    if not isinstance(value, list):
        return None
    if not all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v < size for v in value):
        return None
    return value


def _permutation(value, size: int) -> list[int] | None:
    found = _indices(value, size)
    return found if found is not None and sorted(found) == list(range(size)) else None


def grade(item_id: str, body: dict) -> dict:
    """The verdict, a score from 0 to 1, and the full answer to read."""
    shown = item(item_id)
    key = answers()[item_id]
    kind = shown["kind"]
    if kind in ("single", "multi"):
        choice = _indices(body.get("choice"), len(shown["options"]))
        if not choice:
            raise HTTPException(422, {"message": "Pick at least one option."})
        picked, right = set(choice), set(key["correct"])
        if kind == "single" and len(picked) != 1:
            raise HTTPException(422, {"message": "Pick one option."})
        # Multi: each right pick counts, each wrong pick takes one away; never below zero.
        score = max(0, len(picked & right) - len(picked - right)) / len(right)
        verdict = {"correct": picked == right, "score": round(score, 3)}
    elif kind == "ordering":
        order = _permutation(body.get("order"), len(shown["steps"]))
        if order is None:
            raise HTTPException(422, {"message": "Place every step once."})
        position = {step: at for at, step in enumerate(order)}
        held = [position[a] < position[b] for a, b in key["must"]]
        verdict = {
            "correct": all(held),
            "score": round(sum(held) / len(held), 3),
            # Which of the must-hold pairs the learner broke, in shown indices.
            "broken": [pair for pair, ok in zip(key["must"], held, strict=True) if not ok],
        }
    elif kind == "matching":
        pairs = _permutation(body.get("pairs"), len(shown["left"]))
        if pairs is None:
            raise HTTPException(422, {"message": "Pair every item once."})
        placed = [a == b for a, b in zip(pairs, key["solution"], strict=True)]
        verdict = {"correct": all(placed), "score": round(sum(placed) / len(placed), 3)}
    else:
        raise HTTPException(400, {"message": "This item is not a question."})
    return {**verdict, "answer": {k: v for k, v in key.items() if k != "kind"}}
