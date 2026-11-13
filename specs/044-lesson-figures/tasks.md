# Tasks 044: Figures in lessons

- [x] T1: pytest: figure shape, SVG rules and DuckDB values, failing on a test-only fixture
- [x] T2: lesson types, the figures glob and LessonFigure; vitest render tests (known, unknown)
- [x] T3: the Learn step renders figure blocks; CSS fits them to the column
- [x] T4: the first figure waits for the author's lesson: a figure is drawn only from a
      `[Figure]` block the author wrote (a figure drawn unasked for basic-09 was removed)
- [x] T5: e2e over every figure in the lessons: placement, caption, role="img", drawn for
      the column (skipped while no lesson has one; proven on a local figure before commit)
- [x] T6: `make check`, `make e2e`, sloplint green
- [x] T7: lesson template, project-spec, roadmap; spec Implemented

Added after the first lesson (2026-11-04):
- [x] T8: drafts in docs/lessons become lesson files (Vietnamese or English labels); a check
      keeps each draft and its lesson the same
- [x] T9: bold, code and lists in lesson text
- [x] T10: Learn sections and the contents rail (sticky, lights the section read, folds with
      the Stepper)
- [x] T11: the Stepper beside Learn opens only when asked; tests that assumed it open on
      arrival now ask for it
- [x] T12: `make lesson-check`: a draft read without writing, with a summary and notes
- [x] T13: basic-01 from the author's draft, with its three figures
