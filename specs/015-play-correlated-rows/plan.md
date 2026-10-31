# Plan 015: Play a correlated subquery row by row
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
Frontend only. The server already returns the steps for any choice of outer rows
(`outer_rows`, spec 010); a correlated subquery's block is its `per_row` step and the
steps after it with the same scope. The same SQL with other literals gives the same
step kinds, so a block has the same length for every row.

**Timeline (new `timeline.ts`, pure, tested).**
- `blocks(steps)`: per correlated subquery: number, first and end step, outer row count.
- `timeline(steps)`: the play order: every step once, except each block, repeated once
  per outer row: entries `{step, subquery?, row?}`.
- `positionOf(entries, steps, current)`: the entry for the shown step and the row shown
  (the block's `chosen`).
- `afterBlock(entries, t)`: the first entry after the block t is in ("skip rows").
- `sameInputAs(step, row)`: the first earlier row of a `per_row` step with the same outer
  values, for "same input as row #k, same answer".
- Bar segments: one per entry, a divider per row; past 400 entries, a block shows one
  segment per outer row instead of one per step.

**Moving (`App.tsx`).** Playing, back / forward, ← / →, Home / End and the progress bar
move along the timeline instead of the step list. Going to an entry whose row differs from
the row shown fetches the steps for that row (`runSteps(sql, {…outerRows, [n]: row})`),
then shows the entry's step. Fetched step lists are cached per choice for the run; while
playing, the next row is fetched ahead, so the switch has no visible wait (if it is not
ready, the timer waits for it). Clicking a step in the pipeline and clicking a row in the
EACH ROW step work as today; clicking a row stops playing as today, automatic row changes
do not.

**Showing the row.** Pipeline header "subquery 1 (WHERE), once per row: outer row 3 of 6";
the player shows "row 3 / 6" and a "Skip rows" button while inside a block; the EACH ROW
banner adds "same input as row #2, same answer" when it applies.

## Files that change
- frontend: `timeline.ts` + `timeline.test.ts` (new), `playback.ts` (segments from the
  timeline), `PlayerBar.tsx`, `App.tsx`, `Pipeline.tsx`, `StepBody.tsx`, `styles.css`.
- docs: project-spec §5 (UI), roadmap, spec status; spec 014 note.

## Order of work
1. `timeline.ts` with tests (blocks, timeline, position, skip, same input, collapsed bar).
2. App: move along the timeline, fetch + cache + prefetch rows; player row display and
   skip; pipeline header; same-input note; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- A refetch fails mid-play → stop playing and show the error as today.
- A block's length differs for another row (not expected) → the timeline is rebuilt from
  the new steps and the position found again by (subquery, row, offset).
- Many rows → the bar collapses blocks; the timeline itself is a small array.
- Rollback: branch-only until merged; no server change.

## Proof
- Criteria 1, 3, 4, 5, 6 (order, back / forward across rows, bar, skip, two subqueries):
  `timeline.test.ts`.
- Criterion 2, 7, 8 (row shown, no wait, manual row choice): code review + browser check.

## Departures (during the build)
- The progress-bar segments moved from `playback.ts` to `timeline.ts` (they follow the
  play order now); `playback.ts` keeps ticks, speeds and the announcement.
