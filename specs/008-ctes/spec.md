# Spec 008: CTE steps (WITH)
Status: Implemented · Intent: roadmap item 8, intent decision "CTEs as nested pipelines" · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A query with WITH is really several queries: each CTE computes a table, later CTEs and the
main query read it by name. Learners lose track of what each name holds at the point it
is used, and of the order things happen. Today any query with WITH is rejected.

## Outcome
Each CTE's own steps (FROM, JOIN, WHERE, GROUP BY, … as for any query) appear in the
pipeline under its name, in the order written, before the main query's steps; the last
of them holds the CTE's table. The main query then reads that
name like a table, and its steps say when a source is a CTE.

## Users and scenarios
- Me, splitting "filter big orders" and "total per customer" into two CTEs and checking
  each one's rows before the final join.
- Me, reusing one CTE twice (a self-join) and seeing it is computed once.

## Acceptance criteria
- [x] Given WITH and one or more CTEs, then each CTE's steps form a group, in written order,
      before the main query's steps.
- [x] Given a CTE, then its own steps appear in the pipeline under its name and work like
      the steps of any query (all features of specs 001–007 inside a CTE); its last step
      says its rows are the CTE's table.
- [x] Given a CTE that reads an earlier CTE, then its FROM/JOIN step names that CTE as the
      source and shows the earlier CTE's rows.
- [x] Given the main query reads a CTE, then its FROM/JOIN steps say the source is a CTE
      (not a loaded table) and show its rows.
- [x] Given a CTE with a column list (name(a, b)), then its table uses those column names.
- [x] Given a CTE read more than once, then it is computed once and its step says how many
      times it is read.
- [x] Given a CTE with the same name as a loaded table, then the CTE is used, and the step
      notes that it hides the table of the same name.
- [x] Given a CTE that is never read, then its step still appears, marked "not used".
- [x] Given any CTE query in the correctness corpus, then the last step matches DuckDB
      (chained CTEs, a CTE read twice, a CTE hiding a table, column lists, CTEs with joins,
      GROUP BY, windows and ORDER BY/LIMIT inside).

## Out of scope
- WITH RECURSIVE (rejected with a clear message; possible later with a per-iteration view).
- MATERIALIZED / NOT MATERIALIZED hints (accepted; they do not change results).
- Subqueries (roadmap items 9–10).

## Decisions that change
- None (implements the intent decision on CTEs).

## Decisions (resolved open questions, 2026-10-30)
1. **A CTE's own steps** are steps of the one pipeline, grouped under "WITH name", before
   the main query's group. Changed 2026-10-30 after user review: a single CTE box that
   opened a nested pipeline hid WHERE's removed rows and GROUP BY's groups, looked like a
   different tool, and did not show which CTE reads which. Each group now says which CTEs
   it reads (a link to the step holding that CTE's rows); the last step of a CTE says its
   rows are the CTE's table and who reads it.
2. **Row numbers** of a CTE's rows, when the main query reads it, are the CTE's own row
   numbers (row #k of the CTE), so "from" links stay meaningful.

## Open questions
- None.
