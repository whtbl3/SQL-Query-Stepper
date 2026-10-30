# Plan 002: JOIN steps
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe results (sqlglot 30 / DuckDB 2.0): `exp.Join` has `side` (LEFT/RIGHT/FULL),
`kind` (INNER/OUTER/CROSS/SEMI/ANTI), `method` (NATURAL/ASOF/POSITIONAL), `on`,
`using`; plain `JOIN` = side '' kind '' with `on`; `FROM a, b` = no on/using → CROSS.
`this` is `exp.Table` (else Subquery/Lateral → unsupported). With `USING (k)` DuckDB
still accepts `a.k` and `b.k` separately, so qualified selects work.

## Design (backend)
Every table stays DuckDB-computed (ADR 0001); Python only builds queries and compares
row ids.

- **Sources.** For a query with joins, each source = `(alias_or_name, table, columns)`;
  columns from `DESCRIBE` (missing table → DuckDB error, kind `duckdb`).
- **"Table so far" query for step i** (i = 0 is FROM): `SELECT` each column as
  `alias.col AS "alias.col"` plus `alias.__rid AS "__rid_<i>"` for every source up to i,
  `FROM t0 [JOIN t1 ... JOIN ti]` (joins copied from the AST), `ORDER BY` the rid
  columns `NULLS LAST` for a stable display. When the query has joins, the FROM step
  uses the same qualified headers so all steps read alike.
- **Row status** in a join step: `matched` (new status) when the previous sources and the
  new source all have rids; `null_extended` when either side is all-NULL rids.
- **Sources per row:** `source_names` (aliases, step-level) + `sources` (rid list per row).
- **Unmatched rows** = previous-step rid tuples absent from the join step (left side) and
  new-table rids absent (right side), for INNER and the dropped side of LEFT/RIGHT.
  Returned in `detail.unmatched`: `{side, sources, columns, values, reason}`.
- **Reasons** (`reasons[]` per row and per unmatched row):
  - Equi-join (ON is `AND` of `col = col`, one column per side, or `USING`): matched →
    `c.customer_id = o.customer_id (1 = 1)`; repeated → append `1 of 2 matches for c #1`;
    key NULL → `cannot match: o.customer_id is NULL`; otherwise
    `no orders row has customer_id = 4`. Values read from the rows already fetched.
  - Other ON conditions → generic: `the ON condition was true` /
    `the ON condition was false or NULL for every orders row`.
  - CROSS → `every pair of rows`; padded rows → same text as the unmatched reason.
- **Final SELECT step:** user AST + `alias.__rid AS __rid_<i>` per source (instead of the
  single `__rid` that is ambiguous with joins); `strip_rid` drops every column whose name
  starts with `__rid`.
- **Unsupported:** NATURAL/ASOF/POSITIONAL (method), SEMI/ANTI (kind), Subquery/Lateral
  `this`, subquery in FROM → `UnsupportedFeature("NATURAL JOIN")` etc.

## Files that change
- `backend/sqlstepper/joins.py` (new) — `JoinSpec` (alias, table, join_type label,
  condition, equi key pairs or None), `parse_joins(select)`, `explain_join(...)` →
  statuses, reasons, sources, unmatched.
- `backend/sqlstepper/steps.py` — allow `joins`; build FROM + one step per join via
  `joins.py`; rid columns per source; `Step` gains `reasons`, `sources`, `source_names`,
  `detail` (defaults keep single-table output unchanged except `reasons`).
- `backend/sqlstepper/engine.py` — `strip_rid` drops `__rid*`; `columns_of(table)`.
- `backend/tests/conftest.py` — add `payments` fixture (order_id, amount) for a
  three-table chain.
- `backend/tests/corpus/004…011_*.sql` — inner, left, right, full, cross, comma, using,
  three-table chain, non-equi, aliases + column list.
- `backend/tests/test_joins.py` (new) — Dan/order 5 unmatched with exact reasons; LEFT
  pads Dan; RIGHT pads order 5; FULL both; CROSS 4×5; Alice repeated "1 of 2";
  sources; qualified headers with aliases; chain = one step per join; unsupported forms.
- `frontend/src/api.ts` — `Step` gets `reasons`, `sources`, `source_names`, `detail`;
  `RowStatus` gets `matched`.
- `frontend/src/clause.ts` (+ test) — join keyword from label (`LEFT JOIN`, `JOIN`…),
  `sourceLabel(names, rids)` → `c #1 + o #2`.
- `frontend/src/DataTable.tsx` — optional `reasons` and `sources` columns ("from",
  "why"); qualified header shows the alias prefix muted.
- `frontend/src/UnmatchedList.tsx` (new) — "Rows without a match" under the result.
- `frontend/src/App.tsx`, `styles.css` — wire it; legend text for `matched`.
- Docs: `docs/project-spec.md` §4/§5 (Step fields, statuses), `docs/roadmap.md` item 3.

## Order of work
See tasks.md (T1–T8, each test first).

## Risks and rollback
- Column-name collisions between `alias.col` and real columns containing dots → names are
  produced only by us and quoted; covered by aliases test.
- Large CROSS JOINs (1,000 × 1,000) → cap a step at 10,000 rows with a clear error;
  test included in T2.
- Reason texts depend on simple equi-join detection; anything else falls back to the
  generic text, never a wrong specific claim.
- Rollback: branch-only; each task is its own commit (`git revert`).

## Proof (criterion → test)
INNER/LEFT/RIGHT/FULL/CROSS → test_joins + corpus 004–008 · NULL key → test_joins
reasons · repeats → test_joins "1 of 2" · sources → test_joins sources · chain → corpus
010 + test_joins step count · same-name columns / aliases → test_joins headers ·
correctness → test_corpus (all) · unsupported → test_joins unsupported params.

## Verification
1. `make check` green, output pasted.
2. `make dev`, load customers + orders, run
   `SELECT c.name, o.status FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id`
   → steps FROM → LEFT JOIN → SELECT; Dan padded with reason; INNER version lists Dan and
   order 5 under "Rows without a match". User checks in the browser.
