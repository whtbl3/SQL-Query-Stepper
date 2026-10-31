# Plan 018: A richer interface
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com (2026-10-31)

## Design
Frontend only; the step data from the server is unchanged.
- **Icons (new `icons.tsx` + `icons.ts`):** `ClauseIcon({kind, label})`, inline SVG line
  icons (20×20, `currentColor`, `aria-hidden`): FROM table, JOIN link, WHERE / HAVING /
  QUALIFY funnel, GROUP BY stacked cells, window frame, SELECT columns, DISTINCT
  single-copy, ORDER BY sort arrows, LIMIT scissors, EACH ROW loop, subquery / CTE nested
  box, set operation Venn (two circles, the kept region filled: both / overlap / left
  only, from the label). `aggregateSymbol(name)` (Σ x̄ # ↓ ↑, null otherwise) in a pure
  module, tested.
- **Stepper (`Pipeline.tsx` + CSS):** each step a circle (icon inside; a tick badge when
  done, a ring when current, number when later) on a line joining the steps; under it the
  keyword, detail, row count and the change from the step before (`rowChange`, tested).
  Groups keep their frames and "reads" links. Same props, same keyboard behaviour.
- **Step header (`StepBody.tsx`):** badge (icon + keyword in the clause colour), a chip
  "6 → 3 rows (−3)", and a sentence from `stepSummary(step, previous)` (new pure module,
  tested): per kind, with the step's own numbers (FROM: "read 6 rows from orders"; JOIN:
  "matched … into N rows, M without a match padded with NULL"; WHERE / HAVING / QUALIFY:
  "kept 3 of 6 rows: those where … is TRUE"; GROUP BY: "made 4 groups from 6 rows";
  window: "added N columns; every row stays"; SELECT: "computed N columns for each row";
  DISTINCT: "removed 2 duplicate rows"; ORDER BY: "sorted by …"; LIMIT: "kept the first
  N rows"; EACH ROW: "runs subquery 1 once for each of the 6 rows"; set operation:
  "kept N of M rows from both sides"). Aggregate symbols in the GROUP BY and window
  headers.
- **Empty page (`App.tsx`, new `samples.ts`):** the shop tables as Markdown and six
  example queries (join, GROUP BY + HAVING, window, correlated subquery, UNION, CTE),
  each checked against DuckDB by a backend corpus test. "Load sample tables" loads the
  ones not already loaded (existing load path, remembered like any load); an example
  button loads the samples if needed, puts its SQL in the editor and runs it. The editor
  gets a way to set its text from outside.
- **Brand:** the existing mark and name, slightly larger, with "steps through SELECT
  queries" as a subtitle on wide screens.

## Files that change
- frontend: `icons.tsx`, `icons.ts`, `stepSummary.ts`, `samples.ts` (new, with tests),
  `Pipeline.tsx`, `StepBody.tsx`, `PlayerBar.tsx` (icon in the hint), `GroupOutline.tsx`
  / `WindowView.tsx` (symbols), `SqlEditor.tsx` (set text), `App.tsx`, `styles.css`.
- backend: corpus files for the six examples (and the sample tables as a fixture).
- docs: project-spec §5 (UI), roadmap, spec status.

## Order of work
1. Pure helpers with tests: `aggregateSymbol`, `rowChange`, `stepSummary`, samples
   (tables parse, examples run in the corpus).
2. Icons and the stepper.
3. Step header (badge, chip, sentence, symbols).
4. Empty page with samples and examples; brand.
5. `make check`, docs, merge; browser check by the user.

## Risks and rollback
- Visual regressions in light theme → every new colour uses the existing tokens.
- An example query that stops matching DuckDB → covered by the corpus.
- Rollback: branch-only until merged; one commit per task.

## Proof
- Criteria 2, 3, 5 (Venn choice, symbols, sentence and chip): unit tests.
- Criterion 6 (examples correct): backend corpus.
- Criteria 1, 4, 7, 8: browser check by the user.

## Departures (during the build)
- Every stepper circle shows its clause icon (later steps in grey) and the step number
  sits before the keyword, so the icon is visible for every step (the spec's "later ones
  numbered" is kept by the number).
- The sample tables and examples live in one JSON file that the frontend imports and a
  backend test reads, so the examples are checked against DuckDB on the same data.
- Row changes compare a step with the previous step of the same query, skipping a
  correlated subquery's steps shown in between; FROM has no change.
- The old row-count bars in the pipeline were dropped for the count and its change.
