---
schema_version: 1
title: "Looping over a List with for"
description: "Visit items one at a time and compute a running total."
---

# Looping over a List with for

## The same work for every item

With three prices, you could add three indexed items. That expression stops fitting when the basket has four items or none.

A `for` loop describes work for each item, regardless of the collection's length. It retrieves items from an iterable. For a list, retrieval follows list order.

In `for price in prices:`, `prices` is the source and `price` receives the current item. The names are your choice; the singular/plural relationship is a readability convention, not a Python rule.

Indented statements form the loop body. The addition runs repeatedly with different values of `price`. The accumulated total must be initialized outside the loop so each iteration can build on the previous result.

```text
Before loop: total = 0
Pass 1: price = 30 → total = 30
Pass 2: price = 20 → total = 50
Pass 3: price = 50 → total = 100
No more items → continue after the loop
```

## Follow one execution

```python
prices = [30, 20, 50]
total = 0
for price in prices:
    total = total + price
print(total)
```

```text
100
```

Pause after the second item. The price just read was 20 and the total has become 50. At the last item the current price is also 50. The numbers match, but they play different roles.

## Print placement determines what you observe

A print inside the loop exposes intermediate state, while a print after it shows the completed result. This can locate the first incorrect update.

```python
total = 0
for price in [30, 20, 50]:
    total += price
    print("partial", total)
print("final", total)
```

```text
partial 30
partial 50
partial 100
final 100
```

There are three partial updates and one final report. An empty list would produce no partial lines but still produce `final 0` because initialization happens before iteration.

## Placement changes behavior

Putting `total = 0` inside the loop erases the previous total each time, leaving only the last price. Putting `print(total)` inside prints intermediate totals of 30, 50, and 100. Outside, it prints only the completed total.

`total += price` is a common shorter update for this accumulation. The longer spelling makes reading the old total and assigning the new one explicit.

## Counts and positions

`range(3)` supplies 0, 1, and 2 for three passes; its endpoint is excluded. `range(1, 4)` supplies 1, 2, and 3. If you need only each price, avoid manufacturing indices just to retrieve prices again.

`enumerate(prices, start=1)` supplies position/value pairs that can be unpacked into two names. `zip(names, scores)` pairs items from two sources and normally stops at the shorter source, so their relationship must be understood.

Avoid adding or removing items from the list being traversed unless that behavior is deliberately designed. A separate result list is often easier to follow.

`for` suits item-based processing. The next lesson uses `while` when continuation depends on a condition instead.
