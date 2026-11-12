"""In-process API contract tests with an explicit service stub, no claimed SQL execution."""

import asyncio
import copy

import httpx
import pytest

from sqlstepper import pg_api
from sqlstepper.app import app
from sqlstepper.pg_runner import RunnerError


def request(payload=None, raw=None, path="/api/sql/execute"):
    async def call():
        # Periodic timer also works on restricted hosts whose thread wakeup socket is denied.
        async def heartbeat():
            while True:
                await asyncio.sleep(0.01)

        ticker = asyncio.create_task(heartbeat())
        try:
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as client:
                operation = (
                    client.post(path, json=payload)
                    if raw is None
                    else client.post(path, content=raw)
                )
                return await asyncio.wait_for(operation, timeout=10)
        finally:
            ticker.cancel()
            await asyncio.gather(ticker, return_exceptions=True)

    return asyncio.run(call())


def body(**changes):
    return {
        "sql": "SELECT name FROM customers",
        "dataset_id": "sales_orders_v1",
        "lesson_id": "sql-pilot-select",
        **changes,
    }


def test_api_context_is_resolved_server_side(monkeypatch):
    seen = []

    def stub(sql, tables):
        seen.append((sql, tables))
        return {
            "engine": "postgresql",
            "status": "success",
            "columns": ["name"],
            "rows": [["fixture"]],
            "truncated": False,
        }

    monkeypatch.setattr(pg_api, "execute_query", stub)
    result = request(body(exercise_id="sql-ex-select"))
    assert result.status_code == 200
    assert result.json()["rows"] == [["fixture"]]
    assert seen == [("SELECT name FROM customers", ["customers"])]


@pytest.mark.parametrize(
    "changes,code",
    [
        ({"dataset_id": "other"}, "INVALID_REQUEST"),
        ({"allowed_tables": ["payments"]}, "INVALID_REQUEST"),
        ({"mode": "isolated_workspace"}, "INVALID_REQUEST"),
        ({"lesson_id": "missing"}, "LESSON_NOT_FOUND"),
        ({"exercise_id": "missing"}, "EXERCISE_NOT_FOUND"),
        ({"exercise_id": "sql-ex-where"}, "EXERCISE_NOT_FOUND"),
        ({"sql": ""}, "INVALID_REQUEST"),
    ],
)
def test_bad_context_does_not_reach_runner(monkeypatch, changes, code):
    monkeypatch.setattr(
        pg_api, "execute_query", lambda *_: pytest.fail("Execution should not occur")
    )
    result = request(body(**changes))
    assert result.status_code in {404, 422}
    assert result.json()["error"]["code"] == code


def test_oversized_and_malformed_body():
    assert request(raw=b"x" * 32769).status_code == 413
    assert request(raw=b"{bad").status_code == 422


def test_errors_are_structured_not_fake_results(monkeypatch):
    def stub(*_):
        raise RunnerError("QUERY_TIMEOUT", "Truy vấn vượt giới hạn thời gian.", 408)

    monkeypatch.setattr(pg_api, "execute_query", stub)
    result = request(body())
    assert result.status_code == 408
    assert result.json()["status"] == "error"
    assert result.json()["engine"] == "postgresql"
    assert result.json()["rows"] == []


def test_auth_and_workspace_are_server_gates(monkeypatch):
    index = copy.deepcopy(pg_api.published_content())
    lesson = next(item for item in index["lessons"] if item["id"] == "sql-pilot-select")
    lesson["level_id"] = "advanced"
    monkeypatch.setattr(pg_api, "published_content", lambda: index)
    assert request(body()).status_code == 401
    lesson["level_id"] = "basic"
    lesson["exercises"][0]["type"] = "sql_workspace"
    assert (
        request(body(exercise_id="sql-ex-select")).json()["error"]["code"]
        == "WORKSPACE_UNAVAILABLE"
    )


def test_sql_rejection_before_database_configuration():
    result = request(body(sql="DELETE FROM customers"))
    assert result.status_code == 400
    assert result.json()["error"]["code"] == "QUERY_REJECTED"


def test_existing_duckdb_visualizer_still_executes(monkeypatch):
    from sqlstepper import app as app_module
    from sqlstepper.engine import Engine

    monkeypatch.setattr(app_module, "engine", Engine())
    loaded = request(
        {"default_name": "runner_regression", "markdown": "| id |\n|---|\n| 1 |\n| 2 |"},
        path="/api/tables",
    )
    assert loaded.status_code == 200
    result = request({"sql": "SELECT id FROM runner_regression WHERE id=2"}, path="/api/steps")
    assert result.status_code == 200, result.text
    assert result.json()["steps"][-1]["rows"] == [[2]]
