"""HTTP API. Run with `make dev`; serves the built frontend from ../frontend/dist."""

import json
import logging
import math
import os
import threading
import time
from collections.abc import Callable
from dataclasses import asdict
from functools import cache
from pathlib import Path
from typing import Any, Literal

import duckdb
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from sqlstepper import auth, authoring, google_auth, interview_api, sandboxes
from sqlstepper.authoring_api import router as authoring_router
from sqlstepper.check import check_answer
from sqlstepper.csvfile import CsvError, parse_csv
from sqlstepper.de_track_api import router as de_track_router
from sqlstepper.engine import Engine, ParsedTable, TableError
from sqlstepper.exercise_api import router as exercise_router
from sqlstepper.i18n import speaking
from sqlstepper.interview_api import router as interview_router
from sqlstepper.markdown import MarkdownTableError, parse_markdown_tables
from sqlstepper.pg_api import router as pg_router
from sqlstepper.pg_dataset import dataset_engine
from sqlstepper.pg_runner import RunnerError
from sqlstepper.premium_api import router as premium_router
from sqlstepper.python_api import router as python_router
from sqlstepper.python_authoring import router as python_authoring_router
from sqlstepper.quiz_api import router as quiz_router
from sqlstepper.rewards_api import router as rewards_router
from sqlstepper.sources import tables_used
from sqlstepper.steps import StepError, build_steps
from sqlstepper.system_design_api import router as system_router

# The built frontend this server serves; the browser tests point it at their own build.
FRONTEND_DIST = Path(
    os.environ.get("CHALKLINE_FRONTEND_DIST")
    or Path(__file__).resolve().parents[2] / "frontend" / "dist"
).resolve()
MAX_BYTES = 1_000_000

app = FastAPI(title="Chalkline Sandbox")
app.add_middleware(GZipMiddleware, minimum_size=500)
_perf_log = logging.getLogger("chalkline.perf")


@app.middleware("http")
async def _server_timing(request: Request, call_next):
    """Attach Server-Timing duration header and warn on slow backend requests (>300ms)."""
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    response.headers["Server-Timing"] = f"app;dur={elapsed_ms:.1f}"
    if elapsed_ms > 300.0 and request.url.path.startswith("/api/"):
        _perf_log.warning("slow request %s %s took %.1fms", request.method, request.url.path, elapsed_ms)
    return response
app.include_router(pg_router)
app.include_router(quiz_router)
app.include_router(python_router)
app.include_router(exercise_router)
app.include_router(interview_router)
app.include_router(authoring_router)
app.include_router(python_authoring_router)
app.include_router(google_auth.router)
app.include_router(premium_router)
app.include_router(rewards_router)
app.include_router(de_track_router)
app.include_router(system_router)
# A fixed engine for every Sandbox request (tests set one); None in the app, where each
# browser has its own Sandbox (sandboxes.py).
engine: Engine | None = None


@app.middleware("http")
async def _sandbox_cookie(request: Request, call_next):
    """Gives a browser without one the cookie that names its own Sandbox. The page itself
    sets it, so the API calls it then makes side by side all find the same Sandbox."""
    current = request.cookies.get(sandboxes.COOKIE)
    fresh = None if sandboxes.valid_id(current) else sandboxes.new_id()
    request.state.sandbox_id = fresh or current
    response = await call_next(request)
    if fresh:
        response.set_cookie(sandboxes.COOKIE, fresh, httponly=True, samesite="lax", path="/")
    return response


@app.middleware("http")
async def _english(request: Request, call_next):
    """The app speaks English (spec 056): every answer's own words, step reasons, grading
    feedback and errors, take their English half unless a request asks for Vietnamese."""
    with speaking("en"):
        return await call_next(request)


@app.middleware("http")
async def _revalidate_pages(request, call_next):
    """The page itself is always checked with the server: a rebuild replaces the hashed
    scripts it names, and a page kept from before would load scripts that are gone."""
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-cache"
    return response


class MarkdownIn(BaseModel):
    markdown: str
    default_name: str = ""


class CsvIn(BaseModel):
    name: str
    csv: str


class GridColumn(BaseModel):
    name: str
    type: Literal["auto", "integer", "decimal", "text", "date", "timestamp", "boolean"] = "auto"


class GridIn(BaseModel):
    """A table typed in the grid (spec 033): cells as text, None for NULL."""

    name: str
    columns: list[GridColumn]
    rows: list[list[str | None]]


