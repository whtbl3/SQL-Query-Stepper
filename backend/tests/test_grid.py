"""Tables typed in a grid, with a type per column or Auto (spec 033)."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine, ParsedTable, TableError

from .conftest import signed_in


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    return signed_in(TestClient(app_module.app))


def grid(name, columns, rows):
    return {"name": name, "columns": [{"name": n, "type": t} for n, t in columns], "rows": rows}


def test_auto_columns_are_inferred_and_chosen_types_are_kept(client):
    body = grid(
        "orders",
        [("order_id", "auto"), ("code", "text"), ("amount", "decimal"), ("day", "date")],
        [["1", "007", "10", "2024-01-05"], ["2", "042", None, "2024-02-01"]],
    )
    loaded = client.post("/api/tables/grid", json=body)
    assert loaded.status_code == 200
    assert loaded.json()["tables"] == [{"name": "orders", "replaced": False, "row_count": 2}]
    tables = client.get("/api/tables").json()["tables"]
    columns = dict(zip(tables[0]["columns"], tables[0]["types"], strict=True))
    assert columns == {
        "order_id": "BIGINT",
        "code": "VARCHAR",  # Auto would have made it a number and lost the zeros
        "amount": "DOUBLE",
        "day": "DATE",
    }
    rows = client.post("/api/steps", json={"sql": "SELECT code, amount FROM orders"}).json()
    assert rows["steps"][-1]["rows"] == [["007", 10.0], ["042", None]]


def test_cells_that_do_not_fit_their_type_are_named(client):
    body = grid(
        "t", [("n", "integer"), ("d", "date")], [["1", "2024-01-01"], ["10x", "2024-02-31"]]
    )
    response = client.post("/api/tables/grid", json=body)
    assert response.status_code == 400
    message = response.json()["error"]
    assert "row 2, column n: '10x' is not an integer" in message
    assert "row 2, column d: '2024-02-31' is not a date" in message


def test_rows_must_match_the_columns(client):
    response = client.post("/api/tables/grid", json=grid("t", [("a", "auto")], [["1", "2"]]))
    assert response.status_code == 400
    assert "row 1 has 2 cells" in response.json()["error"]


def test_engine_types_and_booleans():
    engine = Engine()
    engine.load_tables(
        [ParsedTable("t", ["ok", "at"], [["yes", None], ["false", None]], ["text", "timestamp"])]
    )
    assert engine.run('SELECT ok FROM "t"')[1] == [("yes",), ("false",)]
    with pytest.raises(TableError, match="is not true or false"):
        engine.load_tables([ParsedTable("u", ["b"], [["maybe"]], ["boolean"])])
