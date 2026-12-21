---
schema_version: 1
title: "CSV Sales Report Project"
description: "Separate aggregation, the command-line interface, and tests."
---

# CSV Sales Report Project

This project moves from CSV input to JSON output. Each step uses an idea already learned: a parser understands CSV, validation protects data rules, functions calculate results, exceptions report failures, tests preserve behavior, and a CLI accepts a path or option.

## Define boundaries between steps

One testable design might contain `read_rows(source)`, `parse_sale(row)`, and `summarize(sales)`. `read_rows` handles CSV syntax and headers. `parse_sale` converts a row's strings to the right types and rejects invalid values. `summarize` receives validated data and calculates totals, without caring whether it came from a file or a test.

With the two rows `Book,12` and `Pen,3`, follow a row through the steps before putting the report together. The `amount` field coming from CSV is text, so the parser's output is not ready to sum.

| Stage | Sample data at this stage |
| --- | --- |
| Read headers and records | `{"item": "Book", "amount": "12"}` and `{"item": "Pen", "amount": "3"}` |
| Convert numeric values | Two integer amounts, `12` and `3` |
| Construct the report | A Python dict with `total` equal to `15` |
| Serialize | JSON text `{"total": 15}` |

Look back at the first row. In it we can read the string `"12"`, while the second row gives us the number 12 we can add. The code below puts the successful path together so we can test the output on those two records.

```python
import csv
import json
from io import StringIO

source = StringIO("item,amount\nBook,12\nPen,3\n")
rows = csv.DictReader(source)
total = sum(int(row["amount"]) for row in rows)
print(json.dumps({"total": total}))
```

```text
{"total": 15}
```

The short example shows only the basic path. A complete project must also define what happens when a header is missing, whether a blank row is ignored, whether a negative amount is valid, and whether output order must be stable. If `int()` fails on one row, identify that row rather than producing a vague message at the end.

## Try inconvenient cases

A source with only a header, an invalid row between valid rows, an amount of zero, and a missing file test different boundaries. Do not combine all of them into one large test; when a test fails, you need to know which rule broke. Once small functions work, connect them to the CLI and test the final JSON output.

The website exercise uses deterministic input and output so the grader can compare them. The same separation of functions and checks applies when the program reads a real file on your own machine.

## Which boundaries does the data cross?

Each project step should turn less certain input into more trusted values. `read_rows(source)` understands CSV format and checks the header. `parse_sale(row)` converts string fields into typed values and checks that the item is nonempty and the amount is valid. `summarize(sales)` receives validated sales, so it concentrates on the total. Finally, output converts the result to JSON text. If everything sits in one loop, a missing column, invalid number, and calculation bug are easy to confuse. Function boundaries let each failure be reported where enough context exists.

Do not treat `int(row["amount"])` as complete validation. It accepts negatives, but a negative amount may be a valid refund or invalid data depending on the project's contract. Decide first, then test that choice. Likewise, a CSV with a header but no rows may produce total 0; a missing `amount` header should be an error, not total 0. If a middle row is invalid, the program may stop entirely or skip that row, but the policy must be explicit. Silently skipping can yield plausible JSON while losing data. An error message should name the row and field, for example that row 3's amount could not be converted.

## Test each step before wiring the CLI

Test the parser with a correct header, missing header, a quoted field containing a comma, and a header-only file. Test `parse_sale` with amount 0, a negative amount under the chosen rule, unconvertible text, and an empty item. Test `summarize` with an empty collection and several sales. These tests use strings or objects in memory, so they run quickly without real files. Once small functions work, add a test for the full path from CSV input to JSON output. The final test proves the parts connect, while small tests identify which step broke during a regression.

The CLI can receive an input path and output location or print JSON according to its chosen interface. Reading a file may raise `FileNotFoundError`; that is a resource error, distinct from invalid CSV inside an existing file. If JSON goes to stdout, error messages should go to stderr so the output JSON is not mixed with other text. For the sample data, amounts 12 and 3 yield total 15, then `json.dumps` produces `{"total": 15}`. With only a header, total should be 0 if empty datasets are allowed; with a missing `amount` column, report the header error before calculation. These results follow the chosen contract, so encode them as tests rather than checking a screen once.
## Variation: an empty report with a valid header

For a file containing only a header, the parser produces zero records and the total starts at `0`:

```python
import csv
import json
from io import StringIO

rows = csv.DictReader(StringIO("item,amount\n"))
result = {"total": sum(int(row["amount"]) for row in rows)}
print(json.dumps(result))
```

```text
{"total": 0}
```

This is a reasonable policy if empty reports are allowed. It differs from a missing header: the code cannot know which column is `amount`. `sum` returns zero for an empty iterable, so the result is determined rather than accidental.

## Variation: a comma in an item name

The CSV parser keeps a quoted field intact without changing the total:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO('item,amount\n"Notebook, blue",12\nPen,3\n'))
for row in rows:
    print(row["item"], int(row["amount"]))
```

```text
Notebook, blue 12
Pen 3
```

Using `split(",")` would divide the first item name into false columns. This is why parsing precedes validation and calculation in the pipeline.

## Three errors before a report can be trusted

**Missing the amount column.** A record can be parsed but lack the key needed for calculation:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("item,price\nBook,12\n")))
print(int(row["amount"]))
```

```text
KeyError: 'amount'
```

Fix the header or report a header error using `reader.fieldnames` before iterating. Do not turn a missing column into zero total; that hides invalid data behind plausible JSON.

**An amount that cannot be converted.** The parser returns text `"many"`, then conversion fails:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("item,amount\nBook,many\n")))
print(int(row["amount"]))
```

```text
ValueError: invalid literal for int() with base 10: 'many'
```

Fix the data or validate it with a message naming the row and field. A bare `int()` error does not tell someone editing a file which amount is wrong. Track row numbers during iteration.

**Accepting a negative amount without deciding the policy.** `int()` accepts a negative, so the total can decrease:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("item,amount\nBook,12\nPen,-3\n"))
print(sum(int(row["amount"]) for row in rows))
```

```text
9
```

If a negative represents a refund, `9` may be correct. If all sales must be nonnegative, validation should raise `ValueError` before summarizing. Conversion checks text form, not the business rule.

## Edge cases, errors, and step order

A row with only `item` and no `amount` may produce `None`, making `int(None)` raise `TypeError`; this differs from text `"many"` raising `ValueError`. An empty item can be parsed but should be rejected if a report needs names. Zero can be a valid amount, while an absent file raises `FileNotFoundError` before parsing even begins. Each error belongs to a different boundary. Check headers, each row, conversion, and range before calculating. When a CLI prints JSON to stdout, send error messages to stderr so explanation does not mix with the report.

## Summary

- Separate CSV parsing, per-sale validation, summarizing, and JSON output into clear steps.
- A valid header with zero records differs from a missing required column.
- `int()` converts text to a number but does not validate business rules for amounts.
- Retain row numbers and field names when reporting data errors.
- Test each step before testing the path from CSV input to JSON output.

You have connected external data with independently testable calculation and a CLI. Advanced expands how Python manages objects, iteration, resources, and concurrency as programs become more complex.
