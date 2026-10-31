# Spec 028: What the query means, in plain words
Status: Implemented · Intent: user request 2026-10-31 ("translate SQL to semantics: look at a
query and understand what it is doing") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The steps show how a query runs, but not what it is for. Reading a query someone else
wrote, the first question is "what does this return?", and today the answer has to be
pieced together from the clauses.

## Outcome
After a run, a short text says what the query returns, in plain words, read the way a
person would explain it, e.g. for a GROUP BY + HAVING query: "For each city, the number
of paid orders and their total amount — only cities whose total is over 100 — highest
total first." Under it, one sentence per step in run order says what that step does to
the rows; each sentence links to its step and lights up its part of the SQL.

## Users and scenarios
- Me, opening a query I did not write and reading in one line what it returns.
- Me, unsure what a HAVING does here, reading its sentence and jumping to its step.
- Me, with a CTE or a subquery, reading what each part gives the rest of the query.

## Acceptance criteria
- [ ] Given a run, then a summary of the result appears: what one row of the result
      stands for (an order, a city, a pair), which columns it shows (aggregates named in
      words: "number of orders", "total amount"), which rows are kept, the order, the limit.
- [ ] Given each step, then one sentence describes it in words: joins name what is paired
      with what and on what, and what happens to rows without a match; conditions are
      read in words (is, is more than, is one of, contains, is missing, there is a
      matching row in …).
- [ ] Given CTEs and subqueries, then each gets its own sentence ("big_orders: orders of
      75 or more") and the main summary refers to it by name.
- [ ] Given a part with no wording yet, then it is quoted as SQL inside the sentence,
      never dropped or guessed.
- [ ] Given a sentence, when I point at it, the SQL it speaks about is highlighted; when
      I click it, that step is shown.
- [ ] Given I edit the query, then the text is marked as out of date until the next run.
- [ ] The text is built from the parsed query by fixed rules: the same query always
      reads the same, offline, and nothing is sent anywhere.

## Out of scope
- Writing SQL from a description (the other direction).
- Guessing intent beyond what the query says (business meaning of tables or columns).

## Decisions that change
- None.

## Decisions (2026-10-31, the recommendations approved)
1. **How:** fixed rules over the parsed query (no AI model): exact, offline, repeatable;
   the wording is plainer than a person's but never wrong.
2. **Where:** a "Meaning" panel under the editor (the summary, then the step sentences).
3. **Language:** English, like the rest of the interface.

## Open questions
- None after the decisions above.
