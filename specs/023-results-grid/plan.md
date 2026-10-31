# Plan 023: A results grid like a SQL workbench's
From: spec.md (Approved 2026-10-31, without column profiles) · Approved by:
koldbreaks@gmail.com

## Design
Frontend only.
- `columnKind` (pure, tested): number / text / date / bool / list, from the DuckDB type
  when known (table viewer), otherwise from the values (NULLs left out).
- `DataTable`: a kind icon before each column name; headers in the interface font.
- Step tables: thin lines between columns; a size bar above ("11 rows · 8 columns ·
  3 removed"); a table that fits its box no longer scrolls inside it (the pane scrolls,
  sticky headers stay in view); a wider table (measured with a ResizeObserver on the box
  and the table) scrolls inside, up to 70 % of the window height.
- Thin, rounded, quiet scrollbars everywhere (WebKit pseudo-elements; `scrollbar-width`
  for Firefox), stronger on hover; the tables beside a join show up to 360 px.

## Proof
- `format.test.ts` (column kinds); e2e: a fitting table has no inner vertical scroll,
  column kind icons and the size bar show; existing layout tests stay green.
