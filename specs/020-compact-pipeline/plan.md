# Plan 020: A pipeline that fits without scrolling
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (approved with the
proposal)

## Design
Frontend only.
- New `pipelineLayout.ts` (pure, tested): `folded(groups, current, opened)` → which groups
  show as one node (not the main query, not the current step's group, not one the user
  opened); `compact(stepCount, foldedCount, width)` → whether steps must shrink, from the
  widths the CSS gives (full step 118 px, compact step 56 px, folded node 150 px).
- `Pipeline.tsx`: the width of its box from a ResizeObserver; `opened` (groups the user
  opened by clicking their node) kept until the steps change; a folded group renders as
  one node (nested-box icon, ticked if passed, its title, "3 steps · 6 rows"); in compact
  mode every step but the current one gets the `compact` class.
- CSS: `.compact` hides the detail line and narrows the step; folded node style; the
  pipeline keeps `overflow-x: auto` only as a last resort.

## Files that change
- frontend: `pipelineLayout.ts` + test (new), `Pipeline.tsx`, `styles.css`.
- docs: project-spec §5 (UI), roadmap.

## Risks and rollback
- Layout flicker on resize → the choice is computed from widths, not by measuring the
  rendered steps, so it never oscillates.
- Rollback: branch-only until merged.

## Proof
- Criteria 1, 3, 4 (fold choice, compact choice): `pipelineLayout.test.ts`.
- Criteria 2, 5, 6: browser check by the user.

## Departures (during the build)
- An opened group gets a "fold" link in its header to fold it again.
- The line between steps is drawn in two halves per step (edge to circle), so steps of
  different widths (full, compact, folded) still join up.
