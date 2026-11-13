---
schema_version: 1
title: "Reading Configuration and Writing JSON"
description: "Convert between JSON text and Python objects."
---

# Reading Configuration and Writing JSON

## When data is not a flat table

Configuration may contain a report name, a switch, and a list of scores. Flattening all of it into uniform rows obscures which fields contain collections or nested information.

**JSON** is a data-interchange format with objects, arrays, strings, numbers, Booleans, and null. Python's `json` module maps these to objects such as dictionaries, lists, strings, Booleans, and `None`.

```text
JSON text
'{"scores": [10, 5]}'
           ↓ json.loads
Python dictionary containing a list
           ↓ calculation
Report dictionary
           ↓ json.dumps
JSON text for storage or transmission
```

`loads` reads a string and `dumps` returns a string; neither opens a file. `load` and `dump` work with supplied file objects.

JSON resembles some Python literals but is a separate format. It uses double-quoted strings and lowercase `true`, `false`, and `null`.

## Follow one execution

```python
import json
config = json.loads('{"scores": [10, 5]}')
report = {"count": len(config["scores"]), "total": sum(config["scores"])}
print(json.dumps(report, sort_keys=True))
```

```text
{"count": 2, "total": 15}
```

First, loads produces a dict containing a scores list. Python counts two entries and totals them to 15. Finally, dumps writes the results as JSON for the receiver to read by key.

## Serialization changes representation

A dictionary can become JSON text and then be parsed again. Separate names make the representation boundary visible.

```python
import json
report = {"ready": True, "scores": [10, 5]}
text = json.dumps(report, sort_keys=True)
restored = json.loads(text)
print(text)
print(restored == report)
```

```text
{"ready": true, "scores": [10, 5]}
True
```

JSON spells the Boolean `true`, while Python uses `True`. The round trip preserves this example's values. It does not imply every Python object, custom instance, or tuple preserves its type and meaning automatically.

## Valid JSON is not necessarily valid application data

The example assumes `scores` exists, contains a list, and holds suitable numbers. `{"scores": "hello"}` is valid JSON but breaks those assumptions. Validate shape and types before calculation.

Malformed JSON raises `JSONDecodeError`. Missing fields in parsed data may lead to `KeyError`. Distinguish these because their remedies differ.

## Data versus presentation

`sort_keys=True` makes serialized key order stable for comparison without changing report meaning. `indent=2` improves readability. `ensure_ascii=False` retains Unicode characters directly; file output still needs a suitable encoding.

Never use `eval()` as a JSON parser. Data should be parsed, not executed. Custom class instances also require an explicit representation using supported data types.

JSON carries data beyond a program run. The next lessons organize data and related behavior inside the program using objects.
