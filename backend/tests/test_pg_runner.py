"""Driver lifecycle unit tests with an explicit fake connection, not a PostgreSQL proof."""

import datetime as dt
from decimal import Decimal
from types import SimpleNamespace

import psycopg2
import pytest

from sqlstepper import pg_runner


class Cursor:
    def __init__(self, rows, columns):
        self.data = iter(rows)
        self.description = [SimpleNamespace(name=n) for n in columns]

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def execute(self, query):
        self.sql = query

    def fetchone(self):
        return next(self.data, None)


class Connection:
    def __init__(self, rows, columns):
        self.output = Cursor(rows, columns)
        self.closed = False
        self.rolled_back = False

    def set_session(self, **options):
        self.session = options

    def cursor(self, name=None):
        return self.output if name else Cursor([], [])

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


@pytest.fixture
def driver(monkeypatch):
    monkeypatch.setattr(pg_runner, "connection_options", lambda: {"user": pg_runner.ROLE})
    monkeypatch.setattr(pg_runner, "verify_reader", lambda _: None)

    def create(rows, columns):
        connection = Connection(rows, columns)
        monkeypatch.setattr(pg_runner.psycopg2, "connect", lambda **_: connection)
        return connection

    return create


def test_result_is_bounded_and_cleanup_rolls_back(driver):
    connection = driver([(n,) for n in range(201)], ["n"])
    result = pg_runner.execute_query("SELECT customer_id FROM customers", {"customers"})
    assert len(result["rows"]) == 200 and result["truncated"]
    assert connection.session == {"readonly": True, "autocommit": False}
    assert connection.rolled_back and connection.closed


def test_empty_and_precise_values(driver):
    driver([], ["n"])
    assert pg_runner.execute_query("SELECT 1", set())["columns"] == ["n"]
    assert pg_runner.cell(Decimal("99.99")) == "99.99"
    assert pg_runner.cell(2**60) == str(2**60)
    assert pg_runner.cell(dt.date(2024, 2, 29)) == "2024-02-29"
    assert pg_runner.cell(None) is None


def test_wide_result_closes_connection(driver):
    connection = driver([tuple(range(65))], [str(n) for n in range(65)])
    with pytest.raises(pg_runner.RunnerError, match="64 columns"):
        pg_runner.execute_query("SELECT 1", set())
    assert connection.closed and connection.rolled_back


def test_byte_budget_truncates_without_partial_cell(driver):
    driver([("x" * 8000,) for _ in range(200)], ["text"])
    result = pg_runner.execute_query("SELECT 1", set())
    assert result["truncated"] and 0 < len(result["rows"]) < 200


def test_connection_failure_is_sanitized_and_releases_slot(monkeypatch):
    monkeypatch.setattr(pg_runner, "connection_options", lambda: {"user": pg_runner.ROLE})

    def fail(**_):
        raise psycopg2.OperationalError("Internal connection details")

    monkeypatch.setattr(pg_runner.psycopg2, "connect", fail)
    for _ in range(6):
        with pytest.raises(pg_runner.RunnerError) as error:
            pg_runner.execute_query("SELECT 1", set())
        assert error.value.code == "RUNNER_UNAVAILABLE"
        assert "Internal" not in error.value.message


def test_owner_credentials_rejected(monkeypatch):
    monkeypatch.setenv("CHALKLINE_RUNNER_DSN", "user=postgres dbname=chalkline_sales_orders")
    with pytest.raises(pg_runner.RunnerError, match="read-only role"):
        pg_runner.connection_options()


def test_in_process_concurrency_cap(driver, monkeypatch):
    # A run waits for a free slot for a while (QUEUE_SECONDS), then says the runner is busy.
    monkeypatch.setattr(pg_runner, "QUEUE_SECONDS", 0.05)
    acquired = 0
    try:
        for _ in range(4):
            assert pg_runner.SLOTS.acquire(blocking=False)
            acquired += 1
        with pytest.raises(pg_runner.RunnerError) as error:
            pg_runner.execute_query("SELECT 1", set())
        assert error.value.code == "RUNNER_BUSY" and error.value.status == 429
    finally:
        for _ in range(acquired):
            pg_runner.SLOTS.release()


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (dt.timedelta(days=1), "1 day"),
        (dt.timedelta(days=2, hours=3), "2 days 03:00:00"),
        (dt.timedelta(minutes=30), "00:30:00"),
        (dt.timedelta(0), "00:00:00"),
        (dt.timedelta(seconds=1, microseconds=500000), "00:00:01.5"),
        (-dt.timedelta(days=1, hours=2), "-1 days -02:00:00"),
    ],
)
def test_an_interval_reads_as_postgresql_prints_it(value, text):
    assert pg_runner.cell(value) == text
