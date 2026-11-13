"""Checking a practice answer against a reference query (spec 040)."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS, ORDERS, signed_in

REFERENCE = "SELECT order_id, status FROM orders WHERE customer_id = 1"


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    test_client = signed_in(TestClient(app_module.app))
    paste = f"customers{CUSTOMERS}\norders:{ORDERS}"
    assert test_client.post("/api/tables", json={"markdown": paste}).status_code == 200
    return test_client


def check(client: TestClient, sql: str, reference: str = REFERENCE, ordered: bool = False):
    return client.post("/api/check", json={"sql": sql, "reference": reference, "ordered": ordered})


def test_same_rows_in_another_order_are_correct(client):
    body = check(
        client, "SELECT order_id, status FROM orders WHERE customer_id = 1 ORDER BY 1 DESC"
    )
    assert body.status_code == 200
    result = body.json()
    assert result["correct"] is True
    assert result["missing"]["count"] == 0
    assert result["extra"]["count"] == 0


def test_column_names_compare_without_case(client):
    result = check(client, "SELECT ORDER_ID, Status FROM orders WHERE customer_id = 1").json()
    assert result["correct"] is True


def test_hidden_row_ids_are_not_compared(client):
    result = check(client, "SELECT * FROM customers", reference="SELECT * FROM customers").json()
    assert result["correct"] is True
    assert result["columns"]["got"] == ["customer_id", "name"]


def test_missing_and_extra_rows_are_counted_with_examples(client):
    result = check(client, "SELECT order_id, status FROM orders WHERE customer_id = 2").json()
    assert result["correct"] is False
    assert result["missing"]["count"] == 2
    assert sorted(result["missing"]["rows"]) == [[1, "Completed"], [2, "Cancelled"]]
    assert result["extra"] == {"count": 1, "rows": [[3, "Cancelled"]]}


def test_duplicates_count_as_rows(client):
    result = check(
        client,
        "SELECT order_id, status FROM orders WHERE customer_id = 1 UNION ALL "
        "SELECT order_id, status FROM orders WHERE order_id = 1",
    ).json()
    assert result["correct"] is False
    assert result["extra"]["count"] == 1


def test_other_columns_are_reported(client):
    result = check(client, "SELECT order_id FROM orders WHERE customer_id = 1").json()
    assert result["correct"] is False
    assert result["columns"] == {"expected": ["order_id", "status"], "got": ["order_id"]}
    assert result["missing"] is None
    assert result["extra"] is None


def test_renamed_column_with_the_same_rows_is_not_correct(client):
    result = check(client, "SELECT order_id AS id, status FROM orders WHERE customer_id = 1").json()
    assert result["correct"] is False
    assert result["columns"]["got"] == ["id", "status"]
    # The rows are still compared by position, so the feedback can say they match.
    assert result["missing"]["count"] == 0
    assert result["extra"]["count"] == 0


def test_an_ordered_exercise_needs_the_order(client):
    reference = "SELECT order_id FROM orders ORDER BY order_id DESC"
    wrong = check(client, "SELECT order_id FROM orders ORDER BY order_id", reference, True).json()
    assert wrong["correct"] is False
    assert wrong["order_ok"] is False
    assert wrong["missing"]["count"] == 0
    right = check(client, "SELECT order_id FROM orders ORDER BY 1 DESC", reference, True).json()
    assert right["correct"] is True
    assert right["order_ok"] is True


def test_an_unordered_exercise_ignores_the_order(client):
    result = check(client, "SELECT order_id FROM orders ORDER BY 1", "SELECT order_id FROM orders")
    assert result.json()["order_ok"] is None


def test_an_expected_empty_result_matches_an_empty_answer(client):
    reference = "SELECT name FROM customers WHERE customer_id > 10"
    result = check(client, "SELECT name FROM customers WHERE name = 'Nobody'", reference).json()
    assert result["correct"] is True
    assert result["got_rows"] == 0


def test_an_empty_wrong_answer_says_no_rows(client):
    result = check(client, "SELECT order_id, status FROM orders WHERE customer_id = 9").json()
    assert result["correct"] is False
    assert result["got_rows"] == 0
    assert result["expected_rows"] == 2


def test_only_select_is_accepted(client):
    for sql in ["DROP TABLE orders", "SELECT 1; SELECT 2", "COPY orders TO 'x.csv'"]:
        result = check(client, sql)
        assert result.status_code == 400
        assert result.json()["kind"] in {"not_select", "parse"}
    assert client.get("/api/tables").json()["tables"][1]["name"] == "orders"


def test_a_reference_that_is_not_select_is_refused(client):
    result = check(client, "SELECT 1", reference="DROP TABLE orders")
    assert result.status_code == 400
    assert result.json()["kind"] == "reference"


def test_a_duckdb_error_is_reported(client):
    result = check(client, "SELECT nope FROM orders")
    assert result.status_code == 400
    assert result.json()["kind"] == "duckdb"


def check_named(client, sql, reference=REFERENCE, names=None, ordered=False):
    body = {"sql": sql, "reference": reference, "ordered": ordered, "names": names}
    return client.post("/api/check", json=body).json()


def test_columns_in_another_order_are_correct(client):
    """The right columns, listed in another order, are the right answer (2026-11-05)."""
    result = check_named(
        client, "SELECT status, order_id FROM orders WHERE customer_id = 1", names=[]
    )
    assert result["correct"] is True


def test_a_name_counts_only_when_the_exercise_asks_for_it(client):
    reference = "SELECT order_id, COUNT(*) AS so_dong FROM orders GROUP BY order_id"
    unnamed = "SELECT order_id, COUNT(*) AS n FROM orders GROUP BY order_id"
    assert check_named(client, unnamed, reference, names=[])["correct"] is True
    assert check_named(client, unnamed, reference, names=["so_dong"])["correct"] is False
    named = "SELECT COUNT(*) AS so_dong, order_id FROM orders GROUP BY order_id"
    assert check_named(client, named, reference, names=["so_dong"])["correct"] is True


def test_other_values_are_still_wrong_whatever_the_column_order(client):
    result = check_named(
        client, "SELECT status, order_id FROM orders WHERE customer_id = 2", names=[]
    )
    assert result["correct"] is False
    assert result["missing"]["count"] > 0
