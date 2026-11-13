---
schema_version: 1
title: "References and Copying Nested Data"
description: "Distinguish a shallow copy from copying the inner list you plan to edit."
---

# References and Copying Nested Data

## A copied trial still changes the original

A shallow copy was enough for a flat list of integer scores. A list of team lists introduces another object layer. Copying the outer list does not recursively copy its contents.

After `trial = teams.copy()`, the outer lists differ but their elements still refer to shared inner lists. Replacing `trial[0]` and modifying the list currently at `trial[0]` are different operations.

```text
After a shallow outer copy
teams ──▶ outer list A ── item 0 ─┐
                                  ├──▶ [10]
trial ──▶ outer list B ── item 0 ─┘
```

`trial[0].append(20)` reaches and mutates the shared object. The change is visible through `teams`. This matches the requested shallow-copy behavior.

The solution uses a comprehension to create a new outer list and copy each team list, explicitly covering the two layers this example needs.

## Follow one execution

```python
teams = [[10], [15]]
trial = [team.copy() for team in teams]
trial[0].append(20)
print(teams)
print(trial)
```

```text
[[10], [15]]
[[10, 20], [15]]
```

The comprehension copies each scorebook with team.copy(). The append then changes only the trial team's list. Printing both tables shows that 20 appears only in the trial.

## Replacing a child reference differs from mutating the child

After a shallow copy, replace the entire first trial item. This changes the outer list rather than appending to a shared inner list.

```python
teams = [[10], [15]]
trial = teams.copy()
trial[0] = [99]
print(teams)
print(trial)
print(teams[1] is trial[1])
```

```text
[[10], [15]]
[[99], [15]]
True
```

The original first team stays unchanged because assignment alters the trial's outer reference. The second team remains shared. One structure can contain both independent and shared parts, so “it was copied” is not a complete explanation.

## Draw references before choosing a copy

The original remains `[[10], [15]]`; the trial's first team gains 20. The relevant inner lists are independent. A deeper structure containing dictionaries and more lists would require reconsidering the copying boundary.

`copy.deepcopy()` recursively copies many structures and tracks already-processed objects to handle repeated references and cycles. It is not a universal default: open files, connections, and specialized objects may not have a meaningful independent copy.

## Equal versus identical

Copies can compare equal while having different identities. `==` follows type-specific equality; `is` checks object identity. Do not use `is` to ask whether a number equals 10, since object reuse can mislead you. Use equality for values and identity for cases such as `None`.

A tuple also does not freeze objects it contains. Its references cannot be replaced, but a referenced list can still change. Draw the object graph rather than assuming the outer type determines all inner behavior.

Choose sharing, selective copying, or fresh result construction based on the modifications the trial must permit.
