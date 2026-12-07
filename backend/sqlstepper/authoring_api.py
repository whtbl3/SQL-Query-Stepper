"""The SQL authoring API (spec 068). The page sends the problem's YAML text; the server reads it,
checks it, runs SQL against its sample data, and (local only) saves it.

Only authors (see authoring.is_author) reach these routes. Checking and running write nothing;
saving writes the YAML file and the two JSON entries when CHALKLINE_AUTHORING_WRITE=1.
"""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import yaml
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from sqlstepper import auth, authoring, interview_api
from sqlstepper.interview_briefs import brief_problems

router = APIRouter(prefix="/api/authoring/sql", tags=["authoring"])
ROOT = Path(__file__).resolve().parents[2]
PREVIEW_ROWS = 50
INTERVIEWS_INIT = ["bash", str(ROOT / "datasets/sales_orders_v1/manage.sh"), "interviews-init"]


def _author(request: Request) -> None:
    account = auth.account_of(request.cookies.get(auth.COOKIE))
    if not authoring.is_author(account):
        raise HTTPException(403, "Only authors can write problems")


def _existing_ids() -> set[str]:
    """Every id the app serves, plus every id in the files saving writes to: a problem saved
    but not yet loaded by interviews-init must not get the same id again."""
    ids = {case["id"] for case in interview_api.catalog()["cases"]}
    ids |= {
        case["id"] for case in json.loads(authoring.CATALOG.read_text(encoding="utf-8"))["cases"]
    }
    ids |= set(json.loads(authoring.BRIEFS.read_text(encoding="utf-8"))["briefs"])
    return ids


def _draft(text: str) -> dict:
    """The YAML text as a draft; a file that is not a problem is a 422 with the reason."""
    try:
        return authoring.from_document(yaml.safe_load(text))
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        raise HTTPException(
            422,
            {
                "kind": "syntax",
                "problems": [str(getattr(error, "problem", None) or error)],
                "line": mark.line + 1 if mark else None,
                "column": mark.column + 1 if mark else None,
            },
        ) from error
    except ValueError as error:
        raise _invalid(text, [str(error)]) from error


def _invalid(text, problems):
    """Attach PyYAML source marks without a second schema or client-side parser."""
    root = yaml.compose(text)
    diagnostics = []
    for message in problems:
        match = re.match(r"(?:unknown keys: )?([\w.-]+)", message)
        path = (match.group(1) if match else "").split(".")
        semantic = message.startswith(("id ", "table ", "tests.")) and "missing" not in message
        if path[0] in ("choose", "table"):
            path = ["tables"]
        if path[0] == "solution" or message.startswith("the solution"):
            path, semantic = ["solution"], True
        node, mark = root, None
        for part in path:
            if not isinstance(node, yaml.MappingNode):
                break
            entry = next(((k, v) for k, v in node.value if k.value == part), None)
            if not entry:
                break
            key, node = entry
            mark = key.start_mark
        issue = {"message": message, "kind": "semantic" if semantic else "schema"}
        if mark:
            issue.update(line=mark.line + 1, column=mark.column + 1)
        diagnostics.append(issue)
    return HTTPException(422, {"problems": problems, "diagnostics": diagnostics})


def _case(draft: dict) -> dict:
    """The case the solution and the learner's query run on: the problem's tables, with the
    sample data the file gives (the rest come from the data sets)."""
    return {
        "id": draft["id"],
        "tables": list(draft["tables"]),
        "table_data": draft.get("data") or {},
    }


def check_draft(draft: dict, *, full=False, sample_only=False) -> dict:
    """Every check a problem must pass before it is saved. Raises 422 with the reasons."""
    tables = interview_api.catalog()["tables"]
    problems = authoring.draft_problems(draft, tables, _existing_ids())
    if problems:
        raise HTTPException(422, {"problems": problems})
    names = [column for column, _ in draft["brief"]["en"]["returns"]]
    case = _case(draft)
    try:
        compiled = interview_api.ENGINES["duckdb"].compile(draft["solution"], case)
        columns, rows, truncated = interview_api.run_on(interview_api.sample_tables(case), compiled)
    except HTTPException as error:
        message = error.detail.get("message") if isinstance(error.detail, dict) else error.detail
        raise HTTPException(422, {"problems": [f"solution: {message}"]}) from error
    except Exception as error:  # the reference answer failed on the sample data
        raise HTTPException(422, {"problems": [f"solution failed: {error}"]}) from error
    if truncated:
        raise HTTPException(422, {"problems": ["solution exceeds the sample row limit"]})
    if list(columns) != names:
        raise HTTPException(
            422,
            {
                "problems": [
                    f"the solution returns columns {list(columns)}, the brief lists {names}"
                ]
            },
        )
    for language in authoring.LANGUAGES:
        brief = [column for column, _ in draft["brief"][language]["returns"]]
        if brief != names:
            raise HTTPException(
                422,
                {"problems": [f"brief.{language} lists {brief}, brief.en lists {names}"]},
            )
    tests = []
    for test in () if sample_only else draft.get("tests") or ():
        try:
            got, found, clipped = interview_api.run_on(test["data"], compiled)
        except Exception as error:  # the reference answer fails on a hidden test
            raise HTTPException(
                422, {"problems": [f"solution failed on test {test['name']!r}: {error}"]}
            ) from error
        if clipped:
            raise HTTPException(
                422, {"problems": [f"solution: test {test['name']} exceeds the row limit"]}
            )
        tests.append(
            {"name": test["name"], "columns": list(got), "rows": [list(row) for row in found]}
        )
    return {
        "columns": list(columns),
        "rows": [list(row) for row in (rows if full else rows[:PREVIEW_ROWS])],
        "row_count": len(rows),
        "truncated": bool(truncated),
        "tests": tests,
    }


