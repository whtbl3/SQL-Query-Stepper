# Plan 029: Say which table a column comes from
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- `meaning.owners`: SQLGlot's `qualify` (with the loaded tables' columns as schema, stars
  expanded) runs on a copy of the user's tree; each column keeps its place in the text,
  so the place maps to the table it was qualified with. Kept only for queries (SELECTs)
  with joins, and only when the qualifier is one source of that SELECT; the source's
  table name is used (`o` → `orders`; a CTE or a subquery by its name).
- `code()` words such a column as "`amount` of `orders`". The original tree is what
  the sentences read, so USING, stars and names stay as written; the steps are untouched.
- The map lives in a context variable for one call (requests run in threads).

## Departures
- None.

## Proof
- `test_meaning.py`: a join with unqualified columns names their tables in the WHERE
  sentence and the summary; alias-qualified columns, a one-table CTE body and USING keep
  their wording; a CTE source is named by the CTE; the corpus runs strictly with the
  schema.
