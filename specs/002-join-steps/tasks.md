# Tasks 002: JOIN steps

<!-- Small, independently testable. Test first. Tick as you go. -->
- [x] T1 Join parsing: tests for each join form → `parse_joins` (+ unsupported forms).
- [x] T2 Steps: tests for step count/order, qualified headers, rid columns, statuses,
      sources → steps.py + strip_rid change.
- [x] T3 Reasons + unmatched: tests (NULL key, no partner, repeats, generic, cross) →
      `explain_join`.
- [x] T4 Correctness corpus 004–011 vs DuckDB (+ payments fixture).
- [x] T5 API: join query returns new fields; old single-table response still valid.
- [x] T6 Frontend logic tests (`clause.ts`) → implement.
- [x] T7 Frontend UI: why/from columns, alias prefix, UnmatchedList, legend; browser check by user.
- [x] T8 `make check`, docs, spec status Implemented; commit per task.

