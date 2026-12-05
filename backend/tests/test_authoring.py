"""Spec 068: authoring SQL problems. Who may author, what a draft must hold, checking and saving."""

import asyncio
import copy
import json
import shutil
import sys

import httpx
import pytest
import yaml

from sqlstepper import auth, authoring, authoring_api, interview_api, premium
from sqlstepper.app import app


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    auth.reset()
    premium.reset()
    monkeypatch.delenv("CHALKLINE_OWNER_EMAILS", raising=False)
    monkeypatch.delenv("CHALKLINE_AUTHORING_WRITE", raising=False)


def call(method, path, cookies=None, **kwargs):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test", cookies=cookies or {}
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(go())


def shared():
    return {auth.COOKIE: auth.open_session("admin")}


def learner(monkeypatch):
    user = auth.google_user("sub-lan", "lan@example.com", "Lan")
    return {auth.COOKIE: auth.open_session("Lan", user)}


def as_yaml(draft: dict) -> str:
    """A draft as the problem file a learner's author would write (returns as mappings)."""
    doc = {
        "id": draft["id"],
        "difficulty": draft["difficulty"],
        "minutes": draft["minutes"],
        "topic": draft["topic"],
        "tables": draft["tables"],
        "ordered": draft["ordered"],
        "title": draft["title"],
        "prompt": draft["prompt"],
        "brief": {
            language: {
                "goal": draft["brief"][language]["goal"],
                "returns": [
                    {"column": column, "description": description}
                    for column, description in draft["brief"][language]["returns"]
                ],
                "rules": draft["brief"][language]["rules"],
            }
            for language in ("vi", "en")
        },
        "solution": draft["solution"],
    }
    return yaml.safe_dump(doc, allow_unicode=True, sort_keys=False)


def as_body(draft: dict) -> dict:
    return {"yaml": as_yaml(draft)}


def a_draft():
    """A valid draft on the orders table: every returned column is in the brief, in order."""
    returns_en = [["order_id", "The order."], ["amount", "Its amount."]]
    returns_vi = [["order_id", "Đơn hàng."], ["amount", "Số tiền của đơn."]]
    return {
        "id": "test-authoring-orders",
        "title": {"vi": "Thử nghiệm", "en": "Trial"},
        "prompt": {"vi": "Liệt kê đơn và số tiền.", "en": "List orders and amounts."},
        "brief": {
            "vi": {
                "goal": ["Liệt kê đơn."],
                "returns": returns_vi,
                "rules": ["Không sắp xếp."],
            },
            "en": {
                "goal": ["List orders."],
                "returns": returns_en,
                "rules": ["No particular order."],
            },
        },
        "difficulty": "Easy",
        "minutes": 10,
        "topic": "Basics",
        "tables": ["orders"],
        "ordered": False,
        "solution": "SELECT order_id, amount FROM orders",
        "hints": {"vi": ["Chọn hai cột."], "en": ["Select two columns."]},
    }


def test_draft_passes_and_reports_each_gap():
    tables = interview_api.catalog()["tables"]
    assert authoring.draft_problems(a_draft(), tables, set()) == []

    broken = a_draft()
    broken["title"] = {"en": "Trial"}
    broken["minutes"] = 99
    broken["tables"] = ["no_such_table"]
    broken["id"] = "Bad Id"
    problems = authoring.draft_problems(broken, tables, set())
    assert any("title.vi" in item for item in problems)
    assert any("minutes" in item for item in problems)
    assert any("no_such_table" in item for item in problems)
    assert any(item.startswith("id:") for item in problems)


def test_an_id_already_used_is_refused():
    tables = interview_api.catalog()["tables"]
    problems = authoring.draft_problems(a_draft(), tables, {"test-authoring-orders"})
    assert problems == ["id test-authoring-orders is already used"]


def test_only_authors_are_authors(monkeypatch):
    assert authoring.is_author(auth.Account("admin", None)) is True
    monkeypatch.setenv("CHALKLINE_OWNER_EMAILS", "owner@example.com")
    owner = auth.google_user("sub-owner", "owner@example.com", "Owner")
    other = auth.google_user("sub-other", "other@example.com", "Other")
    assert authoring.is_author(auth.Account("Owner", owner)) is True
    assert authoring.is_author(auth.Account("Other", other)) is False
    assert authoring.is_author(None) is False


