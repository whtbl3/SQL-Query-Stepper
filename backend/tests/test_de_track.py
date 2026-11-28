"""The Data Engineer track's questions (spec 066): no answer reaches the browser before it
is earned; checking happens on the server; a first right answer earns once."""

import asyncio

import httpx
import pytest

from sqlstepper import auth, de_track, rewards
from sqlstepper.app import app


@pytest.fixture(autouse=True)
def fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("CHALKLINE_ACCOUNTS_DB", str(tmp_path / "accounts.sqlite3"))
    monkeypatch.delenv("CHALKLINE_OWNER_EMAILS", raising=False)


def call(method, path, cookies=None, **kwargs):
    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test", cookies=cookies or {}
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(go())


def learner(sub="sub-an"):
    user = auth.google_user(sub, f"{sub}@example.com", "An")
    return {auth.COOKIE: auth.open_session("An", user)}


def first(kind):
    return next(i for i in de_track.catalog()["items"] if i["kind"] == kind)


def right(item):
    key = de_track.answers()[item["id"]]
    return {
        "mcq": {"choice": key.get("correct")},
        "matching": {"pairs": key.get("pairs")},
        "ordering": {"order": key.get("order")},
    }[item["kind"]]


def test_the_catalog_carries_no_answers_and_every_level():
    body = call("GET", "/api/de-track").json()
    assert len(body["items"]) >= 65 and body["solved"] == []
    assert {i["level"] for i in body["items"]} == {"Junior", "Middle", "Senior"}
    allowed = {"id", "kind", "level", "topic", "title", "prompt", "options", "multiple"}
    allowed |= {"left", "right", "steps", "function", "starter", "examples", "hints"}
    for item in body["items"]:
        assert set(item) <= allowed, set(item) - allowed
    for item in body["items"]:
        assert item["title"]["vi"] and item["title"]["en"]


def test_matching_and_ordering_are_never_shown_in_the_answers_order():
    for item in de_track.catalog()["items"]:
        key = de_track.answers()[item["id"]]
        if item["kind"] == "matching":
            assert key["pairs"] != list(range(len(item["left"])))
        if item["kind"] == "ordering":
            assert key["order"] != list(range(len(item["steps"])))


@pytest.mark.parametrize("kind", ["mcq", "matching", "ordering"])
def test_a_right_answer_earns_once_and_explains(kind):
    item = first(kind)
    cookies = learner()
    url = f"/api/de-track/{item['id']}/check"
    got = call("POST", url, cookies=cookies, json=right(item)).json()
    assert got["correct"] is True and got["explain"]["vi"]
    assert got["earned"] == {"xp": de_track.XP[item["level"]], "chalk": 1}
    again = call("POST", url, cookies=cookies, json=right(item)).json()
    assert again["earned"] is False
    assert call("GET", "/api/de-track", cookies=cookies).json()["solved"] == [item["id"]]
    # Solved: its answer is open without chalk.
    assert call("GET", f"/api/de-track/{item['id']}/answer", cookies=cookies).status_code == 200


def test_a_wrong_order_says_how_many_are_placed_but_not_which():
    item = first("ordering")
    key = de_track.answers()[item["id"]]["order"]
    wrong = key[1:] + key[:1]
    got = call("POST", f"/api/de-track/{item['id']}/check", json={"order": wrong}).json()
    assert got["correct"] is False and got["total"] == len(key)
    assert set(got) == {"correct", "placed", "total"}


def test_bad_answers_are_refused():
    item = first("ordering")
    url = f"/api/de-track/{item['id']}/check"
    assert call("POST", url, json={"order": [0, 0, 1, 2]}).status_code == 422
    assert call("POST", url, json={"order": [True, 1, 2, 3]}).status_code == 422
    mcq = first("mcq")
    assert call("POST", f"/api/de-track/{mcq['id']}/check", json={"choice": [9]}).status_code == 422
    assert call("POST", "/api/de-track/de-nope/check", json={"choice": [0]}).status_code == 404


