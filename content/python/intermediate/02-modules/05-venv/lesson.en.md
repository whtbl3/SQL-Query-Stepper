---
schema_version: 1
title: "Virtual Environments with venv"
description: "Create an environment and verify which Python is running."
---

# Virtual Environments with venv

You reopen an older project and get `ModuleNotFoundError` even though you installed the package yesterday. Installing it again into whichever Python the terminal currently uses may make the error disappear for a while, but another project can then pick up that new version and break. The real questions are often “which Python is running?” and “which Python received the package?” A virtual environment gives each project its own installation space so those questions have clear answers.

A Python installation includes an interpreter and packages installed for it. Two projects may need different packages or versions. A **virtual environment**, usually called a `venv`, creates a separate installation space for a project without changing the base Python packages.

## Model: interpreter and package area

An **interpreter** is the program that runs Python code. The **base interpreter** is the Python used to create a venv; the environment has its own interpreter and package area. Creating a `.venv` directory on disk does not automatically switch every terminal to that interpreter. Selecting it is a separate step, through shell activation or an editor setting.

```text
Project A → .venv A → Python A → packages A
Project B → .venv B → Python B → packages B
                      ↑
              may share one base Python
```

In a project terminal, `python -m venv .venv` tells the current Python to run its `venv` module and create an environment in `.venv`. It is a terminal command, not a Python line to put in `lesson.py`. Once the venv interpreter is selected, `python -m pip` runs pip with that exact interpreter. The install command and run command then have the same target; a standalone `pip` command may point elsewhere.

## What changes when a venv is activated?

After activation, the shell can make the `python` command point to the environment's interpreter. The project still runs Python code; what changes is the interpreter and where it finds packages. `sys.prefix` and `sys.base_prefix` reveal the relationship:

The standard library comes with base Python and is generally still available inside a venv; the main separation concerns additionally installed packages. A venv also does not freeze the Python version itself. If a project requires a particular Python version, declare that alongside dependencies. Two venvs made from different Python versions may have different behavior or package compatibility even if both directories are named `.venv`.

```python
import sys
print(sys.prefix == sys.base_prefix)
```

With an ordinary base interpreter, the expression is usually `True`. In a venv, `sys.prefix` points to the separate environment while `sys.base_prefix` points to base Python, so it is `False`. Understand that relationship rather than memorizing a path.

The output of the code above depends on the interpreter being used, so do not memorize one fixed result. To trace the rule with deterministic data, compare two sample path pairs:

```python
def same_environment(current, base):
    return current == base

print(same_environment("python", "python"))
print(same_environment("project/.venv", "python"))
```

```text
True
False
```

The first call compares identical strings, modeling a base interpreter. The second has a current prefix different from the base prefix, modeling a venv. In a real Python process, those values come from `sys.prefix` and `sys.base_prefix` rather than strings you type. The exact paths differ by machine, but equal versus different is the information we need.

| Situation | `current == base` | Interpretation |
| --- | --- | --- |
| Ordinary base Python | `True` | Using the base interpreter |
| Interpreter in a venv | `False` | Current prefix differs from base |

On a personal computer, `python -m venv .venv` creates an environment. Activation depends on the shell and operating system. If a package seems installed but cannot be imported, check **which interpreter is running** and **which environment received the package**. The `python` command in a terminal may not refer to the interpreter you expect.

On your own machine, try the steps in order: create the venv, select its interpreter, then inspect it. On macOS/Linux, a shell commonly uses `source .venv/bin/activate`; on Windows, the activation script depends on PowerShell or Command Prompt. You can also invoke the interpreter inside `.venv` directly without activating it. After selecting it, run `python -c "import sys; print(sys.executable)"` to see the actual path before installing packages. Do not enter these terminal commands in the website exercise's Run box.

One variation is opening the same project in an editor: the terminal can have an active venv while the editor's Run button still uses base Python. Another is opening a new terminal without activation; `python` may resolve elsewhere. Different observations are not contradictory. Each process starts under one concrete interpreter. Inspect that process, not just the project directory's name.

A venv does not automatically make code safer or isolate projects into separate processes. It mainly separates installed packages. The website exercise checks how to interpret `prefix` and `base_prefix`; you can create a real venv locally when starting a project.

`sys.prefix`, `sys.base_prefix`, and `sys.executable` are strings. We can check their *types* with deterministic output on CPython 3.12 even though the path contents vary by machine:

```python
import sys
print(type(sys.prefix).__name__)
print(type(sys.base_prefix).__name__)
print(type(sys.executable).__name__)
```

```text
str
str
str
```

