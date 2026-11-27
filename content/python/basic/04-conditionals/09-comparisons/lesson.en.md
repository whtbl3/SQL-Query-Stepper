---
schema_version: 1
title: "Comparisons and Booleans"
description: "Read comparison results and identify the exact threshold case."
---

# Comparisons and Booleans

A **comparison** asks how two values relate and returns a `bool`: `True` or `False`. `==` asks whether values are equal; `!=` asks whether they differ. Do not confuse `==` with the assignment sign `=`.

```python
score = 15
print(score == 15)
print(score != 15)
```

```text
True
False
```

For numbers, `<`, `<=`, `>`, and `>=` compare order. Adding `=` can change a result exactly at the **boundary**:

```python
score = 15
print(score > 15)
print(score >= 15)
```

```text
False
True
```

`score > 15` excludes `15` itself; `score >= 15` includes it. When writing a comparison, test the exact boundary before trying more distant values. This quickly reveals a mistaken `>` or `>=`.

## Equality and identity ask different questions

`==` compares values according to the objects' rules. Two separately created lists `['a']` and `['a']` have equal contents, so `==` is `True`. `is` asks whether two expressions refer to the exact same object. Those separately created lists do not, so `is` is `False`. Use `==` to compare data and reserve `is` for a genuine identity question. For the special value `None`, the usual form is `value is None`.

`!=` means “not equal.” `<`, `<=`, `>`, and `>=` test ordering. Read the included `=` as acceptance of the boundary. “At least 15” calls for `>= 15`, which includes 15 itself. Testing only 14 and 16 cannot distinguish `> 15` from `>= 15`; a test at the boundary exposes the missing character.

## Type affects a comparison

Numbers compare numerically, but strings compare by character ordering. `"10" < "2"` is `True` because the first character `1` precedes `2`, not because ten is smaller than two. If text represents numbers and you want numeric comparison, convert it first. Comparing the order of a string and integer, such as `"10" < 2`, raises `TypeError`; Python does not guess a conversion.

Comparisons produce the Boolean values `True` and `False`. You can assign the result to a name and use it in a later `if`. `print(score >= 15)` displays a truth value, while `score >= 15` is itself an expression producing a `bool`. Separating the expression from its display lets you reuse the result.

## A value and its truth value

A comparison returns a Boolean object. `True` and `False` start with capital letters and have no quotation marks. `"True"` is merely a string of four characters, not the Boolean result of a comparison.

The practice task asks whether a score reaches at least `15`. Before running it, predict the cases `14`, `15`, and `16`. Interpreting “at least” correctly leads to `>=` and to `False`, `True`, `True` in that order.

## More than one boundary

Python supports chained comparisons such as `10 <= score < 20`: the score must be at least 10 and below 20. Test 9, 10, 19, and 20, rather than only one value in the middle. For any expression with multiple boundaries, state each boundary plainly before running it so you do not accidentally change `<` to `<=`.

At the boundaries, `10 <= score < 20` gives `False` for 9, `True` for 10 and 19, and `False` for 20. The lower endpoint is included by `<=`; the upper endpoint is excluded by `<`. A short expression can make two different boundary decisions, so check both ends. If score is the string `"10"`, convert it before this chained numeric comparison; Python does not silently turn the text into the number 10.
## Three comparison mistakes

**Using `=` when testing equality.** Assignment and comparison are not interchangeable inside an expression:

```python
score = 15
if score = 15:
    print("ready")
```

```text
SyntaxError: invalid syntax
```

Use `if score == 15:`. `=` binds a name to a value; `==` produces a Boolean. Similar looking operators do not have the same role.

**Ordering a string against a number.** Python will not guess which side should be converted:

```python
score = "15"
print(score >= 10)
```

```text
TypeError: '>=' not supported between instances of 'str' and 'int'
```

If `score` arrived as text but means a number, convert it with `int(score)` first. If the input might not be numeric, conversion itself needs error handling.

**Comparing numeric strings as numbers.** The code runs but compares characters rather than numeric values:

```python
print("10" < "2")
print(10 < 2)
```

```text
True
False
```

Convert the strings if numeric comparison is intended. The string `"10"` starts with character `1`, which comes before `2`, so the string comparison is `True`. This logic error has no traceback.

## Edge cases

To test “at least 15,” try `14`, `15`, and `16`; the exact value `15` distinguishes `>` from `>=`. `None` has no numeric ordering against an integer; if a value can be absent, test `value is None` first. For lists, `==` compares their elements, while `is` asks whether names refer to one object. Boolean `True` is not the string `"True"`; quotes change the type and may alter an `if` branch. A chained comparison such as `10 <= score < 20` needs tests at both boundaries, `10` and `20`.

## Summary

- `==` tests value equality; `=` assigns a name.
- `is` tests identity and does not replace `==` for data comparison.
- `>=` and `<=` include the boundary; test the exact threshold.
- Convert numeric text to a number before numeric ordering.
- A comparison produces Boolean `True` or `False`, not a string.

The next lesson uses these Booleans to choose an `if`, `elif`, or `else` branch.
