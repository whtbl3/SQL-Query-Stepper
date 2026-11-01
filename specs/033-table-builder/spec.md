# Spec 033: Build a table by typing it
Status: Implemented · Intent: user request 2026-11-01 (enter a table's name, columns and
rows; how to give them types) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Tables come only from pasted Markdown or CSV files; a small table to try a query on has
to be written as Markdown first, and its types are always guessed (a code like 007
becomes the number 7).

## Acceptance criteria
- [x] "Build a table" in the Add tables dialog: a table name, columns with a name and a
      type, rows of cells; + adds a column or a row, × removes one.
- [x] Each column's type is Auto (the same guess as for Markdown and CSV, shown as
      "Auto · 123 / Abc / date …") or chosen: Integer, Decimal, Text, Date, Timestamp,
      True/False.
- [x] An empty cell is NULL; '' is an empty text.
- [x] A cell that does not fit its column's type is marked and named ("'2024-02-31' is
      not a date"); names must be valid and different; the table is added only then. The
      server checks again with the same rules.
- [x] Cells copied from a spreadsheet fill the grid from the cell pasted into; Enter goes
      down a row (adding one at the end).
- [x] A built table is remembered like the others and comes back after a restart.

## Out of scope
- Editing a table already loaded (later).

## Decisions (approved 2026-11-01)
1. Auto with an optional chosen type per column.
2. Creating new tables only, for now.
