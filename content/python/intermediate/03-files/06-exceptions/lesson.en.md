---
schema_version: 1
title: "Tracebacks, try/except, and raise"
description: "Catch conversion failures and report data that breaks a rule."
---

# Tracebacks, try/except, and raise

A list of prices arrives as text. Most lines, such as `"12"`, convert to integers, but one may be `"unknown"` or blank. If you call `int()` and assume every line is valid, the program stops at the first bad record. If you silently replace every failure with `0`, the total may be wrong without anyone noticing. Exceptions let you distinguish “this operation failed” from a valid value and decide where to handle the failure.

An operation sometimes cannot finish. Python signals that situation with an **exception**. If no code handles it, the program stops and displays a **traceback**: the path of calls leading to the error, followed by the exception's type and message.

## A control-flow model and the syntax

An **exception** is an object saying an operation cannot complete by its normal path. `raise` creates or propagates one; `except` handles a specified type. A common shape is `try: operation`, `except ValueError: handle`, followed by `else: success`. `finally` is cleanup that runs when leaving the structure, whether the operation succeeded or failed. A particular program does not need all four clauses.

```text
try operation ── thành công ──→ else ──→ finally
      │
      └── ValueError ──→ except ValueError ──→ finally
      └── lỗi khác ────→ traceback nếu không ai bắt
```

Python does not wait until the end of `try` when a line raises. It skips the remaining lines in that block and looks for a matching `except`. If none matches in the current function, the exception travels to its caller. The traceback records that path. Read its last line first to identify the type and message, then inspect the frames above it to see who called the failing operation.

## Handle the error you expect

Exceptions are objects whose types belong to an inheritance tree. `except ValueError` catches `ValueError` and its subclasses, while `except Exception` covers much more. The order of `except` clauses matters too: a broad clause first can take an error before a narrower clause is considered. Put the specific cases first so handling and messages match their cause.

```python
text = "unknown"
try:
    number = int(text)
except ValueError:
    print("invalid number")
else:
    print(number)
```

```text
invalid number
```

`int(text)` cannot convert `"unknown"` to an integer, so it raises `ValueError`. Python leaves the rest of `try` and finds the matching `except`. The `else` block runs only when `try` finishes without an exception.

| `text` | `int(text)` | Next branch | Output |
| --- | --- | --- | --- |
| `"unknown"` | raises `ValueError` | `except ValueError` | `invalid number` |
| `"12"` | returns `12` | `else` | `12` |
| `""` | raises `ValueError` | `except ValueError` | `invalid number` |

The final row changes just the input: an empty string is not a valid integer representation. `" 12 "`, however, converts to `12`; surrounding whitespace does not necessarily cause failure. `"-3"` also converts to `-3`, although an application might prohibit negative values. These are different checks: Python checks numeric syntax, while your program checks its domain rule.

Replace `text` with `"12"` and `int(text)` returns 12, so the line in `else` prints 12. Compare the two control-flow paths. `except` is not a block that runs after every `try`.

Do not catch every error with an overly broad `except` and print `"invalid"`. A misspelled name or a bug in your logic should not be mistaken for invalid user input. Put **the operation expected to fail** in `try`, catch a type you understand, and allow other errors and their tracebacks to remain visible so you can fix them.

Your own function can use `raise ValueError(...)` when a value violates a rule. `raise` tells its caller that the function cannot return a normal result. In the next lesson, `with` will ensure a file is closed even when an exception occurs during reading.

## Read a traceback as a path of calls

An unhandled exception produces a traceback listing calls that led to the failing line. The last line gives the exception type and message; the preceding frames show how the program arrived there. Start at the end to identify the failed operation, then move upward to find where its data came from. A `ValueError` from `int("unknown")` is different from a `KeyError` caused by an absent key, even if both arise inside an input-processing feature. The type helps you select a suitable `except`.

A narrow `try` is easier to understand. If parsing, calculation, and printing all sit inside one `try`, an `except ValueError` may catch a failure from an unrelated operation. Wrapping only `int(text)` makes the expected failure clear. `else` holds code that should run only after success. `finally` runs when leaving `try` whether the path succeeded or failed, so it is appropriate for resource cleanup. For files, `with` often expresses that lifetime more clearly. These clauses do more than arrange lines: they record a decision about each control-flow path.

