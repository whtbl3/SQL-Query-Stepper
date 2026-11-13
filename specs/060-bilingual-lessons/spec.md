# Spec 060: Lessons in Vietnamese and English
Status: In progress (Basic and Intermediate translated; Advanced to be written bilingual) · Intent: chat 2026-11-13 ("lần này có cả tiếng anh lẫn tiếng việt"; switch in the lesson only; Basic → Intermediate → Advanced) · Author: Claude

## Problem
Every lesson, quiz, exercise and quiz explanation is written in Vietnamese only, while the
interface is English (spec 056). A learner who reads English cannot follow the course.

## Outcome
A lesson can be read in Vietnamese or English. The learner switches with VI | EN in the
lesson; the choice is remembered (first visit: English, chat 2026-11-13) and also names
lessons and chapters on the course page and Home. The interface stays English.

## How a lesson is translated
Beside `lesson.md`, `quizzes.json`, `exercises.json` sit `lesson.en.md` (frontmatter: only
`schema_version`, `title`, `description`), `quizzes.en.json` and `exercises.en.json` (the
same schema as the Vietnamese files). A chapter adds `title_en` and `description_en`. Quiz
keys in `private/grading/sql/` add `explanation_en` and `wrong_option_reasons_en`
(`scripts/add_key_translations.py` writes them).

The loader refuses a translation that is not the same lesson in other words: the same
exercise, quiz and schema markers in the same order; the same activity IDs, types,
difficulty, tables and validation; the same option IDs and number of hints; English
activity files without `lesson.en.md`. A translated lesson must have every quiz explanation
in English. SQL in code blocks, starter code and quiz SQL may differ (comments).

## Acceptance criteria
- [x] The index carries `en` for a translated lesson; untranslated lessons are unchanged.
- [x] VI | EN shows only in a lesson that has English, and switches its text, quiz and
      exercises at once; the quiz's server feedback comes in the chosen language.
- [x] The choice is remembered; the course page, Home and the breadcrumb use it.
- [x] Basic chapter 1 (lessons 01–03) is in English.
- [x] Basic lessons 04–11 (chapter 3), with the dataset's table and column descriptions.
- [x] Basic lessons 12–18 (chapters 4 and 5): all of Basic is in English.
- [ ] Intermediate lessons 01–18.
- [ ] Advanced, written in both languages.
- [x] `make check` passes, and so does the e2e suite.

## Decisions
- One choice for lessons and Data modeling (its old switch's choice is honoured once); the
  modeling library's cards have `title_en` / `summary_en` (practice-data.json, kept by the
  importer).
- English briefs put table and column names in backticks; only those (with quoted values
  and SQL words) are set as code, since names such as customers or name are everyday words.
  A test refuses an English brief with an unmarked underscore name.
- The pilot chapter (basic/02-select-where) was already superseded by lessons 04 and 05
  and is hidden from the path; it stays as a test fixture and is not translated.
