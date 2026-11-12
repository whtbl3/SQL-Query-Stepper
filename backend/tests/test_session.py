"""Sign-in (spec 043): one local account; the Stepper's API is open, the model is not."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import auth
from sqlstepper.engine import Engine

from .conftest import CUSTOMERS, signed_in


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    # No model is called here: only who may ask it.
    monkeypatch.setattr(app_module.llm, "natural", lambda sql, language="en": {"text": None})
    monkeypatch.delenv("STEPWISE_USER", raising=False)
    monkeypatch.delenv("STEPWISE_PASSWORD", raising=False)
    auth.reset()
    return TestClient(app_module.app)


def test_the_default_account_signs_in(client):
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    assert r.status_code == 200
    assert r.json() == {"name": "admin"}
    assert client.get("/api/session").json() == {"name": "admin"}


def test_a_wrong_name_or_password_says_the_same_and_signs_nothing_in(client):
    wrong_password = client.post("/api/session", json={"name": "admin", "password": "nope"})
    wrong_name = client.post("/api/session", json={"name": "root", "password": "admin"})
    for r in (wrong_password, wrong_name):
        assert r.status_code == 401
        assert r.json() == {"error": "Wrong name or password", "kind": "auth"}
        assert "stepwise_session" not in r.cookies
    assert client.get("/api/session").status_code == 401


def test_the_account_comes_from_the_environment(client, monkeypatch):
    monkeypatch.setenv("STEPWISE_USER", "phuc")
    monkeypatch.setenv("STEPWISE_PASSWORD", "s3cret")
    assert (
        client.post("/api/session", json={"name": "admin", "password": "admin"}).status_code == 401
    )
    r = client.post("/api/session", json={"name": "phuc", "password": "s3cret"})
    assert r.json() == {"name": "phuc"}


def test_the_steppers_api_is_open_without_a_session(client):
    for method, path, body in [
        ("get", "/api/tables", None),
        ("post", "/api/tables", {"default_name": "customers", "markdown": CUSTOMERS}),
        ("post", "/api/steps", {"sql": "SELECT 1"}),
        ("post", "/api/check", {"sql": "SELECT 1", "reference": "SELECT 1"}),
        ("get", "/api/llm", None),
    ]:
        r = getattr(client, method)(path, json=body) if body else getattr(client, method)(path)
        assert r.status_code == 200, path


def test_the_models_wording_needs_a_session(client):
    body = {"sql": "SELECT 1", "language": "en"}
    r = client.post("/api/meaning/natural", json=body)
    assert r.status_code == 401
    assert r.json()["kind"] == "auth"
    signed_in(client)
    assert client.post("/api/meaning/natural", json=body).status_code != 401


def test_signing_out_closes_the_session(client):
    signed_in(client)
    body = {"sql": "SELECT 1", "language": "en"}
    assert client.post("/api/meaning/natural", json=body).status_code != 401
    assert client.delete("/api/session").status_code == 200
    assert client.get("/api/session").status_code == 401
    assert client.post("/api/meaning/natural", json=body).status_code == 401


def test_the_session_cookie_is_http_only_same_site_and_for_the_browser_session(client):
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    cookie = r.headers["set-cookie"].lower()
    assert "stepwise_session=" in cookie
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "path=/" in cookie
    assert "max-age" not in cookie and "expires" not in cookie


def test_a_readable_hint_names_the_learner_but_opens_nothing(client):
    """The page reads the hint to open at once; the API trusts only the session cookie."""
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    assert r.cookies.get("stepwise_user") == "admin"
    fake = TestClient(app_module.app)
    fake.cookies.set("stepwise_user", "admin")
    natural = {"sql": "SELECT 1", "language": "en"}
    assert fake.post("/api/meaning/natural", json=natural).status_code == 401
    # Asking without a session clears a stale hint.
    assert "stepwise_user=" in fake.get("/api/session").headers.get("set-cookie", "")
