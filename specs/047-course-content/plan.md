# Plan 047: the three courses' content, on the course's own data

## Context
The author added 150 drafts (`docs/lessons/{1-basic,2-intermediate,3-advanced}/<chapter>/<B|I|A>NN-*.md`) and the course data (`docs/lessons/du-lieu/seed.sql`: 10 tables, built with CREATE, INSERT and UPDATE). Spec 047 is approved with all four recommendations:
1. The Sandbox keeps its samples and also offers the course data.
2. Figures come later, as `![…]` lines, from a list the author picks from.
3. The new B01 replaces `basic-01.md`.
4. Exercises that are not a SELECT become read-only worked examples.

The author's word: content first, figures not yet.

Survey of the drafts:
- **Exercises:**
  - 1155 stated results ("Kết quả"), many cut short with `*… và N dòng nữa*`.
  - 424 "Lời giải"; Advanced ones hold DDL and DML followed by `✓ Lệnh chạy thành công · …` lines.
  - Chapter practices write `## Bài N. Title`; lessons write `### Bài N. …` under `## Thực hành`.
- **Quizzes:**
  - Chapter quizzes have groups: `## Ôn lại quiz của từng bài`, then `### B04 · Title`, then `#### Câu N`; also `## Câu hỏi tổng hợp`.
  - Lessons write `### Câu N` under `## Quiz`.
- **Other text:** 140 ```` ```text ```` fences; 87 lines `*N phút đọc*`; no images at all.

## 1. Course data
- **Builder:** `backend/sqlstepper/course_data.py` (an authoring tool like `lesson_md`; runs the author's trusted file offline, never user SQL).
  - It runs `seed.sql` in a fresh DuckDB and writes `frontend/src/learn/course-data.json` as `{tables: [{name, columns: [{name, type: integer|text|date}], rows: [[string|null]]}]}`, the grid shape `/api/tables/grid` already loads, so the types stay as the seed declares them.
  - Command: `make course-data`.
  - A test rebuilds it and compares, so the JSON never drifts from the seed.
- **Frontend** (`App.tsx`):
  - The `loadSamples` logic becomes `loadSet(set)`. Beside a lesson the set is the course data, loaded with `loadGrid`; the Sandbox's examples keep the samples.
  - The Sandbox gets a "Load the course data" action (`Examples.tsx`).
  - The same names (customers, orders, products, employees) are replaced on a switch, as missing or changed sample tables are today.
- **Backend tests** (`tests/test_lessons.py` `client`): load the course data, not the samples.

## 2. Converter (`backend/sqlstepper/lesson_md.py`)
- **Drafts:**
  - `DRAFTS` is every `[123]-*/**/*.md`.
  - The unit comes from the file name: `B07-…` → `basic-07`, `I` → intermediate, `A` → advanced.
  - `check`, `main` and `watch` find a unit's draft by that name.
  - The old `docs/lessons/basic-01.md` is removed.
- **Reading time:** `*N phút đọc*` → top-level `minutes: N`.
- **Fences:** ```` ```text ````, ```` ```python ```` and any non-SQL fence → a `plain` block.
- **SQL that is shown, not run:** a SQL block that is not a single SELECT on the course tables gets `"run": false` (checked with sqlglot: `Select`/`Union`/… only, tables ⊆ course tables or the query's CTEs).
- **Stated results:**
  - A `**Kết quả:**` table under a Learn SQL block → a `table` block flagged `"result": true`, shown under the example.
  - The total from `… và N dòng nữa` is kept as `"more": N`.
- **Quiz:**
  - Accepts `### Câu N` and `#### Câu N`.
  - A group heading (`### B04 · Title`, `## Câu hỏi tổng hợp`) sets `from` on the questions under it.
  - Text before the first question in a quiz-only unit → `quiz.intro`.
- **Practice:**
  - Accepts `## Bài N.` in practice-only units, with text before the first exercise → `practice.intro`.
  - An exercise is **checkable** when its solution's first SQL is a runnable SELECT. Its later blocks (more SQL, text, notes) become `after: Block[]` (replacing the `explain` string), shown once it is solved.
  - Otherwise it is **worked**: `worked: true` with `solution: Block[]` (SQL shown with `run: false`, `✓ …` lines as text, stated result tables), read, never checked.
  - `Kết quả` after a checkable reference is checked, not kept.
- **Units without a draft** keep "No content yet".

## 3. Screens
- **Unit head** (`UnitPage.tsx`, `bits.tsx`): an inline-SVG clock icon (token colours, `aria-hidden`) plus "5 phút đọc" in the meta line when `minutes` is set.
- **Learn:**
  - "Run in Stepper" only on blocks without `run: false`.
  - A `result` table renders under its example ("Kết quả", then "… và N dòng nữa").
- **Quiz** (`Quiz.tsx`): `intro` shown before the first question; `from` shown above each question as a small label.
- **Practice** (`Practice.tsx`):
  - `intro` shown; `after` blocks shown once solved.
  - A worked exercise shows its task and its solution blocks, plus a "Mark as read" button. It counts as solved, with no Check and no editor needed.
  - A practice step whose exercises are all worked is done when all are read.
- **Shared rendering:** one `LessonBlocks` component renders `Block[]` for Learn, `after` and `solution`, factored out of the Learn map in `UnitPage.tsx`.
- **Curriculum** (`curriculum.ts`):
  - A unit's Practice is available when the unit runs, or when its content's exercises are all worked (Advanced beyond SELECT).
  - `canBeDone`, `counts` and `nextUnit` take that into account through `hasContent`. The spec 045 "not available" stays only for practices with no content.
- **Sign-in:** unchanged (Intermediate and Advanced need sign-in).

## 4. Content
- Convert all 150 drafts → `frontend/src/learn/lessons/<unit>.json`, by `make lesson` (all).
- **e2e fixtures** (`frontend/e2e/fixtures/lessons/`): rewrite their queries for the course data (`full_name`, `city`…). The e2e build still uses them over real files, so the screens stay tested as content changes.

## Tests first
- **pytest `test_lessons.py`:**
  - The course-data build equals the JSON.
  - The unit comes from the file name; minutes are read.
  - Chapter-quiz groups and `####` questions; `## Bài N.` exercises; worked versus checkable exercises; `run: false` for DDL.
  - A stated result matches DuckDB's, both whole and cut short (shown rows are DuckDB's first rows when the query orders them, else contained; the total equals shown + N).
  - Every runnable query of every lesson steps through on the course data; every checkable reference is its own answer.
- **vitest:** the clock line; `LessonBlocks` with a result table; Practice worked flow ("Mark as read" marks solved); curriculum availability for an Advanced worked practice.
- **e2e:** B12 exercise 1 solved on course data; A06 shows worked examples with no Check button and can be finished; a chapter quiz shows "B04 · …" labels; the reading time is visible on B01.

## Out of scope (from the spec)
- Figures (a later step: a list first).
- Grading tolerance.
- Per-lesson Advanced databases.
- Any text change in the drafts.

## Verification
- `make course-data`, `make lesson` (all), `make lesson-check` (all OK; a summary of notes per course).
- `make check` and `make e2e` green; paste the output.
- Screenshots: B01 head with the clock, B12 practice solved, A06 worked example, B11 chapter quiz.
- Commits on `feat/047-course-content`, in steps: data, converter, screens, content. No merge or push until asked.
- If a draft fails to convert (a format not covered), report the list of drafts and what fails, rather than editing the draft.
