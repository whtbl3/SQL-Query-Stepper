# Plan 012: Highlight the SQL of each step
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

## Context
Steps are built level by level from SQL text that sqlglot regenerates (CTE bodies,
subquery bodies, set-operation parts, correlated bodies with outer values written in), so
positions in the user's text are lost below the top level. Probes (sqlglot 30): leaf nodes
(identifiers, literals, function names, stars) carry `meta.start/end` in the original
text; the tokenizer gives every token's type and offsets (comments are not tokens).
Regenerated text re-parses into the same tree shape, so a node can be found again by its
*path* (arg name + index from the root).

## Design
**Paths (backend).** The recursive builder becomes `_build_query(…, path)`; `build_steps`
stays the public entry (same signature for callers) and, at the top only, adds highlights.
Every step gets a private `_path` (not serialised): the path, in the user's tree, of the
query (Select or set operation) that produced it, set only where unset (like `scope`).
Children get composed paths:
- CTE i: `path + with_.expressions[i].this`; the main query keeps `path`.
- Subquery: the body's path inside the current query, computed before SELECT aliases are
  wrapped around it (`subquery.py`); correlated entries keep it for their later build,
  and the per_row step points at the subquery itself.
- Set operation: parts by `this` / `expression` (through a parenthesis); combine steps and
  ORDER BY / LIMIT over the result point at the operator node.

**Spans (new `highlight.py`).** Given the user's text, its tree and token list, for each
step: `highlight = {main: [[start, end]], reads: [...], context: [...]}` (end exclusive,
code-point offsets):
- A clause node's span: from its keyword token (found by walking back from its first leaf
  over the tokens that may lead it: WHERE, GROUP BY, LEFT OUTER JOIN, a comma join, …) to
  the last token before the next clause keyword or closing parenthesis at the same depth.
- FROM: first source; JOIN: the n-th join of that query (n-th join step); WHERE / GROUP BY
  / HAVING / QUALIFY / ORDER BY / LIMIT+OFFSET: that clause; SELECT: the select list;
  DISTINCT: the word (and ON (…)); window: its functions (same grouping as `window.py`);
  per_row: the subquery, reads = its outer columns; combine: the operator word(s), reads =
  both sides; group: reads = aggregates outside subqueries in SELECT / HAVING / QUALIFY /
  ORDER BY.
- Context: for steps with a scope, the CTE / subquery (with its parentheses) / part.
- No span found (a clause with no positioned leaf) → that part is left out, never wrong.

**Frontend.** `SqlEditor` takes `highlight` and a colour; a CodeMirror state field draws
mark decorations (`cm-step-main` tinted with the clause colour, `cm-step-reads` dotted
underline, `cm-step-context` faint) and scrolls the first main span into view. `App`
passes the current step's highlight only while the editor text equals the text that was
run. Offsets are converted from code points to UTF-16 (`highlight.ts`, tested).

## Files that change
- backend: `steps.py`, `cte.py`, `subquery.py`, `correlated.py`, `setop.py`, new
  `highlight.py`; tests `test_highlight.py` (new).
- frontend: `api.ts`, `SqlEditor.tsx`, `App.tsx`, `highlight.ts` (new) + test, `styles.css`.
- docs: project-spec §5, roadmap, spec status.

## Order of work
1. Paths threaded through every route; tests that each step's path resolves to the right
   node (CTE, subquery, correlated, set operation, nested).
2. Spans per step kind, context and reads; tests on exact substrings, with comments, odd
   spacing and repeated keywords.
3. Frontend decorations, scroll, stale-text rule, offset conversion; tests.
4. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- A regenerated body re-parses into a different shape → its path points at a wrong or
  missing node. Guard: resolving a path checks the node type; a mismatch gives no
  highlight for that step (never a wrong one); tests cover every route.
- Token boundary rules miss a case → span too long or short; tests compare substrings.
- Rollback: branch-only until merged; the highlight is additive (no step data changes).

## Proof
- Criteria 1, 7, 9: `test_highlight.py` (each kind; CTE + main WHERE; comments/spacing).
- Criteria 2–5: `test_highlight.py` (reads, context, per_row, combine).
- Criterion 6, 8: frontend (scroll call, highlight dropped when text differs) + browser.

## Departures (during the build)
- Paths live in a small module of their own (`paths.py`), shared by the step builders
  and `highlight.py`.
- A clause with no positioned leaf (GROUP BY ALL, WHERE TRUE, LIMIT NULL) gets no span,
  as planned; a GROUP BY step without GROUP BY (aggregates only) highlights only its
  aggregates (reads), and the editor scrolls to them.
