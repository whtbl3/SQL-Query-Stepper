---
schema_version: 1
title: "Virtual Environments with venv"
description: "Create an environment and verify which Python is running."
---

# Virtual Environments with venv

## The same source can run in different environments

Several projects may need different package versions, and a machine can have several Python installations. Installing everything together makes dependency behavior harder to predict.

A **virtual environment** gives a project a separate package installation environment under the default configuration. It is not a virtual machine or a security boundary; code retains the process's normal resource access.

This course uses the standard library, so no third-party packages are needed. Learning `venv` still helps identify the interpreter and prepares for later projects.

```text
Base Python installation
       ├── project A environment → A's packages
       └── project B environment → B's packages
```

`python -m venv .venv` runs the `venv` module with the selected interpreter. Use `python3` or `py -3.12` instead if that selects the intended installation. The environment is created from that Python; it does not automatically fetch an arbitrary version.

## Follow one execution

```python
import sys
print("Environment check")
print("virtual" if sys.prefix != sys.base_prefix else "base")
```

```text
Environment check
base
```

The creation command places an interpreter in .venv. Calling its path directly makes the selection explicit. Activation is a convenient way to prioritize that path in subsequent terminal commands.

## Check the selected interpreter

Run this check using the base interpreter and the environment interpreter to compare them. It prints no personal path. The shown output corresponds to the base interpreter.

```python
import sys
is_virtual = sys.prefix != sys.base_prefix
print(is_virtual)
```

```text
False
```

`False` is correct for the base interpreter; a normal venv gives `True`. A prompt label is a hint, but asking the running program confirms the actual selection, including editor/terminal mismatches.

## Activation changes command lookup

On macOS/Linux with bash, activation commonly uses `source .venv/bin/activate`. Windows PowerShell uses `.venv\Scripts\Activate.ps1`, subject to local execution policy. Activation primarily makes the terminal find environment commands first.

You may instead call `.venv/bin/python` or `.venv\Scripts\python.exe` directly. This explicitly selects the interpreter. `python -m pip` associates package installation with that interpreter.

## Interpreting the environment check

`sys.prefix` and `sys.base_prefix` normally differ inside a virtual environment. The demonstration prints `virtual` there and `base` under the base interpreter. Both are valid depending on where it runs. `sys.executable` reports the executable path.

A `.venv` directory depends on its machine and environment. Recreate it rather than distributing it as source. Share the program, target Python version, and dependency specification instead.

Knowing the environment separates program defects from interpreter-selection problems. Next we handle execution errors deliberately.
