---
schema_version: 1
title: "Text Files, pathlib, and with"
description: "Open a UTF-8 file and read it inside a with block."
---

# Text Files, pathlib, and with

Values in memory disappear when a program finishes. A file lets data persist beyond one run. Python does not treat a filename as file contents: `open()` creates a **file object** through which the program reads or writes.

## Bound the time a file stays open

A relative path is resolved from the process's working directory, not necessarily from the directory containing the `.py` file. The same script run from two directories may therefore search for `names.txt` in different places. If the file “exists on disk” but `open()` cannot find it, inspect the working directory and resulting path, then decide whether the caller should supply a path or the program should locate its own resource.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "names.txt"
    path.write_text("Alice\nBen\n", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        print(file.read().strip())
```

```text
Alice
Ben
```

`Path` represents a path. `write_text()` creates UTF-8 contents in a temporary file. `path.open()` returns a file object, and `file.read()` reads text from the current position to the end. `with` performs cleanup when its block ends, even if an exception occurs. `TemporaryDirectory` merely makes the example self-contained; the key point is that the inner `with` bounds how long the file is open.

`read()` does not remove the final newline; here `strip()` removes whitespace before printing. If every character in the file matters, do not call `strip()` by habit. Also distinguish reading mode from writing mode: opening a file for writing may replace its previous contents. Check the mode before running code on an important file.

In the exercise, a temporary file has already been created from input. Open it, read the exact text, and let `with` close it. If file reading raises an exception, inspect whether it concerns the path, encoding, or operation on the file object; those causes need different responses.

## A file object keeps a read position

`file.read()` reads from the current position to the end of the file. After the first read, the position is at the end, so a second `file.read()` usually returns an empty string; the file contents have not been erased. `seek(0)` can return to the beginning, but reading once as a stream is often simpler. `for line in file` iterates one line at a time without holding all contents in a large string. For a long file, reading everything versus iterating lines changes memory use.

A text file has two layers: bytes stored on disk and Python strings in the program. `encoding="utf-8"` tells Python how to decode bytes while reading and encode strings while writing. A wrong encoding can cause `UnicodeDecodeError` even when the path is correct and the file exists. A newline is a real character in the contents. `read().strip()` removes whitespace at both ends; if leading spaces matter, use a narrower operation such as `rstrip("\n")` or keep the text unchanged. Do not discard characters merely to make example output look tidy.

## The mode is a decision about data

The default mode reads text. Mode `"w"` writes and replaces old contents as soon as the file opens; `"a"` appends at the end; `"x"` only creates a new file and fails if one exists. If an old report must not be overwritten, `"x"` states that rule more clearly than `"w"`. If you mean to update an existing file, append only when you truly want to retain all preceding contents. Mode selection is not a minor step after the logic is written; it decides what happens to existing data.

`Path` describes a location but does not guarantee a file exists. `path.open()` attempts access and can raise `FileNotFoundError` or `PermissionError`. `with` ensures a successfully opened file is closed when the block ends; it does not repair a wrong path. If `read()` runs twice on the same file object, the second result is empty because of the read position; if the first read raises, `with` still closes the file because it manages the lifetime. These outcomes arise from separate mechanisms, so debugging requires knowing whether you are checking the read position or cleanup.
## Variation: two reads without returning to the start

A file object keeps a read position. The first call takes all text; the second reaches the end and returns an empty string:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("A\n", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        print(repr(file.read()))
        print(repr(file.read()))
        file.seek(0)
        print(repr(file.read()))
```

```text
'A\n'
''
'A\n'
```

`repr` exposes the real newline in the string. `seek(0)` resets the read position; the file has not been deleted or changed. With a large file, iterating over lines is often better than reading everything and starting over.

## Three errors to distinguish

**The path has no file.** A `Path` describes a location; it has not opened or created a file:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "missing.txt"
    path.read_text(encoding="utf-8")
```

```text
FileNotFoundError: [Errno 2] No such file or directory
```

Correct the path or create the file before reading. If absence is normal, `path.exists()` can help decide behavior, but disk state may change between checking and opening. Catch `FileNotFoundError` for reliable error handling.

**Using a file object after `with`.** The context has closed the file as intended:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("A", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        text = file.read()
    print(file.read())
```

```text
ValueError: I/O operation on closed file.
```

Use the saved `text` after the block or keep all operations needing the file object inside it. `with` manages the object's lifetime; it does not keep it open for later lines.

**Opening in `"w"` mode when you only meant to read.** Write mode replaces old content as soon as it opens:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("original", encoding="utf-8")
    with path.open("w", encoding="utf-8") as file:
        file.write("new")
    print(path.read_text(encoding="utf-8"))
```

```text
new
```

This raises no error, but `original` is gone. For reading, use the default mode or `"r"`. To add while keeping existing content, use `"a"` according to the contract. Choose a mode before operating on important data.

## Edge cases and limits

An empty file makes `read()` return `""`; this differs from `FileNotFoundError`. `strip()` removes leading and trailing whitespace, possibly meaningful data; use it only when that removal is intended. A relative path depends on the working directory. Text that is not UTF-8 may raise `UnicodeDecodeError` under `encoding="utf-8"`; know the source encoding instead of changing it at random. `with` closes a file even when the body raises, but does not establish that a write was valid for the business rule.

## Summary

- `Path` describes a path; `open` or `read_text` actually accesses a file.
- `with` limits a file object's lifetime and closes it on exit.
- `read()` advances to the end; `seek(0)` can return to the start.
- Choose read and write modes deliberately because `"w"` replaces old content.
- Distinguish empty files, absent files, and encoding errors.

The next lesson reads CSV records and validates columns before calculating.
