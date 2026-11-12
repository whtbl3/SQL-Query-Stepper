# Spec 056: The interface in English
Status: Implemented (2026-11-12) · Intent: chat 2026-11-12 · Author: Claude (for the owner)

## Problem
One screen mixes two languages. "Luyện tập", "Đăng nhập", "BỐI CẢNH" and "Đã thêm bảng" sit
next to "Add table", "Run SQL", "Submit" and "Results". This is the clearest sign that the
app is not finished. Many sentences already exist in both languages (`t(vi, en)` in the
frontend and the backend), but Vietnamese is the default, and many labels are written in
Vietnamese only.

## Outcome
Every word the app itself shows is English: navigation, buttons, labels, messages, errors,
the Stepper's step reasons, the query meaning, grading feedback, empty and loading states.

## Users and scenarios
- The owner opens a lesson's practice, an interview problem or a modeling exercise. All the
  surrounding words are English, wherever they are.

## Acceptance criteria
- [x] The frontend's and the backend's default language is English. Sentences written with
      `t(vi, en)` show their English half everywhere.
- [x] No Vietnamese is left in the interface code: labels, buttons, headings, messages,
      aria labels and titles. A scan for Vietnamese letters in the frontend source (outside
      tests) and in the backend's user-facing messages finds none. Exceptions are listed in
      the scan script with their reason.
- [x] Interviews and Modeling keep their VI / EN switch, but it changes only the problem's
      own text (title, prompt, hints, brief). Every label around it is English.
- [x] Tests that assert Vietnamese UI text are updated to the English text (unit tests;
      `scripts/scan_vietnamese_ui.py` reports 0). Tests of the Vietnamese half of
      `t(vi, en)` pin `speak("vi")`.
- [x] The Playwright e2e specs assert the English text. The spec 049 check ("no old English")
      now looks for the old Vietnamese labels instead. Twelve e2e tests still fail for reasons
      that are not language: nine Sandbox layout tests expect the Meaning panel on the
      standalone Sandbox, which shows it only inside a lesson since 37b10a6; three expect
      lesson content that moved (`basic-10`, the `basic-05/quiz` key, lesson 05's expected
      output).
      Since then all twelve were removed as outdated (dc7cfec), and the Meaning panel with them (spec 058).
- [x] The query meaning and purpose: done in spec 057.

## Out of scope
- Course content written in Vietnamese: lesson bodies, exercise instructions, quizzes, and
  course, chapter and lesson titles (content/, curriculum titles). Translating it is a
  content project of its own (open question 1).
- Removing the Vietnamese halves of `t(vi, en)`. They stay, so the language can come back.

## Decisions that change
- i18n (frontend `lang.ts`, backend `i18n.py`): "Vietnamese is the app's language" becomes
  "English is the app's language".

## Open questions
1. Course content is in Vietnamese. **Recommended:** leave it for now, and decide on
   translating it after the interface is English and the content's size is known (38
   lessons and their exercises and quizzes).
