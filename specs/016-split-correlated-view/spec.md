# Spec 016: Split view for a correlated subquery
Status: Withdrawn · Intent: user request 2026-10-31 (redesign the row-by-row part, split the
screen in two) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

> Withdrawn 2026-10-31: built from a misreading of the request. The user meant the whole
> screen split in two with the SQL editor on the right (spec 017), not a split inside the
> step view. Implemented, merged and then reverted (revert of merge c6eba5a).

## Problem
Playing a correlated subquery row by row (spec 015) works but teaches it badly:
- when the subquery's own steps show, the outer rows disappear, so I must remember which
  row and which input the run is for;
- the EACH ROW table shows every row's answer from the start, before any run has
  happened, which gives the loop away;
- the EACH ROW step is shown again before every row with almost nothing new.

## Outcome
While I am in a correlated subquery, the step view splits in two. The left half keeps the
outer rows: the row being run is marked, and its answer (and, in WHERE / HAVING, the
comparison's result) fills in when its run ends, so the answers appear one row at a time.
The right half shows that run: a vertical list of the subquery's steps (done steps ticked
in their clause colour, the current one stressed, later ones numbered and grey, each with
its row count and change), and under it the current step's table as today.

## Users and scenarios
- Me, watching a "above the customer's average" query: row 3 is marked on the left, the
  right half filters to customer 2 and averages 50, then 50 appears in row 3's answer
  cell with "50 > 50 is FALSE".
- Me, pausing on row 4 and seeing at a glance which rows are done and what they got.

## Acceptance criteria
- [x] Given a step of a correlated subquery's block, then the view is split: outer rows on
      the left, the run for the marked row on the right.
- [x] Given the left half, then rows run so far show their answer, the marked row is the
      one running, and later rows show that they have not run yet.
- [x] Given a subquery used in WHERE or HAVING, then each answered row also shows the
      comparison's result (TRUE / FALSE / NULL) with its reason.
- [x] Given the right half, then it names the run ("subquery 1 for row 3: customer_id =
      2"), lists the subquery's steps vertically with done / current / later states and
      row counts, and shows the current step's table under the list.
- [x] Given a run's last step, then a closing beat shows the value returned to the row
      ("returns 50 to row 3") before the next row starts.
- [x] Given playing, then the block plays: once an overview (all outer rows, none run yet,
      "runs once for each row"), then for each row its steps and its closing beat; the
      EACH ROW step is no longer repeated before every row.
- [x] Given I click a row on the left (not playing), then the right half shows that row's
      run, and the rows before it show their answers.
- [x] Given "Skip rows" or the step after the block, then every row shows its answer.
- [x] Given a narrow window, then the halves stack (outer rows on top).
- [x] Given steps outside a correlated subquery, then the view is unchanged.

## Out of scope
- Icons for clauses and aggregate symbols (next spec).
- Using the vertical step list for the whole pipeline (possible later).

## Decisions that change
- Spec 015 decision 3 (show the EACH ROW step before every row) is replaced by the
  overview beat plus the always-visible left half.
- Spec 010: the EACH ROW table no longer shows every answer at once while stepping
  through rows; the answers are still all computed by DuckDB up front.

## Decisions (resolved open questions, 2026-10-31)
1. **Split ratio:** about 40 % outer rows, 60 % the run; the divider can be dragged.
2. **Vertical step list:** in the style of the example the user showed (a circle per step
   in its clause colour, ticked when done, the current step stressed, later steps
   numbered and grey, row count and change under each).
3. **Answers when not playing:** the same rule as playing: rows before the marked row are
   answered, the marked row once its run has ended.

## Open questions
- None.
