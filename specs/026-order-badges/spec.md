# Spec 026: Execution order in the editor
Status: Implemented · Intent: user request 2026-10-31 (make the tool easier to understand; the
second of three proposals) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The query is written SELECT first, but it runs FROM first. The pipeline shows the run
order, the editor shows the written order, and learners have to match the two in their
head. That gap is the main thing beginners get wrong about SQL.

## Outcome
After a run, each clause in the editor carries a small numbered badge: the number of its
step in the pipeline. Reading the badges 1, 2, 3… jumps around the text in the order the
database runs it, so the written order and the run order are seen together.

## Users and scenarios
- Me, seeing `SELECT` marked 6 while `FROM` is marked 1.
- Me, seeing a CTE's clauses numbered before the main query's, and a subquery's inside it.
- Me, clicking badge 4 to go to step 4.

## Acceptance criteria
- [ ] Given a run, then every part of the query that a step runs has a badge at its start
      with that step's number, in the step's clause colour.
- [ ] Given the current step, then its badge is filled and the others are outlined.
- [ ] Given several steps start at the same place (e.g. a step repeated per outer row),
      then one badge lists their numbers ("3·4").
- [ ] Given a badge, when I click it, then that step is shown (same as clicking the SQL).
- [ ] Given I edit the query, then the badges disappear until the next run (the numbers
      no longer match the text).
- [ ] Given the badges, then they do not change the query text (copying it copies no
      numbers) and they can be turned off with a switch that is remembered.

## Out of scope
- Reordering the text into run order, or animating between written and run order.

## Decisions that change
- None.

## Decisions (2026-10-31, the recommendations approved)
1. **Number:** the step's number as shown in the pipeline, so the two always agree.
2. **Place:** before the clause keyword, inline, small enough not to push the text much.
3. **Switch:** an "Order" toggle in the editor's footer, on by default.

## Open questions
- None.
