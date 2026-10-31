# Spec 027: Predict, then reveal
Status: Withdrawn (2026-10-31: removed after use, the user found it not needed) · Intent: user request 2026-10-31 (make the tool easier to understand; the
third of three proposals) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Watching steps is passive: a learner can press "next" through a whole query and feel they
understood it without ever testing that. Guessing before seeing the answer is what makes
the rules stick (which rows WHERE keeps, how many groups GROUP BY makes).

## Outcome
A "Predict" mode: before each step's result is shown, I answer one small question about
it, then the step is revealed with my answer marked right or wrong, and the reason for
each row I got wrong.

## Users and scenarios
- Me, at WHERE: ticking the rows I think are kept, then seeing the two I got wrong and why.
- Me, at GROUP BY: guessing "3 groups", then seeing 4 and which key I missed.
- Me, at the end: "7 of 9 steps right".

## Acceptance criteria
- [ ] Given Predict is on, when I arrive at a step I have not answered, then its table is
      hidden behind a question about it; the steps before stay as they were.
- [ ] Given a step that keeps or removes rows (WHERE, HAVING, QUALIFY, DISTINCT, LIMIT,
      a JOIN's unmatched rows), then the question shows the previous step's rows and I
      tick the ones I think survive.
- [ ] Given a step that counts (GROUP BY: how many groups; JOIN: how many rows), then I
      type a number.
- [ ] Given ORDER BY, then I pick which row comes first.
- [ ] Given a step with no question (FROM, SELECT, window steps), then it is shown as now.
- [ ] Given I answer (or press "Show me"), then the step is revealed: right answers
      marked, wrong ones marked with their row's reason, and the score so far updated.
- [ ] Given Predict is on, then playing pauses at each unanswered question.
- [ ] Given I turn Predict off or run a new query, then everything is shown again and the
      score starts over.

## Out of scope
- Saving scores, accounts, prepared lessons or exercises.
- Questions about values (what a SUM equals); counts and rows only.

## Decisions that change
- None.

## Decisions (2026-10-31, the recommendations approved)
1. **Switch:** a "Predict" toggle next to the player's speed buttons, off by default,
   remembered.
2. **Questions:** the three kinds above (tick rows, type a count, pick the first row),
   one per step.
3. **Score:** a small "right / answered" counter beside the switch; no penalty for "Show
   me".

## Open questions
- None.
