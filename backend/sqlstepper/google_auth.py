"""Sign in with Google (spec 059): OpenID Connect's authorization-code flow, with PKCE.

Set up by three environment values: `CHALKLINE_GOOGLE_CLIENT_ID`,
`CHALKLINE_GOOGLE_CLIENT_SECRET` and `CHALKLINE_PUBLIC_URL` (the address learners open, such
as https://chalklinedata.vercel.app; Google returns to `<it>/api/auth/google/callback`).
Without them the routes say Google is not set up, and the sign-in screen shows the shared
account only.

The ID token comes straight from Google's token endpoint over TLS, in exchange for the
code and the client secret, so its claims are checked (issuer, audience, expiry) without
checking its signature, as OpenID Connect Core 3.1.3.7 allows.
"""

import base64
import hashlib
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, RedirectResponse

from sqlstepper import auth

router = APIRouter()

AUTHORIZE = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"
ISSUERS = ("https://accounts.google.com", "accounts.google.com")
# The state, the PKCE verifier and where to return, for the 10 minutes a sign-in may take.
FLOW_COOKIE = "chalkline_google_flow"
FLOW_SECONDS = 600
CALLBACK = "/api/auth/google/callback"


def _config() -> tuple[str, str, str] | None:
    client = os.environ.get("CHALKLINE_GOOGLE_CLIENT_ID", "").strip()
    secret = os.environ.get("CHALKLINE_GOOGLE_CLIENT_SECRET", "").strip()
    public = os.environ.get("CHALKLINE_PUBLIC_URL", "").strip().rstrip("/")
    return (client, secret, public) if client and secret and public else None


def enabled() -> bool:
    return _config() is not None


def _secure(public: str) -> bool:
    return public.startswith("https://")


def safe_next(value: str | None) -> str:
    """A path on this site to return to; anything else (another site, a scheme) is "/"."""
    if not value or not value.startswith("/") or value.startswith("//") or "\\" in value:
        return "/"
    if any(ord(c) < 32 for c in value):
        return "/"
    return value


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _claims(id_token: str) -> dict:
    payload = id_token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))


def _exchange(code: str, verifier: str, client: str, secret: str, redirect: str) -> dict:
    """Google's token answer for the code. Raises on any failure."""
    body = urllib.parse.urlencode(
        {
            "code": code,
            "client_id": client,
            "client_secret": secret,
            "redirect_uri": redirect,
            "grant_type": "authorization_code",
            "code_verifier": verifier,
        }
    ).encode()
    request = urllib.request.Request(
        TOKEN, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    with urllib.request.urlopen(request, timeout=10) as response:  # noqa: S310 (fixed https URL)
        return json.loads(response.read())


def _failed(public: str) -> RedirectResponse:
    response = RedirectResponse(f"{public}/?signin=failed", status_code=303)
    response.delete_cookie(FLOW_COOKIE, path=CALLBACK)
    return response


@router.get("/api/auth/providers")
def providers():
    return {"password": False, "google": enabled()}


@router.get("/api/auth/google/start")
def start(next: str | None = None):
    config = _config()
    if config is None:
        return JSONResponse(
            {"error": "Google sign-in is not set up", "kind": "auth"}, status_code=404
        )
    client, _, public = config
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    query = urllib.parse.urlencode(
        {
            "client_id": client,
            "redirect_uri": public + CALLBACK,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "code_challenge": _b64url(hashlib.sha256(verifier.encode()).digest()),
            "code_challenge_method": "S256",
            "prompt": "select_account",
        }
    )
    response = RedirectResponse(f"{AUTHORIZE}?{query}", status_code=303)
    flow = _b64url(json.dumps([state, verifier, safe_next(next)]).encode())
    response.set_cookie(
        FLOW_COOKIE,
        flow,
        max_age=FLOW_SECONDS,
        httponly=True,
        samesite="lax",
        secure=_secure(public),
        path=CALLBACK,
    )
    return response


@router.get(CALLBACK)
def callback(request: Request, code: str | None = None, state: str | None = None):
    config = _config()
    if config is None:
        return JSONResponse(
            {"error": "Google sign-in is not set up", "kind": "auth"}, status_code=404
        )
    client, secret, public = config
    try:
        raw = request.cookies.get(FLOW_COOKIE, "")
        expected, verifier, back = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
    except (ValueError, TypeError):
        return _failed(public)
    if not code or not state or not secrets.compare_digest(state, str(expected)):
        return _failed(public)
    try:
        answer = _exchange(code, str(verifier), client, secret, public + CALLBACK)
        claims = _claims(answer["id_token"])
    except (urllib.error.URLError, ValueError, KeyError, IndexError, TimeoutError, OSError):
        return _failed(public)
    audience = claims.get("aud")
    audiences = audience if isinstance(audience, list) else [audience]
    if (
        claims.get("iss") not in ISSUERS
        or client not in audiences
        or not isinstance(claims.get("exp"), int | float)
        or claims["exp"] < time.time()
        or not claims.get("sub")
    ):
        return _failed(public)
    email = claims.get("email") if claims.get("email_verified") else None
    name = str(claims.get("name") or email or "Learner")[:80]
    user_id = auth.google_user(str(claims["sub"]), email, name)
    response = RedirectResponse(public + safe_next(str(back)), status_code=303)
    response.delete_cookie(FLOW_COOKIE, path=CALLBACK)
    response.set_cookie(
        auth.COOKIE,
        auth.open_session(name, user_id),
        max_age=auth.SESSION_SECONDS,
        httponly=True,
        samesite="lax",
        secure=_secure(public),
        path="/",
    )
    response.set_cookie(
        auth.HINT,
        urllib.parse.quote(name),
        max_age=auth.SESSION_SECONDS,
        samesite="lax",
        secure=_secure(public),
        path="/",
    )
    return response
