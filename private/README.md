# Server-only content

Private grading definitions live here under version control. This directory is never a
frontend import root or public asset root. `grading/sql/chapter-01.json` contains the
Chapter 1 review answer keys. The backend resolves stable lesson and quiz IDs, checks
option IDs, then returns only status and explanation. Pilot definitions are illustrative
and are not loaded by this grader.
See `../content/README.md` for the v1 contract, build guards, tests and security boundary.

## Coding Practice grading (Bài 03–11)

- `grading/sql/exercise-reference-03-11.json`: reference SQL per exercise. The server runs it on
  the live seeded `sales_orders_v1` (seed fingerprint checked first) and compares columns, row
  count, values and, when `order_sensitive`, row order, with the learner's result.
- `POST /api/content/exercise/grade` returns only status and a message. `POST
  /api/content/exercise/expected` returns the Expected Output (columns, first rows, row count),
  never the reference SQL.
- Errors carry `kind`: `sql` (the learner's SQL), `unsupported` (valid SQL this runner does not
  allow) or `system` (parser, database, connection). A `system` fault is never graded "incorrect".
- Quiz keys: `grading/sql/chapter-01.json` and `lessons-03-11.json` (merged by `load_keys`).
