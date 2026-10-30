# Spec 003: WHERE step
Status: Implemented · Intent: roadmap item 4 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
WHERE looks simple but hides SQL's three-valued logic: a comparison with NULL is
neither true nor false, so the row silently disappears; `status <> 'x'` also drops rows
whose status is NULL; `NOT IN` a list containing NULL never keeps anything; and a WHERE
on the right table after a LEFT JOIN removes the NULL-padded rows, quietly turning it
into an inner join. Today any query with WHERE is rejected.

## Outcome
After FROM and any JOINs, a WHERE step shows every row of the previous step with the
condition's result (TRUE, FALSE or NULL), keeps only the TRUE rows, and explains each
removal in words. For conditions combined with AND / OR / NOT, I can see the result of
each part and how they combine.

## Users and scenarios
- Me, filtering `orders` by status and seeing why the order with a NULL status is gone.
- Me, adding a WHERE to a LEFT JOIN and seeing that Dan disappears, and why.
- Me, puzzled that `NOT IN (1, NULL)` returns nothing.

## Acceptance criteria
- [x] Given a single-table query with WHERE, when I run it, then the steps are
      FROM → WHERE → SELECT, and the WHERE step has a result per row.
- [x] Given a join query with WHERE, then the WHERE step comes after the last JOIN and
      starts from that step's rows.
- [x] Given a row where the condition is TRUE, then it is kept; FALSE or NULL, removed.
- [x] Given a comparison where a compared value is NULL, then the row's result is NULL
      and the explanation names the NULL column ("o.status is NULL, so the comparison is
      NULL, not TRUE").
- [x] Given IS NULL / IS NOT NULL, then results are only TRUE or FALSE, never NULL.
- [x] Given AND / OR / NOT, then each part's result is shown per row, and the
      explanation says how they combined (e.g. "TRUE AND NULL is NULL").
- [x] Given a row that a LEFT/RIGHT/FULL JOIN padded with NULL, when WHERE removes it
      because of those NULLs, then the explanation says the row was padded by the join.
- [x] Given NOT IN with a list that contains NULL, then the explanation says a NULL in
      the list makes NOT IN never TRUE.
- [x] Given IN, BETWEEN, LIKE, functions or any other predicate, then its result per row
      is shown; the explanation is generic when no specific rule applies.
- [x] Given the step, then its row count (in the pipeline bar) is the kept rows only.
- [x] Given any WHERE query in the correctness corpus, then the last step matches
      DuckDB (comparisons, NULLs, AND/OR/NOT, IN/NOT IN, LIKE, after LEFT JOIN).

## Out of scope
- Subqueries in WHERE (IN (SELECT …), EXISTS, scalar): roadmap items 9–10; rejected
  with a clear message.
- GROUP BY / HAVING and later clauses (next roadmap items).
- Showing nested parts deeper than the top-level AND / OR / NOT structure.

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-30)
1. **Removed rows** stay in the WHERE step's table, struck through with their reason,
   with a "Hide removed rows" switch. The step's row count is the kept rows.
2. **Compound conditions:** one result column per top-level part (`p1 AND p2 AND p3` →
   three columns), then the overall result; deeper nesting is one part.
3. **SELECT aliases in WHERE** are supported as DuckDB does, by using the aliased
   expression; the step says so ("d is x * 2 from SELECT").
4. **NOT IN with NULL and `<>` with NULL** get dedicated explanations; everything else
   uses the general NULL rule.

## Open questions
- None.