When reporting an environment problem, the real path in `sys.executable` is more useful than “I activated it.” It tells someone else which interpreter actually ran the code. A path itself should not become expected output in an automatic exercise because machines differ.

## One command name, several interpreters

A terminal resolves `python` through shell configuration and path order. An editor or notebook may use a separately chosen interpreter. Thus the same project opened in two places can run under two Python installations. Activating a venv usually puts its command directory earlier in the shell search path. It changes where `python` and `pip` point in that shell; it does not edit code. Closing the terminal, opening another one, or changing the editor interpreter can change the selection.

To investigate an import error, start with the running process. `sys.executable` gives the interpreter path; `sys.prefix` identifies its environment. Calling `python -m pip` runs pip with that selected interpreter, reducing the chance that a standalone `pip` command points to another Python. If package installation succeeds but import still fails, compare the interpreter used to install with the one used to run. Repeated installs into base Python do not make a package appear in a project's venv.

## A venv separates packages, not dependency declarations

A venv contains a separate package area, but does not itself create a description of the project's dependencies. To let someone else rebuild the environment, the project needs a declaration of packages and suitable versions for its management tool. The `.venv` directory is usually not shared through Git: it contains executables, paths, and packages tied to the machine that created it. Others should build their own venv from the dependency description rather than copy your directory.

Distinguish three operations: create the venv, select its interpreter, and install packages into that interpreter. A venv on disk does not mean the terminal uses it; an activated venv does not mean the required package is installed. When `sys.prefix == sys.base_prefix` is `False`, the interpreter is in a venv; when it is `True` on an ordinary base Python, it is not. This result is explained by where the interpreter looks for packages, not by the project directory's name. If the editor and terminal give different results, inspect the interpreter choice in each place.

## Three errors while checking an environment

First, forgetting to import `sys` before reading its attribute:

```python
print(sys.prefix)
```

```text
Traceback (most recent call last):
NameError: name 'sys' is not defined. Did you forget to import 'sys'?
```

Import the module and then read the attribute:

```python
import sys
print(type(sys.prefix).__name__)
```

```text
str
```

Second, calling `sys.prefix` as if it were a function. It is a path string, so it takes no call parentheses:

```python
import sys
print(sys.prefix())
```

```text
Traceback (most recent call last):
TypeError: 'str' object is not callable
```

Read the string directly; here we print its type to keep the output independent of the machine:

```python
import sys
print(type(sys.prefix).__name__)
```

```text
str
```

Third, writing `baseprefix` instead of `base_prefix`. The underscore is part of the attribute name:

```python
import sys
print(sys.baseprefix)
```

```text
Traceback (most recent call last):
AttributeError: module 'sys' has no attribute 'baseprefix'. Did you mean: 'base_prefix'?
```

Use the correct name and check its type:

```python
import sys
print(type(sys.base_prefix).__name__)
```

```text
str
```

These code errors differ from choosing the wrong interpreter. If code reads `sys.prefix` correctly but a package still cannot be imported, inspect `sys.executable` and which Python ran the install command. Fixing an attribute spelling cannot install a package in the right environment; creating another venv cannot fix a `NameError` caused by forgetting `import sys`.

## Limits of a venv

A venv is not a security container: code inside it still has the permissions of the running process. It also does not force a different editor or terminal to select the same interpreter. A `.venv` directory is made for one machine and is usually not transferred intact to another; share a dependency declaration and create a fresh venv there. Even if a project uses only the standard library and has no competing package versions, a venv can make its environment explicit, but it does not change Python syntax.

A project can have several valid environments, such as testing and production. Do not decide where code runs from the directory name `.venv` alone. The reliable evidence is the interpreter and prefixes reported by the running process. If base Python itself is managed by another environment tool, interpret the prefix relationship alongside that tool's documentation rather than treating one comparison as a description of the entire setup.

## Takeaways

- A venv separates a project's package installation area; creating it and selecting its interpreter are separate actions.
- `python -m venv .venv` is a terminal command that runs the `venv` module with the current Python.
- `sys.executable` identifies the actual interpreter; `sys.prefix` and `sys.base_prefix` describe the environment relationship.
- In an ordinary venv, current prefix differs from base prefix; under base Python they are normally equal.
- `python -m pip` makes pip follow the selected interpreter; a standalone `pip` may point elsewhere.
- Do not share the entire `.venv` directory as a dependency declaration or treat a venv as a security sandbox.

Next, we will use exceptions to handle cases where code cannot continue along its normal path. A failed import or a misspelled attribute is a useful starting point for reading a traceback: the error tells you what failed, while finding the cause requires knowing the environment that ran it.
