---
schema_version: 1
title: "Command-Line Arguments with argparse"
description: "Declare a required path and an option with a default."
---

# Command-Line Arguments with argparse

## Choose data without editing the program

Report users should not edit source just to change a daily input filename. Command-line arguments provide run-specific data when starting the program rather than through repeated interactive questions.

`argparse` parses arguments, offers help, and checks invocation structure. Describe the interface once, then read the parsed attributes.

```text
python report.py sales.csv --output result.json
                    │                 │
                    ▼                 ▼
              args.input_path    args.output
```

`input_path` is a required positional argument. `--output` is a named option defaulting to `report.json` when omitted.

The demonstration explicitly passes `["sales.csv"]` to `parse_args` so it does not consume the lesson runner's arguments. A real command uses `parse_args()` without that list to read the actual invocation.

## Follow one execution

```python
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("input_path")
parser.add_argument("--output", default="report.json")
args = parser.parse_args(["sales.csv"])
print(args.input_path)
print(args.output)
```

```text
sales.csv
report.json
```

The example gives the parser one token, sales.csv. With no --output, the default applies. Adding --output may.json changes the output path while keeping the input path.

## A supplied option replaces its default

Passing `--output` explicitly reveals which attribute changes. Supplying an argument list also makes parser behavior testable without starting a new terminal.

```python
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("input_path")
parser.add_argument("--output", default="report.json")
args = parser.parse_args(["sales.csv", "--output", "may.json"])
print(args.input_path)
print(args.output)
```

```text
sales.csv
may.json
```

Input stays `sales.csv` and output becomes `may.json`. Parsing performs no file access, so this interface check has no filesystem side effects.

## Parsing is only request intake

Accepting `sales.csv` does not establish that the file exists or contains valid data. Argument parsing chooses inputs; opening, validating, and calculating remain separate jobs.

`type=int` converts numeric options, but business constraints such as positive counts still need validation. Shell quotation marks keep paths containing spaces together as one argument before Python receives them.

## Make failures useful

`--help` explains usage. Missing required arguments and unknown options normally produce diagnostics and a nonzero exit status, which other tools can detect.

File errors should identify the failed operation and relevant path. Keep diagnostics distinguishable from valid report data.

A `main()` function called under the `__name__` guard lets tests import calculations without parsing arguments. The project connects this boundary to CSV input, record validation, and JSON output.
