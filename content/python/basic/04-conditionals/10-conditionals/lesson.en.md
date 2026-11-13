---
schema_version: 1
title: "Branching with if, elif, and else"
description: "Select exactly one branch and order thresholds correctly."
---

# Branching with if, elif, and else

## One program, several paths

Straight-line code executes from top to bottom, but a result display needs different messages. A high score earns gold, the next range earns silver, and remaining scores receive a practice label.

Comparisons express the rules. `if` associates a rule with actions that run only when its condition is truthy. A colon ends the condition line, and indented lines belong to that branch.

```text
Score >= 20?
  ├─ yes ─▶ gold
  └─ no ──▶ Score >= 15?
                ├─ yes ─▶ silver
                └─ no ──▶ practice
```

`elif` checks another condition only if earlier branches were not selected. `else` handles the remaining case and takes no condition. An `if/elif/else` chain selects at most one branch, matching the requirement of one label per person.

Indentation expresses structure. This course uses four spaces per level. A line dedented to the surrounding level runs after the choice, provided execution has not stopped earlier.

## Follow one execution

```python
score = 22
if score >= 20:
    print("gold")
elif score >= 15:
    print("silver")
else:
    print("practice")
```

```text
gold
```

If the check for 15 comes first, 22 matches immediately. Python continues after the whole block, so the check for 20 gets no chance to change the rank. Code order must reflect rule order.

## Independent if statements can both run

If the purpose is to report every threshold met by 22, separate `if` statements are appropriate. The thresholds are unchanged, but the control structure allows two outputs.

```python
score = 22
if score >= 15:
    print("passed")
if score >= 20:
    print("high score")
```

```text
passed
high score
```

The first match does not suppress the second because these statements are not one `if/elif` chain. Choose between one outcome and every applicable action before choosing syntax.

## Why check the highest threshold first?

A score of 22 satisfies `score >= 20`, so Python prints gold and skips the rest. Put `score >= 15` first and that same score receives silver. Python chooses the first true branch, not the most specific one.

Separate `if` statements behave differently: both `>= 15` and `>= 20` can run for 22. That suits independent actions such as sending a message and granting access, but not mutually exclusive rankings.

## Reading the boundaries

Scores 20, 19, 15, and 14 produce gold, silver, silver, and practice. Nearby boundary values expose a mistaken `>` or `>=` without requiring a large dataset.

Without `else`, an unmatched case simply continues after the chain. That is useful for optional actions; `else` is not mandatory.

We can now choose a path from one condition. Rules involving both a qualifying score and attendance need combined conditions, which come next.
