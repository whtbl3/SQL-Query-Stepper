# Spec 019: See the tables a query uses
Status: Implemented · Intent: user request 2026-10-31 ("a place to click and see which tables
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
- [x] Given a run, then a strip by the editor lists each table the query reads, once per
      alias, in the order written, including tables read only inside CTEs or subqueries.
- [x] Given a CTE or subquery name in the strip, then it is marked (CTE / subquery) and
      clicking it goes to the step holding its rows.
- [x] Given I click a loaded table in the strip, then its rows open with the columns the
      query reads from it stressed (header and cells) and the other columns dimmed, and
      a line naming those columns.
- [x] Given the tables panel after a run, then the tables the query uses are marked
      ("used") and the others are not.
- [x] Given I edit the query, then the strip and marks stay those of the last run until
      I run again, and say so ("from the last run").
- [x] Given a query error, then the strip and marks are cleared.

## Out of scope
- Showing which rows of a table the query ends up using (the FROM / JOIN / WHERE steps do
  that).
- Editing tables from the strip.

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-31)
0. **Changed 2026-10-31 after user review:** the strip of chips under the editor, the
   tabbed dialog and the used / not used column tags were more than the need ("which of
   the tables on the left does my query use?") and repeated tables (one chip per alias,
   CTEs that are not on the left). They are removed. The tables panel now lists the
   tables the last run read first, under "Used by this query" ("Used by the last run"
   after an edit), each once with its aliases and a bar, and the other tables below,
   faded. Decisions 1–3 below are replaced by this.
1. **Strip placement:** under the editor, above the Run bar.
2. **Used columns:** every column of the table named anywhere in the query, all of them
   for `*`; aliases and unqualified names resolved against the loaded tables' columns.
3. **Opening a table:** the "View rows" dialog of the tables panel, used columns stressed.

## Open questions
- None.
