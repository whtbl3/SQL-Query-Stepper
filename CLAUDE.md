# SQL Query Stepper

Localhost web tool that steps through a SELECT query in logical order (FROM → JOIN → WHERE → GROUP BY → …) on small tables and explains every row change; DuckDB is the reference for correctness.
Goal and scope: @docs/intent.md
Full spec: docs/project-spec.md (read when needed; not loaded every session).

## Commands
- Check everything (the only quality gate, there is no CI): `make check`
- Lint: `make lint` · Test: `make test` · Format: `make format`
- Install deps: `make install` · Run app: `make dev` → http://127.0.0.1:8000 · UI hot reload: `make dev-ui` (next to `make dev`)
- Node comes from nvm and is not on PATH in non-interactive shells; the Makefile adds it. Prefer `make` targets over raw `npm`/`npx`.

## Rules that are easy to break
- IMPORTANT: User SQL is untrusted. Accept only a single SELECT (checked on the sqlglot AST) and run it on a DuckDB connection with `enable_external_access = false`. Never weaken this.
- Never read or edit `.env` or other secret files; use `.env.example`.
- If a test fails, fix the code, not the test.
- Every intermediate table is computed by DuckDB from a derived query (ADR 0001). Never re-implement SQL semantics in Python or TS; unsupported SQL raises `UnsupportedFeature`.

## Workflow
- New feature: run `/new-feature`. Do not write code before the spec is approved.
- One-sentence change (typo, small fix, docs): just do it, no spec.
- Non-trivial change: use plan mode first.
- Before saying "done": run `make check` and paste the output.
- Commits: small, imperative mood, in English.

## Language
- Code, comments, docs, commit messages: English. Chat with the user in Vietnamese.

## When to edit this file
- Claude repeats a mistake → add one line here.
- A rule must never be broken → make it a hook in `.claude/hooks/` instead.

# Visual style: Claude-inspired
Warm, calm, editorial. Inspired by Claude's interface; do not use Anthropic/Claude logos or brand assets.

## Colors (light)
- Background: #FAF9F5 (warm cream); surfaces/cards: #FFFFFF or #F5F4EE
- Text: #1F1E1D primary, #6B6A65 muted
- Borders: #E8E6DC, 1px, subtle
- Accent: #D97757 (terracotta), hover #C15F3C; use sparingly for primary actions, focus rings, active states

## Colors (dark)
- Background: #262624; surfaces: #30302E
- Text: #F5F4EE primary, #A3A29C muted
- Borders: #3E3E3A; accent stays #D97757

## Typography
- Headings: serif (Source Serif 4, self-hosted via @fontsource; this is a Vite app, not Next.js), regular weight, no heavy bold
- Body/UI: Geist Sans; SQL editor and code: Geist Mono
- Comfortable line-height (1.6 for prose), restrained sizes

## Shape & spacing
- Radius: 8px controls, 12–16px cards and panels
- Minimal or no shadows; separate areas with borders and background tone
- Generous whitespace; 4px spacing scale; centered, focused content

## Motion
- Subtle: 150–200ms ease-out on hover/focus; no bouncy or flashy animations

## Implementation
- Define colors as CSS variables / Tailwind theme tokens; never hardcode hex in components
- Support light and dark mode via the tokens