class Text(BaseModel):
    yaml: str


class Query(BaseModel):
    learner: bool = False
    yaml: str
    sql: str


@router.get("/tables")
def data_sets(request: Request):
    _author(request)
    tables = interview_api.catalog()["tables"]
    template = (authoring.YAML_DIR / "TEMPLATE.yaml").read_text(encoding="utf-8")
    example = _draft(template)
    return {
        "template": {
            "yaml": template,
            "hints": example["hints"]["vi"],
            "title": example["title"]["vi"],
        },
        "tables": [
            {
                "name": name,
                "columns": [list(column) for column in data["columns"]],
                "rows": len(data["rows"]),
                "sample": data["rows"],
            }
            for name, data in sorted(tables.items())
        ],
    }


@router.post("/parse")
def parse(body: Text, request: Request):
    """Preview the sample and brief using the same checks as explicit validation."""
    _author(request)
    draft = _draft(body.yaml)
    try:
        sample = check_draft(draft, sample_only=True)
    except HTTPException as error:
        invalid = _invalid(body.yaml, error.detail["problems"])
        if isinstance(draft.get("solution"), str):
            invalid.detail["reference"] = {"solution": draft["solution"], "id": draft.get("id")}
        raise invalid from error
    return {
        "draft": {**draft, "entry": interview_api.interview_engines.entry_name(draft)},
        "expected": {
            "columns": sample["columns"],
            "rows": sample["rows"],
            "row_count": sample["row_count"],
            "ordered": draft["ordered"],
        },
    }


@router.post("/check")
def check(body: Text, request: Request):
    _author(request)
    result, verdict = verify_draft(_draft(body.yaml))
    return {"ok": True, **result, "rows": result["rows"][:PREVIEW_ROWS], "grading": verdict}


def verify_draft(draft):
    """Check the reference and each supplied engine answer before publishing."""
    result, verdict, case = _tested(draft, draft.get("solution", ""))
    if verdict["verdict"] != "correct":
        raise HTTPException(422, {"problems": ["solution failed grading"], "results": verdict})
    checks = {}
    for name, code in case.get("solutions", {}).items():
        engine = interview_api.ENGINES[name]
        try:
            if not engine.available():
                raise HTTPException(422, f"{engine.label} is unavailable")
            check = interview_api.execute_case(case, code, grade=True, engine_name=name, draft=True)
        except HTTPException as error:
            detail = error.detail
            message = detail.get("message", detail) if isinstance(detail, dict) else detail
            raise HTTPException(422, {"problems": [f"solutions.{name}: {message}"]}) from error
        hidden = check.get("hidden", [])
        if check["verdict"] != "correct":
            failed = [] if check["sample_passed"] else ["Sample data"]
            failed.extend(test["name"] for test in hidden if not test["passed"])
            raise HTTPException(
                422,
                {
                    "problems": [f"solutions.{name}: failed {', '.join(failed)}"],
                },
            )
        checks[name] = {
            "label": engine.label,
            "sample_passed": check["sample_passed"],
            "hidden": hidden,
        }
    result["engine_checks"] = checks
    return result, verdict


def _tested(draft, sql, *, grade=True):
    result = check_draft(draft, full=True)
    if result["row_count"] == 0:
        raise HTTPException(
            422, {"problems": ["solution: the sample needs a non-empty output for grading"]}
        )
    case = authoring.case_entry(draft, result["tests"])
    editorial = brief_problems(case, draft["brief"]["en"], result)
    if editorial:
        raise HTTPException(422, {"problems": editorial})
    case["expected"] = {"columns": result["columns"], "rows": result["rows"]}
    if grade and not case.get("hidden_tests"):
        case["hidden_tests"] = interview_api.build_generated_tests(case)
        case["reference_tests"] = [
            {"name": t["name"], "expected": t["expected"]} for t in case["hidden_tests"]
        ]
    verdict = interview_api.execute_case(case, sql, grade=grade)
    return result, verdict, case


@router.post("/test")
def test_solution(body: Query, request: Request):
    _author(request)
    _, verdict, _ = _tested(_draft(body.yaml), body.sql)
    return verdict


