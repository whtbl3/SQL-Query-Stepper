# Plan 008: CTE steps (WITH)
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe (DuckDB 2.0, file access off): `CREATE TEMP TABLE "__cte_0_big" AS SELECT
ROW_NUMBER() OVER () AS __rid, * FROM (<body>) AS s(c, s)` works, keeps DuckDB's types and
applies a column list; temp tables show in SHOW TABLES and must be dropped. sqlglot:
`select.args["with_"]` holds `exp.CTE`s (`alias`, `alias.columns`, `this` = body);
`with_.args["recursive"]` marks RECURSIVE.

## Design (backend `backend/sqlstepper/cte.py` new; DuckDB computes every table)
1. **Materialise each CTE in order** as a temp table `__cte_<n>_<name>` (n unique per
   request) with a hidden `__rid` (its row number = "row #k of the CTE", decision 2), via
   the statement above. References to earlier CTEs inside later bodies and in the main
   query are rewritten on the AST to the temp name, keeping the CTE name as alias, so
   `big.cid` still resolves. A CTE body that is not a SELECT (UNION …) → unsupported.
2. **CTE step:** kind `cte`, label `WITH big`, columns/rows = the temp table ordered by
   `__rid`, statuses `added`, detail = `{name, steps: <the body's own steps, built by the
   same build_steps on the rewritten body>, reads: n, notes}`. Notes: "not used" when
   n = 0; "hides the loaded table big" when a loaded table has that name.
3. **Main query:** built by the existing pipeline on the rewritten SELECT (WITH removed);
   FROM / JOIN steps whose source is a CTE get the note "big is the CTE from step k".
4. **Display names:** every string in the returned steps (labels, SQL, reasons, notes,
   unmatched reasons) is rewritten from `__cte_<n>_big AS big` / `__cte_<n>_big big` /
   `__cte_<n>_big` to `big`, so internal names never show.
5. **Cleanup:** temp tables are dropped in a `finally`; `Engine.list_tables` and
   `_table_names` skip `__cte_` tables in any case.
6. `build_steps` = CTE steps + main steps; nested WITH inside a CTE body works through the
   same function (unique n per request).

## Files that change
- backend: `cte.py` (new), `steps.py` (`with_` allowed; entry point delegates to cte),
  `engine.py` (skip `__cte_` tables); tests `test_cte.py` (new), `test_api.py`, corpus
  `052…057` (chained, read twice, hides a table, column list, join + GROUP BY inside,
  window + ORDER BY/LIMIT inside).
- frontend: extract `StepBody.tsx` from `App.tsx` (the result body for one step: table /
  outline / window view, notes, unmatched list) so a CTE can show its own steps;
  `CteView.tsx` (new: summary "big: 2 rows, read 1 time", notes, the table, a toggle
  "Show the steps of big" that opens a small `Pipeline` + `StepBody`); `clause.ts` already
  maps `cte` → WITH; `api.ts` detail fields; `styles.css`.
- docs: project spec §5, roadmap item 8, spec 008 status.

**Departures from the approved plan (found when starting):**
- "A CTE named like a temp prefix is impossible" was wrong: only `__rid` is reserved.
  CTE names starting with `__` are now rejected explicitly.
- Row numbers: the temp table is filled from the CTE's own last step (rows in the order
  that step shows, values as DuckDB returned them, types from DESCRIBE of the body), not
  with ROW_NUMBER() OVER (), whose order is arbitrary. "row #k of the CTE" then matches
  what the CTE's steps show.

## Order of work
See tasks.md (T1–T5, each test first).

## Risks and rollback
- Temp tables leaking into the user's table list → dropped in `finally` and filtered out.
- A CTE named like a temp prefix is impossible (`__` names are reserved for tables already).
- Rollback: branch-only until merged; one commit per task.

## Verification
1. `make check` green, output pasted.
2. Private engine: `WITH big AS (SELECT * FROM orders WHERE amt > 15), totals AS (SELECT
   cid, SUM(amt) FROM big GROUP BY cid) SELECT * FROM totals` → steps WITH big, WITH
   totals, FROM totals, SELECT; nested steps inside each CTE; no `__cte_` anywhere; table
   list unchanged. User checks the nested pipeline in the browser.
