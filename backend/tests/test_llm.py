"""The query's purpose from a hosted model (specs 034-038); the model is faked."""

import io
import json
import urllib.error

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import llm
from sqlstepper.engine import Engine

from .conftest import ORDERS, signed_in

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
    return signed_in(TestClient(app_module.app))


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


def test_without_a_key_there_is_no_model(monkeypatch):
    monkeypatch.delenv("SQLSTEPPER_LLM_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert llm.status() == {"available": False, "model": llm.MODEL, "reason": "no API key set"}
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    assert llm.status() == {"available": True, "model": llm.MODEL}


class _Answer:
    def __init__(self, body: dict) -> None:
        self.body = json.dumps(body).encode()

    def read(self, *args) -> bytes:
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        return None


def test_the_request_is_an_openai_compatible_chat_completion(monkeypatch):
    sent = {}

    def fake_urlopen(request, timeout):
        sent["url"] = request.full_url
        sent["auth"] = request.get_header("Authorization")
        sent["body"] = json.loads(request.data)
        return _Answer({"choices": [{"message": {"content": "List the orders."}}]})

    monkeypatch.setenv("SQLSTEPPER_LLM_KEY", "secret")
    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    assert llm._generate("Say it.") == "List the orders."
    assert sent["url"] == f"{llm.URL}/chat/completions"
    assert sent["auth"] == "Bearer secret"
    assert sent["body"] == {
        "model": llm.MODEL,
        "messages": [{"role": "user", "content": "Say it."}],
        "reasoning_effort": "low",
    }


def test_a_used_up_free_quota_says_so_and_is_not_kept(client, monkeypatch):
    def quota(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 429, "Too Many Requests", None, None)

    monkeypatch.setenv("SQLSTEPPER_LLM_KEY", "secret")
    monkeypatch.setattr(llm.urllib.request, "urlopen", quota)
    answer = client.post("/api/meaning/natural", json={"sql": "SELECT 1"}).json()
    assert answer["text"] is None
    assert "free quota is used up" in answer["reason"]
    # Asked again on the next run, when the quota may be back.
    assert llm._cache == {}


def test_a_busy_model_hands_over_to_the_next(client, monkeypatch):
    asked = []

    def busy_then_fine(request, timeout):
        model = json.loads(request.data)["model"]
        asked.append(model)
        if model == llm.MODELS[0]:
            raise urllib.error.HTTPError(
                request.full_url,
                503,
                "Unavailable",
                None,
                io.BytesIO(b'{"error": {"message": "The model is overloaded."}}'),
            )
        return _Answer({"choices": [{"message": {"content": "List the 'x' rows."}}]})

    monkeypatch.setenv("SQLSTEPPER_LLM_KEY", "secret")
    monkeypatch.setattr(llm, "MODELS", ["first-model", "second-model"])
    monkeypatch.setattr(llm.urllib.request, "urlopen", busy_then_fine)
    sql = "SELECT a FROM t WHERE b = 'x'"
    answer = client.post("/api/meaning/natural", json={"sql": sql}).json()
    assert asked == ["first-model", "second-model"]
    assert answer == {"text": "List the 'x' rows.", "model": "second-model"}


def test_every_model_busy_names_the_reason(monkeypatch):
    def busy(request, timeout):
        raise urllib.error.HTTPError(
            request.full_url,
            503,
            "Unavailable",
            None,
            io.BytesIO(b'{"error": {"message": "The model is overloaded."}}'),
        )

    monkeypatch.setenv("SQLSTEPPER_LLM_KEY", "secret")
    monkeypatch.setattr(llm, "MODELS", ["only-model"])
    monkeypatch.setattr(llm.urllib.request, "urlopen", busy)
    with pytest.raises(ConnectionError, match="only-model: The model is overloaded."):
        llm._generate("Say it.")
