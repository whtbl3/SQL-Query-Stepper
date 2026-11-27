# Project spec: SQL Query Stepper
Status: approved · Derived from: docs/intent.md

<!-- The long-lived spec. Each feature in specs/NNN-*/ updates it when implemented. -->

## 1. Goal
A localhost web tool that shows how a SELECT query is evaluated, step by step, in
logical order, on small user-supplied tables. Each step shows the intermediate table,
which rows entered or left, and why. The final step always matches DuckDB.

## 2. Scope (in / out)
**In**
- Define tables by pasting Markdown tables (several per paste, a name line above each)
  or uploading CSV files. `NULL` (any case) and empty cells are SQL NULL. Column types
  follow one rule for both formats: BIGINT → DOUBLE → BOOLEAN (`true`/`false`) →
  DATE (`YYYY-MM-DD`) → VARCHAR (spec 001). Limits: 1 MB per input, 1,000 rows per table.
- SELECT queries in DuckDB dialect: all JOIN types, WHERE, GROUP BY, aggregates,
  HAVING, window functions, SELECT, DISTINCT, ORDER BY, LIMIT/OFFSET, CTEs,
  subqueries (non-correlated and correlated).
- Per-step explanation of row changes.

**Out:** real database connections, INSERT/UPDATE/DELETE/DDL, large data,
multi-user, sign-up, deployment (see intent). One local account signs in (spec 043).

## 3. Architecture (box level)
```
Browser (React + Vite + TS)
  table editor · SQL editor · step timeline · table view with row highlights
        │  JSON over HTTP (127.0.0.1 only)
FastAPI backend (Python)
  ├─ tables:   parse Markdown / CSV → load into DuckDB (in-memory)
  ├─ planner:  sqlglot parse → logical step list (FROM, JOIN, WHERE, ...)
  ├─ executor: for each step, build a SQL query for "the table so far", run it in DuckDB
  └─ explainer: diff consecutive steps by row id → row status + reason
DuckDB (in-memory, one connection per process)
```
Core idea (ADR 0001): every intermediate table is computed **by DuckDB**, from a SQL
query that the planner derives from the user's query. We never re-implement SQL
semantics; we only decompose the query and compare results.

Row lineage: each loaded table gets a hidden `__rid` column (1..n). Joined rows carry
the `__rid` of every source table, so the explainer can say "customer 4 (Dan) had no
matching order → right side is NULL".

