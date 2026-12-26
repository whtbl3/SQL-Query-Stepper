"""The interview engines (2026-11-26): one set of expected rows, graded on any engine."""

import datetime as dt
import json

import pytest
from fastapi import HTTPException

from sqlstepper import interview_engines, interview_pg
from sqlstepper.interview_api import catalog, execute
from sqlstepper.interview_engines import ENGINES, cell, matches, value_key

CASE = {"id": "t", "tables": ["orders"], "source": "sql-practice"}


class _Request:
    """A request from no one signed in, with Premium checks off (spec 063 tests its own)."""

    cookies: dict = {}
    headers: dict = {}
    client = None


SHARED = _Request()


def test_values_from_different_engines_compare_equal():
    assert value_key(84576.53) == value_key(84576.52999999997)  # NUMERIC vs DOUBLE
    assert value_key("333") == value_key(333)  # CONCAT on one engine, arithmetic on another
    assert value_key(-0.0) == value_key(0)
    assert value_key(2.5) != value_key(2.51)
    assert value_key("abc") != value_key(None)
    assert matches(["A"], [[1.0]], {"columns": ["a"], "rows": [[1]]}, ordered=True)


def test_zoned_timestamps_become_utc():
    zoned = dt.datetime(2024, 1, 1, 7, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))
    assert cell(zoned) == "2024-01-01 00:00:00"


@pytest.mark.parametrize(
    "query",
    [
        "SELECT 1; SELECT 2",
        "DELETE FROM orders",
        "SELECT * FROM customers",
        "SELECT * FROM iv_abc.orders",
        "SELECT * FROM pg_catalog.pg_class",
        "SELECT query_to_xml('select 1', true, true, '')",
        "SELECT pg_read_file('/etc/passwd')",
        "SELECT set_config('search_path', 'iv_x', false)",
        "SELECT pg_sleep(5)",
    ],
)
def test_postgres_rejects_what_it_must_not_run(query):
    with pytest.raises(HTTPException):
        ENGINES["postgres"].compile(query, CASE)


def test_postgres_accepts_set_returning_functions_and_a_trailing_comment():
    compiled = ENGINES["postgres"].compile(
        "SELECT d::date FROM generate_series(DATE '2024-01-01', DATE '2024-01-03',"
        " INTERVAL '1 day') AS d; -- done",
        CASE,
    )
    assert ";" not in compiled and "GENERATE_SERIES" in compiled.upper()


def test_schema_names_follow_the_rows():
    tables = {"t": {"columns": [["a", "BIGINT"]], "rows": [[1]]}}
    other = {"t": {"columns": [["a", "BIGINT"]], "rows": [[2]]}}
    assert interview_pg.schema_of(tables) == interview_pg.schema_of(tables)
    assert interview_pg.schema_of(tables) != interview_pg.schema_of(other)
    assert interview_pg.column_types({"columns": [["a", "BIGINT"]], "rows": [[1]]}) == ["integer"]
    assert interview_pg.column_types({"columns": [["a", "BIGINT"]], "rows": [[2**40]]}) == [
        "bigint"
    ]


def test_an_unknown_engine_is_refused():
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", "SELECT 1", engine_name="oracle")
    assert raised.value.status_code == 400


loaded = ENGINES["postgres"].available() and any(
    "reference_tests" in case for case in catalog()["cases"]
)
live = pytest.mark.skipif(not loaded, reason="interviews-init has not been run here")


@live
def test_every_reference_answer_passes_on_its_own_engine():
    for case in catalog()["cases"]:
        if "reference_tests" not in case:
            continue
        result = execute(
            case["id"], case["solution"], grade=True, engine_name=case["reference_engine"]
        )
        assert result["verdict"] == "correct", case["id"]


@live
def test_the_same_answer_passes_on_both_engines():
    sql = (
        "SELECT customer_id, COUNT(*) AS paid_orders, SUM(amount) AS revenue FROM orders "
        "WHERE status = 'paid' GROUP BY customer_id ORDER BY revenue DESC, customer_id"
    )
    for engine in ("duckdb", "postgres"):
        result = execute("paid-revenue", sql, grade=True, engine_name=engine)
        assert result["engine"] == engine and result["verdict"] == "correct"
    wrong = execute("paid-revenue", sql.replace("'paid'", "'cancelled'"), True, "postgres")
    assert wrong["verdict"] == "incorrect"


