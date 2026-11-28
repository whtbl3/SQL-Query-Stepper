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
    if item(item_id)["kind"] == "streaming":
        return stream_solution(item_id)
    key = answers()[item_id]
    return {k: v for k, v in key.items() if k != "kind"}


# --- Streaming problems (phase 2): the learner's function fed micro-batches ---------------

SHOWN = 3
# A first solve, by level: (XP, chalk), as an interview problem's.
STREAM_REWARD = {"Junior": (20, 2), "Middle": (30, 3), "Senior": (50, 5)}


def _same(stdout: str, expected: str) -> bool:
    try:
        return json.loads(stdout) == json.loads(expected)
    except ValueError:
        return False


def run_stream(item_id: str, code: str, submit: bool = False, reveal: bool = False) -> dict:
    """Run the learner's function on the shown cases (Run) or every case (Submit), in the
    sandbox, the way the Python interview problems run. A hidden case says only that it
    failed and how, unless chalk opened the hidden tests (spec 065)."""
    from sqlstepper import python_driver
    from sqlstepper.python_interviews import _problem_line
    from sqlstepper.python_runner import SandboxUnavailable, run_python

    shown = item(item_id)
    if shown["kind"] != "streaming":
        raise HTTPException(400, {"message": "This item is not a streaming problem."})
    key = answers()[item_id]
    params = shown["function"]["params"]
    program = python_driver.program(code, key["driver"], key["name"])
    cases = key["cases"] if submit else key["cases"][:SHOWN]
    reports, verdict = [], "accepted"
    for number, case in enumerate(cases):
        try:
            ran = run_python(program, case["stdin"])
        except SandboxUnavailable:
            return {
                "status": "unavailable",
                "message": "Running is not available right now. Try again in a moment.",
                "cases": reports,
            }
        call, stderr = python_driver.report(ran.stderr)
        passed = ran.status == "ok" and _same(ran.stdout, case["expected"])
        report: dict = {"case": number + 1, "shown": number < SHOWN, "passed": passed}
        if number < SHOWN or reveal:
            expected = shown["examples"][number]["expected"] if number < SHOWN else None
            report.update(
                args=dict(zip(params, call["args"], strict=False)) if call else None,
                output=call["result"] if call else None,
                expected=expected or case["expected"],
                stdout=call["stdout"] if call else "",
            )
        if ran.status == "timeout":
            report["error"] = "Time Limit Exceeded: the function ran longer than 3 seconds."
        elif ran.status == "memory":
            report["error"] = "Memory Limit Exceeded."
        elif ran.status == "output_limit":
            report["error"] = "Output Limit Exceeded: the function printed too much."
        elif ran.status != "ok":
            report["error"] = _problem_line(stderr) or "Runtime Error"
        reports.append(report)
        if not passed and verdict == "accepted":
            verdict = (
                "time_limit"
                if ran.status == "timeout"
                else "runtime_error"
                if "error" in report
                else "wrong_answer"
            )
            if submit:
                break
    passed = sum(r["passed"] for r in reports)
    label = {
        "accepted": "Accepted",
        "wrong_answer": "Wrong Answer",
        "runtime_error": "Runtime Error",
        "time_limit": "Time Limit Exceeded",
    }[verdict]
    total = len(key["cases"]) if submit else len(cases)
    return {
        "status": "correct" if verdict == "accepted" else "incorrect",
        "verdict": label,
        "message": f"{passed} / {total} test cases passed"
        if verdict == "accepted" or not submit
        else f"{label} on test case {reports[-1]['case']} of {total}",
        "submitted": submit,
        "passed": passed,
        "total": total,
        "cases": reports,
    }


def stream_solution(item_id: str) -> dict:
    """The reference function and its explanation (PythonSolution's shape)."""
    shown = item(item_id)
    if shown["kind"] != "streaming":
        raise HTTPException(400, {"message": "This item is not a streaming problem."})
    key = answers()[item_id]
    return {"code": key["reference"], "explanation": key["explain"]}
