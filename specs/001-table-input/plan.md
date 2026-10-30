# Plan 001: Table input (several Markdown tables + CSV upload)
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

## Files that change
Backend (`backend/sqlstepper/`)
- `markdown.py` — new `parse_markdown_tables(text, default_name) -> list[ParsedTable]`
  (`ParsedTable`: name, columns, rows, first_line). Name line = only an identifier,
  optional leading `#`s or trailing `:`. A single table with no name line uses
  `default_name`; with several tables, a table without a name line is an error.
  Errors carry table name + source line. Existing `parse_markdown_table` reused per block.
- `csvfile.py` (new) — `parse_csv(text, name) -> ParsedTable` using Python's `csv`
  module (not DuckDB: same inference as Markdown, and DuckDB has no file access).
  Strips a BOM, trims cells, empty/`NULL` → None, ragged row error with line number.
- `engine.py` — `_infer_column` gains BOOLEAN (`true`/`false`, any case) and DATE
  (strict `YYYY-MM-DD`); order: BIGINT → DOUBLE → BOOLEAN → DATE → VARCHAR; all-NULL
  column → VARCHAR. `MAX_ROWS = 1000`. New `load_tables(list[ParsedTable]) -> list[LoadResult]`
  validates everything first, then creates all tables in one DuckDB transaction
  (all or nothing) and reports `replaced` per table. `drop_table(name)`.
  `list_tables()` adds column types (from `DESCRIBE`).
- `app.py` — `MAX_BYTES = 1_000_000`.
  `POST /api/tables {markdown, default_name}` → `{tables: [{name, replaced, row_count}]}`
  (body changes from `{name, markdown}`; only our UI uses it).
  `POST /api/tables/csv {name, csv}` — CSV text sent as JSON (browser reads the file),
  so no new dependency (python-multipart) is needed.
  `DELETE /api/tables/{name}`; `GET /api/tables` returns columns with types.
  Errors: 400 `{kind: "table" | "too_large", error}`.

Backend tests (`backend/tests/`)
- `test_markdown.py` — multi-table paste, name-line variants, missing name with 2 tables,
  error names table + line.
- `test_csv.py` (new) — header, quoted commas, BOM, NULL/empty, ragged row line number.
- `test_inference.py` (new) — each type, mixed column → VARCHAR, NULLs ignored.
- `test_engine.py` (new) — replace flag, failing table in a batch loads nothing,
  drop, > 1,000 rows rejected.
- `conftest.py` + `corpus/003_csv_types.sql` — fixture adds a CSV-loaded `products`
  table (decimal, boolean, date columns); corpus check vs DuckDB covers it.
  New test: same data as Markdown and as CSV → identical `DESCRIBE` and rows.
- `test_api.py` — new endpoints, `too_large`, delete.

Frontend (`frontend/src/`)
- `api.ts` — `loadMarkdown`, `loadCsv`, `deleteTable`, `listTables`, typed results.
- `storage.ts` (new, pure + tested) — remembered load log in localStorage:
  `[{kind: "markdown"|"csv", text, name}]` plus the current table-name set.
  `restoreIfNeeded()`: if the server lacks any remembered table, replay the log in order,
  then delete names not in the current set. Log is pruned when a load's tables are all
  replaced/deleted. All storage access wrapped in try/catch (works without storage).
- `tableName.ts` (new, tested) — CSV file name → valid table name (`My Orders.csv` → `my_orders`).
- `TablesPanel.tsx` (new) — paste box + default name + Load; CSV picker (multiple files,
  editable name per file) + Upload; list of tables (name, columns with types,
  collapsible rows via `<details>`, Delete); "Replaced table X" notice; errors.
- `DataTable.tsx` (new) — the grid now in `App.tsx`, reused for steps and table previews.
- `App.tsx` — uses the two components; calls `restoreIfNeeded()` on start and before Run.

Docs: `docs/project-spec.md` §2 (inference rule) and §5 (API), `docs/roadmap.md` item 2
→ Implemented, spec Status → Implemented.

## Order of work
See tasks.md (T1–T9, each test first).

## Risks and rollback
- Inference change (BOOLEAN/DATE) changes types of existing tables → covered by the
  corpus vs DuckDB and identity test. Rollback: revert T1 commit.
- API body change for `POST /api/tables` → UI and tests updated in the same branch.
- localStorage replay could reload stale data → replay only when the server is missing a
  remembered table; deleting in the UI updates the log. Rollback: remove the
  `restoreIfNeeded` call; server behaviour unaffected.
- Whole feature lives on `feat/001-table-input`; rollback = don't merge / `git revert`.

## Proof (criterion → test)
1 two named tables → test_markdown multi · 2 default name → test_markdown single ·
3 CSV named after file → test_api csv + tableName.test · 4 Markdown = CSV → identity test ·
5 NULL/empty → test_csv, test_markdown · 6 types → test_inference · 7 replace notice →
test_engine replace + test_api · 8 panel/delete → test_api delete + manual UI ·
9 malformed → test_markdown/test_csv/test_engine errors (table + line) ·
10 restore → storage.test replay + manual (restart server, Run) · 11 correctness → corpus 003.

## Verification
1. `make check` → all green, output pasted.
2. `make dev`; in the browser: paste the customers + orders example (two name lines) →
   both listed with types; upload a CSV → listed; reload same name → "Replaced";
   delete a table; restart the server (touch a backend file) → Run still works
   because tables were restored.
