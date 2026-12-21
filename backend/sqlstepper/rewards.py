"""Chalk (spec 065): what a Google account earns by solving, and spends to open what an
interview keeps back: its hidden tests and its answer.

Earning happens on the server only, when the server itself grades a submission correct, and
once per item (the primary key): a problem solved twice pays once. Spending is one write
transaction that checks the balance and records the unlock, so a double click spends once.
The balance is never stored: it is what was earned minus what was spent.

Who pays nothing: a viewer who already solved the problem (its answer and tests are theirs
then), and the shared account and the owner (premium.always), as with Premium.
"""

import time
from dataclasses import dataclass

from sqlstepper import auth, premium
from sqlstepper.auth import Account

# What a first correct submit earns, by difficulty: (XP, chalk).
INTERVIEW = {"Easy": (20, 2), "Medium": (30, 3), "Hard": (50, 5)}
# A lesson exercise the server graded correct: chalk only (its XP is the lesson step's).
EXERCISE = (0, 1)
PRICES = {"hidden": 3, "solution": 5}
# A Data Engineer track question's answer (spec 066): a question is smaller than a problem.
QUESTION_PRICE = 2
# A new Google account starts with WELCOME chalk (kept, owner 2026-11-28): enough to try one
# unlock before the first solve.
WELCOME = 5
KINDS = {
    "sql-interview",
    "python-interview",
    "sql-exercise",
    "python-exercise",
    "welcome",
    # Which tool solved a SQL interview problem ("pandas:<id>"): the skills chart only.
    "skill",
    # A modeling draft the browser found complete: XP and the chart, never chalk (the check
    # runs in the browser, so the server cannot vouch for it).
    "modeling",
    # A Data Engineer track question answered right (spec 066).
    "de-quiz",
    # A System Design question answered right (spec 067).
    "sys-quiz",
}
MODELING_XP = 30
# The tool groups a SQL interview answer counts towards.
TOOLS = {
    "postgres": "sql",
    "sqlite": "sql",
    "duckdb": "sql",
    "pandas": "pandas",
    "pyspark": "pyspark",
}
SOLVED = ("sql-interview", "python-interview", "de-quiz")


class NotEnoughChalk(Exception):
    def __init__(self, balance: int, cost: int):
        super().__init__(f"This costs {cost} chalk; you have {balance}.")
        self.balance = balance
        self.cost = cost


@dataclass(frozen=True)
class Wallet:
    balance: int
    earned: int
    spent: int


def price(item: str, what: str) -> int:
    """What opening an item costs: a track question's answer is cheaper than a problem's."""
    if item.startswith("de-") and what == "solution":
        from sqlstepper import de_track

        found = next((i for i in de_track.catalog()["items"] if i["id"] == item), None)
        if found and found["kind"] in ("mcq", "matching", "ordering"):
            return QUESTION_PRICE
    return PRICES[what]


def modeling_item(slug: str) -> str:
    """A modeling exercise's name in the wallet: apart from interview ids."""
    return f"modeling-{slug}"


def _personal(account: Account | None) -> int | None:
    return account.user_id if account is not None and account.personal else None


def record(account: Account | None, kind: str, item: str, xp: int, chalk: int) -> bool:
    """Credit an item once; False when it was credited before or nobody is signed in."""
    assert kind in KINDS
    user = _personal(account)
    if user is None:
        return False
    with auth._db() as db:
        cursor = db.execute(
            """INSERT INTO reward_events (user_id, kind, item, at, xp, chalk)
               VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING""",
            (user, kind, item, int(time.time()), xp, chalk),
        )
        return cursor.rowcount == 1


def _gain(new: bool, xp: int, chalk: int) -> dict | bool:
    """What a grade answers: the XP and chalk this submit earned, or False when it earned
    nothing (solved before, or nobody signed in)."""
    return {"xp": xp, "chalk": chalk} if new else False


def solved_interview(account: Account | None, kind: str, item: str, difficulty: str):
    xp, chalk = INTERVIEW.get(difficulty, INTERVIEW["Medium"])
    return _gain(record(account, kind, item, xp, chalk), xp, chalk)


