---
schema_version: 1
title: "Strings and F-strings"
description: "Strip surrounding whitespace and insert values into a message."
---

# Strings and F-strings

## Distinguishing text from variable names

The number 15 can participate in arithmetic. A person's name needs to be kept as text. Quotation marks, as in `"An"`, create a **string**, whose type is `str`. Without quotation marks, Python treats `An` as a name to look up, just like `score`.

Single and double quotation marks both work when the opening and closing marks match. They do not create different string types. Choose the form that keeps embedded quotation marks readable.

Real input might contain `"  An "`. Those spaces belong to the string too. We want to remove accidental outer spaces while preserving meaningful internal spaces in `"Mai Linh"`. The `strip()` method handles the ends. In `name.strip()`, the dot selects an operation belonging to the object referenced by `name`, and the parentheses call it.

After cleaning the name, we need to combine it with the score in a readable sentence. An f-string inserts expressions into a text template without making us manually convert each number before joining it.

## Follow one execution

```python
name = "  An "
score = 15
name = name.strip()
print(f"{name}: {score}")
```

```text
An: 15
```

Read the f-string from left to right. Python evaluates the expressions in braces when the line runs. The colon sits outside the braces and appears literally in the message.

## Calling an operation and using its result

Keep the original and cleaned strings under separate names. Square brackets in the display are literal characters that make surrounding spaces visible.

```python
raw_name = "  An  "
clean_name = raw_name.strip()
print(f"[{raw_name}]")
print(f"[{clean_name}]")
```

```text
[  An  ]
[An]
```

The original still contains spaces. `name = name.strip()` merely chooses to reuse a name for the processed result when the old binding is no longer needed.

## Why assign the result of strip?

Strings are immutable. `strip()` returns the processed result rather than editing the original string. `name = name.strip()` receives that result and rebinds `name`. Calling `name.strip()` and discarding the result leaves later uses of the name reading the old value.

In `f"{name}: {score}"`, the `f` comes immediately before the opening quote. Braced expressions are evaluated when the line runs, while surrounding text stays literal. Here the colon is outside the braces. A colon inside braces can introduce formatting, as in `{score:.2f}` for two decimal places. Formatting changes presentation, not the underlying number.

## Reading part of a string

With `name = "Mai"`, `name[0]` gives `"M"` because positions start at zero. `name[0:2]` selects from position zero up to, but not including, position two, producing `"Ma"`. This is slicing. `len(name)` is 3. More advanced Unicode work distinguishes these code-point counts from user-perceived characters, which can contain multiple code points.

Indexing is not necessary for the message above. The useful distinction is between preparing data and presenting it. Next, user input replaces values written directly in the program.
