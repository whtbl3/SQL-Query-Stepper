---
schema_version: 1
title: "Combining Conditions with and, or, and not"
description: "Express simultaneous requirements, alternatives, and negation."
---

# Combining Conditions with and, or, and not

One comparison is often not enough to express a condition. Python provides `and`, `or`, and `not` to combine truth values. `and` requires both sides to be true; `or` needs at least one true side; `not` reverses a truth value.

```python
score = 15
present = True
print(score >= 15 and present)
print(score >= 20 or present)
print(not present)
```

```text
True
True
False
```

Here both operands are Boolean, so the results are straightforward. Later you will encounter expressions where `and` and `or` return an operand itself rather than always creating a `bool`. Remember that distinction when reading expressions involving strings or lists.

## Read each operator as a requirement

`and` means all conditions must be true; `or` means at least one must be true; `not` reverses a truth value. For `passed and present`, `passed or present`, and `not present`, try all four `True`/`False` pairs for `passed` and `present`. A small table shows that `and` is true only when both are true, while `or` is false only when both are false. This gives you a reliable basis for reading longer conditions.

Python evaluates `not` before `and`, and `and` before `or`. Parentheses still make intention clearer. `passed and (present or excused)` differs from `(passed and present) or excused`: in the second expression, `excused` can make the whole condition true even when `passed` is false. Write parentheses to match the rule, then test a case that distinguishes the two groupings.

## Python may stop before the right side

`and` need not evaluate its right side if the left is already false. `or` need not evaluate its right side if the left is already true. This is **short-circuit** evaluation.

```python
denominator = 0
safe = denominator != 0 and 10 / denominator > 1
print(safe)
```

```text
False
```

The left side is false, so Python never divides by `0`. Replacing `and` with `or` would change both the meaning and evaluation path. When combining conditions, name the question asked by each side and predict which side is actually evaluated. The practice task requires a qualifying score **and** a `yes` attendance status.

## Short-circuit affects execution

Python evaluates from left to right. With `and`, a false left operand determines the result, so the right operand is skipped. With `or`, a true left operand determines the result, so the right operand is skipped. This permits a safe guard such as `denominator != 0 and total / denominator > 1`. Reversing the operands is unsafe because division may happen before the zero check. Condition order affects execution as well as readability.

`and` and `or` return one of their operands, not necessarily a `bool`. `"" or "unknown"` returns the string `"unknown"`; `"Maya" or "unknown"` returns `"Maya"`. In a condition, Python applies truthiness to the returned value. If a result must have type `bool`, use an explicit comparison or `bool()`.

## Keep conditions testable

For “score at least 15 and present,” separate `score >= 15` from the attendance condition. Test scores 14, 15, and 16 with both attendance states. If a case fails, inspect each operand before inspecting the operator between them. A long condition is easier to repair when each part has a clear meaning and a few boundary cases.

For the score case, attendance `False` makes scores 14, 15, and 16 all yield `False`: `and` requires both parts. With attendance `True`, 14 yields `False`, while 15 and 16 yield `True`. `>=` includes the boundary 15. With `passed = False` and `excused = True`, the grouped expressions differ: `passed and (present or excused)` stays false, while `(passed and present) or excused` is true.
## Three mistakes when combining conditions

**Reversing a guard.** `and` evaluates left to right; putting division first runs it before the guard:

```python
denominator = 0
safe = 10 / denominator > 1 and denominator != 0
print(safe)
```

```text
ZeroDivisionError: division by zero
```

Use `denominator != 0 and 10 / denominator > 1`. When the left side is false, Python need not run the division. This order is part of program safety, not merely presentation.

**Using `or` for a requirement that needs both parts.** If a student must pass and attend, one true part is insufficient:

```python
passed = False
present = True
print(passed or present)
print(passed and present)
```

```text
True
False
```

Use `and`. Split the requirement into two propositions and ask whether it means “both” or “at least one.” An example where the sides differ distinguishes the operators most clearly.

**Assuming `or` always returns a Boolean.** With non-Boolean operands, Python returns one operand:

```python
name = ""
print(name or "unknown")
print(type(name or "unknown").__name__)
```

```text
unknown
str
```

This is convenient fallback syntax, but its result is a string. If you need an actual Boolean, use `bool(name)` or a comparison such as `name != ""`. `and` may also return an operand; do not infer the result type from the operator name.

## Boundaries and precedence

`not` runs before `and`, and `and` before `or`. Use parentheses in a multi-part policy so readers see the grouping. `0`, `""`, `[]`, and `None` are all falsey but mean different things. `value or fallback` replaces even a valid zero with the fallback. If only `None` means missing, write `fallback if value is None else value`. With `and`, the right side may never run; do not hide an operation that must always happen there.

## Summary

- `and` requires both conditions; `or` requires at least one; `not` negates.
- Python evaluates left to right and may skip the right side.
- Put a guard before an operation that can fail, such as division by zero.
- Use parentheses to show intended grouping among several operators.
- `and` and `or` may return operands, not always Booleans.

The next lesson loops over a collection with `for`, using conditions to choose what to do with each element.
