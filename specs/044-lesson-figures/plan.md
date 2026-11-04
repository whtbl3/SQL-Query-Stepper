# Plan 044: Figures in lessons
From: spec.md (Approved 2026-11-04) · Approved by: koldbreaks@gmail.com, 2026-11-04

## Context
Spec 044 is approved, with all five open questions answered as recommended. A lesson's Learn step now holds only paragraphs and SQL examples. The author wants to describe a picture in the lesson template and have Claude draw it.

So the Learn step gets a third block kind, a figure:
- Claude draws it as an SVG in the Quarry look (page tokens and clause colours), and it is shown inline.
- It carries a text alternative and an optional caption.
- If it shows sample data, its values must equal DuckDB's result of a query it names, and `make check` proves this.

ADR 0001 holds: nothing here computes SQL.

## Files that change

### `frontend/src/learn/lesson.ts`
Add the new block kind:
```ts
| { figure: string; alt: string; caption?: string; query?: string; shows?: (string | null)[][] }
```
- `figure` names `figures/<figure>.svg`.
- `shows` holds the rows of values the drawing displays, used only by the checks.

Add an eager raw glob, `import.meta.glob("./figures/*.svg", { query: "?raw", import: "default", eager: true })`, which gives `FIGURES: Record<name, svgText>`.

### `frontend/src/learn/figures/` (new)
One SVG per figure, with these rules:
- It has a `viewBox` and no fixed `width` or `height`.
- Colours are only `var(--color-*)`, `var(--clause-*)` or `currentColor`.
- It sets no `font-family`; CSS supplies the font.
- It has no `<script>`, no `on*` attributes and no external `href`.

### `frontend/src/learn/LessonFigure.tsx` (new)
- Renders `<figure className="lesson-figure">`.
- Inside it, `<div role="img" aria-label={alt}>` holds the SVG, injected from `FIGURES`. The SVG is trusted repo content, checked by the tests; a biome-ignore records the reason.
- The caption goes in `<figcaption>`.
- If the figure is unknown, it renders the same frame with "This figure could not be shown." plus the alt text, and the rest of the lesson still renders.

### `frontend/src/learn/UnitPage.tsx`
The `blocks.map` in the Learn step (around line 230) gets a third branch: `"figure" in block` renders `<LessonFigure>`.

The first-example lookup at line 115 is unchanged; it already filters for `"sql" in b`.

### `frontend/src/learn/learn.css`
`.lesson-figure` rules:
- The SVG takes `width: 100%; height: auto`, fitted to the text column.
- `svg text` takes `font-family: var(--font-body)`, and code labels take `var(--font-code)` through a class.
- The missing state is styled.
- The caption reuses the `.sql-block figcaption` look.

### `backend/tests/test_lessons.py`
- The shape test accepts figure blocks. Each needs a non-empty `alt`, and its SVG file must exist and follow the SVG rules above (parsed with `xml.etree`).
- New data test: for a figure with a `query`, run it through `/api/steps` with the samples loaded and take the last step's rows. Stringify them, with NULL written as "NULL", and compare as a multiset with `shows`.
- Every value in `shows` must appear as text in the SVG, so the drawing, its declared values and DuckDB all agree.
- `_queries` also includes figure queries, so they must step through like every other lesson query.

### `frontend/src/learn/LessonFigure.test.tsx` (new, vitest)
Uses `react-dom/server`'s `renderToString`:
- A known figure gives `role="img"`, the alt text and the caption.
- An unknown figure gives the fallback text and the alt text.

### First real figure
Drawn only from a `[Figure]` block in a lesson the author writes; Claude shows a preview
and adds it once approved. (Changed during the build: a figure drawn unasked for basic-09
was removed.)

### `frontend/e2e/learn.spec.ts`
- For every figure in the lesson files (skipped while there is none): it sits at its block's place.
- It has `role="img"` with a name and shows its caption.
- Its width is at most the text column's width, and the page has no horizontal scroll.

### Docs
- `docs/lesson-template.md` gets a `[Figure]` block: kind, content, data, emphasis, message, and an optional sketch.
- `docs/project-spec.md` gets the Learn block kinds and the figure checks.
- `docs/roadmap.md` gets row 44.
- `specs/044-lesson-figures/plan.md` and `tasks.md` are written from this plan, and the spec Status becomes Implemented at the end.

## Order of work (tests first)
1. Write `plan.md` and `tasks.md` into the spec folder.
2. pytest: failing figure shape, SVG and value tests, against a tiny test-only SVG fixture inside a tmp copy (`tmp_path`). Production lessons stay untouched until the real figure is approved.
3. Types, `FIGURES` glob, `LessonFigure` and the vitest render tests.
4. UnitPage branch and CSS.
5. The first figure comes with the author's first lesson that asks for one.
6. e2e test over every lesson figure, then `make check`, `make e2e` and sloplint.
7. Template, project-spec and roadmap updates; spec set to Implemented. Commit on `feat/044-lesson-figures`, then merge `--no-ff` to main. Push only if asked.

## Risks and rollback
- **Injected SVG.** The SVG is trusted repo content, and a test bans scripts, event handlers and external links.
- **Colours not following the theme.** The test bans literal colours.
- **Rollback.** Figure blocks are additive. Removing the blocks from the lesson JSON and reverting the branch restores the old Learn step; no stored progress or data changes.

## Proof (spec criterion → test)
1. Figure placed between paragraphs, caption under it: the e2e over every lesson figure.
2. Text alternative read, and a figure without one refused: vitest (`role="img"` and alt) plus the pytest shape test (empty alt fails).
3. Values equal DuckDB's result: the pytest data test (`shows` against `/api/steps`, and `shows` found in the SVG).
4. Colours from tokens, fits the column: pytest SVG rules (no literal colours, `viewBox`, no fixed size) plus the e2e width check.
5. Missing figure, rest of the lesson shows: the vitest fallback render.
6. Template shows how to ask for a figure: `docs/lesson-template.md` (reviewed in the PR).

## Verification
- `make check`: ruff, biome, pytest and vitest.
- `make e2e`.
- `sloplint --render` on `learn.css`.
- With the first real figure: open its lesson in `make dev` and check it, its caption and how it reads in the dark theme.

## Changed during the build (2026-11-04, after the author's review of basic-01)
- `backend/sqlstepper/lesson_md.py`: drafts to lesson files, and `--check` (`make
  lesson-check`); `backend/tests/test_lessons.py` keeps drafts and lessons the same.
- `frontend/src/learn/bits.tsx` (`Inline`, `TextBlock`): bold, code, lists.
- `frontend/src/learn/LearnContents.tsx`: sections and the contents rail; `heading` blocks in
  `lesson.ts`.
- `UnitPage.tsx` / `theme.ts`: the Stepper beside Learn starts closed; the remembered
  `sqlstepper.lesson-stepper` choice is gone.
- `docs/lessons/figures/<unit>.py`: the drawing script kept beside the draft.
