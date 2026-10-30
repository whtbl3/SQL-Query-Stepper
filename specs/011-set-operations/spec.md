# Spec 011: Set operations (UNION, INTERSECT, EXCEPT)
Status: Implemented · Intent: roadmap "Later" item, chosen by the user 2026-10-30 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
UNION, INTERSECT and EXCEPT join whole queries, not columns, and their rules surprise
learners: UNION drops duplicates but UNION ALL does not; duplicates are found across
both sides and inside each side; NULLs count as equal here although NULL = NULL is not
true in WHERE; INTERSECT ALL and EXCEPT ALL count copies; columns match by position, not
by name, and take their names from the first query; INTERSECT binds tighter than UNION.
Today any query with a set operation is rejected.

## Outcome
Each query of a set operation is built like any query, as its own group of steps, in
written order. A combine step then lists every row from both sides, says which side it
came from, and marks each row kept or removed with the reason. ORDER BY and LIMIT
written after the last query are steps of their own after the combine step.

## Users and scenarios
- Me, merging this year's and last year's customers and seeing why UNION gives fewer rows
  than UNION ALL.
- Me, finding customers who ordered but never paid with EXCEPT, and checking each row.
- Me, chaining three queries and seeing which pair is combined first.

## Acceptance criteria
- [x] Given a set operation, then each query's steps form a group in written order, and
      all features of specs 001–010 work inside each query.
- [x] Given UNION ALL, then the combine step keeps every row of both sides and says so.
- [x] Given UNION, then rows equal to an earlier row (from either side) are removed, and
      each says which earlier row it repeats.
- [x] Given INTERSECT, then a row is kept when the other side has an equal row, removed
      otherwise, with the reason; given EXCEPT, the reverse; duplicates are removed.
- [x] Given INTERSECT ALL or EXCEPT ALL, then each row's reason counts copies (e.g. "copy
      2 of 3 on the left; the right has 1 copy, so it is removed").
- [x] Given rows that differ only by NULLs in the same columns, then they count as equal,
      and the step notes that set operations treat NULLs as equal (unlike WHERE).
- [x] Given column names that differ between queries, then the result uses the first
      query's names, and the combine step notes that columns match by position.
- [x] Given three or more queries, then there is one combine step per operator, in the
      order DuckDB applies them (INTERSECT before UNION and EXCEPT, otherwise left to
      right), each naming which groups or earlier combine step it reads.
- [x] Given ORDER BY / LIMIT after the last query, then they are steps after the last
      combine step and apply to the whole result.
- [x] Given a set operation inside a CTE or a non-correlated subquery, then it works the
      same way inside that group.
- [x] Given queries with a different number of columns or incompatible types, then the
      error DuckDB gives is shown.
- [x] Given any set-operation query in the correctness corpus, then the last step matches
      DuckDB (all six operators, chains, NULLs, duplicates, ORDER BY / LIMIT, inside a
      CTE and a subquery).

## Out of scope
- UNION BY NAME / UNION ALL BY NAME (rejected with a clear message).
- A set operation inside a correlated subquery (rejected with a clear message).
- ORDER BY / LIMIT on a parenthesised set operation inside a chain (rejected). A
  parenthesised single query with its own ORDER BY / LIMIT works (changed with the plan,
  2026-10-30: each query runs through the normal pipeline).

## Decisions that change
- Project spec, security: "only a single SELECT is accepted" becomes "a single query whose
  parts are all SELECTs". Each part is checked on the AST as today; DuckDB still runs with
  external access off. Nothing else is accepted.
- Spec 008: set operations inside a CTE become supported.

## Decisions (resolved open questions, 2026-10-30)
1. **Combine step layout:** one table, the left side's rows then the right side's, with a
   band at the left naming the side (like window partitions), kept and removed colours as
   in WHERE, and the hide switch.
2. **Which copy UNION keeps:** the first in written order; later copies are removed as
   "same as row #k", and the step says this choice is ours (DuckDB's result is the same).
3. **Group names:** "query 1", "query 2", … in written order; the combine step is labelled
   by its operator ("UNION ALL", "EXCEPT").
4. **Result order without ORDER BY:** kept rows in the combine step's order, with a note
   that the order is not guaranteed.

## Open questions
- None.
