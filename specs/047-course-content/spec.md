# Spec 047: The three courses' content, on the course's own data
Status: Implemented · Intent: the author's drafts of 2026-11-05 (chat) · Author: koldbreaks@gmail.com

## Problem
The author wrote every unit of the three courses (150 drafts, in chapter folders) and the
course's own data (10 tables: shop and staff, with NULLs, ties, customers who never bought,
a 4-level manager tree, a month with no orders). The app shows only basic-01, and its lessons
run on small sample tables that the drafts do not use, so their queries and stated results
would be wrong there.

## Outcome
- Every draft becomes its unit: Learn, Quiz and Practice as written, text untouched.
- Every lesson, quiz and exercise runs on the course's data, as the drafts describe it.
- A stated result ("Kết quả") is checked against DuckDB's, whole or cut short ("… và 15 dòng
  nữa"), so a wrong cell or row count fails the checks instead of reaching a learner.
- A unit shows its reading time ("5 phút đọc") beside a clock icon under its title.
- Figures only where a picture explains a concept or how something works, drawn to be
  understood rather than to list every detail; elsewhere none, and no empty placeholder.
- Statements that are not a SELECT (CREATE, INSERT, UPDATE, transactions, EXPLAIN) are shown,
  never run (project rule); their exercises are read as worked examples.

## Users and scenarios
A learner opens B12, solves "Bảng giá hiển thị trên website" on the 20 products the text
talks about, and sees the author's note after it is correct. In A06 they read each step's
CREATE and INSERT with its result, without a Check button. The author edits a draft and the
lesson follows.

## Acceptance criteria
- [x] Given each of the 150 drafts, then its unit shows its text, quiz and exercises as
      written, and the outline counts the units written.
- [x] Given any SELECT in a unit (example, quiz, exercise), then it runs on the course data.
- [x] Given a draft's stated result, then the checks fail when it differs from DuckDB's
      (cells, columns, or the total when cut short).
- [x] Given a draft with a reading time, then the unit's head shows it with a clock icon.
- [x] Given an exercise whose solution is not a SELECT, then it shows the task, the solution
      and its stated result, with no Check button, and the unit can still be finished.
- [x] Given a chapter quiz with groups of questions ("B04 · SELECT…"), then each question
      shows which lesson it comes from.
- [ ] Given a figure, then it was approved from a preview; no figure means no placeholder.
      (Figures come in a later step, at the author's word: content first.)

## Out of scope
Rewriting or adding lesson text; running anything but SELECT; per-lesson databases for
Advanced "Chuẩn bị dữ liệu" setups; a grading tolerance for decimals.

## Decisions that change
- Lessons run on the course data, no longer on the Sandbox samples (spec 040).
- Spec 045: an Advanced practice beyond SELECT was "not available"; it becomes worked
  examples (read only) and counts as done once read.

## Open questions
1. **Sandbox data?** Recommended: the Sandbox keeps its small samples and also offers the
   course data, so a learner can try a lesson's query there.
2. **Where do my figures go?** Recommended: as `![…](images/<unit>/<name>.svg)` lines added
   to the draft (no other change), so your Markdown preview shows them and you can delete
   one by deleting its line. First a list of where I would draw and why; drawing after you
   pick.
3. **The old `basic-01.md` and its 4 figures?** Recommended: the new
   `1-basic/01-…/B01-database-la-gi.md` replaces it; the 4 figures stay on offer in the
   figure list for B01.
4. **Advanced SELECT exercises on tables a lesson creates** (e.g. `chi_nhanh`)? Recommended:
   read only as well, since those tables exist only after its CREATE.
