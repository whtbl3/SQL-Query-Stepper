# Spec 002: JOIN steps
Status: Implemented · Intent: roadmap item 3 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Joins are where SQL results most often surprise: a customer disappears after an inner
join, a left join adds rows full of NULLs, a key that is NULL never matches (not even
another NULL), and one row turns into several when it matches more than once. Today
the tool rejects any query with a join, so none of this can be seen.

## Outcome
For a query that joins tables, I see one step per join, in the order written. Each
step shows the combined table so far, which rows matched, which rows were padded with
NULL and from which side, which rows found no partner and were dropped, and why.

## Users and scenarios
- Me, comparing INNER and LEFT JOIN on `customers` / `orders` to see where Dan
  (no orders) and order 5 (NULL customer) go.
- Me, chaining three tables and checking that each join builds on the previous one.
- Me, finding out why a total doubled: one customer matched two orders.

## Acceptance criteria
- [x] Given two tables and an INNER JOIN, when I run it, then the join step contains
      only matching pairs, and lists the rows of each side that found no match.
- [x] Given a LEFT JOIN, when I run it, then rows of the left table without a match
      appear once, with the right side's columns NULL, marked as padded.
- [x] Given a RIGHT JOIN, then the same holds with the sides swapped.
- [x] Given a FULL JOIN, then unmatched rows of both sides appear, each padded on the
      other side.
- [x] Given a CROSS JOIN, then the step has every pair of rows (left rows × right rows).
- [x] Given a join key that is NULL, when the step is shown, then that row is explained
      as "cannot match: the key is NULL", even if the other side also has NULL.
- [x] Given a row that matches several rows on the other side, when the step is shown,
      then I can see it was repeated and how many times.
- [x] Given every row of a join step, when I look at it, then I can see which source row
      of each table it came from.
- [x] Given two or more joins, when I run the query, then there is one step per join in
      written order, each starting from the previous step's table.
- [x] Given tables with the same column name (both have `customer_id`), when a join step
      is shown, then the columns are told apart by table name or alias.
- [x] Given table aliases (`customers c`), when steps are shown, then labels and column
      headers use the aliases.
- [x] Given any join query in the correctness corpus, when it runs, then the last step
      matches DuckDB (one corpus query per join type, plus a three-table chain).
- [x] Given an unsupported join form (see Out of scope), when I run it, then I get a
      clear message naming it, not a wrong step.

## Out of scope
- WHERE, GROUP BY and later clauses (next roadmap items); a query with a join and a
  WHERE is still rejected for now.
- Subqueries in FROM, LATERAL, NATURAL, and DuckDB-specific ASOF and POSITIONAL joins.
- Diagrams with lines between matched rows (possible later polish).

## Decisions that change
- None. Matches the existing row-lineage design (hidden row ids per source table).

## Decisions (resolved open questions, 2026-10-30)
1. **Rows without a match** (INNER and the dropped side of LEFT/RIGHT) are listed
   separately under the step's table, each with its reason; the table itself stays
   exactly what the database holds at that step.
2. **Column headers** in join steps are always qualified (`c.name`, `o.status`); the
   final SELECT step keeps DuckDB's own names.
3. **USING** is supported; **NATURAL** joins are reported as unsupported for now.
4. **Non-equality ON conditions** are supported, with generic reasons ("the ON
   condition was true" / "was false or NULL for every row on the other side").
5. **Source rows** are shown as row numbers per table (e.g. customers #1 + orders #2);
   clicking to highlight sources is later.

## Open questions
- None.
