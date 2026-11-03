# Spec 039: More examples, always on their own data
Status: Implemented · Intent: user request 2026-11-03 ("the examples lost their tables;
add examples with their tables, and recreate the samples so the examples run") · Author:
koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Acceptance criteria
- [x] Two more examples with their sample tables: "Above-average categories" (a HAVING
      against the average of a subquery, on `sales`) and "RFM segments" (CASE labels, a
      VALUES list, LEFT JOIN, a share of the total, on `customer_rfm`).
- [x] Picking an example loads every sample table that is missing or was changed (other
      columns or another number of rows) as the samples have it; the notice names the
      tables loaded again.
- [x] Each example's last step equals DuckDB's own result (as for the others).
