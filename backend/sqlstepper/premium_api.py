"""Premium over HTTP (spec 063): the viewer's Premium, redeeming a code, and the check other
APIs call before they hand out or grade Premium content."""

import json
import re

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from sqlstepper import access, auth, premium

router = APIRouter(prefix="/api/premium", tags=["premium"])

# The early-supporter offer (decided 2026-11-26): 390,000 VND for 12 months, first 100 buyers.
# Buying arrives with spec 064; until then every place is left.
OFFER = {"price_vnd": 390_000, "months": 12, "places": 100}
NEEDS = {"needs": "premium", "message": "This is part of Chalkline Premium."}


def viewer(request: Request) -> auth.Account | None:
    return auth.account_of(request.cookies.get(auth.COOKIE))


def address_of(request: Request) -> str | None:
    """The browser's address: the first hop Vercel and Caddy saw, else the socket's."""
    forwarded = request.headers.get("x-forwarded-for", "")
    first = forwarded.split(",")[0].strip()
    return first or (request.client.host if request.client else None)


def allowed(request: Request) -> bool:
    return premium.has_premium(viewer(request))


def require_premium(request: Request) -> None:
    """402 unless the viewer has Premium: the content, its grading and its answers stay here."""
    if not allowed(request):
        raise HTTPException(402, NEEDS)


def _sold() -> int:
    return 0  # spec 064 counts early-supporter purchases


@router.get("")
def mine(request: Request):
    account = viewer(request)
    until = premium.premium_until(account)
    return {
        "enabled": premium.enabled(),
        "signed_in": account is not None,
        "personal": bool(account and account.personal),
        "premium": premium.has_premium(account),
        "always": premium.always(account),
        "until": until.isoformat() if until else None,
        "offer": {**OFFER, "left": max(OFFER["places"] - _sold(), 0)},
        # Which course levels are Premium (content/access.yaml), for the course pages' marks.
        "courses": access.rules().get("courses") or {},
    }


class RedeemIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    code: str = Field(min_length=1, max_length=64)


@router.post("/redeem")
def redeem(body: RedeemIn, request: Request):
    account = viewer(request)
    if account is None:
        raise HTTPException(401, {"message": "Sign in with Google to redeem a code."})
    try:
        result = premium.redeem(account, body.code, address=address_of(request))
    except premium.TooManyTries as error:
        raise HTTPException(429, {"message": str(error)}) from error
    except premium.CodeRefused as error:
        raise HTTPException(400, {"message": str(error)}) from error
    return {"premium": True, "until": result.until.isoformat(), "months": result.months}


# --- Premium content left out of the build (spec 063) --------------------------------------


PRIVATE = {"Cache-Control": "private, no-store"}
# What the build moves out of a Premium lesson: its text and its activities, in both languages.
MOVED = ("blocks", "exercises", "quizzes")


def _content(course: str):
    if course == "python":
        from sqlstepper.python_grading import published_python

        return published_python()
    from sqlstepper.pg_api import published_content

    return published_content()


@router.get("/lesson/{lesson_id}")
def premium_lesson(lesson_id: str, request: Request):
    """The parts of a Premium lesson the build leaves out, for a viewer with Premium."""
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,99}", lesson_id):
        raise HTTPException(404, "Lesson not found")
    course = "python" if lesson_id.startswith("python-") else "sql"
    lesson = next(
        (item for item in _content(course).get("lessons", []) if item.get("id") == lesson_id), None
    )
    if lesson is None or not access.lesson_is_premium(lesson_id, course, lesson.get("level_id")):
        raise HTTPException(404, "Lesson not found")
    require_premium(request)
    english = lesson.get("en") or None
    body = {key: lesson.get(key) for key in MOVED} | {
        "en": {key: english.get(key) for key in MOVED} if english else None
    }
    return JSONResponse(body, headers=PRIVATE)


@router.get("/legacy/{unit_id}")
def premium_legacy(unit_id: str, request: Request):
    """A Premium lesson of the older format (intermediate-03.json…)."""
    if not re.fullmatch(r"(basic|intermediate|advanced)-\d{2}", unit_id):
        raise HTTPException(404, "Lesson not found")
    path = access.LEGACY / f"{unit_id}.json"
    if not path.is_file() or not access.lesson_is_premium(unit_id):
        raise HTTPException(404, "Lesson not found")
    require_premium(request)
    return JSONResponse(json.loads(path.read_text(encoding="utf-8")), headers=PRIVATE)


@router.get("/modeling/{slug}")
def premium_modeling(slug: str, request: Request):
    """A data modeling exercise (spec 052), served only with Premium when it is Premium."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", slug):
        raise HTTPException(404, "Exercise not found")
    path = access.MODELING / f"{slug}.json"
    if not path.is_file():
        raise HTTPException(404, "Exercise not found")
    if access.modeling_is_premium(slug):
        require_premium(request)
    exercise = json.loads(path.read_text(encoding="utf-8"))
    from sqlstepper import rewards

    # The answer (the editorial, the reference schema, the alternatives) costs chalk, as an
    # interview's does (spec 065); the draft is graded by `fair`, worked out at build time.
    if not rewards.opened(viewer(request), rewards.modeling_item(slug), "solution"):
        for key in ("editorial", "reference", "alternatives"):
            exercise.pop(key, None)
        for key in ("editorial", "alternatives"):
            (exercise.get("en") or {}).pop(key, None)
        exercise["solution_locked"] = True
    return JSONResponse(exercise, headers=PRIVATE)