def test_the_answer_costs_two_chalk_without_solving():
    item = first("mcq")
    cookies = learner("sub-binh")
    assert call("GET", f"/api/de-track/{item['id']}/answer", cookies=cookies).status_code == 402
    call("GET", "/api/rewards", cookies=cookies)  # the welcome chalk
    body = {"item": item["id"], "what": "solution"}
    paid = call("POST", "/api/rewards/unlock", cookies=cookies, json=body).json()
    assert paid["balance"] == rewards.WELCOME - rewards.QUESTION_PRICE
    opened = call("GET", f"/api/de-track/{item['id']}/answer", cookies=cookies).json()
    assert opened["correct"] == de_track.answers()[item["id"]]["correct"]


@pytest.fixture
def sandbox(monkeypatch):
    import sys

    from sqlstepper import python_runner

    if not python_runner.shutil.which("bwrap"):
        monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "rlimit")
    if sys.version_info[:2] == (3, 12):
        monkeypatch.setenv("CHALKLINE_PYTHON_BIN", sys.executable)
    python_runner.interpreter.cache_clear()


def a_stream():
    return next(i for i in de_track.catalog()["items"] if i["kind"] == "streaming")


def test_streaming_items_show_three_cases_and_no_answer():
    for item in de_track.catalog()["items"]:
        if item["kind"] != "streaming":
            continue
        assert len(item["examples"]) == 3
        assert item["starter"].startswith(item["function"]["signature"])
        assert "return []" in item["starter"]
        key = de_track.answers()[item["id"]]
        assert len(key["cases"]) > 3 and "def " in key["reference"]


def test_the_reference_is_accepted_and_earns_once(sandbox):
    item = a_stream()
    code = de_track.answers()[item["id"]]["reference"]
    cookies = learner("sub-cuong")
    url = f"/api/de-track/{item['id']}/grade"
    first = call("POST", url, cookies=cookies, json={"code": code}).json()
    assert first["verdict"] == "Accepted", first
    xp, chalk = de_track.STREAM_REWARD[item["level"]]
    assert first["earned"] == {"xp": xp, "chalk": chalk}
    assert call("POST", url, cookies=cookies, json={"code": code}).json()["earned"] is False


def test_a_wrong_function_fails_and_hidden_cases_keep_their_data(sandbox):
    item = a_stream()
    name = item["function"]["name"]
    params = ", ".join(item["function"]["params"])
    # Right on the shown cases only (it returns their expected outputs by position).
    shown = [de_track.answers()[item["id"]]["cases"][i]["expected"] for i in range(3)]
    stdins = [de_track.answers()[item["id"]]["cases"][i]["stdin"].strip() for i in range(3)]
    code = (
        f"import json\ndef {name}({params}):\n"
        f"    key = json.dumps([{params}])\n"
        f"    table = dict(zip({stdins!r}, {shown!r}))\n"
        "    return json.loads(table[key]) if key in table else []\n"
    )
    run = call("POST", f"/api/de-track/{item['id']}/run", json={"code": code}).json()
    assert run["passed"] == 3, run
    graded = call("POST", f"/api/de-track/{item['id']}/grade", json={"code": code}).json()
    assert graded["status"] == "incorrect" and "earned" not in graded
    hidden = [c for c in graded["cases"] if not c["shown"]]
    assert hidden and all(set(c) <= {"case", "shown", "passed", "error"} for c in hidden)


def test_a_streaming_answer_costs_five_chalk():
    item = a_stream()
    assert rewards.price(item["id"], "solution") == 5
    assert rewards.price(first("mcq")["id"], "solution") == rewards.QUESTION_PRICE
    cookies = learner("sub-dung")
    url = f"/api/de-track/{item['id']}/answer"
    assert call("GET", url, cookies=cookies).status_code == 402
    call("GET", "/api/rewards", cookies=cookies)
    body = {"item": item["id"], "what": "solution"}
    assert call("POST", "/api/rewards/unlock", cookies=cookies, json=body).status_code == 200
    opened = call("GET", url, cookies=cookies).json()
    assert "def " in opened["code"] and opened["explanation"]["vi"]


def test_every_streaming_reference_is_accepted_by_the_server_path(sandbox):
    streams = [i for i in de_track.catalog()["items"] if i["kind"] == "streaming"]
    assert len(streams) == 35
    for item in streams:
        code = de_track.answers()[item["id"]]["reference"]
        result = de_track.run_stream(item["id"], code, submit=True)
        assert result["verdict"] == "Accepted", (item["id"], result["message"])
