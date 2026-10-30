# Tasks 008: CTE steps (WITH)

<!-- Small, independently testable. Test first. Tick as you go. -->
- [x] T1 Materialise CTEs + rewrite references + cleanup (no `__cte_` left, list_tables clean).
- [x] T2 CTE steps: table, nested steps, column list, reads, unused, hiding note, FROM/JOIN
      notes, display-name rewrite, RECURSIVE / UNION body unsupported.
- [x] T3 Correctness corpus 052–057 and API test.
- [x] T4 Frontend: `StepBody` extraction (no behaviour change), `CteView` with nested pipeline.
- [x] T5 `make check`, docs, spec Implemented, merge; browser check by user.


## Rework after user review (2026-10-30, plan: CTE steps in the main pipeline)
- [x] R1 Backend: flat steps with `scope`, `cte_result` on a CTE's last step, `cte_source`
      on FROM / JOIN steps reading a CTE; no `cte` step kind.
- [x] R2 Frontend: pipeline grouped by CTE with "reads x (step k)" links; CTE banners and
      legend on the reading and the result steps; nested CteView removed.
- [x] R3 Docs, `make check`, merge; browser check by user.
