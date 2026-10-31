# Spec 023: A results grid like a SQL workbench's
Status: Implemented · Intent: user request 2026-10-31 ("lay it out like Snowflake's results;
make the scrollbars nicer and the experience better") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Step tables look like plain text tables: columns are told apart only by spacing and a
column's type is not shown. The scrollbars are the browser's default thick
bars, and tables nested in scrolling panes give scrollbars inside scrollbars.

## Outcome
Step tables read like a SQL workbench's results grid (the user's reference: Snowflake):
thin grid lines between columns and a header per column with a type icon (text, number,
date, true/false) and its name. A one-line bar above the grid says how many rows and
columns the table has. Scrollbars are thin and quiet, show more strongly on hover, and a
table no longer scrolls inside a pane that also scrolls when it can be avoided.

## Acceptance criteria
- [x] Given a step table, then columns are separated by thin grid lines, the header has
      a type icon and the name, and row numbers sit in a narrow first column.
- [x] Given a step, then a bar above its grid shows "11 rows · 4 columns" (and the rows
      removed, for steps that remove rows).
- [x] Given any scrollable area, then its scrollbar is thin, rounded, quiet on a dark or
      light theme, and stronger while pointed at.
- [x] Given a step table taller than the screen, then the page pane scrolls with the
      header kept in view, instead of the table scrolling inside the pane.
- [x] Given the tables shown beside a join, then they show all their rows up to a
      height, then scroll with the same thin scrollbar.
- [x] Given everything else in a step (reasons, status colours, highlights, motion),
      then it works as before.

## Out of scope
- Column profiles (top values, histograms) under the headers: not wanted (user,
  2026-10-31).
- Sorting or filtering by clicking a column header (it would hide what the step did).
- Charts and pivots of a step.

## Decisions that change
- None.

## Decisions (2026-10-31)
1. **No column profiles** (the user's answer).
2. **Fonts:** values keep the monospace font; headers use the interface font.

3. **Added 2026-10-31:** columns of step tables can be widened or narrowed by dragging a
   header's right edge (double-click gives the natural width). A results panel docked at
   the bottom was tried and withdrawn (not what the user meant). Instead, on the user's
   request for a recommendation: a short table's box reaches the bottom of the pane and
   its grid goes on below the last row as faint empty rows (stripes and lines, no row
   numbers), so the pane never looks blank.

## Open questions
- None.
