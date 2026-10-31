# Spec 018: A richer interface (icons, stepper, step headers, examples)
Status: Implemented · Intent: user request 2026-10-31 ("the interface is still too minimal") ·
Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The tool explains a lot, but the screen gives few visual cues: steps are plain boxes
told apart only by a coloured word, a step's header says little about what it did to
the rows, and a first visit opens on an empty page with nothing to try. It looks plain
and makes me read more than I should have to.

## Outcome
Within the dark IDE style (kept, user decision): every clause gets a small icon in its
colour; set operations get a Venn diagram showing what they keep and aggregates their
math symbol; the pipeline becomes a stepper (circles joined by a line, done steps
ticked, the current one stressed, row counts with their change); each step's header has
a clause badge, a "rows in → rows out" chip and one plain sentence saying what the step
did; and the empty page offers sample tables and example queries in one click.

## Users and scenarios
- Me, glancing at the pipeline and seeing where rows were lost (the red −10 under WHERE).
- Me, reading "WHERE kept 3 of 6 rows: those where amount > 10 is TRUE" before the table.
- A friend opening the tool for the first time and clicking "Try: correlated subquery".

## Acceptance criteria
- [x] Given any step, then its clause has an icon in its clause colour next to its keyword
      in the pipeline, the player's progress hint and the step header (FROM, JOIN, WHERE,
      GROUP BY, HAVING, window, QUALIFY, SELECT, DISTINCT, ORDER BY, LIMIT, EACH ROW,
      subquery / CTE, set operation).
- [x] Given a set operation step, then its icon is a Venn diagram of its operator
      (UNION: both circles, INTERSECT: the overlap, EXCEPT: the left part only).
- [x] Given a GROUP BY or window step, then each aggregate shows its symbol (Σ SUM, x̄ AVG,
      # COUNT, ↓ MIN, ↑ MAX) next to its name.
- [x] Given the pipeline, then steps are circles on a line: done steps ticked, the current
      one stressed, later ones numbered; under each, its keyword, detail, row count and
      the change from the step before (fewer in red, more in green); groups (CTE,
      subquery, query k) stay grouped as today.
- [x] Given a step, then its header shows a badge (icon + keyword), a chip "6 → 3 rows
      (−3)", and one plain sentence with the step's own numbers (e.g. "kept 3 of 6
      rows", "made 4 groups", "sorted by amount, descending").
- [x] Given no query has run yet, then the page offers to load sample tables in one click
      and lists example queries (join, GROUP BY, window, correlated subquery, UNION,
      CTE); clicking one puts it in the editor and runs it.
- [x] Given the top bar, then it shows the app's name with a small mark.
- [x] Given light theme, keyboard use and a screen reader, then all of the above work
      (icons decorative with text kept, contrast kept, focus visible).

## Out of scope
- Changing the colour palette or the dark style.
- Animations of rows between steps.

## Decisions that change
- None (the pipeline keeps the same information, drawn as a stepper).

## Decisions (resolved open questions, 2026-10-31)
1. **Stepper direction:** horizontal, across the top of the steps pane.
2. **Sample data:** a small shop (customers, orders, products, payments, employees with
   departments), 5–12 rows each, with NULLs and ties where they teach something; tables
   already loaded under the same name are kept, not replaced.
3. **Icons:** simple one-colour line icons drawn in the app, no icon library.

## Open questions
- None.
