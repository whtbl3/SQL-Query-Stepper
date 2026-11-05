import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS, ORDERS, PRODUCTS_CSV, signed_in


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    return signed_in(TestClient(app_module.app))


def test_load_table_then_run_steps(client):
    loaded = client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    assert loaded.status_code == 200
    assert loaded.json()["tables"] == [{"name": "customers", "replaced": False, "row_count": 4}]

    result = client.post("/api/steps", json={"sql": "SELECT name FROM customers"})
    assert result.status_code == 200
    steps = result.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "select"]
    assert "__rid" not in steps[0]["columns"]


def test_paste_with_two_named_tables(client):
    paste = f"customers{CUSTOMERS}\norders:{ORDERS}"
    loaded = client.post("/api/tables", json={"markdown": paste})
    assert [t["name"] for t in loaded.json()["tables"]] == ["customers", "orders"]


def test_csv_upload_and_replace_notice(client):
    first = client.post("/api/tables/csv", json={"name": "products", "csv": PRODUCTS_CSV})
    assert first.json()["tables"] == [{"name": "products", "replaced": False, "row_count": 4}]

    again = client.post("/api/tables/csv", json={"name": "products", "csv": "a\n1\n"})
    assert again.json()["tables"][0]["replaced"] is True


def test_list_shows_types_and_dates_as_text(client):
    client.post("/api/tables/csv", json={"name": "products", "csv": PRODUCTS_CSV})
    (table,) = client.get("/api/tables").json()["tables"]
    assert table["types"] == ["BIGINT", "VARCHAR", "DOUBLE", "BOOLEAN", "DATE"]
    assert table["rows"][0] == [1, "Pen, blue", 1.5, True, "2024-01-15"]


