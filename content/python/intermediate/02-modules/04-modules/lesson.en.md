---
schema_version: 1
title: "Modules, import, and __main__"
description: "Separate the entry point from reusable logic."
---

# Modules, import, and __main__

## When one file has too many roles

Functions separate tasks, but keeping every definition, sample, and startup command in one file still makes reuse awkward. Another report may need a scoring function without running its demonstration.

A Python file can act as a **module**. Save `award` in `scoring.py`; another file can use `import scoring` and call `scoring.award(10)`. The prefix reveals the function's origin.

Importing normally executes module-level code on first load in that process. An unguarded top-level print can therefore run during import. Reusable definitions need separation from direct-execution demonstrations.

```text
Run scoring.py directly
__name__ is "__main__" → run demonstration

Import scoring from another file
__name__ is "scoring" → use definitions, skip guarded demonstration
```

The execution environment supplies `__name__`. The guard lets one file support both uses.

## Follow one execution

```python
def award(score):
    return score + 5

if __name__ == "__main__":
    print(award(10))
```

```text
15
```

When run directly, the condition is true and 15 appears. On import, Python still runs the module-level statements needed to define the function, then skips the body of the main guard.

## Call a standard module through its name

Keeping the module prefix makes an imported function's origin visible. The built-in `math` module needs no extra file, and `main` separates startup work.

```python
import math

def main():
    print(math.sqrt(81))

if __name__ == "__main__":
    main()
```

```text
9.0
```

`math.sqrt` returns the square root as 9.0. The prefix identifies its source. Importing this file still defines `main` but skips the guarded call. The mathematical function is only a small organization example.

## The guard preserves reusable definitions

`def award` sits outside the guard and creates the function in both execution modes. Only the demonstration call is guarded. Putting the definition itself inside would remove the expected interface during import.

Larger scripts often put startup work in `main()` and call it under the guard. Temporary startup names then stay local rather than filling module scope.

## Names and paths affect import

`import scoring` uses the module name without `.py`. Python searches the active module search path. Two neighboring files are a simple starting point; larger projects need a deliberate package structure.

Avoid naming your files `json.py` or `csv.py` when you need those standard modules. Your file can shadow the expected module. Wildcard imports also obscure where names originate.

Normal imports reuse a module already loaded in the current process rather than rerunning its file at every import statement. Restarting the program after editing loads it in a new process. Next we identify which Python environment is running that program.