@live
def test_postgres_errors_and_time_limit():
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", "SELECT no_such_column FROM orders", engine_name="postgres")
    assert raised.value.status_code == 400 and raised.value.detail["kind"] == "postgres"
    with pytest.raises(HTTPException) as raised:
        execute(
            "paid-revenue",
            # CPU only: a billion pairs, the small side kept in memory.
            "SELECT COUNT(*) FROM generate_series(1, 1000000) AS a, generate_series(1, 1000) AS b",
            engine_name="postgres",
        )
    assert raised.value.status_code == 408
    with pytest.raises(HTTPException) as raised:  # spilling to disk stops at 16 MB
        execute(
            "paid-revenue",
            "SELECT COUNT(*) FROM generate_series(1, 1000000000) AS g",
            engine_name="postgres",
        )
    assert "temp_file_limit" in raised.value.detail["message"]


@live
def test_the_reader_cannot_write_or_create():
    connection = interview_pg.connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT has_database_privilege(current_database(), 'TEMP')")
            assert cursor.fetchone() == (False,)
            cursor.execute(
                "SELECT count(*) FROM pg_namespace WHERE has_schema_privilege(oid, 'CREATE')"
            )
            assert cursor.fetchone() == (0,)
            cursor.execute("SHOW default_transaction_read_only")
            assert cursor.fetchone() == ("on",)
    finally:
        connection.close()


def test_reference_outputs_skip_answers_that_cannot_run():
    case = {"id": "x", "tables": ["t"], "solution": "SELECT nope FROM t", "source": None}
    tables = {"t": {"columns": [["a", "INTEGER"]], "rows": [[1]]}}
    found, notes = interview_engines.reference_outputs([(case, [("sample", tables)])], {})
    assert found == {} and notes


# --- pandas and PySpark (2026-11-26) --------------------------------------------------------

dataframes = pytest.mark.skipif(
    not interview_engines.DF_SITE.is_dir(), reason="deploy/df-sandbox.sh has not been run here"
)


@pytest.fixture
def sandbox(monkeypatch):
    import shutil

    if not shutil.which("bwrap"):
        monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "rlimit")


PANDAS = """paid = orders[orders.status == "paid"]
print(len(paid), "paid")
result = (paid.groupby("customer_id")
          .agg(paid_orders=("order_id", "count"), revenue=("amount", "sum"))
          .sort_values(["revenue"], ascending=False))"""
SPARK = """result = (orders.filter(F.col("status") == "paid")
  .groupBy("customer_id")
  .agg(F.count("*").alias("paid_orders"), F.sum("amount").alias("revenue"))
  .orderBy(F.col("revenue").desc(), "customer_id"))"""


@dataframes
@pytest.mark.parametrize(("engine", "code"), [("pandas", PANDAS), ("pyspark", SPARK)])
def test_a_dataframe_answer_is_graded_like_sql(sandbox, engine, code):
    right = execute("paid-revenue", code, grade=True, engine_name=engine)
    assert right["engine"] == engine and right["verdict"] == "correct"
    assert right["columns"] == ["customer_id", "paid_orders", "revenue"]  # the index became data
    assert len(right["hidden"]) >= 3 and all(test["passed"] for test in right["hidden"])
    if engine == "pandas":
        assert right["stdout"].startswith("10 paid")
    wrong = execute("paid-revenue", code.replace('"paid"', '"cancelled"'), True, engine)
    assert wrong["verdict"] == "incorrect"


LEETCODE_PANDAS = """import pandas as pd


def revenue_from_paid_orders(orders: pd.DataFrame) -> pd.DataFrame:
    paid = orders[orders.status == "paid"]
    return (paid.groupby("customer_id")
            .agg(paid_orders=("order_id", "count"), revenue=("amount", "sum"))
            .sort_values(["revenue"], ascending=False))
"""
LEETCODE_SPARK = """from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def revenue_from_paid_orders(table: DataFrame) -> DataFrame:
    return (table.filter(F.col("status") == "paid").groupBy("customer_id")
            .agg(F.count("*").alias("paid_orders"), F.sum("amount").alias("revenue"))
            .orderBy(F.col("revenue").desc(), "customer_id"))
"""


