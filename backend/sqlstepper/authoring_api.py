"""The SQL authoring API (spec 068). The page sends the problem's YAML text; the server reads it,
checks it, runs SQL against its sample data, and (local only) saves it.

Only authors (see authoring.is_author) reach these routes. Checking and running write nothing;
saving writes the YAML file and the two JSON entries when CHALKLINE_AUTHORING_WRITE=1.
"""

import json
import subprocess
import sys
from pathlib import Path

import yaml
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from sqlstepper import auth, authoring, interview_api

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
        raise HTTPException(422, {"problems": [f"not valid YAML: {error}"]}) from error
    except ValueError as error:
        raise HTTPException(422, {"problems": [str(error)]}) from error


def _case(draft: dict) -> dict:
    """The case the solution and the learner's query run on: the problem's tables, with the
    sample data the file gives (the rest come from the data sets)."""
    return {
        "id": draft["id"],
        "tables": list(draft["tables"]),
        "table_data": draft.get("data") or {},
    }


def check_draft(draft: dict) -> dict:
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
    return {
        "columns": list(columns),
        "rows": [list(row) for row in rows[:PREVIEW_ROWS]],
        "row_count": len(rows),
        "truncated": bool(truncated),
    }


class Text(BaseModel):
    yaml: str


class Query(BaseModel):
    yaml: str
    sql: str


@router.get("/tables")
def data_sets(request: Request):
    _author(request)
    tables = interview_api.catalog()["tables"]
    return {
        "tables": [
            {
                "name": name,
                "columns": [list(column) for column in data["columns"]],
                "rows": len(data["rows"]),
                "sample": data["rows"][:5],
            }
            for name, data in sorted(tables.items())
        ]
    }


@router.post("/parse")
def parse(body: Text, request: Request):
    """The YAML as a draft (what the page shows). Nothing is run or written."""
    _author(request)
    return {"draft": _draft(body.yaml)}


@router.post("/check")
def check(body: Text, request: Request):
    _author(request)
    return {"ok": True, **check_draft(_draft(body.yaml))}


@router.post("/run")
def run(body: Query, request: Request):
    """Run a learner's SQL against the problem's sample data, as a learner's run would."""
    _author(request)
    draft = _draft(body.yaml)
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
    draft = _draft(body.yaml)
    check_draft(draft)
    path = authoring.YAML_DIR / f"{draft['id']}.yaml"
    if path.exists():
        raise HTTPException(422, {"problems": [f"{path.name} already exists"]})
    path.write_text(body.yaml, encoding="utf-8")
    authoring.write_draft(draft)
    report = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_interview_briefs.py")],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    init = subprocess.run(INTERVIEWS_INIT, capture_output=True, text=True, timeout=900, check=False)
    return {
        "saved": draft["id"],
        "file": path.name,
        "brief_check": report.stdout[-2000:],
        "brief_check_ok": report.returncode == 0,
        "interviews_init_ok": init.returncode == 0,
        "interviews_init": (init.stdout + init.stderr)[-2000:],
    }
