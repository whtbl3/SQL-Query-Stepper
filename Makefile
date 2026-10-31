# Rule: `make check` is the only quality gate (no CI). Run it before every commit.
.PHONY: install format lint test check e2e dev dev-ui

# Node is installed with nvm locally; non-interactive shells don't load it.
NVM_NODE_BIN := $(lastword $(sort $(wildcard $(HOME)/.nvm/versions/node/v20*/bin)))
ifneq ($(NVM_NODE_BIN),)
export PATH := $(NVM_NODE_BIN):$(PATH)
endif

install:
	cd backend && uv sync
	cd frontend && npm ci

format:
	cd backend && uv run ruff format . && uv run ruff check --fix .
	cd frontend && npx biome check --write .

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npx biome ci . && npx tsc --noEmit

test:
	cd backend && uv run pytest -q
	cd frontend && npx vitest run

check: lint test
	@echo "check: all green"

# Browser tests of the layout (Playwright, Chromium). Needs `npx playwright install
# chromium` once, and its system libraries (`sudo npx playwright install-deps`).
e2e:
	cd frontend && npm run build && npx playwright test

# Build the UI, then serve API + UI on http://127.0.0.1:8000
dev:
	cd frontend && npm run build
	cd backend && uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --reload

# Vite dev server with hot reload; proxies /api to `make dev`
dev-ui:
	cd frontend && npm run dev
