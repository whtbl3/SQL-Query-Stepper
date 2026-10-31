# Plan 028: What the query means, in plain words
From: spec.md (Approved 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- Backend `meaning.py`: fixed rules over the user's parsed query (sqlglot), no model.
  - Expressions: comparisons (is, is more than, is at least…), AND / OR (OR grouped in
    parentheses), NOT, IN lists and subqueries, BETWEEN, IS [NOT] NULL (missing /
    present), LIKE / ILIKE (starts with, ends with, contains, else the pattern), EXISTS
    (there is a row in … where …), ANY / ALL, aggregates (the number of rows, the total
    `x`, the average, smallest, largest, the number of different `x`), window functions
    (a row number, a rank, the previous / next `x`, a running total … for each `p` in
    order of `o`). Anything else is quoted as SQL in backticks.
  - `add_meanings(sql, steps)`: each step's sentence, found by the step's path in the
    tree as for highlights (joins and window steps counted per query).
  - `query_meaning(sql)`: a summary of the result (what one row stands for, the columns,
    which rows and groups are kept, distinct, order, limit; set operations as two parts)
    and one text per CTE (recursive ones as "starts with … then adds …").
  - A wording bug never breaks the steps: the text is left out (tests run it strictly).
- API: `Step.meaning`, and `meaning: {summary, parts}` in the `/api/steps` response.
- Frontend `Meaning.tsx` under the editor: summary, CTE texts, then one row per step
  (number badge and keyword in the clause colour, the sentence, SQL pieces as code);
  pointing lights the step's SQL in the editor, a click goes to the step; out of date
  (faded, with a note) after an edit.

## Departures
- Subqueries are described inline ("`customer_id` of `customers` where `city` is
  'Hanoi'") instead of by their number, which the summary does not know.

## Proof
- `test_meaning.py`: the example's summary and step sentences word for word, conditions
  table, joins, EXISTS, CTEs, windows / limits / set operations, unknown expressions
  quoted; every corpus query reads without errors and every located step has a sentence.
- e2e: summary and seven sentences, pointing lights HAVING, a click goes to its step, an
  edit marks the panel out of date.
