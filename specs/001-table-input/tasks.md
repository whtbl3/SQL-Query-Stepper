# Tasks 001: Table input

<!-- Small, independently testable. Test first. Tick as you go. -->
- [x] T1 Inference: tests for int/decimal/bool/date/text/mixed/NULL → extend `_infer_column`.
- [x] T2 Markdown multi-table: tests → `parse_markdown_tables`.
- [x] T3 CSV: tests → `parse_csv`.
- [x] T4 Engine: tests for atomic batch, replace flag, drop, row limit → `load_tables`, `drop_table`.
- [x] T5 Correctness: CSV `products` fixture + corpus 003 + Markdown-vs-CSV identity test.
- [x] T6 API: tests → new/changed endpoints, size limit.
- [x] T7 Frontend pure logic: tests for `tableName.ts`, `storage.ts` (replay/prune) → implement.
- [x] T8 Frontend UI: `TablesPanel`, `DataTable`, `App` wiring; manual check in browser. (browser check: by the user)
- [ ] T9 `make check` green; docs + spec status; commit per task group.