## 4. Key data entities
- **Table**: name, columns (name, DuckDB type), rows. Lives in DuckDB.
- **StepTree**: ordered list of Steps for one query.
- **Step**: `kind` (from, join, where, group, having, window, select, distinct,
  order, limit, cte, subquery), `label`, `sql_fragment` (part of the user's query),
  `columns`, `rows`, `row_status[]` (added, kept, removed, matched, null_extended),
  `reasons[]` (per row, short text or null), `source_names` + `sources[]` (join queries:
  each source alias, and per row its row number in each source), `children` (nested
  StepTree for CTE/subquery), `detail` (kind-specific: `join_type` and `unmatched` rows
  for joins; groups for GROUP BY; partitions, order, frames for windows).

## 5. Interfaces (APIs, files, UIs)
HTTP API (JSON):
- `POST /api/tables` — body `{markdown, default_name}` → `{tables: [{name, replaced, row_count}]}`.
  All tables in a paste load together or not at all.
- `POST /api/tables/csv` — body `{name, csv}` (CSV text; the browser reads the file).
- `GET /api/tables` — `{tables: [{name, columns, types, rows}]}`.
- `DELETE /api/tables/{name}`
- Table errors: 400 `{kind: "table" | "too_large", error}`; messages name table and line.
- `POST /api/steps` — body `{sql}` → StepTree, or `{error, position}` on parse /
  unsupported-feature / DuckDB error.
- `POST /api/steps` also takes `outer_rows: {"<subquery number>": row}` to choose, per
  correlated subquery, the outer row whose own steps are shown (spec 010; replaces the
  planned separate endpoint).
- `POST /api/steps` also returns `tables`: per table, CTE or subquery the query reads, in
  written order, `{name, alias, kind: table | cte | subquery, columns}` (the columns it
  uses; found by qualifying the query against the loaded tables; spec 019).

Implemented so far: `[WITH ...] SELECT [DISTINCT [ON (...)]] <projection> FROM <table> [JOIN ...]*
[WHERE ...] [GROUP BY ...] [HAVING ...] [WINDOW ...] [QUALIFY ...] [ORDER BY ...]
[LIMIT ...] [OFFSET ...]` with INNER,
LEFT, RIGHT, FULL, CROSS (and comma) joins, ON or USING (spec 002). The WHERE step (spec
003) lists every previous row with `row_status` kept/removed and `detail` = `{parts,
combinator, part_values, results, exact, notes}`; SELECT aliases in WHERE resolve as in
DuckDB; subqueries in WHERE are unsupported. GROUP BY (spec 004) adds a `group` step (one
row per group; `detail` = `{keys, aggregates, members, member_columns, calculations,
notes}`) and a `having` step shaped like WHERE; GROUP BY ALL, positions and aliases resolve
as in DuckDB; ROLLUP / CUBE / GROUPING SETS are unsupported. Spec 005: join steps also
return `detail.right` (the joined table), `detail.match` (colour group per row of each input
and of the result, from the pairs DuckDB produced) and `colorable`; group steps return
`key_columns` and `aggregate_columns` for highlighting. Spec 006: SELECT, DISTINCT, ORDER BY
and LIMIT/OFFSET are steps of their own (kinds `select`, `distinct`, `order`, `limit`); the
last step's kept rows are the result. `detail.previous_rows` links rows to the step before;
SELECT adds `expressions`; ORDER BY adds `sort_columns`, `extra` (keys not selected), `ties`
and `tie_groups`; LIMIT PERCENT is unsupported. Spec 007: one `window` step per window
function (after WHERE, before SELECT) with `result_column`, `partitions`, `frames` (row
indexes from DuckDB's LIST over the window; null for ranking and LAG/LEAD), `frame_text`,
`ties` and `shared_with`; a `qualify` step shaped like WHERE. GROUPS frames, EXCLUDE,
FILTER / IGNORE NULLS on windows, windows in ORDER BY, and QUALIFY with GROUP BY are
unsupported; windows in grouped queries have no step yet (their results are correct). Spec
008: with `WITH`, each CTE's own steps come first, in written order, then the main query's;
every step has `scope` (the CTE it builds, null for the main query); a CTE's last step has
`detail.cte_result` = `{name, columns, rows, reads, read_by, notes}`; FROM / JOIN steps
reading a CTE have `detail.cte_source`. Each CTE is kept for the
request as a temp table filled from its last step's rows and dropped afterwards; internal
names never reach the client. WITH RECURSIVE is unsupported.
Join queries show qualified
`alias.column` headers in FROM/JOIN steps; a step over 10,000 rows returns
`kind: too_large`. NATURAL/ASOF/POSITIONAL/SEMI/ANTI joins, LATERAL, table functions and
all later clauses return `kind: unsupported`. Spec 009: non-correlated subqueries are built
like CTEs, before the query using them: a subquery in FROM / JOIN is a group named by its
alias (`cte_result.kind` `from`); a subquery in WHERE, HAVING, QUALIFY or SELECT is a group
"subquery N (CLAUSE)" (`kind` `subquery`) whose `returns` is `{kind: value, value}`,
`{kind: list, values, has_null}` or `{kind: rows, count}`; the query reads it through a
reference DuckDB evaluates per row, and reasons name it ("customer_id 2 is not in
subquery 1 (1, 3, NULL), …"). Correlated subqueries and subqueries in ON, ORDER BY or
GROUP BY are unsupported. Spec 010: a correlated subquery in WHERE, HAVING or SELECT
is a group just before the step that uses it: a `per_row` step (the rows so far, each with
the subquery's answer computed by DuckDB; `detail` = `{subquery, answer_kind, outer_refs,
outer_columns, chosen, input_count}`), then the subquery's own steps for the chosen outer
row, its outer values written in. Reasons use each row's answer. More than 200 distinct
outer inputs, correlation in FROM / QUALIFY, and two levels of correlation are
unsupported. Spec 011: UNION, INTERSECT and EXCEPT (with or without ALL), also chained,
inside a CTE or a non-correlated subquery: each query is a group "query k" (scope; its last
step has `cte_result.kind` `query`), then one `setop` step per operator in DuckDB's order,
labelled by the operator, listing the left side's rows then the right side's with
`row_status`, reasons and `detail.set_op` = `{operator, name, inputs: [{name, rows}],
sides}`; an intermediate combine step has `cte_result.kind` `set`. Statuses come from
counts DuckDB computes over both sides (PARTITION BY every column, NULLs equal); for
equal rows the first in written order is shown as kept. ORDER BY / LIMIT / OFFSET after
the last query are `order` / `limit` steps over the result. BY NAME, a set operation in a
correlated subquery, ORDER BY / LIMIT on a parenthesised set operation, and VALUES lists
are unsupported (VALUES lists were later supported: each is kept as a table with row ids
first, shown as "VALUES (n rows)", also as a CTE body). Spec 012: every step has `highlight` = `{main, reads, context}`, spans
`[start, end)` in code points of the submitted SQL: the clause the step runs (a combine
step: its operator; per_row: the subquery; window: its functions), what it reads
(GROUP BY: its aggregates; per_row: the outer columns; combine: both sides), and for
steps with a scope the CTE / subquery / part they belong to. Found by the path of each
step's query in the user's tree and sqlglot's token offsets; a part that cannot be found
is left out. The editor shows them while its text is the text that ran.
`children` arrives with later roadmap items.

The browser remembers loaded tables (localStorage) and re-sends them when the server
has lost them, e.g. after a restart; the server itself still keeps nothing on disk.

UI: left panel = tables; on wide windows the work area is split: steps on the left, the
SQL editor on the right at full height (about 35 %, divider draggable and remembered;
spec 017), on narrow windows the editor is on top; pointing at a part of the query that a
step runs names that step and clicking it goes there, while the text is the one that ran
(spec 013); clause icons (Venn diagrams for set operations, Σ x̄ # ↓ ↑ for aggregates),
a stepper pipeline (circles on a line, ticks, row changes), step headers with a badge, a
rows chip and a one-sentence summary, and an empty page with sample tables and example
queries (spec 018); the tables panel lists the tables the last run read first ("Used by this
query", with their aliases) and the others below, faded (spec 019); the pipeline always fits its width: groups away from the current step fold
into one node and, if needed, steps other than the current one shrink (spec 020);
step timeline (click or ←/→);
main = table of the current step with row colors; the editor highlights the
current step's part of the query (spec 012); a player bar under the pipeline plays the
steps (play / pause, back / forward, first / last, speed fast 1.5 s · normal 3 s · slow 5 s,
remembered; a progress bar with one segment per step to click or drag; Space, Home, End)
(spec 014); a correlated subquery plays once per outer row: its EACH ROW step and steps
repeat for each row, fetched with `outer_rows` (cached, the next row fetched ahead), with
"row k / n", "Skip rows" and a same-input note (spec 015); (kept / removed / added / NULL-padded)
and the reason on hover. Windows: click a row to highlight its frame.
Spec 021: WITH RECURSIVE: a recursive CTE's group shows its starting part's steps (round
0), an `iterations` step (every row of every round with `round`, kept / removed "already
found in round k"; `detail` = `{cte, union, rounds: [{round, read, added, dropped}],
round_of_row, chosen}`; its kept rows are the CTE's table), then the recursive part's
steps for the chosen round (`POST /api/steps` takes `rounds: {"<cte>": k}`). Every round
is computed by DuckDB; past 100 rounds or 10,000 rows the steps stop with a message;
playing goes through the rounds. SELECT without FROM is one SELECT step.
Spec 022: motion that shows what changed (step view slides in the direction travelled,
removed rows fade, a round's input slides in, the stepper pulses, ORDER BY rows move to
their sorted place in tables ≤ 100 rows); transform / opacity only, ≤ 320 ms, none under
reduced motion.
Spec 023: step tables read like a workbench results grid: lines between columns, a kind
icon per column (#, A, date, true/false), a size bar; a table that fits scrolls with the
pane; thin scrollbars; step table columns can be resized by dragging header edges.
Spec 024: a diagram above each step that changes rows (join Venn, WHERE / HAVING / QUALIFY
sieve, GROUP BY baskets, window lanes, set operation Venn, IN Venn) drawn from the step's
data; a part filters the table; a switch hides them. The API adds `set_op.other` and
`detail.in_subquery`.
Spec 041: the SELECT step's column diagram: the step before's columns on the left, the
outputs on the right, a line per column read (dashed for computed ones), dropped columns
faded "not selected"; pointing lights the joined columns and the table column; "Show
dropped columns" adds them to the table, struck through (remembered). The API adds
`detail.columns_in` and `detail.lineage` (`reads`, `kind`, `expression`), read from the AST.
Spec 025: clicking a row of a step table follows it through the query (or T): a
trail above the table lists its row in every step (or its group), where it was removed
and why; related rows are marked in every step and the pipeline rings the steps it
reaches. Escape or a new run clears it.
Spec 026: after a run each step's part of the query carries a badge with the step's
number in the pipeline (current one filled); clicking a badge goes to the step; an edit
clears them; an "Order" switch in the editor bar hides them (remembered).
Removed by spec 058 (2026-11-12): the Meaning panel, step sentences, purpose and model of
specs 028–038 below; only the summary stays, for an answer's explanation.
Spec 028: a "Meaning" panel under the editor: what the query returns in plain words,
one text per CTE, and one sentence per step (from fixed rules over the parsed query, no
model; unknown parts quoted as SQL); pointing at a sentence lights its SQL, a click goes
to its step. The API adds `Step.meaning` and `meaning: {summary, parts}`.
Spec 029: in queries with joins, a column written without its table reads as "`amount`
of `orders`" (SQLGlot's qualify on a copy of the tree; the query is not rewritten).
Spec 030: the panel opens with the query's purpose, said as a person would (for shapes
the rules recognise; the summary otherwise); the per-step list stays; `meaning` adds
`purpose`.
Spec 031: id counts read as their things, CASE / COALESCE(…, 0) / shares of the overall
total / VALUES lists in words, grouping keys kept only to sort by go to the order.
Spec 032: below 1280 px the tables panel is a drawer; below 1000 px one column (editor,
meaning with folded step sentences, steps); the examples are a bottom sheet; the player's
progress bar wraps onto its own line.
Spec 033: "Build a table" in the Add tables dialog: a grid of named columns, each Auto
(inferred) or a chosen type, cells (empty = NULL); `POST /api/tables/grid`.
Spec 034: an optional local model (Ollama, qwen2.5-coder:3b) rewords the rules' purpose
naturally; a check keeps every value and adds none, else the rules' wording stays;
`GET /api/llm`, `POST /api/meaning/natural`. Nothing leaves the computer.
Spec 035: an EN / VI switch for the model's wording (`language` in the request); the
rules stay in English. Requests using DuckDB take one lock (one shared connection).
Spec 036: the model gets the SQL and key facts and says the purpose in one sentence
(not the clauses); it must keep the values of conditions and LIMIT, one retry.
Spec 038: the model is hosted, not local: any OpenAI-compatible chat completions API
(default Gemini, gemini-3.8-flash, free tier) from SQLSTEPPER_LLM_KEY / GEMINI_API_KEY,
SQLSTEPPER_LLM_URL, SQLSTEPPER_LLM_MODEL; `make dev` reads a git-ignored .env.

Spec 040: a learning platform around the Stepper. Routes: `#/` Home (the lesson to
continue, the three courses), `#/course/<id>` the course outline (sections and numbered
lessons from the author's outline, a type filter) and `#/course/<id>/map` its knowledge map
(teaching lessons on the clause they teach), `#/lesson/<id>/<learn|quiz|practice>` a
lesson's three steps on one page (the Stepper kept across them) and
`/sandbox` the Stepper on its own. `POST /api/check`
`{sql, reference, ordered}` → `{correct, columns, missing, extra, order_ok}`: both queries
pass the SELECT check and DuckDB compares them (EXCEPT ALL both ways; by position when
ordered). Progress in localStorage (`sqlstepper.progress`: steps done and skipped as
`<unit>/<step>`, the last step opened); unit files
`frontend/src/learn/lessons/<id>.json`, checked by a test that runs every query.
Spec 047: every unit of the three courses is written, from the author's drafts in
`docs/lessons/{1-basic,2-intermediate,3-advanced}/<chapter>/<B|I|A>NN-*.md` (the file name
is the unit). Lessons run on the course's own tables (`docs/lessons/du-lieu/seed.sql`, built
by `make course-data` into `learn/course-data.json` and loaded beside every lesson; the
Sandbox keeps its samples and offers the course data too). A draft's stated result
("Kết quả", whole or cut short with "… và N dòng nữa") is checked against DuckDB; a query
shown failing ("**Lỗi**") must fail; a query that is not a SELECT on the course data, or that
follows a statement changing it, is shown without Run. An exercise whose solution is not
such a SELECT is a worked example, read and marked as read. Chapter quizzes say which lesson
each question comes from; a unit shows its reading time beside a clock. DuckDB binds each
query before the Stepper builds its steps, so its errors are DuckDB's own about the query as
written; inf and nan are sent as text.

Spec 045: each course is the author's outline (`docs/syllabus.md`, with its notes for
writers; a test keeps the titles the same): 50 units numbered 01–50, `<course>-NN` (B17 is
`basic-17`), each a lesson (Learn, Quiz, Practice; Learn and Quiz without SQL), a chapter
quiz (Quiz only) or a chapter practice (Practice only), all at `#/lesson/<id>`; the chapter
reviews and `#/review/` are gone (old addresses open Home). Advanced runs only its SELECT
units; a practice beyond SELECT says it is not available and is left out of the counts.
Progress stored before (no `v: 2`) is moved once to the new numbers. The browser tests use
lessons of their own (`frontend/e2e/fixtures/lessons`), built in only by `vite build --mode
e2e` (`make e2e`).
Spec 044: Learn blocks are paragraphs, SQL examples and figures. A figure names
`frontend/src/learn/figures/<name>.svg`, drawn by Claude in the page's tokens (only
`var(--color-*)`, `var(--clause-*)`, `currentColor`; a `viewBox`, no fixed size, no font,
script, handler or outside link), set inline as one image read by its `alt`, with an
optional caption; it is drawn for the text column, not shrunk into it. A figure of sample
data names its `query` and the rows it `shows`: the checks compare them with DuckDB's
result and find each value in the drawing. A missing drawing leaves its place saying so. Lesson
text sets **bold** and `code` inline, and a paragraph whose lines all start with "- " is a
list. Drafts: `docs/lessons/<unit>.md` from `docs/lesson-template.md`, turned into the lesson
file by `python -m sqlstepper.lesson_md <unit>` (labels in English or Vietnamese); a check
keeps each draft and its lesson file the same. Learn may be split into sections (`heading` blocks); with two or more, a
sticky contents rail beside the text lists them and lights the one being read, folding to a
Contents button while the Stepper is open. Beside Learn the Stepper opens only when asked
(Show Stepper, or running an example) and starts closed on every lesson; nothing is
remembered (changed 2026-11-04, was shown unless hidden).
Drafts may also be plain Markdown, the author's own format (2026-11-04): the unit is the
file name; `##` titles are sections until `## Quiz` / `## Thực hành`; `![alt](images/<unit>/
<name>.svg)` with an italic caption is a figure drawn beside the drafts; `>` lines are an
aside (`note` block); a Markdown table is a `table` block; short lines after a colon are kept
as written (`plain`); `*italic*` is set inline. A quiz may write "- A." options and one
"**Đáp án: X.**" explanation; an exercise may write its task, "**Lời giải**" with the query
(tables read from it), a "**Kết quả:**" table that the tests check against DuckDB and do not
keep, and what the result shows (`explain`, shown once solved). The section being read is
the last at the end of the scroll. A number written with a leading zero (`0241000001`) is
read as text.
Spec 042: the platform is called Stepwise (the tool stays SQL Query Stepper) and has one
dark look, Quarry (`learn/tokens.css`, no theme switch): ink-navy lifts, glacier for actions
and "you are here", lime for done, one colour per level (`--level-<course>`), coral and green
for SQL and status; Newsreader, Geist and Geist Mono, self-hosted. Home is a welcome before any
lesson opens, then a card for the course being learnt (name, step-weighted progress,
Continue learning to the course page), then a catalog (`learn/catalog.ts`): subject and level pills, a card per
SQL course, Python and Spark planned and dimmed (no lessons). Lessons keep the text left and the Stepper right; beside Learn the Stepper can be
opened on request (spec 044), and running an example opens it.

