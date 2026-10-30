from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS


def test_load_table_then_run_steps(monkeypatch):
    monkeypatch.setattr(app_module, "engine", Engine())
    client = TestClient(app_module.app)

    loaded = client.post("/api/tables", json={"name": "customers", "markdown": CUSTOMERS})
    assert loaded.status_code == 200
    assert loaded.json()["row_count"] == 4

    result = client.post("/api/steps", json={"sql": "SELECT name FROM customers"})
    assert result.status_code == 200
    steps = result.json()["steps"]
    assert [s["kind"] for s in steps] == ["from", "select"]
    assert "__rid" not in steps[0]["columns"]


def test_errors_are_400_with_kind(monkeypatch):
    monkeypatch.setattr(app_module, "engine", Engine())
    client = TestClient(app_module.app)

    bad_table = client.post("/api/tables", json={"name": "x", "markdown": "| a |\n| 1 | 2 |"})
    assert bad_table.status_code == 400
    assert bad_table.json()["kind"] == "table"

    missing = client.post("/api/steps", json={"sql": "SELECT * FROM nope"})
    assert missing.status_code == 400
    assert missing.json()["kind"] == "duckdb"
