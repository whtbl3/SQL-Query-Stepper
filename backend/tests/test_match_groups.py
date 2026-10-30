"""Which rows of a join step share a colour: those DuckDB actually paired (spec 005)."""

from sqlstepper.joins import match_groups


def test_one_to_many_shares_one_colour():
    # customers 1..4, orders 1..5; Alice (1) has orders 1 and 2, Bob 3, Carol 4.
    before = [[1], [2], [3], [4]]
    right = [1, 2, 3, 4, 5]
    after = [[1, 1], [1, 2], [2, 3], [3, 4], [4, None]]
    status = ["matched", "matched", "matched", "matched", "null_extended"]
    m = match_groups(before, right, after, status)
    assert m["left"] == [0, 1, 2, None]
    assert m["right"] == [0, 0, 1, 2, None]
    assert m["result"] == [0, 0, 1, 2, None]
    assert m["colorable"] is True


def test_many_to_many_links_into_one_colour():
    before = [[1], [2]]
    right = [1, 2]
    after = [[1, 1], [2, 1], [2, 2]]
    m = match_groups(before, right, after, ["matched"] * 3)
    assert m["left"] == [0, 0] and m["right"] == [0, 0]


def test_right_padded_rows_are_uncoloured():
    m = match_groups([[1]], [1, 2], [[1, 1], [None, 2]], ["matched", "null_extended"])
    assert m["right"] == [0, None]
    assert m["result"] == [0, None]


def test_chained_join_uses_the_combined_left_rows():
    before = [[1, 1], [1, 2], [2, 3]]
    right = [1, 2, 3]
    after = [[1, 1, 1], [1, 1, 2], [2, 3, 3]]
    m = match_groups(before, right, after, ["matched"] * 3)
    assert m["left"] == [0, None, 1]
    assert m["right"] == [0, 0, 1]


def test_every_pair_matching_is_not_colourable():
    before, right = [[1], [2]], [1, 2]
    after = [[1, 1], [1, 2], [2, 1], [2, 2]]
    m = match_groups(before, right, after, ["matched"] * 4)
    assert m["colorable"] is False


def test_empty_inputs():
    m = match_groups([], [1], [], [])
    assert m == {"left": [], "right": [None], "result": [], "colorable": True}
