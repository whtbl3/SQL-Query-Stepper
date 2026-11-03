# Plan 040 — Learning platform around the Stepper (interface first)

## Context
Spec `specs/040-learning-platform/spec.md` (Approved 2026-11-03) turns the single-screen
SQL Query Stepper into a local learning platform: a knowledge map, three courses, and
lessons whose every query opens in the existing Stepper. This round builds the
**interface**; content comes later, so exactly one short lesson (WHERE and NULL) proves the
lesson screen end to end, and every other topic shows "no content yet". Desktop only.
The Stepper's logic, behaviour and interactive UI stay as they are.

User decisions in this conversation: "/" becomes the knowledge map, the Stepper moves to
`/sandbox`, and the e2e suite may change **only** its `page.goto("/")` URLs (no assertion
changes). Recommendations accepted: sample tables as datasets, content as repo files checked
against DuckDB, lessons in English, set comparison unless an order is asked, no hard locks.

First action after approval: write this plan as `specs/040-learning-platform/plan.md` and the
task list below as `tasks.md`.

## Design (Hallmark, app scope)
- **Theme: Wayfind** (dealt 1/3, seed `local-sql-learning-platform-d779·095119f7·2026-11-03·r0`):
  signage on cool grey paper, blue-black ink, Chivo Mono throughout, square 2px borders,
  cobalt for what is live, amber for figures on ink. Colourway follows the app's existing
  theme toggle: `night` for dark (the default), `platform` for light.
- **Signature: the map is the SELECT line.** One horizontal line of ten stations in logical
  order (FROM, JOIN, WHERE, GROUP BY, HAVING, window, SELECT, DISTINCT, ORDER BY, LIMIT),
  each station marked with the Stepper's own clause colour as a small square (the theme's
  "network line colour"). Topics hang under the station they teach as bordered plates;
  non-clause topics (functions, CASE, subqueries, CTEs, set operators) hang under the clause
  they are used in. Advanced topics are a separate "Beyond SELECT" block of rows below.
  The current topic is the one cobalt station ("you are here"). Not Hyperskill's tree,
  cards and spaghetti graph.
- Picking a topic opens a detail panel on the right: state, course, direct prerequisites
  and what it leads to (as links), its parts, and Start / Continue. A course choice set
  (All, Basic, Intermediate, Advanced; square cells) dims topics outside the course and
  shows that course's learned count, computed from stored progress.
- **The Stepper is not restyled** in this feature (Wayfind applies to the new screens only;
  a Stepper restyle is a later, separate change).
- Fonts self-hosted (local-only constraint): `@fontsource/chivo-mono` (400/500/800), pinned.
- Hallmark tokens/base from `theme.mjs scaffold wayfind --scope app` into `src/learn/`;
  every base rule **scoped under `.learn`** so the Stepper's global styles and body never
  change. Stamp + critique at the top of `src/learn/learn.css`; sweep with
  `sloplint --scope app --url http://127.0.0.1:8000/`.

## Screens and routes (hash routing, no new router dependency)
| Route | Screen |
|---|---|
| `#/` (and empty) | Knowledge map |
| `#/learn/<topic>/<part>` | Lesson: lesson column (Wayfind) left, embedded Stepper right |
| `/sandbox` | The current Stepper screen, unchanged except one "Map" link in its header |

Shell top bar on map and lesson (ink bar): wordmark, Map, Sandbox, Continue (last part
in progress, hidden when none), theme toggle, motion toggle — both calling the existing
`applyTheme` / `applyMotion` in `src/theme.ts`.

**Lesson screen:** part strip at the top of the lesson column (square cells, one per part,
each labelled Theory / Quiz / Practice with its done state). States drawn: in progress,
done, no content yet, practice not available (Advanced), running, query error, empty result,
wrong answer, correct.
- *Theory:* short text + SQL example blocks, each with "Run in Stepper".
- *Quiz:* one question, options as a square choice set, Check; a wrong pick shows that
  option's explanation; correct marks the part done.
- *Practice:* task text, the tables it uses, "Check my query". It runs the editor's SQL in
  the Stepper (so its steps stay open) and calls `/api/check`; feedback names columns that
  differ, missing rows, extra rows (count + up to 3 rows each, from DuckDB), wrong order
  when the exercise is ordered, or the Stepper's own error / "no rows".

## Stepper integration (move, do not rewrite)
`src/App.tsx` keeps all its state and handlers. Changes:
1. Rename the component to `Stepper` (keep `App` as a thin router in a new `src/Shell.tsx`
   or keep the file name and export both — decided at task 1; no logic moves).
2. Props, all optional, defaults = today's behaviour:
   - `embedded?: boolean` — hides its own top header; `.app.embedded { height: 100% }`;
     tables panel starts closed and its open state is not written to storage.
   - `request?: { sql: string; run: boolean; nonce: number }` — on a new nonce, either
     `tryExample(sql)` (loads/repairs sample tables, sets SQL, runs; existing function) or
     just `setSql(sql)`.
   - `onSqlChange?(sql)` and `onRan?(result: { sql; ok; error? })` — so the lesson column
     can check the editor's query and show the run state.
3. Sandbox header gets one link to `#/`. Nothing else in the Stepper's UI changes.

## Backend: `/api/check`
- `POST /api/check {sql, reference, ordered}` → `{correct, columns: {expected, got},
  missing: {count, rows}, extra: {count, rows}, order_ok}` or the existing 400 error shape.
- Both queries validated with the existing `_parse_query` in `backend/sqlstepper/steps.py`
  (made public as `parse_query`; still single SELECT / set op of SELECTs only). Run on the
  existing `engine` under `_engine_lock` (`backend/sqlstepper/app.py`), external access off.
