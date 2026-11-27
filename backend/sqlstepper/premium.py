"""Premium periods and gift codes (spec 063), kept in the accounts database.

A personal (Google) account holds Premium until a date. A gift code adds its length, 1 or 3
calendar months, to the later of today and that date. Codes are stored hashed: the code is
shown once, when it is made. Redeeming is one write transaction, so a single-use code
redeemed twice at the same moment lets one through. Ten failed tries in an hour, from one
account or one address, stop redeeming for that account or address for the rest of the hour.
The shared account and the owner's emails (CHALKLINE_OWNER_EMAILS) always have Premium, and
CHALKLINE_PREMIUM=off turns every check off.

The owner manages codes on the server, never through the site:
    python -m sqlstepper.premium codes create --months 3 --count 30 --note "class 12A"
    python -m sqlstepper.premium codes list
    python -m sqlstepper.premium codes disable CHALK-XXXX-XXXX-XXXX
    python -m sqlstepper.premium grant someone@gmail.com --months 1
    python -m sqlstepper.premium status someone@gmail.com
    python -m sqlstepper.premium redemptions
"""

import argparse
import calendar
import datetime as dt
import hashlib
import os
import re
import secrets
import sys
from dataclasses import dataclass

from sqlstepper import auth
from sqlstepper.auth import Account

MONTHS = (1, 3)
TRIES = 10
WINDOW = 3600
# Crockford's base32 without 0, 1, I, L, O, U: nothing reads as something else.
ALPHABET = "23456789ABCDEFGHJKMNPQRSTVWXYZ"
CODE = re.compile(r"^CHALK([A-Z0-9]{4})([A-Z0-9]{4})([A-Z0-9]{4})$")


class CodeRefused(Exception):
    """A code that cannot be redeemed, with the one message the learner sees."""


class TooManyTries(Exception):
    """Too many failed codes in the last hour from this account or address."""


@dataclass(frozen=True)
class Redemption:
    until: dt.datetime
    months: int


def enabled() -> bool:
    return os.environ.get("CHALKLINE_PREMIUM", "on").lower() != "off"


def _now(now: dt.datetime | None) -> dt.datetime:
    return now or dt.datetime.now(dt.UTC)


def _epoch(moment: dt.datetime) -> int:
    return int(moment.timestamp())


def _moment(epoch: int) -> dt.datetime:
    return dt.datetime.fromtimestamp(epoch, dt.UTC)


def add_months(moment: dt.datetime, months: int) -> dt.datetime:
    """The same day `months` calendar months later; the month's last day when it is shorter."""
    index = moment.month - 1 + months
    year, month = moment.year + index // 12, index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def _normal(code: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", code.upper())


def _hash(code: str) -> str:
    return hashlib.sha256(_normal(code).encode()).hexdigest()


def _owner_emails() -> set[str]:
    raw = os.environ.get("CHALKLINE_OWNER_EMAILS", "")
    return {item.strip().lower() for item in raw.split(",") if item.strip()}


def _email_of(user_id: int) -> str | None:
    with auth._db() as db:
        row = db.execute("SELECT email FROM users WHERE id = ?", (user_id,)).fetchone()
    return (row[0] or "").lower() if row else None


def premium_until(account: Account | None) -> dt.datetime | None:
    """The end of the account's Premium period, if it has one (past or future)."""
    if account is None or account.user_id is None:
        return None
    with auth._db() as db:
        row = db.execute(
            "SELECT ends_at FROM premium_periods WHERE user_id = ?", (account.user_id,)
        ).fetchone()
    return _moment(row[0]) if row else None


def always(account: Account | None) -> bool:
    """The shared account and the owner: Premium without a period."""
    if account is None:
        return False
    if account.user_id is None:
        return True
    owners = _owner_emails()
    return bool(owners) and _email_of(account.user_id) in owners


def has_premium(account: Account | None, now: dt.datetime | None = None) -> bool:
    if not enabled() or always(account):
        return True
    until = premium_until(account)
    return until is not None and until > _now(now)


def _keys(account: Account | None, address: str | None) -> list[str]:
    keys = []
    if account is not None and account.user_id is not None:
        keys.append(f"user:{account.user_id}")
    if address:
        keys.append(f"ip:{address}")
    return keys


def check_tries(account: Account | None, address: str | None, now=None) -> None:
    since = _epoch(_now(now)) - WINDOW
    with auth._db() as db:
        for key in _keys(account, address):
            (count,) = db.execute(
                "SELECT COUNT(*) FROM premium_failures WHERE key = ? AND at > ?", (key, since)
            ).fetchone()
            if count >= TRIES:
                raise TooManyTries("Too many codes tried in the last hour. Try again later.")


