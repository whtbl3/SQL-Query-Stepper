# Plan 004: GROUP BY and HAVING steps
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe (sqlglot 30 / DuckDB 2.0): `exp.Group` has `expressions` or `all=True`; positional
keys are int literals; ROLLUP/CUBE/GROUPING SETS appear as their own nodes in
`expressions`; aggregates are `exp.AggFunc` (`list(x)` → `ArrayAgg`), and
`SUM(b) FILTER (WHERE …)` is `exp.Filter(this=Sum)`. DuckDB: COUNT(col) skips NULL;
SUM of all-NULL is NULL; NULL keys form one group; aggregates without GROUP BY over 0
rows → 1 row, with GROUP BY → 0 rows; `list(x ORDER BY …)` gives group membership.

## Design (backend) — DuckDB computes groups, members and aggregates (ADR 0001)
- **Grouping spec** (`grouping.py`): `keys` resolved from GROUP BY — column/expression
  as written; position `1` → the 1st SELECT expression; SELECT alias (not a source
  column) → its expression; `ALL` → every SELECT expression without an aggregate.
  `aggregates` = unique aggregate expressions (Filter-wrapped included) found in SELECT
  and HAVING. A query is grouped if it has GROUP BY or any aggregate. Label:
  `GROUP BY customer_id`, `GROUP BY ALL → customer_id`, or `no GROUP BY: all rows are
  one group`.
- **Group query** (one DuckDB query, same FROM/JOINs, WHERE with aliases expanded):
  `SELECT key AS "<key sql>", agg AS "<agg sql>", list(<row id(s)> ORDER BY …) AS
  __members, list(<arg> ORDER BY …) [FILTER (…)] AS __in_<j> … GROUP BY keys ORDER BY
  keys NULLS LAST`. Row ids: `__rid` (single table) or `[a.__rid, b.__rid, …]` (joins).
- **Members:** each group's member ids are matched to the previous step's rows
  (by row ids) → `detail.members[g] = [{row: <row number in previous step>, values}]`,
  `detail.member_columns` = previous step columns.
- **Calculations** (Python formats DuckDB's inputs and results; never recomputes):
  `COUNT(*) = 2 rows`; `COUNT(amount) = 1 (1 NULL skipped)`;
  `COUNT(DISTINCT x) = 2: 10, 5`; `SUM = 10 + 5 = 15 (1 NULL skipped)`;
  `SUM is NULL: every value is NULL` / `: no rows`; `AVG = (10 + 5) / 2 = 7.5`;
  `MIN of 10, 5 = 5`; more than 10 inputs → `10 + 5 + … + 7 = 120 (25 values)`;
  FILTER → `(FILTER kept 2 of 3 rows)`; other aggregates → `values: …`.
  `detail.calculations[g][j]`.
- **Notes** (`detail.notes`): `NULL keys are grouped together` when a key is NULL;
  `no GROUP BY: all rows form one group`; empty input without GROUP BY →
  `no rows reached this step; without GROUP BY an aggregate still returns one row
  (COUNT is 0, SUM is NULL)`; with GROUP BY → `no rows, so there are no groups`.
- **HAVING step:** reuse the WHERE machinery (`_where_step` generalised to take the
  condition, kind and label) with the group query as base; aliases in HAVING expanded;
  groups have no row ids, so no "padded" notes.
- **Final SELECT for grouped queries:** run the user's SQL with `ORDER BY ALL NULLS LAST`
  appended for a stable order and no row-id columns (they would break GROUP BY).
- **Errors:** ROLLUP/CUBE/GROUPING SETS → `UnsupportedFeature`. DuckDB's "must appear in
  the GROUP BY clause" error gets a hint: `Every selected column must be in GROUP BY or
  inside an aggregate such as COUNT or MAX.`
- Hidden columns `__members` / `__in_*` join the `is_hidden` list.

## Files that change
- `backend/sqlstepper/grouping.py` (new) — `GroupingSpec`, `parse_grouping`,
  `group_query`, `calculation(...)`, notes.
- `backend/sqlstepper/steps.py` — allow `group`/`having`; group + having steps for both
  paths; generalise `_where_step`; grouped final SELECT.
- `backend/sqlstepper/engine.py` — hidden columns; `backend/sqlstepper/app.py` — hint.
- `backend/tests/test_grouping_parse.py`, `test_group_steps.py`, `test_having.py` (new);
  `test_api.py`; corpus `022…031`: NULL keys, COUNT(*) vs COUNT(col), all-NULL SUM,
  no GROUP BY, empty input ×2, HAVING, alias/position/ALL, DISTINCT + FILTER,
  after JOIN + WHERE.
- `frontend/src/api.ts` — group detail types.
- `frontend/src/DataTable.tsx` — `cellNotes` (calculation under a value) and expandable
  `details` rows.
- `frontend/src/GroupMembers.tsx` (new) — member rows of one group.
- `frontend/src/stepView.ts` (+ test) — HAVING uses truth columns and the hide switch.
- `frontend/src/App.tsx`, `styles.css` — wire it.
- Docs: project spec §5, roadmap item 5.

## Order of work
See tasks.md (T1–T9, each test first).

## Risks and rollback
- Matching members to the previous step relies on row ids; grouped queries keep row ids
  through FROM/JOIN/WHERE already (tested for joins with padded rows).
- Large groups: `list()` per group is bounded by the 10,000-row step limit.
- `ORDER BY ALL` on the final SELECT changes only display order (corpus compares
  multisets).
- Rollback: branch-only until merged; one commit per task.

## Verification
1. `make check` green, output pasted.
2. `make dev`: run `SELECT o.customer_id, COUNT(*), COUNT(p.amount), SUM(p.amount)
   FROM orders o LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id
   HAVING COUNT(*) > 1` → FROM → LEFT JOIN → GROUP BY → HAVING → SELECT; NULL group noted;
   calculations visible; expand a group. User checks in the browser.
