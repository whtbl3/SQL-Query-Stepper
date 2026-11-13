"""Content-scoped PostgreSQL execution API. Does not change the legacy DuckDB API."""

from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from sqlstepper import auth
from sqlstepper.content_system import CONTENT, DATASETS, load_content, resolve_lesson
from sqlstepper.pg_runner import RunnerError, execute_query

router = APIRouter()


class ExecuteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sql: str = Field(min_length=1, max_length=16_384)
    dataset_id: Literal["sales_orders_v1"]
    lesson_id: str = Field(min_length=1, max_length=100)
    exercise_id: str | None = Field(default=None, max_length=100)


@lru_cache(maxsize=1)
def _load_published(_revision):
    return load_content()[0]


def published_content():
    files = [path for path in CONTENT.rglob("*") if path.is_file()] + [DATASETS]
    revision = tuple(
        (str(path), path.stat().st_mtime_ns, path.stat().st_size) for path in sorted(files)
    )
    try:
        return _load_published(revision)
    except (OSError, ValueError):
        raise RunnerError("CONTENT_INVALID", "The published content is not valid.", 503) from None


def authorized_tables(body, signed_in):
    lesson = resolve_lesson(published_content(), body.lesson_id)
    if not lesson or lesson["status"] != "published" or lesson["dataset_id"] != body.dataset_id:
        raise RunnerError("LESSON_NOT_FOUND", "No published lesson uses this dataset.", 404)
    if lesson["level_id"] in {"intermediate", "advanced"} and not signed_in:
        raise RunnerError("SIGN_IN_REQUIRED", "Sign in to open this lesson.", 401)
    if body.exercise_id:
        exercise = next((e for e in lesson["exercises"] if e["id"] == body.exercise_id), None)
        if not exercise or exercise["dataset_id"] != body.dataset_id:
            raise RunnerError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
        if exercise["type"] != "sql_read_only":
            raise RunnerError("WORKSPACE_UNAVAILABLE", "The writable workspace is not built yet.")
        return exercise["allowed_tables"]
    return lesson["tables_used"]


@router.post("/api/sql/execute")
async def execute(request: Request):
    # Bound bytes before JSON parsing; Content-Length alone cannot bound chunked requests.
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            return JSONResponse(
                status_code=413,
                content={
                    "engine": "postgresql",
                    "status": "error",
                    "columns": [],
                    "rows": [],
                    "truncated": False,
                    "error": {
                        "code": "REQUEST_TOO_LARGE",
                        "message": "The request exceeds 32 KiB.",
                    },
                },
            )
        raw.extend(chunk)
    try:
        body = ExecuteIn.model_validate_json(bytes(raw))
        tables = authorized_tables(body, auth.name_of(request.cookies.get(auth.COOKIE)) is not None)
        return await run_in_threadpool(execute_query, body.sql, tables)
    except ValidationError:
        error = RunnerError("INVALID_REQUEST", "The SQL request is not valid.", 422)
    except RunnerError as caught:
        error = caught
    return JSONResponse(
        status_code=error.status,
        content={
            "engine": "postgresql",
            "status": "error",
            "columns": [],
            "rows": [],
            "truncated": False,
            "error": error.payload(),
        },
    )