def _fail(account, address, now) -> None:
    at = _epoch(_now(now))
    with auth._db() as db:
        db.execute("DELETE FROM premium_failures WHERE at < ?", (at - 2 * WINDOW,))
        db.executemany(
            "INSERT INTO premium_failures (key, at) VALUES (?, ?)",
            [(key, at) for key in _keys(account, address)],
        )


def _extend(db, user_id: int, months: int, now: dt.datetime) -> dt.datetime:
    row = db.execute("SELECT ends_at FROM premium_periods WHERE user_id = ?", (user_id,)).fetchone()
    start = max(now, _moment(row[0])) if row else now
    until = add_months(start, months)
    db.execute(
        """INSERT INTO premium_periods (user_id, ends_at, updated_at) VALUES (?, ?, ?)
           ON CONFLICT (user_id) DO UPDATE
           SET ends_at = excluded.ends_at, updated_at = excluded.updated_at""",
        (user_id, _epoch(until), _epoch(now)),
    )
    return until


def redeem(
    account: Account | None, code: str, now: dt.datetime | None = None, address: str | None = None
) -> Redemption:
    """Adds the code's months to the account's Premium; raises CodeRefused or TooManyTries."""
    if account is None or account.user_id is None:
        raise CodeRefused("Sign in with Google to redeem a code.")
    moment = _now(now)
    check_tries(account, address, moment)
    digest = _hash(code)
    refused = None
    with auth._db() as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            row = db.execute(
                """SELECT months, max_uses, uses, expires_at, disabled, note
                   FROM premium_codes WHERE code_hash = ?""",
                (digest,),
            ).fetchone()
            if row is None or not CODE.match(_normal(code)):
                refused = "This is not a valid code. Check it and try again."
            else:
                months, max_uses, uses, expires_at, disabled, note = row
                again = db.execute(
                    "SELECT 1 FROM premium_redemptions WHERE code_hash = ? AND user_id = ?",
                    (digest, account.user_id),
                ).fetchone()
                if disabled:
                    refused = "This code is no longer valid."
                elif expires_at is not None and _epoch(moment) > expires_at:
                    refused = "This code has expired."
                elif again:
                    refused = "You have already used this code."
                elif uses >= max_uses:
                    refused = "This code has already been used."
            if refused:
                db.execute("ROLLBACK")
            else:
                db.execute(
                    "UPDATE premium_codes SET uses = uses + 1 WHERE code_hash = ?", (digest,)
                )
                until = _extend(db, account.user_id, months, moment)
                db.execute(
                    """INSERT INTO premium_redemptions
                       (code_hash, user_id, months, ends_at, at, note) VALUES (?, ?, ?, ?, ?, ?)""",
                    (digest, account.user_id, months, _epoch(until), _epoch(moment), note),
                )
                db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
    if refused:
        _fail(account, address, moment)
        raise CodeRefused(refused)
    return Redemption(until=until, months=months)


def _new_code() -> str:
    groups = ["".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(3)]
    return "CHALK-" + "-".join(groups)


