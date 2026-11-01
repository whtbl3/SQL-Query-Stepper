"""The purpose in natural words from a local model (spec 034); the model is faked."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import llm
from sqlstepper.engine import Engine

from .conftest import ORDERS

FACTS = (
    "Find the customers who have at least 2 big orders (orders whose `amount` is at least "
    "75), and sort by customer name; `o.status` is 'paid'."
)


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("Customers with at least 2 paid orders of 75 or more, by name.", None),
        ("", "the model wrote nothing"),
        ("Customers with 2 paid orders, by name.", "it left out 75"),
        ("Customers with at least 2 orders of 75 or more.", "it left out 'paid'"),
        ("Customers with 2 paid orders of 75, top 10.", "it added 10, which is not in the query"),
        ("SELECT name FROM customers", "the model wrote SQL"),
    ],
)
def test_a_rewrite_must_keep_every_value_and_add_none(text, problem):
    assert llm.check(text, FACTS, "SELECT …") == problem


def test_digits_in_column_names_are_not_values():
    facts = "List the orders whose `o1.amount` is more than 5."
    assert llm.check("Orders above 5.", facts, "") is None


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    monkeypatch.setattr(llm, "_cache", {})
    return TestClient(app_module.app)


def test_the_endpoint_rewrites_and_keeps_the_answer(client, monkeypatch):
    calls = []

    def fake(prompt: str) -> str:
        calls.append(prompt)
        return "The orders, one row each."

    monkeypatch.setattr(llm, "_generate", fake)
    client.post("/api/tables", json={"default_name": "orders", "markdown": ORDERS})
    sql = "SELECT order_id FROM orders WHERE status = 'Completed'"
    first = client.post("/api/meaning/natural", json={"sql": sql}).json()
    assert first == {
        "text": None,
        "model": llm.MODEL,
        "reason": "not used: it left out 'Completed'",
    }
    # The same query does not ask the model again.
    client.post("/api/meaning/natural", json={"sql": sql})
    assert len(calls) == 1
    assert "status` is 'Completed'" in calls[0]


def test_without_a_model_nothing_breaks(client, monkeypatch):
    def down(prompt: str) -> str:
        raise ConnectionError("no local model")

    monkeypatch.setattr(llm, "_generate", down)
    client.post("/api/tables", json={"default_name": "orders", "markdown": ORDERS})
    answer = client.post("/api/meaning/natural", json={"sql": "SELECT * FROM orders"}).json()
    assert answer["text"] is None
    assert "did not answer" in answer["reason"]


def test_vietnamese_is_asked_in_vietnamese_and_kept_apart(client, monkeypatch):
    prompts = []

    def fake(prompt: str) -> str:
        prompts.append(prompt)
        return "Dựa trên dữ kiện, các đơn hàng, mỗi đơn một dòng."

    monkeypatch.setattr(llm, "_generate", fake)
    client.post("/api/tables", json={"default_name": "orders", "markdown": ORDERS})
    sql = "SELECT order_id FROM orders"
    vi = client.post("/api/meaning/natural", json={"sql": sql, "language": "vi"}).json()
    # The opening the model adds anyway is cut.
    assert vi["text"] == "Các đơn hàng, mỗi đơn một dòng."
    assert "tiếng Việt" in prompts[0]
    client.post("/api/meaning/natural", json={"sql": sql, "language": "en"})
    assert len(prompts) == 2 and "plain English" in prompts[1]