## Raise when a correct result is impossible

A value can have the right type but break a rule. A score of `-1` converts with `int()`, but if scores must be nonnegative, `raise ValueError` with a useful message. Replacing it with `0` can disguise an invalid record as a real zero and corrupt a total. Raising gives the caller a choice: report the problem, skip a record, or stop the operation. A helper that does not know the file name or line number can let the exception travel to a caller with more context for a better message.

Catch only where you understand how to respond. `except: pass` makes an error disappear and may leave the program with partly updated state. With `text = "12"`, `int()` succeeds, so `else` prints `12`. With `"unknown"`, `ValueError` leads to `except` and skips `else`. If the operation raises a type other than `ValueError`, that handler does not catch it and a traceback appears. These paths show that `except` is conditional handling, not code executed after every `try`.

## Three common mistakes

The first mistake is catching the wrong exception type. Dividing by zero raises `ZeroDivisionError`; `except ValueError` cannot handle it:

```python
try:
    print(10 / 0)
except ValueError:
    print("bad value")
```

```text
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

If the divisor comes from data, handle the right type or check the divisor before division:

```python
try:
    print(10 / 0)
except ZeroDivisionError:
    print("cannot divide by zero")
```

```text
cannot divide by zero
```

The second mistake has no traceback: a bare `except:` turns every failure into `0`. Invalid input can no longer be distinguished from a real zero:

```python
def parse(text):
    try:
        return int(text)
    except:
        return 0
print(parse("bad"))
```

```text
0
```

At least catch the expected `ValueError` and return a distinct marker if the function's contract permits it:

```python
def parse(text):
    try:
        return int(text)
    except ValueError:
        return None
print(parse("bad"))
```

```text
None
```

The third case raises correctly, but no caller handles the exception. This is not a fault in `raise`; the traceback shows that the caller supplied a value that broke the rule:

```python
def discount(rate):
    if rate < 0:
        raise ValueError("rate must be nonnegative")
    return rate
print(discount(-1))
```

```text
Traceback (most recent call last):
ValueError: rate must be nonnegative
```

If the caller can ask for another input or report the error, catch it there:

```python
def discount(rate):
    if rate < 0:
        raise ValueError("rate must be nonnegative")
    return rate
try:
    print(discount(-1))
except ValueError:
    print("invalid rate")
```

```text
invalid rate
```

Do not wrap a long block in `except ValueError` merely to hide every failure. The more operations in `try`, the harder it is to know which one raised. Narrow `try` to the operation expected to fail and keep the success path in `else`.

## Limits of error handling

An uncaught exception travels through function calls. That is useful when a helper lacks the context needed to write a message for the user: a caller that knows the file name or line number can catch and add information. `finally` is useful for releasing resources, but it does not transform an invalid result into a valid one. In the next lesson, `with` will manage a file without requiring several handwritten cleanup paths.

If `text` is `None` rather than a string, `int(None)` raises `TypeError`, not `ValueError`. Catching only `ValueError` leaves a traceback that reveals a wrong input type. A program that intends to accept `None` needs a separate rule. With a very large file, catching and recording an error for each record lets other valid records continue; catching once around the entire file may stop processing early. Choose the scope of `try` based on the unit of data you want to accept or reject.

## Keep in mind

- An exception signals that an operation cannot finish normally; a traceback records the call path and final error.
- `try` contains the risky operation, `except` handles a matching type, and `else` runs on success.
- `raise` reports a broken rule; the caller decides whether to handle the error or let it travel.
- An overly broad `except` can hide bugs; a narrow `try` makes the source of failure clearer.
- `finally` runs on exit to perform cleanup, on both success and failure.
- A `ValueError` about invalid content differs from a `TypeError` about the wrong input type.

The next lesson reads a text file and uses `with` to manage the time during which it is open. If reading or parsing raises an exception, closing the file properly matters as much as choosing the right `except`.
