---
schema_version: 1
title: "Comparisons and Booleans"
description: "Read comparison results and identify the exact threshold case."
---

# Comparisons and Booleans

## Turning a number into a statement

The program can store and display scores, but it cannot yet decide whether a requirement was met. You could read each score yourself. For many people, expressing the rule in code makes the decision consistent.

“At least 15 points” becomes a greater-than-or-equal comparison using `>=`. Its result is not a new score but a **Boolean** value, `True` or `False`, of type `bool`.

```text
Score 14 ── ask >= 15 ──▶ False
Score 15 ── ask >= 15 ──▶ True
Score 16 ── ask >= 15 ──▶ True
```

Exactly 15 distinguishes `>` from `>=`. Words such as “above,” “at least,” and “at most” affect the operator. The computer follows the written operator rather than guessing the intended policy.

`<`, `<=`, `>`, and `>=` compare ordering. `==` asks about equality, and `!=` asks about inequality. Later we will use their results to control execution. First, notice that a comparison itself produces data.

## Follow one execution

```python
print(14 >= 15)
print(15 >= 15)
print(15 == 15)
```

```text
False
True
True
```

The first two lines keep the threshold and change the score from 14 to 15. The result changes from False to True at the boundary. The final line asks the narrower question of equality.

## A saved comparison is a result, not a live rule

Saving a comparison and later changing the score does not update the saved Boolean. Re-evaluate the expression to inspect the new score.

```python
score = 14
passed = score >= 15
score = 20
print(passed)
print(score >= 15)
```

```text
False
True
```

`False` describes the earlier score of 14; `True` describes 20. Assignment behaves as before, now with Boolean objects. When debugging, ask when a result was produced, not just what the current score is.

## Which equals sign?

`score = 15` binds a name. `score == 15` asks a question and produces a Boolean without updating the score. Identify whether a line changes a binding or examines data.

You can store a result with `passed = score >= 15`. The name then refers to `True` or `False`. Updating the score later does not recalculate this saved result. The comparison must run again to examine the new score.

## Comparing the right information

`10 == "10"` is `False`: a number and text are different. `10 < "20"` raises `TypeError` instead of converting the text automatically. Convert input to the appropriate type before numerical comparisons.

A range check can be written `0 <= score <= 100`. Python treats this as linked comparisons, not as comparing an intermediate Boolean with 100.

The program can now state whether a rule holds. The next lesson uses that answer to choose an action with `if`.
