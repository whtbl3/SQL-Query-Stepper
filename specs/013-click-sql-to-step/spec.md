# Spec 013: Click the SQL to go to its step
Status: Implemented · Intent: roadmap "Later" item (the reverse of spec 012) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Spec 012 shows where a step is in the query. The other way round is just as common: I
look at a part of my query (a HAVING, a subquery, the second part of a UNION) and want to
see what it does to the rows. Today I have to guess which of up to twenty steps that is
and click through the pipeline to find it.

## Outcome
After a run, clicking a part of the query in the editor goes to the step that runs that
part, and the editor highlights it as in spec 012. Pointing at a part shows which step it
is before clicking.

## Users and scenarios
- Me, clicking the HAVING of a long query to see which groups it drops.
- Me, clicking inside a CTE's WHERE to see its removed rows without finding the CTE's
  group in the pipeline.
- Me, clicking a window function to open its window step.

## Acceptance criteria
- [x] Given a run, when I click inside the part a step runs (its highlighted text), then
      that step becomes the current step.
- [x] Given parts nested in each other (a window function inside the SELECT list, DISTINCT
      inside SELECT, a subquery's WHERE inside the main WHERE), then the click goes to the
      step with the smallest part containing the click.
- [x] Given a click on text no step runs (a keyword between clauses, a comment outside any
      clause), then the current step does not change.
- [x] Given I edited the query after running it, then clicking does not change the step
      (the parts no longer match the text).
- [x] Given I point at a part a step runs, then a hint names the step (e.g. "Step 5:
      HAVING COUNT(*) > 1") before I click.
- [x] Given a click that goes to a step, then the editor keeps the cursor where I clicked,
      so editing still works as before.

## Out of scope
- A keyboard command for "go to the step at the cursor" (possible later).
- Steps of a correlated subquery for another outer row: the click goes to the steps shown
  for the chosen row.

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-31)
1. **Trigger:** a plain click, only while the text is the text that ran (the user's
   choice); a click that selects text (a drag) does not move.
2. **Hint:** a small tooltip by the pointer with the step number and label, and the
   pointed part underlined lightly; nothing while the text has been edited.

## Open questions
- None.
