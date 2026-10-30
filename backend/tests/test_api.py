import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS, ORDERS, PRODUCTS_CSV


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    return TestClient(app_module.app)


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