def create_codes(
    months: int,
    count: int = 1,
    uses: int = 1,
    expires: dt.date | None = None,
    note: str | None = None,
    now: dt.datetime | None = None,
) -> list[str]:
    """New codes, shown this once: only their hash is kept."""
    if months not in MONTHS:
        raise ValueError(f"A code lasts {' or '.join(map(str, MONTHS))} months")
    if count < 1 or uses < 1:
        raise ValueError("count and uses must be at least 1")
    expires_at = (
        _epoch(dt.datetime.combine(expires, dt.time(23, 59, 59), dt.UTC)) if expires else None
    )
    made = []
    with auth._db() as db:
        while len(made) < count:
            code = _new_code()
            try:
                db.execute(
                    """INSERT INTO premium_codes
                       (code_hash, hint, months, max_uses, expires_at, note, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (_hash(code), code[-4:], months, uses, expires_at, note, _epoch(_now(now))),
                )
            except auth.sqlite3.IntegrityError:
                continue  # the same code twice: draw again
            made.append(code)
    return made


def disable_code(code: str) -> bool:
    with auth._db() as db:
        changed = db.execute(
            "UPDATE premium_codes SET disabled = 1 WHERE code_hash = ?", (_hash(code),)
        ).rowcount
    return changed > 0


def list_codes() -> list[dict]:
    with auth._db() as db:
        rows = db.execute(
            """SELECT hint, months, uses, max_uses, expires_at, disabled, note, created_at
               FROM premium_codes ORDER BY created_at, hint"""
        ).fetchall()
    return [
        {
            "hint": hint,
            "months": months,
            "uses": uses,
            "max_uses": max_uses,
            "expires": _moment(expires).date().isoformat() if expires else None,
            "disabled": bool(disabled),
            "note": note,
            "created": _moment(created).date().isoformat(),
        }
        for hint, months, uses, max_uses, expires, disabled, note, created in rows
    ]


def _user_by_email(email: str) -> int:
    with auth._db() as db:
        row = db.execute(
            "SELECT id FROM users WHERE lower(email) = ?", (email.strip().lower(),)
        ).fetchone()
    if not row:
        raise LookupError(f"No account signed in with {email}")
    return row[0]


def grant(email: str, months: int, now: dt.datetime | None = None) -> dt.datetime:
    """Premium given by the owner, without a code (recorded as a redemption)."""
    user_id = _user_by_email(email)
    moment = _now(now)
    with auth._db() as db:
        db.execute("BEGIN IMMEDIATE")
        until = _extend(db, user_id, months, moment)
        db.execute(
            """INSERT INTO premium_redemptions (code_hash, user_id, months, ends_at, at, note)
               VALUES (NULL, ?, ?, ?, ?, 'granted')""",
            (user_id, months, _epoch(until), _epoch(moment)),
        )
        db.execute("COMMIT")
    return until


def status(email: str) -> dict:
    user_id = _user_by_email(email)
    account = Account(name=email, user_id=user_id)
    until = premium_until(account)
    return {
        "email": email,
        "premium": has_premium(account),
        "always": always(account),
        "until": until.isoformat() if until else None,
    }


def redemptions() -> list[dict]:
    with auth._db() as db:
        rows = db.execute(
            """SELECT u.email, r.months, r.ends_at, r.at, r.note, c.hint
               FROM premium_redemptions r JOIN users u ON u.id = r.user_id
               LEFT JOIN premium_codes c ON c.code_hash = r.code_hash
               ORDER BY r.at"""
        ).fetchall()
    return [
        {
            "email": email,
            "months": months,
            "until": _moment(ends).isoformat(),
            "at": _moment(at).isoformat(),
            "note": note,
            "code": hint,
        }
        for email, months, ends, at, note, hint in rows
    ]


def reset() -> None:
    """Forgets every period, code, redemption and failure (tests)."""
    with auth._db() as db:
        for table in (
            "premium_periods",
            "premium_codes",
            "premium_redemptions",
            "premium_failures",
        ):
            db.execute(f"DELETE FROM {table}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m sqlstepper.premium",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    codes = commands.add_parser("codes", help="make, list or disable gift codes")
    action = codes.add_subparsers(dest="action", required=True)
    make = action.add_parser("create")
    make.add_argument("--months", type=int, choices=MONTHS, required=True)
    make.add_argument("--count", type=int, default=1)
    make.add_argument("--uses", type=int, default=1, help="redemptions per code (default 1)")
    make.add_argument("--expires", type=dt.date.fromisoformat, help="last day, YYYY-MM-DD")
    make.add_argument("--note")
    action.add_parser("list")
    off = action.add_parser("disable")
    off.add_argument("code")
    give = commands.add_parser("grant", help="give Premium to an account without a code")
    give.add_argument("email")
    give.add_argument("--months", type=int, choices=MONTHS, required=True)
    look = commands.add_parser("status", help="an account's Premium")
    look.add_argument("email")
    commands.add_parser("redemptions", help="every code redeemed and Premium granted")
    args = parser.parse_args(argv)

    if args.command == "codes" and args.action == "create":
        made = create_codes(args.months, args.count, args.uses, args.expires, args.note)
        print(
            f"{len(made)} code(s), {args.months} month(s), {args.uses} use(s) each."
            " Shown only now; keep them safe:"
        )
        print("\n".join(made))
    elif args.command == "codes" and args.action == "list":
        for row in list_codes():
            state = "disabled" if row["disabled"] else f"{row['uses']}/{row['max_uses']} used"
            print(
                f"…{row['hint']}  {row['months']}m  {state:12}  expires {row['expires'] or '-':10}"
                f"  {row['created']}  {row['note'] or ''}"
            )
    elif args.command == "codes" and args.action == "disable":
        print("disabled" if disable_code(args.code) else "no such code")
    elif args.command == "grant":
        print(f"{args.email}: Premium until {grant(args.email, args.months).date()}")
    elif args.command == "status":
        print(status(args.email))
    elif args.command == "redemptions":
        for row in redemptions():
            print(
                f"{row['at'][:16]}  {row['email']}  {row['months']}m  until {row['until'][:10]}"
                f"  {('…' + row['code']) if row['code'] else row['note']}"
            )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (LookupError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
