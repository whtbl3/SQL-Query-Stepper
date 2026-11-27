# Roadmap

| # | Feature | Status | Spec |
|---|---|---|---|
| 1 | Walking skeleton: paste one Markdown table, run `SELECT * FROM t`, see FROM step + result; one test vs DuckDB; `make check` passes | Implemented | — |
| 2 | Table input: several Markdown tables + CSV upload, NULL handling, row ids | Implemented | [001](../specs/001-table-input/spec.md) |
| 3 | FROM + JOIN steps (INNER, LEFT, RIGHT, FULL, CROSS), row lineage, NULL-padded rows marked | Implemented | [002](../specs/002-join-steps/spec.md) |
| 4 | WHERE step with per-row reason (TRUE / FALSE / NULL for each predicate) | Implemented | [003](../specs/003-where-step/spec.md) |
| 5 | GROUP BY + aggregates + HAVING (show groups, which groups are dropped) | Implemented | [004](../specs/004-group-by/spec.md) |
| 6 | SELECT, DISTINCT, ORDER BY, LIMIT/OFFSET | Implemented | [006](../specs/006-select-order-limit/spec.md) |
| 7 | Window functions: partition → order → frame view per row | Implemented | [007](../specs/007-window-functions/spec.md) |
| 8 | CTEs (multiple, chained) as nested pipelines | Implemented | [008](../specs/008-ctes/spec.md) |
| 9 | Non-correlated subqueries (in FROM, IN, scalar) | Implemented | [009](../specs/009-subqueries/spec.md) |
| 10 | Correlated subqueries: pick an outer row, step through the inner query | Implemented | [010](../specs/010-correlated-subqueries/spec.md) |
| 11 | UNION / INTERSECT / EXCEPT: a group per query, a combine step per operator | Implemented | [011](../specs/011-set-operations/spec.md) |
| 12 | Highlight the SQL each step runs, reads and belongs to | Implemented | [012](../specs/012-sql-highlight/spec.md) |
| 13 | Click the SQL to go to its step | Implemented | [013](../specs/013-click-sql-to-step/spec.md) |
| 14 | Play the steps like a recording (play / pause / back / forward, speed) | Implemented | [014](../specs/014-step-playback/spec.md) |
| 15 | Play a correlated subquery once per outer row | Implemented | [015](../specs/015-play-correlated-rows/spec.md) |
| 16 | Split view for a correlated subquery | Withdrawn (misread request; reverted) | [016](../specs/016-split-correlated-view/spec.md) |
| 17 | The SQL editor on the right of the steps | Implemented | [017](../specs/017-editor-on-the-right/spec.md) |
| 18 | Richer interface: icons, stepper, step headers, samples and examples | Implemented | [018](../specs/018-richer-ui/spec.md) |
| 19 | See the tables a query uses (chips, used columns, panel marks) | Implemented | [019](../specs/019-tables-in-query/spec.md) |
| 20 | A pipeline that fits without scrolling (folded groups, compact steps) | Implemented | [020](../specs/020-compact-pipeline/spec.md) |
| 21 | WITH RECURSIVE, one round at a time | Implemented | [021](../specs/021-recursive-ctes/spec.md) |
| 22 | Motion that shows what changed | Implemented | [022](../specs/022-motion/spec.md) |
| 23 | A results grid like a SQL workbench's, thin scrollbars | Implemented | [023](../specs/023-results-grid/spec.md) |
| 24 | A diagram for each step (Venn, sieve, baskets, lanes) | Implemented | [024](../specs/024-step-diagrams/spec.md) |
| 25 | Follow one row through every step | Implemented | [025](../specs/025-row-trace/spec.md) |
| 26 | Execution order numbers in the editor | Implemented | [026](../specs/026-order-badges/spec.md) |
| 27 | Predict a step, then reveal it | Withdrawn (not needed) | [027](../specs/027-predict-reveal/spec.md) |
| 28 | What the query means, in plain words | Removed (058) | [028](../specs/028-query-meaning/spec.md) |
| 29 | Name the table of a column in the meaning | Implemented | [029](../specs/029-meaning-owners/spec.md) |
| 30 | The query's purpose in plain words | Removed (058) | [030](../specs/030-meaning-narrative/spec.md) |
| 31 | More of the purpose in plain words (CASE, shares, VALUES) | Removed (058) | [031](../specs/031-purpose-rules/spec.md) |
| 32 | A layout for every screen width | Implemented | [032](../specs/032-responsive/spec.md) |
| 33 | Build a table by typing it | Implemented | [033](../specs/033-table-builder/spec.md) |
| 34 | The purpose in natural words from a local model | Removed (058) | [034](../specs/034-local-llm-wording/spec.md) |
| 35 | The local model's wording in Vietnamese | Removed (058) | [035](../specs/035-vietnamese-wording/spec.md) |
| 36 | The model says the purpose, not the clauses | Removed (058) | [036](../specs/036-purpose-not-mechanics/spec.md) |
| 37 | The right pane split up and down; waiting effect | Implemented | [037](../specs/037-right-pane-split/spec.md) |
| 38 | The purpose from a hosted model (Gemini free tier) | Removed (058) | [038](../specs/038-gemini/spec.md) |
| 39 | More examples, always on their own data | Implemented | [039](../specs/039-more-examples/spec.md) |
| 40 | Learning platform: knowledge map, courses, lessons around the Stepper | Implemented | [040](../specs/040-learning-platform/spec.md) |
| 41 | A picture of the SELECT step: kept, dropped and computed columns | Implemented | [041](../specs/041-select-columns/spec.md) |
| 42 | Stepwise: the Quarry redesign, a shelf of subjects, the Stepper leading each lesson | Implemented | [042](../specs/042-quarry-redesign/spec.md) |
| 43 | Sign-in for one local account; My Activity with streak and XP | Implemented | [043](../specs/043-login-activity/spec.md) |
| 44 | Figures in lessons; lessons written as checked drafts; sections and contents; the Stepper on request | Implemented | [044](../specs/044-lesson-figures/spec.md) |
| 45 | The new syllabus: fifty numbered units a course, chapter quizzes and practices of their own | Implemented | [045](../specs/045-syllabus-50/spec.md) |
| 47 | The three courses' content (150 drafts) on the course's own data; stated results checked by DuckDB; worked examples beyond SELECT; reading time | Implemented | [047](../specs/047-course-content/spec.md) |

Later, not committed:
JSON / Excel input.

Status: Planned · In spec · In progress · Implemented · Withdrawn


Spec 050 — Không gian học SQL theo bước: Implemented.
Schema thu gọn bên trái; bài học/gợi ý trên editor; pipeline chip, màu theo dữ liệu thật,
huy hiệu, phím tắt và reduced motion. Xem [050](../specs/050-learning-workspace/spec.md).

Spec 058 — Remove the Meaning panel and the model's wording: Implemented.
The panel, its step sentences, the purpose and the model are gone; the summary stays for the
answer's explanation. See [058](../specs/058-remove-meaning-panel/spec.md).

Interview problems on any engine (2026-11-26): Implemented.
Structured briefs for all 192 problems; PostgreSQL, SQLite, pandas and PySpark graded against
the same expected rows. See [STATUS](STATUS.md).

Spec 063 — Premium access and gift codes: Implemented, live 2026-11-27.
See [063](../specs/063-premium-gift-codes/spec.md). Next: rewrite the DataLemur problems,
then spec 064 (payment).
