# Spec 025: Follow one row through the query
Status: Implemented · Intent: user request 2026-10-31 (make the tool easier to understand; the
first of three proposals) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Each step explains its own rows, but the questions learners ask cross steps: "where did
this result row come from?", "why is this customer missing from the result?", "which
group did this order end up in?". Today they answer them by hand, matching values from
one table to the next.

## Outcome
I pick a row in any step ("trace this row") and the whole query follows it: in every
step, the rows it came from or turned into are marked, the pipeline marks the steps it
passes and the step where it was removed (with the reason), and a short trail above the
table reads like a story: "orders #3 → joined with customers #2 → kept by WHERE →
group Hanoi → result row 2".

## Users and scenarios
- Me, asking why Dung is not in the final result, and seeing the WHERE that removed her.
- Me, picking a total in the result and seeing the four orders that were summed into it.
- Me, following one order through a join that doubled it into two rows.

## Acceptance criteria
- [ ] Given any step, when I choose "trace" on a row (a button on the row, or a key),
      then that row is the traced row and a trail appears above the table.
- [ ] Given a traced row, then in every other step its related rows are marked: the rows
      it was made from (earlier steps) and the rows made from it (later steps).
- [ ] Given the traced row is removed at some step, then the pipeline marks that step and
      the trail ends with "removed by WHERE: <the row's reason>".
- [ ] Given a JOIN, then a row traces to every pair it took part in (one row can become
      several), and a pair traces back to both of its rows.
- [ ] Given GROUP BY, then a member row traces to its group and a group to all its
      members; aggregates of the group show which values came from the traced row.
- [ ] Given a window step, DISTINCT, ORDER BY or LIMIT, then rows keep their link even
      when reordered, removed as duplicates or cut by LIMIT.
- [ ] Given CTEs, subqueries and set operations, then the trace follows rows into and out
      of a CTE's table and through a combine step (a row of either side to the result).
- [ ] Given the trail, then each of its entries is a link to that step; playing the steps
      keeps the trace.
- [ ] Given I clear the trace (a button or Escape) or run a new query, then nothing is
      marked any more.

## Out of scope
- Tracing more than one row at a time.
- Tracing into a correlated subquery's inner steps (they run per outer row; the trace
  stops at the EACH ROW step with the row's answer).

## Decisions that change
- None.

## Decisions (2026-10-31, the recommendations approved)
1. **Starting a trace:** a "trace" target on each row's number, and the T key on a focused
   row; clicking a row elsewhere keeps its current meaning.
2. **Marks:** a coloured bar on the row number and a light tint across the row, the same
   colour in every step; other rows unchanged.
3. **Trail:** one line above the step's table, a chain of steps with the row's number in
   each, the current step stressed.

## Changed after use (2026-10-31, user feedback)
- A click on the row itself follows it (no mark by the row number); tables whose rows
  already choose something (an EACH ROW step) keep that. T still works on a focused row.
- The pipeline ring is in the text colour, apart from every clause colour; the step that
  removes the row has a red ring and a cross instead of its tick.
- In a JOIN step the traced row lights its pair in both input tables, as pointing at it
  does. Traced rows are framed in the trace colour rather than tinted, so they stand
  apart from the hover tint and the pair colours.

## Open questions
- None.
