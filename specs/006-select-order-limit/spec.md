# Spec 006: SELECT, DISTINCT, ORDER BY and LIMIT / OFFSET steps
Status: Implemented · Intent: roadmap item 6 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The last clauses of a query are where results get their final shape, and each hides a
surprise: SELECT computes new values per row; DISTINCT treats NULLs as equal although
WHERE never does; ORDER BY can sort by columns that are not selected, puts NULLs last in
DuckDB even when sorting descending (unlike PostgreSQL), and leaves rows with equal keys
in no particular order; LIMIT without ORDER BY returns arbitrary rows, and a LIMIT that
cuts through tied rows picks among them arbitrarily. Today SELECT is only the final result,
and DISTINCT, ORDER BY, LIMIT and OFFSET are rejected.

## Outcome
After the earlier steps, the query continues with a SELECT step (the output columns
computed for every row), then DISTINCT, ORDER BY and LIMIT / OFFSET steps when the query
has them, each showing which rows it kept, removed or moved, and why.

## Users and scenarios
- Me, seeing how `price * 2 AS p2` is computed for each row before anything is sorted.
- Me, learning that DISTINCT keeps one NULL while WHERE `x = NULL` keeps none.
- Me, finding out why my "top 3" query returned a different third row each time (ties).

## Acceptance criteria
- [x] Given any query, then the steps follow the logical order FROM → JOIN → WHERE →
      GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT/OFFSET, skipping absent ones.
- [x] Given the SELECT step, then each output column says what it is computed from
      (alias ← expression), and each row links to the row of the previous step it came from.
- [x] Given DISTINCT, then duplicates are shown struck through with "same as row #k", and
      NULLs count as equal, with a note that DISTINCT treats NULLs as equal unlike WHERE.
- [x] Given DISTINCT ON, then only the first row per key (in ORDER BY order) is kept, and
      the others say which row was kept instead.
- [x] Given ORDER BY, then rows appear in sorted order with their previous position, the
      sort keys are visible (also keys that are not selected, aliases and positions), and
      rows tied on all keys are marked as tied.
- [x] Given NULLs in a sort key, then they appear where DuckDB puts them, and the step
      notes that DuckDB puts NULLs last in both directions unless NULLS FIRST is written.
- [x] Given LIMIT and/or OFFSET, then every row of the previous step is listed with
      "skipped by OFFSET", "kept" or "beyond LIMIT".
- [x] Given LIMIT without ORDER BY, then the step warns that which rows are returned is
      not guaranteed.
- [x] Given a LIMIT that cuts through tied rows, then the step warns that the choice
      among the tied rows is arbitrary.
- [x] Given the "Hide removed rows" switch, then it works for DISTINCT and LIMIT too.
- [x] Given any query in the correctness corpus, then the last step matches DuckDB: the
      same rows, and with ORDER BY, in an order DuckDB accepts (sorted by the keys).

## Out of scope
- Window functions in SELECT or ORDER BY (roadmap item 7); QUALIFY.
- UNION / INTERSECT / EXCEPT; FETCH FIRST / PERCENT and SAMPLE.

## Decisions that change
- The final step is no longer "the query as written" but the last clause's step; its rows
  must still match DuckDB (project spec correctness rule).

## Decisions (resolved open questions, 2026-10-30)
1. **SELECT step:** headers show `alias ← expression`; cells show values only.
2. **Removed rows in DISTINCT and LIMIT** are struck through in the table with their
   reason, like WHERE, with the same "Hide removed rows" switch.
3. **ORDER BY view:** rows in their new order with a "was #k" column, sort key columns
   marked under the header in the ORDER BY colour, and a "tie" marker on tied rows.
4. **LIMIT without ORDER BY** runs as in DuckDB, with a warning; it is not refused.

## Open questions
- None.
