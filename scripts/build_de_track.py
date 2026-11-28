"""Build the Data Engineer track's questions (spec 066, phase 1).

    python3 scripts/build_de_track.py

Reads  scripts/de_track_questions.py
Writes datasets/de_track/catalog.json             what the browser may see: no answers
       private/grading/de-track/answers.json      the answers and explanations (server only)

Matching and ordering items are shuffled here, seeded by the item's id, so the browser never
receives them in the answer's order and a rebuild gives the same order.
"""

import ast
import importlib.util
import json
import random
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from sqlstepper import python_driver  # noqa: E402
CATALOG = ROOT / "datasets/de_track/catalog.json"
ANSWERS = ROOT / "private/grading/de-track/answers.json"
LEVELS = ("Junior", "Middle", "Senior")


SHOWN = 3  # the cases a streaming problem shows; Run runs these, Submit every case
SLOW = 1.0  # seconds here; the server's sandbox allows 3 s


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load():
    return _module("de_track_questions").QUESTIONS + _module("de_track_streams").STREAMS


def driver_of(name: str) -> str:
    # No import statement: the learner's function is all the starter holds.
    return (
        'args = __import__("json").loads(input())\n'
        f"result = {name}(*args)\n"
        'print(__import__("json").dumps(result, sort_keys=True))\n'
    )


def run_reference(function: str, name: str, stdin: str) -> tuple[str, dict | None, float]:
    """The reference inside the same driver the server uses: (stdout, the recorded call, s)."""
    program = python_driver.program(function, driver_of(name), name)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "main.py"
        path.write_text(program, encoding="utf-8")
        start = time.perf_counter()
        done = subprocess.run(
            [sys.executable, "-I", str(path)],
            input=stdin, text=True, capture_output=True, timeout=20, cwd=folder,
        )
        took = time.perf_counter() - start
    call, stderr = python_driver.report(done.stderr)
    if done.returncode != 0:
        raise RuntimeError(stderr[-500:])
    return done.stdout, call, took


def build_stream(q):
    """A streaming problem: the function's signature, three shown cases, every case private."""
    problems = []
    function = textwrap.dedent(q["function"]).strip() + "\n"
    node = next(n for n in ast.parse(function).body if isinstance(n, ast.FunctionDef))
    name, params = node.name, [a.arg for a in node.args.args]
    header = function.splitlines()[0]
    cases, examples = [], []
    for number, args in enumerate(q["cases"]):
        stdin = json.dumps(args) + "\n"
        try:
            stdout, call, took = run_reference(function, name, stdin)
        except RuntimeError as error:
            problems.append(f"case {number + 1}: the reference failed: {error}")
            continue
        if took > SLOW:
            problems.append(f"case {number + 1}: the reference took {took:.2f} s")
        result = json.loads(stdout)
        if number == 0 and result != json.loads(json.dumps(q["first"])):
            problems.append(f"the first case gives {result}, not {q['first']}")
        cases.append({"stdin": stdin, "expected": stdout.strip()})
        if number < SHOWN and call:
            examples.append(
                {"args": dict(zip(params, call["args"], strict=False)), "expected": call["result"]}
            )
    if len(q["cases"]) < SHOWN + 1:
        problems.append("a streaming problem needs at least one hidden case")
    outputs = [c["expected"] for c in cases]
    if len(set(outputs)) < len(outputs):
        problems.append("two cases give the same output")
    item = {
        "id": q["id"],
        "kind": "streaming",
        "level": q["level"],
        "topic": q["topic"],
        "title": text(q["title"]),
        "prompt": text(q["prompt"]),
        "function": {"name": name, "params": params, "signature": header},
        "starter": f"{header}\n    # TODO: return one output table per batch\n    return []\n",
        "examples": examples,
        "hints": {"en": list(q["hints"][0]), "vi": list(q["hints"][1])},
    }
    answer = {
        "kind": "streaming",
        "explain": text(q["explain"]),
        "reference": function,
        "name": name,
        "driver": driver_of(name),
        "cases": cases,
    }
    return item, answer, problems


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
    if q["kind"] == "streaming":
        return build_stream(q)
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
    # The browser prices answers by id: a streaming problem's starts with de-stream-.
    assert all(
        (q["kind"] == "streaming") == q["id"].startswith("de-stream-") for q in questions
    ), "streaming ids, and only they, start with de-stream-"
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
