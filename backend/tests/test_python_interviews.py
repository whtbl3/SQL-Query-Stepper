"""Python interview problems: a public catalogue without answers, graded in the sandbox on
private cases, with the reference program only on request."""

import asyncio
import json
import sys

import httpx
import pytest

from sqlstepper import auth, python_interviews, python_runner
from sqlstepper.app import app


@pytest.fixture(autouse=True)
def local_sandbox(monkeypatch):
    if not python_runner.shutil.which("bwrap"):
        monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "rlimit")
    if sys.version_info[:2] == (3, 12):
        monkeypatch.setenv("CHALKLINE_PYTHON_BIN", sys.executable)
    python_runner.interpreter.cache_clear()


def call(method, url, body=None):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
            cookies={auth.COOKIE: auth.open_session("admin")},
        ) as client:
            return await client.request(method, url, json=body)

    return asyncio.run(go())


def test_catalogue_is_grouped_classic_problems_with_keys():
    problems = python_interviews.catalog()["problems"]
    assert len(problems) >= 30
    assert len({p["topic"] for p in problems}) >= 6
    assert python_interviews.check() == []
    for p in problems:
        assert p["id"].startswith("pyi-")
        assert p["difficulty"] in {"Easy", "Medium", "Hard"}
        assert p["exercise"]["id"] == p["id"]
        assert len(p["exercise"]["public_examples"]) == 1


def test_the_catalogue_shows_no_answer_or_hidden_case():
    response = call("GET", "/api/python-interviews")
    assert response.status_code == 200
    text = response.text
    assert "expected_stdout" not in text and "reference" not in text
    keys = python_interviews.keys()
    for p in response.json()["problems"]:
        # A long hidden input (the large tests) never appears in what the browser gets.
        for case in keys[p["id"]].exercises[p["id"]].cases[1:]:
            if len(case.stdin) > 40:
                assert json.dumps(case.stdin)[1:-1] not in text, p["id"]
        reference = (python_interviews.PRIVATE / p["id"] / "reference_solution.py").read_text()
        assert reference not in text


def test_every_reference_passes_and_every_starter_fails():
    for p in python_interviews.catalog()["problems"]:
        reference = python_interviews.solution(p["id"])["code"]
        assert python_interviews.grade(p["id"], reference)["status"] == "correct", p["id"]
        starter = p["exercise"]["starter_code"]
        assert python_interviews.grade(p["id"], starter)["status"] == "incorrect", p["id"]


def test_grade_and_solution_over_http():
    wrong = call(
        "POST",
        "/api/python-interviews/grade",
        {"id": "pyi-two-sum", "code": "input()\ninput()\nprint(0, 1)\n"},
    )
    assert wrong.status_code == 200
    body = wrong.json()
    assert body["status"] == "incorrect"
    assert body["cases"][0]["public"] and body["cases"][0]["passed"]
    assert not body["cases"][1]["public"] and "stdin" not in body["cases"][1]
    answer = call("POST", "/api/python-interviews/solution", {"id": "pyi-two-sum"})
    assert answer.status_code == 200 and "def two_sum" in answer.json()["code"]
    assert (
        call("POST", "/api/python-interviews/grade", {"id": "pyi-nope", "code": "x"}).status_code
        == 404
    )
    assert (
        call("POST", "/api/python-interviews/grade", {"id": "../x", "code": "x"}).status_code == 422
    )
    assert (
        json.loads(call("POST", "/api/python-interviews/solution", {"id": "pyi-nope"}).text)[
            "error"
        ]["code"]
        == "LESSON_NOT_FOUND"
    )
