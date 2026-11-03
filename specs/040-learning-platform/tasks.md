# Tasks 040: Learning platform around the Stepper

<!-- Small, independently testable. Test first. Tick as you go. -->
- [x] T1: plan.md / tasks.md; intent, project-spec (screens, /api/check), roadmap #40
- [x] T2: test_check.py (correct, columns differ, missing, extra, ordered, empty, not a SELECT, DuckDB error) → check.py + `POST /api/check`
- [x] T3: router / curriculum / progress vitest tests → router.ts, curriculum.ts, progress.ts
- [ ] T4: Stepper props (embedded, request, onSqlChange, onRan), Shell routes, sandbox at `#/sandbox`; e2e `goto` URLs only; `make e2e` green
- [ ] T5: Wayfind scaffold scoped under `.learn`, self-hosted Chivo Mono, shell top bar
- [ ] T6: knowledge map + topic panel (topic states, course filter, continue)
- [ ] T7: lesson page (part strip, theory, quiz, practice + feedback), where-null.json, test_lessons.py
- [ ] T8: learn.spec.ts (map at `/`, continue, run example, wrong → feedback, correct → done, no content, Advanced)
- [ ] T9: Hallmark sweep, `make check`, `make e2e`; docs/roadmap Implemented
