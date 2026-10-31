# Spec 031: More of the purpose in plain words
Status: Implemented · Intent: user request 2026-10-31 (a customer-segment query whose
purpose read badly) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
A query that labels customers with a CASE, lists segments as VALUES, LEFT JOINs them,
counts customer ids, sums with a 0 default and works out each segment's share read as
"work out the number of rows with `l.customer_id` … of its labeled".

## Outcome
"For each segment (including segments with no customers), count the customers (named
`customers`) and work out their total `monetary` (named `revenue`) and each segment's
share of the overall `revenue` in percent (named `revenue_pct`), and sort by the
segment's sort key."

## Acceptance criteria
- [x] Counting an id column counts its things (`customer_id` → the customers); counting
      different ids reads "the number of different customers".
- [x] A grouped query's purpose names what each output column is: counts, totals (with
      "their" for joined rows), a share of the overall total (in percent), else its words.
- [x] A grouping column used only to sort by is not a "for each": "sort by the segment's
      sort key".
- [x] A LEFT JOIN from the grouped table says the groups with nothing stay.
- [x] CASE reads "'A' when …, otherwise 'C'"; a 0 default reads "(0 if there is none)";
      a VALUES list reads "a fixed list of 5 rows (`segment`, `sort_key`)".

## Out of scope
- Following columns to their first table (spec 029 proposal 2).
