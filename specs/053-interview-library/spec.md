# 053 — SQL interview library

Replace the eight placeholder interview cards and note-only dialogs at
`/#/practice/interviews` with runnable SQL exercises. Preserve the frozen course Practice
interface (051) and existing Modeling exercise behavior (052).

The library ships 16 original exercises with Vietnamese/English prompts, hints,
step-by-step explanations, synthetic schemas/data, SQL solutions, and expected outputs.
Search works across titles, skills, and related source companies; filters support skill,
difficulty, and source company. Every exercise has a stable hash URL. Language selection,
SQL drafts, and sample-pass progress persist locally; switching language preserves SQL.

An exercise places its prompt, input data, expected output, hints, and optional solution
beside the editor and actual Results. Editor controls are English, including Run SQL,
Check sample, format icon, and DuckDB engine label. Results reuse bounded scroll,
pagination, and expansion from 051. Editor/results height is adjustable by pointer and
keyboard. Mobile stacks the panels without horizontal document overflow.

Public `/api/interviews` serves catalogue metadata and synthetic data without solutions.
`/{id}/solution` reveals original SQL and bilingual explanations on request.
`/{id}/run` executes one read-only DuckDB query in a fresh database containing only the
exercise's tables. Table/function allowlists, disabled external access/extensions,
two concurrent jobs, a two-second query deadline, 64 MB memory, no disk spill,
200 rows/64 columns/256 KiB output, and 32 KiB request bounds constrain the runner.
Check sample compares column names, typed values, duplicates, and required order against
the supplied data. Passing is explicitly sample success, not hidden-test certification.

DataLemur crawler uses httpx to fetch SSR list/detail HTML, never `/_next/data`.
It deduplicates canonical links, captures metadata and question Markdown/tables/code,
excludes solutions, checkpoints/resumes, retries politely, and records locked/error states.
Downloaded third-party text is local and excluded from Git and from any deployed UI. On the
machine that crawled it, an opt-in build (`scripts/build_local_interview_sources.py`) turns
the SQL questions into local study cases that the API merges into the library; nothing of it
is committed, and `CHALKLINE_LOCAL_INTERVIEWS=0` hides it. LeetData HTML
discovery may fail on a JavaScript shell; no unverified API endpoint is fabricated.

Source links are pattern references. Company labels are not claims of hiring frequency.
