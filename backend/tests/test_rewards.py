"""Chalk (spec 065): earned once per solved item on the server, spent to open hidden tests
and answers, never below zero."""

import asyncio

import httpx
import pytest

from sqlstepper import auth, interview_api, rewards
from sqlstepper.app import app


@pytest.fixture(autouse=True)
def fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("CHALKLINE_ACCOUNTS_DB", str(tmp_path / "accounts.sqlite3"))
    monkeypatch.setenv("CHALKLINE_PREMIUM", "off")
    monkeypatch.delenv("CHALKLINE_OWNER_EMAILS", raising=False)


def call(method, path, cookies=None, **kwargs):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test", cookies=cookies or {}
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(go())


def learner(sub="sub-mai"):
    user = auth.google_user(sub, f"{sub}@example.com", "Mai")
    return {auth.COOKIE: auth.open_session("Mai", user)}


def account_of(cookies):
    return auth.account_of(cookies[auth.COOKIE])


CASE = "second-salary"


def answer():
    return interview_api.problem(CASE)["solution"]


def test_a_new_learner_gets_the_welcome_chalk_once():
    cookies = learner()
    first = call("GET", "/api/rewards", cookies=cookies).json()
    again = call("GET", "/api/rewards", cookies=cookies).json()
    assert first["balance"] == again["balance"] == rewards.WELCOME
    assert first["prices"] == {"hidden": 3, "solution": 5, "question": 2}
    assert first["profile"]["email"] == "sub-mai@example.com" and first["profile"]["since"] > 0
    anonymous = call("GET", "/api/rewards").json()
    assert anonymous["signed_in"] is False and anonymous["balance"] == 0


def test_a_correct_submit_earns_once_and_opens_the_answer():
    cookies = learner()
    assert call("GET", f"/api/interviews/{CASE}/solution", cookies=cookies).status_code == 402
    run = {"sql": answer(), "grade": True}
    first = call("POST", f"/api/interviews/{CASE}/run", cookies=cookies, json=run).json()
    second = call("POST", f"/api/interviews/{CASE}/run", cookies=cookies, json=run).json()
    xp, chalk = rewards.INTERVIEW[interview_api.problem(CASE)["difficulty"]]
    assert first["verdict"] == "correct" and first["earned"] == {"xp": xp, "chalk": chalk}
    assert second["earned"] is False
    mine = call("GET", "/api/rewards", cookies=cookies).json()
    xp, chalk = rewards.INTERVIEW[interview_api.problem(CASE)["difficulty"]]
    # The welcome chalk arrives with the first wallet read, after the solve.
    assert mine["balance"] == chalk + rewards.WELCOME
    assert [e["kind"] for e in mine["events"]] == ["sql-interview", "skill", "welcome"]
    assert mine["events"][0]["xp"] == xp
    level = interview_api.problem(CASE)["difficulty"]
    assert mine["skills"]["sql"]["solved"][level] == 1
    assert mine["skills"]["pandas"]["solved"][level] == 0
    assert sum(mine["skills"]["sql"]["total"].values()) == len(interview_api.catalog()["cases"])
    # Solved: the answer and the hidden tests are the learner's without spending.
    assert call("GET", f"/api/interviews/{CASE}/solution", cookies=cookies).status_code == 200
    assert all("tables" in test for test in second["hidden"])


def test_a_wrong_submit_earns_nothing_and_keeps_hidden_data_back():
    cookies = learner()
    wrong = {"sql": "SELECT 1 AS x", "grade": True}
    result = call("POST", f"/api/interviews/{CASE}/run", cookies=cookies, json=wrong).json()
    assert result["verdict"] == "incorrect" and "earned" not in result
    assert all(set(test) <= {"name", "passed", "error"} for test in result["hidden"])


