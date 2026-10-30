# Spec 009: Non-correlated subqueries
Status: Draft · Intent: roadmap item 9, intent decision "CTEs and non-correlated subqueries" · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A subquery hides a whole query inside one expression or one table name. Learners do not
see what it returns (a table, a list of values, one value), that it runs once whatever
the outer rows are, or why `NOT IN` with a NULL in the list keeps no rows. Today any
query with a subquery is rejected.

## Outcome
Each non-correlated subquery's own steps appear in the pipeline as a group, like a CTE,
before the main query. Its last step says what it returns and to whom. The main query's
steps then use that result: a subquery in FROM / JOIN is read like a table; in WHERE,
HAVING or SELECT, each row's reason shows the value or the list put in its place
(e.g. "customer_id 3 IN (1, 2, 5) is FALSE").

## Users and scenarios
- Me, filtering orders above the average amount and seeing the average once, then each
  row compared with it.
- Me, using `NOT IN` against a list with a NULL and seeing why no row is kept.
- Me, ranking inside a derived table in FROM and filtering the rank outside.

## Acceptance criteria
- [ ] Given a subquery in FROM or JOIN, then its steps form a group named by its alias,
      and the FROM / JOIN step reads its rows like a CTE's.
- [ ] Given a scalar subquery (in WHERE, HAVING or SELECT), then its group ends by saying
      "returns one value: 25.5", and the reasons of the step that uses it show 25.5 in
      its place.
- [ ] Given a scalar subquery that returns no row, then its value is NULL and the step
      says so; given more than one row, then the error says which subquery and how many.
- [ ] Given IN / NOT IN with a subquery, then its group ends with the list of values, and
      each row's reason says whether its value is in the list; a NULL in the list makes
      NOT IN NULL for values not found, and the reason says that.
- [ ] Given EXISTS / NOT EXISTS with a non-correlated subquery, then the step says it is
      TRUE (or FALSE) for every row, because the subquery does not depend on the row.
- [ ] Given ANY / ALL with a subquery, then the reason names the list and the comparison
      (ALL over an empty list is TRUE, and the reason says so).
- [ ] Given several subqueries, or a subquery inside a subquery or a CTE, then each has
      its own group, in the order they appear, and nothing is computed twice.
- [ ] Given a correlated subquery, then it is rejected with a message that it comes with
      roadmap item 10.
- [ ] Given any subquery query in the correctness corpus, then the last step matches
      DuckDB (scalar in WHERE and SELECT, IN / NOT IN with NULLs, EXISTS, ANY / ALL,
      derived tables in FROM and JOIN, nested subqueries, subquery reading a CTE).

## Out of scope
- Correlated subqueries (roadmap item 10).
- Subqueries in JOIN ON, ORDER BY, GROUP BY or window clauses; LATERAL.
- Set operations (UNION …) inside a subquery.

## Decisions that change
- Intent "each is a collapsible nested pipeline": as for CTEs after the 008 review, a
  subquery's steps are steps of the one pipeline, grouped under its name.

## Open questions (with my recommendation)
1. **Where the group goes.** Recommend: all subquery groups before the main query (like
   CTEs), since a non-correlated subquery runs once and does not depend on outer rows.
   This also contrasts with item 10, where the subquery runs per outer row.
2. **Names of groups.** Recommend: the alias for FROM / JOIN subqueries; otherwise
   "subquery 1 (WHERE)", "subquery 2 (SELECT)", numbered in reading order.
3. **ANY / ALL / EXISTS.** Recommend: include them now (small cost, same machinery).