@router.post("/solution")
def replace_solution(body: Query, request: Request):
    _author(request)
    original = _draft(body.yaml)
    root = yaml.compose(body.yaml)
    for key, value in root.value:
        if key.value == "solution":
            start, end = value.start_mark.index, value.end_mark.index
            old = body.yaml[start:end]
            suffix = "\n" if old.endswith("\n") else ""
            quoted = json.dumps(body.sql, ensure_ascii=False) + suffix
            candidates = [quoted]
            if value.style in ("|", ">"):
                header = "|" if body.sql.endswith("\n") else "|-"
                comment = old.split("\n", 1)[0].partition("#")[2]
                if comment:
                    header += " #" + comment
                literal = (
                    header + "\n" + "".join("  " + line + "\n" for line in body.sql.splitlines())
                )
                candidates.insert(0, literal)
            for replacement in candidates:
                updated = body.yaml[:start] + replacement + body.yaml[end:]
                if _draft(updated) == {**original, "solution": body.sql}:
                    return {"yaml": updated}
    raise HTTPException(422, {"problems": ["Edit this solution directly in YAML"]})


@router.post("/run")
def run(body: Query, request: Request):
    """Run a learner's SQL against the problem's sample data, as a learner's run would."""
    _author(request)
    draft = _draft(body.yaml)
    if body.learner:
        _, verdict, _ = _tested(draft, body.sql, grade=False)
        return verdict
    problems = authoring.draft_problems(draft, interview_api.catalog()["tables"], set())
    if problems:
        raise _invalid(body.yaml, problems)
    case = _case(draft)
    try:
        compiled = interview_api.ENGINES["duckdb"].compile(body.sql, case)
        columns, rows, truncated = interview_api.run_on(interview_api.sample_tables(case), compiled)
    except HTTPException as error:
        detail = error.detail
        message = detail.get("message") if isinstance(detail, dict) else detail
        raise HTTPException(422, {"problems": [str(message)]}) from error
    except Exception as error:
        raise HTTPException(422, {"problems": [str(error)]}) from error
    return {
        "columns": list(columns),
        "rows": [list(row) for row in rows[:PREVIEW_ROWS]],
        "row_count": len(rows),
        "truncated": bool(truncated),
    }


@router.post("/save")
def save(body: Text, request: Request):
    """Local only: write the YAML text as the author wrote it, the two JSON entries, then
    compute the expected outputs (interviews-init). A saved id cannot be saved again."""
    _author(request)
    if not authoring.writes_enabled():
        raise HTTPException(403, "Saving works on the local machine only")
    with authoring.publication_lock():
        return _publish(body.yaml)


def _publish(text):
    draft = _draft(text)
    result, _ = verify_draft(draft)
    path = authoring.YAML_DIR / f"{draft['id']}.yaml"
    if path.exists():
        raise HTTPException(422, {"problems": [f"{path.name} already exists"]})
    case = authoring.case_entry(draft, result["tests"])
    try:
        initialize_case(case)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        raise HTTPException(422, {"problems": [f"Publish: {error}"]}) from error

    brief_backup = authoring.BRIEFS.read_bytes()
    try:
        source = path.open("x", encoding="utf-8")
    except FileExistsError as error:
        raise HTTPException(422, {"problems": [f"{path.name} already exists"]}) from error
    try:
        with source:
            source.write(text)
        authoring.write_draft(draft, result["tests"])
    except OSError as error:
        authoring.BRIEFS.write_bytes(brief_backup)
        path.unlink(missing_ok=True)
        raise HTTPException(422, {"problems": [f"Publish: {error}"]}) from error
    return {
        "saved": draft["id"],
        "file": path.name,
        "brief_check_ok": True,
        "interviews_init_ok": True,
    }


def initialize_case(case):
    """Provision the pending case before the catalog exposes it to a learner."""
    with tempfile.TemporaryDirectory() as directory:
        pending = Path(directory) / "case.json"
        pending.write_text(json.dumps(case), encoding="utf-8")
        completed = subprocess.run(
            INTERVIEWS_INIT,
            capture_output=True,
            text=True,
            timeout=900,
            env={**os.environ, "CHALKLINE_PENDING_INTERVIEW": str(pending)},
        )
        if completed.returncode:
            reason = (
                completed.stderr or completed.stdout
            ).strip() or f"interviews-init exited {completed.returncode}"
            raise ValueError(reason[-2000:])
    outputs = json.loads(interview_api.interview_pg.EXPECTED.read_text())["cases"]
    ready = outputs.get(case["id"], {})
    fingerprint = interview_api.interview_engines.fingerprint(
        case, interview_api.catalog()["tables"]
    )
    if not ready.get("gradable") or ready.get("fingerprint") != fingerprint:
        raise ValueError("The reference answer did not produce a gradable sample")
    if {t["name"] for t in case.get("hidden_tests", [])} - {t["name"] for t in ready["tests"]}:
        raise ValueError("One or more hidden tests have no reference output")
