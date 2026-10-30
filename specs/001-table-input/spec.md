# Spec 001: Table input (several Markdown tables + CSV upload)
Status: Implemented · Intent: roadmap item 2 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The skeleton loads one Markdown table at a time, typed by hand under a name field. Real
practice data comes as several related tables (e.g. `customers` and `orders`), often
pasted together with the table name written above each one, or as CSV files. Loaded
tables are not visible in the UI, so it is hard to know what a query will run against.

## Outcome
The user can get all the tables for an exercise into the tool in one action, from a
paste or from CSV files, and always see which tables exist, their columns, types and rows.

## Users and scenarios
- Me, pasting the two tables from an exercise (name line, then Markdown table, twice)
  and querying them right away.
- Me, dragging in one or more CSV exports and querying them.
- Me, fixing a typo in a table and loading it again under the same name.

## Acceptance criteria
- [x] Given a paste with a name line above each of two Markdown tables, when I load it,
      then both tables exist under those names with all their rows.
- [x] Given a paste with one Markdown table and no name line, when I load it, then the
      table gets the name typed in the name field.
- [x] Given a CSV file with a header row, when I upload it, then a table named after the
      file (without extension) exists with the same rows; I can change the name first.
- [x] Given the same data as Markdown and as CSV, when both are loaded, then the two
      tables have identical column types and values.
- [x] Given cells that are empty or `NULL` (any case), in Markdown or CSV, when loaded,
      then they are SQL NULL and are shown as NULL.
- [x] Given columns of whole numbers, decimals, `true`/`false`, `YYYY-MM-DD` dates or
      anything else, when loaded, then they get integer, decimal, boolean, date or text
      type; a column with any value that doesn't fit becomes text.
- [x] Given a table name that already exists, when I load a new one with that name,
      then it replaces the old table, and I am told it was replaced.
- [x] Given loaded tables, when I look at the tables panel, then I see every table with
      its columns, types and rows, and can delete any of them.
- [x] Given a malformed input (ragged row, missing header, duplicate column, invalid
      name, file too large), when I load it, then nothing is loaded and the message says
      which table and which line is wrong.
- [x] Given loaded tables, when the server restarts (e.g. code reload) and I run a
      query or refresh the page, then the browser re-sends the remembered tables and the
      same tables are available again without any action from me.
- [x] Given a query on any loaded table, when it runs, then the result still matches
      DuckDB on the same data (correctness corpus extended with CSV-loaded tables).

## Out of scope
- Other file formats (JSON, Excel, Parquet).
- Editing single cells in the UI; edit the source and reload instead.
- Server-side persistence on disk (the browser remembers tables instead, see Decisions).
- Choosing column types by hand.

## Decisions that change
- None. Project spec already lists Markdown + CSV and inferred types. This spec makes
  inference explicit (adds boolean and date) and replaces "types inferred by DuckDB"
  with "same rules for Markdown and CSV".
- Project spec "Persistence: none in v1" stays true for the server; the browser now
  remembers loaded tables and restores them.

## Decisions (resolved open questions, 2026-10-30)
1. **Type inference:** our own rules for both Markdown and CSV, so the same data always
   gives the same table. DuckDB's CSV sniffer is not used for types.
2. **Paste format:** a line with only a name (optionally `#`-prefixed or ending in `:`)
   followed by a Markdown table; blank lines between tables are optional.
3. **Size limit:** 1 MB per paste or file, 1,000 rows per table; larger input is rejected.
4. **Restart:** the browser remembers what was loaded and re-sends it when it finds the
   server empty. No files on the server.
5. **The text `NULL` as a real string:** not supported for now.

## Open questions
- None.
