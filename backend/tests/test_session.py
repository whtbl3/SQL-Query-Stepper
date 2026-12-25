"""Sign-in (Google-only sessions): shared password/admin login has been removed."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import auth
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS, signed_in


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    auth.reset()
    return TestClient(app_module.app)


def test_password_sign_in_is_removed(client):
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    assert r.status_code == 405
    assert client.get("/api/session").status_code == 401


def test_a_google_session_is_returned_by_get_session(client):
    signed_in(client)
    assert client.get("/api/session").json() == {
        "name": "Learner",
        "personal": True,
        "author": False,
    }


def test_the_steppers_api_is_open_without_a_session(client):
    for method, path, body in [
        ("get", "/api/tables", None),
        ("post", "/api/tables", {"default_name": "customers", "markdown": CUSTOMERS}),
        ("post", "/api/steps", {"sql": "SELECT 1"}),
        ("post", "/api/check", {"sql": "SELECT 1", "reference": "SELECT 1"}),
    ]:
        r = getattr(client, method)(path, json=body) if body else getattr(client, method)(path)
        assert r.status_code == 200, path


def test_signing_out_closes_the_session(client):
    signed_in(client)
    assert client.get("/api/session").status_code == 200
    assert client.delete("/api/session").status_code == 200
    assert client.get("/api/session").status_code == 401


def test_a_readable_hint_names_the_learner_but_opens_nothing(client):
    """The page reads the hint to open at once; the API trusts only the session cookie."""
    fake = TestClient(app_module.app)
    fake.cookies.set("stepwise_user", "Learner")
    asked = fake.get("/api/session")
    assert asked.status_code == 401
    # Asking without a session clears a stale hint.
    assert "stepwise_user=" in asked.headers.get("set-cookie", "")
