# Spec 022: Motion that shows what changed
Status: Approved (2026-10-31, the user approved the proposal, the ORDER BY move included) ·
Intent: user question 2026-10-31 ("can the motion be smoother, or will it lag?") ·
Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Every change happens in one frame: a new step replaces the old one, removed rows are
already struck, a new round is already there. While playing, the eye cannot tell what a
step changed, and the screen feels abrupt.

## Outcome
Short movements (150–320 ms, ending before the next playing beat) show each change:
the step view slides in the direction travelled, removed rows fade out of the result,
a new round's rows slide into the iterations table, the stepper's line fills toward the
new step and its circle pulses once, the progress bar's marker glides, and after ORDER BY
the rows move from their old place to their new one. Nothing lags: only transform and
opacity move, row-by-row motion is limited to small tables, and motion is off when the
system asks for reduced motion.

## Acceptance criteria
- [ ] Given I go to the next / previous step, then the step view slides in from the right
      / left and fades in, in under 250 ms.
- [ ] Given a step that removes rows (WHERE, HAVING, QUALIFY, DISTINCT, LIMIT, set
      operations, iterations) with at most 200 rows, then its removed rows fade to their
      struck look after the view appears.
- [ ] Given a round of a recursive CTE, then the input rows of the round slide in.
- [ ] Given the current step changes, then the stepper's line toward it fills and its
      circle pulses once; the progress bar's current marker moves smoothly.
- [ ] Given an ORDER BY step with at most 100 rows, then each row moves from its place in
      the step before to its sorted place (about 300 ms); larger tables appear at once.
- [ ] Given the system setting for reduced motion, then none of this moves.
- [ ] Given playing at the fast speed, then every movement ends before the next step.

## Out of scope
- Motion for joins (rows pairing up) and GROUP BY (rows gathering into groups).

## Decisions that change
- None.
