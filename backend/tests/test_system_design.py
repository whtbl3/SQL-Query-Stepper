"""System Design (spec 067): no answer reaches the browser before a submit; grading is on the
server; every submit returns the explanation; a first right answer earns once; the content
check refuses an item with a missing field."""

import asyncio
import copy
import importlib.util
from pathlib import Path

import httpx
import pytest

from sqlstepper import auth, system_design
from sqlstepper.app import app

ROOT = Path(__file__).resolve().parents[2]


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


def learner(sub="sub-binh"):
    user = auth.google_user(sub, f"{sub}@example.com", "Binh")
    return {auth.COOKIE: auth.open_session("Binh", user)}


def first(kind):
    return next(i for i in system_design.catalog()["items"] if i["kind"] == kind)


def right(item):
    key = system_design.answers()[item["id"]]
    return {
        "single": {"choice": key.get("correct")},
        "multi": {"choice": key.get("correct")},
        "ordering": {"order": key.get("solution")},
        "matching": {"pairs": key.get("solution")},
        "case": {"answers": [step["correct"] for step in key.get("steps", [])]},
    }[item["kind"]]


def builder():
    spec = importlib.util.spec_from_file_location("build_system", ROOT / "scripts/build_system.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_catalog_carries_no_answers():
    body = call("GET", "/api/system").json()
    assert body["items"] and body["nodes"] and body["solved"] == []
    allowed = {"id", "kind", "node", "level", "skill", "minutes", "title", "prompt", "hints"}
    allowed |= {"options", "steps", "left", "right", "requirements"}
    for item in body["items"]:
        assert set(item) <= allowed, set(item) - allowed
        assert item["prompt"]["vi"]
        # A case's rubric (criterion, points) and its answers stay on the server.
        for step in item.get("steps", []) if item["kind"] == "case" else []:
            assert set(step) == {"kind", "prompt", "options"}


def test_tags_and_objectives_arrive_only_with_the_verdict():
    # A tag such as "pattern:merger" would name the expected answer of a mixed question.
    body = call("GET", "/api/system").json()
    assert all("tags" not in i and "objective" not in i for i in body["items"])
    item = first("single")
    verdict = call("POST", f"/api/system/{item['id']}/check", json=right(item)).json()
    assert verdict["answer"]["tags"] and verdict["answer"]["objective"]["vi"]


def test_ordering_and_matching_are_never_shown_in_the_answers_order():
    for kind in ("ordering", "matching"):
        item = first(kind)
        solution = system_design.answers()[item["id"]]["solution"]
        assert solution != list(range(len(solution)))


@pytest.mark.parametrize("kind", ["single", "multi", "ordering", "matching", "case"])
def test_a_right_answer_is_right_and_earns_once(kind):
    item = first(kind)
    cookies = learner()
    body = call("POST", f"/api/system/{item['id']}/check", cookies=cookies, json=right(item)).json()
    assert body["correct"] is True and body["score"] == 1
    assert body["earned"] == {"xp": system_design.XP[item["level"]], "chalk": 1}
    assert body["answer"]["explain"]["vi"] and body["answer"]["tradeoff"]["vi"]
    again = call("POST", f"/api/system/{item['id']}/check", cookies=cookies, json=right(item))
    assert again.json()["earned"] is False
    solved = call("GET", "/api/system", cookies=cookies).json()["solved"]
    assert solved == [item["id"]]


def test_a_wrong_answer_still_explains_every_option():
    item = first("single")
    key = system_design.answers()[item["id"]]
    wrong = next(i for i in range(len(item["options"])) if i not in key["correct"])
    body = call("POST", f"/api/system/{item['id']}/check", json={"choice": [wrong]}).json()
    assert body["correct"] is False and body["score"] == 0 and body["earned"] is False
    assert len(body["answer"]["why"]) == len(item["options"])


def test_multi_gives_partial_credit_and_wrong_picks_take_it_away():
    item = first("multi")
    right_ones = system_design.answers()[item["id"]]["correct"]
    wrong = next(i for i in range(len(item["options"])) if i not in right_ones)
    half = call("POST", f"/api/system/{item['id']}/check", json={"choice": right_ones[:1]}).json()
    assert half["correct"] is False and half["score"] == round(1 / len(right_ones), 3)
    cancelled = call(
        "POST", f"/api/system/{item['id']}/check", json={"choice": [right_ones[0], wrong]}
    ).json()
    assert cancelled["score"] == 0


def test_ordering_accepts_any_order_that_keeps_the_must_pairs():
    item = first("ordering")
    key = system_design.answers()[item["id"]]
    must = key["must"]
    order = list(key["solution"])
    # Swap the first two written steps when no must-pair ties them: still right.
    a, b = order[0], order[1]
    if [a, b] not in must:
        swapped = [b, a, *order[2:]]
        body = call("POST", f"/api/system/{item['id']}/check", json={"order": swapped}).json()
        assert body["correct"] is True
    backwards = list(reversed(order))
    body = call("POST", f"/api/system/{item['id']}/check", json={"order": backwards}).json()
    assert body["correct"] is False and body["broken"]


@pytest.mark.parametrize(
    "payload",
    [{"choice": []}, {"choice": [99]}, {"order": [0, 0, 1]}, {"pairs": [1]}],
)
def test_malformed_answers_are_refused(payload):
    kind = "single" if "choice" in payload else "ordering" if "order" in payload else "matching"
    item = first(kind)
    assert call("POST", f"/api/system/{item['id']}/check", json=payload).status_code == 422


def test_unknown_ids_are_404():
    assert call("POST", "/api/system/sys-nope/check", json={"choice": [0]}).status_code == 404
    assert call("POST", "/api/system/sys-Bad_ID/check", json={"choice": [0]}).status_code == 404


def test_the_content_check_refuses_missing_fields():
    build = builder()
    nodes, questions = build.load()
    assert build.problems(nodes, questions) == []
    broken = copy.deepcopy(questions)
    single = next(q for q in broken if q["kind"] == "single")
    del single["tradeoff"]
    single["options"][0].pop("why")
    case = next(q for q in broken if q["kind"] == "case")
    case["steps"][0]["points"] += 5
    found = build.problems(nodes, broken)
    assert any("missing tradeoff" in p for p in found)
    assert any("option 0 needs text and why" in p for p in found)
    assert any("add up to 100" in p for p in found)


def test_a_case_scores_by_its_rubric_and_passes_at_80():
    item = first("case")
    key = system_design.answers()[item["id"]]
    answers = [step["correct"] for step in key["steps"]]
    # Miss the cheapest step: still a pass when the rest reach 80 points.
    cheapest = min(range(len(key["steps"])), key=lambda i: key["steps"][i]["points"])
    wrong = next(
        i
        for i in range(len(item["steps"][cheapest]["options"]))
        if i not in key["steps"][cheapest]["correct"]
    )
    answers[cheapest] = [wrong]
    body = call("POST", f"/api/system/{item['id']}/check", json={"answers": answers}).json()
    lost = key["steps"][cheapest]["points"]
    assert body["points"][cheapest] == 0
    assert body["score"] == round((100 - lost) / 100, 3)
    assert body["correct"] is (100 - lost >= 80)
    assert [s["criterion"]["vi"] for s in body["answer"]["steps"]]
    short = call("POST", f"/api/system/{item['id']}/check", json={"answers": answers[:-1]})
    assert short.status_code == 422


def test_every_pattern_sits_in_its_group():
    nodes = {n["id"]: n for n in system_design.catalog()["nodes"]}
    for node in nodes.values():
        if node["kind"] == "pattern":
            group = nodes[node["group"]]
            listed = [i for sub in group["subgroups"] for i in sub["items"]]
            assert node["id"].split("/")[-1] in listed


def test_the_built_files_match_the_content():
    build = builder()
    catalog, answers = build.build(*build.load())
    assert catalog == system_design.catalog()
    assert answers == system_design.answers()
