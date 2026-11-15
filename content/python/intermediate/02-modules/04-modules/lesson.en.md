---
schema_version: 1
title: "Modules, import, and __main__"
description: "Separate the entry point from reusable logic."
---

# Modules, import, and __main__

You write a function that builds a heading for a report. A few days later, three scripts need the same heading rule. Copying the function into all three files seems quick, but changing the capitalization rule now requires finding and editing three copies. Miss one, and reports disagree. Putting the function in one file and importing it elsewhere lets you change one definition and trace where a call obtains it.

As code grows, one file should not carry every definition. Python treats each `.py` file as a **module**. A module gives related functions, classes, and names a home, and `import` lets another file use them.

## A module is an object with a namespace

When Python loads `labels.py`, it creates a module object and runs the file's top-level lines to create names in it. A **namespace** is where those names are bound. Read `labels.heading` as “the `heading` attribute of the `labels` module object,” not as a function that appeared automatically in the current file.

```text
labels.py → module object labels → attribute heading → function object
main.py   → name labels ────────────┘
```

`import labels` binds the module object to `labels` in the current file. `from labels import heading` instead binds the function object directly to `heading` here. The dot in `labels.heading(...)` helps a reader find the source. Rebinding the current file's `heading` after the second form does not automatically change the original module's `labels.heading` attribute.

## Import creates a namespace

Suppose `labels.py` contains:

Modules let two functions with the same name in separate files coexist. `labels.heading` and `reports.heading` can both exist because they are attributes of different module objects. While reading code, a module prefix provides a clue: it does more than lengthen a name; it tells you which part of the program owns the definition. That makes namespaces useful even before a project has many packages.

```python
def heading(title):
    return title.upper()
```

Another file can write:

```python
import labels
print(labels.heading("new arrivals"))
```

```text
NEW ARRIVALS
```

`import labels` loads the module and binds it to the name `labels`. `labels.heading` shows where `heading` came from. `from labels import heading` also works, but a qualified name can make its origin easier to follow when several modules are involved.

Trace the two files in order. Python starts in `main.py`, reaches `import labels`, and finds `labels.py`. It executes `def heading...` to create a function in `labels`' namespace, then returns to `main.py`. The final line reads `labels.heading`, passes `"new arrivals"`, and prints the returned string. If `main.py` imports `labels` again in the same process, Python normally reuses the stored module object instead of executing the entire file again.

| Code | Where is the name bound? | Value |
| --- | --- | --- |
| `def heading...` in `labels.py` | `labels` module | function |
| `import labels` in `main.py` | `main` module | module object |
| `labels.heading(...)` | attribute read from `labels` | returned string |

The first import may **execute top-level code** in a module. If a file will also be imported, do not put an action meant only for direct execution at top level. Place it under a main guard:

```python
if __name__ == "__main__":
    print(heading("new arrivals"))
```

When `labels.py` runs directly, `__name__` is `"__main__"` and this block runs. When imported, `__name__` is the module name, so the block is skipped. `heading` is still defined and available to other files.

Try two variations in how the file runs. Put `print("loaded")` at the top level of `labels.py` and the first import prints `loaded` before `main.py`'s output. Move that line under the main guard and import only defines the function, while running `labels.py` directly prints `loaded`. Replace `import labels` with `from labels import heading` and the current file's call becomes `heading("new arrivals")`, still producing `NEW ARRIVALS`. Each variation changes one factor: execution timing or where a name is bound.

A module is more than a way to split a large file. It is a **namespace**: `labels.heading` is a name attached to a module object. When a call fails, read the traceback with its filenames and module names to follow the execution path.

## Two import forms, two binding locations

After `import labels`, the name `labels` refers to a module object; `heading` lives in that module's namespace. After `from labels import heading`, Python also binds `heading` in the importing module. Both forms can call the same function, but the second loses the prefix at the call site. If you then write `heading = "Title"` in the current file, you only rebind its local module name; the function still exists at `labels.heading`. This resembles the scope lesson: import binds a name in one location, while a dot selects an attribute from a particular object.

Import also has a timing rule. On the first import in a process, Python executes top-level module code to create functions, classes, and other names. The loaded module is kept in `sys.modules`; an ordinary later import reuses that module object rather than starting again. Do not “import once more” to refresh data. If a file opens another file, prints text, or runs a CLI at module level, any code that merely wants one function triggers that operation. A main guard keeps program execution at a deliberate entry point.

## Find the intended module

Python searches paths associated with the running interpreter, including the code directory and installed package locations. A project file named `json.py` can shadow the standard `json` module. If `import json` behaves oddly, check project filenames first. Likewise, a missing package can mean you are using another venv interpreter. `module.__file__` often shows where the loaded file came from, while `sys.executable` identifies the running Python. These clues locate the cause more precisely than repeated installation attempts.

Another failure is a **circular import**: A imports B at module level while B imports A before A has finished defining the names B needs. The error may say a module is “partially initialized”. Moving shared behavior to a third module or reversing a dependency is usually clearer than adding imports in more places. As you split code into modules, ask what each file owns and which other files it may know about. If a call such as `labels.heading(...)` lets you trace its definition and import path, the structure is readable enough.

## Three common errors

First, a misspelled module name fails lookup. `math` is in the standard library; `maths` is not its name:

```python
import maths
print(maths.sqrt(9))
```

```text
Traceback (most recent call last):
ModuleNotFoundError: No module named 'maths'
```

Correct the imported name and keep the module prefix in the call:

```python
import math
print(math.sqrt(9))
```

```text
3.0
```

Second, importing a module does not make one of its functions a bare name in the current file. `import math` binds only `math`:

```python
import math
print(sqrt(9))
```

```text
Traceback (most recent call last):
NameError: name 'sqrt' is not defined
```

Use `math.sqrt` to show which module supplies the function:

```python
import math
print(math.sqrt(9))
```

```text
3.0
```

Third, forgetting the colon after the main guard is a syntax error. Python has not run any function yet:

```python
if __name__ == "__main__"
    print("direct")
```

```text
Traceback (most recent call last):
SyntaxError: expected ':'
```

Add `:` and indent the direct-execution action inside the block:

```python
if __name__ == "__main__":
    print("direct")
```

```text
direct
```

A `ModuleNotFoundError` does not automatically mean you need to install a package. Check spelling, project filenames, and the running interpreter first. For `NameError` after an import, ask which names that import form actually bound in the current file.

## Limits and design choices

Import does not copy source code into a new file. It creates or reuses a module object in the current process. A mutable name at module level can therefore be shared state visible in several places. If you need a fresh value for each call, create it inside a function rather than relying on another import. In a large module, top-level code can also make the first import slow or cause side effects; keep that level mostly for definitions and simple configuration.

A project file named `json.py` can shadow the standard `json` module. A circular import can expose a module before it has finished creating an attribute another module needs. These are structural problems: rename the file or change dependency direction before adding more imports. `module.__file__` tells you which file was actually loaded; `sys.executable` tells you the interpreter. The next lesson explains why a virtual environment's interpreter affects where Python searches for packages.

## Takeaways

- Each `.py` file can be a module with its own namespace of names.
- `import module` binds a module object; `from module import name` binds a name taken from it.
- The first import runs top-level code, so avoid CLI actions or output outside a main guard.
- A main guard runs only when the file is executed directly with `__name__ == "__main__"`.
- An ordinary later import reuses an already loaded module in the same process.
- When import fails, check filenames, spelling, and the interpreter before restructuring the project.

Next, we will place a project in a virtual environment so it uses the intended interpreter and dependencies. The module lookup process you just learned explains why the wrong environment can lead to the wrong import.
