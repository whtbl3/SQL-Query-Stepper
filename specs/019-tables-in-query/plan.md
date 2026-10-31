# Plan 019: See the tables a query uses
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
**Backend (new `sources.py`).** `tables_used(sql, columns_of)`: parse the user's query,
qualify it with sqlglot against the loaded tables' columns (aliases and unqualified
names resolved, `*` expanded; probe: a CTE's `SELECT *` lists every column, an
unqualified `name` resolves to `c`), then walk its scopes: each source is
`{name, alias, kind: "table" | "cte" | "subquery", columns}` (columns: the ones that
scope reads through that alias), in written order (by position in the text), one entry
per table and alias. Qualifying failures (an unusual query) fall back to the list
without columns: never an error. `POST /api/steps` adds `tables` to its response; the
steps are unchanged. Plain metadata about the user's query: no data is read.

**Frontend.**
- `api.ts`: `runQuery(sql, outerRows)` → `{steps, tables}`; `runSteps` stays (steps only,
  used for other outer rows).
- New `QueryTables.tsx`: the strip under the editor, above the Run bar: "Tables in this
  query:" then a chip per entry ("customers c", "big_orders b · CTE"), and "from the last
  run" while the text has been edited. A table chip opens the existing "View rows" dialog
  with the used columns stressed (`DataTable` gets `dimmedColumns`; the header of used
  columns marked) and a line "This query reads: customer_id, name". A CTE / subquery chip
  goes to the step holding its rows.
- `TablesPanel`: a "used" mark on the tables of the last run.
- `App.tsx`: keeps the last run's `tables`; cleared on a query error.

## Files that change
- backend: `sources.py` (new), `app.py`; tests `test_sources.py` (new), `test_api.py`.
- frontend: `api.ts`, `QueryTables.tsx` (new), `DataTable.tsx`, `TablesPanel.tsx`,
  `App.tsx`, `styles.css`; a pure helper for chip labels / used column indexes + test.
- docs: project-spec §5 (API, UI), roadmap, spec status.

## Order of work
1. `tables_used` with tests (plain, aliases, unqualified, `*`, CTE, derived table,
   subquery in WHERE, set operation, self-join, fallback) and the API field.
2. Strip, dialog stress, panel marks, stale note; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- sqlglot resolves a column differently from DuckDB in a corner case → only the stress in
  the dialog is off; steps and results are untouched. Tests cover the common forms.
- Rollback: branch-only until merged; the API change is additive.

## Proof
- Criteria 1, 2 (list, kinds, order), 3 (columns): `test_sources.py`, `test_api.py`.
- Criteria 3–6 (dialog, panel, stale, cleared): frontend helper test + browser check.

## Departures (during the build)
- A subquery's entry has no alias of its own (its name is its alias).
- The tables panel fades the names of tables the last run did not read, besides the
  "used" mark on the others.
