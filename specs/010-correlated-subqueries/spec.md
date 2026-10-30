# Spec 010: Correlated subqueries
Status: Draft · Intent: roadmap item 10, intent decision "Correlated subqueries" · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A correlated subquery reads a column of the outer row, so it gives a different answer
for each outer row. Learners picture it as running once (like spec 009) and cannot see
which outer value went in, what the inner query did with it, or why one row passed and
another did not. Today such queries are rejected with "roadmap item 10".

## Outcome
The subquery's group sits in the pipeline right where the outer query needs it (e.g.
between FROM and WHERE), marked "per row". It first shows a table of every outer row
with the subquery's answer for that row. Choosing a row shows the subquery's own steps
for that row, with the outer value written into them ("o.customer_id = 3, from outer
row #2"). The step that uses the subquery then explains each row with that row's answer.

## Users and scenarios
- Me, using EXISTS to find customers with an order, and stepping through the inner
  query for a customer who has none.
- Me, keeping each employee whose salary is above their department's average, and
  seeing a different average for each department.
- Me, computing in SELECT the number of orders per customer with a correlated COUNT.

## Acceptance criteria
- [ ] Given a correlated subquery in WHERE, HAVING, QUALIFY or SELECT, then its group
      appears just before the step that uses it, labelled as running once per row.
- [ ] Given that group, then a first step lists every outer row with the outer values the
      subquery reads and its answer for that row (a value, a list, or a row count for
      EXISTS), and says how many distinct inputs it ran for.
- [ ] Given I choose an outer row, then the subquery's own steps for that row appear (all
      features of specs 001–009 inside), with the outer values shown in place.
- [ ] Given the step that uses the subquery, then each row's reason uses that row's
      answer (e.g. "EXISTS subquery 1 for this row is FALSE: it returns no rows";
      "salary 50 > subquery 1 = 62.5 is FALSE").
- [ ] Given a scalar correlated subquery returning more than one row for some outer row,
      then the error names the subquery and that outer row.
- [ ] Given a correlated subquery that also contains non-correlated subqueries or reads
      CTEs, then those work as in specs 008–009.
- [ ] Given any correlated query in the correctness corpus, then the last step matches
      DuckDB (EXISTS / NOT EXISTS, IN, scalar in WHERE and SELECT, ANY / ALL, NULL outer
      values, correlation through a join, inside a CTE).

## Out of scope
- A correlated subquery inside another correlated subquery that reads the outermost
  query (two levels); LATERAL and correlated subqueries in FROM / JOIN.
- Subqueries in ON, ORDER BY or GROUP BY (as spec 009).
- Showing how DuckDB actually runs it (it decorrelates into a join); we show the logical
  meaning: once per outer row.

## Decisions that change
- None (implements the intent decision on correlated subqueries; the group-in-pipeline
  layout follows the 008 review).

## Open questions (with my recommendation)
1. **Which outer row is shown before I choose one.** Recommend: the first outer row,
   with the choice visible in the group's header ("for outer row #1 — choose another in
   the table of answers"), so the steps are never empty. Alternative: nothing until I
   choose, with the steps greyed out.
2. **Where the group sits.** Recommend: just before the step that uses it, since it runs
   for each row at that point (unlike spec 009, which runs once and comes first).
3. **Size.** Recommend: run the subquery once per distinct combination of outer values,
   and refuse (with a clear message) above 200 distinct combinations, to stay fast.
