# Spec 015: Play a correlated subquery row by row
Status: Draft · Intent: user request 2026-10-31 ("the correlated part should also go row
by row") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A correlated subquery runs once for each outer row; that is the whole point of it. When
the steps play (spec 014), its steps play only once, for the outer row chosen (row 1 by
default), so the "once per row" never shows. To see it for row 2, 3, … I have to stop,
click each row in the EACH ROW step and press play again.

## Outcome
Playing goes through a correlated subquery for every outer row in turn: the EACH ROW
step with that row marked, then the subquery's steps for that row, then the next row,
and after the last row the query carries on. Back, forward and the progress bar move
along the same row-by-row timeline.

## Users and scenarios
- Me, watching an EXISTS subquery run for each customer and seeing which customers get
  no rows back.
- Me, checking a scalar subquery's value for each employee, row after row.
- Me, skipping the remaining rows once I have understood the pattern.

## Acceptance criteria
- [ ] Given a query with a correlated subquery, when playing reaches its EACH ROW step,
      then it plays, for each outer row in order: the EACH ROW step with that row marked,
      then the subquery's steps for that row; after the last row it continues with the
      step after the subquery.
- [ ] Given playing is on outer row k, then the pipeline group header and the player say
      which row it is (e.g. "outer row 3 of 6").
- [ ] Given forward on the subquery's last step for row k, then it goes to row k + 1's
      EACH ROW step; back on row k's EACH ROW step goes to row k − 1's last subquery step.
- [ ] Given the progress bar, then it shows the subquery's steps once per outer row, with
      a divider per row, and clicking any of them goes there (that row's steps).
- [ ] Given a "skip rows" control while inside the subquery, then it goes to the step
      after the subquery.
- [ ] Given two correlated subqueries, then each is played row by row when reached.
- [ ] Given changing rows while playing, then there is no visible wait between rows.
- [ ] Given I stop playing and click a row in the EACH ROW step, then it still shows that
      row's steps as today.

## Out of scope
- Showing several rows' runs side by side.
- Two levels of correlation (still unsupported).

## Decisions that change
- Spec 014 listed "playing every outer row in turn" as out of scope; this spec adds it.

## Open questions
1. **Many outer rows.** A table of 50 rows with 4 steps each is 200 steps. Recommended:
   every row is on the timeline; the "skip rows" control and the progress bar make it
   quick to leave. Alternative: only the first N rows (e.g. 10), then a note.
2. **Rows with the same outer values.** Recommended: play every row (it matches "once for
   each row"), and say on its EACH ROW step "same input as row #2, same answer".
   Alternative: play each distinct input once, as DuckDB computes it.
3. **The EACH ROW step for every row.** Recommended: yes, shown before each row's steps,
   with the row marked and its answer, so each run starts from "this row, this input".
