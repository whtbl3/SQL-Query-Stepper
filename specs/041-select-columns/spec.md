# Spec 041: A picture of the SELECT step
Status: Implemented · Intent: chat 2026-11-03 ("hiển thị SELECT trực quan hơn") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Every step that changes rows has a picture (spec 024), but SELECT has none: its step shows
only the result table and where each row came from. What SELECT does to the columns is
invisible: which columns of the step before were kept, which were dropped, which new
columns were computed and from what, and which were renamed. Learners in the Basic course
meet SELECT first, so this is the step they most need to see.

## Outcome
Above the SELECT step's table, a diagram of the columns: the columns the step receives on
the left, the columns it returns on the right, a line from each column read to each column
it feeds. And a switch in the table to show the dropped columns beside the kept ones.

## Acceptance criteria
- [x] Given a SELECT step, then a column diagram shows every column of the step before it
      and every column SELECT returns, in their order.
- [x] Given a column that is selected as it is, then a line joins it to its output column,
      in the SELECT clause colour.
- [x] Given a column that is not selected, then it is shown faded and labelled "not selected".
- [x] Given a computed column (an expression, a function, a CASE), then its output shows the
      expression and lines from every column it reads; one with no column read (a constant)
      says so.
- [x] Given a renamed column (an alias), then its output shows the new name and the column
      it came from.
- [x] Given SELECT *, then every column is joined to itself, none faded.
- [x] Given I point at a column on either side, then the columns joined to it and the same
      column in the table below are lit; given I click it, the lighting stays until I click
      again.
- [x] Given "Show dropped columns" in the SELECT table, then the columns not selected appear
      in the table, faded and struck through, after the selected ones; off by default, the
      choice remembered like the other table switches.
- [x] Given a SELECT after GROUP BY or a window, then the diagram's left side is that step's
      columns (group keys, aggregates, window values).
- [x] Given SELECT inside a CTE or a subquery, then its step has the same diagram.
- [x] Given more than 12 columns on a side, then the diagram stays readable (it scrolls
      inside its own box, the lines kept).
- [x] Given the diagrams switch (spec 024) is off, then this diagram is hidden too.
- [x] Given a screen reader, then the diagram has a text summary ("3 of 5 columns selected,
      1 computed: total from price and qty").
- [x] Which columns each output reads is taken from the query's parsed form, never by
      matching names in the browser; the table values still come from DuckDB.

## Out of scope
- A picture for DISTINCT, ORDER BY or LIMIT (they have their own views).
- Editing the query from the diagram.
- Showing the values of an expression row by row in the diagram (the table already does).

## Decisions that change
- None. ADR 0001 holds: the rows are DuckDB's; the column lineage is read from the AST,
  as the step's other details are.

## Resolved questions (2026-11-03, as recommended)
1. The diagram sits above the table, like the other diagrams, under the same switch.
2. A column used only in WHERE or ORDER BY is plain "not selected".
3. A star with extras: the star's columns joined to themselves, the extra ones computed.
4. In a lesson the diagram stays, its sides narrower; it scrolls sideways only if a name
   cannot shorten.