class StepsIn(BaseModel):
    sql: str
    demo: bool = False
    # An exercise's own dataset (the PostgreSQL rows it is graded on), copied into DuckDB.
    dataset: str | None = Field(default=None, pattern=r"^[a-z][a-z0-9_]*$", max_length=64)
    # An interview problem: the steps run on that case's own sample tables.
    interview: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]*$", max_length=80)
    # The language of the steps' words: English, the app's language (spec 056).
    language: Literal["vi", "en"] = "en"
    # Correlated subqueries (spec 010): per subquery number, the outer row to step through.
    outer_rows: dict[int, int] = Field(default_factory=dict)
    # Per recursive CTE (by name), the round whose steps are shown (spec 021).
    rounds: dict[str, int] = Field(default_factory=dict)


class CheckIn(BaseModel):
    """A practice answer and the exercise's reference query (spec 040)."""

    sql: str
    reference: str
    # Whether the exercise asks for an order; otherwise rows compare as a multiset.
    ordered: bool = False
    # The column names the exercise asks for (2026-11-05); None: every name, as written.
    names: list[str] | None = None


class SessionIn(BaseModel):
    name: str
    password: str


class ProgressIn(BaseModel):
    # The browser's progress keys (spec 059); others are dropped, the whole kept small.
    data: dict[str, str]


class _TooLarge(ValueError):
    pass


