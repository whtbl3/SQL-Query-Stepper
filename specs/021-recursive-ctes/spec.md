# Spec 021: WITH RECURSIVE, one iteration at a time
Status: Implemented · Intent: roadmap "Later" item, chosen by the user 2026-10-31 · Author:
koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A recursive CTE is a loop written as a query: a starting part gives the first rows, then
a recursive part runs again and again on the rows the previous round produced, until a
round produces nothing new. The loop is invisible in the SQL: how many rounds ran, what
each round added, why it stopped, and why UNION stops a cycle while UNION ALL never does.
Today any query with WITH RECURSIVE is rejected.

## Outcome
A recursive CTE's group shows the starting part's steps, then an iterations step listing
every round (its input rows, the rows it added, rows dropped as already seen with UNION),
with the round that added nothing marked as the stop. Choosing a round shows the
recursive part's own steps for it (FROM, JOIN, WHERE, … on that round's input). The CTE's
table is all rounds together, and the main query reads it as any CTE.

## Users and scenarios
- Me, walking an org chart (employee → manager) and seeing level 1, level 2, level 3 added
  round by round, then the empty round that ends it.
- Me, generating the numbers 1 to 10 and seeing the WHERE that stops the loop.
- Me, following a graph with a cycle and seeing UNION drop the repeated rows, so it stops.

## Acceptance criteria
- [x] Given WITH RECURSIVE, then the CTE's group shows the starting part's steps, then one
      iterations step, then (for the chosen round) the recursive part's steps.
- [x] Given the iterations step, then each round shows its number, the rows it read (the
      previous round's new rows), the rows it added and, with UNION, the rows it dropped
      as duplicates of earlier rows; the last round says it added nothing, so the loop
      stopped.
- [x] Given I choose a round (click, or while playing), then the recursive part's steps
      show for that round's input; playing goes through every round in turn, like a
      correlated subquery's rows (spec 015).
- [x] Given UNION ALL, then no row is dropped; given UNION, then repeated rows are dropped
      with "already found in round k".
- [x] Given the CTE's last step, then its table is every round's added rows, in round
      order, and the main query reads it like any CTE (spec 008).
- [x] Given a loop that would not stop, then the steps stop after a set number of rounds or
      rows with a clear message, instead of running forever.
- [x] Given any recursive query in the correctness corpus, then the last step matches
      DuckDB (counting, a tree, a graph with a cycle under UNION, several columns, a
      recursive CTE read by another CTE).

## Out of scope
- Several recursive CTEs reading each other, or a recursive part reading the CTE twice
  (rejected with a clear message).
- DuckDB's USING KEY form of recursive CTEs.

## Decisions that change
- Spec 008: WITH RECURSIVE becomes supported.

## Decisions (resolved open questions, 2026-10-31)
1. **Limit:** 100 rounds or 10,000 rows in total, whichever comes first, with a message.
2. **A round's steps:** the iterations step works like the EACH ROW step of a correlated
   subquery: choosing a round shows the recursive part's steps for it; playing goes
   through the rounds. Changed 2026-10-31 after user review: the iterations step showed
   the same full table for every round (the loop did not move, and later rounds gave the
   answer away). It now grows round by round: on round k it shows the rows found in
   rounds 0 … k−1, grouped under a header per round, with round k−1's rows stressed as
   "input of round k" and later rounds "not run yet"; a strip of rounds (circle and rows
   added, later rounds hidden) replaces the long summary and chooses a round.
3. **Round 0** is the starting part's rows.

## Open questions
- None.