@dataframes
@pytest.mark.parametrize(
    ("engine", "code"), [("pandas", LEETCODE_PANDAS), ("pyspark", LEETCODE_SPARK)]
)
def test_the_leetcode_shape_a_function_named_after_the_problem(sandbox, engine, code):
    """The tables come in as arguments: by name (orders) or, failing that, in order (table)."""
    from sqlstepper.interview_api import list_cases

    cases = json.loads(list_cases(SHARED).body)["cases"]
    listed = next(case for case in cases if case["id"] == "paid-revenue")
    assert listed["entry"] == "revenue_from_paid_orders"
    assert execute("paid-revenue", code, grade=True, engine_name=engine)["verdict"] == "correct"


@dataframes
def test_each_data_set_gets_its_own_tables(sandbox):
    """One Sail server runs every data set: a later one must not see an earlier one's rows or
    the learner's views."""
    code = 'orders.createOrReplaceTempView("v")\nresult = spark.sql("select count(*) n from v")'
    session = interview_engines.ENGINES["pyspark"]
    with session.session() as run:
        one = {"orders": {"columns": [["a", "BIGINT"]], "rows": [[1], [2]]}}
        two = {"orders": {"columns": [["a", "BIGINT"]], "rows": [[3]]}}
        run.prefetch([one, two], code)
        assert run.run(one, code)[1] == [[2]] and run.run(two, code)[1] == [[1]]


@dataframes
@pytest.mark.parametrize(
    ("code", "says"),
    [
        ("x = 1\nresult = orders.nope()", "line 2"),
        ("y = 2", "Define `def revenue_from_paid_orders(orders):` and return a DataFrame"),
        ("result = 5", "Return a pandas DataFrame, not int"),
        ("def revenue_from_paid_orders(orders):\n    return 5", "Return a pandas DataFrame"),
        ("def f(:\n    pass", "SyntaxError"),
    ],
)
def test_dataframe_mistakes_are_explained(sandbox, code, says):
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", code, engine_name="pandas")
    assert raised.value.status_code == 400 and says in raised.value.detail["message"]


@dataframes
def test_a_dataframe_answer_has_a_time_limit(sandbox, monkeypatch):
    monkeypatch.setattr(
        interview_engines, "DF_LIMITS", dict(cpu=1, memory=2 * 1024**3, output=1024**2, wall=3.0)
    )
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", "while True:\n    pass", engine_name="pandas")
    assert raised.value.status_code == 408


def test_forbidden_sql_patterns_do_not_bind_python(monkeypatch):
    from sqlstepper import interview_api

    case = {**interview_api.problem("paid-revenue"), "forbid": [r"\border\b"]}
    monkeypatch.setattr(interview_api, "problem", lambda _id: case)
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", "SELECT * FROM orders ORDER BY 1", engine_name="duckdb")
    assert "forbids" in str(raised.value.detail)


# --- SQLite (2026-11-26) --------------------------------------------------------------------

PAID = (
    "SELECT customer_id, COUNT(*) AS paid_orders, SUM(amount) AS revenue FROM orders "
    "WHERE status = 'paid' GROUP BY customer_id ORDER BY revenue DESC, customer_id"
)


def test_the_menu_offers_sqlite_instead_of_duckdb():
    from sqlstepper.interview_api import list_cases

    names = [engine["name"] for engine in json.loads(list_cases(SHARED).body)["engines"]]
    assert names[:2] == ["postgres", "sqlite"] and "duckdb" not in names


def test_sqlite_grades_against_the_same_rows():
    result = execute("paid-revenue", PAID, grade=True, engine_name="sqlite")
    assert result["engine"] == "sqlite" and result["verdict"] == "correct"
    assert all(test["passed"] for test in result["hidden"])


