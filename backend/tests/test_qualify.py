"""The QUALIFY step (spec 007): filters on window results, like WHERE."""

import pytest

from sqlstepper.engine import Engine
from sqlstepper.errors import UnsupportedFeature
from sqlstepper.markdown import parse_markdown_tables
from sqlstepper.steps import build_steps

from .test_window_steps import S


@pytest.fixture
def engine_s() -> Engine:
    engine = Engine()
    engine.load_tables(parse_markdown_tables(S, ""))
    return engine


def test_qualify_after_window_steps(engine_s):
    steps = build_steps(
        engine_s,
        "SELECT id, g, RANK() OVER (PARTITION BY g ORDER BY x DESC) AS r FROM s QUALIFY r = 1",
    )
    assert [s.kind for s in steps] == ["from", "window", "qualify", "select"]
    qualify = steps[2]
    assert qualify.label == "QUALIFY r = 1"
    assert qualify.detail["notes"] == [
        "r is RANK() OVER (PARTITION BY g ORDER BY x DESC) from SELECT"
    ]
    kept = sorted(
        r[0] for r, st in zip(qualify.rows, qualify.row_status, strict=True) if st == "kept"
    )
    assert kept == [2, 3, 5]  # a: 20 and 20 tie for rank 1; b: 7 (NULLs last)
    assert sorted(r[0] for r in steps[3].rows) == [2, 3, 5]


def test_qualify_reasons_show_values(engine_s):
    steps = build_steps(engine_s, "SELECT id FROM s QUALIFY ROW_NUMBER() OVER (ORDER BY id) <= 2")
    qualify = next(s for s in steps if s.kind == "qualify")
    assert qualify.row_status == ["kept", "kept", "removed", "removed", "removed", "removed"]
    assert qualify.reasons[2] == "3 <= 2 is FALSE"


def test_qualify_with_group_by_is_unsupported_for_now(engine):
    with pytest.raises(UnsupportedFeature, match="QUALIFY with GROUP BY"):
        build_steps(
            engine,
            "SELECT customer_id FROM orders GROUP BY 1 "
            "QUALIFY RANK() OVER (ORDER BY customer_id) = 1",
        )


def test_shown_sql_for_window_and_qualify(engine_s):
    steps = build_steps(engine_s, "SELECT id, SUM(x) OVER (ORDER BY id) AS t FROM s QUALIFY t > 10")
    assert [(s.kind, s.sql) for s in steps[1:3]] == [
        ("window", "SUM(x) OVER (ORDER BY id)"),
        ("qualify", "FROM s QUALIFY t > 10"),
    ]
