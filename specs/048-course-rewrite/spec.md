# Spec 048: Exercises and quizzes that teach, on English data
Status: Approved (the author's word, 2026-11-05) · Author: koldbreaks@gmail.com

## Problem
The author found the practice and quizzes of spec 047 poor: questions asked after a query
is checked, `SELECT *` exercises about something else, quiz questions on row counts of data
the learner cannot see, result tables shown after answers that were not about them, big
tables to scan by eye, Vietnamese data values, a "Tables:" line with no schema.

## Outcome
- The course data is English (people, products, places, titles, comments), small enough to
  read on one screen, with the same deliberate cases (NULLs, ties, no orders, dirty names).
- An exercise is one task whose query is its answer, checked by DuckDB: a sentence saying
  what is wanted, the expected result's first rows (columns and order shown), the tables'
  schema (column, type, description). The solution shows once solved or when asked.
- A quiz question is answerable from what it shows: a concept, or a query with a small table
  given inline. No result table after the answer, only the explanation.
- Statements beyond SELECT are practised by choosing the right statement.
- The learning screens speak Vietnamese.
- Rolled out chapter by chapter, the first (SELECT & WHERE, B04–B15) as the pilot; units
  not yet rewritten say so instead of showing data they no longer match.

## Acceptance criteria
- [ ] Given the course data, then no value is Vietnamese and each main table fits a screen.
- [ ] Given an exercise, then it shows the expected first rows and the schema of its tables,
      asks nothing after the check, and its solution is hidden until solved or asked for.
- [ ] Given a quiz question about a query's result, then it gives the data it needs inline.
- [ ] Given a unit not yet rewritten, then it says it is being rewritten.
- [ ] Given the pilot chapter, then the author approves it before the others are rewritten.

## Decisions that change
- Spec 047: worked examples to read, questions about the result, quiz result tables go.
