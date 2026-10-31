# Spec 029: Say which table a column comes from
Status: Implemented · Intent: user request 2026-10-31 (use SQLGlot to make the meaning
clearer; the first of two proposals approved) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
In a query over several tables, a column written without its table ("amount") reads in
the Meaning panel as just `amount`: the reader has to work out which table holds it.

## Outcome
When a query reads more than one table, a column written without its table reads as
"`amount` of `orders`" in the summary and the step sentences. Columns written with
their table or alias stay as written; a query over one table stays as it is.

## Acceptance criteria
- [ ] Given a query over several tables (joins, CTEs), when a column is written without
      its table, then its sentences name the table it comes from (a loaded table, a CTE
      or a subquery's name).
- [ ] Given a column written with its table or alias, or a query over one table, then
      the wording does not change.
- [ ] Given a column whose table cannot be told apart (unknown or ambiguous), then it
      stays as written; nothing is guessed.
- [ ] The query that runs and its steps do not change; only the words do.

## Out of scope
- Following columns through CTEs and subqueries to their first table (the second
  proposal).

## Decisions that change
- None.

## Open questions
- None.