def test_learners_get_403_on_every_authoring_route(monkeypatch):
    cookies = learner(monkeypatch)
    assert call("GET", "/api/authoring/sql/tables", cookies).status_code == 403
    assert call("POST", "/api/authoring/sql/check", cookies, json={"yaml": ""}).status_code == 403
    assert call("POST", "/api/authoring/sql/save", cookies, json={"yaml": ""}).status_code == 403


def test_the_data_sets_list_their_columns():
    body = call("GET", "/api/authoring/sql/tables", shared()).json()
    names = {table["name"] for table in body["tables"]}
    assert "orders" in names
    orders = next(table for table in body["tables"] if table["name"] == "orders")
    column_names = [name for name, _ in orders["columns"]]
    assert "amount" in column_names and "order_id" in column_names


def test_check_runs_the_solution_and_returns_its_rows():
    response = call("POST", "/api/authoring/sql/check", shared(), json=as_body(a_draft()))
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["ok"] is True
    assert body["columns"] == ["order_id", "amount"]
    assert body["row_count"] > 0


def test_check_refuses_columns_out_of_brief_order():
    draft = a_draft()
    draft["solution"] = "SELECT amount, order_id FROM orders"
    response = call("POST", "/api/authoring/sql/check", shared(), json=as_body(draft))
    assert response.status_code == 422
    assert "the brief lists" in response.json()["detail"]["problems"][0]


def test_check_reports_a_solution_that_reads_another_table():
    draft = a_draft()
    draft["solution"] = "SELECT customer_id FROM customers"
    response = call("POST", "/api/authoring/sql/check", shared(), json=as_body(draft))
    assert response.status_code == 422


def test_save_is_refused_on_the_server(monkeypatch):
    monkeypatch.delenv("CHALKLINE_AUTHORING_WRITE", raising=False)
    response = call("POST", "/api/authoring/sql/save", shared(), json=as_body(a_draft()))
    assert response.status_code == 403


def test_save_writes_both_files_in_their_layout(monkeypatch, tmp_path):
    catalog = tmp_path / "catalog.json"
    briefs = tmp_path / "briefs.json"
    shutil.copy(authoring.CATALOG, catalog)
    shutil.copy(authoring.BRIEFS, briefs)
    monkeypatch.setattr(authoring, "CATALOG", catalog)
    monkeypatch.setattr(authoring, "BRIEFS", briefs)
    monkeypatch.setattr(authoring, "YAML_DIR", tmp_path)
    # Never run the real interviews-init from a test: it writes the PostgreSQL state.
    monkeypatch.setattr(
        authoring_api, "INTERVIEWS_INIT", [sys.executable, "-c", "print('init stub')"]
    )
    monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")

    draft = a_draft()
    response = call("POST", "/api/authoring/sql/save", shared(), json=as_body(draft))
    assert response.status_code == 200, response.text
    assert response.json()["saved"] == draft["id"]

    saved_case = next(c for c in json.loads(catalog.read_text())["cases"] if c["id"] == draft["id"])
    assert saved_case["solution"].strip() == draft["solution"]
    assert "expected" not in saved_case  # interviews-init computes it
    saved_brief = json.loads(briefs.read_text())["briefs"][draft["id"]]
    assert [column for column, _ in saved_brief["en"]["returns"]] == ["order_id", "amount"]

    assert (tmp_path / f"{draft['id']}.yaml").exists()
    assert response.json()["interviews_init_ok"] is True

    again = call("POST", "/api/authoring/sql/save", shared(), json=as_body(draft))
    assert again.status_code == 422  # the id is now taken


def test_draft_is_not_mutated_by_checks():
    draft = a_draft()
    before = copy.deepcopy(draft)
    call("POST", "/api/authoring/sql/check", shared(), json=as_body(draft))
    assert draft == before


