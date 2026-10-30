# Spec 007: Window function steps (and QUALIFY)
Status: Implemented · Intent: roadmap item 7, intent decision "three layers" · Author: koldbreaks@gmail.com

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
- [x] Given a query with window functions, then there is one step per window function,
      after FROM / JOIN / WHERE / GROUP BY / HAVING and before SELECT.
- [x] Given a window step, then rows are shown grouped by partition (the PARTITION BY
      values named for each partition) and sorted by the window's ORDER BY inside it,
      with the function's result as a new column.
- [x] Given I choose a row, then the rows in its frame are highlighted and the frame is
      described in words (e.g. "rows from the start of the partition to this row, plus the
      rows tied with it").
- [x] Given an aggregate over a frame (SUM, AVG, COUNT, MIN, MAX), then the chosen row
      shows the calculation, e.g. "SUM = 5 + 10 + 20 + 20 = 55".
- [x] Given ORDER BY without an explicit frame, then the step notes the default frame
      includes tied rows, and the tied rows are marked.
- [x] Given ROW_NUMBER, RANK, DENSE_RANK, NTILE, PERCENT_RANK, CUME_DIST, then each row
      says how its number was given (e.g. "RANK 3: 2 rows come before; ties share a rank").
- [x] Given LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE, then each row shows which row
      the value was taken from, or why it is NULL / the default.
- [x] Given a named window (WINDOW w AS …) or several functions sharing a window, then
      each function still gets its own step, showing the resolved window.
- [x] Given QUALIFY, then a QUALIFY step after the window steps lists every row with its
      TRUE / FALSE / NULL result and reason, like WHERE, with the hide switch.
- [x] Given any window query in the correctness corpus, then the last step matches
      DuckDB (default frames with ties, ROWS frames, no ORDER BY, ranking with ties,
      LAG/LEAD defaults, LAST_VALUE, named windows, QUALIFY, after GROUP BY).

## Out of scope
- Window functions inside ORDER BY or inside another window's arguments.
- GROUPS frames and EXCLUDE clauses (rejected with a clear message).
- Window functions with FILTER or IGNORE NULLS (rejected with a clear message).
- Later (user's call, 2026-10-30): window steps for grouped queries, i.e. windows over
  GROUP BY rows or aggregates (SUM(SUM(x)) OVER (), RANK() OVER (ORDER BY COUNT(*))).
  Until then such queries still give the correct result, computed inside the SELECT step;
  the corpus checks that result.

## Decisions that change
- None (implements the intent decision on window functions).

## Decisions (resolved open questions, 2026-10-30)
1. **Choosing a row:** hovering shows its frame; clicking pins it so the calculation can
   be read. Changed 2026-10-30 after user review: no row is pinned when the step opens
   (a pinned first row looked like it meant something).
2. **Partition layout:** changed 2026-10-30 after user review. Partition header rows made
   the step look like GROUP BY and hid the point of windows (6 rows in, 6 rows out). Rows
   now stay in one table, ordered by partition and window order; a band at the left and a
   thin rule mark partitions; new columns are tagged "new" and set apart from source
   columns; a sentence above the table says rows in = rows out.
3. **QUALIFY** is included now, as a step after the window steps.
4. **Several functions on one window:** changed 2026-10-30 after user review: one step per
   window (as DuckDB computes it), labelled by the window, one new column per function
   named by the function, and one explanation line per function for the chosen row.

## Open questions
- None.
