"""Author-only Python Interview drafts. Publish an entire problem directory atomically."""

import json
import keyword
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import yaml
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

from sqlstepper import authoring, python_driver, python_interviews, python_runner
from sqlstepper.authoring_api import _author
from sqlstepper.python_contract import GradingFile

router = APIRouter(prefix="/api/authoring/python", tags=["authoring"])
TEMPLATE = authoring.ROOT / "datasets/python_interviews/authoring/TEMPLATE.yaml"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Bilingual(Strict):
    vi: str = Field(min_length=1)
    en: str = Field(min_length=1)


class TestCase(Strict):
    name: str = Field(min_length=1)
    args: list[JsonValue]
    expected: JsonValue


class Draft(Strict):
    id: str = Field(pattern=r"^pyi-[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=64)
    title: Bilingual
    topic: str = Field(min_length=1)
    pattern: str = Field(min_length=1)
    difficulty: Literal["Easy", "Medium", "Hard"]
    minutes: int = Field(ge=5, le=60)
    description: Bilingual
    function: str = Field(min_length=1, max_length=64)
    parameters: list[str] = Field(max_length=20)
    starter: str = Field(min_length=1, max_length=20_000)
    solution: str = Field(min_length=1, max_length=20_000)
    hints: list[str] = Field(default_factory=list)
    explanation: Bilingual
    tests: list[TestCase] = Field(min_length=1, max_length=20)


class Source(BaseModel):
    yaml: str = Field(min_length=1, max_length=131_072)


class CodeSource(BaseModel):
    yaml: str = Field(min_length=1, max_length=131_072)
    code: str = Field(min_length=1, max_length=20_000)


def _driver(draft: Draft) -> str:
    """Trusted driver that decodes JSON args, calls the configured function, and prints JSON."""
    return (
        "import json, sys\n"
        f"value = {draft.function}(*json.loads(sys.stdin.readline()))\n"
        'sys.stdout.write(json.dumps(value, sort_keys=True, allow_nan=False) + "\\n")\n'
    )


def _validate_meta(draft: Draft) -> None:
    names = [draft.function, *draft.parameters]
    if any(not name.isidentifier() or keyword.iskeyword(name) for name in names):
        raise _fail("function and parameters must be Python identifiers")
    if len(set(draft.parameters)) != len(draft.parameters):
        raise _fail("parameters must be unique")
    if len({test.name for test in draft.tests}) != len(draft.tests):
        raise _fail("test names must be unique")
    for test in draft.tests:
        if len(test.args) != len(draft.parameters):
            raise _fail(f"{test.name}: expected {len(draft.parameters)} arguments")
        try:
            _json(test.args)
            _json(test.expected)
        except (TypeError, ValueError) as error:
            raise _fail(f"{test.name}: arguments and expected result must be valid JSON") from error


def _run_code(draft: Draft, code: str) -> list[dict]:
    _validate_meta(draft)
    _signature(draft, code, "solution")
    driver = _driver(draft)
    program = python_driver.program(code, driver, draft.function)
    reports = []
    for test in draft.tests:
        stdin, stdout = _json(test.args) + "\n", _json(test.expected) + "\n"
        try:
            result = python_runner.run_python(program, stdin)
            call, stderr = python_driver.report(result.stderr)
        except python_runner.SandboxUnavailable as error:
            raise HTTPException(503, {"problems": ["Python runner is unavailable."]}) from error
        passed = result.status == "ok" and result.stdout == stdout and call is not None
        report: dict = {"name": test.name, "passed": passed}
        if not passed:
            reason = python_interviews._problem_line(stderr) or (
                result.status
                if result.status != "ok"
                else (
                    f"got {result.stdout.strip() or '<empty>'}, expected {stdout.strip()}"
                )
            )
            report["error"] = reason
        reports.append(report)
    return reports


def _fail(message, **extra):
    return HTTPException(422, {"problems": [message], **extra})


def _json(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def _read(text):
    try:
        return Draft.model_validate(yaml.safe_load(text))
    except yaml.YAMLError as error:
        raise _fail(str(error)) from error
    except ValidationError as error:
        raise HTTPException(
            422,
            {
                "problems": [
                    f"{'.'.join(map(str, item['loc']))}: {item['msg']}"
                    for item in error.errors(include_url=False)
                ]
            },
        ) from error


def _signature(draft, code, field):
    try:
        params = python_driver.parameters(code, draft.function)
    except (SyntaxError, StopIteration) as error:
        raise _fail(
            f"{field}: define {draft.function} as a Python function ({error or 'missing function'})"
        ) from error
    if params != draft.parameters:
        raise _fail(f"{field}: parameters must be {', '.join(draft.parameters)}")


def _prepare(draft):
    _validate_meta(draft)
    _signature(draft, draft.starter, "starter")
    _signature(draft, draft.solution, "solution")
    driver = _driver(draft)
    program = python_driver.program(draft.solution, driver, draft.function)
    starter = python_driver.program(draft.starter, driver, draft.function)
    calls, cases, reports = [], [], []
    starter_passes = True
    for test in draft.tests:
        stdin, stdout = _json(test.args) + "\n", _json(test.expected) + "\n"
        try:
            result = python_runner.run_python(program, stdin)
            call, stderr = python_driver.report(result.stderr)
        except python_runner.SandboxUnavailable as error:
            raise HTTPException(503, {"problems": ["Python runner is unavailable."]}) from error
        passed = result.status == "ok" and result.stdout == stdout and call is not None
        reports.append({"name": test.name, "passed": passed})
        if not passed:
            reason = python_interviews._problem_line(stderr) or (
                result.status
                if result.status != "ok"
                else "output differs from the expected result"
            )
            raise _fail(f"{test.name}: {reason}", tests=reports)
        calls.append(call)
        cases.append({"stdin": stdin, "expected_stdout": stdout})
        if starter_passes:
            try:
                trial = python_runner.run_python(starter, stdin)
            except python_runner.SandboxUnavailable as error:
                raise HTTPException(503, {"problems": ["Python runner is unavailable."]}) from error
            starter_passes = trial.status == "ok" and trial.stdout == stdout
    if starter_passes:
        raise _fail("starter: the starter already solves every test")
    return driver, calls, cases, reports


def _ensure_new(draft):
    if (python_interviews.AUTHORED / draft.id).exists() or any(
        item["id"] == draft.id for item in python_interviews.catalog()["problems"]
    ):
        raise _fail(f"{draft.id}: a published problem already uses this ID")


def _write(draft, text, driver, calls, cases):
    pid = draft.id
    published_at = datetime.now(UTC).isoformat()
    examples = [
        {"args": dict(zip(draft.parameters, call["args"], strict=True)), "expected": call["result"]}
        for call in calls[: python_interviews.SHOWN]
    ]
    first = cases[0]
    problem = {
        "id": pid,
        "published_at": published_at,
        "title": draft.title.en,
        "title_vi": draft.title.vi,
        "topic": draft.topic,
        "pattern": draft.pattern,
        "difficulty": draft.difficulty,
        "minutes": draft.minutes,
        "description_vi": draft.description.vi,
        "function": {
            "name": draft.function,
            "params": draft.parameters,
            "signature": f"def {draft.function}({', '.join(draft.parameters)}):",
        },
        "examples": examples,
        "exercise": {
            "id": pid,
            "type": "python_code",
            "title": draft.title.en,
            "instructions": draft.description.en,
            "difficulty": draft.difficulty.lower(),
            "starter_code": draft.starter + "\n",
            "hints": draft.hints,
            "validation": {"mode": "stdout"},
            "stdin": first["stdin"],
            "public_examples": [{"stdin": first["stdin"], "stdout": first["expected_stdout"]}],
        },
    }
    grading = GradingFile.model_validate(
        {
            "schema_version": 1,
            "lesson_id": pid,
            "exercises": {
                pid: {
                    "mode": "stdout",
                    "reference_file": "reference_solution.py",
                    "cases": cases,
                    "comparison": {
                        "normalize_crlf": True,
                        "ignore_final_newline": False,
                        "trim_spaces": True,
                    },
                    "explanation": {"summary": draft.explanation.vi},
                    "explanation_en": {"summary": draft.explanation.en},
                }
            },
            "quizzes": {},
        }
    )
    root = python_interviews.AUTHORED
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        stage = Path(tmp) / pid
        stage.mkdir()
        files = {
            "source.yaml": text,
            "reference_function.py": draft.solution + "\n",
            "reference_solution.py": python_driver.program(draft.solution, driver, draft.function),
            "driver.py": driver,
            "calls.json": _json(
                {
                    "name": draft.function,
                    "params": draft.parameters,
                    "results": [call["result"] for call in calls],
                }
            ),
            "grading.json": grading.model_dump_json(),
            "problem.json": _json(problem),
        }
        for name, value in files.items():
            (stage / name).write_text(value, encoding="utf-8")
        stage.rename(root / pid)
    return {"id": pid, "topic": draft.topic, "published_at": published_at}


@router.get("/template")
def template(request: Request):
    _author(request)
    return {"yaml": TEMPLATE.read_text(encoding="utf-8")}


@router.post("/parse")
def parse(body: Source, request: Request):
    _author(request)
    draft = _read(body.yaml)
    return {
        "id": draft.id,
        "title": draft.title.vi,
        "description": draft.description.vi,
        "topic": draft.topic,
        "difficulty": draft.difficulty,
        "minutes": draft.minutes,
        "function": draft.function,
        "parameters": draft.parameters,
        "starter": draft.starter,
        "solution": draft.solution,
        "tests": [
            {"name": test.name, "args": test.args, "expected": test.expected}
            for test in draft.tests
        ],
    }


@router.post("/run")
def run(body: CodeSource, request: Request):
    _author(request)
    draft = _read(body.yaml)
    reports = _run_code(draft, body.code)
    return {"passed_all": all(report["passed"] for report in reports), "tests": reports}


@router.post("/solution")
def replace_solution(body: CodeSource, request: Request):
    _author(request)
    original = _read(body.yaml)
    _signature(original, body.code, "solution")
    code_clean = body.code.strip()
    root = yaml.compose(body.yaml)
    if isinstance(root, yaml.MappingNode):
        for key, value in root.value:
            if key.value == "solution":
                start, end = value.start_mark.index, value.end_mark.index
                old = body.yaml[start:end]
                suffix = "\n" if old.endswith("\n") else ""
                quoted = json.dumps(code_clean, ensure_ascii=False) + suffix
                candidates = [quoted]
                if value.style in ("|", ">"):
                    header = "|" if body.code.endswith("\n") else "|-"
                    comment = old.split("\n", 1)[0].partition("#")[2]
                    if comment:
                        header += " #" + comment
                    literal = (
                        header
                        + "\n"
                        + "".join(
                            ("  " + line if line else "") + "\n"
                            for line in code_clean.splitlines()
                        )
                    )
                    candidates.insert(0, literal)
                for replacement in candidates:
                    updated = body.yaml[:start] + replacement + body.yaml[end:]
                    parsed = _read(updated)
                    if (
                        parsed.solution == code_clean
                        and parsed.model_copy(update={"solution": original.solution}) == original
                    ):
                        return {"yaml": updated}
    raise _fail("Edit this solution directly in YAML")


@router.post("/check")
def check(body: Source, request: Request):
    _author(request)
    draft = _read(body.yaml)
    _ensure_new(draft)
    _, _, _, reports = _prepare(draft)
    return {
        "title": draft.title.vi,
        "description": draft.description.vi,
        "topic": draft.topic,
        "tests": reports,
    }


@router.post("/save")
def save(body: Source, request: Request):
    _author(request)
    if not authoring.writes_enabled():
        raise HTTPException(403, {"problems": ["Publishing works on the local machine only."]})
    draft = _read(body.yaml)
    _ensure_new(draft)
    driver, calls, cases, _ = _prepare(draft)
    with authoring.publication_lock():
        _ensure_new(draft)
        return _write(draft, body.yaml, driver, calls, cases)
