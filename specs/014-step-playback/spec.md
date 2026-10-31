# Spec 014: Play the steps like a recording
Status: Implemented · Intent: user request 2026-10-31 ("show the steps one by one automatically,
like audio, with forward / back / pause") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
Going through a query means clicking every step or pressing → again and again, and my
attention goes to the controls instead of the rows. I want to sit back and watch the
query run step by step, stop when something surprises me, go back a step or two, and
carry on, the way I listen to a recording.

## Outcome
A player bar sits with the step view: play / pause, back and forward one step, to the
first and the last step, a speed setting, and a progress bar with one mark per step
(in its clause colour) that I can click or drag to jump. While playing, the current step
advances on its own; everything that follows the current step today (the step table,
the pipeline, the SQL highlight of spec 012) follows it.

## Users and scenarios
- Me, running a long query with CTEs and watching all its steps play while I read.
- Me, pausing on a WHERE step to read the reasons, then going back to the JOIN before it.
- Me, speeding up through FROM and SELECT steps I already understand.

## Acceptance criteria
- [x] Given steps, when I press play, then the next step becomes current after a set
      time, again and again, until the last step, where playing stops.
- [x] Given playing, when I press pause, then the current step stays; play continues from it.
- [x] Given the last step is current, when I press play, then it starts again from step 1.
- [x] Given back / forward, first / last, then the current step changes accordingly,
      whether playing or not; while playing, the timer restarts from the new step.
- [x] Given the progress bar, then it shows one mark per step in its clause colour, the
      current position, and the groups (CTE, subquery, query k); clicking or dragging on
      it goes to that step.
- [x] Given the speed setting (slow, normal, fast), then the time per step changes, takes
      effect at once, and is remembered next time.
- [x] Given I choose a step another way (pipeline, ← / →, a link), then playing continues
      from that step if it was playing.
- [x] Given I run a new query, choose another outer row, or start editing the SQL, then
      playing stops.
- [x] Given the keyboard, then Space plays / pauses and Home / End go to the first / last
      step, except while typing in the editor or a form.
- [x] Given a screen reader, then the controls have names, and the current step is
      announced when it changes.

## Out of scope
- Animating rows inside a step (rows sliding out when removed, joining pairs moving).
- Exporting a playback as video or GIF.
- Playing the steps of every outer row of a correlated subquery in turn (added by spec 015).

## Decisions that change
- None.

## Decisions (resolved open questions, 2026-10-31)
1. **Time per step:** the same for every step; the speed starts at fast (1.5 s), with
   normal (3 s) and slow (5 s) to choose from.
2. **No automatic pausing:** I pause myself.
3. **Bar placement:** right under the pipeline, above the step table, replacing the
   "Step 5 of 17" line.
4. **Spec 013** follows this one, with a plain click (only while the SQL is unchanged).

## Open questions
- None.
