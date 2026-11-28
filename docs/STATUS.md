# Where Chalkline stands

Read this first. Keep it current: when a piece of work lands or a plan changes, rewrite the
part it touches (date it). Specs (`specs/NNN-*`) hold the detail; this page says where we are.

_Last updated: 2026-11-28 (dashboard and chalk, spec 065; Premium off)._

## Live
- Site: https://chalklinedata.vercel.app (Vercel serves the static build, `/api/*` goes to the
  Oracle VM `chalkline`, ap-tokyo-1, 2 OCPU / 12 GB, 1 uvicorn worker).
- Deploy: `deploy/push.sh chalkline` from `app/` (builds, rsyncs, runs `interviews-init`,
  `backup.sh`, `df-sandbox.sh`, restarts, copies the accounts DB to `~/chalkline-backups`,
  updates Vercel). Last deploy: 2026-11-28, Premium OFF (owner: everything free for now).
- Server `.env` (never in git): Google sign-in, `CHALKLINE_PREMIUM=off` (2026-11-28: all free;
  set `on` and restart to bring the gate back),
  `CHALKLINE_OWNER_EMAILS` (the owner's two Google emails; always Premium).

## Done recently
- **Data Engineer track, phase 1 (spec 066, live 2026-11-28)**: `#/practice/data-engineer`,
  Junior / Middle / Senior; 65 questions (45 multiple choice, 10 matching, 10 ordering) in
  Vietnamese and English, from the owner's crawl (`.local/imports/crawl/de_track_ideas.jsonl`,
  200 ideas). Source `scripts/de_track_questions.py` → `python3 -I scripts/build_de_track.py`
  → `datasets/de_track/catalog.json` (no answers) + `private/grading/de-track/answers.json`.
  Checked on the server; a first right answer earns XP and 1 chalk; the answer costs 2 chalk.
  Phase 2 (live 2026-11-28): 35 streaming problems (`scripts/de_track_streams.py`): a Python
  function gets the micro-batches in order and returns the output table after each; the build
  runs each reference through the server's driver, checks it against the crawl's example,
  and keeps 3 shown + hidden cases. Graded in the Python sandbox (`/api/de-track/<id>/run`,
  `/grade`); first pass 2/3/5 chalk by level; answer 5 chalk. Build with `python3.12 -I`.
  Next phases (spec 066): Spark batch (50), modeling (30), debug/design (20).
- **Dashboard and chalk (spec 065, live 2026-11-28)**: Home shows streak/XP-level/chalk/solved
  tiles, a year-of-days heatmap and the chalk panel. Chalk is earned on the server (first
  correct interview submit 2/3/5, lesson exercise 1, 5 to start) and opens an interview's
  hidden tests (3) or answer (5); solving opens both. Interview answers are no longer free to
  everyone: sign in and spend chalk, or solve. Tables `reward_events`, `reward_unlocks`.
  Signed in, the bar shows an avatar menu; `#/profile` holds the Skills chart (six areas
  0–99 and an Overall, like a player's attributes: SQL, Python, pandas, PySpark, Data
  modeling, Consistency), the tiles, the year of days and chalk. Modeling answers cost chalk
  too: after changing a modeling exercise run `npx vite-node scripts/modeling-fair.ts` in
  `frontend/` (then Biome format). VI | EN now sits in the top bar for the whole site; level
  tags share one colour scheme (Easy mint, Medium lavender, Hard orange).
- **Interview problems (233)**: every problem has a structured brief (task, each returned
  column, rules) in `datasets/interview_cases/briefs.json`; check with
  `python3 scripts/check_interview_briefs.py`.
- **Any engine** (`backend/sqlstepper/interview_engines.py`): the menu offers PostgreSQL,
  SQLite, pandas and PySpark (sqlframe over DuckDB, no Java); DuckDB is internal (expected
  rows of the 16 committed problems, query steps). Expected rows are computed once by each
  reference answer (`manage.sh interviews-init` → `.local/interview-pg/expected.json`) and
  apply only while their fingerprint matches. pandas/PySpark answers are LeetCode-shaped:
  `def <problem_name>(<tables>) -> DataFrame`, run in the bwrap sandbox (`df_harness.py`).
- **Premium (spec 063, live 2026-11-27)**: `content/access.yaml` says what is Premium;
  the server answers 402; Premium text is out of the build (`npm run build` fails if any is
  in `dist/`); gift codes (`python -m sqlstepper.premium …`), `#/pricing`, the gate with
  Redeem. Payment is not built yet.
