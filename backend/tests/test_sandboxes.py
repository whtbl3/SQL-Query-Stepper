"""One Sandbox per browser (2026-11-12): one learner's tables never reach another's."""

from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import sandboxes

from .conftest import CUSTOMERS


def test_each_browser_has_its_own_tables(monkeypatch):
    monkeypatch.setattr(app_module, "engine", None)
    sandboxes.reset()
    first, second = TestClient(app_module.app), TestClient(app_module.app)
    loaded = first.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    assert loaded.status_code == 200
    assert sandboxes.valid_id(first.cookies.get(sandboxes.COOKIE))
    assert [t["name"] for t in first.get("/api/tables").json()["tables"]] == ["customers"]
    assert second.get("/api/tables").json()["tables"] == []
    ran = first.post("/api/steps", json={"sql": "SELECT name FROM customers"})
    assert ran.status_code == 200
    missing = second.post("/api/steps", json={"sql": "SELECT name FROM customers"})
    assert missing.status_code == 400
    # Dropping a table in one browser leaves the other's alone.
    second.post("/api/tables", json={"default_name": "customers", "markdown": CUSTOMERS})
    assert first.delete("/api/tables/customers").status_code == 200
    assert [t["name"] for t in second.get("/api/tables").json()["tables"]] == ["customers"]
    sandboxes.reset()


def test_idle_and_surplus_sandboxes_are_closed(monkeypatch):
    sandboxes.reset()
    monkeypatch.setattr(sandboxes, "MAX_ENGINES", 3)
    ids = [sandboxes.new_id() for _ in range(5)]
    for i in ids:
        sandboxes.get(i)
    assert sandboxes.count() == 3
    monkeypatch.setattr(sandboxes, "IDLE_SECONDS", 0)
    sandboxes.get(ids[-1])
    assert sandboxes.count() == 1
    sandboxes.reset()
