"""HTTP API. Run with `make dev`; serves the built frontend from ../frontend/dist."""

from dataclasses import asdict
from pathlib import Path

import duckdb
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from sqlstepper.engine import Engine, TableError
from sqlstepper.markdown import MarkdownTableError, parse_markdown_table
from sqlstepper.steps import StepError, build_steps

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"

app = FastAPI(title="SQL Query Stepper")
engine = Engine()


class TableIn(BaseModel):
    name: str
    markdown: str


class StepsIn(BaseModel):
    sql: str


def _error(kind: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": message, "kind": kind})


@app.post("/api/tables")
def load_table(body: TableIn):
    try:
        columns, rows = parse_markdown_table(body.markdown)
        engine.load_table(body.name, columns, rows)
    except (MarkdownTableError, TableError) as e:
        return _error("table", str(e))
    return {"name": body.name, "columns": columns, "row_count": len(rows)}


@app.get("/api/tables")
def list_tables():
    return {"tables": engine.list_tables()}


@app.post("/api/steps")
def steps(body: StepsIn):
    try:
        result = build_steps(engine, body.sql)
    except StepError as e:
        return _error(e.kind, str(e))
    except duckdb.Error as e:
        return _error("duckdb", str(e))
    return {"steps": [asdict(step) for step in result]}


if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
