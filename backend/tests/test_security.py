import duckdb
import pytest

from sqlstepper.steps import NotSelect, UnsupportedFeature, build_steps


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM orders",
        "DROP TABLE orders",
        "SET enable_external_access = true",
        "ATTACH 'x.db'",
        "SELECT 1 FROM orders; SELECT 2 FROM orders",
    ],
)
def test_only_a_single_select_is_accepted(engine, sql):
    with pytest.raises(NotSelect):
        build_steps(engine, sql)


def test_file_access_is_blocked(engine):
    with pytest.raises(duckdb.Error, match="(?i)permission"):
        build_steps(engine, "SELECT * FROM read_csv('/etc/passwd')")


def test_unsupported_clause_is_named(engine):
    # QUALIFY belongs to window functions (roadmap item 7), still unsupported.
    with pytest.raises(UnsupportedFeature, match="QUALIFY"):
        build_steps(
            engine, "SELECT status FROM orders QUALIFY ROW_NUMBER() OVER (ORDER BY order_id) = 1"
        )
