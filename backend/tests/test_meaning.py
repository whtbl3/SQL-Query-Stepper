"""What the query means, in plain words (spec 028)."""

import json
from pathlib import Path

import pytest

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.markdown import parse_markdown_table
from sqlstepper.meaning import add_meanings, query_meaning, schema_of
from sqlstepper.steps import build_steps

CORPUS = sorted((Path(__file__).parent / "corpus").glob("*.sql"))
SAMPLES = json.loads((Path(__file__).parents[2] / "frontend" / "src" / "samples.json").read_text())


@pytest.fixture
def shop() -> Engine:
    """The sample shop of the empty page: customers, orders (with amount), employees…"""
    engine = Engine()
    engine.load_tables(
        [ParsedTable(t["name"], *parse_markdown_table(t["markdown"])) for t in SAMPLES["tables"]]
    )
    return engine


GROUP_QUERY = """
SELECT c.city, COUNT(*) AS orders, SUM(o.amount) AS total
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'paid'
GROUP BY c.city
HAVING SUM(o.amount) > 100
ORDER BY total DESC
"""


def sentences(shop, sql):
    return [(s.kind, s.meaning) for s in build_steps(shop, sql)]


def test_summary_says_what_one_row_is_and_what_is_kept():
    summary = query_meaning(GROUP_QUERY)["summary"]
    assert summary == (
        "One row per `c.city`, showing `c.city`, the number of rows (as `orders`) and the "
        "total `o.amount` (as `total`). Rows come from `orders` (as `o`) paired with "
        "`customers` (as `c`), only where `o.status` is 'paid'. Groups are kept only where "
        "the total `o.amount` is more than 100. Sorted by `total` descending."
    )


def test_each_step_has_its_sentence(shop):
    assert sentences(shop, GROUP_QUERY) == [
        ("from", "Start from the rows of `orders` (as `o`)."),
        (
            "join",
            "Pair each row with the rows of `customers` (as `c`) where `c.customer_id` is "
            "`o.customer_id`; rows without a match are dropped.",
        ),
        ("where", "Keep the rows where `o.status` is 'paid'."),
        (
            "group",
            "Make one group per `c.city`; for each group work out the number of rows and the "
            "total `o.amount`.",
        ),
        ("having", "Keep the groups where the total `o.amount` is more than 100."),
        (
            "select",
            "Show `c.city`, the number of rows (as `orders`) and the total `o.amount` (as "
            "`total`).",
        ),
        ("order", "Sort by `total` descending."),
    ]


@pytest.mark.parametrize(
    ("condition", "words"),
    [
        ("amount BETWEEN 50 AND 200", "`amount` is between 50 and 200"),
        ("status IN ('paid', 'pending')", "`status` is one of 'paid', 'pending'"),
        ("status NOT IN ('paid')", "`status` is not one of 'paid'"),
        ("customer_id IS NULL", "`customer_id` is missing"),
        ("customer_id IS NOT NULL", "`customer_id` is present"),
        ("status LIKE 'pa%'", "`status` starts with 'pa'"),
        ("status LIKE '%id'", "`status` ends with 'id'"),
        ("status ILIKE '%AI%'", "`status` contains 'AI' (ignoring case)"),
        ("status LIKE 'p_id'", "`status` matches the pattern 'p_id'"),
        (
            "amount >= 50 AND (status = 'paid' OR amount < 10)",
            "`amount` is at least 50 and (`status` is 'paid' or `amount` is less than 10)",
        ),
        ("amount + 1 > 2", "`amount + 1` is more than 2"),
    ],
)
def test_conditions_read_in_words(shop, condition, words):
    steps = build_steps(shop, f"SELECT order_id FROM orders WHERE {condition}")
    assert steps[1].meaning == f"Keep the rows where {words}."


def test_joins_say_what_happens_to_rows_without_a_match(shop):
    left = sentences(shop, "SELECT * FROM customers c LEFT JOIN orders o USING (customer_id)")
    assert left[1][1] == (
        "Pair each row with the rows of `orders` (as `o`) where `customer_id` is the same on "
        "both sides; rows without a match are kept, with NULLs for `o`."
    )
    cross = sentences(shop, "SELECT * FROM customers, orders")
    assert cross[1][1] == "Pair every row with every row of `orders` (all combinations)."


def test_subqueries_are_described_not_numbered(shop):
    sql = (
        "SELECT name FROM customers c WHERE NOT EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"
    )
    assert query_meaning(sql)["summary"] == (
        "One row per row of `customers` (as `c`), showing `name`. Only rows where there is "
        "no row in `orders` (as `o`) where `o.customer_id` is `c.customer_id`."
    )
    per_row = next(m for k, m in sentences(shop, sql) if k == "per_row")
    assert per_row.endswith(
        "once for each row: is there a row in `orders` (as `o`) where `o.customer_id` is "
        "`c.customer_id`?"
    )