- **Python interviews are functions (2026-11-27, LeetCode-shaped)**: the 35 `pyi-*`
  problems show a typed `def` to fill and three examples; Run (`/api/python-interviews/run`)
  checks the shown cases, Submit (`/grade`) every case, both on the server. The source
  programs in `scripts/python_interviews_source.py` still read stdin and print; the build
  splits each into the function and a hidden driver (`backend/sqlstepper/python_driver.py`)
  and records each case's arguments and result (`private/.../calls.json`). Rebuild with
  `python3.12 -I scripts/build_python_interviews.py`. The Python course keeps stdin.
- Reset sits in the editor's top bar in every workspace (SQL, Python course, interviews).
- **Run vs Submit (2026-11-27, as LeetCode/HackerRank)**: Run checks the example case only
  (server returns `sample_passed`); Submit runs every case. Both show the same case view
  (Case tabs, a one-line reason, your output beside expected, input folded). Hidden tests
  send only `{name, passed, error}` (SQL) / `{case, shown, passed, error}` (Python): their
  data never reaches the browser; the name ("empty table") is the hint (owner agreed).
  The brief's Expected output table never shows run marks.
- **pandas/PySpark suggestions** (`dfCompletions.ts`): signature popup, keyword arguments,
  argument values (`how='left'`), and what a dot is on (variables, groupBy, Series, F, Window).
- **Backups**: Litestream replicates `~/chalkline/.local/accounts.sqlite3` to the private
  Oracle bucket `chalkline-backups` (30 days; `deploy/backup.sh restore` checks a restore);
  each push also copies a snapshot to `~/chalkline-backups` on the owner's machine.

- **Original problems from the owner's idea crawl (2026-11-27, live)**: the JSONL of 140 ideas
  (`.local/imports/crawl/`, local only) became 41 SQL, 43 Python and 23 modeling problems, all
  written for Chalkline; 33 ideas were dropped as near-duplicates of the library. Totals: SQL
  233, Python 78, modeling 66.
  - SQL: `scripts/sql_originals_source.py` → `scripts/build_sql_originals.py` →
    `datasets/interview_cases/originals.json` (committed, always loaded, ids `cl-*`) and their
    briefs. The build runs each answer on PostgreSQL (expected rows) and DuckDB/SQLite (must
    agree; 7 answers use PostgreSQL-only INTERVAL/EPOCH and are noted, not failed).
  - Python: `scripts/python_originals_source.py` (reference function, optional brute-force
    `check`, JSON argument cases; a hidden driver is generated), loaded by
    `python_interviews_source.py`; a problem may state its `signature`.
  - Modeling: `scripts/modeling_originals_source.py` (vi/en pairs) →
    `scripts/build_modeling_originals.py` → `frontend/src/learn/modeling/*.json` + cards; the
    vitest grade suite proves each reference passes its own rules.

## Next (in this order)
0. (Done 2026-11-27) More problems from the idea crawl; to add more, extend the three source
   files above and re-run their builds (then `interviews-init` for SQL).
1. Rewrite the 54 problems copied from DataLemur (`dl-*`, `.local/interview-sources/cases.json`)
   as original problems: own wording, tables and data, same patterns. They are never Premium
   until then. Re-run `interviews-init` and the brief check after.
2. Spec 064: payment. VietQR with automatic confirmation (payOS if the owner has a business
   registration, else SePay), orders table, webhook with signature and idempotency, the
   early-supporter offer (390,000đ / 12 months, first 100; the API's `offer.left`).
3. Everything up to `31923fa` is pushed (branch `feat/hosting-oracle`, 2026-11-27).

## Open questions and loose ends
- Done 2026-11-27: the 43 updated modeling files were kept and committed (owner: "Modeling giữ").
- Advanced SQL is still legacy JSON and mostly "being rewritten".

## Gotchas
- Local Postgres needs `CHALKLINE_PG_BIN=/usr/lib/postgresql/16/bin` for `manage.sh`.
- No bubblewrap locally: run the dev server with `CHALKLINE_PYTHON_SANDBOX=rlimit` to try
  pandas/PySpark; the server uses bwrap.
- A new Oracle Customer Secret Key is rejected (403) for ~5 minutes while it propagates;
  Litestream 0.5's restore needs `AWS_REGION` (backup.sh sets it).
- The session cookie is `stepwise_session`. Tests that grade Premium content sign in as the
  shared account (`auth.open_session("admin")`), which always has Premium.
- After changing interview case files or `content/access.yaml`, rebuild: the build split and
  the expected rows both depend on them.
