# Plan 021: WITH RECURSIVE, one iteration at a time
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
**Backend (new `recursive.py`, called from `cte.py`).** A CTE of WITH RECURSIVE whose body
is `starting part UNION [ALL] recursive part` and whose recursive part reads the CTE
once (in FROM / JOIN) is built as:
1. The starting part's steps (`build`, scope = the CTE's name). Its rows are round 0
   (made distinct under UNION).
2. Rounds, all computed by DuckDB (ADR 0001): a temp table holds the previous round's new
   rows with the CTE's column names and the starting part's types; the recursive part
   runs with its reference to the CTE pointed at that table; under UNION each produced
   row is checked against every row found so far (`IS NOT DISTINCT FROM`, so NULLs are
   equal) and against earlier rows of the same round; kept rows become the next input.
   Stop when a round adds nothing; refuse past 100 rounds or 10,000 rows.
3. An `iterations` step: every row of every round (round 0 first) with a `round` column,
   kept or removed ("already found in round k" / "same as row #j"), `detail.rounds` =
   per round `{round, read, added, dropped}`, `detail.chosen` (the round whose steps
   follow, default 1), `detail.cte`. Its kept rows are the CTE's table (`cte_result`, so
   the main query and other CTEs read it as today; spec 008).
4. The recursive part's steps for the chosen round, its reference pointed at that
   round's input (shown under the CTE's name, with the note "t here is the N rows round
   k−1 added").
- `POST /api/steps` takes `rounds: {"<cte name>": k}`, threaded like `outer_rows`.
- **SELECT without FROM** (e.g. `SELECT 1` as a starting part) becomes supported: one
  SELECT step with DuckDB's result (it was rejected before; tests that expected the
  rejection change with this spec).
- Two recursive references, a recursive CTE read by another recursive CTE, USING KEY →
  unsupported with a clear message.

**Frontend.** `iterations` gets a clause style ("ITERATIONS", subquery colour) and icon
(loop); its table uses the round band (like set operation sides) and a banner listing
the rounds ("round 0: 1 row · round 1: 2 rows · … · round 5: 0 rows, so it stops"); a
click on a row of round k ≥ 1 chooses round k. The play order (`timeline.ts`) treats an
iterations block like a correlated block: one pass of the recursive part's steps per
round, fetched with `rounds`. Pipeline title "WITH RECURSIVE t, round k of n".

## Files that change
- backend: `recursive.py` (new), `cte.py`, `steps.py` (no-FROM SELECT, `rounds`), `app.py`;
  tests `test_recursive.py` (new), corpus 096–101; tests expecting "SELECT without FROM"
  updated.
- frontend: `api.ts`, `clause.ts`, `icons.tsx`, `StepBody.tsx`, `stepView.ts`,
  `timeline.ts` (+ tests), `App.tsx`, `Pipeline.tsx`; one e2e test.
- docs: project-spec §5, roadmap, spec status.

## Order of work
1. SELECT without FROM; rounds and the iterations step; the CTE's table (+ corpus).
2. The chosen round's steps, `rounds` in the API, limits and errors.
3. Frontend view, choosing a round, playing rounds; e2e.
4. `make check`, `make e2e`, docs, merge.

## Risks and rollback
- Our rounds differ from DuckDB's recursive evaluation (types, UNION semantics) → the
  corpus compares the CTE's final rows with DuckDB's own result.
- Rollback: branch-only until merged; one commit per task.

## Proof
- Criteria 1, 2, 4, 5, 6: `test_recursive.py`; criterion 7: corpus.
- Criterion 3: `timeline.test.ts` + e2e.

## Departures (during the build)
- The play order repeats the iterations step with each round (as the EACH ROW step is
  repeated per outer row, spec 015); round 0 rows are not clickable (no recursive run).
- The sample employees table gained `manager_id`, with an org-chart example.
- Each round's produced rows are kept in a temp table once, so the checks and the kept
  rows read the same rows in the same order.
- After user review the iterations step grows round by round (`IterationsView`): a
  strip of rounds chooses a round and stays on the step; rows are grouped by round with
  the chosen round's input stressed and later rounds not run yet.
