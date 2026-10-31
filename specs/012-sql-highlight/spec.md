# Spec 012: Highlight the SQL of each step
Status: Implemented · Intent: roadmap "Later" item, chosen by the user 2026-10-30 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Each step shows a label ("WHERE amount > 10") and the query run so far, but not where
that clause is in what I wrote. With CTEs, subqueries and set operations a query is long,
the same clause word appears several times, and the logical order of the steps is not
the written order. I keep reading back and forth to find which part of my query a step
comes from.

## Outcome
When a step is chosen, the part of the query it runs is highlighted in the editor in the
step's clause colour, and the editor scrolls to it. Parts the step reads but does not run
itself are marked more lightly. The CTE, subquery or query the step belongs to is marked
too, so the step's context is visible at a glance.

## Users and scenarios
- Me, stepping through a query with two CTEs and seeing which CTE's WHERE I am on.
- Me, on a GROUP BY step, seeing which aggregates in SELECT and HAVING it computes.
- Me, on a combine step of a three-part UNION, seeing which two parts it combines.

## Acceptance criteria
- [x] Given a FROM, JOIN, WHERE, GROUP BY, HAVING, QUALIFY, SELECT, DISTINCT, ORDER BY or
      LIMIT step, then exactly that clause is highlighted in the step's clause colour
      (a JOIN step: that join and its ON / USING; FROM: the first source).
- [x] Given a GROUP BY step, then the aggregates it computes (in SELECT, HAVING, ORDER BY)
      are marked lightly; given a window step, its window functions are.
- [x] Given a step inside a CTE, a subquery or a part of a set operation, then the
      highlight is inside that part, and the whole part is marked as context.
- [x] Given a per-row step of a correlated subquery, then the subquery is highlighted and
      the outer columns it reads are marked lightly.
- [x] Given a combine step of a set operation, then its operator is highlighted and the
      two sides it combines are marked lightly.
- [x] Given the highlighted part is outside the visible editor area, then the editor
      scrolls to show it.
- [x] Given the same clause word appears in several places (a WHERE in a CTE and in the
      main query), then only the one the step runs is highlighted.
- [x] Given I edit the query after running it, then the highlight goes away until I run
      it again (it would point at the wrong text).
- [x] Given comments, line breaks or unusual spacing in my query, then the highlight
      still covers exactly the clause text.

## Out of scope
- Clicking in the editor to jump to a step (possible later).
- Highlighting single rows' values in the SQL (e.g. which literal a row failed on).

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-30)
1. **What a highlight covers:** the clause from its keyword to the end of its text.
2. **Style:** a tinted background in the clause colour for the step's own part, a dotted
   underline for the parts it reads, a faint background for the CTE / subquery / query it
   belongs to; text colours stay those of the syntax highlighting.
3. **Steps with no text of their own:** highlight the word itself (DISTINCT, the star).
4. **Reverse direction** (click in the SQL, go to the step): later, as its own item.

## Open questions
- None.
