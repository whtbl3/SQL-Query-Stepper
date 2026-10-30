# Spec 005: Match colours for JOIN steps, column highlights for GROUP BY
Status: Implemented · Intent: user feedback on specs 002 and 004 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A join step shows the combined rows and a "from" column (`c #1 + o #2`), but I still have
to read numbers to see which row of one input paired with which row of the other. With
several joins this gets worse. In the GROUP BY outline, nothing shows which columns feed
which aggregate, so it is not obvious that SUM(p.amount) adds up the p.amount column.

## Outcome
Each join step shows its two inputs side by side above the result, coloured so that rows
that matched each other share a colour, and the result rows carry the same colour. In the
GROUP BY outline, each aggregate and the column it reads share a colour, and the grouping
key columns are highlighted.

## Users and scenarios
- Me, seeing at a glance that Alice's colour appears twice on the orders side and twice in
  the result, while Dan and order 5 stay grey.
- Me, stepping through three joins and seeing, at each step, how "rows so far" pair with
  the next table.
- Me, seeing in the GROUP BY outline that p.amount is the column SUM(p.amount) adds up.

## Acceptance criteria
- [x] Given a join step, when I view it, then above the result I see "rows so far" (the
      previous step's rows) and the joined table side by side.
- [x] Given rows that matched each other, then they share one colour in both inputs and in
      the result; rows that matched nothing are grey.
- [x] Given a row that matched several rows (Alice and two orders), then all of them share
      that row's colour.
- [x] Given a chain of joins, then every join step is coloured by its own matches.
- [x] Given I point at (or focus) a row in either input or the result, then that row and the
      rows it matched are emphasised and the rest fade.
- [x] Given more matching sets than colours, then colours repeat, and emphasis on hover
      still tells them apart.
- [x] Given a CROSS JOIN (or an ON condition true for every pair), then colouring is skipped
      with a note that every row pairs with every row.
- [x] Given the GROUP BY outline, then each aggregate's column and the member column it
      reads have the same colour, different per aggregate; COUNT(*) reads no column.
- [x] Given the GROUP BY outline, then the member columns used as grouping keys are
      highlighted in the GROUP BY colour.
- [x] Given light or dark theme, then every colour is readable on its background.

## Out of scope
- Lines or arrows drawn between rows.
- Colouring WHERE, HAVING or SELECT steps.

## Decisions that change
- Spec 002 decision 5 ("clicking to highlight sources is later"): this spec delivers it
  as colours plus hover emphasis.

## Decisions (agreed with the user, 2026-10-30)
1. **Join inputs** are shown side by side above the result ("rows so far" and the new
   table), coloured by match; the result rows carry the same colours.
2. **Multiple joins:** each join step is coloured by its own matches.
3. **GROUP BY:** one colour per aggregate, shared with the column it reads; keys in the
   GROUP BY colour.
4. **Which rows share a colour** is decided from the pairs DuckDB actually produced in the
   step (rows linked through matches share a colour), never re-derived from the condition.
5. **Changed 2026-10-30 after user review:** rows are not coloured until pointed at.
   Permanent row tints, then dots and key chips, were hard to read on both themes. Pointing
   at (or focusing) a row lights up that row and the rows it was paired with in all three
   tables (not its whole key group: the user confirmed the pair behaviour after briefly
   asking for key groups), with the key cells underlined in the row colour; the rest dim. Step SQL shows the
   user's query up to that step instead of the internal query.

## Open questions
- None.
