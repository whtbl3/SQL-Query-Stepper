# Plan 013: Click the SQL to go to its step
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com ("làm Spec 013 đi")

## Design
Frontend only: every step already has `highlight.main` (spec 012), [start, end) spans in
code points of the text that ran.
- New `sqlTarget.ts` (pure, tested): `codePoints(text, utf16)` (editor offset → server
  offset) and `stepAtOffset(steps, offset)` → the step whose main span holds the offset,
  the smallest span winning (ties: the earlier step), with that span; null when none.
- `SqlEditor`: optional `pick(offset)` → `{label, span} | null` and `onPick(offset)`.
  DOM handlers on the editor: on mouse move, the pointed step's span is underlined (a
  mark decoration) and a tooltip shows "Step 5: HAVING COUNT(*) > 1" (CodeMirror
  `showTooltip`), both from one state field; cleared on mouse leave. On click with an
  empty selection (not a drag), `onPick`; the click still places the cursor.
- `App`: passes `pick` / `onPick` only while the editor text equals the text that ran;
  `onPick` selects the step like the pipeline does (playing continues, spec 014).

## Files that change
- frontend: `sqlTarget.ts` + `sqlTarget.test.ts` (new), `SqlEditor.tsx`, `App.tsx`,
  `styles.css`.
- docs: project-spec §5 (UI), roadmap, spec status.

## Order of work
1. `sqlTarget.ts` with tests (nesting, ties, outside, code points).
2. Editor hover / click, App wiring; build.
3. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- A click meant to place the cursor moves the step view: accepted by the user's choice;
  drags (selections) never move it, and an edited text disables it.
- Rollback: branch-only until merged; frontend only.

## Proof
- Criteria 1–3 (choice of step, nesting, outside): `sqlTarget.test.ts`.
- Criteria 4–6 (edited text, hint, cursor kept): code review + browser check.
