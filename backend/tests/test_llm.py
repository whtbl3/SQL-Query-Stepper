"""The query's purpose from a local model (specs 034-036); the model is faked."""

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import llm
from sqlstepper.engine import Engine

from .conftest import ORDERS

SQL = (
    "SELECT c.city, SUM(o.amount) AS total FROM orders o JOIN customers c "
    "ON c.customer_id = o.customer_id WHERE o.status = 'paid' GROUP BY c.city "
    "HAVING SUM(o.amount) > 100 ORDER BY total DESC LIMIT 3"
)


def test_the_values_to_keep_are_those_of_the_conditions_and_limit():
    assert llm.required_values(SQL) == ["paid", "100", "3"]
    case = "SELECT CASE WHEN a = 3 THEN 'x' ELSE 'y' END AS k, 0 AS d FROM t"
    assert llm.required_values(case) == []


def test_key_facts_say_what_a_row_is_and_what_is_kept():
    assert llm.key_facts(SQL).splitlines() == [
        "- result: one row per `c.city`",
        "- result: only rows where `o.status` is 'paid'",
        "- result: only groups where the total `o.amount` is more than 100",
        "- result: Keep the first 3 rows.",
    ]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("Find the top 3 cities whose paid orders total more than 100.", None),
        ("", "the model wrote nothing"),
        ("Find the top 3 cities with the most paid orders.", "it left out 100"),
        ("Find the top 3 cities whose orders total more than 100.", "it left out paid"),
        (
            "Find the top 3 cities whose paid orders total more than 100 in 2024.",
            "it added 2024, which is not in the query",
        ),
        ("SELECT city FROM orders", "the model wrote SQL"),
    ],
)
def test_a_purpose_must_keep_the_conditions_values_and_add_none(text, problem):
    assert llm.check(text, SQL) == problem


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    monkeypatch.setattr(llm, "_cache", {})
    return TestClient(app_module.app)


def test_a_value_left_out_is_asked_for_once_more(client, monkeypatch):
    answers = iter(["Find the completed orders.", "Find the 'Completed' orders."])
    prompts = []

    def fake(prompt: str) -> str:
        prompts.append(prompt)
        return next(answers)

    monkeypatch.setattr(llm, "_generate", fake)
    sql = "SELECT order_id FROM orders WHERE status = 'Completed' LIMIT 2"
    first = client.post("/api/meaning/natural", json={"sql": sql}).json()
    assert first == {"text": None, "model": llm.MODEL, "reason": "not used: it left out 2"}
    assert len(prompts) == 2 and "left out 2" in prompts[1]
    # The same query does not ask the model again.
    client.post("/api/meaning/natural", json={"sql": sql})
    assert len(prompts) == 2


def test_a_passing_purpose_is_used(client, monkeypatch):
    monkeypatch.setattr(llm, "_generate", lambda prompt: "List the 'Completed' orders.")
    sql = "SELECT order_id FROM orders WHERE status = 'Completed'"
    answer = client.post("/api/meaning/natural", json={"sql": sql}).json()
    assert answer == {"text": "List the 'Completed' orders.", "model": llm.MODEL}


def test_vietnamese_is_asked_in_vietnamese_and_kept_apart(client, monkeypatch):
    prompts = []

    def fake(prompt: str) -> str:
        prompts.append(prompt)
        return "Dựa trên dữ kiện, liệt kê các đơn hàng."

    monkeypatch.setattr(llm, "_generate", fake)
    client.post("/api/tables", json={"default_name": "orders", "markdown": ORDERS})
    sql = "SELECT order_id FROM orders"
    vi = client.post("/api/meaning/natural", json={"sql": sql, "language": "vi"}).json()
    # The opening the model adds anyway is cut.
    assert vi["text"] == "Liệt kê các đơn hàng."
    assert "tiếng Việt" in prompts[0]
    client.post("/api/meaning/natural", json={"sql": sql, "language": "en"})
    assert len(prompts) == 2 and "Purpose:" in prompts[1]


def test_without_a_model_nothing_breaks(client, monkeypatch):
    def down(prompt: str) -> str:
        raise ConnectionError("no local model")

    monkeypatch.setattr(llm, "_generate", down)
    answer = client.post("/api/meaning/natural", json={"sql": "SELECT 1"}).json()
    assert answer["text"] is None
    assert "did not answer" in answer["reason"]
