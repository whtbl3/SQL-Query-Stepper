# Plan 016: Split view for a correlated subquery
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
Frontend only: the steps for one outer row already hold everything needed. The block's
EACH ROW step has every outer row and its answer (computed by DuckDB); the step right
after the block (WHERE / HAVING) has each row's result and reason; the block's other
steps are the run for the chosen row.

**Play order (`timeline.ts`).** A block becomes: one overview entry (the EACH ROW step,
no row), then per outer row its inner steps and a closing entry (`beat: "answer"`, on the
last inner step). `positionOf` takes the beat into account; bar labels say "overview" /
"returns to row k". `answered(block, entry)`: rows before the marked row, plus the marked
row on its closing entry; none on the overview.

**Split view (new `CorrelatedView.tsx`).** Shown instead of the step body while the
current step is in a block:
- Left: the EACH ROW table (existing `DataTable`): the marked row chosen as today, the
  answer cell of rows not answered yet shown as "not run yet" (new `pendingCells` prop),
  and for WHERE / HAVING a "result" column (TRUE / FALSE / NULL, reason on hover) taken
  from the step after the block, filled for answered rows only. Clicking a row (not
  playing) goes to that row's first inner step.
- Right: a header ("subquery 1 for row 3: customer_id = 2"), the vertical step list (new
  `StepList.tsx`: circle in the clause colour, tick when done, current stressed, later
  numbered and grey, "6r" and a red / green change), then the current inner step's body
  (existing `StepBody`). The closing entry shows "returns 50 to row 3" (and its result in
  WHERE / HAVING) above the last step's body; the overview shows "runs once for each of
  the 6 rows (3 different inputs)" and the list all grey.
- A draggable divider (role separator, arrow keys), 40 / 60 by default; under 900 px the
  halves stack.

**App.** A `answer` flag next to `current` (set by `goTo` from the entry, cleared by any
other move); choosing an outer row goes to that row's first inner step.

## Files that change
- frontend: `timeline.ts` (+ tests), `CorrelatedView.tsx`, `StepList.tsx` (new),
  `DataTable.tsx` (`pendingCells`), `App.tsx`, `styles.css`; helpers for the left table
  and the closing text in `timeline.ts` / `stepView.ts` (+ tests).
- docs: project-spec §5 (UI), roadmap, spec status; notes in specs 010 and 015.

## Order of work
1. Play order with overview and closing entries, `answered`, left-table helpers
   (pending cells, result column), closing text; tests.
2. `StepList`, `CorrelatedView`, divider, stacking; App wiring; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- The step after the block lists rows in another order than the EACH ROW step → the
  result column is shown only when both have the same rows (same count, same outer
  values), otherwise left out.
- Rollback: branch-only until merged; no server change.

## Proof
- Criteria 2, 3, 5, 6, 7, 8: `timeline.test.ts` / `stepView.test.ts` (order, answered
  rows, result column, closing text, row choice target, skip).
- Criteria 1, 4, 9, 10: browser check by the user.

## Departures (during the build)
- Choosing an outer row (left half) goes to that row's first inner step, not to the EACH
  ROW step as in spec 010, so the right half shows the run at once.
- The result column marks rows not run yet with a dash ("pending" in the truth column).
