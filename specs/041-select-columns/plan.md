# Plan 041 — A picture of the SELECT step

## Context
Spec `specs/041-select-columns/spec.md` (Approved 2026-11-03): the SELECT step shows only its
result table, so learners cannot see which columns were kept, dropped, computed or renamed.
Add a column diagram above the table (inputs left, outputs right, a line per column read),
pointing/clicking lights joined columns and the same column in the table, and a "Show
dropped columns" switch in the table. Lineage comes from the parsed query in the backend
(ADR 0001: rows stay DuckDB's). Branch `feat/041-select-columns` (off `feat/040`).

Probed today (real step data): the step before SELECT names its columns `c.name`,
`o.amount` after a join; `SUM(salary)`, `COUNT(*)` after GROUP BY; `RANK()` after a window;
plain names after FROM. `expressions_shown()` (`backend/sqlstepper/tail.py:176`) gives
`alias ← expr` only for aliased expressions and nothing for `*`.

## Backend
- New `backend/sqlstepper/lineage.py`: `column_lineage(select, inputs) -> list[Lineage]`,
  one per output column, `Lineage = {reads: list[int], kind: "same" | "renamed" |
  "computed" | "constant", expression: str | None}`, computed on the sqlglot AST:
  - `*` / `t.*` expand to the input columns (all, or those of `t.`), each `same`.
  - An expression whose text (alias removed, `OVER (…)` removed as `expressions_shown`
    does) equals an input column, case-insensitive (`SUM(salary)`, `RANK()`, `c.name`):
    reads that column; `same` if the output name equals the input's name (without its
    `alias.` prefix), else `renamed`.
  - Otherwise every `exp.Column` in it resolves to an input: `t.n` → `t.n`; `n` → `n`,
    else the one input ending in `.n`; `computed` with the expression text, or `constant`
    when it reads none.
  - Raises nothing: a column it cannot resolve is left out of `reads` (the picture stays
    honest by showing fewer lines, never wrong ones).
- `_select_step` (`backend/sqlstepper/steps.py:213`) adds `detail.columns_in`
  (`previous.columns`) and `detail.lineage`. Same function serves CTEs and subqueries.
- Tests `backend/tests/test_lineage.py`: plain, alias, computed (two reads), constant,
  function, star, `t.*`, star with extras, after JOIN (qualified and unqualified), after
  GROUP BY (key, aggregate aliased and not), after a window, inside a CTE; plus one API
  test that the SELECT step carries both fields.

## Frontend
- `frontend/src/api.ts`: `StepDetail.columns_in?: string[]`, `lineage?: Lineage[]`.
- `frontend/src/columnDiagram.ts` (pure, vitest): layout of the diagram from the step:
  left items (input name, kept | dropped), right items (output name, kind, expression),
  edges `[from, to]`; `litBy(point)` → lit inputs and outputs for a pointed column; text
  summary ("3 of 5 columns selected, 1 computed: total from price and qty").
- `frontend/src/ColumnDiagram.tsx`: two lists of fixed-height rows with an SVG between
  them, so line ends need no measuring (row i at a known y); kept lines in
  `--clause-select`, dropped inputs faded with "not selected", computed outputs show their
  expression; pointer and keyboard (buttons) light columns, a click pins, a second click
  unpins; `aria-label` with the summary; its box scrolls past 12 rows.
- `frontend/src/StepBody.tsx`: render it for `step.kind === "select"` when `detail.lineage`
  exists, inside the existing `.diagrams` slot and under the existing Diagram switch
  (`readDiagrams`). Add the "Show dropped columns" switch (like "Hide removed rows") for
  SELECT, remembered with `theme.ts`-style storage (`sqlstepper.dropped-columns`).
- `frontend/src/DataTable.tsx`: two optional props, `litColumns?: number[]` (class `lit` on
  those header and body cells) and `extraColumns` items gaining `dropped?: boolean` (class
  `dropped`: faded, struck through). Dropped values come from the previous step's rows via
  `detail.previous_rows` (`#k` → row k), never recomputed; a row without one shows blank.
- Styles in `frontend/src/styles.css` with tokens only; motion `transform`/`opacity`;
  reduced-motion respected.

## Files
- Create: `backend/sqlstepper/lineage.py`, `backend/tests/test_lineage.py`,
  `frontend/src/columnDiagram.ts`, `frontend/src/columnDiagram.test.ts`,
  `frontend/src/ColumnDiagram.tsx`.
- Edit: `backend/sqlstepper/steps.py` (`_select_step`), `frontend/src/{api.ts, StepBody.tsx,
  DataTable.tsx, theme.ts, styles.css}`, `frontend/e2e/layout.spec.ts` (new tests only),
  `docs/project-spec.md`, `docs/roadmap.md`, `specs/041-select-columns/{plan,tasks}.md`.

## Tasks (tests first)
1. `test_lineage.py` → `lineage.py` → wire into `_select_step` (+ API test).
2. `columnDiagram.test.ts` → `columnDiagram.ts`.
3. `ColumnDiagram.tsx` + StepBody wiring under the Diagram switch; DataTable `litColumns`.
4. "Show dropped columns": DataTable `dropped` extra columns, storage, switch.
5. e2e: the diagram on a JOIN example's SELECT (kept / dropped / computed), pointing lights
   the table column, the switch shows dropped columns struck through, Diagram off hides it;
   in a lesson (basic-04) it fits the embedded Stepper.
6. Screenshots (sandbox and lesson, 1440 and 1280), `make check`, `make e2e`, docs.

## Risks and rollback
- Lineage on unusual SQL (nested CTE columns, `USING`, quoted names): unresolved columns
  just draw no line; covered by tests on the cases above. Rollback: drop the two detail
  fields; the frontend renders nothing without `lineage`.
- Layout tests (43) on the sandbox: the diagram adds height above the SELECT table; checked
  by running `make e2e` (they test the pipeline, tables and panes, not this slot).
- Each task is its own commit; revert per commit.

## Verification
`make check` and `make e2e` pasted; screenshots of the diagram in the sandbox (JOIN example,
GROUP BY example) and in lesson basic-04 at 1440 and 1280; report what changed and what not.

## Departures from the plan
- The diagram has its own side labels ("Columns in", "SELECT returns"), sticky in its box.
- The lesson-fit e2e measures with reduced motion: the step's slide-in moves the card 48px
  sideways while it plays (it was so before this feature).
