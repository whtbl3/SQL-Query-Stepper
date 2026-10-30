# Tasks 004: GROUP BY and HAVING steps

<!-- Small, independently testable. Test first. Tick as you go. -->
- [x] T1 `parse_grouping`: keys (column, expression, position, alias, ALL), aggregates
      (SELECT + HAVING, FILTER), grouped detection, ROLLUP/CUBE/SETS rejected.
- [x] T2 GROUP BY step: one row per group, order, members, notes, empty input ×2.
- [x] T3 Calculations for COUNT/SUM/AVG/MIN/MAX, DISTINCT, FILTER, NULLs, truncation.
- [x] T4 HAVING step (generalised WHERE) + grouped final SELECT.
- [x] T5 Correctness corpus 022–031 vs DuckDB.
- [x] T6 API: shapes + GROUP BY error hint.
- [ ] T7 Frontend logic tests (stepView for HAVING) → implement.
- [ ] T8 Frontend UI: calculations under values, expandable members, notes; browser check.
- [ ] T9 `make check`, docs, spec Implemented, merge to main.

