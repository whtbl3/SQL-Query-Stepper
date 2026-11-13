---
schema_version: 1
title: "Checking a Function with Small Examples"
description: "Choose hand-checkable cases and look up a function's documentation."
---

# Checking a Function with Small Examples

## Finishing without errors does not prove correctness

A function can run successfully and still return the wrong value. Python does not know that a formula accidentally omitted the last item. We need an independently known expected result.

Small inputs make that practical. An empty basket totals zero; one item priced at 30 totals 30. Both answers can be determined before running the program.

The empty case checks a loop with no body executions. One item checks the first update. Several items check that successive updates preserve and extend the accumulated result.

```text
Requirement
    ↓
Choose small input → determine expected result
    ↓
Run function with that input
    ↓
Compare actual and expected results
```

Expected results come from the requirement, not by copying whatever the current program prints. Otherwise a bug can become the supposed correct answer.

## Follow one execution

```python
def total_price(prices):
    total = 0
    for price in prices:
        total += price
    return total

print(total_price([]))
print(total_price([30]))
```

```text
0
30
```

With an empty basket the loop body never runs, and return still needs a valid value. With one item, the result should equal its price.

## A small case exposes incorrect initialization

Starting an accumulator at one is syntactically valid. A hand-known expected result makes the defect visible without pretending that printing a check repairs it.

```python
def total_price(prices):
    total = 1
    for price in prices:
        total += price
    return total

actual = total_price([])
expected = 0
print(actual)
print(actual == expected)
```

```text
1
False
```

The result is one and the comparison is false. Empty input isolates initialization from loop updates. This is an intentionally faulty teaching example, not the implementation to use in the project.

## Use failures to narrow the search

If the empty case reports that `total` is undefined, initialization may be inside the loop. A multi-item case returning only the last price suggests the total is reset each pass. Returning after one item suggests a misplaced `return`. Small cases expose specific structural problems.

These checks do not prove correctness for all possible data. They establish confidence in specified behavior. State constraints such as nonnegative integer prices explicitly; accepting text or negative prices changes the requirements and checks.

## Read documentation with a question

Python provides `sum(prices)`. Writing the loop teaches accumulation; using the built-in is appropriate once the need is understood. In an interactive session, `help(sum)` explains its interface. A concrete question such as how it handles empty input makes documentation easier to use.

A string at the start of a function body, called a docstring, can describe inputs, outputs, and constraints. It need not narrate every implementation line.

Intermediate lessons automate these comparisons with `unittest`. First, the Basic project combines functions, collections, and conditions into a report.
