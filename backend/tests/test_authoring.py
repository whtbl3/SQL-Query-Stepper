"""Spec 068: authoring SQL problems. Who may author, what a draft must hold, checking and saving."""

import asyncio
import copy
import json
import os
import shutil
from datetime import datetime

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
    os.environ["CHALKLINE_OWNER_EMAILS"] = "owner@example.com"
    owner = auth.google_user("sub-owner", "owner@example.com", "Owner")
    return {auth.COOKIE: auth.open_session("Owner", owner)}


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
        "hints": draft["hints"],
        "explanation": draft["explanation"],
    }
    for key in ("reference", "tests", "forbid", "data", "solutions"):
        if key in draft:
            doc[key] = draft[key]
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
        "explanation": {"vi": ["Chỉ cần hai cột."], "en": ["Two columns are enough."]},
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
    assert authoring.is_author(auth.Account("admin", None)) is False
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
    monkeypatch.setattr(authoring_api, "initialize_case", lambda case: None)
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
hints: {vi: [Gợi ý.], en: [A hint.]}
explanation: {vi: [Giải thích.], en: [Why.]}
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
hints: {vi: [Gợi ý.], en: [A hint.]}
explanation: {vi: [Giải thích.], en: [Why.]}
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


def test_the_template_is_a_problem_that_passes_every_check():
    path = authoring.YAML_DIR / "TEMPLATE.yaml"
    response = call("POST", "/api/authoring/sql/check", shared(), json={"yaml": path.read_text()})
    assert response.status_code == 200, response.text
    assert [test["name"] for test in response.json()["tests"]] == [
        "every customer has ordered",
        "no orders at all",
    ]


def test_hints_and_explanation_are_required():
    # The interview page reads hints[lang] and the solution view explanation: without them
    # the saved problem breaks its page.
    draft = a_draft()
    del draft["hints"]
    draft["explanation"] = {"vi": ["Có."]}
    problems = authoring.draft_problems(draft, interview_api.catalog()["tables"], set())
    assert "hints must have vi and en lists" in problems
    assert any(item.startswith("explanation.en") for item in problems)


ORDERS = {"columns": [["order_id", "INTEGER"], ["amount", "INTEGER"]], "rows": [[1, 5]]}


def test_hidden_tests_run_on_check_and_are_saved_with_their_rows(monkeypatch, tmp_path):
    catalog = tmp_path / "catalog.json"
    briefs = tmp_path / "briefs.json"
    shutil.copy(authoring.CATALOG, catalog)
    shutil.copy(authoring.BRIEFS, briefs)
    monkeypatch.setattr(authoring, "CATALOG", catalog)
    monkeypatch.setattr(authoring, "BRIEFS", briefs)
    monkeypatch.setattr(authoring, "YAML_DIR", tmp_path)
    monkeypatch.setattr(authoring_api, "initialize_case", lambda case: None)
    monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")
    draft = a_draft()
    draft["tests"] = [
        {"name": "one order", "data": {"orders": ORDERS}},
        {"name": "no orders", "data": {"orders": {**ORDERS, "rows": []}}},
    ]
    draft["forbid"] = [r"\bLIMIT\b"]
    draft["reference"] = {"provider": "DataLemur", "company": "Amazon"}
    draft["solutions"] = {"sqlite": draft["solution"]}

    check = call("POST", "/api/authoring/sql/check", shared(), json=as_body(draft))
    assert check.status_code == 200, check.text
    assert check.json()["tests"][0]["rows"] == [[1, 5]]
    assert check.json()["tests"][1]["rows"] == []
    assert check.json()["engine_checks"]["sqlite"]["hidden"] == [
        {"name": "one order", "passed": True},
        {"name": "no orders", "passed": True},
    ]

    response = call("POST", "/api/authoring/sql/save", shared(), json=as_body(draft))
    assert response.status_code == 200, response.text
    case = next(c for c in json.loads(catalog.read_text())["cases"] if c["id"] == draft["id"])
    assert case["hidden_tests"][0] == {
        "name": "one order",
        "tables": {"orders": ORDERS},
        "expected": {"columns": ["order_id", "amount"], "rows": [[1, 5]]},
    }
    assert case["forbid"] == [r"\bLIMIT\b"]
    assert case["reference"] == {
        "provider": "DataLemur",
        "company": "Amazon",
        "title": "Trial",
        "url": "",
    }
    assert case["explanation"]["en"] == ["Two columns are enough."]
    assert case["solutions"] == draft["solutions"]
    assert datetime.fromisoformat(case["published_at"]).utcoffset().total_seconds() == 0
    assert (
        yaml.safe_load((tmp_path / f"{draft['id']}.yaml").read_text())["solutions"]
        == draft["solutions"]
    )

    monkeypatch.setattr(interview_api, "CATALOG", catalog)
    published = call("GET", "/api/interviews", shared()).json()["cases"]
    public_case = next(c for c in published if c["id"] == draft["id"])
    assert public_case["answer_engines"] == ["sqlite"]
    assert public_case["published_at"] == case["published_at"]
    assert "solutions" not in public_case
    url = f"/api/interviews/{draft['id']}/solution"
    assert call("GET", url).status_code == 402
    assert call("GET", url, shared()).json()["solutions"] == draft["solutions"]


