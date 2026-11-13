---
schema_version: 1
title: "Order Summary Project"
description: "Combine lists, functions, and a condition to print a report."
---

# Order Summary Project

## Connect the pieces into a workflow

A checkout report needs item count, subtotal, and amount due. Summing prices alone misses the count. Applying a discount during traversal can act before the final subtotal is known. Define the workflow before assembling code.

Each price here is a nonnegative integer in the same unit. Each list item represents one purchased item; equal prices still count separately. A subtotal of at least 100 receives one fixed discount of 10. An empty order produces three zeros.

```text
Price list
    ├── count items ──────────────────▶ item count
    └── add prices ──▶ subtotal
                           ↓
                      at least 100?
                       ├─ yes → subtract 10
                       └─ no → keep subtotal
                           ↓
                        amount due
```

`summarize` calculates the three results. Code outside it handles presentation. A later change from screen output to a file can therefore preserve the calculation.

This lesson explains a complete approach. The separate exercise supplies the learner's implementation task rather than interrupting the explanation here.

## Follow one execution

```python
def summarize(prices):
    subtotal = sum(prices)
    due = subtotal
    if subtotal >= 100:
        due -= 10
    return len(prices), subtotal, due

count, subtotal, due = summarize([30, 20, 50])
print("Items:", count)
print("Subtotal:", subtotal)
print("Due:", due)
```

```text
Items: 3
Subtotal: 100
Due: 90
```

For 30, 20, and 50, the subtotal is 100. The discount condition holds, so the amount due is 90. The function returns three values for the caller to label clearly.

## Duplicate prices can represent real separate items

Two items priced at 50 must count as two and total 100. Including an empty order shows one function handling different lengths without separate length-specific implementations.

```python
def summarize(prices):
    subtotal = sum(prices)
    due = subtotal
    if subtotal >= 100:
        due -= 10
    return len(prices), subtotal, due

print(summarize([]))
print(summarize([50, 50]))
```

```text
(0, 0, 0)
(2, 100, 90)
```

The first tuple contains three zeros. The second represents two items, subtotal 100, and due 90. Deduplicating prices with a set would lose a purchased item; checks protect data meaning as well as arithmetic.

## Follow the report's data flow

`sum(prices)` calculates the subtotal and `len(prices)` counts items. `due` initially receives the subtotal value. If the threshold is met, only `due` is rebound to the discounted amount. Keeping `subtotal` preserves the before-discount figure.

`return len(prices), subtotal, due` returns one three-item tuple. The caller unpacks it with three names. This applies the tuple mechanism rather than creating three independent return channels.

For `[30, 20, 50]`, the results are three items, subtotal 100, and amount due 90. Labels distinguish the figures. An automated exercise may require only three numbers; that changes presentation, not calculation.

## Cases that define a useful report

An empty order still needs a valid report. Subtotal 99 gets no discount; 100 does. Two equal prices must not be deduplicated with a set because they represent separate purchased items.

This version assumes valid prices. File input, invalid rows, and persistent output arrive in Intermediate, preserving the separation between input, processing, and output.

The achievement is a clear input contract, a checkable business rule, and reusable results. That foundation helps a larger program remain understandable.
