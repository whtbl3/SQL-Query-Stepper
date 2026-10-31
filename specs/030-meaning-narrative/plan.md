# Plan 030: The meaning as a purpose and a short story of steps
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Backend `narrative.py`, on top of the wording of `meaning.py`:
  - Nouns: names to words (`big_orders` → big orders), singular / plural, a column with
    a generic name gets its table's ("customer name"); the written name in backticks the
    first time.
  - `purpose`: lists (with joins, conditions, distinct, top-N), totals over all rows,
    groups per thing ("Find the customers who have at least 2 big orders …") or per key
    ("For each city, work out …"), two simple queries combined; a CTE that only filters
    a table is described in brackets; [NOT] EXISTS linked to the outer row reads "that
    have (no) orders". Anything else: None (the panel shows the summary).
  - `tell`: one sentence per CTE and per side of a set operation, FROM with its joins,
    WHERE, GROUP BY with what it counts, HAVING, windows, QUALIFY, SELECT (when not
    grouped), DISTINCT, ORDER BY, LIMIT; First / Then / Next / Finally.
  - `assign`: each sentence's steps by the steps' paths and kinds; a subquery's steps go
    with the sentence of the clause that uses them; every step is told once.
- API: `meaning` gains `purpose` and `steps: [{text, steps}]`.
- Frontend: the panel shows Purpose (or the summary) and Steps; pointing at a sentence
  lights the SQL of all its steps; a click goes to its first step.

## Departures
- After use, the story of steps (`tell`, `assign`) was removed at the user's request:
  the numbered per-step list of spec 028 stays, and only the purpose is new.
- The panel's per-step sentences (spec 028) are replaced by the story; `Step.meaning`
  stays in the API.

## Proof
- `test_narrative.py`: the CTE example word for word (purpose and five steps), a per-key
  group, recognised shapes, no purpose for a recursive CTE, the steps of each sentence,
  nouns; every corpus query tells every step exactly once.
- e2e: purpose, five sentences, pointing lights HAVING, a click goes to it, stale.