def test_engine_answer_must_pass_hidden_tests_before_publishing(monkeypatch):
    draft = a_draft()
    draft["tests"] = [{"name": "no orders", "data": {"orders": {**ORDERS, "rows": []}}}]
    draft["solutions"] = {
        "sqlite": draft["solution"]
        + " UNION ALL SELECT 99, 0 WHERE NOT EXISTS (SELECT 1 FROM orders)"
    }
    monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")
    for endpoint in ("check", "save"):
        response = call("POST", f"/api/authoring/sql/{endpoint}", shared(), json=as_body(draft))
        assert response.status_code == 422, response.text
        assert response.json()["detail"]["problems"] == ["solutions.sqlite: failed no orders"]
    assert draft["id"] not in authoring_api._existing_ids()


def test_invalid_engine_answers_are_reported_at_their_yaml_keys():
    draft = a_draft()
    draft["solutions"] = {"spark": "some code", "pandas": ""}
    response = call("POST", "/api/authoring/sql/parse", shared(), json=as_body(draft))
    assert response.status_code == 422
    issues = response.json()["detail"]["diagnostics"]
    assert [item["message"].split(":")[0] for item in issues] == [
        "solutions.spark",
        "solutions.pandas",
    ]
    assert issues[1]["line"] == issues[0]["line"] + 1


def test_a_hidden_test_must_give_every_table_and_patterns_must_compile():
    draft = a_draft()
    draft["tables"] = ["orders", "customers"]
    draft["tests"] = [{"name": "only orders", "data": {"orders": ORDERS}}]
    draft["forbid"] = ["(unclosed"]
    draft = authoring.from_document(yaml.safe_load(as_yaml(draft)))
    problems = authoring.draft_problems(draft, interview_api.catalog()["tables"], set())
    assert any(
        item.startswith("tests.only orders: data must give every table") for item in problems
    )
    assert any(item.startswith("forbid /(unclosed/") for item in problems)
    with pytest.raises(ValueError, match="tests\\[0\\] needs name and data"):
        authoring.from_document({"tests": [{"name": "x"}]})


def test_author_diagnostics_point_at_syntax_and_nested_schema_errors():
    broken = call("POST", "/api/authoring/sql/parse", shared(), json={"yaml": "id: [\n"})
    assert broken.status_code == 422
    assert broken.json()["detail"]["kind"] == "syntax"
    assert broken.json()["detail"]["line"] == 2
    draft = a_draft()
    draft["title"]["vi"] = ""
    text = as_yaml(draft)
    invalid = call("POST", "/api/authoring/sql/parse", shared(), json={"yaml": text})
    issue = invalid.json()["detail"]["diagnostics"][0]
    assert issue["kind"] == "schema"
    assert text.splitlines()[issue["line"] - 1].strip().startswith("vi:")


def test_edited_candidate_uses_reference_and_never_publishes():
    draft = a_draft()
    draft["tests"] = [{"name": "empty", "data": {"orders": {**ORDERS, "rows": []}}}]
    body = {"yaml": as_yaml(draft), "sql": draft["solution"] + " WHERE false"}
    result = call("POST", "/api/authoring/sql/test", shared(), json=body)
    assert result.status_code == 200, result.text
    assert result.json()["sample_passed"] is False
    assert result.json()["hidden"] == [{"name": "empty", "passed": True}]
    assert draft["id"] not in authoring_api._existing_ids()


def test_updating_solution_only_replaces_its_yaml_scalar():
    text = (authoring.YAML_DIR / "TEMPLATE.yaml").read_text()
    sql = "SELECT 1 AS n\nFROM orders\n"
    result = call("POST", "/api/authoring/sql/solution", shared(), json={"yaml": text, "sql": sql})
    assert result.status_code == 200, result.text
    updated = result.json()["yaml"]
    assert yaml.safe_load(updated) == {**yaml.safe_load(text), "solution": sql}
    assert updated.split("solution: |")[0] == text.split("solution: |")[0]
    assert updated.split("ordered: true", 1)[1] == text.split("ordered: true", 1)[1]


def test_provisioning_failure_leaves_no_catalog_entry_or_yaml(monkeypatch, tmp_path):
    monkeypatch.setenv("CHALKLINE_AUTHORING_WRITE", "1")
    monkeypatch.setattr(authoring, "YAML_DIR", tmp_path)
    monkeypatch.setattr(authoring_api, "INTERVIEWS_INIT", ["false"])
    draft = a_draft()
    failed = call("POST", "/api/authoring/sql/save", shared(), json=as_body(draft))
    assert failed.status_code == 422
    assert draft["id"] not in authoring_api._existing_ids()
    assert list(tmp_path.iterdir()) == []
