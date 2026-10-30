import pytest

from sqlstepper.markdown import MarkdownTableError, parse_markdown_table


def test_header_separator_and_nulls():
    columns, rows = parse_markdown_table(
        "| id | name |\n|----|:----:|\n| 1 | Alice |\n| 2 | null |\n| 3 |  |"
    )
    assert columns == ["id", "name"]
    assert rows == [["1", "Alice"], ["2", None], ["3", None]]


def test_ragged_row_is_an_error():
    with pytest.raises(MarkdownTableError, match="Line 3 has 3 cells"):
        parse_markdown_table("| a | b |\n|---|---|\n| 1 | 2 | 3 |")


def test_empty_input_is_an_error():
    with pytest.raises(MarkdownTableError):
        parse_markdown_table("   ")
