# Plan 011: Set operations (UNION, INTERSECT, EXCEPT)
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

## Design
**Parsing (`steps.py`).** `_parse_select` accepts a set operation whose every leaf is a
Select (each leaf checked as today: supported clauses, FROM present). UNION BY NAME →
unsupported. sqlglot already nests by precedence (INTERSECT inside a Subquery), so the
tree gives DuckDB's order. `build_steps` routes: WITH → CTEs (now also over a set
operation), set operation → new `setop.build_setop_steps`, else as today.

**Steps (new `setop.py`).** Walk the tree in post-order:
- **Leaf** `query k` (numbered per request, like subqueries): `build(leaf_sql)` gives its
  steps (all of 001–010 inside), scope `query k`; its kept rows go into a temp table with
  positional columns `__c0..__cn` (+ `__rid`). The last step gets `cte_result`
  `{name: "query k", kind: "query", side: "left"/"right", operator}`.
- **Combine node** (kind `setop`, label `UNION ALL` / `INTERSECT` / …): DuckDB computes,
  over `left UNION ALL right` tagged with side and position, per row: copy number within
  its side, copies on each side, and the first equal row overall (window functions
  PARTITION BY all columns, which treat NULLs as equal, as set operations do). Python
  only turns these into statuses and reasons:
  - UNION ALL: all kept. UNION: first equal row kept, others "same as row #k".
  - INTERSECT / EXCEPT: left rows kept when first copy on the left and the right has
    (has no) equal row; right rows removed, "only checked against the left".
  - INTERSECT ALL / EXCEPT ALL: left copy i kept when i ≤ (>) right copies; reason counts.
  Rows: left rows then right rows; `detail.set_op = {operator, name, inputs: [{name,
  rows}], sides: [0|1 per row]}` plus notes (NULLs equal, columns by position when names
  differ, our choice of copy for UNION, order not guaranteed). Kept rows go into a temp
  table for the next combine node; intermediate combine steps get a name ("query 1 UNION
  query 2") in `cte_result` (kind `set`) so later steps can link to them.
- **ORDER BY / LIMIT** on the set operation: a plain query `SELECT __c0 AS "name", … FROM
  <last temp> ORDER BY … LIMIT …` built by `build`; only its order/limit steps are kept,
  `previous_rows` remapped to the combine step's kept rows. Positions and output names
  resolve as for any query.
- Column count / type errors: the whole query is DESCRIBEd first so DuckDB's message is
  shown. Temp tables dropped in `finally`; `display()` keeps internal names out.

**CTE and subqueries.** `cte.py`: drop the "set operation in a CTE" refusal; `note_sources`
skips set operations. `subquery.py`: `_body` accepts a set operation for non-correlated
subqueries (FROM, IN, scalar, EXISTS); correlated set operation → unsupported.

**Frontend.** `clause.ts`: `setop` keyword from the label, new `--clause-setop` colour.
`DataTable`: optional `bands` (side label per row, first row of each side) drawn as a band
at the left like window partitions. `StepBody`: banner "Combines query 1 (rows 1–3) and
query 2 (rows 4–6)" with Go to step links; `cteResultText` for kinds `query` / `set`;
`Pipeline.groupTitle` "query 1"; `scopeGroups` reads from `set_op.inputs`. `api.ts` types.

## Files that change
- backend: `steps.py`, `setop.py` (new), `cte.py`, `subquery.py`; tests `test_setop.py`
  (new), `test_api.py`, `test_security.py` (still only SELECT parts); corpus 081–092.
- frontend: `clause.ts`, `DataTable.tsx`, `StepBody.tsx`, `Pipeline.tsx`, `stepView.ts`,
  `api.ts`, `styles.css`; tests `stepView.test.ts`, `clause.test.ts`.
- docs: project-spec §5 and security line, roadmap, spec status.

## Departure from the spec (for approval)
- A parenthesised query with its own ORDER BY / LIMIT inside a chain is listed as out of
  scope, but each query is built by the normal pipeline, so it works at no cost (its
  ORDER BY / LIMIT steps appear inside its group). Plan: support it and update the spec.

## Order of work
1. Parsing + security tests (non-SELECT parts still refused, BY NAME refused).
2. Leaves and combine steps for the six operators, chains (+ corpus).
3. ORDER BY / LIMIT on the whole result; errors; CTE and subquery bodies (+ corpus).
4. Frontend: band, banner, titles, colour; tests.
5. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- Our status logic disagrees with DuckDB on ALL variants or type coercion → caught by
  the corpus (last step's kept rows vs DuckDB's result as a multiset); statuses are
  derived from counts DuckDB computes over the same coerced union.
- Breaking existing routes (CTE / subquery) → full suite stays green each commit.
- Rollback: branch-only until merged; one commit per task.

## Proof
- Criteria 1–7: `test_setop.py` (per-operator statuses and reasons, NULL note, names).
- Criterion 8 (chains, precedence): `test_setop.py` + corpus.
- Criterion 9 (ORDER BY / LIMIT): `test_setop.py` + corpus.
- Criterion 10 (CTE, subquery): `test_setop.py` + corpus.
- Criterion 11 (errors): `test_setop.py`, `test_api.py`.
- Criterion 12: corpus 081–092 in `test_corpus.py`.

## Departures (during the build)
- `FROM (VALUES …)` crashed with a raw DuckDB error (also before this feature); VALUES
  lists are now refused with a clear message, in a set operation or not.
- Combine steps' legend reads "Rows in the result" / "Rows left out of the result".