def test_unlocking_spends_once_and_then_shows_the_data():
    cookies = learner()
    rewards.record(account_of(cookies), "sql-exercise", "earned/elsewhere", 0, 5)
    body = {"item": CASE, "what": "hidden"}
    spent = call("POST", "/api/rewards/unlock", cookies=cookies, json=body)
    assert spent.status_code == 200 and spent.json()["balance"] == 2
    again = call("POST", "/api/rewards/unlock", cookies=cookies, json=body)
    assert again.json()["balance"] == 2
    wrong = {"sql": "SELECT 1 AS x", "grade": True}
    result = call("POST", f"/api/interviews/{CASE}/run", cookies=cookies, json=wrong).json()
    assert all("tables" in t and "expected" in t for t in result["hidden"])
    # 2 left, the answer costs 5: refused, nothing spent.
    short = call(
        "POST", "/api/rewards/unlock", cookies=cookies, json={"item": CASE, "what": "solution"}
    )
    assert short.status_code == 409 and short.json()["detail"]["cost"] == 5
    assert rewards.wallet(account_of(cookies)).balance == 2


def test_unlocking_needs_an_account_and_a_real_problem():
    body = {"item": CASE, "what": "solution"}
    assert call("POST", "/api/rewards/unlock", json=body).status_code == 401
    cookies = learner()
    missing = {"item": "no-such-problem", "what": "solution"}
    assert call("POST", "/api/rewards/unlock", cookies=cookies, json=missing).status_code == 404
    odd = {"item": CASE, "what": "everything"}
    assert call("POST", "/api/rewards/unlock", cookies=cookies, json=odd).status_code == 422


def test_the_shared_account_opens_everything_without_chalk():
    shared = {auth.COOKIE: auth.open_session("admin")}
    assert call("GET", f"/api/interviews/{CASE}/solution", cookies=shared).status_code == 200
    mine = call("GET", "/api/rewards", cookies=shared).json()
    assert mine["free"] is True and mine["personal"] is False


def test_spending_never_goes_below_zero():
    cookies = learner("sub-hoa")
    account = account_of(cookies)
    rewards.record(account, "sql-exercise", "earned/elsewhere", 0, 5)
    cases = [c["id"] for c in interview_api.catalog()["cases"]][:3]
    results = []
    for item in cases:
        try:
            rewards.unlock(account, item, "hidden")
            results.append(True)
        except rewards.NotEnoughChalk:
            results.append(False)
    assert results == [True, False, False]
    assert rewards.wallet(account).balance == 2


def test_a_modeling_answer_is_left_out_until_chalk_opens_it():
    slug = "denorm-dashboard-tables"
    cookies = learner("sub-lan")
    locked = call("GET", f"/api/premium/modeling/{slug}", cookies=cookies).json()
    assert locked["solution_locked"] is True
    assert not {"editorial", "reference", "alternatives"} & set(locked)
    assert "editorial" not in locked["en"] and locked["fair"]["columns"]
    call("GET", "/api/rewards", cookies=cookies)  # the welcome chalk
    body = {"item": rewards.modeling_item(slug), "what": "solution"}
    assert call("POST", "/api/rewards/unlock", cookies=cookies, json=body).status_code == 200
    opened = call("GET", f"/api/premium/modeling/{slug}", cookies=cookies).json()
    assert opened["editorial"] and opened["reference"]["tables"]
    assert "solution_locked" not in opened
    missing = {"item": "modeling-no-such", "what": "solution"}
    assert call("POST", "/api/rewards/unlock", cookies=cookies, json=missing).status_code == 404


def test_a_modeling_pass_earns_xp_and_the_chart_but_no_chalk():
    cookies = learner("sub-kim")
    slug = "denorm-dashboard-tables"
    first = call("POST", "/api/rewards/modeling", cookies=cookies, json={"slug": slug}).json()
    again = call("POST", "/api/rewards/modeling", cookies=cookies, json={"slug": slug}).json()
    assert first["earned"] == {"xp": rewards.MODELING_XP, "chalk": 0} and again["earned"] is False
    mine = call("GET", "/api/rewards", cookies=cookies).json()
    assert sum(mine["skills"]["modeling"]["solved"].values()) == 1
    assert mine["balance"] == rewards.WELCOME
    bad = call("POST", "/api/rewards/modeling", cookies=cookies, json={"slug": "nope"})
    assert bad.status_code == 404
