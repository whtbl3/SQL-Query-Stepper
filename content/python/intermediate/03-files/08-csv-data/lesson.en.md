---
schema_version: 1
title: "Reading and Validating CSV"
description: "Read named columns and skip incomplete rows."
---

# Reading and Validating CSV

## A comma may belong to the data

A CSV report has columns such as item and price, but an item name can itself contain a comma, as in `pen, blue`. A plain `split(",")` would incorrectly turn that name into two fields.

CSV defines quoting and escaping rules. The `csv` module handles that syntax, leaving us to validate the business meaning.

`csv.DictReader` uses header names as dictionary keys. With `item,price`, each record exposes `row["item"]` instead of an unexplained column position.

```text
CSV text
item,price
"pen, blue",10
       ↓ DictReader
{"item": "pen, blue", "price": "10"}
```

The price is still the string `"10"`. Parsing CSV does not automatically convert types or establish validity.

`StringIO` supplies a readable in-memory text stream so the example runs without a separate file. A real opened text file can be supplied to the same reader.

## Follow one execution

```python
import csv
from io import StringIO
data = StringIO('item,price\n"pen, blue",10\n,20\n')
for row in csv.DictReader(data):
    if row.get("item"):
        print(row["item"])
```

```text
pen, blue
```

DictReader uses the header item,price to name the fields. The first data row has a full name and is printed. The second has an empty name and is skipped. Checking the field after parsing separates format handling from deciding what to accept.

## Recognize commas inside a quoted field

Comparing two parsers on one line reveals the library's responsibility. Plain splitting does not understand CSV quotation rules.

```python
import csv
line = '"pen, blue",10'
print(line.split(","))
print(next(csv.reader([line])))
```

```text
['"pen', ' blue"', '10']
['pen, blue', '10']
```

Splitting produces three fragments with stray quotes; the CSV reader produces two fields. They remain text, ready for separate conversion and business validation.

## Which records are retained?

The first record has an item name, so `pen, blue` prints intact. The second has an empty name and is skipped. A truthiness check with `get` is only a small validation rule: whitespace-only text remains nonempty unless explicitly cleaned.

Validate required header columns before processing a real report. An absent `price` column is a file-structure problem, while an invalid price in one row is a record problem. Treating both as an empty report can mislead users.

## Opening and writing CSV

Open actual CSV files with `newline=""` and the agreed encoding, such as UTF-8. Let the module handle CSV newline rules across platforms.

Use `csv.writer` or `csv.DictWriter` for output rather than joining fields manually. The writer quotes fields containing commas, quotation marks, or newlines as needed.

CSV suits rows with a shared set of columns. Nested configuration and structured results often suit JSON, which comes next. Parsing format and validating meaning remain separate steps.
