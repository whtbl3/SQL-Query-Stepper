---
schema_version: 1
title: "CSV Sales Report Project"
description: "Separate aggregation, the command-line interface, and tests."
---

# CSV Sales Report Project

## From a calculation to a tool with external input

The Basic report received prepared data. A daily tool accepts paths, reads records, and accounts for invalid rows. Combining every responsibility makes it harder to distinguish file failures from record failures or test calculations independently.

The CLI chooses paths, file opening manages resources, `summarize` consumes readable text and returns a result dictionary, and serialization writes JSON.

```text
Command arguments → open CSV source
                          ↓
                    validate header
                          ↓
                    read each record
                     ├─ valid → add price
                     └─ invalid → count error
                          ↓
                    {total, invalid}
                          ↓
                       write JSON
```

The required column is `price`. Valid prices are nonnegative integers. Invalid prices are excluded but counted. A missing required column fails the command because the source does not satisfy its structural contract.

The demonstration uses `StringIO` so all sample data remains visible. The calculation depends on a readable interface, not on whether text came from memory or disk.

## Follow one execution

```python
import csv
import json
from io import StringIO

def summarize(source):
    total = invalid = 0
    reader = csv.DictReader(source)
    if reader.fieldnames is None or "price" not in reader.fieldnames:
        raise ValueError("CSV requires a price column")
    for row in reader:
        try:
            price = int(row["price"])
            if price < 0:
                raise ValueError("negative price")
        except (TypeError, ValueError):
            invalid += 1
        else:
            total += price
    return {"total": total, "invalid": invalid}

print(json.dumps(summarize(StringIO("price\n30\nwrong\n20\n")), sort_keys=True))
```

```text
{"invalid": 1, "total": 50}
```

Trace total across three rows. The first takes it to 30. The invalid row increments invalid alone. The final price takes total to 50. The function returns both counts so the command-line layer can decide where to save them.

## Validate the header before trusting records

A file with `amount` does not satisfy a contract requiring `price`, even if its numbers look plausible. Isolate this structure check before per-record processing.

```python
import csv
from io import StringIO

def require_price(source):
    reader = csv.DictReader(source)
    if reader.fieldnames is None or "price" not in reader.fieldnames:
        raise ValueError("CSV requires a price column")
    return reader

try:
    require_price(StringIO("amount\n30\n"))
except ValueError as error:
    print(error)
```

```text
CSV requires a price column
```

The diagnostic identifies the missing column instead of returning a misleading zero. The full CLI treats it as command failure, while bad values under a valid header remain record-level errors.

## Follow a record through the workflow

`30` converts and enters the total. `wrong` fails conversion and increments `invalid`. Processing continues with `20`, yielding total 50 and one invalid row. Counting errors prevents the report from silently pretending every row contributed.

The `try` block protects conversion and validation; `else` accumulates successful values. It does not catch every exception and turn programming defects into ordinary record failures.

## Check each boundary separately

Header-only input produces two zeros. Zero is a valid price; negatives are rejected. A missing `price` header fails rather than producing an apparently empty report.

The included project files connect aggregation to `argparse`, UTF-8 input, and JSON output. Small in-memory tests check aggregation; command execution with a fixture checks integration. These answer different questions.

Writing to an existing output path can replace its contents, so choose the destination deliberately. This is a readable, checkable teaching tool rather than a full transactional processing system.

Advanced extends these ideas to streaming data and waiting tasks while preserving explicit resource and error handling.
