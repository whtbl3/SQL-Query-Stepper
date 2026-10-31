"""The meaning as a purpose and a short story of steps (spec 030)."""

import json
from pathlib import Path

import pytest

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.markdown import parse_markdown_table
from sqlstepper.meaning import schema_of
from sqlstepper.narrative import narrate, plural, singular
from sqlstepper.steps import build_steps

CORPUS = sorted((Path(__file__).parent / "corpus").glob("*.sql"))
SAMPLES = json.loads((Path(__file__).parents[2] / "frontend" / "src" / "samples.json").read_text())
EXAMPLES = {e["title"]: e["sql"] for e in SAMPLES["examples"]}


@pytest.fixture
def shop() -> Engine:
    engine = Engine()
    engine.load_tables(
        [ParsedTable(t["name"], *parse_markdown_table(t["markdown"])) for t in SAMPLES["tables"]]
    )
    return engine


def told(engine: Engine, sql: str) -> dict:
    steps = build_steps(engine, sql)
    result = narrate(sql, steps, schema_of(engine), strict=True)
    assert result is not None
    return result


def test_the_cte_example_reads_like_a_person_would_say_it(shop):
    result = told(shop, EXAMPLES["CTE"])
    assert result["purpose"] == (
        "Find the customers who have at least 2 big orders (orders whose `amount` is at "
        "least 75), count their big orders (named `big`) for each customer, and sort by "
        "customer name."
    )
    assert [s["text"] for s in result["steps"]] == [
        "First, take the big orders (`big_orders`) from `orders`: those whose `amount` is "
        "at least 75.",
        "Then, match each customer (`customers`) with their big orders, on `customer_id`.",
        "Next, group by customer name (`c.name`) and count each customer's big orders "
        "(named `big`).",
        "Then, keep only the customers with at least 2 of them.",
        "Finally, sort the result by customer name.",
    ]


def test_per_key_groups(shop):
    result = told(shop, EXAMPLES["GROUP BY + HAVING"])
    assert result["purpose"] == (
        "For each city, work out the number of orders (named `orders`) and the total "
        "`o.amount` (named `total`) of its orders, counting only rows whose `o.status` is "
        "'paid', keep only the cities where the total `o.amount` is more than 100, and sort "
        "by total, highest first."
    )
    texts = [s["text"] for s in result["steps"]]
    assert "Then, keep only the cities where the total `o.amount` is more than 100." in texts


@pytest.mark.parametrize(
    ("sql", "purpose"),
    [
        (
            "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 3",
            "List the top 3 employees by salary, highest first, showing `name` and `salary`.",
        ),
        (
            "SELECT COUNT(*) AS n FROM orders WHERE status = 'paid'",
            "Work out the number of orders (named `n`) over all orders whose `status` is 'paid'.",
        ),
        (
            "SELECT c.name FROM customers c WHERE NOT EXISTS "
            "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)",
            "List the customers that have no orders, showing `c.name`.",
        ),
        (
            "SELECT name FROM customers UNION SELECT name FROM employees",
            "List the `name` of the customers together with the `name` of the employees, "
            "each once.",
        ),
        (
            "SELECT status, COUNT(*) AS n FROM orders GROUP BY status HAVING COUNT(*) > 1",
            "For each order status, work out the number of orders (named `n`), and keep only "
            "the order statuses with more than 1 orders.",
        ),
    ],
)
def test_purposes_of_recognised_shapes(shop, sql, purpose):
    assert told(shop, sql)["purpose"] == purpose


def test_no_purpose_for_shapes_it_does_not_know(shop):
    # A recursive CTE: the panel shows the plain summary instead.
    assert told(shop, EXAMPLES["Recursive CTE"])["purpose"] is None


def test_each_sentence_lists_the_steps_it_tells(shop):
    sql = EXAMPLES["CTE"]
    steps = build_steps(shop, sql)
    result = narrate(sql, steps, schema_of(shop), strict=True)
    kinds = [[steps[i].kind for i in s["steps"]] for s in result["steps"]]
    assert kinds == [
        ["from", "where", "select"],
        ["from", "join"],
        ["group", "select"],
        ["having"],
        ["order"],
    ]


def test_nouns():
    assert [plural(w) for w in ("order", "status", "city", "orders")] == [
        "orders",
        "statuses",
        "cities",
        "orders",
    ]
    assert [singular(w) for w in ("customers", "cities", "boxes", "address")] == [
        "customer",
        "city",
        "box",
        "address",
    ]


@pytest.mark.parametrize("path", CORPUS, ids=[p.stem for p in CORPUS])
def test_every_corpus_query_tells_every_step_once(path, engine):
    sql = path.read_text()
    steps = build_steps(engine, sql)
    result = narrate(sql, steps, schema_of(engine), strict=True)
    told_steps = sorted(i for s in result["steps"] for i in s["steps"])
    assert told_steps == list(range(len(steps)))