def test_delete_table(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    assert client.delete("/api/tables/customers").status_code == 200
    assert client.get("/api/tables").json()["tables"] == []
    missing = client.delete("/api/tables/customers")
    assert missing.status_code == 400
    assert missing.json()["kind"] == "table"


def test_input_over_one_megabyte_is_rejected(client):
    big = "a\n" + "1\n" * 600_000
    for path, body in [
        ("/api/tables/csv", {"name": "big", "csv": big}),
        ("/api/tables", {"default_name": "big", "markdown": big}),
    ]:
        response = client.post(path, json=body)
        assert response.status_code == 400
        assert response.json()["kind"] == "too_large"
    assert client.get("/api/tables").json()["tables"] == []


def test_errors_are_400_with_kind(client):
    bad_table = client.post(
        "/api/tables", json={"default_name": "x", "markdown": "| a |\n| 1 | 2 |"}
    )
    assert bad_table.status_code == 400
    assert bad_table.json()["kind"] == "table"
    assert "line 2" in bad_table.json()["error"]

    bad_csv = client.post("/api/tables/csv", json={"name": "x", "csv": "a,b\n1\n"})
    assert bad_csv.status_code == 400
    assert bad_csv.json()["kind"] == "table"

    missing = client.post("/api/steps", json={"sql": "SELECT * FROM nope"})
    assert missing.status_code == 400
    assert missing.json()["kind"] == "duckdb"


def test_join_steps_over_http(client):
    client.post("/api/tables", json={"markdown": f"customers{CUSTOMERS}\norders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={
            "sql": "SELECT c.name, o.status FROM customers c "
            "JOIN orders o ON c.customer_id = o.customer_id"
        },
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "join", "select"]
    join = steps[1]
    assert join["source_names"] == ["c", "o"]
    assert len(join["sources"]) == len(join["reasons"]) == len(join["rows"]) == 4
    assert join["detail"]["join_type"] == "JOIN"
    assert {u["reason"] for u in join["detail"]["unmatched"]} == {
        "không có dòng nào của orders có customer_id = 4",
        "không thể khớp: o.customer_id là NULL",
    }


def test_single_table_steps_keep_their_shape(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    steps = client.post("/api/steps", json={"sql": "SELECT name FROM customers"}).json()["steps"]
    assert steps[0]["source_names"] == [] and steps[0]["detail"] is None
    assert steps[0]["reasons"] == [None] * 4


def test_too_large_join_is_a_clear_error(client):
    rows = "\n".join(f"| {i} |" for i in range(150))
    client.post(
        "/api/tables", json={"markdown": f"a\n| x |\n|---|\n{rows}\nb\n| y |\n|---|\n{rows}"}
    )
    response = client.post("/api/steps", json={"sql": "SELECT * FROM a CROSS JOIN b"})
    assert response.status_code == 400
    assert response.json()["kind"] == "too_large"


def test_where_step_over_http(client):
    client.post("/api/tables", json={"markdown": f"customers{CUSTOMERS}\norders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={
            "sql": "SELECT c.name FROM customers c LEFT JOIN orders o "
            "ON c.customer_id = o.customer_id WHERE o.status = 'Completed'"
        },
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "join", "where", "select"]
    where = steps[2]
    assert where["row_status"].count("kept") == len(steps[3]["rows"]) == 2
    assert where["detail"]["parts"] == ["o.status = 'Completed'"]
    assert where["detail"]["exact"] is True
    assert any("điền NULL" in (r or "") for r in where["reasons"])


def test_choosing_an_outer_row_over_http(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    sql = (
        "SELECT * FROM customers c WHERE customer_id IN "
        "(SELECT customer_id FROM customers d WHERE d.name = c.name)"
    )
    response = client.post("/api/steps", json={"sql": sql, "outer_rows": {"1": 2}})
    assert response.status_code == 200
    steps = response.json()["steps"]
    answers = next(s for s in steps if s["kind"] == "per_row")
    assert answers["detail"]["chosen"] == 2
    assert any(s["label"] == "WHERE d.name = 'Carol'" for s in steps)


def test_group_and_having_steps_over_http(client):
    client.post("/api/tables", json={"markdown": f"orders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={
            "sql": "SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id HAVING n > 1"
        },
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "group", "having", "select"]
    group = steps[1]
    assert group["columns"] == ["customer_id", "COUNT(*)"]
    assert group["detail"]["calculations"][0] == ["COUNT(*) = 2 dòng"]
    assert [m["row"] for m in group["detail"]["members"][0]] == [1, 2]
    assert "các khóa NULL được gộp chung một nhóm" in group["detail"]["notes"]
    assert steps[2]["row_status"] == ["kept", "removed", "removed", "removed"]


def test_ungrouped_column_error_has_a_hint(client):
    client.post("/api/tables", json={"markdown": f"orders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={"sql": "SELECT customer_id, status, COUNT(*) FROM orders GROUP BY customer_id"},
    )
    assert response.status_code == 400
    body = response.json()
    assert body["kind"] == "duckdb"
    # DuckDB's own words; the Vietnamese help is the screen's (spec 049).
    assert 'column "status" must appear in the GROUP BY clause' in body["error"]


def test_select_distinct_order_limit_steps_over_http(client):
    client.post("/api/tables", json={"markdown": f"orders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={"sql": "SELECT DISTINCT status FROM orders ORDER BY status DESC LIMIT 1"},
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "select", "distinct", "order", "limit"]
    select, distinct, order, limit = steps[1:]
    assert select["detail"]["previous_rows"] == [1, 2, 3, 4, 5]
    assert distinct["row_status"].count("kept") == 2
    assert order["rows"] == [["Completed"], ["Cancelled"]]
    assert order["detail"]["previous_rows"] == [1, 2]
    assert limit["row_status"] == ["kept", "removed"]
    assert limit["sql"] == "SELECT DISTINCT status FROM orders ORDER BY status DESC LIMIT 1"


def test_window_and_qualify_steps_over_http(client):
    client.post("/api/tables", json={"markdown": f"orders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={
            "sql": "SELECT order_id, status, COUNT(*) OVER (PARTITION BY status ORDER BY order_id) "
            "AS c FROM orders QUALIFY c <= 2"
        },
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "window", "qualify", "select"]
    window = steps[1]
    assert window["detail"]["result_columns"] == [3]
    assert [p["label"] for p in window["detail"]["partitions"]] == [
        "status = 'Cancelled'",
        "status = 'Completed'",
    ]
    assert window["detail"]["frames"][1] == [0, 1]
    assert window["reasons"][1] == "COUNT(*) = 2 dòng"
    assert steps[2]["row_status"].count("kept") == 4


def test_cte_steps_over_http(client):
    client.post("/api/tables", json={"markdown": f"orders{ORDERS}"})
    response = client.post(
        "/api/steps",
        json={
            "sql": "WITH done AS (SELECT * FROM orders WHERE status = 'Completed') "
            "SELECT COUNT(*) AS n FROM done"
        },
    )
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "where", "select", "from", "group", "select"]
    assert [s["scope"] for s in steps] == ["done"] * 3 + [None] * 3
    assert steps[2]["detail"]["cte_result"]["reads"] == 1
    assert steps[3]["detail"]["cte_source"] == "done"
    assert steps[-1]["rows"] == [[3]]
    assert "__cte" not in response.text


def test_set_operation_over_http(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    sql = "SELECT name FROM customers UNION ALL SELECT name FROM customers ORDER BY name"
    response = client.post("/api/steps", json={"sql": sql})
    assert response.status_code == 200
    steps = response.json()["steps"]
    assert [s["scope"] for s in steps] == ["query 1"] * 2 + ["query 2"] * 2 + [None] * 2
    setop = steps[4]
    assert setop["detail"]["set_op"]["sides"] == [0] * (len(setop["rows"]) // 2) + [1] * (
        len(setop["rows"]) // 2
    )


def test_set_operation_column_mismatch_over_http(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    sql = "SELECT name FROM customers UNION SELECT name, name FROM customers"
    response = client.post("/api/steps", json={"sql": sql})
    assert response.status_code == 400
    assert "column" in response.json()["error"].lower()


def test_steps_name_the_tables_the_query_uses(client):
    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    response = client.post("/api/steps", json={"sql": "SELECT name FROM customers c"})
    assert response.json()["tables"] == [
        {"name": "customers", "alias": "c", "kind": "table", "columns": ["name"]}
    ]


def test_choosing_a_round_over_http(client):
    sql = (
        "WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM t WHERE n < 4) "
        "SELECT n FROM t"
    )
    response = client.post("/api/steps", json={"sql": sql, "rounds": {"t": 2}})
    assert response.status_code == 200
    steps = response.json()["steps"]
    it = next(s for s in steps if s["kind"] == "iterations")
    assert it["detail"]["chosen"] == 2
    assert it["highlight"]["main"]


def test_requests_at_the_same_time_do_not_share_the_connection(client, monkeypatch):
    """Steps and the meaning asked at once (spec 034) must not run on DuckDB together."""
    from concurrent.futures import ThreadPoolExecutor

    from sqlstepper import llm

    monkeypatch.setattr(llm, "_generate", lambda prompt: "Names, one row each.")

    client.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    sql = "SELECT name FROM customers WHERE customer_id > 1"

    def run(i: int) -> int:
        path = "/api/steps" if i % 2 else "/api/meaning/natural"
        return client.post(path, json={"sql": sql}).status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert set(pool.map(run, range(40))) == {200}


def test_the_sandbox_path_serves_the_page(client):
    if not app_module.FRONTEND_DIST.is_dir():
        pytest.skip("frontend not built")
    page = client.get("/sandbox")
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-cache"
    assert client.get("/").headers["cache-control"] == "no-cache"
    assert '<div id="root">' in page.text


def test_a_division_by_zero_shows_infinity_as_duckdb_writes_it(client):
    """DuckDB gives inf for 1.0 / 0; JSON has no infinity, so it is sent as text (spec 047)."""
    client.post("/api/tables", json={"default_name": "t", "markdown": "| a |\n|---|\n| 0 |\n"})
    steps = client.post("/api/steps", json={"sql": "SELECT 1.0 / a AS x, -1.0 / a AS y FROM t"})
    assert steps.status_code == 200
    assert steps.json()["steps"][-1]["rows"] == [["inf", "-inf"]]
    check = client.post(
        "/api/check", json={"sql": "SELECT 1.0 / a FROM t", "reference": "SELECT 2"}
    )
    assert check.status_code == 200
