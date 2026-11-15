"""Python practice endpoints. Run happens in the learner's browser (Pyodide);
submissions are graded in the sandbox, and reference programs are fetched on request."""

import asyncio
from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from sqlstepper import python_interviews
from sqlstepper.python_grading import (
    grade_program,
    load_python_keys,
    program_solution,
    published_python,
)
from sqlstepper.quiz_grading import GradingError

router = APIRouter()

# One uvicorn worker serves everyone (deploy/): two programs at a time, a few more waiting,
# and anything past that is told to try again rather than queued without end.
RUNNING = asyncio.Semaphore(2)
MAX_WAITING = 8
_waiting = 0


class PythonGradeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str = Field(pattern=r"^python-[a-z0-9_-]+$", max_length=100)
    exercise_id: str = Field(pattern=r"^python-[a-z0-9_-]+$", max_length=120)
    code: str = Field(min_length=1, max_length=20_000)
    lang: Literal["vi", "en"] = "vi"


class PythonSolutionIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str = Field(pattern=r"^python-[a-z0-9_-]+$", max_length=100)
    exercise_id: str = Field(pattern=r"^python-[a-z0-9_-]+$", max_length=120)
    lang: Literal["vi", "en"] = "vi"


def _error(error: GradingError) -> JSONResponse:
    return JSONResponse(
        {"error": {"code": error.code, "message": error.message}},
        status_code=error.status,
        headers={"Cache-Control": "no-store"},
    )


async def _body(request: Request) -> bytes | None:
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            return None
        raw.extend(chunk)
    return bytes(raw)


async def _queued(work, *args):
    """Run one grading job under the shared limits: the course and the interview problems
    share the two running slots and the waiting room."""
    global _waiting
    if _waiting >= MAX_WAITING:
        return _error(GradingError("BUSY", "Many programs are being graded. Try again soon.", 503))
    _waiting += 1
    try:
        async with RUNNING:
            result = await run_in_threadpool(work, *args)
    except GradingError as caught:
        return _error(caught)
    finally:
        _waiting -= 1
    return JSONResponse(result, headers={"Cache-Control": "no-store"})


@router.post("/api/python/grade")
async def grade(request: Request):
    raw = await _body(request)
    if raw is None:
        return _error(GradingError("INVALID_REQUEST", "The request is too large.", 413))
    try:
        body = PythonGradeIn.model_validate_json(raw)
        index = published_python()
        keys = load_python_keys()
    except ValidationError:
        return _error(GradingError("INVALID_REQUEST", "The grading request is not valid."))
    except GradingError as caught:
        return _error(caught)
    return await _queued(
        grade_program, index, keys, body.lesson_id, body.exercise_id, body.code, body.lang
    )


class InterviewGradeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(pattern=r"^pyi-[a-z0-9-]+$", max_length=100)
    code: str = Field(min_length=1, max_length=20_000)


class InterviewSolutionIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(pattern=r"^pyi-[a-z0-9-]+$", max_length=100)


@router.get("/api/python-interviews")
def interview_catalog():
    """The Python interview problems: briefs, starters, hints and the public example only."""
    try:
        return JSONResponse(python_interviews.catalog())
    except GradingError as caught:
        return _error(caught)


@router.post("/api/python-interviews/grade")
async def interview_grade(request: Request):
    raw = await _body(request)
    if raw is None:
        return _error(GradingError("INVALID_REQUEST", "The request is too large.", 413))
    try:
        body = InterviewGradeIn.model_validate_json(raw)
    except ValidationError:
        return _error(GradingError("INVALID_REQUEST", "The grading request is not valid."))
    return await _queued(python_interviews.grade, body.id, body.code)


@router.post("/api/python-interviews/solution")
async def interview_solution(request: Request):
    raw = await _body(request)
    if raw is None:
        return _error(GradingError("INVALID_REQUEST", "The request is too large.", 413))
    try:
        body = InterviewSolutionIn.model_validate_json(raw)
        result = await run_in_threadpool(python_interviews.solution, body.id)
    except ValidationError:
        return _error(GradingError("INVALID_REQUEST", "The solution request is not valid."))
    except GradingError as caught:
        return _error(caught)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})


@router.post("/api/python/solution")
async def show_solution(request: Request):
    """Reveal the reference program only after a learner asks to see it."""
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            return _error(GradingError("INVALID_REQUEST", "The request is too large.", 413))
        raw.extend(chunk)
    try:
        body = PythonSolutionIn.model_validate_json(bytes(raw))
        index = published_python()
        keys = load_python_keys()
        result = await run_in_threadpool(
            program_solution, index, keys, body.lesson_id, body.exercise_id, body.lang
        )
    except ValidationError:
        return _error(GradingError("INVALID_REQUEST", "The solution request is not valid."))
    except GradingError as caught:
        return _error(caught)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
