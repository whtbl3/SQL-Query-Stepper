"""Exercise real SQL and the public API against isolated synthetic interview data."""

import asyncio
import json

import httpx
import pytest
from fastapi import FastAPI, HTTPException

from sqlstepper.interview_api import CATALOG, ORIGINALS, catalog, execute, router

app = FastAPI()
app.include_router(router)


class Client:
    def request(self, method, path, cookies=None, **kwargs):
        async def call():
            async def heartbeat():
                while True:
                    await asyncio.sleep(0.01)

            ticker = asyncio.create_task(heartbeat())
            try:
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app),
                    base_url="http://test",
                    cookies=cookies or {},
                ) as client:
                    return await asyncio.wait_for(
                        client.request(method, path, **kwargs), timeout=10
                    )
            finally:
                ticker.cancel()
                await asyncio.gather(ticker, return_exceptions=True)

        return asyncio.run(call())

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)


client = Client()


def shared():
    """The shared account opens answers without chalk (spec 065)."""
    from sqlstepper import auth

    return {auth.COOKIE: auth.open_session("admin")}


@pytest.mark.parametrize("case", catalog()["cases"], ids=lambda case: case["id"])
def test_every_original_solution_matches_its_bilingual_fixture(case):
    assert case["prompt"]["vi"] and case["prompt"]["en"]
    assert case["explanation"]["vi"] and case["explanation"]["en"]
    result = execute(case["id"], case["solution"], grade=True)
    assert result["verdict"] == "correct"
    assert not result["truncated"]


@pytest.mark.parametrize(
    "sql",
    [
        "DROP TABLE employees",
        "SELECT 1; SELECT 2",
        "SELECT * INTO x FROM employees",
        "SELECT * FROM read_csv('/etc/passwd')",
        "SELECT * FROM duckdb_settings()",
        "SELECT * FROM information_schema.tables",
        "SELECT * FROM orders",
        "SELECT getenv('HOME')",
        "SELECT * FROM '/etc/passwd'",
        "COPY employees TO '/tmp/x'",
        "SELECT * FROM query('SELECT 1')",
        "INSTALL httpfs",
    ],
)
def test_runner_rejects_writes_external_access_and_unlisted_tables(sql):
    with pytest.raises(HTTPException) as error:
        execute("second-salary", sql)
    assert error.value.status_code == 400


def test_public_api_lists_cases_without_solutions_and_returns_real_results():
    response = client.get("/api/interviews")
    assert response.status_code == 200
    cases = response.json()["cases"]
    # The catalogue and Chalkline's originals (the local copies are off in tests).
    total = sum(len(json.loads(path.read_text())["cases"]) for path in (CATALOG, ORIGINALS))
    assert len(cases) == total
    assert client.get("/api/interviews/count").json() == {"count": total}
    assert all(not {"solution", "solutions", "explanation"} & case.keys() for case in cases)
    paid_revenue = next(case for case in cases if case["id"] == "paid-revenue")
    output_explain = paid_revenue["brief"]["output_explain"]
    assert set(output_explain) == {"vi", "en"}
    assert all(2 <= len(notes) <= 3 for notes in output_explain.values())
    assert client.get("/api/interviews/second-salary/solution").status_code == 402
    solution = client.get("/api/interviews/second-salary/solution", cookies=shared()).json()
    result = client.post(
        "/api/interviews/second-salary/run", json={"sql": solution["sql"], "grade": True}
    )
    assert result.status_code == 200
    assert result.json()["verdict"] == "correct"
    wrong = client.post(
        "/api/interviews/second-salary/run",
        json={"sql": "SELECT 0 AS second_salary", "grade": True},
    )
    assert wrong.json()["verdict"] == "incorrect"
    raw = client.post(
        "/api/interviews/second-salary/run", json={"sql": "SELECT COUNT(*) AS n FROM employees"}
    )
    assert raw.json()["rows"] == [[8]] and "verdict" not in raw.json()
    assert client.get("/api/interviews/missing/solution").status_code == 404
    assert client.post("/api/interviews/missing/run", json={"sql": "SELECT 1"}).status_code == 404


