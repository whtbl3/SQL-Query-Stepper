# Plan 049: A learning platform that shows where a query goes wrong
From: spec.md (Approved 2026-11-05) · Approved by:

## Files that change
- **Output first:** `frontend/src/App.tsx` (embedded Stepper: a `stepsOpen` flag; closed, it
  shows the last step's table under "Kết quả" and a "Xem từng bước" button; open, today's
  pipeline, player and meaning), `frontend/src/learn/UnitPage.tsx` (keeps the flag per unit:
  once opened it stays open until the unit changes), `learn.css`.
- **Vietnamese UI:** `App.tsx`, `Pipeline.tsx`, `PlayerBar.tsx`, `StepBody.tsx`,
  `DataTable.tsx`, `Meaning` (in `App.tsx`), `SqlEditor.tsx` labels, `learn/Home.tsx`,
  the top nav; the step narratives and the meaning lines come from the backend
  (`narrative.py`, `meaning.py`, `where.py` …): their sentences become Vietnamese, and the
  tests that quote them are updated to the new wording (the wording is what changes).
- **Errors in Vietnamese:** new `frontend/src/learn/errorHelp.ts` (DuckDB message patterns →
  Vietnamese explanation, what to check, the lesson that teaches it), used by the Stepper's
  error box and Practice's error note; DuckDB's own message stays below.
- **Side-by-side check:** `backend/sqlstepper/check.py` + `app.py` return both results
  (columns and rows, the course tables are small) with the missing and extra rows' indexes;
  `frontend/src/api.ts`, `learn/feedback.ts`, new `learn/ResultCompare.tsx` (two tables,
  rows marked thiếu / thừa), `Practice.tsx`.
- **Where it went wrong:** new `frontend/src/learn/WhereWrong.tsx`: runs the learner's query
  and the reference through the steps endpoint (each table from DuckDB, ADR 0001), pairs the
  steps by clause in logical order (a clause only one side has is shown alone and is the
  difference), compares each pair's rows as multisets of the shared columns, and names the
  first pair that differs. The reason is built from that difference: rows kept or dropped,
  and the columns that are NULL in them ("WHERE của bạn giữ dòng có `price` là NULL").
  Comparing two DuckDB tables is the only logic; no SQL is evaluated in TS.
- **Hints in steps:** `backend/sqlstepper/lesson_md.py` builds `hints` per exercise at
  authoring time with sqlglot: the author's own hint, then the clauses the solution uses,
  then its frame (clauses kept, expressions blanked as `___`); `lesson.ts` type,
  `Practice.tsx` (one "Gợi ý tiếp" at a time, the solution last).
- **Guess the step:** draft marker `**Đoán bước:** WHERE` under an example's SQL;
  `lesson_md.py` puts `guess: "where"` on the block; `LessonBlocks.tsx` runs it with the
  guess on; the Stepper's step view gets a guess layer (each input row: giữ / loại), then
  shows DuckDB's step with each guess marked right or wrong.
- Tests: `backend/tests/test_check.py`, `test_lessons.py`; vitest for `errorHelp`,
  `WhereWrong` pairing, `ResultCompare`, hints; e2e in `learn.spec.ts`.

## Order of work
1. Output first (embedded Stepper) and the flag kept per unit.
2. Vietnamese UI: frontend strings, then the backend narratives and meaning.
3. Errors in Vietnamese.
4. Side-by-side check (backend returns both results, then the view).
5. Where it went wrong.
6. Hints in steps.
7. Guess the step (converter marker, then the step layer), on two pilot examples (B06, B08).
Each step: tests first, `make check` and `make e2e` green, one commit, screenshots to the
author.

## Risks and rollback
- The backend narratives are quoted by many corpus tests; translating them is the widest
  change. Rollback: one commit per layer, so the Vietnamese wording can be reverted alone.
- Pairing steps of two different queries can mislead (e.g. a JOIN on one side). The pairing
  only claims "first step whose rows differ"; when the pairing is unsure (different FROM
  sources) it says so and shows both pipelines without a verdict.
- The Sandbox shares the Stepper: output first is only for the embedded Stepper, so the
  Sandbox is unchanged (e2e covers both).
- Error patterns are DuckDB's text and may change with an upgrade: unmatched errors show
  DuckDB's message alone, never a wrong explanation; the patterns are tested against real
  DuckDB errors.

## Proof
- Output first → e2e: an exercise run shows only "Kết quả"; "Xem từng bước" opens the
  pipeline; it stays open on the next exercise; the Sandbox still shows the steps.
- Side by side → pytest (check returns both tables and the marks) + e2e (two tables, a row
  marked thiếu).
- Where it went wrong → vitest on pairing and the reason (fixed step tables) + e2e on B06
  (`>=` instead of `>`: names WHERE and the row with salary 5000).
- Guess the step → pytest (marker parsed) + e2e (guess, then marks).
- Hints → pytest (frame of a solution) + e2e (three hints, then the solution).
- Errors → vitest on each pattern with DuckDB's real message + e2e (unknown column).
- Vietnamese throughout → e2e walks Home, a lesson, an exercise and the Stepper and finds no
  text from a list of the old English strings.
- ADR 0001 → no new SQL evaluation in TS (review); corpus tests still pass.
