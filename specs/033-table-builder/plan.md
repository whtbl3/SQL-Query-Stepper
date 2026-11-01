# Plan 033: Build a table by typing it
From: spec.md (approved in chat 2026-11-01) · Approved by: koldbreaks@gmail.com

## Design
- Backend: `ParsedTable.types` (per column "auto" or a chosen type); `engine._prepare`
  converts a chosen column with its converter (the same as inference uses) and collects
  bad cells ("row 2, column n: '10x' is not an integer", first five); `POST
  /api/tables/grid` {name, columns: [{name, type}], rows} checks row widths and loads.
- Frontend: `gridTypes.ts` (pure, tested) mirrors the inference and the checks, reads
  cells (empty → NULL, '' → empty text) and splits pasted cells; `TableBuilder.tsx` is
  the grid; the dialog gets a third tab; loads are remembered as `kind: "grid"` with the
  table as JSON.

## Proof
- `test_grid.py`: Auto and chosen types (leading zeros kept as text), bad cells named,
  row widths, booleans and timestamps; `gridTypes.test.ts`; e2e: build a table, a bad
  date is named, fix it, add it, query it and see 007.
