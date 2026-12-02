"""System Design over HTTP (spec 067): the nodes and questions, and grading."""

import re

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from sqlstepper import premium_api, rewards, system_design

router = APIRouter(prefix="/api/system", tags=["system"])
ID = r"^sys-[a-z0-9-]{1,80}$"


@router.get("")
def listing(request: Request):
    """Every node and question without answers, and which ones this viewer got right."""
    account = premium_api.viewer(request)
    solved = sorted(e["item"] for e in rewards.events(account) if e["kind"] == "sys-quiz")
    return JSONResponse(
        {**system_design.catalog(), "solved": solved},
        headers={"Cache-Control": "private, no-store"},
    )


class CheckIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    choice: list[int] | None = Field(default=None, max_length=8)
    pairs: list[int] | None = Field(default=None, max_length=12)
    order: list[int] | None = Field(default=None, max_length=12)
    answers: list[list[int]] | None = Field(default=None, max_length=10)


@router.post("/{item_id}/check")
def check(item_id: str, body: CheckIn, request: Request):
    if re.fullmatch(ID, item_id) is None:
        raise HTTPException(404, {"message": "No such question."})
    result = system_design.grade(item_id, body.model_dump(exclude_none=True))
    result["earned"] = False
    if result["correct"]:
        level = system_design.item(item_id)["level"]
        xp = system_design.XP.get(level, 10)
        new = rewards.record(
            premium_api.viewer(request), "sys-quiz", item_id, xp, system_design.CHALK
        )
        result["earned"] = {"xp": xp, "chalk": system_design.CHALK} if new else False
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