def _error(kind: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": message, "kind": kind})


def _check_size(text: str) -> None:
    if len(text.encode()) > MAX_BYTES:
        raise _TooLarge(f"Input is larger than {MAX_BYTES // 1_000_000} MB.")


# One DuckDB connection serves every request, and requests run in threads: whatever uses
# it takes this lock, so two never run on it at once (the natural wording of spec 034 asks
# for the meaning while the steps are being built). The local model is asked outside it.
_engine_lock = threading.RLock()


def _sandbox(request: Request) -> tuple[Engine, threading.RLock]:
    """This browser's Sandbox engine and the lock its requests take."""
    if engine is not None:
        return engine, _engine_lock
    box = sandboxes.get(request.state.sandbox_id)
    return box.engine, box.lock


def _load(request: Request, parse: Callable[[], list[ParsedTable]]):
    own, lock = _sandbox(request)
    try:
        with lock:
            results = own.load_tables(parse())
    except _TooLarge as e:
        return _error("too_large", str(e))
    except (MarkdownTableError, CsvError, TableError) as e:
        return _error("table", str(e))
    return {"tables": [asdict(r) for r in results]}


@app.post("/api/tables")
def load_markdown(body: MarkdownIn, request: Request):
    def parse() -> list[ParsedTable]:
        _check_size(body.markdown)
        return parse_markdown_tables(body.markdown, body.default_name)

    return _load(request, parse)


@app.post("/api/tables/csv")
def load_csv(body: CsvIn, request: Request):
    def parse() -> list[ParsedTable]:
        _check_size(body.csv)
        return [parse_csv(body.csv, body.name.strip())]

    return _load(request, parse)


@app.post("/api/tables/grid")
def load_grid(body: GridIn, request: Request):
    def parse() -> list[ParsedTable]:
        _check_size(body.model_dump_json())
        width = len(body.columns)
        for i, row in enumerate(body.rows):
            if len(row) != width:
                raise TableError(
                    f"Table {body.name!r}: row {i + 1} has {len(row)} cells, not {width}."
                )
        return [
            ParsedTable(
                body.name.strip(),
                [c.name.strip() for c in body.columns],
                body.rows,
                [c.type for c in body.columns],
            )
        ]

    return _load(request, parse)


@app.get("/api/tables")
def list_tables(request: Request):
    own, lock = _sandbox(request)
    with lock:
        return {"tables": own.list_tables()}


@app.delete("/api/tables/{name}")
def delete_table(name: str, request: Request):
    own, lock = _sandbox(request)
    try:
        with lock:
            own.drop_table(name)
    except TableError as e:
        return _error("table", str(e))
    return {"deleted": name}


@app.post("/api/steps")
def steps(body: StepsIn, request: Request):
    if body.interview:
        try:
            # A Premium problem's sample data stays behind the same check (spec 063).
            interview_api.require_case(interview_api.problem(body.interview), request)
        except HTTPException as e:
            return JSONResponse(e.detail, status_code=e.status_code)
        try:
            source, sql = interview_api.steps_source(body.interview, body.sql)
        except HTTPException as e:
            return _error("dataset", str(e.detail))
        with _engine_lock, speaking(body.language):
            return _steps(body.model_copy(update={"sql": sql}), source)
    if body.dataset:
        try:
            source = dataset_engine(body.dataset)
        except RunnerError as e:
            return _error("dataset", e.message)
        with _engine_lock, speaking(body.language):
            return _steps(body, source)
    if body.demo:
        with _engine_lock, speaking(body.language):
            return _steps(body, _demo_engine())
    own, lock = _sandbox(request)
    with lock, speaking(body.language):
        return _steps(body, own)


@cache
def _demo_engine() -> Engine:
    """Load the same fixtures as the full Sandbox into a separate database."""
    sample_path = Path(__file__).resolve().parents[2] / "frontend" / "src" / "samples.json"
    samples = json.loads(sample_path.read_text(encoding="utf-8"))
    source = Engine()
    source.load_tables(
        [
            table
            for entry in samples["tables"]
            for table in parse_markdown_tables(entry["markdown"], entry["name"])
        ]
    )
    return source


def _finite(value: Any) -> Any:
    """Values JSON can carry: DuckDB's inf, -inf and nan (a division by zero) as the text
    DuckDB writes for them; everything else as it is."""
    if isinstance(value, float) and not math.isfinite(value):
        return "nan" if math.isnan(value) else ("inf" if value > 0 else "-inf")
    if isinstance(value, dict):
        return {k: _finite(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_finite(v) for v in value]
    return value


def _steps(body: StepsIn, source: Engine):
    try:
        result = build_steps(source, body.sql, outer_rows=body.outer_rows, rounds=body.rounds)
    except StepError as e:
        return _error(e.kind, str(e))
    except duckdb.Error as e:
        # DuckDB's own words; the screen explains the common ones in Vietnamese (spec 049).
        return _error("duckdb", str(e))
    # The tables the query reads and the columns it uses (spec 019): metadata only.
    return {
        "steps": _finite([asdict(step) for step in result]),
        "tables": tables_used(body.sql, source),
    }


@app.post("/api/check")
def check(body: CheckIn, request: Request):
    own, lock = _sandbox(request)
    try:
        with lock:
            result = check_answer(own, body.sql, body.reference, body.ordered, body.names)
    except StepError as e:
        return _error(e.kind, str(e))
    except duckdb.Error as e:
        return _error("duckdb", str(e))
    return _finite(asdict(result))


@app.post("/api/session")
def sign_in(body: SessionIn):
    if not auth.check(body.name, body.password):
        return JSONResponse({"error": "Wrong name or password", "kind": "auth"}, status_code=401)
    token = auth.open_session(body.name)
    account = auth.account_of(token)
    response = JSONResponse(
        {"name": body.name, "personal": False, "author": authoring.is_author(account)}
    )
    # No max-age: the cookie lasts as long as the browser session.
    response.set_cookie(auth.COOKIE, token, httponly=True, samesite="lax", path="/")
    response.set_cookie(auth.HINT, body.name, samesite="lax", path="/")
    return response


@app.get("/api/session")
def session(request: Request):
    account = auth.account_of(request.cookies.get(auth.COOKIE))
    if account is None:
        response = JSONResponse({"error": "Not signed in", "kind": "auth"}, status_code=401)
        response.delete_cookie(auth.HINT, path="/")
        return response
    return {
        "name": account.name,
        "personal": account.personal,
        "author": authoring.is_author(account),
    }


def _personal(request: Request) -> auth.Account | JSONResponse:
    account = auth.account_of(request.cookies.get(auth.COOKIE))
    if account is None:
        return JSONResponse({"error": "Not signed in", "kind": "auth"}, status_code=401)
    if not account.personal:
        return JSONResponse(
            {"error": "The shared account keeps no progress", "kind": "auth"}, status_code=403
        )
    return account


@app.get("/api/progress")
def get_progress(request: Request):
    """A Google account's progress (spec 059), as the browser's progress keys."""
    account = _personal(request)
    if isinstance(account, JSONResponse):
        return account
    assert account.user_id is not None
    return {"data": auth.progress_of(account.user_id)}


@app.put("/api/progress")
def put_progress(body: ProgressIn, request: Request):
    account = _personal(request)
    if isinstance(account, JSONResponse):
        return account
    assert account.user_id is not None
    try:
        auth.save_progress(account.user_id, body.data)
    except ValueError:
        return JSONResponse({"error": "Progress is too large", "kind": "limit"}, status_code=413)
    return {"saved": True}


@app.delete("/api/session")
def sign_out(request: Request):
    auth.close(request.cookies.get(auth.COOKIE))
    response = JSONResponse({"signed_out": True})
    response.delete_cookie(auth.COOKIE, path="/")
    response.delete_cookie(auth.HINT, path="/")
    return response


@app.get("/sandbox")
def sandbox():
    """The Stepper on its own (spec 040): the same page, routed by its path."""
    return FileResponse(FRONTEND_DIST / "index.html")


if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
