# Plan 003: WHERE step
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe (sqlglot 30 / DuckDB 2.0): top-level shapes are `exp.And`/`exp.Or` (flatten for
parts), `exp.Not` (wraps `NOT IN` too), `EQ/NEQ/GT/...`, `Is`, `In`, `Like`, `Between`,
`Exists`. DuckDB resolves `WHERE d > 2` against `SELECT x*2 AS d`; `x NOT IN (1, NULL)`
keeps no row; predicates can be evaluated as extra SELECT columns (TRUE/FALSE/NULL).

## Design (backend) — everything still computed by DuckDB (ADR 0001)
- **WHERE step query** = the previous step's query (join: `_so_far(...)` with all joins;
  single table: `SELECT *` with `__rid`) **without filtering**, plus hidden columns:
  `__where` (whole condition), `__part_<i>` (each top-level part), and for comparison
  parts `__part_<i>_l` / `__part_<i>_r` (operand values, for "'Cancelled' = 'Completed'").
  Status per row: `kept` when `__where` is TRUE, else `removed`.
- **Parts:** `And`/`Or` → flattened children with combinator `AND`/`OR`; `Not` → one
  part with combinator `NOT`; anything else → one part, no combinator.
- **SELECT aliases:** a WHERE column with no table qualifier whose name is not a column
  of any source but is a SELECT alias is replaced by the aliased expression in the step
  query only (the final SELECT runs the user's SQL unchanged); `detail.notes` gets
  `"d is x * 2 from SELECT"`. Source columns come from `SELECT * … LIMIT 0`, so table
  functions still hit DuckDB's file-access block.
- **Reasons** (`where.py`, pure functions over the fetched values):
  - kept → `the condition is TRUE` (compound: `TRUE AND TRUE is TRUE`).
  - comparison FALSE → `'Cancelled' = 'Completed' is FALSE`.
  - comparison NULL → `o.status is NULL, so the comparison is NULL, not TRUE`; for `<>`
    add `(NULL is unknown, not different)`; when the NULL column belongs to a source whose
    row id is NULL (outer-join padding) → `o.status is NULL (the join padded this row with
    NULL), so …`.
  - `NOT (x IN (…, NULL))` with a NULL literal in the list, result not TRUE →
    `the NOT IN list contains NULL, so NOT IN is never TRUE`.
  - anything else → `<part> is FALSE` / `<part> is NULL`.
  - compound → `TRUE AND NULL is NULL: <reason of the deciding part>` (AND: first FALSE,
    else first NULL; OR: first NULL when NULL, else first part; NOT: the inner reason).
- **Step fields:** `detail = {parts: [sql], combinator, part_values: [[TRUE|FALSE|NULL per
  part] per row], results: [...], notes: [...]}`; `reasons`, `sources`, `source_names` as
  for joins. Hidden `__where`/`__part*` columns are stripped like `__rid`.
- **Unsupported:** `Exists`, `In` with a query, any `Subquery` inside WHERE →
  `UnsupportedFeature("subquery in WHERE")`.

## Files that change
- `backend/sqlstepper/where.py` (new) — `split_parts`, `expand_aliases`,
  `where_columns(...)` (hidden projections), `explain_where(...)`.
- `backend/sqlstepper/steps.py` — allow `where`; insert the WHERE step after the last
  FROM/JOIN step for both paths; reuse `_so_far`, `_fetch`, `strip_rid`, `row_ids`.
- `backend/sqlstepper/engine.py` — hidden-column test covers `__where`/`__part`.
- `backend/tests/test_where.py` (new) — step order (single + join), results/statuses,
  each reason above, IS NULL never NULL, AND/OR/NOT parts, alias expansion + note, real
  column wins over alias, subquery unsupported.
- `backend/tests/corpus/013…019_*.sql` — comparison, NULL compare, `<>`, AND/OR/NOT,
  IN / NOT IN with NULL, LIKE/BETWEEN, LEFT JOIN + WHERE, alias in WHERE.
- `frontend/src/api.ts` — `WhereDetail` type.
- `frontend/src/stepView.ts` (new, + test) — `visibleRows(step, hideRemoved)`,
  `keptCount(step)`.
- `frontend/src/DataTable.tsx` — optional extra columns (part results + result) rendered
  as TRUE/FALSE/NULL badges before "why".
- `frontend/src/Pipeline.tsx` — bar/count use kept rows.
- `frontend/src/App.tsx`, `styles.css` — "Hide removed rows" switch on WHERE steps,
  alias notes, badge styles.
- Docs: `docs/project-spec.md` §5 implemented-so-far, `docs/roadmap.md` item 4.

## Order of work
See tasks.md (T1–T8, each test first).

## Risks and rollback
- Alias expansion could shadow a real column → only when no source has that column (DuckDB
  gives real columns precedence); tested.
- Evaluating parts separately can raise errors the whole condition would short-circuit
  (e.g. division by zero in one OR branch) → if the part query fails, retry with only
  `__where` and show parts as unavailable; tested with `1/0`.
- Rollback: branch-only, one commit per task.

## Proof (criterion → test)
step order single/join → test_where order tests · TRUE kept / FALSE+NULL removed →
statuses test · NULL comparison → reason test · IS NULL → results test · AND/OR/NOT →
parts + compound test · padded → LEFT JOIN test · NOT IN NULL → reason test · generic →
LIKE test · kept count → stepView.test · correctness → corpus 013–019.

## Verification
1. `make check` green, output pasted.
2. `make dev`: run `SELECT c.name, o.status FROM customers c LEFT JOIN orders o ON
   c.customer_id = o.customer_id WHERE o.status = 'Completed'` → FROM → LEFT JOIN → WHERE →
   SELECT; Dan struck through with the "padded" reason; toggle "Hide removed rows".
   User checks in the browser.