def test_ctes_get_their_own_sentence():
    meaning = query_meaning(
        "WITH big AS (SELECT * FROM orders WHERE amount >= 75) SELECT COUNT(*) AS n FROM big"
    )
    assert meaning["parts"] == [
        {
            "name": "big",
            "text": "One row per row of `orders`, showing all columns. Only rows where "
            "`amount` is at least 75.",
        }
    ]
    assert meaning["summary"] == (
        "A single row, showing the number of rows (as `n`). Rows come from `big`."
    )


def test_windows_limits_and_set_operations(shop):
    window = sentences(
        shop,
        "SELECT order_id, SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_id) AS run "
        "FROM orders LIMIT 3 OFFSET 1",
    )
    assert window[1][1] == (
        "Work out a running total `amount` for each `customer_id` in order of `order_id`."
    )
    assert window[-1][1] == "Skip the first row, then keep 3."
    union = sentences(
        shop, "SELECT name FROM customers UNION ALL SELECT name FROM employees ORDER BY name"
    )
    assert ("setop", "Combine the rows of both parts, repeats kept.") in union
    assert union[-1] == ("order", "Sort the combined rows by `name`.")


def test_case_values_and_shares_read_in_words(shop):
    meaning = query_meaning(
        "WITH s(name, n) AS (VALUES ('a', 1), ('b', 2)) "
        "SELECT order_id, CASE WHEN amount >= 100 THEN 'big' ELSE 'small' END AS size, "
        "ROUND(100.0 * amount / SUM(amount) OVER (), 1) AS pct FROM orders"
    )
    assert meaning["parts"] == [{"name": "s", "text": "A fixed list of 2 rows (`name`, `n`)."}]
    assert meaning["summary"] == (
        "One row per row of `orders`, showing `order_id`, `size` ('big' when `amount` is at "
        "least 100, otherwise 'small') and `amount` as a share of the overall total, in "
        "percent (as `pct`)."
    )


def test_unknown_expressions_are_quoted_as_sql(shop):
    steps = build_steps(shop, "SELECT order_id FROM orders WHERE length(status) = 4")
    assert steps[1].meaning == "Keep the rows where `LENGTH(status)` is 4."


def test_columns_without_their_table_name_it_when_several_tables_are_read(shop):
    sql = (
        "SELECT name, amount FROM customers c JOIN orders o ON o.customer_id = c.customer_id "
        "WHERE amount > 50"
    )
    steps = build_steps(shop, sql)
    assert steps[2].meaning == "Keep the rows where `amount` of `orders` is more than 50."
    summary = query_meaning(sql, schema=schema_of(shop))["summary"]
    assert summary.startswith(
        "One row per row of `customers` (as `c`) paired with `orders` (as `o`), showing "
        "`name` of `customers` and `amount` of `orders`."
    )
    # Written with their alias: as written.
    assert "`o.customer_id` is `c.customer_id`" in steps[1].meaning


def test_a_cte_is_named_as_the_table_and_one_table_reads_as_written(shop):
    sql = (
        "WITH big AS (SELECT * FROM orders WHERE amount >= 75) "
        "SELECT name, amount FROM customers c JOIN big USING (customer_id)"
    )
    steps = build_steps(shop, sql)
    select = [m for k, m in ((s.kind, s.meaning) for s in steps) if k == "select"]
    # The CTE's own query reads one table: `amount` as written there.
    assert steps[1].meaning == "Keep the rows where `amount` is at least 75."
    assert select[-1] == "Show `name` of `customers` and `amount` of `big`."
    # USING keeps its wording (the query itself is not rewritten).
    join = next(s.meaning for s in steps if s.kind == "join")
    assert "`customer_id` is the same on both sides" in join


@pytest.mark.parametrize("path", CORPUS, ids=[p.stem for p in CORPUS])
def test_every_corpus_query_reads_without_errors(path, engine):
    sql = path.read_text()
    meaning = query_meaning(sql, strict=True, schema=schema_of(engine))
    assert meaning is not None and meaning["summary"]
    steps = build_steps(engine, sql)
    add_meanings(sql, steps, strict=True, schema=schema_of(engine))
    # Every step whose clause is found in the text has its sentence.
    missing = [s.kind for s in steps if s.highlight and s.highlight["main"] and not s.meaning]
    assert missing == []
