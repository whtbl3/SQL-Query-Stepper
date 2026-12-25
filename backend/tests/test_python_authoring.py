import json

import httpx
import pytest

from sqlstepper import auth, python_authoring, python_interviews, python_runner
from sqlstepper.app import app


@pytest.fixture
def studio(monkeypatch, tmp_path):
    monkeypatch.setattr(python_interviews, "AUTHORED", tmp_path / "authored")
    monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "rlimit")
    monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")
    return python_authoring.TEMPLATE.read_text(encoding="utf-8")


async def _exercise(studio, monkeypatch):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        assert (await client.get("/api/authoring/python/template")).status_code == 403
        monkeypatch.setenv("CHALKLINE_OWNER_EMAILS", "owner@example.com")
        owner = auth.google_user("sub-owner", "owner@example.com", "Owner")
        client.cookies.set(auth.COOKIE, auth.open_session("Owner", owner))
        assert (await client.get("/api/authoring/python/template")).json()["yaml"] == studio

        parsed = await client.post("/api/authoring/python/parse", json={"yaml": studio})
        assert parsed.status_code == 200, parsed.text
        parsed_data = parsed.json()
        assert parsed_data["function"] == "count_even"
        assert len(parsed_data["tests"]) == 4

        ok_run = await client.post(
            "/api/authoring/python/run",
            json={"yaml": studio, "code": parsed_data["solution"]},
        )
        assert ok_run.status_code == 200, ok_run.text
        assert ok_run.json()["passed_all"] is True
        assert all(test["passed"] for test in ok_run.json()["tests"])

        bad_code = "def count_even(nums):\n    return 0"
        bad_run = await client.post(
            "/api/authoring/python/run",
            json={"yaml": studio, "code": bad_code},
        )
        assert bad_run.status_code == 200, bad_run.text
        assert bad_run.json()["passed_all"] is False
        assert any(not test["passed"] and test.get("error") for test in bad_run.json()["tests"])

        replaced = await client.post(
            "/api/authoring/python/solution",
            json={"yaml": studio, "code": bad_code},
        )
        assert replaced.status_code == 200, replaced.text
        reparsed = await client.post(
            "/api/authoring/python/parse",
            json={"yaml": replaced.json()["yaml"]},
        )
        assert reparsed.status_code == 200, reparsed.text
        assert reparsed.json()["solution"] == bad_code

        broken = studio.replace("    expected: 2\n", "    expected: 99\n", 1)
        check = await client.post("/api/authoring/python/check", json={"yaml": broken})
        assert check.status_code == 422, check.text
        assert check.json()["detail"]["tests"] == [{"name": "Mixed values", "passed": False}]
        publish = await client.post("/api/authoring/python/save", json={"yaml": broken})
        assert publish.status_code == 422, publish.text
        assert not python_interviews.AUTHORED.exists()
        check = await client.post("/api/authoring/python/check", json={"yaml": studio})
        assert check.status_code == 200, check.text
        assert all(test["passed"] for test in check.json()["tests"])
        assert len(check.json()["tests"]) == 4

        monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "0")
        assert (
            await client.post("/api/authoring/python/save", json={"yaml": studio})
        ).status_code == 403
        monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")
        publish = await client.post("/api/authoring/python/save", json={"yaml": studio})
        assert publish.status_code == 200, publish.text
        result = publish.json()
        pid = result["id"]
        again = await client.post("/api/authoring/python/save", json={"yaml": studio})
        assert again.status_code == 422, again.text
        assert (python_interviews.AUTHORED / pid / "source.yaml").read_text() == studio

        library = (await client.get("/api/python-interviews")).json()["problems"]
        public = next(item for item in library if item["id"] == pid)
        assert public["published_at"] == result["published_at"]
        assert len(public["examples"]) == 3
        assert "Negative values and zero" not in json.dumps(public)
        assert "return sum" not in json.dumps(public)
        assert python_interviews.check() == []

        revealed = await client.post("/api/python-interviews/solution", json={"id": pid})
        assert revealed.status_code == 200, revealed.text
        code = revealed.json()["code"]
        answer = await client.post("/api/python-interviews/grade", json={"id": pid, "code": code})
        assert answer.status_code == 200, answer.text
        assert answer.json()["status"] == "correct"
        assert answer.json()["passed"] == 4


def test_python_authoring_checks_and_publishes_into_the_learner_library(studio, monkeypatch):
    import asyncio

    try:
        python_runner.interpreter()
    except python_runner.SandboxUnavailable as error:
        pytest.skip(str(error))
    asyncio.run(_exercise(studio, monkeypatch))