Spec 043: `POST /api/session {name, password}` → `{name}` and the session cookie (401
"Wrong name or password" otherwise); `GET /api/session` → `{name}` or 401; `DELETE
/api/session` signs out. A readable `stepwise_user` cookie names the learner so the page opens
at once; it opens nothing. Without a session only Intermediate and Advanced units show the sign-in screen; their outlines show a lock on each lesson (changed
2026-11-04). Home's glow and its switch (`sqlstepper.glow`) live on Home only. Home's My Activity: the initial, the name, the daily streak (days in a row with a
finished step, ending today or yesterday; the day of each finished step in
`sqlstepper.days`) and XP (10 a lesson step, 30 a chapter quiz or practice; skips earn none).

Run: one command (`make dev`) starts the backend, which also serves the built frontend.

## 6. Non-functional requirements
- **Correctness:** for every query in the test corpus, the last step's rows equal
  DuckDB's result for the original query (as a multiset; ordered when ORDER BY is used).
- **Performance:** a query on tables of ≤ 500 rows returns its StepTree in < 1 s.
- **Security:** bind to 127.0.0.1 only. The Stepper's API is open; sign-in (spec 043) is an HTTP-only, same-site cookie for the browser session,
  opened by the one local account (`STEPWISE_USER` / `STEPWISE_PASSWORD`, admin / admin when
  unset) and kept in the server's memory, so a restart signs out. Only a single query is accepted whose parts are all
  SELECTs (one SELECT, or UNION / INTERSECT / EXCEPT of SELECTs; checked on the sqlglot AST). User SQL runs on a DuckDB connection with `enable_external_access = false`,
  so `read_csv('/etc/passwd')`, `ATTACH`, `COPY`, `INSTALL`/`LOAD` fail. Uploaded CSVs are
  parsed before they reach that connection. No network calls besides localhost.
