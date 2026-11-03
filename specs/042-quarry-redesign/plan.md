# Plan 042: Stepwise, the Quarry redesign

The approved plan, in short (full version in the session plan of 2026-11-03).

## Files
- Tokens and fonts: `frontend/src/learn/tokens.css`, `base.css`, `frontend/src/styles.css`
  (Stepper tokens repointed, light palette removed), `frontend/src/Shell.tsx` (fonts, title).
- Theme switch removed: `frontend/src/theme.ts`, `icons.tsx`, `App.tsx`, `learn/LearnBar.tsx`.
- New: `learn/catalog.ts` (+ test), `learn/Strata.tsx`.
- Screens: `learn/Home.tsx`, `learn/UnitPage.tsx`, `learn/StepBar.tsx`, `learn/CoursePage.tsx`,
  `learn/bits.tsx`, `learn/learn.css`.
- Docs: `docs/design/quarry.md`, `docs/project-spec.md`, `docs/roadmap.md`.

## Order
1. Spec and before record. 2. Tokens, fonts, theme switch removed. 3. Catalog and Home.
4. Lesson and course pages. 5. Hallmark sweep, stamps, log. 6. `make check`, `make e2e`.

## Risks and rollback
The embedded Stepper's column keeps about its width; the font swap may move measured layout
(fix CSS, never a test). One branch, one merge commit: revert the merge to roll back.

## Proof
Every criterion: `make e2e` (unchanged tests), `catalog.test.ts` for the subjects and
filters, contrast computed for the tokens, screenshots before and after.
