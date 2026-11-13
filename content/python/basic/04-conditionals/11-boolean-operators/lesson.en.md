---
schema_version: 1
title: "Combining Conditions with and, or, and not"
description: "Express simultaneous requirements, alternatives, and negation."
---

# Combining Conditions with and, or, and not

## A rule can have several requirements

A high score may be insufficient. A participant might need both enough points and attendance. Another rule might permit entry with either a minimum score or an invitation. Checking only the score omits part of the policy.

`and` requires both conditions; `or` requires at least one. `not` reverses a condition, turning “present” into “not present.” State the full rule in words before selecting an operator.

`present` and `invited` are already Booleans. They do not need `== True`. Their names describe states, while `score >= 15` derives a state from a number.

```text
Enough points? ── yes ──▶ Present? ── yes ──▶ Eligible
      │                     │
      no                    no
      └───────────┬─────────┘
                  ▼
             Not eligible
```

This diagram represents `and`. With `or`, either qualifying path is sufficient.

## Follow one execution

```python
score = 15
present = False
invited = False
print(score >= 15 and present)
print(score >= 12 or invited)
print(not present)
```

```text
False
True
True
```

On the first line, the left side is True and present is False. The combined condition is false. On the alternate line, the score qualifies, so no invitation is needed.

## The left operand can guard a calculation

An average needs a nonzero count. Placing that condition first in `and` protects the division. No exception handler is needed because the invalid operation is skipped.

```python
count = 0
total = 30
print(count != 0 and total / count > 10)
count = 2
print(count != 0 and total / count > 10)
```

```text
False
True
```

The first left operand is false, so evaluation stops. With count two, the average is 15 and the result is true. Reversing the operands would remove the guard against zero.

## Stop when the result is already known

For `and`, a false left operand makes evaluating the right unnecessary. For `or`, a true left operand is sufficient. This is short-circuit evaluation.

It can protect an operation: `count != 0 and total / count > 10` divides only when `count` is nonzero. The checks are ordered, not simultaneous.

## Truthiness

Conditions treat values such as `0`, `""`, `[]`, and `None` as false. Nonzero numbers and nonempty collections are generally true. Thus `if names:` can test whether a list contains items. Whether emptiness means invalid data is a separate requirement.

`and` and `or` return an operand rather than necessarily returning a Boolean. Boolean operands in this example produce Boolean results; `name or "Guest"` instead selects a string.

`not` binds more tightly than `and`, which binds more tightly than `or`. Parentheses clarify grouping. If a rule is hard to explain in words, break it into meaningful named conditions rather than compressing it onto one line.
