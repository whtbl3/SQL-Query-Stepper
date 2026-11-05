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
        "Tìm các dòng của `customers` có ít nhất 2 dòng của `big_orders` (`orders` có "
        "`amount` lớn hơn hoặc bằng 75), đếm `big_orders` (đặt tên `big`) cho mỗi dòng của "
        "`customers`, và sắp xếp theo `name` của `customers`."
    )


def test_per_key_groups(shop):
    result = told(shop, EXAMPLES["GROUP BY + HAVING"])
    assert result["purpose"] == (
        "Với mỗi `city`, đếm `orders` (đặt tên `orders`) và tính tổng `amount` (đặt tên "
        "`total`), chỉ tính những dòng có `o.status` bằng 'paid', chỉ giữ những `city` mà "
        "tổng `o.amount` lớn hơn 100, và sắp xếp theo `total` (lớn nhất trước)."
    )


@pytest.mark.parametrize(
    ("sql", "purpose"),
    [
        (
            "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 3",
            "Liệt kê 3 dòng đầu của `employees` theo `salary` (lớn nhất trước), hiện `name` và "
            "`salary`.",
        ),
        (
            "SELECT COUNT(*) AS n FROM orders WHERE status = 'paid'",
            "Tính số dòng (đặt tên `n`) trên mọi dòng của `orders` có `status` bằng 'paid'.",
        ),
        (
            "SELECT c.name FROM customers c WHERE NOT EXISTS "
            "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)",
            "Liệt kê các dòng của `customers` không có `orders`, hiện `c.name`.",
        ),
        (
            "SELECT name FROM customers UNION SELECT name FROM employees",
            "Liệt kê `name` của `customers` cùng với `name` của `employees`, mỗi dòng một lần.",
        ),
        (
            "SELECT status, COUNT(*) AS n FROM orders GROUP BY status HAVING COUNT(*) > 1",
            "Với mỗi `status` của `orders`, đếm `orders` (đặt tên `n`), và chỉ giữ những "
            "`status` của `orders` có nhiều hơn 1 dòng của `orders`.",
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
        "Với mỗi `segment` (kể cả `segment` không có `customer_id`), đếm `customer_id` (đặt "
        "tên `customers`) và tính tổng `monetary` (đặt tên `revenue`) và tỉ lệ `revenue` của "
        "mỗi `segment` trên tổng chung, theo phần trăm (đặt tên `revenue_pct`), và sắp xếp "
        "theo `sort_key` của `segment`."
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