- **Persistence:** none in v1; tables live for the server's lifetime.
- **Errors:** unsupported syntax gives a clear message naming the feature, never a
  silent wrong step.

## 7. Definition of Done
- [ ] `make check` passes
- [ ] Every acceptance criterion has a test
- [ ] Docs and this spec updated
- [ ] No secrets in the diff
- [ ] New SQL features: at least one corpus query compared against DuckDB

## 8. Decision log
<!-- One line per decision, link to docs/decisions/NNNN-*.md. Status: Proposed | Final | Superseded -->
- [0001](decisions/0001-steps-computed-by-duckdb.md) Steps are computed by DuckDB via query decomposition (sqlglot) — Final
- [0002](decisions/0002-python-backend-react-frontend.md) Python (FastAPI) backend + React/Vite/TS frontend — Final


## Spec 050: Không gian học SQL (2026-11-09)
Mô tả giao diện trong yêu cầu của tác giả thay mockup HTML không tìm thấy. Trên bài học
có nội dung và chạy SELECT, schema khóa học ở trái (bảng/cột/kiểu từ course-data.json,
thu gọn bằng details); bài học/đề bài/gợi ý thật ở trên editor, pipeline chip và bảng
ở dưới. Giữ output-first của 049, bài legacy vẫn báo đang viết lại. Gợi ý hiện có mở
ngay sau đề bài; không tự tạo thêm tầng gợi ý.
Huy hiệu thứ tự bật mặc định trong bài học, đánh số theo steps thực tế; highlight chỉ
định vị SQL, xóa khi sửa câu lệnh. Màu dòng từ row_status, nhóm từ detail.members:
giữ xanh, loại đỏ gạch nhẹ, nhóm tím có nhãn/dải chung; không giả lập trạng thái nhóm.
Trước/Phát hoặc Tạm dừng/Sau, bộ đếm Bước k/n, phím mũi tên và Space dùng playback
hiện có. Tốc độ Nhanh là 1,2 giây (cả Sandbox); Vừa/Chậm và lựa chọn đã lưu được giữ.
Màn hình học dùng nền trung tính, một màu nhấn và ba màu trạng thái; focus bàn phím rõ,
pipeline giữ nhãn ở mobile, chuyển động tối đa 200ms, không chuyển động khi hệ thống
yêu cầu giảm chuyển động. Không đổi backend, contract Step, dependency hay dịch vụ mạng.

