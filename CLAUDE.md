# SQL Query Stepper

Localhost web tool that steps through a SELECT query in logical order (FROM → JOIN → WHERE → GROUP BY → …) on small tables and explains every row change; DuckDB is the reference for correctness.
Goal and scope: @docs/intent.md
Full spec: docs/project-spec.md (read when needed; not loaded every session).

## Commands
- Check everything (the only quality gate, there is no CI): `make check`
- Browser layout tests (Playwright; run after any UI change): `make e2e`
- Lint: `make lint` · Test: `make test` · Format: `make format`
- Install deps: `make install` · Run app: `make dev` → http://127.0.0.1:8000 · UI hot reload: `make dev-ui` (next to `make dev`)
- Node comes from nvm and is not on PATH in non-interactive shells; the Makefile adds it. Prefer `make` targets over raw `npm`/`npx`.

## Rules that are easy to break
- IMPORTANT: User SQL is untrusted. Accept only a single query whose parts are all SELECTs (one SELECT, or UNION / INTERSECT / EXCEPT of SELECTs; checked on the sqlglot AST) and run it on a DuckDB connection with `enable_external_access = false`. Never weaken this.
- Never read or edit `.env` or other secret files; use `.env.example`.
- If a test fails, fix the code, not the test.
- Every intermediate table is computed by DuckDB from a derived query (ADR 0001). Never re-implement SQL semantics in Python or TS; unsupported SQL raises `UnsupportedFeature`.

## Workflow
- New feature: run `/new-feature`. Do not write code before the spec is approved.
- One-sentence change (typo, small fix, docs): just do it, no spec.
- Non-trivial change: use plan mode first.
- Before saying "done": run `make check` (and `make e2e` for UI changes) and paste the output.
- Commits: small, imperative mood, in English.

## Language
- Code, comments, docs, commit messages: English. Chat with the user in Vietnamese.

## When to edit this file
- Claude repeats a mistake → add one line here.
- A rule must never be broken → make it a hook in `.claude/hooks/` instead.
