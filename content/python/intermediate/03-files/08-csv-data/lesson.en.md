---
schema_version: 1
title: "Reading and Validating CSV"
description: "Read named columns and skip incomplete rows."
---

# Reading and Validating CSV

CSV stores rows and columns, but a comma is not always a column boundary. A quoted field may contain a comma. Therefore `line.split(",")` is not a general CSV parser. The `csv` module understands quoting rules and yields correctly separated rows.

## Read each record

CSV carries no type schema. Even if the header contains `score` and every row parses, the parser does not distinguish string `"08"` from integer 8. If the original spelling matters, such as a code with a leading zero, do not convert that column with `int()`. Convert only fields used as numbers; an identifier that looks numeric may still be text.

```python
import csv
from io import StringIO

source = StringIO('name,score\n"Lee, Ann",8\nMaya,9\n')
rows = csv.DictReader(source)
for row in rows:
    print(row["name"], row["score"])
```

```text
Lee, Ann 8
Maya 9
```

`DictReader` uses the first row as a header. Each later row is a dict: keys are column names and values are cell text. The comma inside `"Lee, Ann"` belongs to one field. `"8"` is still a string; calculations require conversion after validation.

## Validate before calculating

CSV does not guarantee that every row has every column or a valid number. Separate three steps: check the expected header, read each record, then convert and validate values. If `int(row["score"])` fails, the traceback identifies the operation, but a user-facing message should identify the row and column to fix.

A file with only a header is valid CSV with no records. By contrast, a missing `score` column makes `row["score"]` fail. Those cases mean different things and deserve separate tests. The exercise supplies CSV through stdin, so the same reading rules apply without a preexisting website file.

## A parser knows the format, not your rules

`csv.DictReader` understands CSV quoting, delimiters, and newlines. It does not know whether `score` must be an integer or whether negatives are allowed. Every cell initially arrives as a string. Successfully reading a row proves only that the row can be parsed as CSV; it does not prove the data suits the program. Think in two boundaries: the parser creates records, then validation turns records into meaningful values. Keeping calculation after those boundaries means it need not guess what a string contains.

The header is data to check too. If the program needs `name` and `score` but the header omits `score`, the failure should not wait until `row["score"]` is accessed in a later row. A valid header with no records is different: depending on the goal, the result may be an empty collection. If a row has fewer fields than its header, `DictReader` may provide `None` for the missing value; extra fields may be placed under a special key. Understanding the parser prevents you from assuming every dict holds complete, valid strings.

## An error should point to its location

When converting `int(row["score"])`, retain a row number or identifier so the message can name the record with the bad `score`. Catching `ValueError` handles text that cannot be converted; `KeyError` signals a missing column, while `None` is another form of missing field. Calling every failure “bad CSV” leaves the person editing the file unsure where to start. If you skip an invalid row, make that an explicit program rule, not a side effect of `except: pass`.

Predict `"Lee, Ann",8`: the parser produces one name field `"Lee, Ann"` and a score field containing string `"8"`; only `int()` turns it into 8. With a `name,score` header but no following rows, the `for` loop never runs and a total initialized to 0 remains 0. With a row missing score, access and conversion should report missing data rather than silently treating it as 0. These different cases explain why you cannot replace the CSV parser with `split(",")` and calculate immediately.
## Variation: a missing value differs from a missing header

A row shorter than its header still becomes a dict; `DictReader` gives the missing cell `None`:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("name,score\nMaya\n"))
for row in rows:
    print(row["name"], repr(row["score"]))
```

```text
Maya None
```

The key `score` exists but its value is absent. Do not call `int(row["score"])` immediately. Check for `None` and decide whether to skip, report, or supply a default according to the contract. If a file has only a header, the loop runs zero times and an accumulator initialized to zero remains zero.

## Variation: a header without records

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("name,score\n"))
print(list(rows))
```

```text
[]
```

A valid header need not be followed by records. This is empty data, unlike a file lacking a required column. Decide whether an empty report is valid or requires a separate message.

## Three parsing and validation mistakes

**Splitting on an ordinary comma.** A comma inside a quoted field is not a column boundary:

```python
line = '"Lee, Ann",8'
print(line.split(","))
```

```text
['"Lee', ' Ann"', '8']
```

The wrong code divides the name in two. Use `csv.reader` or `csv.DictReader`, which understand CSV quoting. A file without commas inside fields would conceal this mistake, so test a quoted case.

**Converting a nonnumeric score.** The parser creates text; `int()` checks whether it represents an integer:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("name,score\nMaya,high\n")))
print(int(row["score"]))
```

```text
ValueError: invalid literal for int() with base 10: 'high'
```

Catch `ValueError` at validation and report the offending row and column. Do not use `except: pass` and silently lose a record. If negative scores are forbidden, `int("-2")` still succeeds, so validate the range too.

**Reading a column absent from the header.** A `name` header does not create a `score` key, even with a record:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("name\nMaya\n")))
print(row["score"])
```

```text
KeyError: 'score'
```

Check that `reader.fieldnames` includes required columns before iterating over records. Missing headers and missing values in a row are separate errors to handle at separate steps.

## Edge cases and limits

CSV does not type its columns. `"08"` might mean numeric score 8 or an identifier whose leading zero matters; convert only where the field's meaning requires calculation. A name containing a comma needs quotes. Empty, duplicated, or whitespace padded headers also need explicit policies for external input. For large data, iterate through `DictReader` rather than keeping the whole file in memory. If you skip an invalid row, count or report it so the final total is not mistaken for a calculation over every record.

## Summary

- Use `csv.reader` or `DictReader` to handle quoting and delimiters.
- `DictReader` maps headers to values, which start as strings or `None` for missing cells.
- Validate headers first, then each record, converting types afterward.
- Distinguish no records, missing columns, and unconvertible scores.
- Keep row and column context in errors so people can repair the data.

Lee, Ann and Maya have the same two columns, so CSV fits the two records. If the team sends one configuration with an entire list of scores inside, we need a way to represent a record whose value is a list. The JSON lesson reads that shape and carries forward the validation step before calculation.