- Comparison computed by DuckDB (ADR 0001): column names/count first; then
  `(learner) EXCEPT ALL (reference)` and the reverse, built with sqlglot expressions, never
  string concatenation; ordered exercises compare row lists by position in DuckDB via
  `row_number()`. New module `backend/sqlstepper/check.py`.

## Content and progress (frontend)
- `src/learn/curriculum.ts`: courses (Basic, Intermediate, Advanced) and topics
  `{id, title, course, station | "beyond", prerequisites[], leadsTo derived}` — the user's
  topic list from the request, nothing more. Pure data + pure helpers (`topicState`,
  `continueTarget`, `courseCounts`) with vitest tests.
- `src/learn/topics/where-null.json`: the one lesson (theory with an example on the sample
  `customers` table, one quiz, one exercise with a reference query). No result is typed in
  the content; results always come from DuckDB at run time.
- `src/learn/progress.ts`: localStorage `sqlstepper.progress` (`{done: {topic: [part]},
  last: {topic, part}}`), try/catch like `src/theme.ts`.
- Backend test `backend/tests/test_lessons.py` loads `samples.json` tables and runs every
  example and reference query in every topic file through `build_steps` and `/api/check`
  (reference vs itself is correct).

## Files
- **Edit:** `frontend/src/App.tsx` (props + embedded + header link), `frontend/src/main.tsx`
  (render the shell), `frontend/src/styles.css` (only `.app.embedded`),
  `frontend/e2e/layout.spec.ts` (only `goto("/")` → `goto("//sandbox")`, 2 places),
  `frontend/package.json` (+ `@fontsource/chivo-mono`), `backend/sqlstepper/app.py`
  (route), `backend/sqlstepper/steps.py` (expose `parse_query`), `docs/intent.md`,
  `docs/project-spec.md`, `docs/roadmap.md`.
- **Create:** `frontend/src/Shell.tsx`, `frontend/src/learn/{router.ts, curriculum.ts,
  progress.ts, KnowledgeMap.tsx, TopicPanel.tsx, LessonPage.tsx, TheoryPart.tsx,
  QuizPart.tsx, PracticePart.tsx, tokens.css, base.css, learn.css, topics/where-null.json}`
  + their `*.test.ts`; `backend/sqlstepper/check.py`, `backend/tests/test_check.py`,
  `backend/tests/test_lessons.py`; new e2e `frontend/e2e/learn.spec.ts`.
- **Delete:** none.

## Tasks (tests first, each independently testable)
1. Write `plan.md` / `tasks.md`; update intent, project-spec (screens), roadmap (#40 In progress).
2. Backend `check.py` + `/api/check` with `test_check.py` (correct, wrong columns, missing,
   extra, ordered, empty, not-a-SELECT rejected, DuckDB error).
3. `router.ts`, `curriculum.ts`, `progress.ts` + vitest tests.
4. Stepper props (`embedded`, `request`, `onSqlChange`, `onRan`) with defaults; `Shell.tsx`
   routes; sandbox at `/sandbox`; e2e `goto` URL change; `make e2e` must stay green.
5. Scaffold Wayfind, scope base, fonts; shell top bar.
6. Knowledge map + topic panel (all four topic states, course filter, continue).
7. Lesson page: part strip, theory, quiz, practice + feedback; `where-null.json`;
   `test_lessons.py`.
8. `learn.spec.ts`: map opens at `/`; continue lands on the right part; run example →
   Stepper steps visible; wrong answer → feedback + steps open; correct → part done and map
   updates; no-content topic page; Advanced shows "practice not available yet".
9. Hallmark sweep (sloplint --scope app, gates, finish review), `make check`, `make e2e`.

## Risks and rollback
- **Stepper regressions from the props:** every prop optional with today's default; the 42
  layout tests run on `/sandbox` unchanged. Rollback: revert the App.tsx commit; Shell can
  render `<Stepper/>` alone.
- **Global CSS leaking** from Wayfind base into the Stepper: everything scoped to `.learn`;
  the sandbox e2e catches layout drift.
- **Shared DuckDB tables:** lessons use the sample tables through the existing
  `loadSamples` repair (spec 039), so user tables are left alone.
- **Mono prose readability:** Chivo Mono at ≥16px, measure ≤ 64ch; revisit if it reads poorly.
- Each task is its own commit on `feat/040-learning-platform`; revert per commit.

## Verification
- `make check` (ruff, biome, tsc, pytest incl. `test_check.py` / `test_lessons.py`, vitest)
  and `make e2e` (42 existing tests on `/sandbox` + `learn.spec.ts`); outputs pasted.
- Manual on `make dev` at 1440×900 and 1280×800, dark and light: map → topic → lesson →
  run example → wrong answer → fix → correct → back to map shows learned count.
- Hallmark: `sloplint frontend/src/learn --genre modern-minimal --scope app --render --url
  http://127.0.0.1:8000/` clean of FAIL; REFLEX fixed or waived on the stamp.
- Report: what changed, what was kept, what is not implemented (content beyond one lesson,
  practice for Advanced, mobile, Stepper restyle).

## Departures from the plan
- T4: the sandbox is the path `/sandbox` (served by the backend), not the hash `#/sandbox`:
  `page.goto` to the same hash URL twice does not reload the page, so tests that open the
  sandbox twice found the old screen. The e2e change is still the URL only.
- T5: the Wayfind base is scoped to `.wf` (the bar, the map, the lesson column), not to the
  whole `.learn` tree: inherited font and colour otherwise reached the embedded Stepper.
- T6/T7: the topic panel lives in `KnowledgeMap.tsx` and the three part kinds in
  `LessonPage.tsx` (no separate files); answer wording is `feedback.ts` with its own tests.
