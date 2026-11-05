"""What the query means, in plain words (spec 028), in Vietnamese (spec 049)."""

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
        "Một dòng cho mỗi `c.city`, hiện `c.city`, số dòng (đặt tên `orders`) và tổng "
        "`o.amount` (đặt tên `total`). Các dòng lấy từ `orders` (đặt tên `o`) ghép với "
        "`customers` (đặt tên `c`), chỉ những dòng mà `o.status` bằng 'paid'. Chỉ giữ những "
        "nhóm mà tổng `o.amount` lớn hơn 100. Sắp xếp theo `total` giảm dần."
    )


def test_each_step_has_its_sentence(shop):
    assert sentences(shop, GROUP_QUERY) == [
        ("from", "Bắt đầu từ các dòng của `orders` (đặt tên `o`)."),
        (
            "join",
            "Ghép mỗi dòng với các dòng của `customers` (đặt tên `c`) khi `c.customer_id` bằng "
            "`o.customer_id`; dòng không có dòng khớp bị bỏ.",
        ),
        ("where", "Giữ những dòng mà `o.status` bằng 'paid'."),
        (
            "group",
            "Tạo một nhóm cho mỗi `c.city`; với mỗi nhóm, tính số dòng và tổng `o.amount`.",
        ),
        ("having", "Giữ những nhóm mà tổng `o.amount` lớn hơn 100."),
        (
            "select",
            "Hiện `c.city`, số dòng (đặt tên `orders`) và tổng `o.amount` (đặt tên `total`).",
        ),
        ("order", "Sắp xếp theo `total` giảm dần."),
    ]


@pytest.mark.parametrize(
    ("condition", "words"),
    [
        ("amount BETWEEN 50 AND 200", "`amount` nằm trong khoảng 50 đến 200"),
        ("status IN ('paid', 'pending')", "`status` thuộc 'paid', 'pending'"),
        ("status NOT IN ('paid')", "`status` không thuộc 'paid'"),
        ("customer_id IS NULL", "`customer_id` là NULL"),
        ("customer_id IS NOT NULL", "`customer_id` có giá trị"),
        ("status LIKE 'pa%'", "`status` bắt đầu bằng 'pa'"),
        ("status LIKE '%id'", "`status` kết thúc bằng 'id'"),
        ("status ILIKE '%AI%'", "`status` chứa 'AI' (không phân biệt hoa thường)"),
        ("status LIKE 'p_id'", "`status` khớp mẫu 'p_id'"),
        (
            "amount >= 50 AND (status = 'paid' OR amount < 10)",
            "`amount` lớn hơn hoặc bằng 50 và (`status` bằng 'paid' hoặc `amount` nhỏ hơn 10)",
        ),
        ("amount + 1 > 2", "`amount + 1` lớn hơn 2"),
    ],
)
def test_conditions_read_in_words(shop, condition, words):
    steps = build_steps(shop, f"SELECT order_id FROM orders WHERE {condition}")
    assert steps[1].meaning == f"Giữ những dòng mà {words}."


def test_joins_say_what_happens_to_rows_without_a_match(shop):
    left = sentences(shop, "SELECT * FROM customers c LEFT JOIN orders o USING (customer_id)")
    assert left[1][1] == (
        "Ghép mỗi dòng với các dòng của `orders` (đặt tên `o`) khi `customer_id` giống nhau ở "
        "hai bên; dòng không có dòng khớp vẫn được giữ, với NULL ở các cột của `o`."
    )
    cross = sentences(shop, "SELECT * FROM customers, orders")
    assert cross[1][1] == "Ghép mỗi dòng với mọi dòng của `orders` (mọi tổ hợp)."


def test_subqueries_are_described_not_numbered(shop):
    sql = (
        "SELECT name FROM customers c WHERE NOT EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"
    )
    assert query_meaning(sql)["summary"] == (
        "Một dòng cho mỗi dòng của `customers` (đặt tên `c`), hiện `name`. Chỉ những dòng mà "
        "không có dòng nào trong `orders` (đặt tên `o`) khi `o.customer_id` bằng "
        "`c.customer_id`."
    )
    per_row = next(m for k, m in sentences(shop, sql) if k == "per_row")
    assert per_row.endswith(
        "một lần cho mỗi dòng: có dòng nào trong `orders` (đặt tên `o`) khi `o.customer_id` "
        "bằng `c.customer_id` không?"
    )


