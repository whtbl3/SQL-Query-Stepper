import pytest

from sqlstepper.csvfile import CsvError, parse_csv


def test_header_rows_and_nulls():
    table = parse_csv("id,name,note\n1,Alice,\n2,Bob,NULL\n3,null,x\n", name="people")
    assert table.name == "people"
    assert table.columns == ["id", "name", "note"]
    assert table.rows == [["1", "Alice", None], ["2", "Bob", None], ["3", None, "x"]]


def test_quoted_commas_and_trimmed_cells():
    table = parse_csv('id , city\n1, "Hanoi, VN" \n', name="t")
    assert table.columns == ["id", "city"]
    assert table.rows == [["1", "Hanoi, VN"]]


def test_byte_order_mark_and_crlf():
    table = parse_csv("﻿id,name\r\n1,Alice\r\n", name="t")
    assert table.columns == ["id", "name"]
    assert table.rows == [["1", "Alice"]]


def test_blank_lines_are_skipped():
    assert parse_csv("a\n1\n\n2\n", name="t").rows == [["1"], ["2"]]


def test_ragged_row_names_table_and_line():
    with pytest.raises(CsvError, match=r"Table 'orders': line 3 has 3 cells, the header has 2"):
        parse_csv("a,b\n1,2\n1,2,3\n", name="orders")


def test_empty_file_is_an_error():
    with pytest.raises(CsvError, match="empty"):
        parse_csv("", name="t")


def test_missing_column_name_is_an_error():
    with pytest.raises(CsvError, match="column"):
        parse_csv("a,,c\n1,2,3\n", name="t")
