"""What the query is for, said as a person would (spec 030)."""

import json
from pathlib import Path

import pytest

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.markdown import parse_markdown_table
from sqlstepper.meaning import schema_of
from sqlstepper.narrative import narrate, plural, singular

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
    result = narrate(sql, schema_of(engine), strict=True)
    assert result is not None
    return result


def test_the_cte_example_reads_like_a_person_would_say_it(shop):
    result = told(shop, EXAMPLES["CTE"])
    assert result["purpose"] == (
        "Find the customers who have at least 2 big orders (orders whose `amount` is at "
        "least 75), count their big orders (named `big`) for each customer, and sort by "
        "customer name."
    )


def test_per_key_groups(shop):
    result = told(shop, EXAMPLES["GROUP BY + HAVING"])
    assert result["purpose"] == (
        "For each city, count the orders (named `orders`) and work out their total `amount` "
        "(named `total`), counting only rows whose `o.status` is 'paid', keep only the "
        "cities where the total `o.amount` is more than 100, and sort by total, highest "
        "first."
    )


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
            "For each order status, count the orders (named `n`), and keep only the order "
            "statuses with more than 1 orders.",
        ),
    ],
)
def test_purposes_of_recognised_shapes(shop, sql, purpose):
    assert told(shop, sql)["purpose"] == purpose


RFM = """
| customer_id | monetary | r_score | f_score |
|-------------|----------|---------|---------|
| 1           | 500      | 3       | 3       |
| 2           | 120      | 2       | 2       |
| 3           | 40       | 1       | 1       |
"""


def test_per_segment_counts_totals_and_shares(shop):
    """A user's query: segments from a VALUES list, LEFT JOIN, a key kept only to sort
    by, COUNT of an id, COALESCE(SUM), and a share of the overall total."""
    shop.load_tables([ParsedTable("customer_rfm", *parse_markdown_table(RFM))])
    sql = (Path(__file__).parent / "rfm_segments.sql").read_text()
    assert told(shop, sql)["purpose"] == (
        "For each segment (including segments with no customers), count the customers "
        "(named `customers`) and work out their total `monetary` (named `revenue`) and each "
        "segment's share of the overall `revenue` in percent (named `revenue_pct`), and sort "
        "by the segment's sort key."
    )


def test_no_purpose_for_shapes_it_does_not_know(shop):
    # A recursive CTE: the panel shows the plain summary instead.
    assert told(shop, EXAMPLES["Recursive CTE"])["purpose"] is None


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
def test_every_corpus_query_reads_without_errors(path, engine):
    result = narrate(path.read_text(), schema_of(engine), strict=True)
    assert result is not None
