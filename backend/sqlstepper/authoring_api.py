"""The SQL authoring API (spec 068): list the data sets, check a draft problem, save it.

Only authors (see authoring.is_author) reach these routes. Checking writes nothing; saving
writes the two repository files, and only when CHALKLINE_AUTHORING_WRITE=1 on a local machine.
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


def check_draft(draft: dict) -> dict:
    """Every check a problem must pass before it is saved. Raises 422 with the reasons."""
    tables = interview_api.catalog()["tables"]
    problems = authoring.draft_problems(draft, tables, _existing_ids())
    if problems:
        raise HTTPException(422, {"problems": problems})
    names = [column for column, _ in draft["brief"]["en"]["returns"]]
    case = {"id": draft["id"], "tables": list(draft["tables"])}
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


class Draft(BaseModel):
    draft: dict


class Text(BaseModel):
    yaml: str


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
            }
            for name, data in sorted(tables.items())
        ]
    }


@router.post("/check")
def check(body: Draft, request: Request):
    _author(request)
    return {"ok": True, **check_draft(body.draft)}


@router.post("/parse")
def parse(body: Text, request: Request):
    """A problem file's text (YAML) as the draft the form shows. Nothing is written."""
    _author(request)
    try:
        doc = yaml.safe_load(body.yaml)
        draft = authoring.from_document(doc)
    except yaml.YAMLError as error:
        raise HTTPException(422, {"problems": [f"not valid YAML: {error}"]}) from error
    except ValueError as error:
        raise HTTPException(422, {"problems": [str(error)]}) from error
    return {"draft": draft}


@router.post("/save")
def save(body: Draft, request: Request):
    """Local only: write the YAML file and the two JSON entries, then compute the expected
    outputs (interviews-init). The YAML file is the source; a later save of the same id is
    refused because the id is taken."""
    _author(request)
    if not authoring.writes_enabled():
        raise HTTPException(403, "Saving works on the local machine only")
    check_draft(body.draft)
    path = authoring.YAML_DIR / f"{body.draft['id']}.yaml"
    if path.exists():
        raise HTTPException(422, {"problems": [f"{path.name} already exists"]})
    path.write_text(authoring.dump_yaml(body.draft), encoding="utf-8")
    authoring.write_draft(body.draft)
    report = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_interview_briefs.py")],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    init = subprocess.run(
        INTERVIEWS_INIT,
        capture_output=True,
        text=True,
        timeout=900,
        check=False,
    )
    return {
        "saved": body.draft["id"],
        "file": path.name,
        "brief_check": report.stdout[-2000:],
        "brief_check_ok": report.returncode == 0,
        "interviews_init_ok": init.returncode == 0,
        "interviews_init": (init.stdout + init.stderr)[-2000:],
    }
