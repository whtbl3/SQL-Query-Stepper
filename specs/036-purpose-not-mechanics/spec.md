# Spec 036: The model says the query's purpose, not its clauses
Status: Implemented · Intent: user request 2026-11-01 ("explain the purpose properly,
not read the SELECT and translate it; otherwise the LLM adds nothing") · Author:
koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The model was given the rules' wording and rewrote it: "returns customers … showing
names, order IDs and amounts, sorted by …" — the clauses again, in other words.

## Acceptance criteria
- [x] The model says in one short sentence what question the query answers ("Find the
      orders with an amount greater than the average for the same customer"), starting
      with a verb, without listing columns, sorting, joins or SQL words.
- [x] It gets the SQL and a few key facts (what one row is, which rows and groups are
      kept, the limit) so a small model gets the meaning right, not text to copy.
- [x] The sentence must keep every value of the query's conditions and its LIMIT, and
      add no number that is not in the query; if a value is left out, the model is asked
      once more, naming it; else the rules' wording stays.
- [x] English and Vietnamese (spec 035).

## Known limits
- With the 3B model, Vietnamese sentences are less reliable (a wrong word for what a
  number counts is not caught by the check); a larger or general model does better.
