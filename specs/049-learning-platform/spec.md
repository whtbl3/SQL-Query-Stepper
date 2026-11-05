# Spec 049: A learning platform that shows where a query goes wrong
Status: Approved (the author's word, 2026-11-05, with the recommended answers) · Author: koldbreaks@gmail.com

## Problem
The course works but feels like a tool with lessons around it. Beside an exercise the
Stepper opens on every step at once, which is a lot before the learner wants it; a wrong
answer says which rows differ but not where in the query they went wrong; DuckDB's errors
are English and terse; a stuck learner has one hint and then the whole solution; the
Stepper and the menus still speak English. The author asked for what learning platforms
usually have, and something they do not.

## Outcome
- **Output first.** Beside a lesson or exercise, a run shows the query's result. The steps
  open only when the learner asks to see them, step by step. The Sandbox is unchanged.
- **Side-by-side check.** A wrong answer shows the learner's result beside the expected one,
  the missing and extra rows marked in both.
- **Where it went wrong.** From a wrong answer, the learner can step through their query and
  the solution side by side, clause by clause, and is shown the first step where the two
  tables differ, with the reason in words (e.g. "your WHERE keeps the row whose price is
  NULL").
- **Guess the step.** In a lesson example, before moving on, the learner can guess which
  rows the next step keeps or drops, then sees DuckDB's answer marked against the guess.
- **Hints in steps.** First the clause to use, then the query's frame with blanks, and only
  then the solution.
- **Errors in Vietnamese.** Common DuckDB errors (unknown column, unknown table, syntax near
  a word, a column not in GROUP BY, a type mismatch) are explained in Vietnamese with what
  to check, and link to the lesson that teaches it; the original message stays below.
- **Vietnamese throughout.** The Stepper beside lessons, the menu and Home speak Vietnamese.

## Users and scenarios
The author, learning alone: solves an exercise looking at results only; when stuck, opens
the steps or asks for the next hint; when wrong, sees which step is the first to differ.

## Acceptance criteria
- [ ] Given an exercise, when the learner runs a query, then only its result shows, and a
      "Xem từng bước" control opens the steps.
- [ ] Given a wrong answer, then both results show side by side with differing rows marked.
- [ ] Given a wrong answer, when the learner asks where it went wrong, then both queries'
      steps show side by side and the first differing step is named, with a reason.
- [ ] Given a lesson example, when the learner guesses the rows of the next step, then
      each guessed row is marked right or wrong against DuckDB's step.
- [ ] Given an exercise with hints, then they open one at a time, the solution last.
- [ ] Given one of the listed errors, then a Vietnamese explanation shows above DuckDB's
      message, with a link to its lesson.
- [ ] Given any learning screen, Home or the menu, then no English UI text is left.
- [ ] Every intermediate table still comes from DuckDB (ADR 0001); comparing two steps'
      tables is the only new work, and it never decides SQL semantics itself.

## Out of scope
- Mistake notebook and spaced review (the author: later, if ever).
- XP, leagues, certificates; accounts beyond the one local sign-in.

## Decisions that change
- Spec 042/044: beside a lesson, the Stepper shows a result first, steps on request.

## Open questions
1. Steps open per run or stay open once opened? Recommended: they stay open for the rest
   of the unit, so a learner who wants them is not asked twice.
2. Which steps pair up when the two queries have different clauses (one has WHERE, the
   other not)? Recommended: pair by clause in logical order; a clause only one query has is
   shown alone and counts as the difference.
3. Guess the step: on every example or only some? Recommended: only where the author marks
   it in the draft, on WHERE, HAVING and JOIN steps, where guessing teaches most.
4. Hints: written by the author per exercise, or the frame made from the solution?
   Recommended: the clause hint and the frame made from the solution (clauses kept,
   expressions blanked), the author's own hint first when there is one.
5. Order of work? Recommended: output first and Vietnamese UI, then errors and the
   side-by-side check, then where it went wrong, then hints, then guess the step.
