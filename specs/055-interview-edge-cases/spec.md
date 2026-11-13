# Spec 055: Generated edge cases for interview problems with one data set
Status: Implemented · Intent: chat 2026-11-12 · Author: Claude (for the owner)

## Problem
Submitting a Chalkline or DataLemur interview problem (70 of 192) checks a single sample data
set, so the Test cases bar always reads "1/1". A query that only works on the sample (it
forgets DISTINCT, relies on row order, or fails on an empty table) passes. The sql-practice
problems already have 2–5 hidden data sets each.

## Outcome
Each runnable, gradable problem without hidden data sets gets a few generated ones. Submit
runs them like any other hidden case: they count in "n/m test cases passed", and the
first one that fails opens with red rows.

## Users and scenarios
- The owner submits "Doanh thu đơn đã thanh toán". It passes the sample but counts duplicate
  rows wrongly. The bar reads "4/5 test cases passed", and the
  failed case (duplicated rows) opens with the red rows.

## Acceptance criteria
- [x] Given a gradable problem with no hidden data sets, when it is submitted, then up to four
      generated cases run besides the sample: "empty tables" (every table has no rows),
      "one row per table" (the first row of each), "duplicated rows" (every row twice) and
      "reversed row order" (rows in reverse).
- [x] Each generated case's expected rows are the problem's reference solution run on that
      case's input, on the same engine as the learner's query.
- [x] A generated case is left out when its input equals the sample's or another case's
      input, or when the reference solution errors or hits the row limit on it.
- [x] Problems that already have hidden data sets (sql-practice) are unchanged.
- [x] Nothing is written to committed files. The cases are built by the server when a
      problem is first graded, and kept in memory.

## Out of scope
- NULL-injected cases. Knowing which columns may be NULL needs guessing.
- Hand-written edge cases for the committed catalogue.

## Decisions that change
- None. This extends spec 054's test-case bar to the problems that had one case.

## Open questions
1. Should the generated cases be named in Vietnamese? **Recommended:** no. Use English, as
   the sql-practice case names are.