def test_input_size_and_types_are_bounded():
    url = "/api/interviews/second-salary/run"
    assert client.post(url, json={"sql": "x" * 33_000}).status_code == 413
    assert client.post(url, json={"sql": "x" * 17_000}).status_code == 422
    assert client.post(url, json={"sql": "SELECT 1", "grade": "true"}).status_code == 422
    assert client.post(url, json={"sql": 1}).status_code == 422


def test_local_study_cases_are_merged_only_when_present_and_enabled(tmp_path, monkeypatch):
    from sqlstepper import interview_api

    local = tmp_path / "cases.json"
    case = {
        "id": "dl-sample",
        "source": "datalemur",
        "difficulty": "Easy",
        "topic": "Aggregation",
        "tables": ["orders"],
        "table_data": {
            "orders": {
                "columns": [["id", "BIGINT"], ["placed", "TIMESTAMP"]],
                "rows": [[1, "2022-07-09 00:00:00"], [2, "2022-08-01 12:00:00"]],
            }
        },
        "minutes": 10,
        "reference": {"provider": "DataLemur", "company": "Acme", "title": "S", "url": "u"},
        "title": {"vi": "S", "en": "S"},
        "prompt": {"vi": "p", "en": "p"},
        "prompt_blocks": [],
        "solution": "SELECT COUNT(*)::INT AS n FROM orders;",
        "explanation": {"vi": [], "en": []},
        "explanation_blocks": [{"type": "paragraph", "children": [{"type": "text", "raw": "x"}]}],
        "hints": {"vi": [], "en": []},
        "hint_blocks": [],
        "ordered": False,
        "starter": "SELECT * FROM orders;",
        "expected": {"columns": ["n"], "rows": [[2]]},
        "runnable": True,
        "gradable": True,
    }
    local.write_text(json.dumps({"schema_version": 1, "cases": [case]}))
    monkeypatch.setattr(interview_api, "LOCAL_CASES", local)
    monkeypatch.setattr(interview_api, "LOCAL_PRACTICE", tmp_path / "absent.json")
    public = catalog()["cases"]
    assert all(item["id"] != "dl-sample" for item in public)
    monkeypatch.setenv("CHALKLINE_LOCAL_INTERVIEWS", "1")
    client = Client()
    listed = client.get("/api/interviews").json()["cases"]
    assert len(listed) == len(public) + 1
    assert "explanation_blocks" not in listed[-1] and "solution" not in listed[-1]
    assert client.get("/api/interviews/dl-sample/solution", cookies=shared()).json()["blocks"]
    # The case's own table shadows the catalogue's `orders`; PostgreSQL syntax and functions
    # outside the public allowlist are accepted for local copies only.
    result = execute("dl-sample", "SELECT TO_CHAR(placed, 'YYYY-MM') AS m FROM orders ORDER BY 1")
    assert result["rows"] == [["2022-07"], ["2022-08"]]
    assert execute("dl-sample", case["solution"], grade=True)["verdict"] == "correct"
    with pytest.raises(HTTPException):
        execute("second-salary", "SELECT TO_CHAR(salary) FROM employees")


