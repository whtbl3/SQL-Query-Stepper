# Plan 026: Execution order in the editor
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Frontend only: every step already has its own part of the query (`highlight.main`).
- `orderBadges` (pure, tested): the start of each step's first part in editor offsets,
  steps starting at the same place joined, in the step's clause colour.
- `SqlEditor`: badges are widget decorations (not text) before each part; the current
  step's badge filled; a click goes to the step; any edit clears them.
- `App`: badges only while the text is the one that ran and the "Order" switch (in the
  editor bar, remembered) is on.

## Departures
- None.

## Proof
- `highlight.test.ts` (place, colour, shared place, offsets); e2e: SELECT shows 6 and FROM
  1, a badge goes to its step, the switch hides them, an edit clears them.