## Spec 063: Premium và gift code (2026-11-26)
Nội dung chia Free / Premium theo `content/access.yaml`: Free là SQL Basic, Sandbox, minh
hoạ từng bước và các bài interview còn lại; Premium là SQL Intermediate/Advanced, khoá
Python, data modeling, Python interviews, gợi ý code ở trang Interviews, và bài interview
Hard hoặc Medium thuộc dạng phổ biến (87/192 ngày 2026-11-26; bài chép từ DataLemur không
bao giờ Premium). Server kiểm tra quyền: API trả 402 `{needs: "premium"}`; thư viện chỉ
liệt kê tên bài bị khoá. Nội dung Premium không có trong bản build: plugin bỏ phần đọc, đề
bài tập và quiz của bài Premium (chỉ giữ mã), bài cũ Intermediate/Advanced và bài modeling
lấy qua `/api/premium/{lesson,legacy,modeling}/…` với `Cache-Control: private, no-store`;
`npm run build` dừng nếu `python -m sqlstepper.access --check-dist` thấy câu nào của bài
Premium trong `dist/`. Thời hạn Premium, gift code (chỉ lưu bản băm, 1 hoặc 3 tháng lịch,
cộng dồn từ ngày muộn hơn giữa hôm nay và ngày hết hạn, 10 lần sai/giờ thì khoá 1 giờ) và
lịch sử nhập code nằm trong database tài khoản; chủ site quản lý bằng
`python -m sqlstepper.premium`. Tài khoản dùng chung và `CHALKLINE_OWNER_EMAILS` luôn có
Premium; `CHALKLINE_PREMIUM=off` tắt mọi kiểm tra. Trang `#/pricing` hiện giá và ưu đãi
390.000đ/12 tháng cho 100 người đầu; thanh toán ở spec 064.
