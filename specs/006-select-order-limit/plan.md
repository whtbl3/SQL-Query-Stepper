# Plan 006: SELECT, DISTINCT, ORDER BY and LIMIT / OFFSET steps
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe (DuckDB 2.0 / sqlglot 30): NULLs sort last in ASC and DESC; DISTINCT and
PARTITION BY treat NULLs as equal; in ORDER BY a SELECT alias wins over a source column
of the same name; subquery column lists (`AS s(x, y)`) rename columns; LIMIT takes
expressions. sqlglot: `select.args["distinct"]` is `exp.Distinct` (`on` = Tuple for
DISTINCT ON); ORDER BY items are `exp.Ordered(this, desc, nulls_first)`, and
`nulls_first=False` is filled in by default, so only an explicit NULLS FIRST is visible.

## Design (backend, `backend/sqlstepper/tail.py` new) — all tables computed by DuckDB
1. **S0** = the user's SELECT without DISTINCT / ORDER BY / LIMIT / OFFSET (keeps FROM,
   JOINs, WHERE, GROUP BY, HAVING as written) plus hidden projections: row ids
   (`alias.__rid AS __rid_i`, or the `__rid`s a `*` brings) for plain queries, grouping
   keys `__gk_i` for grouped queries, and `__ord_i` for ORDER BY keys that are
   expressions over source columns.
2. **T** = `SELECT *, ROW_NUMBER() OVER (ORDER BY <ids> NULLS LAST) AS __pos FROM (S0) AS
   s(__out_0, …, hidden…)`: every output column gets a unique positional name, so `*`,
   duplicate names and odd headers are safe. Display names come from `S0 LIMIT 0`.
3. **SELECT step:** T's `__out_*` columns in `__pos` order; `detail.previous_rows` (row
   number in the previous step, found by row ids or by group keys) shown as "from #k";
   `detail.expressions` = `alias ← expression` per output column (null for plain columns
   and `*`).
4. **Key resolution** (ORDER BY and DISTINCT ON): position n → `__out_{n-1}`; an
   unqualified name equal to an output alias → that `__out_j` (alias wins); an expression
   equal to a SELECT expression → that `__out_j`; anything else → hidden `__ord_i` from S0.
5. **DISTINCT step:** over T, `ROW_NUMBER()` and `FIRST_VALUE(__pos)` over `PARTITION BY`
   all `__out_*` (or the DISTINCT ON keys, ordered by the ORDER BY keys then `__pos`).
   Rank 1 → kept; others removed with "same as row #k" (DISTINCT ON: "row #k comes first
   for the same <keys>"). Note when NULLs were merged: "DISTINCT treats NULLs as equal,
   unlike WHERE".
6. **ORDER BY step:** over the kept rows, `ROW_NUMBER() OVER (ORDER BY keys…, __pos)`,
   `COUNT(*) OVER (PARTITION BY keys)` (> 1 → tie) and `DENSE_RANK() OVER (ORDER BY keys)`
   (tie group). Rows in new order; `detail.previous_rows` ("was #k"), `ties`,
   `tie_groups`, `key_columns` (output columns that are keys), `extra` = sort keys that are
   not selected (header + values). Note on NULL placement when a key has NULLs and
   NULLS FIRST was not written.
7. **LIMIT/OFFSET step:** limit/offset evaluated by DuckDB (`SELECT <expr>`); rows of the
   previous step in order, each "skipped by OFFSET" / "kept" / "beyond LIMIT"; notes:
   no ORDER BY → "which rows are kept is not guaranteed"; a tie group crossing the LIMIT or
   OFFSET boundary → "rows #a and #b tie on <keys>; LIMIT keeps one of them arbitrarily".
   Percent LIMIT → `UnsupportedFeature`.
8. `steps.py` replaces `_final_select` / `_grouped_final` / the last `_run_step` with the
   tail steps; `_shown_sql` adds DISTINCT / ORDER BY / LIMIT progressively; hidden-column
   prefixes (`__out_`, `__pos`, `__ord_`, `__gk_`, …) join `is_hidden`.

## Files that change
- backend: `tail.py` (new), `steps.py`, `engine.py`; tests `test_tail_select.py`,
  `test_distinct.py`, `test_order_by.py`, `test_limit.py` (new), `test_corpus.py` (kept
  rows only; exact order when ORDER BY), corpus `032…041` (tie-free data for ordered
  checks), `test_api.py`, `test_step_sql.py`.
- frontend: `api.ts` (detail fields), `DataTable.tsx` (`extraColumns`, `columnNotes`
  under headers, `markedColumns` for sort keys), `stepView.ts` (+ test: `filtersRows`
  covers DISTINCT and LIMIT; helpers for "from #k" / "was #k · tie"), `App.tsx`,
  `styles.css`.
- docs: project spec §5, roadmap item 6, spec 006 status.

## Order of work
See tasks.md (T1–T8, each test first).

## Risks and rollback
- Ties make DuckDB's own order differ from ours legitimately → corpus queries with ORDER BY
  use tie-free data for exact comparison; tie behaviour is covered by unit tests instead.
- Window functions in the user's SELECT stay out of scope (roadmap 7); they will run inside
  S0 unchanged, without a step of their own.
- Rollback: branch-only until merged; one commit per task.

## Verification
1. `make check` green, output pasted.
2. `make dev`: `SELECT DISTINCT name, price * 2 AS p2 FROM t ORDER BY p2 DESC LIMIT 3`
   on a table with duplicates, NULLs and a tie at the cut → steps FROM → SELECT → DISTINCT →
   ORDER BY → LIMIT with the notes above. User checks in the browser.
