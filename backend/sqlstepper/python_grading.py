"""Server grading of the Python course: submitted programs run on private cases in the
sandbox. The public index and grade response omit answers; a separate explicit request
reveals one reference program and its explanation. Hidden cases and quiz keys stay private."""

import functools
import json
from pathlib import Path

from pydantic import ValidationError

from sqlstepper.content_system import ROOT, unique_json
from sqlstepper.python_content import CONTENT, load_python
from sqlstepper.python_contract import ExerciseKey, GradingFile
from sqlstepper.python_runner import RunResult, SandboxUnavailable, run_python
from sqlstepper.quiz_grading import GradingError, PrivateKeys

GRADING_DIR = ROOT / "private" / "grading" / "python"


def _revision(*roots: Path) -> tuple:
    files = sorted(path for root in roots for path in root.rglob("*") if path.is_file())
    return tuple((str(path), path.stat().st_mtime_ns, path.stat().st_size) for path in files)


@functools.lru_cache(maxsize=2)
def _published(revision: tuple) -> dict:
    return load_python()[0]


def published_python() -> dict:
    try:
        return _published(_revision(CONTENT))
    except (OSError, ValueError):
        raise GradingError("CONTENT_INVALID", "The Python lessons are not valid.", 503) from None


@functools.lru_cache(maxsize=2)
def _keys(revision: tuple, directory: str) -> dict[str, GradingFile]:
    found: dict[str, GradingFile] = {}
    for path in sorted(Path(directory).glob("*/grading.json")):
        raw = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json)
        key = GradingFile.model_validate(raw)
        if key.lesson_id != path.parent.name or key.lesson_id in found:
            raise ValueError(f"{path}: lesson_id must be its folder's name")
        for exercise in key.exercises.values():
            if not (path.parent / exercise.reference_file).is_file():
                raise ValueError(f"{path}: missing {exercise.reference_file}")
        found[key.lesson_id] = key
    return found


def load_python_keys(directory: Path = GRADING_DIR) -> dict[str, GradingFile]:
    try:
        return _keys(_revision(directory), str(directory))
    except (OSError, ValueError, ValidationError):
        raise GradingError(
            "GRADING_DATA_INVALID", "The Python grading data is not valid.", 503
        ) from None


def check_keys(index: dict, keys: dict[str, GradingFile]) -> list[str]:
    """Every published lesson has keys for exactly its activities, and each exercise's public
    example is its first case; returns the problems found (empty when all fit)."""
    problems = []
    for lesson in index["lessons"]:
        key = keys.get(lesson["id"])
        if not key:
            problems.append(f"{lesson['id']}: no grading keys")
            continue
        if set(key.exercises) != {e["id"] for e in lesson["exercises"]}:
            problems.append(f"{lesson['id']}: exercise keys differ from exercises.json")
        if set(key.quizzes) != {q["id"] for q in lesson["quizzes"]}:
            problems.append(f"{lesson['id']}: quiz keys differ from quizzes.json")
        for exercise in lesson["exercises"]:
            entry = key.exercises.get(exercise["id"])
            first = exercise["public_examples"][0]
            if entry and (
                entry.cases[0].stdin != first["stdin"]
                or entry.cases[0].expected_stdout != first["stdout"]
            ):
                problems.append(f"{exercise['id']}: the public example is not the first case")
    return problems


def quiz_keys(index: dict, keys: dict[str, GradingFile]) -> PrivateKeys:
    """The Python quiz keys in the shape the shared quiz grading reads."""
    return PrivateKeys(
        schema_version=1,
        purpose="Python course quiz keys (spec 061)",
        lessons={
            lesson["id"]: keys[lesson["id"]].quizzes
            for lesson in index["lessons"]
            if lesson["id"] in keys and keys[lesson["id"]].quizzes
        },
    )


