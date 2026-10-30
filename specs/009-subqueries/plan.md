# Plan 009: Non-correlated subqueries

## Context
Spec `specs/009-subqueries/spec.md` (Approved 2026-10-30, branch `feat/009-subqueries`).
Subqueries in FROM / JOIN, scalar subqueries (WHERE, HAVING, SELECT), IN / NOT IN,
EXISTS, ANY / ALL. Decisions: each subquery's steps are a group in the one pipeline
before the main query (like CTEs after the 008 rework); groups named by alias, else
"subquery N (CLAUSE)"; correlated ones rejected (roadmap 10).

Probes: sqlglot shapes — scalar `exp.Subquery`; `exp.In(query=Subquery)` (NOT IN =
`Not(In)`); `exp.Exists(this=Select)`; `GT(expression=All(this=Select))`,
`EQ(expression=Any(this=Subquery))`; derived tables are `exp.Subquery` in `from_`/`joins`.
DuckDB 2.0: scalar subquery with >1 row raises "More than one row returned…"; empty →
NULL; `3 > ALL(empty)` = TRUE; `3 > ALL(1, 2, NULL)` = NULL.

## Design: hoist every subquery into the CTE machinery
One mechanism (spec 008's temp tables + scopes + display names) serves both.
1. **Generalise `cte.py`** into a materialiser of *named results*: each item has a table
   name, a scope label, a body, a column list and a kind (`cte`, `from`, `scalar`, `in`,
   `exists`, `any`/`all`). It builds the body's steps with the same `build_steps`, stores
   the last step's kept rows in `__cte_<n>_<name>`, rewrites references, drops tables in
   `finally`, rewrites internal names in all strings. CTE behaviour unchanged.
2. **New `subquery.py`** — called by `build_steps` for a SELECT without WITH that still
   contains foreign subqueries:
   - Collect subqueries in reading order (FROM/JOIN derived tables, then WHERE, HAVING,
     QUALIFY, SELECT list); others (ON, ORDER BY, GROUP BY, window) → unsupported.
   - **Correlation:** `DESCRIBE` the body alone; if it fails but the whole query binds →
     `UnsupportedFeature("correlated subquery (roadmap item 10)")`; otherwise re-raise
     DuckDB's error (a typo stays a typo).
   - **Derived table** `(…) AS t` → item named `t` (no alias → `unnamed_subquery`, as
     DuckDB), read like a CTE: FROM / JOIN steps get `cte_source` + note.
   - **Expression subqueries** → item named `subquery_N`, scope "subquery N (WHERE)";
     replaced in the AST by a reference to its table: scalar `(SELECT "c" FROM tbl)`,
     IN `x IN (SELECT "c" FROM tbl)`, EXISTS `EXISTS (SELECT 1 FROM tbl)`, ANY/ALL same
     shape. DuckDB still evaluates every row (ADR 0001); the hidden `__rid` never leaks
     because the column is named. Scalar with >1 row or >1 column → clear error naming
     the subquery and its row count; one column required for IN / ANY / ALL.
   - Numbering N is per request (counter passed down through the recursive `build`), so
     nested subqueries (inside a subquery or a CTE) get their own groups and numbers.
3. **`cte_result.returns`** on the last step of a subquery group: `{kind: "value",
   value}` / `{kind: "list", values, has_null}` / `{kind: "rows", count}` (EXISTS) /
   table (FROM). The UI banner says "returns one value: 25.5", "returns the list (1, 2,
   NULL)", "returns 3 rows, so EXISTS is TRUE for every row".
4. **Reasons** (`where.py`, `steps.py` WHERE projections): `check_supported` accepts our
   own references (table name `__cte_`); operands are also evaluated for the left side of
   IN and of ANY/ALL comparisons; the explainer gets a map name → result and writes
   - comparison with a scalar: unchanged path, gives "30 > 25.5 is TRUE";
   - IN: "customer_id 3 IN subquery 1 (1, 2, 5) is FALSE"; NOT IN with NULL in the list
     and no match: "… not found, but the list contains NULL, so NOT IN is NULL";
   - EXISTS: "EXISTS subquery 1 is TRUE: it returns 3 rows, whatever the row";
   - ANY/ALL: "3 > ALL subquery 2 (1, 2, NULL) is NULL: …"; empty list → "ALL over an
     empty list is TRUE" / "ANY over an empty list is FALSE".
   SELECT with a scalar subquery: the SELECT step note "subquery 1 = 25.5".
5. **Display:** `(SELECT "c" FROM __cte_k_subquery_1)` → `(subquery 1)` in labels / SQL.
6. **Frontend:** `Pipeline` group header uses the group's kind: "WITH big",
   "FROM (…) AS t", "subquery 1 (WHERE)"; `StepBody` banners/legend use `returns`
   and say "subquery" instead of "CTE" where needed; `api.ts` types.

## Files
- backend: `cte.py` (generalised), `subquery.py` (new), `steps.py` (entry point,
  WHERE operands), `where.py` (check_supported, explainer), `joins.py` (`_source`
  accepts hoisted tables — already Table after rewrite, so only error text), tests
  `test_subquery.py` (new), `test_where*.py`, `test_api.py`, corpus 058–067.
- frontend: `Pipeline.tsx`, `StepBody.tsx`, `api.ts`, `stepView.ts` (+ tests), styles.
- docs: project-spec §5, roadmap item 9, intent decision note, spec status.

## Tasks (test first, one commit each)
- T1 Generalise the CTE materialiser (named results with kind/scope); CTE tests green.
- T2 Derived tables in FROM / JOIN (+ corpus).
- T3 Expression subqueries: collect, correlation check, scalar/IN/EXISTS/ANY/ALL
  hoisting, errors, numbering, nesting (+ corpus).
- T4 Reasons and SELECT note; `returns`.
- T5 Frontend group headers, banners, legend; tests.
- T6 `make check`, docs, merge; browser check by user.

## Risks and rollback
- Hoisting changes meaning: only for non-correlated subqueries, whose value is the same
  for every row; the corpus compares every query's last step with DuckDB on the
  original SQL.
- Large IN lists: lists are the subquery's rows (≤ step row limit); reasons list at most
  10 values then "… (N values)".
- Rollback: branch-only until merged; one commit per task.

## Verification
- `make check` green, output pasted; corpus 058–067 match DuckDB on the original SQL.
- Probe: `SELECT * FROM orders WHERE amount > (SELECT AVG(amount) FROM orders)` → groups
  [subquery 1 (WHERE): FROM orders, GROUP BY, SELECT → returns one value] [main: FROM,
  WHERE with "30 > 25.5 is TRUE", SELECT]; NOT IN with a NULL keeps 0 rows with that
  reason; correlated query → message naming roadmap item 10.
- Browser check by the user.

## Departures (build)
- Subquery references are `(SELECT * EXCLUDE (__rid) FROM <table>)` (and `SELECT 1` for
  EXISTS); they are told apart from CTE tables by the results registry, not by name.
- SELECT expressions holding a subquery without an alias get DuckDB's own column name as
  alias before hoisting, so the result keeps the name the original query gives.
- Old tests asserting "subquery in WHERE / HAVING is unsupported" end to end were replaced
  by tests of the new behaviour (spec 009 changes that); the unit tests of the parsing
  layer, which still rejects raw subqueries, stay.
