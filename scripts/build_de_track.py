"""Build the Data Engineer track's questions (spec 066, phase 1).

    python3 scripts/build_de_track.py

Reads  scripts/de_track_questions.py
Writes datasets/de_track/catalog.json             what the browser may see: no answers
       private/grading/de-track/answers.json      the answers and explanations (server only)

Matching and ordering items are shuffled here, seeded by the item's id, so the browser never
receives them in the answer's order and a rebuild gives the same order.
"""

import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "datasets/de_track/catalog.json"
ANSWERS = ROOT / "private/grading/de-track/answers.json"
LEVELS = ("Junior", "Middle", "Senior")


def load():
    spec = importlib.util.spec_from_file_location(
        "de_track_questions", ROOT / "scripts/de_track_questions.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.QUESTIONS


def text(pair):
    en, vi = pair
    assert en.strip() and vi.strip(), pair
    return {"en": en, "vi": vi}


def shuffled(n: int, seed: str) -> list[int]:
    """A permutation of range(n) that is never the identity."""
    rng = random.Random(seed)
    order = list(range(n))
    while order == list(range(n)):
        rng.shuffle(order)
    return order


def build(q):
    problems = []
    if q["level"] not in LEVELS:
        problems.append(f"level {q['level']}")
    item = {
        "id": q["id"],
        "kind": q["kind"],
        "level": q["level"],
        "topic": q["topic"],
        "title": text(q["title"]),
        "prompt": text(q["prompt"]),
    }
    answer = {"kind": q["kind"], "explain": text(q["explain"])}
    if q["kind"] == "mcq":
        item["options"] = [text(o) for o in q["options"]]
        item["multiple"] = len(q["correct"]) > 1
        answer["correct"] = sorted(q["correct"])
        if len(q["options"]) != 4 or not q["correct"]:
            problems.append("an mcq needs 4 options and a right one")
        if any(c >= len(q["options"]) for c in q["correct"]):
            problems.append("a right option is out of range")
        if item["multiple"] and "Select all" not in q["prompt"][0]:
            problems.append("several right options, but the question does not say so")
    elif q["kind"] == "matching":
        left = [text(a) for a, _ in q["pairs"]]
        right = [text(b) for _, b in q["pairs"]]
        order = shuffled(len(right), q["id"])
        item["left"] = left
        item["right"] = [right[i] for i in order]
        # For each left item, the position of its partner among the shown right items.
        answer["pairs"] = [order.index(i) for i in range(len(left))]
    elif q["kind"] == "ordering":
        steps = [text(s) for s in q["steps"]]
        order = shuffled(len(steps), q["id"])
        item["steps"] = [steps[i] for i in order]
        # The shown steps' positions, in the right order.
        answer["order"] = [order.index(i) for i in range(len(steps))]
    else:
        problems.append(f"unknown kind {q['kind']}")
    return item, answer, problems


def main():
    questions = load()
    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids)), "duplicate ids"
    assert all(i.startswith("de-") for i in ids), "every id starts with de-"
    items, answers, failed = [], {}, False
    for q in questions:
        item, answer, problems = build(q)
        for p in problems:
            print(f"{q['id']}: {p}")
        failed |= bool(problems)
        items.append(item)
        answers[q["id"]] = answer
    if failed:
        print("Not written.")
        raise SystemExit(1)
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    ANSWERS.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(
        json.dumps(
            {"schema_version": 1, "levels": LEVELS, "items": items},
            ensure_ascii=False,
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )
    ANSWERS.write_text(
        json.dumps(answers, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(
        f"{len(items)} items -> {CATALOG.relative_to(ROOT)}, answers -> {ANSWERS.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    sys.exit(main())
