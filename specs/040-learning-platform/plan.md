# Plan 040 (revision 2) — Courses, sections and lessons; a new look; the Stepper restyled

## Context
The first build of spec 040 (branch `feat/040-learning-platform`, not merged) made a
knowledge map the home screen with abstract topics, in the Wayfind theme (mono, square
borders). The user rejected it: a learning platform is organised as **course → section →
lesson** (as most platforms are), the map had no relation to the three courses, and the
theme is ugly. They supplied the full outline (Basic 50, Intermediate 50, Advanced 50
lessons in sections, each lesson a plain lesson, a QUIZ or a PRACTICE) and a design brief:
calm dark theme, rounded cards with generous spacing, one accent colour, large clear
sans-serif, visible progress bars; sans for headings and text, monospace only for SQL and
clause labels; fewer borders (group by background, space, weight); good contrast in every
selected, hover and focus state; no stars, dots, italic labels or decoration; the Stepper
is the centrepiece and its data changes must be easy to see; no invented numbers or
features; desktop only (≥1280px).

Answers given now: UI in **English**, lesson and section titles **verbatim Vietnamese** from
the outline; knowledge map becomes **a tab inside each course**; the Stepper is
**restyled, layout kept**. Unchanged: no hard locks, progress in localStorage, `/sandbox`,
`/api/check`, sample tables as data, results always from DuckDB.

## Information architecture
| Route | Screen |
|---|---|
| `/#/` | Home: the lesson to continue, and the three courses with their progress |
| `/#/course/<basic\|intermediate\|advanced>` | Course: header with progress and Continue; tab **Outline** (default) |
| `/#/course/<id>/map` | Course: tab **Knowledge map** |
| `/#/lesson/<lesson-id>` | Lesson: lesson column + embedded Stepper |
| `/sandbox` | The Stepper alone (as now) |
Old `#/map/…` and `#/learn/…` hashes fall back to Home.

- **Home:** a large Continue card (course, section, lesson title, type, the course's progress
  bar "n of 50 done", primary "Continue lesson", the next lesson named); with no progress it
  offers the first lesson of Basic. Below, three course cards: title, "50 lessons in 6
  sections", how many have content, progress bar, "Open course".
- **Course, Outline:** h1, counts, large progress bar, primary Continue (last lesson opened in
  this course, else first not done). Type filter (All, Lessons, Quizzes, Practice) as a
  segmented control. Each section is a rounded card: title, "k of n done", thin bar; lesson
  rows: number, title, type word for Quiz / Practice, state at the right (Done with a check
  icon, In progress, Next up, No content yet). The current lesson row is tinted with the
  accent, the next one carries "Next up", lessons without content are dimmed (muted text,
  still clickable).
- **Course, Knowledge map:** keeps the idea: the course's teaching lessons placed on the
  clause they teach, in the order a SELECT runs (FROM … LIMIT), clause names in mono in the
  Stepper's clause colours. Current lesson highlighted, next lesson outlined, no-content
  lessons dimmed, one primary Continue. Lessons outside SELECT (most of Advanced) sit in a
  "Beyond SELECT" group by section. Quizzes and practice stay in the Outline (said once).
- **Lesson:** left column: breadcrumb (course › section), "Lesson 9 of 50", title, type, the
  content, prev / next lesson. Right: the embedded Stepper for Basic and Intermediate (also
  on a lesson without content, which says "No content yet" and invents nothing). Advanced
  lessons: no Stepper, centred column, "Practice is not available yet" on practice lessons.
  Kinds: *lesson* (text, SQL blocks with "Run in Stepper", an optional check question; done
  via "Mark as done" or Next), *quiz* (one or more questions; done when all are right),
  *practice* (task, Check my query → `/api/check`, feedback as now; done when correct).

## Data
- `learn/curriculum.ts` rewritten: `COURSES[{id, title, sections[{id, title, lessons[{id,
  number, title, kind: lesson|quiz|practice, clause?}]}]}]`, typed in verbatim from the
  outline (150 lessons). Stripped from titles: the ✅ ↪️ 🆕 marks, the book references
  "(ChX)" and author notes such as "(tách từ bài 09 cũ)", "(giờ đã học hàm ngày ở bài 27)",
  "(MySQL 8.0.31 trở lên)" (the engine is DuckDB). `clause` set on teaching lessons only
  (e.g. basic-05..09 WHERE, basic-16/17 ORDER BY, basic-18/19 LIMIT, basic-20 DISTINCT,
  basic-32..36 GROUP BY, basic-43 HAVING, inter JOIN lessons JOIN, window lessons WINDOW,
  set operators on DISTINCT, CTE lessons FROM, Advanced "beyond", ROLLUP GROUP BY).
  Helpers: `lessonById`, `lessonState`, `nextLesson`, `continueTarget`, `courseCounts`,
  `sectionCounts`, `isRunnable(course)`.
- Lesson files `learn/lessons/<lesson-id>.json`. The existing where-null content moves:
  its theory and NULL question → `basic-09` ("NULL: vì sao `= NULL` không chạy"), its
  exercise → `basic-15` ("Thực hành: Tìm dữ liệu NULL"). Content text stays English. All
  other 148 lessons: no content yet.