def same_output(actual: str, expected: str, key: ExerciseKey) -> bool:
    rule = key.comparison
    if rule.normalize_crlf:
        actual, expected = actual.replace("\r\n", "\n"), expected.replace("\r\n", "\n")
    if rule.trim_spaces:
        actual = "\n".join(line.rstrip() for line in actual.split("\n"))
        expected = "\n".join(line.rstrip() for line in expected.split("\n"))
    if rule.ignore_final_newline:
        actual, expected = actual.rstrip("\n"), expected.rstrip("\n")
    return actual == expected


ERROR_LINES = 12


def _last_lines(text: str) -> str:
    return "\n".join(text.rstrip("\n").split("\n")[-ERROR_LINES:])


def _failure(result: RunResult, english: bool) -> str:
    if result.status == "timeout":
        return (
            "ran out of time (an endless loop, or waiting for input that never comes)"
            if english
            else "chạy quá thời gian (vòng lặp không dừng, hoặc chờ dữ liệu không có)"
        )
    if result.status == "output_limit":
        return "printed too much output" if english else "in ra quá nhiều"
    if result.status == "memory":
        return "used too much memory" if english else "dùng quá nhiều bộ nhớ"
    if result.status == "error":
        error = result.stderr.strip().split("\n")[-1] if result.stderr.strip() else ""
        return (f"stopped with an error: {error}" if english else f"dừng vì lỗi: {error}").strip()
    return "printed something else" if english else "in ra kết quả khác"


def grade_program(
    index: dict,
    keys: dict[str, GradingFile],
    lesson_id: str,
    exercise_id: str,
    code: str,
    lang: str = "vi",
    runner=run_python,
) -> dict:
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or lesson["status"] != "published":
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    if not any(e["id"] == exercise_id for e in lesson["exercises"]):
        raise GradingError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
    key = keys.get(lesson_id)
    entry = key.exercises.get(exercise_id) if key else None
    if not entry:
        raise GradingError("GRADING_DATA_INVALID", "The Python grading data is not valid.", 503)
    english = lang == "en"
    cases = []
    for number, case in enumerate(entry.cases):
        try:
            result = runner(code, case.stdin)
        except SandboxUnavailable:
            return {
                "status": "unavailable",
                "message": "Grading is not available right now. Run your program to check it."
                if english
                else "Hiện chưa chấm được. Hãy bấm Run để tự kiểm tra.",
                "cases": cases,
            }
        passed = result.status == "ok" and same_output(result.stdout, case.expected_stdout, entry)
        shown = number == 0  # the public example: its input and output are in the brief
        report: dict = {"public": shown, "passed": passed}
        if not passed:
            report["reason"] = _failure(result, english)
        if shown:
            report.update(
                stdin=case.stdin,
                expected=case.expected_stdout,
                stdout=result.stdout,
                stderr=_last_lines(result.stderr),
            )
        cases.append(report)
        if not passed:
            label = (
                ("The example" if shown else f"Hidden test {number}")
                if english
                else ("Ví dụ mẫu" if shown else f"Ca kiểm tra ẩn {number}")
            )
            return {
                "status": "incorrect",
                "message": f"{label} {report['reason']}.",
                "cases": cases,
            }
    summary = (entry.explanation_en if english else entry.explanation).summary
    return {"status": "correct", "message": summary, "cases": cases}


def reference_code(lesson_id: str, key: GradingFile, exercise_id: str) -> str:
    entry = key.exercises[exercise_id]
    return (GRADING_DIR / lesson_id / entry.reference_file).read_text(encoding="utf-8")


def program_solution(
    index: dict,
    keys: dict[str, GradingFile],
    lesson_id: str,
    exercise_id: str,
    lang: str = "vi",
) -> dict[str, str]:
    """Return one worked answer on request, without exposing tests or quiz keys."""
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or lesson["status"] != "published":
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    if not any(item["id"] == exercise_id for item in lesson["exercises"]):
        raise GradingError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
    key = keys.get(lesson_id)
    entry = key.exercises.get(exercise_id) if key else None
    if not entry:
        raise GradingError("GRADING_DATA_INVALID", "The Python grading data is not valid.", 503)
    explanation = entry.explanation_en if lang == "en" else entry.explanation
    return {
        "code": reference_code(lesson_id, key, exercise_id),
        "explanation": explanation.summary,
    }
