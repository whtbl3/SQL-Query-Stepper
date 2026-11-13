# Spec 044: Figures in lessons, and lessons written as drafts
Status: Implemented · Intent: the author's request of 2026-11-04 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. -->

## Problem
A lesson's Learn step can hold only paragraphs and SQL examples. Some ideas read faster as
a picture: two tables joined by their keys, a Venn of a set operation, the order in which
the clauses run, a row before and after a step. The author wants to describe a picture in
the lesson they write and have Claude draw it, rather than draw it themselves.

## Outcome
- A third kind of block in a lesson's Learn step: a figure, shown where it is placed among
  the paragraphs and examples, with an optional caption under it and a text alternative for
  those who cannot see it.
- Figures are drawn by Claude from the author's description in the lesson template, as
  vector drawings in the Quarry look: the page's colours and fonts, and the clause colours
  the Stepper already uses, so a figure looks like part of the page.
- A figure that shows the sample tables shows their real rows and values. Its numbers come
  from DuckDB running the query the figure names; nothing is made up.
- Every figure is shown to the author as a preview and goes into the lesson only once they
  approve it.
- The lesson template gains a figure block: what kind of picture, what it shows, which
  tables, what to stress, the one sentence it teaches, and an optional sketch.
- Added 2026-11-04, after the first lesson (basic-01):
  - The author writes each lesson as a draft file from the template, labels in Vietnamese
    or English. A draft becomes the lesson the app shows; a check keeps the two the same, so
    the draft is the one source. A read-only check reports a draft's mistakes with where
    they are, what it holds, and what is worth a second look (SQL outside a code block, a
    lesson that opens without a section, the correct answer always in one place).
  - Lesson text can stress a word, mark a column or keyword as code, and hold a list.
  - Learn can be split into sections. With two or more, a contents list sits beside the
    text, stays in view while scrolling, lights the section being read (none during an
    opening before the first section) and jumps to a section when chosen; it folds into one
    button while the Stepper is open.
  - Beside Learn the Stepper opens only when the learner asks: Show Stepper, or running an
    example. Every lesson starts with the text alone; nothing is remembered. Practice
    always shows it.

## Users and scenarios
The author writes a lesson on LEFT JOIN with a figure block: "customers on the left, orders
on the right, joined on customer_id; the customer with no order keeps its row, the orders
columns become NULL". Claude runs the join on DuckDB, draws the figure from its result,
shows the preview; the author asks for one change, approves, and the lesson shows the
figure between the two paragraphs it explains.

The author writes basic-01 ("Database là gì?") as a draft with four sections and three
figure blocks, runs the check, fixes what it reports, and hands it over; Claude draws the
figures and builds the lesson; the author reads it with the contents beside it and opens
the Stepper only to run the example.

## Acceptance criteria
- [x] Given a lesson with a figure block between two paragraphs, when its Learn step opens,
      then the figure shows between them, its caption under it.
- [x] Given a figure, when a screen reader reads the lesson, then it reads the figure's text
      alternative; a figure without one is refused by the checks.
- [x] Given a figure that names a query on the sample tables, when the checks run, then the
      values the figure shows equal DuckDB's result of that query; a drawing whose values
      differ fails them.
- [x] Given the page's colour tokens, when a figure renders, then its colours come from them
      (no colour of its own), and it scales with the column without overflowing it.
- [x] Given a lesson whose figure is missing or cannot be read, when its Learn step opens,
      then the rest of the lesson shows and the figure's place says it could not be shown.
- [x] Given the lesson template, when the author reads it, then it shows how to ask for a
      figure.
- [x] Given a draft that follows the template in Vietnamese or English labels, when it is
      converted, then the lesson shows its text, examples, figures, quiz and practice as
      written; given a draft off the template, then it is refused with where it goes wrong.
- [x] Given a draft and its lesson, when the checks run, then they fail if the two differ.
- [x] Given a draft, when the author runs the read-only check, then it lists errors, what the
      draft holds, and notes such as SQL outside a code block or the correct answer always in
      one place, and writes nothing.
- [x] Given lesson text with stressed words, code and a list, when Learn opens, then they
      show as such and no markup characters remain.
- [x] Given a Learn step with two or more sections, when it opens, then a contents list sits
      beside the text; choosing a section brings it into view and lights it; the list stays
      in view while scrolling; with the Stepper open it is one Contents button.
- [x] Given any lesson, when Learn opens, then no Stepper shows until the learner asks for
      it; asked, it shows that example (or the first); a new visit starts without it again.

## Out of scope
Figures drawn or edited inside the app; animated figures; figures in the quiz or practice
steps (later, if wanted); photographs; pictures that replace text or SQL (SQL stays text so
that it runs in the Stepper).

## Decisions that change
- Lesson content (spec 040): Learn blocks were paragraphs and SQL examples; a figure joins
  them.
- ADR 0001 holds: a figure never computes SQL; its values come from DuckDB when it is drawn,
  and the checks run the query again to keep them true.

- Spec 042, changed 2026-11-04 (the author's review of basic-01): the Stepper beside Learn
  was shown unless hidden, the choice remembered for every lesson; it now opens only when
  asked, and every lesson starts with the text alone.
- Lesson content (spec 040): lessons are written as drafts and converted; lesson files are
  no longer edited by hand.

## Open questions
All five answered as recommended (approved 2026-11-04).
1. **How is a figure stored?** Recommended: one vector drawing file per figure next to the
   lesson, drawn with the page's colour variables, shown in the page itself (not as a
   separate picture) so the tokens apply and its text stays sharp and selectable.
2. **How are a figure's values kept true?** Recommended: a data figure names its query and
   lists the values it shows; the checks run the query on DuckDB and compare. A figure with
   no sample data (e.g. the clause order) names no query.
3. **Which kinds of figure first?** Recommended: tables joined by keys, before and after a
   step, a Venn of a set operation, the clause order as a flow. Others when a lesson asks.
4. **Caption and text alternative: who writes them?** Recommended: the caption is the
   author's one-sentence message; Claude writes the text alternative from the description,
   and the author sees both in the preview. (In the build the text alternative is the
   author's own "what it shows" line, so the template asks for it to describe the picture.)
5. **Wide figures on a narrow column?** Recommended: a figure fits the lesson's text column;
   one too wide for it is drawn again in a taller shape rather than shrunk or scrolled.
