# Tasks 049: A learning platform that shows where a query goes wrong

- [x] T1: e2e: an exercise run shows only its result; "Xem từng bước" opens the steps, which stay open in the unit; the Sandbox unchanged
- [x] T2: embedded Stepper output first + the flag in UnitPage, until T1 passes
- [x] T3: e2e: no old English string on Home, a lesson, an exercise, the Stepper
- [x] T4: translate frontend strings (Stepper, nav, Home)
- [x] T5: translate backend narratives and meaning; update the tests that quote them
- [x] T6: vitest: each error pattern on DuckDB's real message → its Vietnamese help; unmatched → none
- [x] T7: errorHelp + its place in the Stepper error box and the Practice note
- [ ] T8: pytest: check returns both results and the missing/extra marks
- [ ] T9: backend check + ResultCompare view in Practice
- [ ] T10: vitest: step pairing by clause and the first difference with its reason
- [ ] T11: WhereWrong view from a wrong answer; e2e on B06
- [ ] T12: pytest: hints built from a solution (clauses, frame)
- [ ] T13: hints in steps in Practice; e2e
- [ ] T14: pytest: the "Đoán bước" marker; e2e: guess then marks
- [ ] T15: guess layer in the step view; marker on two examples (B06, B08)
- [ ] T16: `make check` and `make e2e` green; screenshots to the author
- [ ] T17: update docs/project-spec.md and docs/roadmap.md; spec Status: Implemented
