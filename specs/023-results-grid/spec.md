# Spec 023: A results grid like a SQL workbench's
Status: Draft · Intent: user request 2026-10-31 ("lay it out like Snowflake's results;
make the scrollbars nicer and the experience better") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Step tables look like plain text tables: columns are told apart only by spacing, a
column's type is not shown, and nothing says what a column holds at a glance (how many
distinct values, the range of numbers). The scrollbars are the browser's default thick
bars, and tables nested in scrolling panes give scrollbars inside scrollbars.

## Outcome
Step tables read like a SQL workbench's results grid (the user's reference: Snowflake):
thin grid lines between columns, a header per column with a type icon (text, number,
date, true/false) and its name, and under it a small profile of the column — for text
its most frequent values with their share and "+N more", for numbers a small histogram
with the minimum and maximum. A one-line bar above the grid says how many rows and
columns the table has. Scrollbars are thin and quiet, show more strongly on hover, and a
table no longer scrolls inside a pane that also scrolls when it can be avoided.

## Acceptance criteria
- [ ] Given a step table, then columns are separated by thin grid lines, the header has
      a type icon and the name, and row numbers sit in a narrow first column.
- [ ] Given the column profile is on, then a text column shows its two most frequent
      values with their share and "+N more", a number column a histogram (up to 12
      bars) with its minimum and maximum, a column of NULLs says so.
- [ ] Given the profile switch, then I can hide the profiles; my choice is remembered.
- [ ] Given a step, then a bar above its grid shows "11 rows · 4 columns" (and the rows
      removed, for steps that remove rows).
- [ ] Given any scrollable area, then its scrollbar is thin, rounded, quiet on a dark or
      light theme, and stronger while pointed at.
- [ ] Given a step table taller than the screen, then the page pane scrolls with the
      header kept in view, instead of the table scrolling inside the pane.
- [ ] Given the tables shown beside a join, then they show all their rows up to a
      height, then scroll with the same thin scrollbar.
- [ ] Given everything else in a step (reasons, status colours, highlights, motion),
      then it works as before.

## Out of scope
- Sorting or filtering by clicking a column header (it would hide what the step did).
- Charts and pivots of a step.

## Decisions that change
- None.

## Open questions
1. **Profile on by default.** Recommended: on for the step's main table, off for the
   small tables beside a join; one switch for all.
2. **Font of the cells.** Recommended: keep the monospace font for values (it lines up
   numbers and keeps the IDE look); headers in the interface font, like the reference.
3. **What the profile is computed from.** Recommended: the rows the step shows (removed
   rows left out), counted in the browser; it describes the table on screen, not the
   query, so it needs no work from DuckDB.
