"""Coding Practice grading endpoint; reference SQL stays on the server."""

import os

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from sqlstepper import access, premium_api, rewards
from sqlstepper.content_system import load_content
from sqlstepper.exercise_grading import (
    expected_output,
    grade_exercise,
    load_references,
    solution,
)
from sqlstepper.pg_api import published_content
from sqlstepper.pg_runner import RunnerError
from sqlstepper.quiz_grading import GradingError

router = APIRouter()


class ExpectedIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    exercise_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    preview: bool = False


class ExerciseGradeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    exercise_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    sql: str = Field(min_length=1, max_length=16_384)
    preview: bool = False


def locked_lesson(request: Request, index, lesson_id: str) -> JSONResponse | None:
    """A Premium level's exercises are graded and answered only with Premium (spec 063)."""
    lesson = next((item for item in index.get("lessons", []) if item.get("id") == lesson_id), None)
    level = lesson.get("level_id") if lesson else None
    if access.lesson_is_premium(lesson_id, "sql", level) and not premium_api.allowed(request):
        return JSONResponse(
            premium_api.NEEDS, status_code=402, headers={"Cache-Control": "no-store"}
        )
    return None


async def _handle(request: Request, model, work, credit=False):
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            return JSONResponse(
                {"error": {"code": "INVALID_REQUEST", "message": "The request is too large."}},
                status_code=413,
            )
        raw.extend(chunk)
    try:
        body = model.model_validate_json(bytes(raw))
        if body.preview:
            if os.getenv("CHALKLINE_ENABLE_DRAFT_GRADING") != "1":
                raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
            index, _warnings = load_content(include_drafts=True)
        else:
            index = published_content()
        if refused := locked_lesson(request, index, body.lesson_id):
            return refused
        result = await run_in_threadpool(work, index, load_references(), body)
        if credit and not body.preview and result.get("status") == "correct":
            # Spec 065: a lesson exercise graded correct earns chalk, once.
            result["earned"] = rewards.solved_exercise(
                premium_api.viewer(request), "sql-exercise", f"{body.lesson_id}/{body.exercise_id}"
            )
        return JSONResponse(result, headers={"Cache-Control": "no-store"})
    except ValidationError:
        error = GradingError("INVALID_REQUEST", "The grading request is not valid.")
    except GradingError as caught:
        error = caught
    except RunnerError as caught:
        error = GradingError(caught.code, caught.message, caught.status)
    except (OSError, ValueError):
        error = GradingError("CONTENT_INVALID", "The lesson content is not valid.", 503)
    return JSONResponse(
        {"error": {"code": error.code, "message": error.message}},
        status_code=error.status,
        headers={"Cache-Control": "no-store"},
    )


@router.post("/api/content/exercise/grade")
async def grade(request: Request):
    return await _handle(
        request,
        ExerciseGradeIn,
        lambda index, refs, body: grade_exercise(
            index, refs, body.lesson_id, body.exercise_id, body.sql, body.preview
        ),
        credit=True,
    )


@router.post("/api/content/exercise/expected")
async def expected(request: Request):
    return await _handle(
        request,
        ExpectedIn,
        lambda index, refs, body: expected_output(
            index, refs, body.lesson_id, body.exercise_id, body.preview
        ),
    )


@router.post("/api/content/exercise/solution")
async def show_solution(request: Request):
    """The answer, on request (the learner pressed "Xem đáp án")."""
    return await _handle(
        request,
        ExpectedIn,
        lambda index, refs, body: solution(
            index, refs, body.lesson_id, body.exercise_id, body.preview
        ),
    )
