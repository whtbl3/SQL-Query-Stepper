# Spec 019: See the tables a query uses
Status: Draft · Intent: user request 2026-10-31 ("a place to click and see which tables
our query uses; the table panel only shows whole tables") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The tables panel lists every loaded table and shows each one whole. With five sample
tables loaded, I cannot tell at a glance which of them the query reads, which columns
of them it uses, or what a CTE / subquery name stands for, and I have to open tables one
by one and look for the columns myself.

## Outcome
After a run, a strip by the editor lists the tables the query reads (with their alias,
e.g. "customers c", "orders o", and CTEs / subqueries marked as such). Clicking one opens
its rows with the columns the query uses stressed and the rest dimmed; for a CTE or
subquery it goes to the step holding its rows. In the tables panel the tables the query
uses are marked, so the rest can be ignored.

## Users and scenarios
- Me, running the CTE example and seeing "customers c, big_orders b (CTE)" under the
  editor; clicking customers shows its 6 rows with customer_id and name stressed.
- Me, loading many tables and spotting the two the query uses in the panel.

## Acceptance criteria
- [ ] Given a run, then a strip by the editor lists each table the query reads, once per
      alias, in the order written, including tables read only inside CTEs or subqueries.
- [ ] Given a CTE or subquery name in the strip, then it is marked (CTE / subquery) and
      clicking it goes to the step holding its rows.
- [ ] Given I click a loaded table in the strip, then its rows open with the columns the
      query reads from it stressed (header and cells) and the other columns dimmed, and
      a line naming those columns.
- [ ] Given the tables panel after a run, then the tables the query uses are marked
      ("used") and the others are not.
- [ ] Given I edit the query, then the strip and marks stay those of the last run until
      I run again, and say so ("from the last run").
- [ ] Given a query error, then the strip and marks are cleared.

## Out of scope
- Showing which rows of a table the query ends up using (the FROM / JOIN / WHERE steps do
  that).
- Editing tables from the strip.

## Decisions that change
- None.

## Open questions
1. **Where the strip goes.** Recommended: under the editor, above the Run bar ("Tables in
   this query: …"), so it sits next to the SQL it describes.
2. **Which columns count as used.** Recommended: every column of that table the query
   names anywhere (SELECT, ON, WHERE, GROUP BY, ORDER BY, …), and all of them for `*`;
   DuckDB's binder decides, so aliases and unqualified names resolve as DuckDB does.
3. **Opening a table.** Recommended: the same dialog as "View rows" in the tables panel,
   with the used columns stressed.
