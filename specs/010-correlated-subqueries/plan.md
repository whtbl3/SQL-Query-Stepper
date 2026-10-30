# Plan 010: Correlated subqueries

## Context
Spec `specs/010-correlated-subqueries/spec.md` (Approved 2026-10-30, branch
`feat/010-correlated-subqueries`). A correlated subquery reads the outer row; today it is
rejected ("roadmap item 10"). Decisions: group sits just before the step that uses it;
first outer row shown by default, chooser in the group header / answers table; one run
per distinct outer-value combination, refuse above 200.

Probes (DuckDB 2.0): per-row answers can be computed by DuckDB directly as projections
over the outer rows: `(body)`, `ARRAY(body)`, `(SELECT COUNT(*) FROM (body))`, with the
correlation intact (e.g. `[(1, 2, [1, 2]), (2, 1, [3]), (3, 0, [])]`).

## Design
**Detection and registry (`subquery.py`)** — `_check_not_correlated` today raises; now a
correlated subquery is *not* hoisted. It gets its number ("subquery N (WHERE)") and an
entry in a registry keyed by its body SQL: `{label, scope, kind (scalar/list/exists/any/
all), clause, body, outer_refs, build, chosen_row}`. Only WHERE, HAVING and SELECT;
QUALIFY or a second correlation level → unsupported with a clear message.
- **Outer refs:** columns of the body (not inside nested subqueries) whose qualifier is
  not a body source alias, or, unqualified, whose name no body source has (source
  columns via DuckDB `DESCRIBE SELECT * FROM <source>`).

**Steps (`steps.py` + new `correlated.py`)** — `_build_steps` finds registered subqueries
in a clause and, right before that clause's step, inserts:
1. **Answers step** (kind `per_row`, scope = the subquery's scope): DuckDB runs the base
   of that clause (rows so far: FROM/JOIN for WHERE, the group query for HAVING, rows
   after WHERE/HAVING for SELECT) plus projections: the outer refs and the answer
   (`(body)` / `ARRAY(body)` / row count). Columns = base columns + `subquery N`; detail:
   `{subquery, outer_columns, answers, chosen, inputs (distinct combos)}`. More than 200
   distinct combos → error. Scalar with >1 row: a count projection first, then an error
   naming the subquery and the first such outer row.
2. **The subquery's own steps for the chosen row** (default row 0): outer refs replaced
   by that row's values as literals, built by the same `build_steps` (so 001–009 work
   inside), scoped to the subquery; the first gets the note "c.customer_id = 3 comes
   from outer row #2".
The clause step itself still runs the real correlated query in DuckDB (ADR 0001).
- **Reasons** (`where.py`): `check_supported` also accepts registered bodies;
  `explain_subquery` takes the row index and uses that row's answer:
  "EXISTS subquery 1 for this row is FALSE: it returns no rows", "salary 50 > subquery 1
  = 62.5 is FALSE" (scalar comparisons already read the per-row operand), IN / ANY / ALL
  with the row's list.
- **SELECT:** the select step gets the note "subquery 1 runs once per row: see step k".
- **Display:** body SQL → `subquery N` in labels; temp tables none (no hoisting).
- **Aggregates and windows of the outer query** (`grouping.py`, `window.py`): their
  detection stops at subqueries (today `find_all` would count COUNT(*) inside one).

**API** — `POST /api/steps` accepts optional `outer_rows: {"<N>": row}`; the response is
the whole step list for those choices (stateless; replaces the planned separate
endpoint, noted in project spec).

**Frontend** — `per_row` step: `DataTable` with outer columns marked and the answer
column new; clicking a row (new `onRowClick`) re-requests with `outer_rows` and keeps the
current step; group header "subquery 1 (WHERE), per row — for outer row #1"; `api.ts`
types; scopeGroups unchanged (main query appears as two groups around the subquery).

## Files
- backend: `subquery.py`, `correlated.py` (new), `steps.py`, `where.py`, `grouping.py`,
  `window.py`, `app.py`; tests `test_correlated.py` (new), `test_subquery.py` (correlated
  now supported), `test_api.py`; corpus 070–078.
- frontend: `App.tsx` (outer_rows state + refetch), `api.ts`, `StepBody.tsx`,
  `DataTable.tsx` (`onRowClick`), `Pipeline.tsx` (header), `stepView.ts` (+ tests).
- docs: project-spec §4–5, roadmap item 10, spec status.

## Tasks (test first, one commit each)
- T1 Outer-ref detection, registry, aggregates/windows stop at subqueries.
- T2 Answers step + chosen row's own steps, placement, limits, errors (+ corpus).
- T3 Reasons per row, SELECT note, display names.
- T4 API `outer_rows`; frontend row choice, header, per_row view; tests.
- T5 `make check`, docs, merge; browser check by user.

## Risks and rollback
- Outer-ref detection wrong → the chosen row's steps fail to bind; the answers and the
  final result stay correct (DuckDB runs the real query); test both qualified and
  unqualified references, and a body reading a CTE.
- Rollback: branch-only until merged; one commit per task.

## Verification
- `make check` green (paste output); corpus 070–078 match DuckDB.
- Probe: `SELECT name FROM customers c WHERE EXISTS (SELECT 1 FROM orders o WHERE
  o.customer_id = c.customer_id)` → [Main: FROM] [subquery 1 (WHERE): answers (4 rows,
  counts 2, 1, 1, 0), FROM orders, WHERE o.customer_id = 1, SELECT] [Main: WHERE with
  per-row reasons, SELECT]; with `outer_rows {"1": 3}` the inner WHERE uses 4.
- Browser check by the user.

## Departures (build)
- QUALIFY with a correlated subquery is rejected with a clear message (the plan already
  limited it to WHERE, HAVING and SELECT; the spec criterion is marked accordingly).
- The answer-count field is `input_count` (the group step already uses `inputs`).
- Every answer comes from one DuckDB query over the rows so far; only the chosen row's
  steps are built, so the 200-input limit is a readability limit, not a cost one.
- Aggregate, window and member-column detection now stop at subqueries
  (`astutil.find_outside_subqueries`); before, COUNT(*) inside a subquery in SELECT made
  the outer query look grouped.
