# Tech stack

| Area | Choice | Why | Alternatives considered |
|---|---|---|---|
| Language | Python 3.12 (backend), TypeScript (frontend) | sqlglot and DuckDB are first-class in Python; TS for a typed interactive UI | Full TS in browser with DuckDB-WASM |
| Framework | FastAPI + uvicorn; React + Vite | Small JSON API; React fits nested, interactive step views | HTMX (no build, but weak for interactive row/frame picking) |
| SQL parsing | sqlglot (dialect `duckdb`) | Mature parser and AST rewriter, knows DuckDB dialect | DuckDB `json_serialize_sql` (raw AST, harder to rewrite) |
| Storage | DuckDB in-memory | It is the reference engine; loads CSV natively | SQLite (different semantics from reference) |
| Python tooling | uv | Manages Python 3.12 and deps in one tool | pip + venv, poetry |
| Tests | pytest (backend), Vitest (frontend) | Standard, fast | unittest, Jest |
| Lint / format | ruff (Python), Biome (TS) | One fast tool per language, lint + format | flake8 + black, ESLint + Prettier |
| CI/CD | None. `make check` locally + pre-commit hooks | Single user, localhost only; no deploy | GitHub Actions (dropped: not needed for a personal local tool) |
| Hosting | localhost only (127.0.0.1) | Single user, see intent | — |

## Conventions
<!-- Folder layout, naming, error handling: only what a newcomer can't infer. -->
- Layout: `backend/` (package `sqlstepper`, tests in `backend/tests/`), `frontend/`.
- `make dev` builds the frontend and the backend serves it from `frontend/dist`.
- Correctness corpus: `backend/tests/corpus/*.sql` on shared fixture tables; each query
  is checked against DuckDB directly.
- Unsupported SQL raises `UnsupportedFeature(name)`; never return a partial guess.
- Requires Node.js 20+ for the frontend.
