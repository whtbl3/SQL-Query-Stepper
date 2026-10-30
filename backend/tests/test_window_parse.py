"""Finding window functions and resolving their windows (spec 007)."""

import pytest
import sqlglot

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.window import find_windows


def windows(sql: str):
    return find_windows(sqlglot.parse_one(sql, read="duckdb"))


def test_no_window_functions():
    assert windows("SELECT x FROM s") == []


def test_one_window_with_alias():
    (w,) = windows("SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run FROM s")
    assert w.label == "SUM(x) OVER (PARTITION BY g ORDER BY x)"
    assert w.result_name == "run"
    assert [p.sql() for p in w.partition] == ["g"]
    assert [o.this.sql() for o in w.order] == ["x"]
    assert w.frame is None


def test_unaliased_window_is_named_by_its_text():
    (w,) = windows("SELECT ROW_NUMBER() OVER (ORDER BY x) FROM s")
    assert w.result_name == "ROW_NUMBER() OVER (ORDER BY x)"


def test_named_window_is_resolved_and_extended():
    a, b = windows(
        "SELECT LAG(x, 2, 0) OVER w, SUM(x) OVER (w ORDER BY x DESC) FROM s "
        "WINDOW w AS (PARTITION BY g ORDER BY id)"
    )
    assert [p.sql() for p in a.partition] == ["g"]
    assert [o.this.sql() for o in a.order] == ["id"]
    assert [o.this.sql() for o in b.order] == ["x"]
    assert b.order[0].args.get("desc") is True
    assert a.over("COUNT(*)") == "COUNT(*) OVER (PARTITION BY g ORDER BY id)"


def test_functions_sharing_a_window_name_each_other():
    a, b, whole = windows(
        "SELECT RANK() OVER w, DENSE_RANK() OVER w, SUM(x) OVER () FROM s WINDOW w AS (ORDER BY x)"
    )
    assert a.shared_with == ["DENSE_RANK() OVER w"]
    assert b.shared_with == ["RANK() OVER w"]
    assert whole.shared_with == []


def test_explicit_frame_is_kept():
    (w,) = windows(
        "SELECT SUM(x) OVER (ORDER BY x ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) FROM s"
    )
    assert w.frame.args["kind"] == "ROWS"


def test_the_same_window_function_twice_is_one_step():
    assert (
        len(windows("SELECT RANK() OVER (ORDER BY x), RANK() OVER (ORDER BY x) AS r FROM s")) == 1
    )


@pytest.mark.parametrize(
    ("sql", "feature"),
    [
        (
            "SELECT SUM(x) OVER (ORDER BY x GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW) FROM s",
            "GROUPS frame",
        ),
        (
            "SELECT SUM(x) OVER (ORDER BY x ROWS BETWEEN 1 PRECEDING AND CURRENT ROW "
            "EXCLUDE CURRENT ROW) FROM s",
            "EXCLUDE in a window frame",
        ),
        ("SELECT SUM(x) FILTER (WHERE x > 1) OVER (ORDER BY x) FROM s", "FILTER on a window"),
        ("SELECT LAST_VALUE(x IGNORE NULLS) OVER (ORDER BY x) FROM s", "IGNORE NULLS"),
        ("SELECT x FROM s ORDER BY RANK() OVER (ORDER BY x)", "window function in ORDER BY"),
        ("SELECT SUM(RANK() OVER (ORDER BY x)) OVER () FROM s", "window function inside a window"),
    ],
)
def test_unsupported_forms(sql, feature):
    with pytest.raises(UnsupportedFeature, match=feature):
        windows(sql)