def test_sqlite_behaves_as_sqlite_not_as_a_translation():
    def one(sql):
        return execute("paid-revenue", sql, engine_name="sqlite")["rows"][0]

    assert one("SELECT 7 / 2 FROM orders LIMIT 1") == [3]  # integer division
    assert one("SELECT COUNT(*) FROM orders WHERE status LIKE 'PAID'")[0] > 0  # case-blind
    assert one("SELECT julianday('2024-02-20') - julianday('2024-01-15')") == [36.0]
    assert one("SELECT date('2024-01-15', '+1 month')") == ["2024-02-15"]
    assert one(
        "WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r WHERE n < 3)"
        " SELECT COUNT(*) FROM r"
    ) == [3]


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM sqlite_master",
        "SELECT COUNT(*) FROM sqlite_temp_master",
        "SELECT COUNT(*) FROM pragma_table_info('orders')",
        "PRAGMA table_info(orders)",
        "ATTACH ':memory:' AS other",
        "DELETE FROM orders",
        "CREATE TABLE x (a)",
        "SELECT 1; SELECT 2",
        "SELECT load_extension('x')",
    ],
)
def test_sqlite_reads_the_problem_tables_only(query):
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", query, engine_name="sqlite")
    assert raised.value.status_code == 400


def test_sqlite_has_a_time_limit_and_points_at_the_line():
    with pytest.raises(HTTPException) as raised:
        execute(
            "paid-revenue",
            "WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r)"
            " SELECT COUNT(*) FROM r",
            engine_name="sqlite",
        )
    assert raised.value.status_code == 408
    with pytest.raises(HTTPException) as raised:
        execute("paid-revenue", "SELECT *\nFRM orders", engine_name="sqlite")
    assert raised.value.detail["line"] == 2 and raised.value.detail["kind"] == "sqlite"


def test_a_true_from_one_engine_is_a_one_from_sqlite():
    assert value_key(True) == value_key(1) and value_key(False) == value_key(0)


PLAN_SQL = (
    "SELECT customer_id, SUM(amount) AS revenue FROM orders WHERE status = 'paid' "
    "GROUP BY customer_id"
)


def _names(nodes):
    for node in nodes:
        yield node["name"]
        yield from _names(node["children"])


@pytest.mark.parametrize("engine", ["duckdb", "sqlite"])
def test_a_query_plan_is_a_tree_of_named_steps(engine):
    from sqlstepper.interview_api import plan

    found = plan("paid-revenue", PLAN_SQL, engine)
    assert found["engine"] == engine and found["nodes"]
    assert any(
        "orders" in name.lower() or "scan" in name.lower() for name in _names(found["nodes"])
    )


def test_a_query_plan_is_for_sql_engines_and_reports_query_errors():
    from sqlstepper.interview_api import plan

    with pytest.raises(HTTPException) as raised:
        plan("paid-revenue", PLAN_SQL, "pandas")
    assert raised.value.status_code == 400
    with pytest.raises(HTTPException) as raised:
        plan("paid-revenue", "SELECT nope FROM orders", "sqlite")
    assert raised.value.detail["kind"] == "sqlite"


@live
def test_a_postgres_plan_carries_estimated_and_actual_rows():
    from sqlstepper.interview_api import plan

    found = plan("paid-revenue", PLAN_SQL, "postgres")
    nodes = list(found["nodes"])
    while nodes and nodes[0]["children"]:
        nodes = nodes[0]["children"]
    scan = nodes[0]
    assert scan["actual"] is not None and scan["estimated"] is not None
    assert any(line.startswith("Table: orders") for line in scan["detail"])


@dataframes
def test_a_pyspark_plan_comes_from_sail(sandbox):
    from sqlstepper.interview_api import plan

    code = (
        "def revenue_from_paid_orders(orders):\n"
        '    return orders.filter(F.col("status") == "paid").groupBy("customer_id")'
        '.agg(F.sum("amount").alias("revenue"))'
    )
    found = plan("paid-revenue", code, "pyspark")
    names = list(_names(found["nodes"]))
    assert found["engine"] == "pyspark" and "Filter" in names and "Aggregate" in names
    with pytest.raises(HTTPException) as raised:
        plan("paid-revenue", "def revenue_from_paid_orders(orders):\n    return 5", "pyspark")
    assert raised.value.status_code == 400
