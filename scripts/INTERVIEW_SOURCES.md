# Interview sources and local HTML crawler

From the `app` directory:

```bash
uv run scripts/crawl_interview_sources.py --source datalemur
# Or, using this project's installed development environment:
backend/.venv/bin/python scripts/crawl_interview_sources.py --source datalemur
```

Requires Python 3.12+ and httpx. The inline script dependency declaration lets `uv run`
install httpx in an isolated environment. It requests the HTML at
`https://datalemur.com/questions`, extracts and deduplicates `/questions/<slug>` links
and catalogue metadata, then requests each detail page's HTML. It does not use a JSON
API, `/_next/data`, browser automation, cookies, or credentials.

Both pages embed their data in the HTML document itself (the inline `__NEXT_DATA__`
script). The crawler reads that first, because the rendered DOM drops inline code such as
table names; it falls back to the DOM parser when the script is missing. From the embedded
data it also keeps the public solution explanation (`solution_markdown`), reference query
(`solution_query`) and hints (`hints`); the DOM fallback keeps the question statement only.
The site's closing boilerplate paragraphs are removed. Each structured table carries
the table `name` taken from its heading. The DOM fallback stops before Solution,
Discussion, or Submissions.
Premium entries retain catalogue metadata; protected content is not requested. An
access challenge or a missing question body produces an error rather than a successful
empty record. Layout changes may require updating the HTML parser.

Output defaults to `.local/interview-sources/datalemur.json` (git ignored). Each record
contains `slug`, `url`, `title`, `company`, `category`, `difficulty`, `access`, and `status`.
Downloaded records also contain `question_markdown`, `tables`, `code_blocks`,
`page_heading`, `fetched_at`, `html_sha256`, and, from embedded data, `served_tables`,
`runtimes`, `source_updated_at`, `starter_query`, `solution_markdown`, `solution_query` and
`hints`. No translation or publication happens automatically.

Publication (2026-11-13, the owner's decision): the cases built from these records
(`cases.json`) are uploaded by `deploy/push.sh` and shown on the hosted site, each with
"Source: DataLemur" linking to the original question. The raw crawl stays local.

```bash
# Short local check; an unfinished crawl exits with status 2.
uv run scripts/crawl_interview_sources.py --source datalemur --limit 3
# Run again without --limit to resume. Completed details are reused.
uv run scripts/crawl_interview_sources.py --source datalemur
# Explicitly refetch all records:
uv run scripts/crawl_interview_sources.py --source datalemur --refresh
```

The script saves atomically after each index/detail page, respects robots.txt, waits
1.5 seconds between requests, and retries 429/transient failures using Retry-After or
backoff. Set `--delay`, `--retries`, or `--output-dir` as needed. Index pagination follows
HTML Next links. All links and redirects stay on the source host. The manifest includes
counts and errors; `complete: true` means all discovered entries were processed, including
explicit metadata-only/locked entries. It does not assert that premium bodies or
JavaScript-only undiscoverable links were retrieved. Exit 0 means complete; 2 means partial.
Successful details are reused on resume; use `--refresh` after a source content change.

`--source leetdata` and `--source both` support HTML discovery at
`https://leetdata.ai/problems`. If that page supplies only a JavaScript shell, the crawl
records the discovery failure. The SQL catalogue/API request must be verified before
adding a JSON adapter; the existing Modeling endpoints are a separate source.

A full live DataLemur crawl was verified on 2026-11-12: 106 entries listed and downloaded
(54 SQL, 39 Python, 7 Statistics, 5 Machine Learning, 1 Probability), no errors. LeetData
has not been verified live. Tests use synthetic HTML and httpx MockTransport to verify discovery,
parsing, checkpoint/resume, failures, robots rules, redirects, and retries:

```bash
backend/.venv/bin/pytest -q scripts/test_crawl_interview_sources.py
```

The public Interviews library is independently authored in VI/EN, with original synthetic
datasets and explanations. Source links identify related patterns and source company tags;
they are not hiring-frequency measurements. Downloaded source text stays separate from the
public catalogue. Before any future import/publication, review licensing and attribution.

## Local study copies (this machine only)

For personal study, the DataLemur SQL questions can be shown on `/#/practice/interviews`
next to the 16 original cases, with their own hints and solution explanations:

```bash
backend/.venv/bin/python scripts/crawl_interview_sources.py --source datalemur --refresh --include-solutions
backend/.venv/bin/python scripts/build_local_interview_sources.py
```

`--include-solutions` also keeps the solution text, reference query, and hints (off by
default). The build script writes `.local/interview-sources/cases.json`: example input
tables become typed DuckDB tables, and the expected output is whatever the source's own
answer returns on those rows, so "Check sample" is consistent with the example data. A
case whose answer cannot run in DuckDB, or returns no rows on the example data, stays
runnable but is not graded. The script prints those cases.

The API merges that file into `/api/interviews` when it exists; cases carry
`source: "datalemur"` and `dl-<slug>` ids. For these cases only, queries are read as
PostgreSQL first and the public function allowlist is not applied. Both files are git
ignored and must stay that way: this is third-party text for private study, not content to
commit, deploy, or share. Set `CHALKLINE_LOCAL_INTERVIEWS=0` to hide the local cases
(backend tests and browser tests always do). Questions are shown in their original English.

Rebuild and verify the 16 original cases:

```bash
backend/.venv/bin/python scripts/build_interview_cases.py
cd backend
.venv/bin/pytest -q tests/test_interview_api.py
```
