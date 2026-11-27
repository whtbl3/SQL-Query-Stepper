"""Spec 063: Premium periods and gift codes, kept in the accounts database."""

import datetime as dt
import threading

import pytest

from sqlstepper import auth, premium
from sqlstepper.auth import Account

UTC = dt.UTC


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    auth.reset()
    premium.reset()
    monkeypatch.delenv("CHALKLINE_OWNER_EMAILS", raising=False)
    monkeypatch.delenv("CHALKLINE_PREMIUM", raising=False)


def learner(name="lan", email="lan@example.com"):
    user = auth.google_user(f"sub-{name}", email, name)
    return Account(name=name, user_id=user)


def at(year, month, day):
    return dt.datetime(year, month, day, 12, tzinfo=UTC)


def test_months_are_calendar_months():
    assert premium.add_months(at(2026, 1, 31), 1).date() == dt.date(2026, 2, 28)
    assert premium.add_months(at(2028, 1, 31), 1).date() == dt.date(2028, 2, 29)
    assert premium.add_months(at(2026, 11, 26), 3).date() == dt.date(2027, 2, 26)


def test_a_code_grants_premium_from_today():
    account = learner()
    assert not premium.has_premium(account)
    [code] = premium.create_codes(months=1, count=1, now=at(2026, 11, 26))
    assert code.startswith("CHALK-") and len(code) == len("CHALK-XXXX-XXXX-XXXX")
    result = premium.redeem(account, code, now=at(2026, 11, 26))
    assert result.until.date() == dt.date(2026, 12, 26)
    assert premium.has_premium(account, now=at(2026, 12, 25))
    assert not premium.has_premium(account, now=at(2026, 12, 27))


def test_a_code_extends_from_the_later_of_today_and_the_end():
    account = learner()
    one, three = premium.create_codes(months=1, count=1)[0], premium.create_codes(months=3)[0]
    premium.redeem(account, one, now=at(2026, 11, 26))  # until 26 Dec
    result = premium.redeem(account, three, now=at(2026, 12, 1))  # 3 months after 26 Dec
    assert result.until.date() == dt.date(2027, 3, 26)
    # After it ran out, a code counts from the day it is redeemed.
    [late] = premium.create_codes(months=1)
    assert premium.redeem(account, late, now=at(2027, 6, 1)).until.date() == dt.date(2027, 7, 1)


def test_codes_are_typed_loosely_and_stored_hashed():
    [code] = premium.create_codes(months=1)
    loose = code.lower().replace("-", " ")
    assert premium.redeem(learner(), f"  {loose} ").until is not None
    with auth._db() as db:
        stored = [row[0] for row in db.execute("SELECT code_hash FROM premium_codes")]
    assert code not in stored and all(len(value) == 64 for value in stored)


def test_a_code_is_single_use_unless_it_allows_more():
    [single] = premium.create_codes(months=1)
    premium.redeem(learner("a", "a@x.com"), single)
    with pytest.raises(premium.CodeRefused, match="already been used"):
        premium.redeem(learner("b", "b@x.com"), single)
    [shared] = premium.create_codes(months=1, uses=2)
    premium.redeem(learner("c", "c@x.com"), shared)
    premium.redeem(learner("d", "d@x.com"), shared)
    with pytest.raises(premium.CodeRefused, match="already been used"):
        premium.redeem(learner("e", "e@x.com"), shared)


def test_one_account_cannot_use_a_shared_code_twice():
    [shared] = premium.create_codes(months=1, uses=5)
    account = learner()
    premium.redeem(account, shared)
    with pytest.raises(premium.CodeRefused, match="already used this code"):
        premium.redeem(account, shared)


def test_expired_disabled_and_unknown_codes_are_refused():
    [old] = premium.create_codes(months=1, expires=dt.date(2026, 11, 30))
    with pytest.raises(premium.CodeRefused, match="expired"):
        premium.redeem(learner("a", "a@x.com"), old, now=at(2026, 12, 1))
    [off] = premium.create_codes(months=1)
    premium.disable_code(off)
    with pytest.raises(premium.CodeRefused, match="no longer valid"):
        premium.redeem(learner("b", "b@x.com"), off)
    with pytest.raises(premium.CodeRefused, match="not a valid code"):
        premium.redeem(learner("c", "c@x.com"), "CHALK-AAAA-BBBB-CCCC")


