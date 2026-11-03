# Spec 040: Learning platform around the Stepper
Status: Implemented · Intent: chat 2026-11-03 · Author: koldbreaks@gmail.com

## Problem
The Stepper shows *why* a query returns what it does, but it only helps someone who
already knows which query to write. There is no path from "what is SELECT" to window
functions, no exercises, no feedback on a wrong answer, and no record of what was learned.

## Outcome
A local learning platform with three courses (Basic, Intermediate, Advanced) and a
knowledge map, where every query in a lesson or exercise opens in the existing Stepper.
The Stepper itself keeps its logic, behaviour and interactive UI, and stays reachable on
its own as the sandbox.

## Users and scenarios
One learner (the author), desktop browser, on localhost.
- Opens the app, sees the knowledge map with progress, clicks "continue" and lands on the
  lesson in progress.
- Reads a short explanation, runs its example in the Stepper beside the text, steps back
  and forth.
- Writes a query for an exercise; gets "correct", or feedback saying what differs from the
  expected result, and steps through their own query to find where it went wrong.
- Answers a quiz question; a wrong choice says why it is wrong.

## Knowledge map
Inspired by topic maps such as JetBrains Academy's, but built on this product's own idea:
**the map is the logical execution order.** Topics of the SELECT courses sit on the clause
they teach (FROM, JOIN, WHERE, GROUP BY, HAVING, window, SELECT, DISTINCT, ORDER BY,
LIMIT), in the clause colours the Stepper already uses, so learning a topic and seeing its
step are the same picture. Topics that are not a clause (functions, CASE, subqueries,
CTEs, set operators) sit beside the clause they are used in. Advanced topics sit in a
separate area outside the pipeline, labelled as beyond SELECT.
- Each topic shows its state: not started, in progress, learned, or "no content yet".
- Picking a topic shows only its direct prerequisites and the topics it leads to, not the
  whole graph at once.
- No hard locks: prerequisites are advice. A topic whose prerequisites are not learned
  says so and can still be opened.

## Acceptance criteria
- [ ] Given a fresh browser, when the app opens, then the knowledge map shows the three
  courses, every topic on its clause or area, and all topics as not started.
- [ ] Given a lesson in progress, when the learner clicks "continue", then that lesson opens
  at the part they left.
- [ ] Given a theory part with an example, when the learner runs it, then the Stepper beside
  the text shows the steps on the lesson's dataset, with play, step back/forward, trace,
  diagrams and the editor all working as in the sandbox.
- [ ] Given an exercise, when the learner's query returns the same result as the reference
  query (both computed by DuckDB), then the exercise is marked done.
- [ ] Given a wrong answer, then the feedback names what differs (columns, missing rows,
  extra rows, row order when the exercise asks for an order) and the learner's own steps
  stay open in the Stepper.
- [ ] Given a query error or a query that is not a single SELECT, then the exercise shows
  the Stepper's own error and the answer is not counted.
- [ ] Given a correct answer with an empty result expected, then an empty result counts as
  correct, and an empty wrong result says "no rows" plainly.
- [ ] Given a quiz question, when a wrong option is picked, then its explanation is shown,
  and the question counts as done once answered correctly.
- [ ] Given a topic whose lessons are all done, then it shows as learned on the map and its
  course shows the new count.
- [ ] Given a topic without content, then it is on the map, marked "no content yet", and opens
  to a page saying so; no lesson text or result is made up for it.
- [ ] Given an Advanced topic (DDL, DML, transactions, index, EXPLAIN, views, metadata), then
  it has theory and quiz parts only and says "practice not available yet".
- [ ] Given the sandbox, then the current Stepper screen works exactly as before (its
  Playwright layout tests still pass).
- [ ] Progress survives a reload; it is kept in this browser only.
- [ ] Every example and expected result shown in a lesson is computed by DuckDB from the
  lesson's dataset, never typed by hand.

## Out of scope
- Mobile layouts for the new screens (desktop first; the Stepper keeps its own).
- Running DDL, DML, transactions or EXPLAIN (needs an ADR on a separate sandbox first).
- Accounts, sync, several learners, a server-side progress store.
- Lesson content. This feature builds the interface first: one short lesson (theory,
  quiz, exercise) proves the lesson screen end to end; every other topic is on the map as
  "no content yet". Content is added topic by topic in later changes.
- Hints written by a model, spaced repetition, streaks, points.

## Decisions that change
- **docs/intent.md** Problem/Desired outcome widen from "debug a query" to "learn SQL from
  basic to advanced", with the Stepper as the core tool. Out of scope keeps "no INSERT /
  UPDATE / DELETE / DDL *execution*"; teaching them as theory and quiz becomes in scope.
- **project-spec**: the single screen becomes several screens (map, course, lesson,
  sandbox); the existing screen becomes the sandbox.
- **Unchanged:** only single SELECT queries run, on a connection without external access.
  The check of an exercise runs two such queries and compares them in DuckDB (ADR 0001).

## Resolved questions (2026-11-03, as recommended)
1. Datasets: the sample tables, plus a dataset only where a topic needs one.
2. Lessons are content files in the repo, one per topic, checked by a test that runs every
   example and reference query against DuckDB.
3. Lessons in English; the Vietnamese model wording (spec 035) still works in the Stepper.
4. Checking compares results as a set unless the exercise asks for an order.
5. Content comes later, starting with: SELECT and columns, WHERE and NULL, ORDER BY and
   LIMIT, aggregate functions, GROUP BY, HAVING.
