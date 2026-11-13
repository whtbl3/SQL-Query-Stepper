---
schema_version: 1
title: "Tracebacks, try/except, and raise"
description: "Catch conversion errors and report violated input rules."
---

# Tracebacks, try/except, and raise

## Should one bad row discard a whole report?

Earlier, `int("two")` stopped execution. For independent records, we might instead mark that row invalid and continue. Failing to open the entire input source is different: continuing as though it were empty could produce a misleading report.

**Exceptions** separate detection from response. `try` marks operations whose failure we are prepared to handle; `except` selects a known exception type.

```text
Read one row
     ↓
Try conversion and validation
     ├── success → use result
     └── ValueError → record invalid row
                              ↓
                         continue to next row
```

`int()` detects malformed integer text. After conversion, the business rule rejects negative ticket counts using `raise ValueError(...)`. An exception can originate in a built-in operation or an explicit application check.

## Follow one execution

```python
def count_tickets(text):
    count = int(text)
    if count < 0:
        raise ValueError("negative ticket count")
    return count

for row in ["2", "two", "-2"]:
    try:
        print(count_tickets(row))
    except ValueError:
        print("invalid")
```

```text
2
invalid
invalid
```

The call with “2” reaches return. The one with “two” stops at int. The one with “-2” passes int and stops at raise. The except block turns both failures into the same report-facing result.

## Else separates success from conversion

Keep the protected conversion small and put success behavior in `else`. This makes the anticipated failure boundary explicit.

```python
for text in ["12", "bad"]:
    try:
        value = int(text)
    except ValueError:
        print("invalid")
    else:
        print("accepted", value)
```

```text
accepted 12
invalid
```

12 reaches `else`; `bad` reaches the handler and skips success processing. The previous value is not accidentally reused for the invalid row because each successful path belongs to its own conversion.

## Follow the three inputs

`"2"` converts and passes validation. `"two"` fails during conversion. `"-2"` converts but fails the nonnegative rule. Both error paths reach `except ValueError`, and the outer loop continues.

An exception skips the remaining `try` statements. After the handler, Python does not resume the failed operation. Retrying needs explicit control flow.

## Catch failures you can handle

A bare `except:` around the whole program can hide misspelled names, programming errors, and interruption. Catch specific types around a small operation and leave unexpected failures visible.

`else` after `try/except` runs when the protected block succeeds; it keeps success processing outside the catch scope. `finally` handles cleanup when leaving the block, including exceptional exits. The files lesson uses `with` for structured cleanup.

Unhandled tracebacks remain diagnostic tools. Read the final type and message, then locate your relevant code. Handling an exception means choosing a response to an understood situation, not suppressing every message.
