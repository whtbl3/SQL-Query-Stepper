# Intent: SQL Query Stepper
Author: koldbreaks@gmail.com · Date: 2026-10-30 · Status: approved

## Problem
When a SQL query returns a surprising result, it is hard to see *why*. The database only
shows the final table, not what happened at each logical step (FROM, JOIN, WHERE,
GROUP BY, ...). Subtle behaviour such as NULLs in join keys or in WHERE comparisons,
LEFT vs INNER JOIN, or how HAVING and window functions see rows, stays invisible.

## Users
One person (the author), on their own machine, learning and debugging SQL.

## Learning platform (added 2026-11-03, spec 040)
The Stepper becomes the core tool of a local course from Basic to Advanced SQL: three
courses (Basic, Intermediate, Advanced) of 50 lessons each, in sections, from the author's
outline; each lesson is a lesson, a quiz or a practice; each course also has a knowledge
map on the logical execution order. Every query opens in the Stepper and practice answers are checked against a reference query by
DuckDB. Progress stays in the browser. Advanced topics that are not SELECT (DDL, DML,
transactions, indexes, EXPLAIN) are taught as theory and quiz only; running them stays
out of scope.

## Desired outcome
A local web tool (localhost) where I:
1. Define small tables, either by pasting them as Markdown tables like
   `| customer_id | name |` or by loading a file.
2. Type a SELECT query.
3. Step through the query in logical execution order and see the intermediate table
   at each step: FROM, JOIN, WHERE, GROUP BY, HAVING, window functions, SELECT,
   DISTINCT, ORDER BY, LIMIT. CTEs and subqueries are stepped through as well.
4. At each step, see which rows were added, removed, matched or turned to NULL, and
   why (e.g. "NULL = 1 is not true, so the row is dropped").

## Out of scope
- Connecting to a real database server (Postgres, MySQL, ...).
- Running INSERT / UPDATE / DELETE and DDL. Only SELECT queries are run and visualized
  (they may be taught as theory and quiz, spec 040).
- Large data. Tables are small (tens to a few hundred rows); no performance tuning.
- Multiple users, sign-up and deployment. It runs on localhost for one learner: one local
  account signs in (spec 043, admin / admin unless `.env` says otherwise), needed only for
  Intermediate and Advanced lessons and the model's wording; the Stepper and Basic are open.

## Constraints
- Runs locally with a single command; no external services.
- Must support advanced SQL: all JOIN types, GROUP BY / HAVING, CTEs (incl. multiple
  CTEs), window functions, subqueries.

## Success measures
- **Correct:** for every supported query, the final step's result equals the result
  of a real SQL engine on the same data (checked by automated tests).
- **Explains why:** every step shows which rows entered or left, and the reason.
- **Fast to try:** paste tables + type a query → steps visible within a few seconds,
  no setup.

## Decisions
- **Reference dialect:** DuckDB. "Correct" means: same final result as DuckDB.
- **File loading:** CSV first. Other formats later, if ever.
- **Delivery in phases:** FROM / JOIN / WHERE → GROUP BY / HAVING → SELECT / ORDER BY /
  LIMIT → window functions → CTEs and subqueries.
- **Window functions:** one step per window function, in three layers: partition
  (rows colored by PARTITION BY), order (sorted inside each partition), frame (pick a
  row to highlight its frame and see the calculation, e.g. `SUM = 10 + 20 + 5 = 35`).
- **Correlated subqueries:** show the outer table; picking an outer row substitutes its
  values into the subquery and steps through it as a nested query; then show the
  resulting column for all outer rows.
- **CTEs and non-correlated subqueries:** each one's steps are a named group in the one
  pipeline, before the query that uses its result (changed 2026-10-30 after the review
  of spec 008: a collapsible nested pipeline hid the steps).

## Open questions
- Should each step highlight the SQL fragment it corresponds to in the editor?