def solved_with(account: Account | None, item: str, engine: str) -> None:
    """Remember the tool a SQL interview problem was solved with, once per tool."""
    record(account, "skill", f"{TOOLS.get(engine, 'sql')}:{item}", 0, 0)


def modeled(account: Account | None, slug: str):
    return _gain(record(account, "modeling", slug, MODELING_XP, 0), MODELING_XP, 0)


def solved_exercise(account: Account | None, kind: str, item: str):
    return _gain(record(account, kind, item, *EXERCISE), *EXERCISE)


def welcome(account: Account | None) -> None:
    """The first chalk, given once, so a new learner can try an unlock."""
    record(account, "welcome", "welcome", 0, WELCOME)


def wallet(account: Account | None) -> Wallet:
    user = _personal(account)
    if user is None:
        return Wallet(0, 0, 0)
    with auth._db() as db:
        earned = db.execute(
            "SELECT COALESCE(SUM(chalk), 0) FROM reward_events WHERE user_id = ?", (user,)
        ).fetchone()[0]
        spent = db.execute(
            "SELECT COALESCE(SUM(cost), 0) FROM reward_unlocks WHERE user_id = ?", (user,)
        ).fetchone()[0]
    return Wallet(earned - spent, earned, spent)


def events(account: Account | None) -> list[dict]:
    user = _personal(account)
    if user is None:
        return []
    with auth._db() as db:
        rows = db.execute(
            """SELECT kind, item, at, xp, chalk FROM reward_events
               WHERE user_id = ? ORDER BY at, rowid""",
            (user,),
        ).fetchall()
    return [dict(zip(("kind", "item", "at", "xp", "chalk"), row, strict=True)) for row in rows]


def unlocks(account: Account | None) -> list[dict]:
    user = _personal(account)
    if user is None:
        return []
    with auth._db() as db:
        rows = db.execute(
            "SELECT item, what, cost, at FROM reward_unlocks WHERE user_id = ? ORDER BY at, rowid",
            (user,),
        ).fetchall()
    return [dict(zip(("item", "what", "cost", "at"), row, strict=True)) for row in rows]


def solved(account: Account | None, item: str) -> bool:
    user = _personal(account)
    if user is None:
        return False
    with auth._db() as db:
        return (
            db.execute(
                f"""SELECT 1 FROM reward_events WHERE user_id = ? AND item = ?
                    AND kind IN ({",".join("?" * len(SOLVED))})""",
                (user, item, *SOLVED),
            ).fetchone()
            is not None
        )


def opened(account: Account | None, item: str, what: str) -> bool:
    """Whether this viewer sees an item's hidden tests or answer."""
    if premium.always(account) or solved(account, item):
        return True
    user = _personal(account)
    if user is None:
        return False
    with auth._db() as db:
        return (
            db.execute(
                "SELECT 1 FROM reward_unlocks WHERE user_id = ? AND item = ? AND what = ?",
                (user, item, what),
            ).fetchone()
            is not None
        )


def unlock(account: Account, item: str, what: str) -> Wallet:
    """Spend chalk on an item's hidden tests or answer; free when already opened."""
    assert what in PRICES
    user = _personal(account)
    if user is None or opened(account, item, what):
        return wallet(account)
    cost = price(item, what)
    with auth._db() as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            balance = (
                db.execute(
                    "SELECT COALESCE(SUM(chalk), 0) FROM reward_events WHERE user_id = ?", (user,)
                ).fetchone()[0]
                - db.execute(
                    "SELECT COALESCE(SUM(cost), 0) FROM reward_unlocks WHERE user_id = ?", (user,)
                ).fetchone()[0]
            )
            if balance < cost:
                raise NotEnoughChalk(balance, cost)
            db.execute(
                """INSERT INTO reward_unlocks (user_id, item, what, cost, at)
                   VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING""",
                (user, item, what, cost, int(time.time())),
            )
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
    return wallet(account)
