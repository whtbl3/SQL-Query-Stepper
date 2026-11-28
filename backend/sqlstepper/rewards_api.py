"""Chalk over HTTP (spec 065): the viewer's wallet and activity, and spending chalk."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from sqlstepper import auth, premium, premium_api, rewards

router = APIRouter(prefix="/api/rewards", tags=["rewards"])


def _known(item: str) -> bool:
    """A real interview problem: chalk is never spent on a name that opens nothing."""
    if item.startswith("pyi-"):
        from sqlstepper import python_interviews

        return any(p["id"] == item for p in python_interviews.catalog()["problems"])
    from sqlstepper import interview_api

    return any(case["id"] == item for case in interview_api.catalog()["cases"])


def _library() -> dict[str, dict[str, str]]:
    """Every interview problem's difficulty, by id, SQL and Python apart (the skills chart)."""
    from sqlstepper import interview_api, python_interviews

    return {
        "sql": {c["id"]: c.get("difficulty", "Medium") for c in interview_api.catalog()["cases"]},
        "python": {
            p["id"]: p.get("difficulty", "Medium") for p in python_interviews.catalog()["problems"]
        },
    }


def _counts(library: dict, solved: set[str]) -> dict:
    out = {}
    for area, problems in library.items():
        total = {"Easy": 0, "Medium": 0, "Hard": 0}
        done = dict(total)
        for item, level in problems.items():
            level = level if level in total else "Medium"
            total[level] += 1
            done[level] += item in solved
        out[area] = {"total": total, "solved": done}
    return out


@router.get("")
def mine(request: Request):
    account = premium_api.viewer(request)
    personal = bool(account and account.personal)
    if personal:
        rewards.welcome(account)
    found = rewards.wallet(account)
    events = rewards.events(account)
    body = {
        "signed_in": account is not None,
        "personal": personal,
        # The shared account and the owner open everything without chalk.
        "free": premium.always(account),
        "balance": found.balance,
        "earned": found.earned,
        "spent": found.spent,
        "prices": rewards.PRICES,
        "rates": {
            "interview": {k: {"xp": v[0], "chalk": v[1]} for k, v in rewards.INTERVIEW.items()},
            "exercise": rewards.EXERCISE[1],
            "welcome": rewards.WELCOME,
        },
        # The profile page's head: only ever the viewer's own.
        "profile": auth.profile_of(account.user_id) if personal else None,
        "events": events,
        # By area and difficulty: the library's size and what this viewer solved.
        "interviews": _counts(
            _library(),
            {e["item"] for e in events if e["kind"] in rewards.SOLVED},
        ),
        "unlocks": rewards.unlocks(account),
    }
    return JSONResponse(body, headers={"Cache-Control": "private, no-store"})


class UnlockIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    item: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,99}$")
    what: str = Field(pattern=r"^(hidden|solution)$")


@router.post("/unlock")
def unlock(body: UnlockIn, request: Request):
    account = premium_api.viewer(request)
    if account is None:
        raise HTTPException(401, {"message": "Sign in with Google to use chalk."})
    if not _known(body.item):
        raise HTTPException(404, {"message": "No such problem."})
    if not account.personal and not premium.always(account):
        raise HTTPException(403, {"message": "This account keeps no chalk."})
    try:
        found = rewards.unlock(account, body.item, body.what)
    except rewards.NotEnoughChalk as error:
        raise HTTPException(
            409, {"message": str(error), "balance": error.balance, "cost": error.cost}
        ) from error
    return {"unlocked": True, "balance": found.balance}
