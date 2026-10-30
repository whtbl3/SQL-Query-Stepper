---
paths: ["backend/sqlstepper/**", "backend/tests/**"]
---

# Step engine rules
- Each step's table comes from a DuckDB query derived from the user's AST (ADR 0001). No row filtering, joining or aggregating in Python.
- Carry hidden `__rid` columns through every step; strip them only in the API response.
- New SQL feature → add a query to `backend/tests/corpus/` and assert the last step equals DuckDB's result for the original query.
- Unknown AST node → raise `UnsupportedFeature("<feature>")`, never fall back silently.
- Build derived SQL with sqlglot expressions, not string concatenation of user input.
