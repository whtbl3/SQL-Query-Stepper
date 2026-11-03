# Plan 040 (revision 3) — Learn, Quiz, Practice per lesson; chapter reviews

## Context
Revision 2 put the outline on screen, but quizzes and practice only exist as separate items
at the end of each chapter, so a learner meets a topic once and forgets it. The user
approved (2026-11-03): every teaching lesson gets three steps on one page (Learn → Quiz →
Practice), a review question from the previous lesson in each quiz, and the chapter's own
quiz and practice items become a **Chapter review** at the end of the chapter. Steps switch
in the page with their own address; the Stepper keeps its query between Learn and Practice;
a step bar shows where the learner is. The lesson screen in the user's last screenshot is
also too empty (a large blank Stepper on a lesson without content). Spec: revision 3,
committed (4c5bbcd). UI in English, titles verbatim Vietnamese, no locks, desktop only.

## Data
- **`learn/curriculum.ts`** (rewritten on the same outline table): each section has
  `lessons` (the teaching rows, numbered 1..n per course) and a `review` built from the
  section's "Quiz:" row and its "Thực hành:" rows (titles kept; the review takes no number).
  Counts: Basic 29 lessons + 6 reviews, Intermediate 27 + 6, Advanced 31 + 8. Lesson ids
  `basic-09` (numbering by teaching lesson: Basic 09 stays the NULL lesson), review ids
  `basic-r2`. Flags: `noPractice` (lessons with no SQL to write, e.g. "Database là gì?"),
  `runnable` (false beyond SELECT: Advanced except ROLLUP / CUBE / recursive CTE).
- **Steps:** lesson `learn | quiz | practice`; review `quiz | practice`. Helpers:
  `stepsOf(unit)`, `stepState`, `unitState` (no-content, not-started, in-progress, skipped,
  done), `nextUnit`, `continueTarget` (unit + step), `courseCounts`, `sectionCounts`.
- **Content files:** `learn/lessons/<id>.json` = `{lesson, learn?: {blocks}, quiz?:
  {questions[{question, sql?, hint?, options[{text, correct?, why}]}]}, practice?:
  {exercises[{title, task, tables, starter?, reference, ordered?, hint?}]}}`; reviews the
  same shape in `learn/reviews/<id>.json` (quiz + practice). The present `basic-09.json`
  (learn + its NULL question) and `basic-15.json` (the NULL exercise) merge into
  `lessons/basic-09.json`; `basic-15.json` is removed. Nothing else is written; every other
  step says "No content yet".
- **Progress** (`progress.ts`): `{done: string[], skipped: string[], last: string | null}`
  with step keys `basic-09/learn`; older shapes read as no progress (noted in the handoff).

## Screens
- **Routes:** `/#/lesson/<id>/<step>` and `/#/review/<id>/<step>` (no step = the first open
  one); `/#/`, `/#/course/<id>`, `/#/course/<id>/map`, `/sandbox` unchanged.
- **Unit page** (one component for lessons and reviews), top to bottom:
  - Header: breadcrumb (course / chapter), title, "Lesson 9 of 29", a thin course progress
    bar; the **step bar**: `1 Learn · 2 Quiz · 3 Practice` as connected segments, each
    current / done (check) / skipped / not done / unavailable, clickable.
  - **Learn:** two columns, text 40% and Stepper 60%; the Stepper opens with the lesson's
    first example already run. Ends with "Start the quiz" (marks Learn done).
  - **Quiz:** one centred column (~720px), no Stepper on screen. One question at a time,
    "Question 2 of 4", options, **See hint** (when the question has one), **Skip**
    (skips the quiz: marked skipped, go to Practice), **Submit**; after Submit the why of the
    picked option, then Next question; at the end "3 of 4 right" and "Go to practice".
    Quiz done once every question is submitted.
  - **Practice:** text column (exercise picker "Exercise 1 of 2", task, tables, Check,
    feedback as now) and the Stepper with its editor. Done when every exercise is solved;
    then "Next lesson" (or the chapter review after the chapter's last lesson).
  - The Stepper stays mounted across steps (hidden during the quiz), so Learn's last query
    and Practice's editor survive switching. Without content: no Stepper; a card "No content
    yet" with a link to the Sandbox; the step bar still shows the steps.
- **Course outline:** each chapter card lists its lessons (number, title, three small step
  marks with text alternatives, state word) and ends with a "Chapter review" row with its
  own progress. The type filter goes (superseded by the steps); current lesson tinted,
  next lesson marked.
- **Knowledge map, Home, top bar:** same as now on the new ids (map shows lessons only;
  Continue opens the right step).

## Files
- Edit: `frontend/src/learn/{curriculum.ts, lesson.ts, progress.ts, router.ts, Home.tsx,
  CoursePage.tsx, LearnBar.tsx, LessonPage.tsx → UnitPage.tsx (rename), learn.css}`, their
  tests, `frontend/src/Shell.tsx`, `frontend/e2e/learn.spec.ts`,
  `backend/tests/test_lessons.py`, `docs/project-spec.md`, spec plan/tasks.
- Create: `learn/StepBar.tsx`, `learn/Quiz.tsx`, `learn/Practice.tsx`, `learn/reviews/`.
- Delete (this branch's own): `learn/lessons/basic-15.json` (merged), `LessonPage.tsx`
  (renamed).
- The Stepper (`App.tsx`, `styles.css`) does not change, except possibly one optional prop
  if the Learn column needs a narrower editor by default.

## Tasks
1. Curriculum, content types, progress, routes + vitest (counts per course and section,
   ids, flags, step and unit states, next / continue, route round trips).
2. Unit page: step bar, Learn, Quiz (hint / skip / submit / next), Practice (exercises),
   mounted Stepper, empty states; merged `basic-09.json`; `test_lessons.py` on the new shape.
3. Outline with step marks and chapter reviews; map, Home, top bar on the new ids.
4. Styles for the step bar, quiz column, two-column split; screenshots at 1280 / 1440.
5. e2e: step bar states and switching without reload; Stepper query kept Learn → Practice;
   quiz hint, wrong answer why, skip → skipped; practice wrong → right → lesson done and
   counts; review page; no-content lesson without Stepper; Advanced practice unavailable;
   the scrollTo-returns-a-Promise regression test kept.
6. Sweep (sloplint, judged gates), `make check`, `make e2e`, docs, commit.

## Risks
- Hidden Stepper during the quiz: its ResizeObserver sees width 0; it re-measures when shown
  (checked in e2e: pipeline visible and sized after Quiz → Practice).
- Progress of revision 2 is lost on upgrade (one local learner, nothing written yet).

## Verification
`make check`, `make e2e` (43 layout + learning tests) pasted; sloplint 0 FAIL; screenshots of
Learn, Quiz, Practice, a review, the outline, at 1280 and 1440; report changes, kept, not done.

## Departures from revision 3
- Basic has 5 chapter reviews, not 6: its first chapter has no quiz or practice items.
- Each solved exercise is remembered (`<unit>/practice-<n>`), so a practice step with
  several exercises keeps its progress across reloads.
- StepBar, Quiz and Practice are separate files as planned; the type filter is gone.
