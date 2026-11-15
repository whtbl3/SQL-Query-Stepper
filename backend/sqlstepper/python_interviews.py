"""Python interview problems (Interviews → Python): a public catalogue of classic problems,
graded like the course's programs, in the same sandbox, on private cases.

datasets/python_interviews/catalog.json holds what the browser may see (the brief, starter,
hints and the first case); private/grading/python-interviews/<id>/ holds every case and the
reference program, in the course's grading-file shape. Built by
scripts/build_python_interviews.py."""

import functools
import json

from sqlstepper.content_system import ROOT
from sqlstepper.python_contract import GradingFile
from sqlstepper.python_grading import grade_program, load_python_keys
from sqlstepper.quiz_grading import GradingError

CATALOG = ROOT / "datasets" / "python_interviews" / "catalog.json"
PRIVATE = ROOT / "private" / "grading" / "python-interviews"


@functools.lru_cache(maxsize=2)
def _catalog(stamp: int) -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    ids = [problem["id"] for problem in data["problems"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate Python interview IDs")
    return data


def catalog() -> dict:
    try:
        return _catalog(CATALOG.stat().st_mtime_ns)
    except (OSError, ValueError, KeyError):
        raise GradingError(
            "CONTENT_INVALID", "The Python interview problems are not valid.", 503
        ) from None


def keys() -> dict[str, GradingFile]:
    return load_python_keys(PRIVATE)


def _index() -> dict:
    """The catalogue in the shape the course's grader reads: one lesson per problem, holding
    one exercise with the same ID."""
    return {
        "lessons": [
            {"id": p["id"], "status": "published", "exercises": [{"id": p["id"]}]}
            for p in catalog()["problems"]
        ]
    }


def grade(problem_id: str, code: str, lang: str = "en") -> dict:
    return grade_program(_index(), keys(), problem_id, problem_id, code, lang)


def solution(problem_id: str) -> dict[str, str]:
    if not any(p["id"] == problem_id for p in catalog()["problems"]):
        raise GradingError("LESSON_NOT_FOUND", "Problem not found.", 404)
    key = keys().get(problem_id)
    entry = key.exercises.get(problem_id) if key else None
    if not entry:
        raise GradingError("GRADING_DATA_INVALID", "The Python grading data is not valid.", 503)
    code = (PRIVATE / problem_id / entry.reference_file).read_text(encoding="utf-8")
    return {"code": code, "explanation": entry.explanation_en.summary}


def check() -> list[str]:
    """Every problem has keys whose first case is its public example."""
    problems, found = [], keys()
    for p in catalog()["problems"]:
        key = found.get(p["id"])
        entry = key.exercises.get(p["id"]) if key else None
        if not entry:
            problems.append(f"{p['id']}: no grading keys")
            continue
        first = p["exercise"]["public_examples"][0]
        if (entry.cases[0].stdin, entry.cases[0].expected_stdout) != (
            first["stdin"],
            first["stdout"],
        ):
            problems.append(f"{p['id']}: the public example is not the first case")
    if set(found) - {p["id"] for p in catalog()["problems"]}:
        problems.append("keys for problems that are not in the catalogue")
    return problems
