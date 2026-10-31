# Plan 014: Play the steps like a recording
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
Frontend only; the step list from the server is unchanged.

**Logic (new `playback.ts`, pure, tested).** Speeds `fast` 1.5 s (default), `normal` 3 s,
`slow` 5 s, remembered in localStorage like the theme (wrapped in try/catch). Functions:
`play(current, count)` (from the last step → step 1), `tick(current, count)` (next step;
stops on the last), `stepAt(fraction, count)` (progress-bar position → step),
`segments(steps)` (per step: clause colour, group start for a divider, label for the
hint), `announcement(step, i, count)` ("Step 5 of 17: WHERE amount > 10").

**State (`App.tsx`).** `playing` and `speed`. One effect: while playing, a timer of
`speed` ms per current step advances it; its dependencies are `playing`, `current`,
`speed`, so any move (button, pipeline, ← / →, a link, the bar) restarts the timer from
the new step and playing continues. Playing stops on run, on choosing an outer row and on
the first edit of the SQL. Keys added to the existing handler (same "not while typing"
rule): Space (play / pause; not when a button has focus, which handles Space itself),
Home, End.

**Player bar (new `PlayerBar.tsx`).** Between the pipeline and the step table, replacing
the "Step 5 of 17" footer: first, back, play / pause, forward, last (inline SVG icons with
names and titles), the step counter, a speed switch (three buttons, the chosen one
pressed), and the progress bar: one segment per step in its clause colour, a divider where
a group starts, the current step marked. The bar is a `role="slider"` (arrow keys move
one step); pointer down / move with pointer capture jumps and drags; hovering shows the
step's label. A visually hidden live region announces the current step.

**Pipeline.** The current step's box scrolls into view (nearest) when it changes, so a
playing pipeline wider than the screen follows along.

## Files that change
- frontend: `playback.ts` + `playback.test.ts` (new), `PlayerBar.tsx` (new), `App.tsx`,
  `Pipeline.tsx`, `styles.css`.
- docs: project-spec §5 (UI), roadmap, spec status.

## Order of work
1. `playback.ts` with tests (play, tick, stepAt, segments, announcement, speed storage).
2. Player bar, App state and timer, stop rules, keys, pipeline scroll; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- A timer left running after unmount or a new run → the effect cleans up its timeout on
  every change; run / outer-row / edit set `playing` false.
- Space typed in the editor toggling playback → the handler skips the editor, inputs and
  buttons, as ← / → do today.
- Rollback: branch-only until merged; nothing on the server changes.

## Proof
- Criteria 1–3, 6 (logic, speed memory): `playback.test.ts`.
- Criterion 5 (segments, stepAt): `playback.test.ts`.
- Criteria 4, 7–10: code review of the effect and handlers + browser check by the user.

## Departures (during the build)
- The pipeline follows the current step by scrolling only sideways inside itself, never
  the page, so reading the step table while it plays is not interrupted.
- The bar's hint is a small tooltip drawn above the pointed segment (a native title does
  not update while the pointer moves).
