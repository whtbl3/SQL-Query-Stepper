# Spec 004: GROUP BY and HAVING steps
Status: Implemented · Intent: roadmap item 5 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Grouping is where many rows become few, and the jump is hard to follow: which rows went
into which group, why COUNT(*) and COUNT(column) differ, why a SUM is NULL instead of 0,
why rows with a NULL key end up together, why an aggregate over no rows still returns one
row but a grouped one returns none, and which groups HAVING threw away. Today any query
with GROUP BY, HAVING or an aggregate is rejected.

## Outcome
After FROM / JOIN / WHERE, a GROUP BY step shows how the rows fall into groups and one
row per group with every aggregate the query uses, each with its calculation. A HAVING
step then shows every group with its TRUE / FALSE / NULL result, like the WHERE step.

## Users and scenarios
- Me, counting orders per customer and seeing the NULL-customer order form its own group.
- Me, comparing COUNT(*) with COUNT(amount) on rows where amount is sometimes NULL.
- Me, adding HAVING COUNT(*) > 1 and seeing which customers were dropped and why.

## Acceptance criteria
- [x] Given a query with GROUP BY, when I run it, then a GROUP BY step follows the last
      FROM / JOIN / WHERE step and has one row per group, in a stable order.
- [x] Given the GROUP BY step, then I can see which rows of the previous step belong to
      each group (by row number and by their values).
- [x] Given rows whose grouping key is NULL, then they form one group, and the step says
      that NULL keys are grouped together.
- [x] Given each aggregate used in SELECT or HAVING, then the group row shows its value and
      its calculation, e.g. "SUM(amount) = 10 + 5 = 15", "COUNT(amount) = 1 (1 NULL
      skipped)", "SUM(amount) is NULL: every value is NULL".
- [x] Given COUNT(*) next to COUNT(column), then the difference is explained by the NULLs
      skipped.
- [x] Given aggregates without GROUP BY, then the whole input is one group; given that
      input is empty, there is still one row, and the step says why (with GROUP BY over
      empty input there are no groups, and the step says that too).
- [x] Given HAVING, then a HAVING step lists every group with its result and reason (same
      rules as WHERE, including NULL), keeps only TRUE groups, and has the same "Hide
      removed rows" switch.
- [x] Given aliases and GROUP BY ALL as DuckDB allows them, then they work and the step
      names the grouping expressions it used.
- [x] Given DISTINCT aggregates and FILTER clauses, then values are shown and the
      calculation says which values were counted.
- [x] Given a selected column that is neither grouped nor aggregated, then DuckDB's own
      error is shown, with a one-line hint about why.
- [x] Given any grouping query in the correctness corpus, then the last step matches
      DuckDB (NULL keys, COUNT(*) vs COUNT(col), all-NULL SUM, no GROUP BY, empty input,
      HAVING, aliases, GROUP BY ALL, after a JOIN and a WHERE).

## Out of scope
- ROLLUP, CUBE, GROUPING SETS (rejected with a clear message).
- Window functions (roadmap item 7); DISTINCT, ORDER BY, LIMIT (item 6).
- Subqueries inside aggregates or HAVING.

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-30)
1. **Groups** are shown as an outline, like grouped rows in a spreadsheet: each group's row
   (key values and aggregates with their calculations) followed by its member rows, which
   show what they pass to each aggregate. Groups collapse one by one or all at once
   ("Groups only" / "Groups and rows"). Changed 2026-10-30 at the user's request; it was
   "one row per group, expand to see members".
2. **Calculations** list up to 10 values ("10 + 5 + … + 7 = 120, 25 values"), then
   summarize.
3. **GROUP BY ALL and alias grouping** are supported as in DuckDB; the step shows the
   resolved grouping expressions ("GROUP BY ALL → customer_id").
4. **Written calculations** for COUNT, SUM, AVG, MIN, MAX (with DISTINCT and FILTER);
   other aggregates show their value and input values only.
5. **Added 2026-10-30 after user review:** every member row shows what it passes to each
   aggregate (1 for COUNT(*)), and for FILTER whether it passed ("filtered out" if not), so
   "kept 1 of 3" points at the rows. Each aggregate header says where the query uses it
   ("→ deliveries, on_time_pct, HAVING", aliases as mono chips, full wording in a tooltip).
   Colour sits only in the headers. This also
   fixed "kept 0 of N" for COUNT(*) FILTER, which counted no inputs.

## Open questions
- None.
