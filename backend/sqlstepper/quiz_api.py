"""Quiz grading endpoint; private answers never enter Content System's public index."""

import os
from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from sqlstepper import access, premium_api
from sqlstepper.content_system import load_content
from sqlstepper.pg_api import published_content
from sqlstepper.pg_runner import RunnerError
from sqlstepper.python_grading import load_python_keys, published_python, quiz_keys
from sqlstepper.quiz_grading import GradingError, grade_quiz, load_keys

router = APIRouter()


class GradeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    quiz_id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=100)
    # A choice: the picked options. matching: each left item's right item.
    option_ids: list[str] = Field(default_factory=list, max_length=20)
    matches: dict[str, str] | None = Field(default=None, max_length=20)
    preview: bool = False
    # The language the lesson is read in (spec 060): the explanation comes in it.
    lang: Literal["vi", "en"] = "vi"


def _locked(request: Request, index, lesson_id: str, course: str) -> JSONResponse | None:
    """A Premium level's quizzes are graded only with Premium (spec 063)."""
    lesson = next((item for item in index.get("lessons", []) if item.get("id") == lesson_id), None)
    level = lesson.get("level_id") if lesson else None
    if access.lesson_is_premium(lesson_id, course, level) and not premium_api.allowed(request):
        return JSONResponse(
            premium_api.NEEDS, status_code=402, headers={"Cache-Control": "no-store"}
        )
    return None


@router.post("/api/content/quiz/grade")
async def grade(request: Request):
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 8192:
            return JSONResponse(
                {"error": {"code": "INVALID_REQUEST", "message": "The request is too large."}},
                status_code=413,
            )
        raw.extend(chunk)
    try:
        body = GradeIn.model_validate_json(bytes(raw))
        if body.lesson_id.startswith("python-") and not body.preview:
            # The Python course (spec 061): its own lessons and keys, the same grading.
            index = published_python()
            if refused := _locked(request, index, body.lesson_id, "python"):
                return refused
            result = grade_quiz(
                index,
                quiz_keys(index, load_python_keys()),
                body.lesson_id,
                body.quiz_id,
                body.option_ids,
                matches=body.matches,
                lang=body.lang,
            )
            return JSONResponse(result, headers={"Cache-Control": "no-store"})
        if body.preview:
            if os.getenv("CHALKLINE_ENABLE_DRAFT_GRADING") != "1":
                raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
            index, _warnings = load_content(include_drafts=True)
        else:
            index = published_content()
        if refused := _locked(request, index, body.lesson_id, "sql"):
            return refused
        result = grade_quiz(
            index,
            load_keys(),
            body.lesson_id,
            body.quiz_id,
            body.option_ids,
            allow_draft=body.preview,
            matches=body.matches,
            lang=body.lang,
        )
        return JSONResponse(result, headers={"Cache-Control": "no-store"})
    except ValidationError:
        error = GradingError("INVALID_REQUEST", "The quiz request is not valid.")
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
