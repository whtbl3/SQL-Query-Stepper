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


def call(method, url, body=None, signed_in=True):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
            cookies={auth.COOKIE: auth.open_session("admin")} if signed_in else {},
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
    # Function-shaped (2026-11-27): the learner's code is the function only.
    for p in python_interviews.catalog()["problems"]:
        reference = python_interviews.function_solution(p["id"])["code"]
        assert "input(" not in reference, p["id"]
        result = python_interviews.run_function(p["id"], reference, True)
        assert result["status"] == "correct", (p["id"], result)
        starter = p["exercise"]["starter_code"]
        assert "input(" not in starter and p["function"]["signature"] in starter, p["id"]
        assert python_interviews.run_function(p["id"], starter, True)["status"] == "incorrect"
        assert p["examples"] and set(p["examples"][0]["args"]) == set(p["function"]["params"])


def test_grade_and_solution_over_http(monkeypatch):
    # Right on the first example only: Run (shown cases) and Submit (every case) both fail.
    code = "def two_sum(nums, target):\n    print('debug')\n    return [0, 1]\n"
    ran = call("POST", "/api/python-interviews/run", {"id": "pyi-two-sum", "code": code}).json()
    assert ran["status"] == "incorrect" and len(ran["cases"]) == 3
    first = ran["cases"][0]
    assert first["passed"] and first["args"] == {"nums": "[2, 7, 11, 15]", "target": "9"}
    assert first["output"] == "[0, 1]" and first["stdout"] == "debug\n"
    wrong = call("POST", "/api/python-interviews/grade", {"id": "pyi-two-sum", "code": code})
    assert wrong.status_code == 200
    body = wrong.json()
    assert body["status"] == "incorrect" and body["verdict"] == "Wrong Answer"
    assert body["cases"][-1]["output"] == "[0, 1]" and body["cases"][-1]["expected"] == "[1, 2]"
    broken = call(
        "POST", "/api/python-interviews/run", {"id": "pyi-two-sum", "code": "def f(:\n"}
    ).json()
    # A failed hidden case says only that it failed: no input, output or expected, to a
    # viewer who has not opened the tests with chalk (the shared account opens them all).
    monkeypatch.setenv("CHALKLINE_PREMIUM", "off")
    hidden = call(
        "POST",
        "/api/python-interviews/grade",
        {
            "id": "pyi-two-sum",
            "code": (
                "def two_sum(nums, target):\n"
                "    if len(nums) > 4:\n"
                "        return []\n"
                "    for i in range(len(nums)):\n"
                "        for j in range(i + 1, len(nums)):\n"
                "            if nums[i] + nums[j] == target:\n"
                "                return [i, j]\n"
            ),
        },
        signed_in=False,
    ).json()
    assert hidden["cases"][-1] == {"case": 4, "shown": False, "passed": False}
    for report in hidden["cases"]:
        if not report["shown"]:
            assert set(report) <= {"case", "shown", "passed", "error"}
    assert broken["verdict"] == "Runtime Error" and "SyntaxError" in broken["cases"][0]["error"]
    answer = call("POST", "/api/python-interviews/solution", {"id": "pyi-two-sum"})
    assert answer.status_code == 200 and "def two_sum" in answer.json()["code"]
    assert "input(" not in answer.json()["code"]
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
