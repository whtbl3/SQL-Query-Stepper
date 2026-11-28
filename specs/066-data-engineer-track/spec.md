# 066: The Data Engineer track

_Status: phases 1–2 live 2026-11-28 (65 questions, 35 streaming problems); phases 3–5 to do. Asked by the owner: a Data Engineer path with batch and
streaming exercises, Spark code, data modeling and multiple-choice questions, for Junior,
Middle and Senior. Decided: its own area in Practice; every item in Vietnamese and English._

## Source

`.local/imports/crawl/de_track_ideas.jsonl` (local only): 200 ideas the owner collected with
the prompt in `.local/imports/crawl/de-track-crawl-prompt.md`. Ideas only: every item is
rewritten in Chalkline's words, with its own names and data. The source URL is never shown.

| Kind | Ideas | Built as | Phase |
|---|---|---|---|
| mcq | 45 | a question, 4 options, one or more right | 1 |
| matching | 10 | pair each left item with one right item | 1 |
| ordering | 10 | put the steps in order | 1 |
| streaming | 35 | a Python function fed micro-batches in order, graded per batch | 2 |
| spark_batch | 50 | a PySpark function over small tables (sqlframe), graded like interviews | 3 |
| modeling | 30 | modeling exercises (spec 052 pipeline) | 4 |
| debug, design | 20 | the learner writes an answer, then checks it against a checklist | 5 |

## Phase 1 (questions)

- `#/practice/data-engineer`: the track. A hero, then Junior / Middle / Senior; each level
  lists its items by topic. An item opens in place.
- The browser gets the question only. `POST /api/de-track/{id}/check` grades on the server
  and says right or not (for matching and ordering, how many are in place). Right: the
  explanation, XP (Junior 10, Middle 20, Senior 30) and 1 chalk, once.
- The answer and explanation without solving: 2 chalk (`de-<slug>`, what `solution`);
  solving opens it for free.
- Matching and ordering are shuffled by the build (seeded by the item id), never in the
  answer's order: the crawl gave every matching item the same answer pattern.

## Phase 2 (streaming)

- `scripts/de_track_streams.py`: each problem's reference function (its `def` line is the
  starter, which returns `[]`), its cases (first three shown) and the output the crawl's
  example must give. The build runs every case through `python_driver.program`, as the server
  does, fails on a wrong first case, a duplicate output or a slow reference, and stores the
  cases with the answers.
- `POST /api/de-track/{id}/run` (shown cases) and `/grade` (every case, stops at the first
  miss), in the shared Python sandbox queue. First pass: Junior 20 XP / 2 chalk, Middle 30 / 3,
  Senior 50 / 5. The answer costs 5 chalk; hidden-case data 3. Ids start with `de-stream-`.
- The page reuses the Python interview workspace (`StreamProblem.tsx`, lazy-loaded).

## Files

- `scripts/de_track_questions.py`: the questions, each in English and Vietnamese.
- `scripts/build_de_track.py` → `datasets/de_track/catalog.json` (what the browser may
  see) and `private/grading/de-track/answers.json` (answers and explanations).
- `backend/sqlstepper/de_track.py`, `de_track_api.py`; `frontend/src/learn/detrack/`.