def test_practice_cases_grade_hidden_tests_and_keep_them_private(tmp_path, monkeypatch):
    from sqlstepper import interview_api

    table = {"columns": [["player", "VARCHAR"], ["score", "BIGINT"]], "rows": [["A", 2], ["B", 1]]}
    case = {
        "id": "sp-window-01",
        "source": "sql-practice",
        "difficulty": "Easy",
        "topic": "Window functions",
        "pattern": "Ranking",
        "tables": ["scores"],
        "table_data": {"scores": table},
        "minutes": 10,
        "reference": {
            "provider": "sql-practice",
            "company": "sql-practice",
            "title": "R",
            "url": "",
        },
        "title": {"vi": "R", "en": "R"},
        "prompt": {"vi": "p", "en": "p"},
        "hints": {"vi": [], "en": []},
        "ordered": True,
        "starter": "",
        "expected": {"columns": ["player"], "rows": [["A"], ["B"]]},
        "hidden_tests": [
            {
                "name": "ties",
                "tables": {"scores": {**table, "rows": [["B", 5], ["A", 5]]}},
                "expected": {"columns": ["player"], "rows": [["A"], ["B"]]},
            }
        ],
        "forbid": [r"\bLIMIT\b"],
        "solution": "SELECT player FROM scores ORDER BY score DESC, player",
        "explanation": {"vi": [], "en": []},
        "runnable": True,
        "gradable": True,
    }
    local = tmp_path / "practice.json"
    local.write_text(json.dumps({"schema_version": 1, "cases": [case]}))
    monkeypatch.setattr(interview_api, "LOCAL_PRACTICE", local)
    monkeypatch.setattr(interview_api, "LOCAL_CASES", tmp_path / "absent.json")
    monkeypatch.setenv("CHALKLINE_LOCAL_INTERVIEWS", "1")
    listed = client.get("/api/interviews").json()["cases"]
    assert "hidden_tests" not in next(item for item in listed if item["id"] == "sp-window-01")
    right = execute("sp-window-01", case["solution"], grade=True)
    assert right["verdict"] == "correct" and right["sample_passed"]
    assert [(t["name"], t["passed"]) for t in right["hidden"]] == [("ties", True)]
    # Passes the visible rows but not the tie: the hidden test catches it and says only its
    # name; its data, output and expected rows stay on the server (2026-11-27).
    wrong = execute("sp-window-01", "SELECT player FROM scores ORDER BY score DESC", grade=True)
    assert wrong["verdict"] == "incorrect" and wrong["sample_passed"]
    assert wrong["hidden"][0] == {"name": "ties", "passed": False}
    # A miss on the sample still runs every hidden data set.
    miss = execute("sp-window-01", "SELECT player FROM scores ORDER BY player DESC", grade=True)
    assert miss["sample_passed"] is False and len(miss["hidden"]) == 1
    with pytest.raises(HTTPException):
        execute("sp-window-01", "SELECT player FROM scores LIMIT 2")


def test_single_sample_problems_get_generated_edge_cases():
    from sqlstepper.interview_api import generated_tests, problem

    names = [test["name"] for test in generated_tests(problem("paid-revenue"))]
    assert names == ["empty tables", "one row per table", "duplicated rows", "reversed row order"]
    right = execute("paid-revenue", problem("paid-revenue")["solution"], grade=True)
    assert right["verdict"] == "correct" and all(test["passed"] for test in right["hidden"])
    # Right on the sample, but counting distinct orders misses the doubled rows.
    distinct = (
        "SELECT customer_id, COUNT(DISTINCT order_id) AS paid_orders, SUM(amount) AS revenue "
        "FROM orders WHERE status = 'paid' GROUP BY customer_id ORDER BY revenue DESC, customer_id"
    )
    result = execute("paid-revenue", distinct, grade=True)
    assert result["sample_passed"] and result["verdict"] == "incorrect"
    assert [t["name"] for t in result["hidden"] if not t["passed"]] == ["duplicated rows"]


def test_query_errors_name_the_line_of_the_learners_text():
    def detail(sql):
        with pytest.raises(HTTPException) as caught:
            execute("second-salary", sql)
        return caught.value.detail

    parse = detail(
        "SELECT MAX(salary)\nFROM employees\nWHERE salary < (\n  SELECT MAX(salary)\n  FROM\n)"
    )
    assert parse["kind"] == "parse" and parse["line"] == 6 and "syntax error" in parse["message"]
    # DuckDB runs a one-line translation; the marked name is found in the learner's lines.
    bind = detail("SELECT name,\n  salry\nFROM employees")
    assert bind["kind"] == "duckdb" and bind["line"] == 2 and "salry" in bind["message"]
