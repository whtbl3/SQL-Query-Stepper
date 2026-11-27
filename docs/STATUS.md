# Where Chalkline stands

Read this first. Keep it current: when a piece of work lands or a plan changes, rewrite the
part it touches (date it). Specs (`specs/NNN-*`) hold the detail; this page says where we are.

_Last updated: 2026-11-27._

## Live
- Site: https://chalklinedata.vercel.app (Vercel serves the static build, `/api/*` goes to the
  Oracle VM `chalkline`, ap-tokyo-1, 2 OCPU / 12 GB, 1 uvicorn worker).
- Deploy: `deploy/push.sh chalkline` from `app/` (builds, rsyncs, runs `interviews-init`,
  `backup.sh`, `df-sandbox.sh`, restarts, copies the accounts DB to `~/chalkline-backups`,
  updates Vercel). Last deploy: 2026-11-27, Premium on.
- Server `.env` (never in git): Google sign-in, `CHALKLINE_PREMIUM=on`,
  `CHALKLINE_OWNER_EMAILS` (the owner's two Google emails; always Premium).

## Done recently
- **Interview problems (192)**: every problem has a structured brief (task, each returned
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
- **Backups**: Litestream replicates `~/chalkline/.local/accounts.sqlite3` to the private
  Oracle bucket `chalkline-backups` (30 days; `deploy/backup.sh restore` checks a restore);
  each push also copies a snapshot to `~/chalkline-backups` on the owner's machine.

## Next (in this order)
1. Rewrite the 54 problems copied from DataLemur (`dl-*`, `.local/interview-sources/cases.json`)
   as original problems: own wording, tables and data, same patterns. They are never Premium
   until then. Re-run `interviews-init` and the brief check after.
2. Spec 064: payment. VietQR with automatic confirmation (payOS if the owner has a business
   registration, else SePay), orders table, webhook with signature and idempotency, the
   early-supporter offer (390,000đ / 12 months, first 100; the API's `offer.left`).
3. Not pushed to GitHub: commits since `20dea1b` are local until the owner says push.

## Open questions and loose ends
- 43 files in `frontend/src/learn/modeling/*.json` show changes nobody in the 2026-11-26/27
  sessions made (left out of commits); ask the owner before committing or reverting them.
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
