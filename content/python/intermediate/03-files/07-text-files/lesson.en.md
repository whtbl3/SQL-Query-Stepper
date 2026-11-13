---
schema_version: 1
title: "Text Files, pathlib, and with"
description: "Open a UTF-8 file and read it inside a with block."
---

# Text Files, pathlib, and with

## Data must outlive the program

An in-memory list disappears when execution ends. Keeping participant names for tomorrow or exchanging data requires files. That adds questions about location, text encoding, and closing resources.

`pathlib.Path` represents a path. `Path(directory) / "players.txt"` joins a child name without manually choosing platform separators. Here `/` is an operation on path objects, not numeric division.

```text
Path → open file → readable file object
                         ↓
                   use inside with
                         ↓
                   close on exit
```

`with` manages the resource lifecycle. The file is closed when the body finishes, including when an exception leaves it.

`TemporaryDirectory` keeps this demonstration self-cleaning. In an application, a chosen path such as `Path("players.txt")` can retain the data until it is changed or removed.

## Follow one execution

```python
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as directory:
    path = Path(directory) / "players.txt"
    path.write_text("An\nBình", encoding="utf-8")
    with path.open(encoding="utf-8") as source:
        print(source.read())
```

```text
An
Bình
```

The temporary directory supplies a small file. The inner with opens it, read returns text, and print shows two names. Leaving the inner block closes the file. Leaving the outer block cleans up the directory.

## Writing can replace existing content

`write_text` does not preserve previous contents. A temporary directory makes two writes to the same path safe to observe.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "note.txt"
    path.write_text("first", encoding="utf-8")
    path.write_text("second", encoding="utf-8")
    print(path.read_text(encoding="utf-8"))
```

```text
second
```

Only `second` remains. No error occurs because replacement is intended behavior. Appending a log requires append mode; verification must consider whether earlier data should survive.

## Reading what was written

`write_text()` writes and closes the file, replacing existing contents. `\n` in the sample string represents a newline. Explicit UTF-8 encoding keeps conversion between Python text and file bytes consistent, including Vietnamese names.

`path.open()` defaults to text reading. `source.read()` reads all remaining content. Large files can instead be traversed with `for line in source`; lines usually retain their newline, and cleaning must preserve meaningful data.

## Relative to which directory?

`Path("players.txt")` is relative to the process's working directory, not automatically to the source file's directory. Running from elsewhere can select a different file or raise `FileNotFoundError`.

Mode `"w"` replaces contents, `"a"` appends, and `"r"` reads. The wrong mode can destroy old contents without raising an error. Temporary fixtures make this behavior clear without risking existing data.

Persistent text still needs structure when records have multiple fields. CSV explains why splitting on every comma is insufficient.
