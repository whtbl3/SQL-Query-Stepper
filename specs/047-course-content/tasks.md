# Tasks 047

- [x] Course data: `course_data.py` builds `course-data.json` from the seed; a test keeps them equal.
- [x] Lessons load the course data beside them; the Sandbox offers it.
- [x] Converter: drafts by file name, reading time, non-SQL fences, stated results, failing queries, shown-only queries (not a SELECT, fragments, table functions, ROLLUP/CUBE/GROUPING SETS, after a change to the course data).
- [x] Converter: chapter quizzes (groups, `####` questions, intro); chapter practices (`## Bài N.`, `## Phần N.`, parts with `### Bài`, intro, outro); checkable and worked exercises.
- [x] Tests: stated results equal DuckDB's (whole or cut short); failing queries fail; every runnable query steps through; every reference is its own answer.
- [x] Stepper: DuckDB binds the query first (its own errors; HAVING before GROUP BY refused); subquery steps keep their SQL (two correlated EXISTS with a JOIN no longer crash); inf / nan sent as text.
- [x] Screens: shared `LessonBlocks`; quiz intro, source, after; practice intro, parts, after, worked examples with Mark as read, outro, See hint; reading time with a clock.
- [x] Curriculum: a practice beyond SELECT with worked examples can be done and counts.
- [x] e2e fixtures on the course data; e2e for worked examples, chapter-quiz sources and reading time.
- [x] Figures: a list of where a picture would explain, picked by the author; 23 figures (22 places) drawn, previewed, approved and added as one image line each.
