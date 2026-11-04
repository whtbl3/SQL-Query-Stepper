# Spec 044: Figures in lessons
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

## Users and scenarios
The author writes a lesson on LEFT JOIN with a figure block: "customers on the left, orders
on the right, joined on customer_id; the customer with no order keeps its row, the orders
columns become NULL". Claude runs the join on DuckDB, draws the figure from its result,
shows the preview; the author asks for one change, approves, and the lesson shows the
figure between the two paragraphs it explains.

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

## Out of scope
Figures drawn or edited inside the app; animated figures; figures in the quiz or practice
steps (later, if wanted); photographs; pictures that replace text or SQL (SQL stays text so
that it runs in the Stepper).

## Decisions that change
- Lesson content (spec 040): Learn blocks were paragraphs and SQL examples; a figure joins
  them.
- ADR 0001 holds: a figure never computes SQL; its values come from DuckDB when it is drawn,
  and the checks run the query again to keep them true.

- **Changed 2026-11-04** (the author's review of basic-01): Learn may be split into sections
  with a contents rail beside the text (sticky, the section being read lit), folded to one
  button while the Stepper is open; and the Stepper beside Learn opens only when the learner
  asks for it (spec 042 had it shown unless hidden, the choice remembered).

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
   and the author sees both in the preview.
5. **Wide figures on a narrow column?** Recommended: a figure fits the lesson's text column;
   one too wide for it is drawn again in a taller shape rather than shrunk or scrolled.
