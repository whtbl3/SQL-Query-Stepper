# Plan 025: Follow one row through the query
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Frontend only: every link between steps is already in the API (previous rows, group
  members, source row ids, CTE and set operation sides, unmatched join rows).
- `trace.ts` (pure, tested) builds the links between each step and the one before, then
  walks back and forward from the chosen row: the related rows per step, and where the
  line ends (removed by a step with its reason, or dropped by a JOIN that cannot match).
- `TraceTrail.tsx`: a trail above the table, one stop per step (row numbers, or the
  group's key), the current step stressed, the ending in red, and Clear.
- `DataTable` row number becomes the trace button (and T on a focused row); traced rows
  get a bar and a tint; `GroupOutline` and `WindowView` mark traced groups and rows;
  the pipeline rings the steps the row reaches and marks the step that removes it.
- `App` keeps the traced row; a new run or Escape clears it.

## Departures
- A row dropped by an inner JOIN has no row in the JOIN step; the trail ends at that JOIN
  with the unmatched reason instead of pointing at a row.

## Proof
- `trace.test.ts` (WHERE removal, group members, CTE source, set operation sides, JOIN
  drop); e2e: trace a removed row, the trail ends "removed by WHERE", FROM marks the same
  row, Escape clears.
