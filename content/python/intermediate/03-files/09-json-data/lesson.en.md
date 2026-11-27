---
schema_version: 1
title: "Reading Configuration and Writing JSON"
description: "Convert between JSON text and Python objects."
---

# Reading Configuration and Writing JSON

CSV describes rows with a shared set of columns. JSON can represent objects with key–value pairs, nested lists, numbers, strings, Booleans, and `null`. Python's `json` module converts between JSON text and corresponding Python objects.

## Parse first, process second

A JSON number does not always become a Python integer: a decimal form produces a `float`. If a calculation accepts only integers, check the type or conversion rule first. JSON `true` also becomes `True`, and Python's `bool` is a subclass of `int`; `isinstance(value, int)` alone therefore accepts booleans. Validation should reflect the field's actual meaning rather than one broad type check.

```python
import json

text = '{"team": "Blue", "scores": [4, 7], "active": true}'
data = json.loads(text)
print(data["team"])
print(sum(data["scores"]))
print(data["active"])
```

```text
Blue
11
True
```

`json.loads()` reads a string containing JSON. It creates a dict for a JSON object, a list for a JSON array, and `True` for JSON `true`. JSON `null` becomes Python `None`. Do not pass JSON text to `eval()`; parse it with a JSON parser.

In the other direction, `json.dumps(data)` creates JSON text from serializable Python objects. To write a file, `json.dump(data, file)` writes to a file object. In either direction, keep JSON text and a Python dict distinct: one is a string of characters; the other is an object whose keys Python can look up.

## Valid structure may still break your rules

JSON can parse successfully while lacking a `scores` key, or while storing `scores` as a string instead of a list of numbers. The parser checks JSON syntax; your program must still check the data's **shape** and meaning before calculating. Test malformed JSON, a missing key, an empty list, and a value of the wrong type separately. They fail at different steps and call for different handling.

## JSON text and Python objects live on opposite sides

`json.loads()` takes text and returns a Python object. The final `s` means “string”: the JSON contents are already in a string. `json.load(file)` reads from a file object. In the other direction, `json.dumps(data)` returns a JSON string, while `json.dump(data, file)` writes to a file. `load` versus `dump` determines the conversion direction, and `s` indicates that the text side is a string rather than a file. Checking the signature avoids passing a file object to `loads` or assuming `dumps` wrote to disk.

A JSON object becomes a Python dict, an array becomes a list, `true` becomes `True`, `false` becomes `False`, and `null` becomes `None`. JSON object keys are strings. Python has many objects JSON cannot represent directly, such as a set or an arbitrary class instance; `json.dumps()` may raise `TypeError` for them. Parsing also does not preserve the “class” of an object you created. To export an instance, decide which fields form the exchange data and convert them to a dict or other valid JSON structure.

## Validate shape after parsing

Syntactically valid JSON may be a list when a function expects a dict, or a dict without `scores`, or one where `scores` is a string. `json.loads()` cannot infer the application's intent. After parsing, check the outer type, required keys, and value types before calculating. `sum(data["scores"])` makes sense when `scores` is a list of numbers, but fails or behaves incorrectly if its elements are strings. Validation should name the path to a bad value, such as `scores[1]`, instead of saying only “invalid JSON”.

When writing JSON, ordering and line breaks usually serve readability or output comparison. `indent` makes text easier to inspect, while `sort_keys` gives stable key order when needed; neither changes the data's meaning. An empty list `[]` remains valid and `sum([])` is 0; a missing `scores` key is a shape error. For input `{"scores": []}`, total 0 has a clear reason. For input `{}`, returning 0 without reporting the missing key hides a different failure. Keep these cases separate in tests and error messages.
## Variation: from an object back to JSON text

`json.dumps` makes a string; it has not written a file. JSON uses `true`/`false`/`null`, unlike Python's printed `True`/`False`/`None`:

```python
import json

data = {"active": True, "score": None}
text = json.dumps(data, sort_keys=True)
print(text)
print(type(text).__name__)
print(json.loads(text) == data)
```

```text
{"active": true, "score": null}
str
True
```

`sort_keys=True` only makes key order stable in the text for reading or comparing output. It does not change values. `loads(text)` parses back into a dict and restores corresponding Python values; a field whose type was changed before dumping does not regain its intended meaning by a round trip.

## Three errors at three different boundaries

**Invalid JSON syntax.** The parser cannot yet create a Python object:

```python
import json

print(json.loads('{"active": True}'))
```

```text
json.decoder.JSONDecodeError: Expecting value
```

JSON requires lowercase `true`. Correct the text to `' {"active": true} '` or create a Python dict and use `json.dumps` to output the format correctly. Catch `json.JSONDecodeError` if outside input can be malformed.

**A Python object that cannot be serialized.** A set has no direct JSON form:

```python
import json

print(json.dumps({"tags": {"red", "blue"}}))
```

```text
TypeError: Object of type set is not JSON serializable
```

If order is unimportant but output must be stable, convert to `sorted(tags)` before dumping. Do not convert the set to its display string: parsing later would yield a string, not a collection.

**Valid JSON missing a required key.** Valid JSON need not satisfy the application's schema:

```python
import json

data = json.loads('{"team": "Blue"}')
print(sum(data["scores"]))
```

```text
KeyError: 'scores'
```

Validate after parsing: check that the outer object is a dict and has a `scores` key containing a list of numbers. If an empty scores list is valid, `sum([])` is zero; do not confuse it with an absent key.

## Types and shape at the edges

Top-level JSON can be a list, number, or `null`, not just an object. Code using `data["scores"]` must know it actually has a dict. `json.loads("null")` returns `None`, while `json.loads("[]")` returns an empty list. In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`; if scores cannot be Boolean, check `type(score) is int` or a more explicit validation rule. By default, `json.dumps` may display Unicode as escapes; `ensure_ascii=False` makes the text easier to read without changing parsed values.

## Summary

- `loads`/`dumps` use JSON strings; `load`/`dump` use file objects.
- Parsing checks JSON syntax, not the application's shape or rules.
- JSON `true`, `false`, and `null` become Python `True`, `False`, and `None`.
- Sets and custom objects are not serialized to JSON automatically.
- Distinguish missing keys, empty lists, and wrong types before calculation.

The next lesson builds a class from data so each instance has its own state and behavior.
