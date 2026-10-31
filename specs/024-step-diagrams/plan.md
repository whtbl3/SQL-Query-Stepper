# Plan 024: A diagram for each step
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Backend adds two facts for the diagrams: per set operation row whether the other side
  has an equal row (`set_op.other`), and for a WHERE over `x [NOT] IN (subquery)` the
  subquery's values and each row's `x` (`in_subquery`), both from what DuckDB computed.
- `diagrams.ts` (pure, tested) sorts each step's rows into the parts of its picture: join
  Venn (from the match groups), sieve (condition results), baskets (group members and
  calculations), lanes (partitions and the new value), set operation Venn, IN Venn.
- `StepDiagram.tsx` draws them (SVG ellipses with the kept part shaded; boxes for the
  sieve, baskets and lanes; rows as chips, "+N" past what fits); every part is a button.
- `StepBody`: diagrams above the table, a "Diagram" switch (remembered), a picked part
  filters the table (`DataTable` row indexes, `GroupOutline` one group, `WindowView`
  some rows) with a "Show all" bar.

## Departures
- All three parts were built in one go (the user said "make it"), each with its tests.
- The IN Venn covers non-correlated `IN` / `NOT IN`; `EXISTS` keeps its sieve (all rows
  pass or none for a non-correlated EXISTS; per-row answers are in the EACH ROW step).
- A Venn part shows up to 10–14 chips (its area is small), sieves up to 40, then "+N".

## Proof
- `diagrams.test.ts` (each kind), backend tests for `other` and `in_subquery`; e2e: a
  sieve part filters the table and the switch hides the diagram; the join Venn's middle
  filters to the matched pairs.
