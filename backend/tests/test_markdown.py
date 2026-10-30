import pytest

from sqlstepper.markdown import MarkdownTableError, parse_markdown_table, parse_markdown_tables


def test_header_separator_and_nulls():
    columns, rows = parse_markdown_table(
        "| id | name |\n|----|:----:|\n| 1 | Alice |\n| 2 | null |\n| 3 |  |"
    )
    assert columns == ["id", "name"]
    assert rows == [["1", "Alice"], ["2", None], ["3", None]]


def test_ragged_row_is_an_error():
    with pytest.raises(MarkdownTableError, match="line 3 has 3 cells"):
        parse_markdown_table("| a | b |\n|---|---|\n| 1 | 2 | 3 |")


def test_empty_input_is_an_error():
    with pytest.raises(MarkdownTableError):
        parse_markdown_table("   ")


# --- several tables per paste (spec 001) ---

TWO_TABLES = """
customers
| customer_id | name  |
|-------------|-------|
| 1           | Alice |
| 2           | Bob   |
orders:
| order_id | customer_id |
|----------|-------------|
| 1        | 1           |
| 5        | NULL        |
"""


def test_two_tables_with_name_lines():
    tables = parse_markdown_tables(TWO_TABLES, default_name="ignored")
    assert [t.name for t in tables] == ["customers", "orders"]
    assert tables[0].columns == ["customer_id", "name"]
    assert tables[0].rows == [["1", "Alice"], ["2", "Bob"]]
    assert tables[1].rows == [["1", "1"], ["5", None]]


@pytest.mark.parametrize("name_line", ["orders", "orders:", "# orders", "## orders :"])
def test_name_line_variants(name_line):
    tables = parse_markdown_tables(f"{name_line}\n| a |\n|---|\n| 1 |", default_name="x")
    assert tables[0].name == "orders"


def test_single_table_without_name_line_uses_default_name():
    tables = parse_markdown_tables("| a |\n|---|\n| 1 |", default_name="things")
    assert [t.name for t in tables] == ["things"]


def test_single_table_without_any_name_is_an_error():
    with pytest.raises(MarkdownTableError, match="name"):
        parse_markdown_tables("| a |\n|---|\n| 1 |", default_name="")


def test_second_table_without_name_line_is_an_error():
    text = "first\n| a |\n|---|\n| 1 |\n\n| b |\n|---|\n| 2 |"
    with pytest.raises(MarkdownTableError, match="line 6 has no name"):
        parse_markdown_tables(text, default_name="x")


def test_error_names_the_table_and_the_real_line():
    text = "customers\n| a | b |\n|---|---|\n\n\norders\n| a | b |\n|---|---|\n| 1 | 2 | 3 |"
    with pytest.raises(MarkdownTableError, match=r"Table 'orders': line 9 has 3 cells"):
        parse_markdown_tables(text, default_name="x")


def test_name_line_without_table_is_an_error():
    with pytest.raises(MarkdownTableError, match="line 1"):
        parse_markdown_tables("lonely\n", default_name="x")


def test_duplicate_names_in_one_paste_are_an_error():
    text = "t\n| a |\n|---|\n| 1 |\nt\n| a |\n|---|\n| 2 |"
    with pytest.raises(MarkdownTableError, match="twice"):
        parse_markdown_tables(text, default_name="x")


def test_unexpected_text_line_is_an_error():
    with pytest.raises(MarkdownTableError, match="line 1"):
        parse_markdown_tables("this is not a table\n| a |\n|---|", default_name="x")
