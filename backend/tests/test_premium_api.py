"""Spec 063 over HTTP: locks, what a locked item shows, redeeming, the shared account."""

import asyncio

import httpx
import pytest

from sqlstepper import auth, interview_api, premium
from sqlstepper.app import app


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    auth.reset()
    premium.reset()
    monkeypatch.delenv("CHALKLINE_PREMIUM", raising=False)
    monkeypatch.delenv("CHALKLINE_OWNER_EMAILS", raising=False)


def call(method, path, cookies=None, **kwargs):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test", cookies=cookies or {}
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(go())


def learner():
    user = auth.google_user("sub-lan", "lan@example.com", "Lan")
    return {auth.COOKIE: auth.open_session("Lan", user)}


def shared():
    return {auth.COOKIE: auth.open_session("admin")}


def a_locked_and_a_free_case():
    from sqlstepper import access

    cases = interview_api.catalog()["cases"]
    locked = next(case for case in cases if access.interview_is_premium(case))
    free = next(case for case in cases if not access.interview_is_premium(case))
    return locked, free


def test_a_locked_problem_shows_what_it_is_not_what_it_asks():
    locked, free = a_locked_and_a_free_case()
    body = call("GET", "/api/interviews").json()
    shown = {case["id"]: case for case in body["cases"]}
    assert shown[locked["id"]]["locked"] is True
    assert set(shown[locked["id"]]) <= {
        "id",
        "title",
        "difficulty",
        "topic",
        "pattern",
        "minutes",
        "source",
        "premium",
        "locked",
    }
    assert "prompt" in shown[free["id"]] and not shown[free["id"]].get("locked")
    assert body["suggestions"] is False
    assert locked["solution"] not in call("GET", "/api/interviews").text


def test_running_grading_answering_and_stepping_a_locked_problem_need_premium():
    locked, free = a_locked_and_a_free_case()
    sql = {"sql": "SELECT 1", "engine": "sqlite"}
    assert call("POST", f"/api/interviews/{locked['id']}/run", json=sql).status_code == 402
    assert call("GET", f"/api/interviews/{locked['id']}/solution").status_code == 402
    steps = call("POST", "/api/steps", json={"sql": "SELECT 1", "interview": locked["id"]})
    assert steps.status_code == 402 and steps.json()["needs"] == "premium"
    assert call("POST", f"/api/interviews/{free['id']}/run", json=sql).status_code == 200


def test_the_shared_account_opens_everything():
    locked, _free = a_locked_and_a_free_case()
    body = call("GET", "/api/interviews", cookies=shared()).json()
    assert not any(case.get("locked") for case in body["cases"])
    assert body["suggestions"] is True
    assert (
        call("GET", f"/api/interviews/{locked['id']}/solution", cookies=shared()).status_code == 200
    )


def test_redeeming_a_code_opens_premium():
    locked, _free = a_locked_and_a_free_case()
    cookies = learner()
    mine = call("GET", "/api/premium", cookies=cookies).json()
    assert mine["premium"] is False and mine["personal"] is True
    assert mine["offer"] == {"price_vnd": 390_000, "months": 12, "places": 100, "left": 100}
    [code] = premium.create_codes(months=1)
    redeemed = call("POST", "/api/premium/redeem", cookies=cookies, json={"code": code})
    assert redeemed.status_code == 200 and redeemed.json()["months"] == 1
    assert call("GET", "/api/premium", cookies=cookies).json()["premium"] is True
    run = {"sql": "SELECT 1", "grade": False}
    assert (
        call("POST", f"/api/interviews/{locked['id']}/run", cookies=cookies, json=run).status_code
        == 200
    )
    # Premium opens the problem; its answer still costs chalk (spec 065).
    assert (
        call("GET", f"/api/interviews/{locked['id']}/solution", cookies=cookies).status_code == 402
    )


def test_redeeming_says_why_it_failed():
    assert call("POST", "/api/premium/redeem", json={"code": "x"}).status_code == 401
    cookies = learner()
    wrong = call(
        "POST", "/api/premium/redeem", cookies=cookies, json={"code": "CHALK-AAAA-BBBB-CCCC"}
    )
    assert wrong.status_code == 400 and "not a valid code" in wrong.json()["detail"]["message"]
    for _ in range(9):
        call("POST", "/api/premium/redeem", cookies=cookies, json={"code": "CHALK-AAAA-BBBB-CCCC"})
    held = call(
        "POST", "/api/premium/redeem", cookies=cookies, json={"code": "CHALK-AAAA-BBBB-CCCC"}
    )
    assert held.status_code == 429


def test_premium_lessons_grade_only_with_premium():
    quiz = {"lesson_id": "intermediate-01", "quiz_id": "q1", "option_ids": ["a"]}
    assert call("POST", "/api/content/quiz/grade", json=quiz).status_code == 402
    python = {
        "lesson_id": "python-basic-orientation",
        "exercise_id": "python-x",
        "code": "print(1)",
    }
    assert call("POST", "/api/python/grade", json=python).status_code == 402
    assert (
        call("POST", "/api/python-interviews/solution", json={"id": "pyi-two-sum"}).status_code
        == 402
    )


def test_the_switch_opens_everything(monkeypatch):
    locked, _free = a_locked_and_a_free_case()
    monkeypatch.setenv("CHALKLINE_PREMIUM", "off")
    run = {"sql": "SELECT 1", "grade": False}
    assert call("POST", f"/api/interviews/{locked['id']}/run", json=run).status_code == 200


def test_premium_content_left_out_of_the_build_comes_from_the_api():
    from sqlstepper.pg_api import published_content

    lesson = next(
        item for item in published_content()["lessons"] if item.get("level_id") == "intermediate"
    )
    path = f"/api/premium/lesson/{lesson['id']}"
    assert call("GET", path).status_code == 402
    body = call("GET", path, cookies=shared())
    assert body.status_code == 200 and body.headers["cache-control"] == "private, no-store"
    assert body.json()["blocks"] == lesson["blocks"]
    assert len(body.json()["exercises"]) == len(lesson["exercises"])
    free = next(item for item in published_content()["lessons"] if item.get("level_id") == "basic")
    assert call("GET", f"/api/premium/lesson/{free['id']}", cookies=shared()).status_code == 404
    assert call("GET", "/api/premium/legacy/intermediate-01").status_code == 402
    assert call("GET", "/api/premium/legacy/intermediate-01", cookies=shared()).json()
    assert call("GET", "/api/premium/legacy/basic-01", cookies=shared()).status_code == 404
    assert call("GET", "/api/premium/legacy/../etc").status_code == 404
    assert call("GET", "/api/premium/modeling/ecommerce-star").status_code == 402
    assert call("GET", "/api/premium/modeling/ecommerce-star", cookies=shared()).json()
    assert call("GET", "/api/premium/lesson/python-basic-orientation").status_code == 402
