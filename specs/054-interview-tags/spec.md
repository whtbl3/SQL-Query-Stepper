# Spec 054: Interview library grouped by tag, with the sql-practice problems
Status: Implemented · Intent: chat 2026-11-12 · Author: Claude (for the owner)

## Problem
The Interviews list is one long table. Its filters have different sizes, its rows are tall,
and its Difficulty and Time columns float in the middle of the page. It has no tags, so you
cannot see or jump to a kind of problem (top-N, gaps and islands, cohort…). The owner's own
problem set in `~/projects/sql-practice` (138 problems in 24 groups such as agg, window, topn,
gaps, islands and cohort, each with a visible test, hidden tests and a reference solution) is
not in the app at all.

## Outcome
- The Interviews list is grouped by tag. Each group has a heading, a problem count and a
  done count. A bar of tag chips jumps to a group or narrows the list to it.
- The SELECT problems from sql-practice appear in the library next to the DataLemur ones.
  They open in the same workspace as the others, where you can run, submit, use hints and
  show the answer.

## Users and scenarios
- The owner, studying on their own machine: picks "islands", works through its 5 problems in
  order, and sees which ones are done.
- The owner searches "median" and gets the matching problems from every source.

## Acceptance criteria
- [x] Given the library, when it loads, then problems are listed in sections, one per tag.
      Each section heading shows the tag, the number of problems in it and how many are done.
- [x] Given the chip bar, when a tag chip is clicked, then only that tag's section is shown.
      "Tất cả" shows every section again.
- [x] Given a row, then it shows the status (✓ or ○), the number, the title, the pattern as
      muted text, and the difficulty right-aligned. The row is one line, about 44px high, and
      clicking anywhere on it opens the problem.
- [x] The search box and every filter sit on one bar and are the same height. The filter
      is Difficulty (Source was removed at the owner's request).
- [x] Given the sql-practice repo, when the import is run, then every problem outside
      `func` and `dml` becomes a case. It keeps its group as the tag, `Pattern` as the
      subtitle, `[Easy|Medium|Hard]`, the Task text, INPUT tables, EXPECTED rows and the
      reference solution.
- [x] Given an imported case, when Submit is pressed, then the query runs on the sample and
      on every hidden test, even when the sample misses. The bar above the editor's result reads only "n/m test cases passed",
      green or red. As a judge reports it, no case is listed: when one fails, only the first
      failed case opens, with its input, your output and the expected rows. Each row that
      has no partner is painted red, with no label saying why.
      (Changed 2026-11-12 at the owner's request: at first only names and pass/fail were
      shown, as `q … h` does.)
- [x] Given a problem whose reference solution does not pass on the app's engine, then the
      import reports it and the case is not dropped. A solution that does not run marks the
      case read only (Run and Submit off). One that runs but does not match keeps Run, turns
      Submit off, and is labelled "chưa chấm được" in the list. (Measured 2026-11-12:
      106/122 pass; 16 differ because of PostgreSQL-only features.)
- [x] The existing 70 cases get a tag from their current skill, so they also fall into
      sections.
- [x] No sql-practice text is written to committed files. The import writes to the
      git-ignored `.local/`, as the DataLemur copies do.

## Out of scope
- The `func` (function / procedure / trigger) and `dml` groups.
- The pandas variants, the spaced-repetition review and the quiz from sql-practice.
- Syncing progress back to sql-practice.

## Decisions that change
- Spec 053: the library's main axis changes from one flat table to sections grouped by tag.
  The Reference and Practice columns stay removed. The Skill filter is replaced by the tag
  chips.

## Open questions
1. Where do imported problems live? **Recommended:** generated into `.local/` by a script
   that reads `~/projects/sql-practice` (path configurable), and re-run when the repo changes.
2. Should sql-practice titles and tasks be translated to Vietnamese? **Recommended:** no.
   Show the English text for both VI and EN, as with the DataLemur copies.
3. The engine: sql-practice targets PostgreSQL, while the local interview runner transpiles
   to DuckDB. **Recommended:** keep DuckDB, and mark the problems whose reference solutions
   fail as read only (see the criteria above). Measure how many fail before deciding
   anything more.
