# Spec 017: The SQL editor on the right
Status: Implemented · Intent: user request 2026-10-31 ("split the screen in two: the query input
on the right, the rest as it is") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The editor sits above the steps. Once I scroll down to read a step's table, or while the
steps play, the query and its highlight (spec 012) scroll out of sight, so I lose the
link between the step and the SQL it runs, which is what the highlight is for.

## Outcome
The work area is split in two side by side: on the left the pipeline, the player and
the current step, exactly as today; on the right the SQL editor with its Run button and
errors, always in view at full height, so the highlighted part of the query stays
visible whatever step is shown or however far the table is scrolled.

## Users and scenarios
- Me, playing a long query and watching the highlight move through the SQL on the right
  while the tables change on the left.
- Me, scrolling down a long WHERE table and still seeing the WHERE in the editor.

## Acceptance criteria
- [x] Given a wide window, then the editor is on the right of the steps, about a third of
      the work area wide, and the steps fill the rest; the tables panel stays on the far
      left as today.
- [x] Given I scroll the steps, then the editor stays in view and uses the full height.
- [x] Given the divider between the two halves, when I drag it (or use the arrow keys on
      it), then the widths change, within limits, and are remembered next time.
- [x] Given a query error, then it shows under the editor on the right.
- [x] Given a narrow window, then the editor goes back above the steps, as today.
- [x] Given everything on the left (pipeline, player, step views, highlight, row choice),
      then it works as before.

## Out of scope
- Moving the tables panel.
- Clicking the SQL to go to its step (spec 013).

## Decisions that change
- The page layout of the project spec (editor on top) becomes editor on the right on
  wide windows.
- Spec 016 (a split inside the step view) was a misreading of this request and is
  withdrawn and reverted.

## Decisions (agreed with the user, 2026-10-31)
1. **Width:** the editor about 35 %, the divider can be dragged and is remembered.
2. **Narrow windows:** the editor goes back on top.

## Open questions
- None.
