"""Sign in with Google, lasting sessions and progress per account (spec 059)."""

import base64
import json
import time
import urllib.parse

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import auth, google_auth
from sqlstepper.engine import Engine

PUBLIC = "https://chalk.example"
CLIENT = "client-123.apps.googleusercontent.com"


def _token(**claims) -> str:
    body = {
        "iss": "https://accounts.google.com",
        "aud": CLIENT,
        "exp": int(time.time()) + 600,
        "sub": "google-sub-1",
        "email": "learner@example.com",
        "email_verified": True,
        "name": "Lan Learner",
    }
    body.update(claims)
    part = base64.urlsafe_b64encode(json.dumps(body).encode()).rstrip(b"=").decode()
    return f"header.{part}.signature"


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    monkeypatch.setenv("CHALKLINE_GOOGLE_CLIENT_ID", CLIENT)
    monkeypatch.setenv("CHALKLINE_GOOGLE_CLIENT_SECRET", "shh")
    monkeypatch.setenv("CHALKLINE_PUBLIC_URL", PUBLIC + "/")
    auth.reset()
    return TestClient(app_module.app, base_url=PUBLIC)


def _start(client, next_path="/#/practice"):
    r = client.get("/api/auth/google/start", params={"next": next_path}, follow_redirects=False)
    assert r.status_code == 303
    target = urllib.parse.urlparse(r.headers["location"])
    query = urllib.parse.parse_qs(target.query)
    return r, query


def _finish(client, monkeypatch, token=None, state=None, seen=None):
    _, query = _start(client)

    def exchange(code, verifier, client_id, secret, redirect):
        if seen is not None:
            seen.update(code=code, verifier=verifier, redirect=redirect, secret=secret)
        return {"id_token": token or _token()}

    monkeypatch.setattr(google_auth, "_exchange", exchange)
    return client.get(
        google_auth.CALLBACK,
        params={"code": "the-code", "state": state or query["state"][0]},
        follow_redirects=False,
    )


def test_providers_say_whether_google_is_set_up(client, monkeypatch):
    assert client.get("/api/auth/providers").json() == {"password": True, "google": True}
    monkeypatch.delenv("CHALKLINE_GOOGLE_CLIENT_SECRET")
    assert client.get("/api/auth/providers").json() == {"password": True, "google": False}
    assert client.get("/api/auth/google/start", follow_redirects=False).status_code == 404


def test_start_sends_the_browser_to_google_with_state_and_pkce(client):
    r, query = _start(client)
    assert r.headers["location"].startswith(google_auth.AUTHORIZE + "?")
    assert query["client_id"] == [CLIENT]
    assert query["redirect_uri"] == [PUBLIC + "/api/auth/google/callback"]
    assert query["scope"] == ["openid email profile"]
    assert query["code_challenge_method"] == ["S256"]
    assert len(query["state"][0]) >= 24
    cookie = r.headers["set-cookie"].lower()
    assert google_auth.FLOW_COOKIE in cookie
    assert "httponly" in cookie and "secure" in cookie
    assert "path=/api/auth/google/callback" in cookie


def test_a_google_sign_in_opens_a_lasting_personal_session(client, monkeypatch):
    seen: dict = {}
    r = _finish(client, monkeypatch, seen=seen)
    assert r.status_code == 303
    assert r.headers["location"] == PUBLIC + "/#/practice"
    assert seen["code"] == "the-code" and seen["redirect"] == PUBLIC + google_auth.CALLBACK
    cookies = r.headers.get_list("set-cookie")
    session = next(c for c in cookies if c.startswith(auth.COOKIE + "="))
    assert "Max-Age=2592000" in session and "HttpOnly" in session and "Secure" in session
    assert client.get("/api/session").json() == {
        "name": "Lan Learner",
        "personal": True,
        "author": False,
    }


def test_the_same_google_account_is_one_learner(client, monkeypatch):
    _finish(client, monkeypatch)
    client.put("/api/progress", json={"data": {"sqlstepper.days": "{}"}})
    other = TestClient(app_module.app, base_url=PUBLIC)
    _finish(other, monkeypatch, token=_token(name="Lan L."))
    assert other.get("/api/session").json()["name"] == "Lan L."
    assert other.get("/api/progress").json() == {"data": {"sqlstepper.days": "{}"}}


@pytest.mark.parametrize(
    "claims",
    [
        {"aud": "someone-else"},
        {"iss": "https://evil.example"},
        {"exp": int(time.time()) - 5},
        {"sub": ""},
    ],
)
def test_a_wrong_id_token_signs_nothing_in(client, monkeypatch, claims):
    r = _finish(client, monkeypatch, token=_token(**claims))
    assert r.headers["location"] == PUBLIC + "/?signin=failed"
    assert client.get("/api/session").status_code == 401


def test_a_wrong_state_or_no_flow_cookie_signs_nothing_in(client, monkeypatch):
    r = _finish(client, monkeypatch, state="forged")
    assert r.headers["location"] == PUBLIC + "/?signin=failed"
    fresh = TestClient(app_module.app, base_url=PUBLIC)
    r = fresh.get(google_auth.CALLBACK, params={"code": "c", "state": "s"}, follow_redirects=False)
    assert r.headers["location"] == PUBLIC + "/?signin=failed"
    assert fresh.get("/api/session").status_code == 401


@pytest.mark.parametrize(
    ("given", "kept"),
    [
        ("/#/lesson/x", "/#/lesson/x"),
        ("https://evil.example/", "/"),
        ("//evil.example", "/"),
        ("/\\evil.example", "/"),
        (None, "/"),
    ],
)
def test_next_stays_on_this_site(given, kept):
    assert google_auth.safe_next(given) == kept


def test_sessions_outlive_the_process_memory(client):
    """A restart keeps sessions: they are read from the file, not from memory."""
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    token = r.cookies[auth.COOKIE]
    auth._ready.clear()  # as a new process would
    assert auth.name_of(token) == "admin"
    client.delete("/api/session")
    assert auth.name_of(token) is None


def test_the_session_token_is_stored_hashed(client):
    r = client.post("/api/session", json={"name": "admin", "password": "admin"})
    token = r.cookies[auth.COOKIE]
    with auth._db() as db:
        stored = [row[0] for row in db.execute("SELECT token_hash FROM sessions")]
    assert token not in stored and len(stored) == 1


def test_progress_is_for_a_personal_account_only(client, monkeypatch):
    assert client.get("/api/progress").status_code == 401
    client.post("/api/session", json={"name": "admin", "password": "admin"})
    assert client.get("/api/progress").status_code == 403
    assert client.put("/api/progress", json={"data": {}}).status_code == 403


def test_progress_keeps_known_keys_and_a_bounded_size(client, monkeypatch):
    _finish(client, monkeypatch)
    assert client.get("/api/progress").json() == {"data": {}}
    data = {"sqlstepper.progress": '{"v":2,"done":["a/learn"]}', "secret.other": "x"}
    assert client.put("/api/progress", json={"data": data}).json() == {"saved": True}
    assert client.get("/api/progress").json() == {
        "data": {"sqlstepper.progress": '{"v":2,"done":["a/learn"]}'}
    }
    big = {"sqlstepper.days": "x" * (auth.PROGRESS_BYTES + 1)}
    assert client.put("/api/progress", json={"data": big}).status_code == 413
