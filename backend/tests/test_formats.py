"""The same data loaded as Markdown and as CSV must give identical tables (spec 001)."""

from sqlstepper.csvfile import parse_csv
from sqlstepper.engine import Engine
from sqlstepper.markdown import parse_markdown_tables

from .conftest import PRODUCTS_CSV

PRODUCTS_MARKDOWN = """
| product_id | name      | price | in_stock | released   |
|------------|-----------|-------|----------|------------|
| 1          | Pen, blue | 1.5   | true     | 2024-01-15 |
| 2          | Notebook  | 3     | false    | 2023-11-02 |
| 3          | Stapler   |       | TRUE     |            |
| 4          | Ruler     | 0.75  | NULL     | 2024-03-01 |
"""


def test_markdown_and_csv_give_identical_tables():
    engine = Engine()
    engine.load_tables(
        [parse_csv(PRODUCTS_CSV, "from_csv")]
        + parse_markdown_tables(PRODUCTS_MARKDOWN, default_name="from_md")
    )
    by_name = {t["name"]: t for t in engine.list_tables()}
    csv_table, md_table = by_name["from_csv"], by_name["from_md"]

    assert csv_table["types"] == ["BIGINT", "VARCHAR", "DOUBLE", "BOOLEAN", "DATE"]
    assert md_table["columns"] == csv_table["columns"]
    assert md_table["types"] == csv_table["types"]
    assert md_table["rows"] == csv_table["rows"]
