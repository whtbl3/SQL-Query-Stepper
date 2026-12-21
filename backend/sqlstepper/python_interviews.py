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
AUTHORED = PRIVATE.with_name("python-interviews-authored")


# Vietnamese titles and pattern lines (2026-12-02), shared with the SQL problems.
TITLES_VI = ROOT / "datasets" / "interview_cases" / "titles_vi.json"


def _stamp() -> int:
    try:
        return max(CATALOG.stat().st_mtime_ns, TITLES_VI.stat().st_mtime_ns)
    except OSError:
        return CATALOG.stat().st_mtime_ns


@functools.lru_cache(maxsize=2)
def _catalog(stamp: int) -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    try:
        names = json.loads(TITLES_VI.read_text(encoding="utf-8"))["cases"]
    except OSError:
        names = {}
    for problem in data["problems"]:
        found = names.get(problem["id"], {})
        if found.get("title"):
            problem["title_vi"] = found["title"]
        if found.get("pattern"):
            problem["pattern_vi"] = found["pattern"]
    ids = [problem["id"] for problem in data["problems"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate Python interview IDs")
    return data


def catalog() -> dict:
    try:
        base = _catalog(_stamp())
        additions = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(AUTHORED.glob("*/problem.json"))
        ]
        problems = [*base["problems"], *additions]
        if len({problem["id"] for problem in problems}) != len(problems):
            raise ValueError("Duplicate Python interview IDs")
        return {**base, "problems": problems}
    except (OSError, ValueError, KeyError):
        raise GradingError(
            "CONTENT_INVALID", "The Python interview problems are not valid.", 503
        ) from None


def keys() -> dict[str, GradingFile]:
    built = load_python_keys(PRIVATE)
    return built | load_python_keys(AUTHORED) if AUTHORED.is_dir() else built


def _folder(problem_id: str):
    authored = AUTHORED / problem_id
    return authored if authored.is_dir() else PRIVATE / problem_id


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
    code = (_folder(problem_id) / entry.reference_file).read_text(encoding="utf-8")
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


# --- Function-shaped problems (2026-11-27), as LeetCode and HackerRank run them -------------

SHOWN = 3  # the cases the brief shows; Run runs these, Submit runs every case


def _function_parts(problem_id: str):
    if not any(p["id"] == problem_id for p in catalog()["problems"]):
        raise GradingError("LESSON_NOT_FOUND", "Problem not found.", 404)
    key = keys().get(problem_id)
    entry = key.exercises.get(problem_id) if key else None
    folder = _folder(problem_id)
    try:
        driver = (folder / "driver.py").read_text(encoding="utf-8")
        meta = json.loads((folder / "calls.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        entry = None
    if not entry:
        raise GradingError("GRADING_DATA_INVALID", "The Python grading data is not valid.", 503)
    return entry, driver, meta


def _problem_line(stderr: str) -> str:
    """The error as a learner reads it: where in their code, then what went wrong."""
    lines = [line for line in stderr.strip().splitlines() if line.strip()]
    if not lines:
        return ""
    where = [line.strip() for line in lines if 'File "solution.py"' in line]
    last = lines[-1].strip()
    if where:
        number = where[-1].split("line ")[-1].split(",")[0]
        return f"{last} (line {number})"
    return last


def run_function(problem_id: str, code: str, submit: bool = False, reveal: bool = False) -> dict:
    """Run the learner's function on the shown cases (Run) or every case (Submit)."""
    from sqlstepper import python_driver
    from sqlstepper.python_grading import same_output
    from sqlstepper.python_runner import SandboxUnavailable, run_python

    entry, driver, meta = _function_parts(problem_id)
    name, params, results = meta["name"], meta["params"], meta["results"]
    program = python_driver.program(code, driver, name)
    cases = entry.cases if submit else entry.cases[:SHOWN]
    reports, verdict = [], "accepted"
    for number, case in enumerate(cases):
        try:
            ran = run_python(program, case.stdin)
        except SandboxUnavailable:
            return {
                "status": "unavailable",
                "message": "Running is not available right now. Try again in a moment.",
                "cases": reports,
            }
        call, stderr = python_driver.report(ran.stderr)
        passed = ran.status == "ok" and same_output(ran.stdout, case.expected_stdout, entry)
        report: dict = {"case": number + 1, "shown": number < SHOWN, "passed": passed}
        # A hidden case says only that it failed and how (2026-11-27): its input stays hidden.
        # Spec 065: opened with chalk, or solved, a hidden case shows as a shown one does.
        if number < SHOWN or reveal:
            report.update(
                args=dict(zip(params, call["args"], strict=False)) if call else None,
                output=call["result"] if call else None,
                expected=results[number],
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
    passed = sum(item["passed"] for item in reports)
    label = {
        "accepted": "Accepted",
        "wrong_answer": "Wrong Answer",
        "runtime_error": "Runtime Error",
        "time_limit": "Time Limit Exceeded",
    }[verdict]
    total = len(entry.cases) if submit else len(cases)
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


def function_solution(problem_id: str) -> dict[str, str]:
    """The reference function (not the hidden driver), with its explanation."""
    entry, _driver, _meta = _function_parts(problem_id)
    code = (_folder(problem_id) / "reference_function.py").read_text(encoding="utf-8")
    return {"code": code, "explanation": entry.explanation_en.summary}
