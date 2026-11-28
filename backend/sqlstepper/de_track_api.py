"""The Data Engineer track over HTTP (spec 066): the questions, checking, and the answer."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from sqlstepper import de_track, premium_api, rewards

router = APIRouter(prefix="/api/de-track", tags=["de-track"])
ID = r"^de-[a-z0-9-]{1,80}$"


@router.get("")
def listing(request: Request):
    """Every question without its answer, and which ones this viewer has solved."""
    account = premium_api.viewer(request)
    solved = sorted(e["item"] for e in rewards.events(account) if e["kind"] == "de-quiz")
    return JSONResponse(
        {**de_track.catalog(), "solved": solved},
        headers={"Cache-Control": "private, no-store"},
    )


class CheckIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    choice: list[int] | None = Field(default=None, max_length=8)
    pairs: list[int] | None = Field(default=None, max_length=12)
    order: list[int] | None = Field(default=None, max_length=12)


@router.post("/{item_id}/check")
def check(item_id: str, body: CheckIn, request: Request):
    if not _valid(item_id):
        raise HTTPException(404, {"message": "No such question."})
    result = de_track.check(item_id, body.model_dump(exclude_none=True))
    if result["correct"]:
        level = de_track.item(item_id)["level"]
        xp = de_track.XP.get(level, 10)
        new = rewards.record(premium_api.viewer(request), "de-quiz", item_id, xp, de_track.CHALK)
        result["earned"] = {"xp": xp, "chalk": de_track.CHALK} if new else False
        # Right: the explanation comes with the verdict.
        result["explain"] = de_track.answers()[item_id]["explain"]
    return JSONResponse(result, headers={"Cache-Control": "no-store"})


@router.get("/{item_id}/answer")
def answer(item_id: str, request: Request):
    """The answer without solving: opened with chalk (spec 065), or solved already."""
    if not _valid(item_id):
        raise HTTPException(404, {"message": "No such question."})
    de_track.item(item_id)
    if not rewards.opened(premium_api.viewer(request), item_id, "solution"):
        raise HTTPException(
            402,
            {"needs": "chalk", "what": "solution", "cost": rewards.price(item_id, "solution")},
        )
    return JSONResponse(de_track.answer(item_id), headers={"Cache-Control": "no-store"})


def _valid(item_id: str) -> bool:
    import re

    return re.fullmatch(ID, item_id) is not None
