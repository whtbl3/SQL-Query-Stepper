# Spec 024: A diagram for each step
Status: Draft · Intent: user request 2026-10-31 ("each SQL step as a picture": Venn for
joins and set operations, a sieve for WHERE, baskets for GROUP BY, lanes for windows,
a Venn of values for IN / EXISTS) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Every step is a table with reasons. That is exact, but the shape of what happened (which
rows paired up, how many fell through a filter and why, how rows gathered into groups,
how a window splits rows into lanes) has to be read row by row. A small picture drawn
from the step's own data would show it at a glance, before reading the table.

## Outcome
Above the table of the steps that change rows, a small diagram drawn from that step's
data (the numbers DuckDB already returned): it shows the step's idea and the actual rows
as chips, and clicking a part of it filters the table below to the rows of that part.

## Acceptance criteria
- [ ] Given a JOIN step, then a Venn of the two inputs by the join key shows the rows that
      matched (pairs) in the middle and the rows without a match on each side, the kept
      regions shaded for the join type (INNER: middle; LEFT: left + middle; RIGHT; FULL:
      all); CROSS shows a grid of pairs instead.
- [ ] Given a WHERE, HAVING or QUALIFY step, then a sieve with three compartments (TRUE
      passes; FALSE and NULL are removed) holds each row as a chip, NULL apart from FALSE.
- [ ] Given a GROUP BY step, then each group is a basket holding its member rows as chips,
      labelled by its key and its aggregates (e.g. "SUM = 200"); rows with a NULL key
      share one basket.
- [ ] Given a window step, then each partition is a lane, rows in window order, the new
      value on each row; for a chosen row its frame is drawn as a bracket.
- [ ] Given a subquery used with IN / NOT IN / EXISTS, then a Venn of the outer values and
      the subquery's values shows which rows are in, which are not, and a NULL in the
      subquery's values marked (why NOT IN then keeps nothing).
- [ ] Given UNION / INTERSECT / EXCEPT, then the existing Venn icon grows into a Venn with
      the actual rows in its regions (left only, both, right only), the kept region shaded.
- [ ] Given I click a region, compartment, basket or lane, then the table below shows only
      its rows, and a clear "show all" puts the table back; clicking again also clears it.
- [ ] Given many rows (more than 40 chips), then a region shows its count instead of chips.
- [ ] Given the diagrams switch, then I can hide them; the choice is remembered.
- [ ] Given a screen reader, then each diagram has a text summary ("6 rows: 3 TRUE,
      2 FALSE, 1 NULL") and its parts are buttons.
- [ ] Given motion on, then chips settle into place when a step opens (spec 022 rules).

## Out of scope
- Diagrams for FROM, SELECT, DISTINCT, ORDER BY and LIMIT (their table already shows it).
- Exporting diagrams as images.

## Decisions that change
- None.

## Open questions
1. **Order of work.** Recommended, in three parts merged one by one: (1) JOIN Venn and
   WHERE / HAVING / QUALIFY sieve with click-to-filter; (2) GROUP BY baskets and the set
   operation Venn; (3) window lanes and the IN / EXISTS Venn (these need a little more
   data from the server: each row's value on the left of IN, each set-operation row's
   match on the other side).
2. **Diagrams on by default.** Recommended: on, with a switch to hide them.
3. **Size.** Recommended: at most about 180 px high above the table, so the table stays
   in view; the table remains the exact record, the diagram the overview.
