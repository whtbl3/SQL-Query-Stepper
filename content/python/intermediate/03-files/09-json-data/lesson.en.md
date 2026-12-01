---
schema_version: 1
title: "Reading Configuration and Writing JSON"
description: "Convert between JSON text and Python objects."
---

# Reading configuration and writing JSON

In the CSV lesson, `DictReader` gave us one dict per row. We checked the columns and converted score text before adding numbers. If a club sends the entire team's scores in **one** configuration record, we want a single object holding a list instead of a CSV row per player. JSON can express this nested structure.

We receive `{"team":"Blue","scores":[10,5],"active":true}` and need to return JSON with two fields, `count` and `total`. The report requires a `scores` field containing a list of integers. An empty list is allowed. When the data breaks this rule, report the location so the sender can fix it; silently returning a zero would turn bad input into an apparently valid report.

## json.loads turns text into Python objects

Start at the input boundary. The text contains brackets and digits, but it is still a `str`. Trying `text["scores"]` now would use a field name as a string index. A JSON parser reads the syntax and constructs the corresponding Python objects.

```python
import json

text = '{"team":"Blue","scores":[10,5],"active":true}'
data = json.loads(text)
print(type(text).__name__, type(data).__name__)
print(data["scores"])
print(data["active"])
```

```text
str dict
[10, 5]
True
```

The outer object becomes a `dict`, the nested array becomes a `list`, and its numbers become `int` objects. JSON `true` becomes Python `True`, and `null` becomes `None`. The `s` in `loads` identifies the form that takes a string. For an open file, `json.load(file)` reads from the file object. Use the JSON parser to read JSON text, rather than passing it to `eval()`.

We can now read a key in the valid example. The parser only checks syntax, though. It will also make a list from `[]` or a dict from `{"scores":[10,true]}`. Both are valid JSON. The rule about integer scores belongs to the report, so validation has to happen before the calculation.

## Validation keeps bad data distinct from an empty list

Check from the outside in. Is the result a dict? If so, is the `scores` key present? Now read the value and check that it is a list. Finally inspect each member, so that an error can point to the right position. The index starts at zero, so `scores[1]` is the second member.

| JSON input | After `json.loads` | Validation decision or report |
| --- | --- | --- |
| `[]` | Top-level list | Reject because a configuration object is required |
| `{}` | Empty dict | Report missing `scores` |
| `{"scores":null}` | Dict with a `None` value | Report that `scores` must be a list |
| `{"scores":[10,true]}` | Dict with a list containing `10` and `True` | Report a type error at `scores[1]` |
| `{"scores":[]}` | Dict with an empty list | Valid, count 0 and total 0 |
| `{"scores":[10,5]}` | Dict with a list of two integers | Valid, count 2 and total 15 |

The row with `true` can slip through a tempting check. You might expect `isinstance(score, int)` to reject `True`, but Python treats `bool` as a subclass of `int`. The result below shows why adding still runs, even though the total of 11 violates the report's contract.

```python
scores = [10, True]
print(isinstance(scores[1], int))
print(sum(scores))
print(type(scores[1]) is int)
```

```text
True
11
False
```

Here we need the exact check `type(score) is int`. A floating-point value such as `5.0` is also rejected under our rule. The JSON parser cannot choose that rule for us because another application might accept floats or explicitly convert them.

On valid input, the validation step leaves us with `[10, 5]`. `len` counts two members and `sum` returns 15. The result so far is the Python dict `{"count": 2, "total": 15}`. Printing a dict can show single quotes; the receiving system needs **JSON text**. One step remains at the output boundary.

## json.dumps turns the report into text

In the final example, `read_scores` reads and validates in the order we traced in the table. Keeping the `json.loads` call and the checks together means the report calculation gets a list of integers. Compute the two fields from that list, then turn the dict into JSON with `dumps`.

```python
import json

def read_scores(text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("configuration must be an object")
    if "scores" not in data:
        raise ValueError("scores is required")
    scores = data["scores"]
    if not isinstance(scores, list):
        raise ValueError("scores must be a list")

    for index, score in enumerate(scores):
        if type(score) is not int:
            raise ValueError(f"scores[{index}] must be an integer")
    return scores

text = '{"team":"Blue","scores":[10,5],"active":true}'
scores = read_scores(text)
report = {"count": len(scores), "total": sum(scores)}
print(json.dumps(report, sort_keys=True))
```

```text
{"count": 2, "total": 15}
```

`dumps` returns a string and `dump(report, file)` writes JSON into a file object. `sort_keys=True` gives a stable order for reading or comparing output. The data keeps the same meaning. Send data types that JSON can represent. A set, for example, needs to become a list with a deliberate order before serialization.

Replace the configuration with `{"scores":[10,True]}` and the Python spelling `True` triggers a `JSONDecodeError`. Changing it to JSON `true` lets parsing succeed, then `read_scores` raises `ValueError: scores[1] must be an integer`. Change the member to `5` and the report is back to a total of 15. Syntax and data errors occur at different steps.

In Practice, the input already satisfies the data contract. Focus on producing `count` and `total`, then writing them in the requested key order. Predict the report for an empty `scores` list. In the next lesson on classes, the data we have read and checked gets another representation. Instead of making each operation remember a dict's set of keys, we can attach each record's state to an instance.
