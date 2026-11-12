"""The query's meaning, purpose, solution text and model facts in English (spec 057)."""

import re

import pytest

from sqlstepper import llm
from sqlstepper.i18n import speaking
from sqlstepper.meaning import query_meaning
from sqlstepper.narrative import narrate
from sqlstepper.solution_text import explain

VIETNAMESE = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùý]")
SCHEMA = {
    "customers": {"customer_id": "INT", "name": "VARCHAR", "city": "VARCHAR"},
    "orders": {"order_id": "INT", "customer_id": "INT", "amount": "INT", "status": "VARCHAR"},
}
QUERIES = [
    "SELECT c.name, COUNT(*) AS n, SUM(o.amount) AS revenue FROM customers c "
    "JOIN orders o ON o.customer_id = c.customer_id WHERE o.status IN ('paid', 'shipped') "
    "AND c.city LIKE 'Ha%' GROUP BY c.name HAVING COUNT(*) >= 2 ORDER BY revenue DESC LIMIT 5",
    "SELECT name, RANK() OVER (PARTITION BY city ORDER BY name) AS r, "
    "LAG(name) OVER (ORDER BY customer_id) AS prev FROM customers",
    "WITH big AS (SELECT * FROM orders WHERE amount >= 75) SELECT customer_id, COUNT(*) AS n "
    "FROM big GROUP BY customer_id",
    "SELECT city FROM customers WHERE city = 'A' UNION SELECT city FROM customers WHERE city = 'B'",
    "SELECT name FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o "
    "WHERE o.customer_id = c.customer_id) ORDER BY name",
]


def texts(sql: str) -> list[str]:
    meaning = query_meaning(sql, strict=True, schema=SCHEMA) or {}
    found = [meaning.get("summary") or "", *(p["text"] for p in meaning.get("parts", []))]
    found.append((narrate(sql, SCHEMA, strict=True) or {}).get("purpose") or "")
    solution = explain(sql) or {"steps": []}
    found += [step["text"] for step in solution["steps"]]
    found.append(llm.key_facts(sql))
    return found


@pytest.mark.parametrize("sql", QUERIES)
def test_no_vietnamese_is_left_when_english_is_spoken(sql):
    with speaking("en"):
        for text in texts(sql):
            assert not VIETNAMESE.search(text), text


def test_the_english_reads_as_english():
    with speaking("en"):
        summary = query_meaning(QUERIES[0], strict=True, schema=SCHEMA)["summary"]
        purpose = narrate(QUERIES[0], SCHEMA, strict=True)["purpose"]
        steps = {s["clause"]: s["text"] for s in explain(QUERIES[0])["steps"]}
    assert summary.startswith("One row per `c.name`, showing `c.name`, the number of rows")
    assert "`o.status` is in 'paid', 'shipped'" in summary
    assert "`c.city` starts with 'Ha'" in summary
    assert summary.endswith("Keeps the first 5 rows.")
    assert purpose.startswith("Find the rows of `customers` with at least 2 rows of `orders`")
    assert steps["GROUP BY"] == "Groups the rows that share `c.name`."
    assert steps["LIMIT"] == "Takes only `5` rows."


def test_the_vietnamese_halves_stay():
    with speaking("vi"):
        summary = query_meaning(QUERIES[0], strict=True, schema=SCHEMA)["summary"]
    assert summary.startswith("Một dòng cho mỗi `c.name`")
