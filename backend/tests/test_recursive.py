"""WITH RECURSIVE (spec 021): the starting part, an iterations step, the chosen round."""

import pytest

from sqlstepper.errors import StepError, UnsupportedFeature
from sqlstepper.steps import build_steps

COUNT = (
    "WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM t WHERE n < 4) SELECT n FROM t"
)
CYCLE = "WITH RECURSIVE g(a, b) AS (SELECT 1, 2 UNION SELECT b, a FROM g) SELECT * FROM g"


def iterations(steps):
    return next(s for s in steps if s.kind == "iterations")


def test_starting_part_iterations_then_the_chosen_round(engine):
    steps = build_steps(engine, COUNT)
    assert [(s.kind, s.scope) for s in steps] == [
        ("select", "t"),
        ("iterations", "t"),
        ("from", "t"),
        ("where", "t"),
        ("select", "t"),
        ("from", None),
        ("select", None),
    ]
    assert steps[-1].rows == [[1], [2], [3], [4]]


def test_each_round_is_counted_and_the_last_one_stops(engine):
    it = iterations(build_steps(engine, COUNT))
    assert it.columns == ["round", "n"]
    assert it.rows == [[0, 1], [1, 2], [2, 3], [3, 4]]
    assert [r["added"] for r in it.detail["rounds"]] == [1, 1, 1, 1, 0]
    assert it.detail["rounds"][-1] == {"round": 4, "read": 1, "added": 0, "dropped": 0}
    assert any("vòng 4 không thêm được gì" in n for n in it.detail["notes"])
    assert it.detail["cte_result"]["rows"] == 4


def test_choosing_a_round_shows_its_steps(engine):
    steps = build_steps(engine, COUNT, rounds={"t": 3})
    assert iterations(steps).detail["chosen"] == 3
    from_ = next(s for s in steps if s.kind == "from" and s.scope == "t")
    assert from_.rows == [[3]]
    assert any("vòng 2 thêm vào (vòng 3" in n for n in from_.detail["notes"])
    assert from_.label == "FROM t"


def test_union_drops_rows_already_found(engine):
    it = iterations(build_steps(engine, CYCLE))
    assert it.row_status == ["kept", "kept", "removed"]
    assert it.reasons[2] == "đã tìm thấy ở vòng 0"
    assert any("vòng lặp được cắt" in n for n in it.detail["notes"])


def test_a_loop_that_does_not_stop_is_stopped(engine):
    with pytest.raises(StepError, match="vẫn đang thêm dòng sau 100 vòng"):
        build_steps(
            engine,
            "WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM t) SELECT * FROM t",
        )


def test_reading_itself_twice_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="more than once"):
        build_steps(
            engine,
            "WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT a.n + 1 FROM t a JOIN t b "
            "ON a.n = b.n WHERE a.n < 3) SELECT * FROM t",
        )


def test_a_plain_cte_under_with_recursive(engine):
    steps = build_steps(engine, "WITH RECURSIVE r(n) AS (SELECT 1) SELECT * FROM r")
    assert steps[-1].rows == [[1]]


def test_no_internal_names_reach_the_user(engine):
    import json
    from dataclasses import asdict

    text = json.dumps([asdict(s) for s in build_steps(engine, COUNT, rounds={"t": 2})], default=str)
    assert "__r" not in text and "__cte_" not in text
