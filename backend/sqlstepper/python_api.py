"""Python practice grading endpoint (spec 061). Run happens in the learner's browser
(Pyodide); only a submission comes here, to be run on the private cases in the sandbox."""

import asyncio
from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from sqlstepper.python_grading import grade_program, load_python_keys, published_python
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


def _error(error: GradingError) -> JSONResponse:
    return JSONResponse(
        {"error": {"code": error.code, "message": error.message}},
        status_code=error.status,
        headers={"Cache-Control": "no-store"},
    )


@router.post("/api/python/grade")
async def grade(request: Request):
    global _waiting
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            return _error(GradingError("INVALID_REQUEST", "The request is too large.", 413))
        raw.extend(chunk)
    try:
        body = PythonGradeIn.model_validate_json(bytes(raw))
        index = published_python()
        keys = load_python_keys()
    except ValidationError:
        return _error(GradingError("INVALID_REQUEST", "The grading request is not valid."))
    except GradingError as caught:
        return _error(caught)
    if _waiting >= MAX_WAITING:
        return _error(GradingError("BUSY", "Many programs are being graded. Try again soon.", 503))
    _waiting += 1
    try:
        async with RUNNING:
            result = await run_in_threadpool(
                grade_program, index, keys, body.lesson_id, body.exercise_id, body.code, body.lang
            )
    except GradingError as caught:
        return _error(caught)
    finally:
        _waiting -= 1
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
