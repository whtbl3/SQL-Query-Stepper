---
schema_version: 1
title: "Command-Line Arguments with argparse"
description: "Declare a required path and an option with a default."
---

# Command-Line Arguments with argparse

`input()` receives data while a program is running. **Command-line arguments** arrive when the program starts. The `argparse` module declares accepted arguments, converts types, and creates messages for invalid calls.

## Declare the interface before using values

An option name is part of a public interface. If others invoke a script with `--output`, changing it to `--out` can break their workflow. A default is observable too: omitting the option makes the program choose `"report.json"`. Before changing a default, consider which file gets written and whether callers rely on the old name. In CLI tests, check both an explicit option and the default case.

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["Maya", "--repeat", "2"])
for _ in range(args.repeat):
    print(f"Hello, {args.name}")
```

```text
Hello, Maya
Hello, Maya
```

`name` is positional. `--repeat` is optional with a default of 1; `type=int` tells `argparse` to convert its text to an integer. Here the list passed to `parse_args()` simulates command-line arguments so the example runs on its own. A real command-line program calls `parse_args()` without an argument to read `sys.argv`.

If someone supplies `--repeat many`, the parser reports a conversion error before the loop runs. But `type=int` does not forbid negative numbers. If your program requires `repeat >= 0`, check that after parsing or define a validating type.

A good CLI has a clear interface: which arguments are required, which options have defaults, and which errors are reported early. Keep parsing separate from core processing so the same logic can be called from tests or other modules without depending on the command line.

## The argument parser sits at the program boundary

When a script runs, the shell supplies arguments as text. `argparse` reads that text according to the interface you declare. A positional argument such as `name` must be present; an option such as `--repeat` can be omitted to use its default. `type=int` makes the parser convert the string to an integer before returning `args`, so the loop receives a number without calling `int()` itself. Conversion only proves the text has integer form, however. `-2` is still an integer even if a negative repetition count violates the program's intent. After parsing, program validation must check rules such as `repeat >= 0`.

Calling `parse_args(["Maya", "--repeat", "2"])` simulates the tokens after the program name. In a real script, `parse_args()` takes them from `sys.argv`. An explicit list gives the example fixed input, making it runnable in a lesson and letting tests check the parser without relying on the student's terminal. `argparse` also builds help and error messages from declarations; an unknown option or missing positional argument fails before the main logic runs. A CLI is a contract with the script's user, not just a way to fetch strings.

## Keep processing apart from the interface

An easy-to-test structure has a processing function that receives validated Python data, while a CLI function parses, calls processing, and presents the result. If processing itself calls `parse_args()`, every test must simulate a command line; if it prints, tests must capture output instead of comparing a return value. Separation need not mean many files. Even in one file, `make_greeting(name, repeat)` can return data while `main()` handles arguments and printing. A main guard calls `main()` during direct execution but not when a test imports the module.

With the sample input, `args.repeat` is integer 2, so the `for` loop prints two lines. Without `--repeat`, default 1 prints one line. With `--repeat many`, the parser cannot create `args` because `"many"` cannot become an integer; the loop never runs. With `--repeat -2`, the parser accepts `-2` but `range(-2)` makes no iterations, usually a silent design error. Explicit validation should reject the negative value and say why.
## Variation: omit an option and use its default

`parse_args` takes a fixed list for this example, but defaults work as when a caller omits an option in the terminal:

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["Maya"])
print(args.name, args.repeat)
```

```text
Maya 1
```

`name` remains required; only `--repeat` may be omitted. After parsing, `args.repeat` is an integer, although the default 1 was supplied as an integer rather than text. Option names and defaults are part of a script's interface.

## Three command-line boundary errors

**Missing a positional argument.** The parser stops the call before processing logic runs. Here stderr is captured so only a stable exit code is displayed:

```python
import argparse
from contextlib import redirect_stderr
from io import StringIO

parser = argparse.ArgumentParser()
parser.add_argument("name")
with redirect_stderr(StringIO()):
    try:
        parser.parse_args([])
    except SystemExit as error:
        print("exit", error.code)
```

```text
exit 2
```

Supply a name, such as `parse_args(["Maya"])`. In a real CLI, argparse prints usage and a message naming the missing argument to stderr; exit code 2 indicates invocation error.

**Misspelling an option name.** An undeclared option is rejected too:

```python
import argparse
from contextlib import redirect_stderr
from io import StringIO

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
with redirect_stderr(StringIO()):
    try:
        parser.parse_args(["Maya", "--repeet", "2"])
    except SystemExit as error:
        print("exit", error.code)
```

```text
exit 2
```

Correct `--repeet` to `--repeat`. Changing an established option without a migration plan likewise breaks existing calls to a script.

**Assuming `type=int` checks every rule.** A negative number is still a valid integer to the parser:

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["--repeat", "-2"])
print(args.repeat, len(list(range(args.repeat))))
```

```text
-2 0
```

If repeat count must be nonnegative, check `if args.repeat < 0: parser.error("repeat must be nonnegative")` after parsing. Do not allow `range(-2)` to produce zero turns silently and treat that input as valid.

## Edge cases and CLI design

`--repeat 0` might be valid if it means print no greetings; `--repeat -1` should be rejected when the contract forbids negatives. `--repeat many` fails `type=int`. A positional argument containing spaces must be quoted in the shell to arrive in Python as one token; that shell step happens before `argparse`. In a test, `parse_args([...])` simulates already separated tokens, so do not include shell quote characters in the string. Keep parsing in `main()` and processing in a function accepting Python data, allowing calculation tests without a fake terminal.

## Summary

- `argparse` declares positional arguments, options, types, and defaults.
- `parse_args([...])` tests a CLI with fixed input; `parse_args()` reads the real command line.
- The parser checks syntax and conversion; rules such as nonnegativity need separate validation.
- Missing arguments or unknown options stop the CLI before core logic.
- Keep names and defaults stable because callers may depend on them.

The next project connects a CLI, CSV parsing, validation, and JSON output in a sales report.
