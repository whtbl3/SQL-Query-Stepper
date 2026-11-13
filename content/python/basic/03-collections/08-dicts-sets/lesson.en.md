---
schema_version: 1
title: "Lookup with dict and Deduplication with set"
description: "Look up values by key and count unique elements."
---

# Lookup with dict and Deduplication with set

## Looking up meaning rather than position

A list suits first, last, and ordered items. To find Mai's score, however, position 1 does not explain whose score it is. Reordering the list changes that position.

A **dictionary**, or `dict`, associates keys with values. In `{"An": 15, "Mai": 12}`, names are keys and scores are values. A colon connects each pair, and commas separate pairs.

```text
Key                   Value
"An"  ───────────────▶ 15
"Mai" ───────────────▶ 12
```

`scores["Mai"]` looks up a key rather than a position. Each key occurs once. Assigning `scores["Mai"] = 20` updates that key's value; assigning a new key inserts another pair. Dictionaries preserve insertion order, but this lookup still uses keys.

Names are only illustrative keys. Real people can share a name, so an application may need unique identifiers. Key choice expresses a data requirement, not merely a syntax preference.

## Follow one execution

```python
scores = {"An": 15, "Mai": 12}
print(scores["Mai"])
print(len(set(["An", "Mai", "An"])))
```

```text
12
2
```

The first print looks up Mai and gets 12. The second builds a set from three appearances and counts two names. The two An entries contribute one set member.

## Appearances and people are different counts

A list may record registrations or appearances. Two occurrences of An are not automatically duplicates to discard. Use a set when the actual question concerns distinct values.

```python
names = ["An", "Mai", "An"]
print(len(names))
print(len(set(names)))
scores = {"An": 15}
print(scores.get("Mai", "not recorded"))
```

```text
3
2
not recorded
```

Three appearances contain two distinct names. The lookup's explicit missing-value message distinguishes absence from a recorded zero. Each transformation should preserve the information relevant to its question.

## Looking up a possibly absent key

Brackets raise `KeyError` for a missing key. If absence is expected, `scores.get("Bình", 0)` supplies a default. Choose that default carefully: “no score recorded” and “recorded score of zero” may mean different things.

`"Mai" in scores` checks keys, not values. Common keys include strings and numbers. Lists cannot directly serve as dictionary keys because they are mutable and do not satisfy the hashability requirement.

## Counting distinct appearances

`['An', 'Mai', 'An']` records three appearances. To count distinct names, use a **set**, a collection of unique elements. `set(...)` receives the list and retains each name once; `len(...)` counts the result.

Sets have no positional indexing, and their printed order is not something to rely on. `set()` creates an empty set; `{}` creates an empty dictionary. Sets support membership with `in`, insertion with `.add()`, and operations combining sets.

Lists, dictionaries, and sets answer different questions. Use positions when order matters, keys for associated information, and sets for membership or uniqueness.
