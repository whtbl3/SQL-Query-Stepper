# Spec 040: Learning platform around the Stepper
Status: Implemented (revision 3, 2026-11-03) · Intent: chat 2026-11-03 · Author: koldbreaks@gmail.com

## Problem
The Stepper shows *why* a query returns what it does, but it only helps someone who
already knows which query to write. There is no path from "what is SELECT" to window
functions, no exercises, no feedback on a wrong answer, and no record of what was learned.

## Outcome
A local learning platform with three courses (Basic, Intermediate, Advanced), each made of
sections and numbered lessons from the author's outline (50 lessons per course; every
lesson is a lesson, a quiz or a practice). Every query in a lesson opens in the existing
Stepper beside it. The Stepper keeps its logic, behaviour and layout, is restyled to the
platform's look, and stays reachable on its own as the sandbox.

## Users and scenarios
One learner (the author), desktop browser (1280 px and wider), on localhost.
- Opens the app, sees the lesson to continue and the three courses with their progress,
  and continues.
- Opens a course: its sections and lessons, what is done, what is next, what has no
  content yet; filters by lesson type; or switches to the course's knowledge map.
- Reads a short lesson, runs its examples in the Stepper beside the text.
- Writes a query for a practice lesson; gets "correct", or feedback saying what differs
  from the expected result, and steps through their own query to find where it went wrong.
- Answers a quiz; a wrong choice says why it is wrong.

## Courses, sections, lessons (revision 3)
The outline (2026-11-03) is the structure, titles in Vietnamese as the author wrote them;
the interface is in English. Book references and author notes are left out of the titles.
Learning right after a lesson, and again at the end of its chapter, keeps it from being
forgotten, so:
- **Every teaching lesson has three steps on one page: Learn, Quiz, Practice.** Learn is a
  short explanation with examples run in the Stepper; Quiz is a few multiple-choice
  questions on that lesson only (See hint, Skip, Submit; no Stepper), the last one a
  question on the lesson before; Practice is one to three SQL exercises on that lesson,
  checked by DuckDB, with the Stepper. A lesson with no SQL to write has no Practice;
  an Advanced lesson beyond SELECT says practice is not available yet.
- **Every chapter ends with a Chapter review:** the outline's chapter quiz becomes a mixed
  review quiz, and its practice items ("Thực hành: …") are the review's exercises, since
  they combine several lessons.
- Lessons are numbered in order within a course; reviews take no number. A lesson is done
  when its practice is solved and its quiz submitted (a skipped quiz shows as skipped).
- Steps switch in the page, each with its own address, so Back and Continue return to the
  step; the Stepper keeps its query between Learn and Practice.
- The page shows where the learner is: the lesson's three steps with their state, and the
  course's progress. No hard locks.

## Knowledge map (a tab of each course)
The course's teaching lessons sit on the clause they teach, in the order a SELECT runs
(FROM, JOIN, WHERE, GROUP BY, HAVING, window, SELECT, DISTINCT, ORDER BY, LIMIT), clause
names in the Stepper's clause colours. The lesson in progress and the next lesson stand
out, lessons without content are dimmed, and one primary action continues the course.
Lessons outside SELECT (most of Advanced) are grouped as beyond SELECT.

## Look
Calm dark theme (the light theme keeps working), rounded cards with generous spacing, one
accent colour, a large clear sans-serif, monospace only for SQL and clause labels, few
borders, visible progress bars, clear selected, hover and focus states. No decoration that
does not help learning; no invented numbers or features.

## Acceptance criteria
- [ ] Given a fresh browser, when the app opens, then Home offers the first Basic lesson and
  lists the three courses with 50 lessons each and their progress at 0.
- [ ] Given a lesson in progress, when the learner clicks "Continue", then that lesson opens.
- [ ] Given a course, then its outline shows every chapter with its lessons in order, each
  with the state of its three steps, and the chapter review at the end.
