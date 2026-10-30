# 0002: Python (FastAPI) backend + React/Vite/TS frontend
Date: 2026-10-30 · Status: Final

## Context
ADR 0001 needs sqlglot and DuckDB, both best in Python. The UI is interactive: step
timeline, nested CTE steps, clicking rows to see window frames or correlated runs.

## Decision
FastAPI JSON API in `backend/`, React + Vite + TypeScript in `frontend/`. In `make dev`
the backend serves the built frontend so one command runs everything on 127.0.0.1.

## Options considered
- FastAPI + React: best fit for interactive UI; needs Node.js to build.
- FastAPI + HTMX: no Node, simple; awkward for row/frame picking and nested views.
- All-browser TS + DuckDB-WASM: no Python; loses sqlglot (see 0001).

## Consequences
Two toolchains (uv + npm) and two test runners. The API contract (StepTree JSON) is the
boundary; it should be typed on both sides.
