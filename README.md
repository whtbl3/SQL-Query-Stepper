# SQL Query Stepper

Watch a SELECT run, one clause at a time. Paste a few small tables, write a query, and
step through it in the order the database really evaluates it — FROM, JOIN, WHERE,
GROUP BY, HAVING, window functions, SELECT, DISTINCT, ORDER BY, LIMIT — seeing the
table after every step and, for every row, why it was kept, removed, matched or grouped.

Every intermediate table is computed by [DuckDB](https://duckdb.org), so what you see is
what the engine does, not an imitation of it.

![Playing a GROUP BY + HAVING query step by step](docs/media/playing.gif)

## What it shows

**Every row's reason.** WHERE, HAVING and QUALIFY list every row with the TRUE / FALSE /
NULL value of each condition and why; removed rows fade out instead of vanishing.

![WHERE step with a reason per row](docs/media/where.png)

**Joins, pair by pair.** The two inputs side by side; point at a row to light up the rows
it was paired with. Rows without a match are listed, LEFT / RIGHT / FULL padding is marked.

![JOIN step](docs/media/join.png)

**Groups you can open.** GROUP BY shows each group with the rows that make it up and how
every aggregate was computed (`SUM = 120 + 80 = 200`).

![GROUP BY step](docs/media/group-by.png)

**Window functions.** Partitions, order and, for the row you pick, its frame and the
calculation that produced its value; ties under the default frame are marked.

![Window function step](docs/media/window.png)

**Correlated subqueries, row by row.** The subquery runs once per outer row: see its
answer for every row, and its own steps for the row you choose (or play them all).

![Correlated subquery](docs/media/correlated.png)

**Set operations.** UNION, INTERSECT and EXCEPT (with or without ALL) as a combine step:
both sides' rows, which ones survive, and why (duplicates, copies counted, NULLs equal).

![UNION step](docs/media/union.png)

**Recursive CTEs, round by round.** The starting part, then each round of the recursion
growing the table, the input of the next round marked, until a round adds nothing.

![Recursive CTE iterations](docs/media/recursive.png)

And around it:

- **The SQL each step runs is highlighted** in the editor; click a part of the query to
  jump to its step.
- **Play it like a recording**: play / pause, step back and forward, three speeds, a
  progress bar to scrub.
- **CTEs and subqueries** appear as groups in one pipeline, with links to the step that
  holds a CTE's rows.
- **The tables panel** puts the tables your query reads first.
- **Sample tables and example queries** are one click away (Examples).

## Quick start

You need [git](https://git-scm.com), [uv](https://docs.astral.sh/uv/getting-started/installation/)
(it fetches Python 3.12 by itself if you do not have it) and
[Node.js](https://nodejs.org) 20 or newer, with `npm`.

```bash
git clone https://github.com/whtbl3/SQL-Query-Stepper.git
cd SQL-Query-Stepper
make install     # backend (uv sync) and frontend (npm ci) dependencies
make start       # frontend + backend; open http://127.0.0.1:5173
```

Run `make start` from `app/`; press Ctrl+C to stop both servers. Draft lesson preview
and draft Quiz grading are enabled for this local development command. If port 5173 or
8000 is already in use, the command reports the port and leaves the existing process alone.

Without `make` (e.g. on Windows without WSL), run the same steps by hand:

```bash
cd backend && uv sync && cd ..
cd frontend && npm ci && npm run build && cd ..
cd backend && uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000, click **Load sample tables** and pick an example, or add your
own tables (paste Markdown tables or upload CSV files) and write a query.
<kbd>Ctrl</kbd> <kbd>Enter</kbd> runs it; <kbd>←</kbd> <kbd>→</kbd> move between steps,
<kbd>Space</kbd> plays. Tables live in the server's memory (and are re-sent by your
browser after a restart); nothing is written to disk.

## What SQL works

One SELECT (or UNION / INTERSECT / EXCEPT of SELECTs), in DuckDB's dialect:

- `WITH` (several CTEs, `WITH RECURSIVE`), subqueries in FROM, WHERE, HAVING and SELECT
  (correlated ones too), `VALUES` lists
- INNER, LEFT, RIGHT, FULL, CROSS and comma joins, `ON` or `USING`
- WHERE, GROUP BY (with `ALL`, positions, aliases), HAVING
- window functions (ranking, offsets, aggregates over frames), named windows, QUALIFY
- SELECT, DISTINCT, DISTINCT ON, ORDER BY, LIMIT / OFFSET

Not yet: ROLLUP / CUBE / GROUPING SETS, NATURAL / ASOF / SEMI / ANTI joins, LATERAL,
table functions, GROUPS frames, window steps over GROUP BY results (their values are
right, computed in the SELECT step). Unsupported syntax is named in a clear message.

The tool is made for small tables (up to ~500 rows): every step is a table you read.

## Safety

Queries are untrusted input. Only a single SELECT query is accepted (checked on the parsed
syntax tree), and it runs on a DuckDB connection with external access turned off, so it
cannot read files, attach databases or reach the network. The server listens on
127.0.0.1 only and keeps tables in memory.

## How it works

- **Backend** (Python, FastAPI): [sqlglot](https://github.com/tobymao/sqlglot) parses the
  query and splits it into logical steps; for each step a query is built and run by
  DuckDB, which returns the step's table plus hidden bookkeeping columns (row ids,
  condition results, group members, frames). Python only formats and explains them.
- **Frontend** (React, TypeScript, CodeMirror): the pipeline, the step views, the player
  and the editor.
- A correctness corpus checks that the last step of every query equals DuckDB's own
  result.

## The purpose in plain words (optional)

Under the editor, the Meaning panel says what the query does. With an API key for
Google's Gemini API (free tier), a model also says the query's purpose in one natural
sentence, in English or Vietnamese, checked against the query's conditions:

```bash
cp .env.example .env    # then put your key after GEMINI_API_KEY=
make dev
```

Get a key at https://aistudio.google.com/apikey. Only the SQL is sent, never the tables'
rows; on the free tier Google may use it to improve its products. Without a key the app
works the same, with the rules' wording only.

## Development

```bash
make check   # lint + tests (backend pytest, frontend vitest)
make e2e     # browser layout tests (Playwright; once: cd frontend && npx playwright install chromium)
make media   # re-take the screenshots and the GIF in docs/media
make format
```

Design documents live in `docs/` (intent, project spec, roadmap, decisions) and each
feature's spec, plan and tasks in `specs/`.

## File-Based Content System v1

Pilot SQL content, Content Contract v1, authoring instructions and validation commands: [content/README.md](content/README.md).
