# Plan 027: Predict, then reveal
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Frontend only: every answer is already in the step data DuckDB produced (row statuses,
  row counts, ORDER BY's links to the step before).
- `predict.ts` (pure, tested): `questionFor` (tick the surviving rows for WHERE, HAVING,
  QUALIFY, DISTINCT, LIMIT; a count for GROUP BY and JOIN; the first row for ORDER BY;
  nothing for the rest) and `check` (right or not, the rows guessed wrong, one sentence).
- `PredictCard`: the question in place of the step's table, with the rows to answer on
  (this step's rows to tick; for counts and ORDER BY the rows that go in, and a join's
  other table); Check and Show me. `PredictVerdict` under the step's header after.
- `StepBody` hides the summary, counts, legend and diagrams until answered; `DataTable`
  marks wrong rows; `Pipeline` shows "? rows" from the first unanswered question on;
  `PlayerBar` has the Predict switch (remembered) and the score; `App` keeps the verdicts,
  stops playing at a question, and starts over on a new run or switch.

## Departures
- A JOIN asks how many rows it makes (not which rows lose their match): one question
  per step, and the count is the part learners get wrong (duplicated rows).
- Past 50 rows a tick question becomes "how many rows does it keep?"; ORDER BY over more
  than 50 rows asks nothing.
- ORDER BY accepts the first row or any row equal to it in every column; a different row
  that ties only on the sort key counts as wrong (the order shown is DuckDB's).
- DISTINCT keeps the first copy of a row: ticking a later copy instead counts as wrong
  (its reason says "same as row #k").
- The score starts over whenever the steps are fetched again (a new run, or another
  outer row or round chosen).

## Proof
- `predict.test.ts` (questions per kind, the count fallback, checks); e2e: the GROUP BY
  question hides the table and the pipeline count, a right count, a WHERE with all rows
  ticked marks the three removed rows wrong, the score, the switch shows everything again.
