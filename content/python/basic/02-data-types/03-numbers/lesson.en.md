---
schema_version: 1
title: "Integers, Floats, and Arithmetic"
description: "Use division to distinguish a quotient, complete groups, and a remainder."
---

# Integers, Floats, and Arithmetic

## Let the question choose the operation

When packing 17 tickets into envelopes holding five each, the computer does not know which question you mean. Counting full envelopes, counting leftover tickets, and calculating a ratio are different requests. Choosing an operation merely because the question says “divide” can produce a mathematically valid but unhelpful answer.

Python uses `int` for integers such as 17 and `float` for floating-point numbers such as 3.4. Source code uses a decimal point. The operators `+`, `-`, and `*` add, subtract, and multiply. `/` produces a `float`, even when two integers divide evenly.

For nonnegative ticket counts and positive capacities, `//` gives the number of full envelopes and `%` gives the remainder.

```text
17 tickets = 3 envelopes × 5 tickets + 2 left over
             └── 17 // 5 ───────┘     └17 % 5┘
```

Both results describe one packing operation. Fifteen tickets leave no remainder; two tickets cannot fill an envelope. These cases distinguish the group count from the leftover count.

## Follow one execution

```python
tickets = 17
print(tickets / 5)
print(tickets // 5)
print(tickets % 5)
```

```text
3.4
3
2
```

Think of 17 as 5 + 5 + 5 + 2. Three groups of five fit in envelopes. Two tickets remain. That is why the example prints the quotient, the complete groups, and the remainder separately.

## The same operators with negative input

Full-group counting is convenient for nonnegative tickets. Negative input requires the actual floor-division rule. Keeping the divisor at 3 makes the effect visible.

```python
print(7 // 3, 7 % 3)
print(-7 // 3, -7 % 3)
```

```text
2 1
-3 2
```

The results satisfy `7 = 2 * 3 + 1` and `-7 = -3 * 3 + 2`. Quotient and remainder still reconstruct the input. Treating `//` as truncation would predict the second line incorrectly.

## Expressions with several operations

In `2 + 3 * 4`, multiplication comes first, giving 14. Write `(2 + 3) * 4` to perform the addition first and obtain 20. Parentheses communicate grouping without requiring readers to mentally reconstruct precedence in a long expression.

`**` performs exponentiation; `2 ** 3` is 8. You do not need every operator in your first program. Start from the question about the data and choose the appropriate operation.

## Understanding the boundaries

`//` rounds the quotient toward negative infinity rather than simply deleting decimal digits. Thus `-7 // 3` is -3. The full-envelope interpretation applies to nonnegative counts. Dividing by zero raises `ZeroDivisionError`; a group capacity of zero cannot describe a packing operation.

A `float` approximates many decimal values. Consequently, an expression such as `0.1 + 0.2` can display an unexpected tail. This follows from binary representation. The monetary examples in this course use integers in an agreed smallest unit so that rounding does not obscure the current concept.

A result still needs a label telling the reader whether it counts envelopes or leftover tickets. Strings will let us turn numbers into readable messages.