def test_ctes_get_their_own_sentence():
    meaning = query_meaning(
        "WITH big AS (SELECT * FROM orders WHERE amount >= 75) SELECT COUNT(*) AS n FROM big"
    )
    assert meaning["parts"] == [
        {
            "name": "big",
            "text": "Một dòng cho mỗi dòng của `orders`, hiện mọi cột. Chỉ những dòng mà "
            "`amount` lớn hơn hoặc bằng 75.",
        }
    ]
    assert meaning["summary"] == (
        "Một dòng duy nhất, hiện số dòng (đặt tên `n`). Các dòng lấy từ `big`."
    )


def test_windows_limits_and_set_operations(shop):
    window = sentences(
        shop,
        "SELECT order_id, SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_id) AS run "
        "FROM orders LIMIT 3 OFFSET 1",
    )
    assert window[1][1] == (
        "Tính tổng `amount` lũy kế theo từng `customer_id` theo thứ tự `order_id`."
    )
    assert window[-1][1] == "Bỏ qua dòng đầu, rồi giữ 3 dòng."
    union = sentences(
        shop, "SELECT name FROM customers UNION ALL SELECT name FROM employees ORDER BY name"
    )
    assert ("setop", "Gộp các dòng của hai phần, giữ cả dòng trùng.") in union
    assert union[-1] == ("order", "Sắp xếp các dòng đã gộp theo `name`.")


def test_case_values_and_shares_read_in_words(shop):
    meaning = query_meaning(
        "WITH s(name, n) AS (VALUES ('a', 1), ('b', 2)) "
        "SELECT order_id, CASE WHEN amount >= 100 THEN 'big' ELSE 'small' END AS size, "
        "ROUND(100.0 * amount / SUM(amount) OVER (), 1) AS pct FROM orders"
    )
    assert meaning["parts"] == [
        {"name": "s", "text": "Một danh sách cố định 2 dòng (`name`, `n`)."}
    ]
    assert meaning["summary"] == (
        "Một dòng cho mỗi dòng của `orders`, hiện `order_id`, `size` ('big' khi `amount` lớn "
        "hơn hoặc bằng 100, ngược lại 'small') và `amount` tính theo tỉ lệ trên tổng chung, "
        "theo phần trăm (đặt tên `pct`)."
    )


def test_unknown_expressions_are_quoted_as_sql(shop):
    steps = build_steps(shop, "SELECT order_id FROM orders WHERE length(status) = 4")
    assert steps[1].meaning == "Giữ những dòng mà `LENGTH(status)` bằng 4."


def test_columns_without_their_table_name_it_when_several_tables_are_read(shop):
    sql = (
        "SELECT name, amount FROM customers c JOIN orders o ON o.customer_id = c.customer_id "
        "WHERE amount > 50"
    )
    steps = build_steps(shop, sql)
    assert steps[2].meaning == "Giữ những dòng mà `amount` của `orders` lớn hơn 50."
    summary = query_meaning(sql, schema=schema_of(shop))["summary"]
    assert summary.startswith(
        "Một dòng cho mỗi dòng của `customers` (đặt tên `c`) ghép với `orders` (đặt tên `o`), "
        "hiện `name` của `customers` và `amount` của `orders`."
    )
    # Written with their alias: as written.
    assert "`o.customer_id` bằng `c.customer_id`" in steps[1].meaning


def test_a_cte_is_named_as_the_table_and_one_table_reads_as_written(shop):
    sql = (
        "WITH big AS (SELECT * FROM orders WHERE amount >= 75) "
        "SELECT name, amount FROM customers c JOIN big USING (customer_id)"
    )
    steps = build_steps(shop, sql)
    select = [m for k, m in ((s.kind, s.meaning) for s in steps) if k == "select"]
    # The CTE's own query reads one table: `amount` as written there.
    assert steps[1].meaning == "Giữ những dòng mà `amount` lớn hơn hoặc bằng 75."
    assert select[-1] == "Hiện `name` của `customers` và `amount` của `big`."
    # USING keeps its wording (the query itself is not rewritten).
    join = next(s.meaning for s in steps if s.kind == "join")
    assert "`customer_id` giống nhau ở hai bên" in join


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