def test_only_one_and_three_month_codes_exist():
    with pytest.raises(ValueError):
        premium.create_codes(months=12)


def test_ten_failures_in_an_hour_lock_redeeming_for_an_hour():
    account = learner()
    start = at(2026, 11, 26)
    for minute in range(10):
        with pytest.raises(premium.CodeRefused):
            premium.redeem(
                account, "CHALK-WRNG-WRNG-WRNG", now=start + dt.timedelta(minutes=minute)
            )
    [good] = premium.create_codes(months=1)
    with pytest.raises(premium.TooManyTries):
        premium.redeem(account, good, now=start + dt.timedelta(minutes=20))
    # An hour after the first failures the account may try again.
    assert premium.redeem(account, good, now=start + dt.timedelta(minutes=71)).until


def test_failures_from_one_address_are_counted_across_accounts():
    start = at(2026, 11, 26)
    for index in range(10):
        with pytest.raises(premium.CodeRefused):
            premium.redeem(
                learner(f"u{index}", f"u{index}@x.com"),
                "CHALK-WRNG-WRNG-WRNG",
                now=start,
                address="203.0.113.9",
            )
    [good] = premium.create_codes(months=1)
    with pytest.raises(premium.TooManyTries):
        premium.redeem(learner("v", "v@x.com"), good, now=start, address="203.0.113.9")


def test_redeeming_needs_a_personal_account():
    [code] = premium.create_codes(months=1)
    with pytest.raises(premium.CodeRefused, match="Sign in with Google"):
        premium.redeem(Account(name="admin", user_id=None), code)


def test_each_redemption_is_recorded():
    account = learner()
    [code] = premium.create_codes(months=3, note="class 12A")
    premium.redeem(account, code, now=at(2026, 11, 26))
    [row] = premium.redemptions()
    assert row["email"] == "lan@example.com" and row["months"] == 3
    assert row["until"].startswith("2027-02-26") and row["note"] == "class 12A"


def test_concurrent_redemptions_of_a_single_use_code_let_one_through():
    [code] = premium.create_codes(months=1)
    accounts = [learner(f"r{i}", f"r{i}@x.com") for i in range(8)]
    won = []

    def attempt(account):
        try:
            premium.redeem(account, code)
            won.append(account.name)
        except premium.CodeRefused:
            pass

    threads = [threading.Thread(target=attempt, args=(a,)) for a in accounts]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(won) == 1


def test_the_shared_account_and_the_owner_always_have_premium(monkeypatch):
    assert premium.has_premium(Account(name="admin", user_id=None))
    owner = learner("owner", "Owner@Example.com")
    assert not premium.has_premium(owner)
    monkeypatch.setenv("CHALKLINE_OWNER_EMAILS", "someone@x.com, owner@example.com")
    assert premium.has_premium(owner)


def test_the_switch_turns_every_check_off(monkeypatch):
    assert not premium.has_premium(learner())
    assert not premium.has_premium(None)
    monkeypatch.setenv("CHALKLINE_PREMIUM", "off")
    assert premium.has_premium(learner("x", "x@x.com")) and premium.has_premium(None)


def test_grant_and_status_by_email():
    learner("mai", "mai@example.com")
    until = premium.grant("mai@example.com", months=3, now=at(2026, 11, 26))
    assert until.date() == dt.date(2027, 2, 26)
    assert premium.status("mai@example.com")["until"].startswith("2027-02-26")
    with pytest.raises(LookupError):
        premium.grant("nobody@example.com", months=1)


def test_codes_list_shows_a_hint_not_the_code():
    [code] = premium.create_codes(months=1, note="trial")
    [listed] = premium.list_codes()
    assert listed["hint"] == code[-4:] and code not in str(listed)
    assert listed["uses"] == 0 and listed["max_uses"] == 1 and listed["note"] == "trial"