- `progress.ts`: `{done: string[] (lesson ids), last: string | null}`; the old shape is read
  as empty progress (one local user; noted in the handoff).

## Look (Hallmark, custom direction, app scope)
- **Idea:** the Stepper is the classroom; every screen leads to a query you can step through.
- **Ground** calm slate dark `oklch(21% 0.014 262)`, surfaces by lightness (25%, 29%), text
  `oklch(95%)`, muted `oklch(75%)`; borders only where an edge is needed. **One accent:** the
  Stepper's own blue, re-tuned `oklch(72% 0.13 258)`, for primary actions, progress, the
  current lesson and focus; clause colours only on mono clause labels. Light theme keeps
  working (existing toggle) with a matching light token set.
- **Faces:** Be Vietnam Pro (drawn for Vietnamese, so the verbatim titles set cleanly; not a
  catalog face) for everything; JetBrains Mono (already first in the Stepper's mono stack)
  for SQL and clause labels. Self-hosted with `@fontsource/*`, pinned.
- Radius 16px cards, 10px controls, 999px progress bars; 4px spacing scale; controls 36-40px;
  `transform`/`opacity`/colour transitions only, reduced-motion fallback; `:focus-visible`
  ring in accent on every control.
- Replaces: Wayfind tokens/base/learn.css and Chivo Mono (removed).

## Stepper restyle (layout untouched)
In `frontend/src/styles.css` only, plus one icon change in `App.tsx`:
- `:root` / `[data-theme="light"]` tokens re-tuned to the same ground, surfaces, text and
  accent; `--font-ui` Be Vietnam Pro, `--font-mono` JetBrains Mono; `--radius` 10px.
- Data changes easier to see: rows added, removed and NULL-padded get a soft row tint in
  their status colour (removed keeps its strike-through); raise `--faint` so later pipeline
  steps pass 4.5:1.
- Floor fixes from the first linter run: the ☀/☾ emoji become SVG icons (`App.tsx`), the 14
  colour literals move into tokens, dialogs drop `100vw`, disabled buttons get fill, ink and
  cursor, not opacity alone.
- No structural CSS (grid, sizes, positions) changes, so the 43 layout tests hold.

## Files
- **Edit:** `frontend/src/styles.css`, `frontend/src/App.tsx` (theme icon only),
  `frontend/src/Shell.tsx`, `frontend/src/learn/{router.ts, curriculum.ts, progress.ts,
  lesson.ts, LearnBar.tsx, LessonPage.tsx, feedback.ts}` and their tests,
  `frontend/e2e/learn.spec.ts` (rewritten for the new screens; it tests this unmerged
  feature), `backend/tests/test_lessons.py` (new file layout), `frontend/package.json`,
  `specs/040-learning-platform/{spec,plan,tasks}.md`, `docs/project-spec.md`, `docs/intent.md`.
- **Create:** `learn/Home.tsx`, `learn/CoursePage.tsx` (outline + map tabs),
  `learn/ProgressBar.tsx`, `learn/lessons/basic-09.json`, `learn/lessons/basic-15.json`,
  new `tokens.css`, `base.css`, `learn.css` (custom).
- **Delete (all created on this branch):** `learn/KnowledgeMap.tsx`, `learn/topics/where-null.json`
  (content moved), `@fontsource/chivo-mono`.

## Tasks
1. Spec 040 revised (structure, map as course tab, look, Stepper restyle), plan/tasks updated.
2. Curriculum from the outline + helpers + progress, with vitest tests (150 lessons, unique
   ids, numbering 1..50 per course, clause only on lessons, states, next, continue, counts).
3. Routes and Shell; Home; Course (outline, filter, map tab); Lesson page on lesson ids;
   lessons basic-09 / basic-15; test_lessons.py.
4. Custom tokens/base/learn.css, fonts; LearnBar restyle.
5. Stepper restyle in styles.css + emoji icon; `make e2e` layout suite green.
6. learn.spec.ts: home continue; course outline states, filter, current/next/dimmed; map tab
   on clauses; lesson run in Stepper; practice wrong → feedback → correct → done and counts
   update; quiz; no-content lesson; Advanced without Stepper; sandbox link.
7. Sweep: sloplint `--scope app`, screenshots at 1280×800 and 1440×900 (dark, plus light
   sanity), `make check`, `make e2e`; Picks block and handoff.

## Risks
- Restyle tints conflicting with match / trace highlights in step tables: tints apply only to
  the status rows and sit under the existing background-image highlights; checked in shots.
- 150 typed titles: a test checks counts per section against the outline (50 per course).

## Verification
`make check` and `make e2e` pasted; sloplint clean of FAIL; screenshots of Home, Course
outline, Course map, a lesson with the Stepper mid-steps, the practice feedback, at 1280 and
1440; report what changed, what was kept, what is not implemented.

## Departures from revision 2
- The knowledge map runs top to bottom (one row per clause) instead of across: the
  outline's Vietnamese titles are long and did not fit ten columns at 1280 px.
- The sandbox link in the Stepper's bar reads "Courses" (it goes to Home).
- Clause labels are set in `<code>` (they are SQL), which is what gives them the mono face.
