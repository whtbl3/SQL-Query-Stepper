# Plan 045: the new syllabus, fifty numbered units a course

Spec: [spec.md](spec.md) · Approved 2026-11-04, with the author's word to delete the Basic
content written before their drafts (all but basic-01).

## Files that change
- `docs/syllabus.md` (new): the author's outline as written; the source of the units.
- `frontend/src/learn/curriculum.ts`: units of three kinds (`lesson`, `quiz`, `practice`)
  numbered 1..50 per course from the new outline; sections hold `units` (and `lessons` for
  the map); reviews and `items` gone; `canBeDone` (an Advanced practice beyond SELECT has no
  step that can be done: passed over by `nextUnit`, left out of the counts); `Counts` by
  kind; `unitsLine`.
- `router.ts`: one unit route `#/lesson/<id>`; `#/review/…` opens Home.
- `CoursePage.tsx`, `UnitPage.tsx`, `Home.tsx`, `learn.css`: every unit in the outline with
  its kind; unit headings, "Next: chapter quiz"; counts of units; the map's own next lesson.
- `activity.ts`: XP 30 for a chapter quiz or practice step.
- `migrate.ts` (new), `progress.ts`: progress without `v: 2` moved once to the new numbers,
  the streak's days with it.
- Content: lessons basic-04…09 and the review basic-r2 deleted; `lesson.ts` loads lessons
  only, plus `FIXTURES` (`src/learn/fixtures.ts`, empty).
- Browser tests: `e2e/fixtures/lessons/*.json` (the old lessons as test lessons) and
  `e2e/fixtures/content.ts`, put in place of `fixtures.ts` by `vite.config.ts` in
  `--mode e2e`; `make e2e` builds in that mode. `test_lessons.py` runs their queries too.
- `lesson_md.py`: one lessons folder.
- Docs: `docs/lesson-template.md`, `docs/project-spec.md`, `docs/roadmap.md`, spec 040.

## Order of work
Outline and its tests → screens → progress move → content and fixtures → backend → e2e →
docs.

## Risks and rollback
- Old progress could land on the wrong unit: the move is a fixed table, tested; it runs once
  (`v: 2`). Rollback: revert the branch; progress written as `v: 2` reads as before (the old
  build ignores the extra field).
- Test lessons in the app: only the e2e build aliases them; checked by building both ways
  (the app's build holds no test lesson).
- Titles drift from the outline: a vitest compares every title with `docs/syllabus.md`.

## How each criterion is proven
- 50 units per course, titles as written: vitest (numbers, kinds, syllabus match); e2e
  outline test.
- Steps by kind: vitest; e2e chapter quiz and practice test.
- basic-01 as before, other units unwritten: e2e sections and figures tests; no-content test.
- Old progress: vitest (`migrate.test.ts`, `progress.test.ts`); e2e old addresses test.
- Advanced beyond SELECT: vitest (`runnable`, `canBeDone`); e2e not-available test.
- Knowledge map lessons only: e2e map test (next lesson, not the chapter quiz).
- Drafts by unit code: lesson template; the draft sync test.
