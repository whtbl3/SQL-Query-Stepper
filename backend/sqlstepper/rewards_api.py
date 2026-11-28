"""Chalk over HTTP (spec 065): the viewer's wallet and activity, and spending chalk."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from sqlstepper import auth, premium, premium_api, rewards

router = APIRouter(prefix="/api/rewards", tags=["rewards"])


def _known(item: str) -> bool:
    """A real problem: chalk is never spent on a name that opens nothing."""
    if item.startswith("de-"):
        from sqlstepper import de_track

        return any(i["id"] == item for i in de_track.catalog()["items"])
    if item.startswith("modeling-"):
        from sqlstepper import access

        return (access.MODELING / f"{item.removeprefix('modeling-')}.json").is_file()
    if item.startswith("pyi-"):
        from sqlstepper import python_interviews

        return any(p["id"] == item for p in python_interviews.catalog()["problems"])
    from sqlstepper import interview_api

    return any(case["id"] == item for case in interview_api.catalog()["cases"])


LEVELS = ("Easy", "Medium", "Hard")


def _library() -> dict[str, dict[str, str]]:
    """Every problem's level, by id: SQL interviews, Python interviews, modeling exercises."""
    import json

    from sqlstepper import access, interview_api, python_interviews

    return {
        "sql": {c["id"]: c.get("difficulty", "Medium") for c in interview_api.catalog()["cases"]},
        "python": {
            p["id"]: p.get("difficulty", "Medium") for p in python_interviews.catalog()["problems"]
        },
        "modeling": {
            path.stem: json.loads(path.read_text(encoding="utf-8")).get("level", "Medium")
            for path in sorted(access.MODELING.glob("*.json"))
        },
    }


def _skills(events: list[dict]) -> dict:
    """By skill and level: how many problems there are and how many this viewer solved. A
    SQL interview problem counts for the tool it was solved with (SQL, pandas, PySpark);
    one solved before tools were remembered counts for SQL."""
    library = _library()
    tools: dict[str, set[str]] = {"sql": set(), "pandas": set(), "pyspark": set()}
    for e in events:
        if e["kind"] == "skill":
            tool, _, item = e["item"].partition(":")
            tools.setdefault(tool, set()).add(item)
    remembered = set().union(*tools.values())
    solved = {
        **tools,
        "python": {e["item"] for e in events if e["kind"] == "python-interview"},
        "modeling": {e["item"] for e in events if e["kind"] == "modeling"},
    }
    solved["sql"] |= {
        e["item"] for e in events if e["kind"] == "sql-interview" and e["item"] not in remembered
    }
    out = {}
    for skill, items in solved.items():
        problems = library[
            "python" if skill == "python" else skill if skill == "modeling" else "sql"
        ]
        total = dict.fromkeys(LEVELS, 0)
        done = dict.fromkeys(LEVELS, 0)
        for item, level in problems.items():
            level = level if level in total else "Medium"
            total[level] += 1
            done[level] += item in items
        out[skill] = {"total": total, "solved": done}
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
        "prices": {**rewards.PRICES, "question": rewards.QUESTION_PRICE},
        "rates": {
            "interview": {k: {"xp": v[0], "chalk": v[1]} for k, v in rewards.INTERVIEW.items()},
            "exercise": rewards.EXERCISE[1],
            "welcome": rewards.WELCOME,
        },
        # The profile page's head: only ever the viewer's own.
        "profile": auth.profile_of(account.user_id) if personal else None,
        "events": events,
        # By skill and level: the library's size and what this viewer solved.
        "skills": _skills(events),
        "unlocks": rewards.unlocks(account),
    }
    return JSONResponse(body, headers={"Cache-Control": "private, no-store"})


class UnlockIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    item: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,99}$")
    what: str = Field(pattern=r"^(hidden|solution)$")


class ModeledIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    slug: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,80}$")


@router.post("/modeling")
def modeling(body: ModeledIn, request: Request):
    """The browser found a modeling draft complete: XP and the skills chart, once."""
    from sqlstepper import access

    account = premium_api.viewer(request)
    if not (access.MODELING / f"{body.slug}.json").is_file():
        raise HTTPException(404, {"message": "No such exercise."})
    return {"earned": rewards.modeled(account, body.slug)}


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
