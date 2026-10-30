# Plan 007: Window function steps (and QUALIFY)
From: spec.md (Approved 2026-10-30) · Approved by: koldbreaks@gmail.com (2026-10-30)

Probe (DuckDB 2.0 / sqlglot 30): default frame with ORDER BY is RANGE up to the current
row, so tied rows share a running total; without ORDER BY the frame is the whole
partition; LAST_VALUE with the default frame returns the last of the current row's ties;
`LIST(x) OVER (<same window>)` returns exactly the frame's rows, so frame membership is
DuckDB-computed; QUALIFY works. sqlglot: `exp.Window(this=func, partition_by, order,
spec, alias)`; a named window is `Window(alias='w')` resolved through `select.args
["windows"]`.

## Design (backend `backend/sqlstepper/window.py` new; DuckDB computes everything)
- **Find windows:** unique `exp.Window` nodes in the SELECT list, in order of appearance;
  resolve named windows (partition/order/frame from the WINDOW clause plus own parts).
  Unsupported → `UnsupportedFeature`: GROUPS frames, EXCLUDE, FILTER or IGNORE NULLS on a
  window, a window inside ORDER BY or inside another window's arguments.
- **Window step query** = "rows so far" (the WHERE base: `_so_far` + WHERE for joins,
  `SELECT *` + WHERE for one table) plus hidden columns over the same window:
  `__val` (the function), `__frame = LIST(<row id>) OVER w`, `__arg` (its argument per
  row, for calculations), partition key values `__pk_i`, `__part = DENSE_RANK() OVER
  (ORDER BY partition keys)`, `__in_part = ROW_NUMBER() OVER (PARTITION BY … ORDER BY …,
  row id)`, `__peers = COUNT(*) OVER (PARTITION BY …, order keys)`, `__size = COUNT(*)
  OVER (PARTITION BY …)`, `__rank = RANK() OVER w`, and for navigation functions the
  row id the value came from (`LAG(<row id>, n) OVER w`, `FIRST_VALUE(<row id>) OVER w`, …).
  Rows displayed by partition, then position in partition.
- **Step:** kind `window`, label = the function as written, columns = rows-so-far
  columns + result column (alias or function text), `sources` = row ids, `reasons[i]` =
  that row's explanation, `detail` = `{partitions: [{label, rows}], frames: [[row
  indexes]] | null, frame_text, ties, result_column, shared_with, notes}`.
- **Explanations** (Python formats DuckDB's values):
  aggregates → `SUM = 5 + 10 + 20 + 20 = 55` (reusing the GROUP BY `calculation`);
  ROW_NUMBER → `row 3 of 4 in its partition`; RANK → `RANK 3: 2 rows come before;
  tied rows share a rank`; DENSE_RANK → `DENSE_RANK 3: 2 smaller values come before`;
  NTILE / PERCENT_RANK / CUME_DIST → formula with the row's numbers; LAG/LEAD → `value of
  row #k (2 rows before)` or `no row 2 before in this partition → NULL` / `→ default 0`;
  FIRST/LAST/NTH_VALUE → `value of row #k, the last row of this row's frame`.
- **Frame text:** no ORDER BY → "the whole partition"; ORDER BY, no frame → "from the start
  of the partition to this row, plus the rows tied with it (default RANGE frame)" + note
  + tie marks; explicit ROWS/RANGE → words for UNBOUNDED/n PRECEDING/CURRENT ROW/n
  FOLLOWING; ranking/navigation functions → "frames do not apply".
- **QUALIFY:** `_where_step(..., clause="QUALIFY")` over the rows-so-far base (its fallback
  learns `base.qualify(...)`); grouped query + QUALIFY → unsupported for now.
- **Order of steps:** FROM → JOIN → WHERE → WINDOW… → QUALIFY → SELECT → DISTINCT → ORDER
  BY → LIMIT. Grouped queries: no window steps (deferred), windows still evaluated in SELECT.
- `_SUPPORTED_ARGS` gains `windows` and `qualify`; `_shown_sql` handles both.

## Files that change
- backend: `window.py` (new), `steps.py`, `where.py` (clause name only), `engine.py`
  (hidden prefixes); tests `test_window_parse.py`, `test_window_steps.py`,
  `test_window_explain.py`, `test_qualify.py` (new), `test_security.py` (unsupported
  example moves from QUALIFY to GROUPS frames), corpus `042…051`, `test_api.py`.
- frontend: `api.ts`, `clause.ts` (QUALIFY keyword), `stepView.ts` (+ tests: QUALIFY
  filters rows; window helpers), `WindowView.tsx` (new: partitions, result column, hover
  frame, click to pin, pinned row's calculation + frame text), `App.tsx`, `styles.css`.
- docs: project spec §5, roadmap item 7, spec 007 status.

## Order of work
See tasks.md (T1–T8, each test first).

## Risks and rollback
- Frame membership is read from `LIST(row id) OVER w`; if a function's own frame semantics
  differ (ranking/navigation ignore frames), we show "frames do not apply" instead.
- Several windows multiply hidden columns; one query per window step keeps them separate.
- Rollback: branch-only until merged; one commit per task.

## Verification
1. `make check` green, output pasted.
2. `make dev`: `SELECT id, g, x, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run, RANK()
   OVER (PARTITION BY g ORDER BY x) AS r FROM s QUALIFY r <= 3` → two window steps,
   partitions a/b, tied rows marked, pinned row shows `SUM = 5 + 10 + 20 + 20 = 55`;
   QUALIFY step. User checks hover/pin in the browser.
