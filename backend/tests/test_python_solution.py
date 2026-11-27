"""The Python answer is available on request without publishing grading cases."""

import asyncio

import httpx

from sqlstepper import auth
from sqlstepper.app import app


def post(body):
    async def call():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
            cookies={auth.COOKIE: auth.open_session("admin")},
        ) as client:
            return await client.post("/api/python/solution", json=body)

    return asyncio.run(call())


def test_solution_returns_code_and_explanation_in_requested_language():
    request = {
        "lesson_id": "python-basic-numbers",
        "exercise_id": "python-basic-numbers-ex-01",
    }
    vi = post({**request, "lang": "vi"})
    en = post({**request, "lang": "en"})

    assert vi.status_code == en.status_code == 200
    assert vi.headers["cache-control"] == "no-store"
    assert vi.json()["code"] == en.json()["code"]
    assert "tickets // capacity" in vi.json()["code"]
    assert vi.json()["explanation"] != en.json()["explanation"]
    assert set(vi.json()) == {"code", "explanation"}


def test_solution_requires_an_existing_exercise_and_valid_request():
    missing = post(
        {
            "lesson_id": "python-basic-numbers",
            "exercise_id": "python-basic-numbers-ex-nope",
        }
    )
    invalid = post({"lesson_id": "python-basic-numbers", "exercise_id": "x", "lang": "fr"})

    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "EXERCISE_NOT_FOUND"
    assert invalid.status_code == 422