- [ ] Given a lesson, then a step bar shows Learn, Quiz and Practice with their states, and
  moving between them keeps the page and the Stepper's query.
- [ ] Given a quiz, then each question has See hint, Skip and Submit; a wrong answer says why;
  Skip marks the quiz skipped and moves on to Practice.
- [ ] Given the course's knowledge map, then each teaching lesson is on its clause, the
  current and next lessons are marked, and lessons without content are dimmed.
- [ ] Given a lesson with an example, when the learner runs it, then the Stepper beside the
  text shows the steps on the sample tables, with play, step back/forward, trace, diagrams
  and the editor all working as in the sandbox.
- [ ] Given a practice lesson, when the learner's query returns the same result as the
  reference query (both computed by DuckDB), then the lesson is marked done and the
  course and section counts go up.
- [ ] Given a wrong answer, then the feedback names what differs (columns, missing rows,
  extra rows, row order when the exercise asks for an order) and the learner's own steps
  stay open in the Stepper.
- [ ] Given a query error or a query that is not a single SELECT, then the practice shows
  the Stepper's own error and the answer is not counted.
- [ ] Given a correct answer with an empty result expected, then an empty result counts as
  correct, and an empty wrong result says "no rows" plainly.
- [ ] Given a lesson without content, then it opens to a page saying so; nothing is made up.
- [ ] Given an Advanced lesson, then no Stepper is shown and a practice lesson says
  "practice is not available yet".
- [ ] Given the sandbox, then the Stepper works exactly as before (its Playwright layout
  tests still pass) in the new look.
- [ ] Progress survives a reload; it is kept in this browser only.
- [ ] Every example and expected result shown in a lesson is computed by DuckDB from the
  sample tables, never typed by hand.

## Out of scope
- Layouts under 1280 px for the new screens (the Stepper keeps its own).
- Running DDL, DML, transactions or EXPLAIN (needs an ADR on a separate sandbox first).
- Accounts, sync, several learners, a server-side progress store.
- Lesson content. This feature builds the interface first: one lesson (Basic 09 with
  its three steps) proves the lesson screen end to end; every other lesson and review says
  "no content yet".
  Content is added lesson by lesson in later changes.
- Hints written by a model, spaced repetition, streaks, points.

## Decisions that change
- **docs/intent.md** Problem/Desired outcome widen from "debug a query" to "learn SQL from
  basic to advanced", with the Stepper as the core tool. Out of scope keeps "no INSERT /
  UPDATE / DELETE / DDL *execution*"; teaching them as theory and quiz becomes in scope.
- **project-spec**: the single screen becomes several screens (home, course with outline
  and map, lesson, sandbox); the existing screen becomes the sandbox.
- **Changed 2026-11-04 (spec 045):** the author's new outline numbers every unit 01–50; a
  chapter's quiz and practices are numbered units of their own instead of one chapter
  review. Each lesson keeps its own Quiz and Practice.
- **Revision 3 (2026-11-03):** a quiz and practice per lesson instead of only per chapter;
  the chapter's own quiz and practice items become its review. Supersedes the type filter.
- **Revision 2 (2026-11-03):** the first build's home screen (a map of abstract topics) and
  its Wayfind theme were rejected; the structure is the author's outline and the map is a
  course tab. Lesson content stays in English, titles in Vietnamese.
- **Unchanged:** only single SELECT queries run, on a connection without external access.
  The check of an exercise runs two such queries and compares them in DuckDB (ADR 0001).

## Resolved questions (2026-11-03, as recommended)
1. Datasets: the sample tables, plus a dataset only where a topic needs one.
2. Lessons are content files in the repo, one per lesson, checked by a test that runs every
   example and reference query against DuckDB.
3. Lessons in English; the Vietnamese model wording (spec 035) still works in the Stepper.
4. Checking compares results as a set unless the exercise asks for an order.
5. Content comes later, lesson by lesson, in the outline's order.
