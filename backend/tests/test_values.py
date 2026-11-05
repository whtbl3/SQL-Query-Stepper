"""VALUES lists in FROM / JOIN and as a CTE: kept as a table with row ids first."""

from sqlstepper.steps import build_steps


def kept(step):
    return [r for r, st in zip(step.rows, step.row_status, strict=True) if st != "removed"]


def test_values_in_from(engine):
    steps = build_steps(
        engine, "SELECT * FROM (VALUES (1, 'a'), (2, 'b'), (2, 'c')) AS v(n, s) WHERE n = 2"
    )
    assert [s.kind for s in steps] == ["from", "where", "select"]
    assert steps[0].label == "FROM VALUES (3 dòng) AS v"
    assert steps[0].rows == [[1, "a"], [2, "b"], [2, "c"]]
    assert kept(steps[-1]) == [[2, "b"], [2, "c"]]


def test_values_as_a_cte_with_a_column_list(engine):
    sql = (
        "WITH st(status, k) AS (VALUES ('Completed', 1), ('Cancelled', 2), ('Pending', 3)) "
        "SELECT st.status, COUNT(o.order_id) AS n FROM st "
        "LEFT JOIN orders o ON o.status = st.status GROUP BY st.status, st.k ORDER BY st.k"
    )
    steps = build_steps(engine, sql)
    assert steps[0].label == "FROM VALUES (3 dòng)"
    assert steps[1].detail["cte_result"]["columns"] == ["status", "k"]
    assert steps[-1].rows == [["Completed", 3], ["Cancelled", 2], ["Pending", 0]]


def test_no_internal_names_reach_the_user(engine):
    import json
    from dataclasses import asdict

    steps = build_steps(engine, "SELECT n FROM (VALUES (1), (2)) AS v(n)")
    assert "__values_" not in json.dumps([asdict(s) for s in steps], default=str)
