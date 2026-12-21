---
schema_version: 1
title: "Order Summary Project"
description: "Combine lists, functions, and a condition to print a report."
---

# Order Summary Project

You now have the pieces for a small program: values, collections, conditions, loops, and functions. This project connects them in a clear path from input to output. Before writing code, decide what each part should receive and return.

## The report rules

The program receives a list of nonnegative integer prices. It must return three numbers: item count, total price, and the total after a discount. If the total is at least 100, subtract 10; otherwise, leave it unchanged. A total of **exactly 100** qualifies.

## Walk through the algorithm first

Separate input, rule, and output. Input is a list of nonnegative integers; each element counts as an item even if prices repeat. The rule adds every price and subtracts 10 once if the total is at least 100. `summarize()` returns a tuple ordered as `count`, `total`, `payable`. Stating these parts prevents a swapped return order or discounting each element rather than the whole total.

For `[30, 20, 50]`, `len()` gives 3. `total` begins at 0 and becomes 30, 50, then 100 across three passes. Only after the loop does `total >= 100` run. It is true, so `payable` is 90. Putting discount logic inside the loop would act on a total that is still changing and could discount more than once.

`payable = total` supplies the default for no discount. The `if` rebinds it only at the threshold. Both paths therefore have a value before `return`. Creating `payable` only inside `if` would leave it undefined for totals below 100.

The function accepts an existing list rather than calling `input()` itself. Reading text, if needed, belongs to the caller. This boundary lets you check the algorithm directly with short lists and returned tuples. Once the return value is correct, check the script's three output lines separately.

| Work completed | Price just read | Running total |
| --- | ---: | ---: |
| No items yet | — | 0 |
| First item | 30 | 30 |
| Second item | 20 | 50 |
| Last item | 50 | 100 |

From the final row, the report should return `(3, 100, 90)`. Write that tuple down before running the code so you have something to compare it with. Now combine the count and running total with the discount decision after the loop.

```python
def summarize(prices):
    count = len(prices)
    total = 0
    for price in prices:
        total = total + price
    payable = total
    if total >= 100:
        payable = total - 10
    return count, total, payable

print(summarize([30, 20, 50]))
print(summarize([]))
```

```text
(3, 100, 90)
(0, 0, 0)
```

`count` comes from the list length; `total` accumulates each price; `payable` differs from `total` only when the condition is true. The function **returns** three values so that outside code can decide how to display them. It does not need to know where input came from.

## Check the boundaries

An empty list never enters the `for` body, so the result is three zeros. With a total of 99, `payable` remains 99. With a total of 100, it becomes 90. If two prices are equal, the list still contains two elements; do not turn it into a set to discard duplicates, because equal prices can belong to separate items.

The website exercise supplies input parsing. You only need to complete `summarize()` and print three separate lines. Write the calculation first, try the empty and exact-threshold cases, and then test other cases. A correct public example alone does not establish that every rule is handled.

Prepare a purposeful set of cases. `[]` must return `(0, 0, 0)` because there are no passes and the threshold is not met. `[99]` returns `(1, 99, 99)`; `[100]` returns `(1, 100, 90)` because the boundary qualifies. `[50, 50]` returns `(2, 100, 90)` because equal prices still represent two items. Each case checks a different part of the contract.

**Check:** `[40, 60, 10]` gives `(3, 110, 100)`: three elements, a total of 110, and one discount of 10. A result of 90 suggests the discount was applied twice; inspect where it runs. A count of 1 for `[50, 50]` suggests duplicate removal; keep the list and use `len()` as required. Trace the violated contract rather than changing the expected output to hide the error.
## Variation: test both sides of the threshold

Keep the function and vary input to check `99`, `100`, and two equal prices. Each case has a separate purpose:

```python
def summarize(prices):
    total = sum(prices)
    payable = total - 10 if total >= 100 else total
    return len(prices), total, payable

for prices in [[99], [100], [50, 50]]:
    print(summarize(prices))
```

```text
(1, 99, 99)
(1, 100, 90)
(2, 100, 90)
```

`sum(prices)` is a built-in that totals values; it returns `0` for an empty list. This compact version matches the loop in the main example, but keep the explicit loop when you need to see every step. Two items priced at 50 remain two elements.

## Three contract mistakes

**Discounting inside the loop.** The rule says subtract 10 once after finding the final total, not every time a partial total reaches the threshold:

```python
total = 0
for price in [60, 40, 20]:
    total += price
    if total >= 100:
        total -= 10
print(total)
```

```text
100
```

The correct total is 120 and payable is 110. This wrong code subtracts on the second iteration, continues adding, then subtracts again on the last. Finish the loop first and calculate `payable` once.

**Creating payable only in the discount branch.** A total below threshold leaves the name without a value:

```python
def summarize(prices):
    total = sum(prices)
    if total >= 100:
        payable = total - 10
    return payable

print(summarize([20]))
```

```text
UnboundLocalError: cannot access local variable 'payable' where it is not associated with a value
```

Set `payable = total` before `if`, then reassign it for a discount. Or use an `else` that assigns a value on the lower path.

**Turning the list into a set to “clean up” duplicate prices.** Two items with the same price are still separate items:

```python
prices = [50, 50]
print(len(set(prices)), sum(set(prices)))
```

```text
1 50
```

Use `len(prices)` and `sum(prices)` on the original list. A set counts distinct values; it is wrong when each occurrence represents an item.

## Edge cases

Under the contract, prices are nonnegative integers. This example does not reject `-5` or a string. If input comes from a user, reading must include conversion and validation before calling `summarize`. Empty input yields `(0, 0, 0)`. A total of exactly `100` receives the discount because the comparison uses `>=`, while `99` does not. The function's tuple differs from the three displayed lines required by the website; the caller must unpack `count, total, payable` and print the requested format.

## Summary

- Define input, rule, and output before coding a project.
- Add all prices first, then apply the discount exactly once.
- Give payable a value on both the qualifying and nonqualifying paths.
- Keep a list when duplicate elements still represent separate items.
- Test empty input, just below the threshold, and exactly at it.

You have completed Basic with a function you can test independently. Intermediate moves a program across files, reads data from files, and builds classes to organize state with behavior.
