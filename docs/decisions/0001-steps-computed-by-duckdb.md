# 0001: Steps are computed by DuckDB via query decomposition
Date: 2026-10-30 · Status: Final

## Context
Each logical step (FROM, JOIN, WHERE, ...) must show a correct intermediate table, and
the final result must match DuckDB. Re-implementing SQL semantics (NULLs, types,
window frames) is large and easy to get subtly wrong.

## Decision
Parse the user's query with sqlglot. For each step, build a SQL query that returns
"the table so far" (e.g. FROM + JOIN only; then + a `__keep` column for the WHERE
predicate) and execute it in DuckDB. Explanations come from diffing consecutive steps
by hidden row ids, and from evaluating predicates as extra columns.

## Options considered
- Query decomposition + DuckDB: correct by construction, least code; explanations
  limited to what SQL can compute.
- Own interpreter, DuckDB only in tests: full control of explanations; several times
  more work and a constant risk of diverging from DuckDB.
- DuckDB-WASM in browser: no backend; no mature SQL rewriter in JS.

## Consequences
Easier: correctness, new SQL features mostly need a new decomposition rule.
Harder: steps that are not expressible as a standalone query (window frames,
correlated subqueries) need extra helper queries. Reversible per step kind: a single
step can switch to a custom evaluator without changing the API.
