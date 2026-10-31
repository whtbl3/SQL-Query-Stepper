# Plan 022: Motion that shows what changed
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (with the proposal)

## Design
Frontend only; CSS animations on transform / opacity, one Web Animations call for ORDER BY.
- Step view: `StepBody` remembers the previous step index; its section is keyed by the
  step and gets `enter-forward` / `enter-back` (keyframes: translateX ±16 px → 0, opacity
  0 → 1, 200 ms).
- Removed rows: a wrapper class `animate-rows` when the step has ≤ 200 rows; removed rows'
  cells start at full opacity and fade to the struck look (220 ms, 120 ms delay).
- Iterations: the `input` round group's cells slide up and fade in (220 ms).
- Stepper: the line's colour transitions; the current circle gets a one-time ring pulse.
- Progress bar: the current segment grows with `transform: scaleY` and transitions.
- ORDER BY: `DataTable` takes `moveFrom` (each row's position in the step before, from
  `previous_rows`); on mount, if ≤ 100 rows and motion is allowed, each row animates from
  its old offset to 0 (Web Animations, 300 ms).
- Reduced motion: the existing reduced-motion rule also turns animations off; the ORDER
  BY animation checks the media query.

## Files that change
- frontend: `StepBody.tsx`, `DataTable.tsx`, `styles.css`; e2e tests (reduced motion has
  no running animations; ORDER BY rows end sorted; movements end within 400 ms).
- docs: project-spec §5 (UI), roadmap.

## Risks and rollback
- Jank on large tables → row motion only up to 200 / 100 rows; the view slide is a single
  composited layer. Rollback: branch-only until merged.

## Proof
- e2e: reduced motion → `document.getAnimations()` empty after a step change; ORDER BY rows
  in sorted order after the move; all animations finished 400 ms after a step change.

## Departures (after user review: "barely visible")
- Frames captured with Playwright showed the 16 px / 200 ms slide was over in ~60 ms.
  Movements are now larger and longer but still end within ~1 s of a step change:
  48 px / 360 ms slide, rows cascading in (first 15, 22 ms apart), removed rows flashing
  red then fading, a pop on the current circle, ORDER BY rows moving over 520 ms.
- A motion button in the top bar turns motion on or off (remembered); without a choice
  the system's reduced-motion setting decides (Windows "Animation effects" off counts as
  reduced, which turned every movement off).