def test_a_yaml_problem_reads_into_the_draft_the_checks_take(tmp_path):
    path = tmp_path / "test-authoring-orders.yaml"
    path.write_text(
        """
id: test-authoring-orders
difficulty: Easy
minutes: 10
topic: Basics
tables: [orders]
ordered: false
title: {vi: Thử, en: Trial}
prompt: {vi: Liệt kê đơn., en: List orders.}
brief:
  vi:
    goal: [Liệt kê đơn.]
    returns:
      - {column: order_id, description: Đơn.}
      - {column: amount, description: Số tiền.}
    rules: [Không cần thứ tự.]
  en:
    goal: [List orders.]
    returns:
      - {column: order_id, description: The order.}
      - {column: amount, description: Its amount.}
    rules: [No particular order.]
solution: |
  SELECT order_id, amount
  FROM orders
""",
        encoding="utf-8",
    )
    draft = authoring.load_file(path)
    assert draft["brief"]["en"]["returns"] == [
        ["order_id", "The order."],
        ["amount", "Its amount."],
    ]
    assert draft["solution"].startswith("SELECT order_id, amount")
    tables = interview_api.catalog()["tables"]
    assert authoring.draft_problems(draft, tables, set()) == []


def test_a_misspelt_key_is_an_error_not_ignored(tmp_path):
    path = tmp_path / "x.yaml"
    path.write_text("id: x-one\nsolutoin: SELECT 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unknown keys: solutoin"):
        authoring.load_file(path)


def test_returns_must_be_column_and_description_mappings():
    with pytest.raises(ValueError, match="each item needs column and description"):
        authoring.from_document({"brief": {"en": {"returns": [["order_id", "The order."]]}}})


def test_yaml_syntax_errors_say_so(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("id: [unclosed\n", encoding="utf-8")
    with pytest.raises(ValueError, match="not valid YAML"):
        authoring.load_file(path)


def test_parse_reads_the_yaml_into_a_draft():
    response = call("POST", "/api/authoring/sql/parse", shared(), json=as_body(a_draft()))
    assert response.status_code == 200, response.text
    draft = response.json()["draft"]
    assert draft["id"] == "test-authoring-orders"
    assert draft["brief"]["en"]["returns"] == [
        ["order_id", "The order."],
        ["amount", "Its amount."],
    ]


def test_run_gives_a_learner_query_the_sample_rows():
    response = call(
        "POST",
        "/api/authoring/sql/run",
        shared(),
        json={"yaml": as_yaml(a_draft()), "sql": "SELECT order_id FROM orders LIMIT 3"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["columns"] == ["order_id"]
    assert body["row_count"] == 3


def test_run_reports_a_query_error_with_its_message():
    response = call(
        "POST",
        "/api/authoring/sql/run",
        shared(),
        json={"yaml": as_yaml(a_draft()), "sql": "SELECT no_such_column FROM orders"},
    )
    assert response.status_code == 422
    assert response.json()["detail"]["problems"]


def test_sample_data_in_the_file_is_the_input_and_rows_must_fit_the_columns():
    text = """
id: test-authoring-inline
difficulty: Easy
minutes: 10
topic: Basics
tables: [visits]
ordered: false
title: {vi: Thử, en: Trial}
prompt: {vi: Đếm., en: Count.}
brief:
  vi:
    goal: [Đếm.]
    returns: [{column: n, description: Số dòng.}]
    rules: [Không cần thứ tự.]
  en:
    goal: [Count.]
    returns: [{column: n, description: Row count.}]
    rules: [No order.]
data:
  visits:
    columns: [[visit_id, INTEGER]]
    rows: [[1], [2], [3]]
solution: SELECT COUNT(*) AS n FROM visits
"""
    draft = authoring.from_document(yaml.safe_load(text))
    assert draft["data"]["visits"]["rows"] == [[1], [2], [3]]
    assert authoring.draft_problems(draft, interview_api.catalog()["tables"], set()) == []
    response = call("POST", "/api/authoring/sql/check", shared(), json={"yaml": text})
    assert response.status_code == 200, response.text
    assert response.json()["rows"] == [[3]]

    broken = text.replace("rows: [[1], [2], [3]]", "rows: [[1, 9]]")
    with pytest.raises(ValueError, match="every row needs 1 values"):
        authoring.from_document(yaml.safe_load(broken))
