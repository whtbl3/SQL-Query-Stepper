# Rule: `make check` is the only quality gate (no CI). Run it before every commit.
.PHONY: install format lint test check e2e media start dev serve dev-ui lesson-check lesson lesson-watch lesson-dev content-validate content-schemas content-test content-audit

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

# A lesson draft's format, read only: `make lesson-check ID=basic-01` (no ID: every draft).
lesson-check:
	cd backend && uv run python -m sqlstepper.lesson_md --check $(ID)

# Rebuild a lesson from its draft (`make lesson ID=basic-01`; no ID: every draft). Figures
# already drawn are kept. `make dev` serves a build: refresh after `make dev` again, or use
# `make dev-ui` (http://127.0.0.1:5173), which shows the change at once.
lesson:
	cd backend && uv run python -m sqlstepper.lesson_md $(ID)

# The course's own tables (spec 047), from docs/lessons/du-lieu/seed.sql.
course-data:
	cd backend && uv run python -m sqlstepper.course_data

# Rebuild every lesson whose draft is saved, until Ctrl+C; pair it with `make dev-ui`.
lesson-watch:
	cd backend && uv run python -m sqlstepper.lesson_md --watch

# Browser tests of the layout (Playwright, Chromium). Needs `npx playwright install
# chromium` once, and its system libraries (`sudo npx playwright install-deps`).
e2e:
	cd frontend && npx tsc --noEmit && npx vite build --mode e2e && npx playwright test

# README screenshots and GIF (docs/media), taken from the running app with Playwright.
media:
	cd frontend && npm run build && npx playwright test --config playwright.media.config.ts
	cd docs/media && ffmpeg -y -loglevel error -ss 1.5 -i video/*.webm \
	  -vf "fps=10,crop=1140:860:300:0,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" \
	  playing.gif && rm -rf video

# Build the UI, then serve API + UI on http://127.0.0.1:8000
# A .env next to this file (git-ignored), if there is one, sets the server's environment,
# e.g. the model's API key (spec 038); see .env.example.
start:
	@bash scripts/start-dev.sh

# One address for development: the API (:8000, reloads on save) and the app with hot reload,
# both in one terminal. Open http://localhost:5173 only; Ctrl+C stops both.
dev:
	@trap 'kill 0' EXIT; \
	( cd backend && set -a && { [ ! -f ../.env ] || . ../.env; } && set +a && \
		CHALKLINE_ENABLE_DRAFT_GRADING=1 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --reload ) & \
	( cd frontend && npm run dev -- --clearScreen false ) & \
	sleep 3; echo; echo "  Chalkline: http://localhost:5173"; echo; wait

# The built app as it ships, from the API server alone (http://127.0.0.1:8000).
serve:
	cd frontend && npm run build
	cd backend && set -a && { [ ! -f ../.env ] || . ../.env; } && set +a && \
		CHALKLINE_ENABLE_DRAFT_GRADING=1 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --reload

# The app with hot reload alone, beside a server already on :8000.
dev-ui:
	cd frontend && npm run dev

# Writing lessons: the app with hot reload (http://127.0.0.1:5173) and every draft rebuilt
# on save, in one terminal; it uses a server already on :8000 (`make dev`) or starts one.
# Ctrl+C stops what it started.
lesson-dev:
	@trap 'kill 0' EXIT; \
	if curl -s -o /dev/null http://127.0.0.1:8000/api/session; then \
	  echo "Using the server already on :8000"; \
	else \
	  ( cd backend && set -a && { [ ! -f ../.env ] || . ../.env; } && set +a && \
	    CHALKLINE_ENABLE_DRAFT_GRADING=1 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --reload ) & \
	fi; \
	( cd backend && uv run python -m sqlstepper.lesson_md --watch ) & \
	( cd frontend && npx vite --host 127.0.0.1 --port 5173 --strictPort ); wait

# File-Based Content System v1 (strict validation is also part of every Vite build).
content-validate:
	cd backend && uv run python -m sqlstepper.content_system
	cd backend && uv run python -m sqlstepper.python_content

content-schemas:
	cd backend && uv run python -m sqlstepper.content_system --schemas ../content/schemas

content-test:
	cd backend && uv run pytest -q tests/test_content_system.py tests/test_python_course.py
	cd frontend && npx vitest run src/content

content-audit:
	cd frontend && node scripts/check-content-artifacts.mjs

# Sales Orders v1: separate PostgreSQL dataset lifecycle, no product SQL runner.
.PHONY: dataset-init dataset-test dataset-test-single dataset-review
dataset-init:
	./datasets/sales_orders_v1/manage.sh init

dataset-test:
	./datasets/sales_orders_v1/manage.sh test

dataset-test-single:
	python3 datasets/sales_orders_v1/run_tests.py --single

dataset-review:
	python3 datasets/sales_orders_v1/package_review.py

# Native PostgreSQL read-only runner. Provisioning is explicit, never an API side effect.
.PHONY: runner-init runner-test runner-unit-test
runner-init:
	./datasets/sales_orders_v1/manage.sh runner-init

runner-test:
	./datasets/sales_orders_v1/manage.sh runner-test

runner-unit-test:
	cd backend && uv run pytest -q tests/test_pg_policy.py tests/test_pg_runner.py tests/test_pg_api.py
