# Spec 030: The meaning as a purpose and a short story of steps
Status: Implemented · Intent: user request 2026-10-31 (an example of the wording wanted: a
purpose, then the steps told in order) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The Meaning panel (spec 028) is exact but reads like a list of clauses: "One row per
`c.name`, showing … Rows come from …". A person would say what the query is for, then
tell the steps in a few sentences.

## Outcome
The panel opens with a purpose, e.g. "Find the customers who have at least 2 big orders
(orders whose amount is at least 75), count those orders for each customer, and sort by
customer name.", then the steps as a short story: "First, take the big orders
(`big_orders`) from `orders`: those whose `amount` is at least 75. Then, match each
customer (`customers`) with their big orders, on `customer_id`. …".

## Acceptance criteria
- [ ] Given a query of a shape the rules recognise (a list with conditions, a top-N, a
      total over all rows, per-group counts and totals with conditions on the groups),
      then a purpose sentence is written; otherwise the current summary is shown instead,
      never a guess.
- [ ] (removed after use, see below) Given the steps, then they are told in order with linking words (First, Then, Next,
      Finally); a CTE or a subquery's steps become one sentence; FROM with its joins, and
      GROUP BY with what it counts, are told together.
- [ ] Given table, CTE and column names, then they read as plain nouns ("big orders",
      "customer name") with the name as written in brackets the first time.
- [ ] Given a sentence, then pointing at it lights its SQL and clicking it goes to its
      first step (as in spec 028).
- [ ] Everything still comes from fixed rules over the parsed query; the same query
      always reads the same.

## Out of scope
- An AI model; following columns to their first table (proposal 2 of spec 029).

## Decisions that change
- Spec 028: the panel's list of one sentence per step becomes the story of steps (the
  per-step sentences stay in the API).

## Decisions (2026-10-31, approved with the proposal)
1. Purpose only for recognised shapes, the summary otherwise.
2. One sentence per CTE / subquery; FROM + joins and GROUP BY + its counts told together.
3. Plain nouns from names, the written name in brackets the first time.

## Changed after use (2026-10-31, user feedback)
- Only the top text changes: the panel keeps its numbered list of one sentence per step
  (spec 028). The story of steps was removed; the purpose replaces the summary at the
  top (the summary stays for shapes the rules do not know).

## Open questions
- None.
