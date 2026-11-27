---
schema_version: 1
title: "Strings and F-strings"
description: "Strip surrounding whitespace and insert values into a message."
---

# Strings and F-strings

A string is a sequence of characters with type `str`. Characters have positions: Python counts from `0`, so in `"Python"`, the character at index `0` is `"P"`. Square brackets read one position or a **slice**. A slice excludes its stopping position.

A name taken from a list may have spaces at either end, while a message you print needs the name without those spaces. Editing each character by hand would require knowing the name's length and exactly where the spaces are. String operations can read the desired part, produce a clean copy, and put values into a message. The key is to separate operations that **read** a string, operations that **return a new string**, and the names holding those results.

## A model of a sequence that is not edited in place

Picture a string as characters at fixed positions. `"Maya"` has positions `0`, `1`, `2`, and `3`; negative indices count from the end. A `strip()` call produces a new result object instead of erasing characters in the old one:

```text
"  Maya  " (raw) ──strip()──→ "Maya" (clean)
 index:                    0 1 2 3
```

**Immutable** means you cannot replace one character inside an existing string object. It does not prevent you from rebinding the name `raw` to a new string. That is the rebinding you learned earlier. Use two names if you need to keep both the original and clean versions for comparison.

Three forms serve different purposes: `text[index]` reads one character; `text[start:stop]` reads a segment and excludes `stop`; `text.strip()` calls a string method that returns a copy without surrounding whitespace. The `f` before the quote in `f"...{value}..."` creates a new string by inserting the expression inside `{}`. None of these forms edits the original string.

```python
word = "Python"
print(word[0])
print(word[1:4])
```

```text
P
yth
```

Strings are **immutable**. A method such as `strip()` does not change the original string; it returns a new string without whitespace at either end. Keep the returned result if you need it.

```python
name = "  Maya  "
clean = name.strip()
print(repr(name))
print(repr(clean))
```

```text
'  Maya  '
'Maya'
```

`repr()` makes the spaces visible by showing quotation marks. Do not confuse a method **returning** a new string with one **changing** the old object.

Trace the program from top to bottom. The first line creates an eight-character object with four spaces at its ends. `strip()` returns a four-character object, and `clean` receives it. `name` still refers to the eight-character version, so the two `repr()` calls display different representations. `repr()` only makes whitespace *visible*; it does not edit the string either.

## Index and slice read a sequence

`word[-1]` reads the last character. Negative indices count from the right, but `-1` still selects one character, not a slice. In `"Python"`, `word[-2]` reads `"o"`; negative indexing reaches from the end without first calculating `len(word)`. An index outside the string raises `IndexError`. An empty string has no character at index `0` or `-1`.

A slice has the form `word[start:stop]`. It includes `start` and stops before `stop`, so `word[1:4]` has three characters. Omit `start` to begin at the first character, or omit `stop` to continue to the end. Equal boundaries produce an empty string. Unlike an out-of-range single index, an out-of-range slice is usually clipped to the sequence boundary. That can be helpful, but it can also hide a mistaken boundary, so check your prediction.

By default, `strip()` removes whitespace at the ends, including spaces and newlines, but leaves spaces between words intact. `"  Ada Lovelace  ".strip()` preserves the space between the two names. That distinction matters whenever input may contain meaningful internal spaces.

Change the data to a two-word name and also call `upper()` on the clean copy. Each line below reveals a different result, while the original `title` still has surrounding spaces:

```python
title = "  Ada Lovelace  "
print(repr(title.strip()))
print(repr(title.strip().upper()))
print(repr(title[-1]))
```

```text
'Ada Lovelace'
'ADA LOVELACE'
' '
```

`title[-1]` reads the last character of the original, which is a space. `repr()` displays it as `' '`. `upper()` changes letters only in the new string returned by `strip()`; no assignment has redirected `title` to that result.

## Putting values into text

An **f-string** begins with `f` before its quotation mark. Python evaluates expressions inside `{}` and places their results in the string:

```python
name = "Maya"
score = 15
print(f"{name}: {score}")
```

```text
Maya: 15
```

In this example, Python reads the objects of `name` and `score` when it builds the f-string. It turns the numeric value into text inside the result string `"Maya: 15"`, then `print()` displays that string. The colon and space outside `{}` are fixed characters; the parts inside braces depend on current values. Changing `score` before building the f-string changes the message. A string built earlier does not update itself.

A complete short program can combine these operations without editing a string in place:

```python
raw = "  Maya  "
clean = raw.strip()
first = clean[0]
message = f"{first}: {clean}"
print(message)
```

```text
M: Maya
```

After line two, `raw` and `clean` refer to different strings. Line three reads the first character of the clean copy; line four builds a new string with an f-string. The last line only displays `message`. If `raw` contains nothing but whitespace, `clean` will be empty and `clean[0]` raises `IndexError`. Understand this limit rather than treating the sample as a solution for every input.

The practice task combines `strip()` and an f-string. Keep the cleaned name before building the output line; merely calling `name.strip()` and discarding the result leaves the original spaces in `name`.

## An f-string creates a string

The braces need not contain only a name: `f"{score + 1}"` evaluates `score + 1` and inserts the result. Text outside the braces remains literal. Without the initial `f`, `{name}` stays ordinary characters. An f-string creates a new string; it does not change the objects referred to by `name` or `score`.

## Three common mistakes

Reading an index that does not exist raises an error rather than returning an empty string:

```python
print("Maya"[9])
```

```text
IndexError: string index out of range
```

`"Maya"` has indices only from `0` to `3`. Write `print("Maya"[3])` to read `a`, or use the slice `"Maya"[9:]` if an empty segment is acceptable. A single index and a slice handle out-of-range positions differently.

Trying to assign to one character runs into immutability:

```python
name = "Maya"
name[0] = "L"
```

```text
TypeError: 'str' object does not support item assignment
```

To make a name starting with `L`, create a new string: `name = "L" + name[1:]`. Addition joins the two strings, while `name = ...` rebinds the name to the result. The original `"Maya"` object is not edited.

Omitting `f` causes no exception, but produces the wrong output for your intention:

```python
name = "Maya"
print("{name}")
```

```text
{name}
```

Write `print(f"{name}")` so Python evaluates `name` inside the braces. When `{name}` appears literally in output, check for `f` before the opening quote before doubting the name's value.

## Boundaries and limits

The empty string `""` has length `0`, and a slice of it is still an empty string, but every single-character index raises `IndexError`. `strip()` on `""` also returns an empty string. `strip()` does not remove whitespace between words; changing the middle requires a different operation and a clear rule for what should change. On very long strings, each `strip()` or concatenation creates another result, so repeated calls are not free.

## Keep this before learning input

- Indexing reads one character; slicing reads a segment and excludes its stopping boundary.
- `strip()` returns a new string without surrounding whitespace; the original string is immutable.
- `repr()` exposes spaces and quotes when checking a result.
- An f-string evaluates expressions inside `{}` to build a new string; without `f`, the braces are literal text.
- An empty string has no character at any index, although an empty slice is valid.

The next lesson brings text from a user into the program. Because input begins as a string, you will decide when to keep it as text and when to convert it into a number.
