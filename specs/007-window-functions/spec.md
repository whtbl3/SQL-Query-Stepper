# Spec 007: Window function steps (and QUALIFY)
Status: Draft · Intent: roadmap item 7, intent decision "three layers" · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Window functions compute a value per row from a set of other rows, and that set is
invisible: which rows form the partition, in what order, and which of them are in the
frame for this row. The defaults surprise almost everyone: with ORDER BY the default
frame includes all rows tied with the current one, so a running total jumps for ties;
LAST_VALUE returns the current row's value instead of the partition's last; RANK,
DENSE_RANK and ROW_NUMBER disagree on ties; LAG and LEAD return NULL at the edges.
Today any query with a window function is rejected or shows no step for it.

## Outcome
After HAVING and before SELECT, each window function gets its own step in three
layers: the rows split into partitions, sorted inside each partition, and for a chosen
row its frame highlighted with the calculation that produced the value. QUALIFY then
filters on the results like WHERE.

## Users and scenarios
- Me, computing a running total and seeing why two tied rows get the same total.
- Me, ranking products per category and comparing RANK with ROW_NUMBER on ties.
- Me, using LAG to compare each month with the previous one, and seeing the NULL at the
  start of each partition.

## Acceptance criteria
- [ ] Given a query with window functions, then there is one step per window function,
      after FROM / JOIN / WHERE / GROUP BY / HAVING and before SELECT.
- [ ] Given a window step, then rows are shown grouped by partition (the PARTITION BY
      values named for each partition) and sorted by the window's ORDER BY inside it,
      with the function's result as a new column.
- [ ] Given I choose a row, then the rows in its frame are highlighted and the frame is
      described in words (e.g. "rows from the start of the partition to this row, plus the
      rows tied with it").
- [ ] Given an aggregate over a frame (SUM, AVG, COUNT, MIN, MAX), then the chosen row
      shows the calculation, e.g. "SUM = 5 + 10 + 20 + 20 = 55".
- [ ] Given ORDER BY without an explicit frame, then the step notes the default frame
      includes tied rows, and the tied rows are marked.
- [ ] Given ROW_NUMBER, RANK, DENSE_RANK, NTILE, PERCENT_RANK, CUME_DIST, then each row
      says how its number was given (e.g. "RANK 3: 2 rows come before; ties share a rank").
- [ ] Given LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE, then each row shows which row
      the value was taken from, or why it is NULL / the default.
- [ ] Given a named window (WINDOW w AS …) or several functions sharing a window, then
      each function still gets its own step, showing the resolved window.
- [ ] Given an aggregate used as a window function (SUM(x) OVER …), then it is computed
      over the frame of each row, not over a GROUP BY group, and the step says so.
- [ ] Given a window function over GROUP BY aggregates (SUM(SUM(amount)) OVER (),
      RANK() OVER (ORDER BY COUNT(*) DESC)), then the inner aggregate is computed in the
      GROUP BY step, the window step's rows are the groups (one per group, with that
      aggregate's value), and the calculation uses the group values, e.g.
      "SUM over all groups = 40 + 20 + 25 = 85".
- [ ] Given QUALIFY, then a QUALIFY step after the window steps lists every row with its
      TRUE / FALSE / NULL result and reason, like WHERE, with the hide switch.
- [ ] Given any window query in the correctness corpus, then the last step matches
      DuckDB (default frames with ties, ROWS frames, no ORDER BY, ranking with ties,
      LAG/LEAD defaults, LAST_VALUE, named windows, QUALIFY, windows over GROUP BY
      aggregates).

## Out of scope
- Window functions inside ORDER BY or inside another window's arguments.
- GROUPS frames and EXCLUDE clauses (rejected with a clear message).
- Window functions with FILTER or IGNORE NULLS (rejected with a clear message).

## Decisions that change
- None (implements the intent decision on window functions).

## Decisions (resolved open questions, 2026-10-30)
1. **Choosing a row:** hovering shows its frame; clicking pins it so the calculation can
   be read; the first row is pinned when the step opens.
2. **Partition layout:** like the GROUP BY outline, one header row per partition with its
   rows below; every row stays visible.
3. **QUALIFY** is included now, as a step after the window steps.
4. **Several functions on one window:** one step each; the step names the other
   functions that share the window.

## Open questions
- None.
