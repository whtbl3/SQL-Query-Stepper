# Plan 017: The SQL editor on the right
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
Frontend only, layout only.
- `App.tsx`: the work area holds two panes: the editor pane (editor, Run bar, query
  error) and the steps pane (pipeline, player, step body or the empty hint), with a
  divider between. The editor pane comes first in the page, so on narrow windows it
  stacks on top as today; on wide windows the grid puts it on the right. The empty hint
  says "write a SELECT on the right".
- Divider: a `role="separator"` element; dragging (pointer capture) or ← / → change the
  editor's share (25–60 %, default 35 %), stored with the other layout settings in
  localStorage (`theme.ts`, try/catch). The window key handler skips a focused divider
  (`[role=separator]`), so ← / → there resize instead of changing the step.
- CSS: the work area becomes a grid (steps | divider | editor) above 1000 px; the steps
  pane scrolls on its own, the editor pane fills the height and the editor inside it
  grows to fill it (no 320 px cap there); below 1000 px, one column, as today.

## Files that change
- frontend: `App.tsx`, `theme.ts` (+ a test for the stored width), `styles.css`.
- docs: project-spec §5 (UI), roadmap, spec status.

## Order of work
1. Stored width helpers with a test.
2. Panes, divider, CSS; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- The editor's own scroll and the page scroll fight → the steps pane and the editor pane
  each scroll on their own; the page does not.
- Rollback: branch-only until merged; layout only.

## Proof
- Criterion 3 (width limits, memory): unit test on the helpers.
- The rest: browser check by the user (layout).
