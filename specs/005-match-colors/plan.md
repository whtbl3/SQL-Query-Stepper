# Plan 005: Match colours for JOIN steps, column highlights for GROUP BY
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

## Design
**Which rows share a colour (backend, from DuckDB's actual pairs — spec decision 4).**
Pure `match_groups(before_rids, right_rids, after_rids, statuses)` in
`backend/sqlstepper/joins.py`: union-find over nodes `L(left rid tuple)` and `R(right rid)`;
every `matched` result row links its left and right node. Components are numbered in
order of first appearance (left rows, then right rows). Unmatched nodes → `None`; padded
result rows → `None`. `colorable = False` when matched rows = |left| × |right| (> 0), i.e.
every row pairs with every row (CROSS JOIN, ON always true), with a note.

**Join step detail additions** (`_run_join_queries` in `backend/sqlstepper/steps.py`):
`right = {columns, rows, rids}` (the joined table, already fetched by `_source_table`),
`match = {left: [...] per previous-step row, right: [...] per right row, result: [...]}`,
`colorable`, and `notes` for the no-colour case. "Rows so far" = the previous step,
which the frontend already has (`steps[current - 1]`).

**GROUP BY columns.** `columns_read(expr, member_columns)` in
`backend/sqlstepper/grouping.py`: each `exp.Column` in an expression → the member column
it names (`o.customer_id` exact; unqualified `amount` → `amount` or a unique `*.amount`).
`detail.key_columns` (from keys) and `detail.aggregate_columns[j]` (from each aggregate's
argument; `[]` for COUNT(*)).

**Frontend.**
- Palette: 8 match hues `--match-0…7` and 6 aggregate hues `--agg-0…5`, separate values
  for dark and light themes, used as tints via `color-mix` so text stays readable.
- `frontend/src/matchColors.ts` (+ test): `matchColor(group)` → CSS var or null;
  `columnRoles(memberColumns, keyColumns, aggregateColumns)` → per member column
  `{role: "key" | "aggregate" | null, aggregate?: j}`.
- `DataTable.tsx`: optional `rowGroups`, `activeGroup`, `onRowHover` → row colour bar +
  tint, emphasis/fade while hovering or focusing a row.
- `frontend/src/JoinInputs.tsx` (new): "Rows so far" and the joined table side by side,
  same colouring and shared hover state; note when not colourable.
- `GroupOutline.tsx`: tint key columns in the GROUP BY colour and each aggregate's column
  and the member column it reads in that aggregate's hue (headers and cells).
- `App.tsx` wires JoinInputs above the result for join steps; one `activeGroup` state.

## Files that change
- backend: `joins.py`, `steps.py`, `grouping.py`; tests `test_match_groups.py` (new),
  `test_join_steps.py`, `test_group_steps.py`, `test_api.py`.
- frontend: `api.ts`, `matchColors.ts` (+ test), `DataTable.tsx`, `JoinInputs.tsx` (new),
  `GroupOutline.tsx`, `App.tsx`, `styles.css`.
- docs: spec 005 status, `docs/project-spec.md` §5 (join/group detail fields).

**Departure from the approved plan:** hover emphasis follows the hovered row's own
pairs (from `sources`), not its whole colour group, so the spec's "that row and the rows
it matched" also holds for many-to-many joins. `DataTable` takes a row predicate instead
of `activeGroup`.

## Order of work
See tasks.md (T1–T7, each test first).

## Risks and rollback
- Many-to-many or non-equi joins can link most rows into one colour; that is the truth of
  the step, and hover still isolates a row's own pairs.
- Colour alone is not the only signal: the "from" column and hover emphasis remain (also
  needed for colour-blind readers).
- Rollback: branch-only until merged; one commit per task.

## Verification
1. `make check` green, output pasted.
2. `make dev`: `SELECT * FROM customers c LEFT JOIN orders o ON c.customer_id =
   o.customer_id JOIN payments p ON o.order_id = p.order_id` → join steps 1 and 2 show
   inputs side by side with shared colours; Dan/order 5 grey; hover a row. Then the
   GROUP BY query from spec 004 → p.amount and SUM(p.amount) share a colour, key column
   highlighted. User checks in the browser, both themes.
