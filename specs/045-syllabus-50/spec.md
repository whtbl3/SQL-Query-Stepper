# Spec 045: The new syllabus, fifty numbered units a course
Status: Implemented · Intent: the author's outline of 2026-11-04 (chat) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. -->

## Problem
The author rewrote the outline: new and moved lessons (alias before WHERE, NULL and
three-valued logic, OFFSET with stable paging, RIGHT and FULL OUTER JOIN, a new Advanced
course balanced between the application side and the reporting side), and notes per
lesson for whoever writes it. The new outline numbers every row of a course from 01 to 50,
its chapter quizzes and practices included (B16 is ORDER BY). The app numbers only the
teaching lessons and folds each chapter's quizzes and practices into a chapter review, so
after B10 the author's codes, their draft files and the app's lessons no longer agree.

## Outcome
- Each course is the new outline's fifty units, in its order, numbered 01 to 50, titles as
  the author wrote them without the outline's marks (✅ ↪️ 🆕, book chapters, "khái niệm").
  Unit 17 of Basic is the outline's B17, and its draft is the basic-17 draft.
- A unit is one of three kinds:
  - a **lesson**: Learn, Quiz and Practice on one page, as today (Learn and Quiz only when
    it has no SQL to write);
  - a **chapter quiz** ("Quiz: …"): a quiz over the chapter, nothing else;
  - a **chapter practice** ("Thực hành: …", "Bài tổng hợp", "Dự án cuối"): exercises that
    combine the chapter's lessons, with the Stepper, nothing else.
  Both the small quiz and practice after each lesson and the chapter's own quiz and practices
  stay; the chapter review as one unit goes away.
- A course's outline shows each chapter's units in order, each marked by its kind and state.
  The knowledge map places the lessons only, as today.
- The Basic content written before the author's drafts (lessons 04–09 and the chapter 2
  review, samples in English) is removed, at the author's word on approval; basic-01, the
  author's own draft, stays at 01. Every other unit says its content is not written yet.
- Progress already made follows the units it was made on.
- The whole outline, author notes, data needs, grading rules and runtime results included,
  is kept as the reference for writing lessons. Learners never see the notes.
- Advanced lessons and practices beyond SELECT stay theory and quiz: their practice says
  it is not available. Only SELECT runs in the app (intent, project rules).

## Users and scenarios
The author opens Basic and sees "16 ORDER BY" after "15 Thực hành: Tìm dữ liệu NULL",
writes the draft for B17 as basic-17 from the note "B17 …", and the lesson appears at 17.
A learner finishes lesson 06 (WHERE: Learn, Quiz, Practice) and later, at the end of the
chapter, takes unit 11, the chapter quiz, then 12 to 15, the chapter practices.

## Acceptance criteria
- [x] Given each course, when its outline opens, then it lists 50 units numbered 01–50 in the
      new outline's order and chapters, titles as written, without the outline's marks.
- [x] Given a lesson, then it has Learn, Quiz and Practice (no Practice when it has no SQL);
      given a chapter quiz, then it has only a Quiz; given a chapter practice, then only a
      Practice with the Stepper.
- [x] Given basic-01, when it opens, then it shows as before; given any other Basic unit,
      then it says its content is not written yet.
- [x] Given progress saved under the old numbers, when the app opens, then each done or
      skipped step shows on the unit it was made on, and Continue goes to the same place.
- [x] Given an Advanced unit beyond SELECT, then its practice says it is not available, and
      no statement other than a SELECT runs.
- [x] Given the knowledge map, then it shows the lessons, not the chapter quizzes and practices.
- [x] Given the outline reference, when the author writes a draft named by a unit code, then
      the draft's unit is that row of the outline.

## Out of scope
Writing the new lessons; adding the sample data the outline asks for (suppliers, a months
table, more NULLs and ties, stock and order totals); the grading rules (number tolerance,
a note on syntax other SQL systems reject); a database per Advanced lesson with a reset;
running anything but SELECT; renaming the engine in existing lesson text.

## Decisions that change
- Spec 040, revision 3: a chapter's quiz and practice items were one chapter review with no
  number; they become numbered units of their own, so a course has 50 units as the intent
  says. Lessons from Basic 05 on change number.
- Spec 040 and 043: XP for a chapter-review step goes to the chapter quiz and practice units.

## Open questions
All five answered as recommended (approved 2026-11-04).
1. **Progress under old numbers?** Recommended: moved once to the new units (old lesson
   numbers to new; the review's quiz to the chapter quiz, its practice to each practice).
2. **Advanced practices beyond SELECT** (A06, A15, A16, A21, A26, A31, A35, A40, A50)? Recommended:
   listed in the outline, saying not available yet, and left out of the course's progress
   count so the course can be finished.
3. **Which Advanced units run in the Stepper?** Recommended: those whose SQL is a SELECT:
   A19 (finding duplicates), A29, A36, A37, A41–A46, A48, A49. The rest are theory and quiz.
4. **XP for a chapter quiz or practice?** Recommended: 30, as a chapter-review step earned.
5. **Where is the outline kept?** Recommended: in the docs beside the lesson template, as the
   source of the course structure; the app's outline is checked against it.
