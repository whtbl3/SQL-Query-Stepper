---
schema_version: 1
title: "Running Python and Reading Error Messages"
description: "Run a Python file and locate the error type, file, and line."
---

# Running Python and Reading Error Messages

At the `>>>` prompt, Python processes what you enter one line at a time. A **script** collects code in a `.py` file so you can save and run it again. When running a script, Python processes statements from top to bottom. A name must be bound to an object before the program reads it.

Imagine you tried a score calculation in the REPL and want to repeat the same steps tomorrow. If you keep the commands only in memory, you must type them again and may change their order. A `.py` file keeps the statements together as a program you can reread, edit, and run many times. Learning to run a script therefore means learning to see **execution order**, as well as learning a terminal command.

## From source file to output

The file `scores.py` contains the program's text. The **interpreter** reads it, understands each statement, and executes them in order. Only statements asking to display something create terminal output:

```text
scores.py → Python interpreter → statement 1 → statement 2 → ... → output
```

The terminal command `python scores.py` chooses the file to run; it is not a Python statement written *inside* the file. On some machines, the command is named `python3` or `py`. The same file can produce a new result after an edit, but only after you save it and run it again.

```python
score = 12
bonus = 3
new_score = score + bonus
print(new_score)
```

```text
15
```

Save this code as `scores.py` and run `python scores.py` in a terminal. That command gives the file to the Python interpreter. `print()` produces the output line; assignments do not display values automatically as expressions entered at the REPL may do.

| Statement just run | `score` | `bonus` | `new_score` | Output |
| --- | ---: | ---: | ---: | --- |
| `score = 12` | 12 | not yet | not yet | none |
| `bonus = 3` | 12 | 3 | not yet | none |
| `new_score = score + bonus` | 12 | 3 | 15 | none |
| `print(new_score)` | 12 | 3 | 15 | `15` |

The table traces the script. On line three, Python reads the two existing names and binds `new_score` to the result. Line four finally displays it. If you swap the last two lines, `print(new_score)` runs while the name has no value and the program stops. Python does not look ahead to infer your intention.

## REPL and script serve different purposes

In the REPL, an expression entered directly is usually displayed to support quick exploration. A script executes the entire file and displays something only when the code requests it, for example through `print()`. A bare `score + bonus` at the end of `scores.py` performs a calculation but produces no intended output line. If you need to see the result when running the file, print the expression or assign it to a name and print that name.

Try a small variation: an expression is calculated but does not change `score` and does not print its result in a script.

```python
score = 7
score + 2
print(score)
```

```text
7
```

Change the middle line to `score = score + 2`, and the output becomes `9`: the added assignment redirects the name to the result. A second variation has only two `print()` calls to make their order plain:

```python
print("start")
print("end")
```

```text
start
end
```

The script does not combine or reverse these output lines. To display `end` first, you must change the order of statements in the file.

## Run the intended file

Depending on your machine, the command may be `python scores.py`, `python3 scores.py`, or `py scores.py`. What matters is that the interpreter runs the file you saved. If output still resembles an older version, check whether you saved your edits and whether the terminal is using the intended path. A script can run successfully while producing the wrong result because it was the wrong copy.

## Read three errors in a script

A **traceback** is a message showing where a program stopped because of an error. In a short script, start at the last line to learn the exception type, then look upward for the file, line number, and related statement. Do not change everything at once: choose one cause you can check, fix it, save the file, and run it again.

The first mistake is reading a name too early:

```python
print(total)
total = 5
```

```text
NameError: name 'total' is not defined
```

Although `total = 5` appears in the file, Python has not reached it. Put `total = 5` before `print(total)`. If the script is in `scores.py`, the traceback also names that file and the `print(total)` line. The line shows where Python *detected* the problem; the cause is statement order.

The second mistake occurs before the program runs because Python cannot understand the source:

```python
print("ready"
```

```text
SyntaxError: '(' was never closed
```

Add `)` to make `print("ready")`. Nothing displays `ready` before that fix, because Python has not formed a complete function call.

The third mistake has valid syntax but asks for an operation the objects do not support:

```python
score = 7
print(score + "2")
```

```text
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

`score` is an integer, while `"2"` is a string. To add numbers, write `print(score + 2)`. If you only want text beside the number, `print("Score:", score)` is a different call. The traceback helps distinguish a type problem from a misspelled name.

## Boundaries of rerunning

Every time you run `python scores.py`, the script starts at its first line again. Names created during a previous run do not automatically survive into the next. A script without `print()` can finish without displaying anything, as can an empty file. If the terminal says it cannot find the file, the interpreter has not even read the source: check your path and current directory before editing Python code. If it runs but prints something unexpected, confirm that you saved and ran the correct copy.

## Run again after a fix

Editing the source file does not change an earlier run. Run the script again and inspect its new output. The practice task deliberately uses a wrong name in its final print statement; trace the earlier assignments to identify the right one.

## Take to the terminal

- A script is a `.py` file that keeps statements for repeated runs; the terminal command selects it for the interpreter.
- Python runs statements in order; assignment must precede the use of a name.
- In a script, a bare expression does not display itself; use `print()` when output is needed.
- Read a traceback from its exception type at the end, then inspect the file, line, and state before the error.
- Fix one cause, save the file, and rerun to check the result.

The next lesson introduces numbers and the calculations these scripts can perform. As you read a new operation, you will still trace names and output in the same order used here.
