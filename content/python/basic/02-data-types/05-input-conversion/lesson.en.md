---
schema_version: 1
title: "Input and Type Conversion"
description: "Read user input and convert digit text to an integer."
---

# Input and Type Conversion

## Reading data does not interpret it

Editing source code every time a score changes asks users to do the programmer's work. We want the program to stay the same while users supply data at runtime. `input()` reads one line for this purpose.

A user may type `10`, `An`, or nothing. Python preserves that content as a string. Users do not type the quotation marks; those are how strings are written in source code. Typing 10 produces the equivalent of `"10"`.

The scoring program decides that this text must represent an integer. `int()` performs that conversion when the text is valid. Keeping reading, conversion, and calculation separate makes the data flow visible.

```text
User types 10
      ↓ input()
Text "10"
      ↓ int(...)
Integer 10
      ↓ add 5
Integer 15
```

The demonstration supplies `"10"` directly so it runs without interaction. Replace its first line with `raw_score = input()` to read real input.

## Follow one execution

```python
raw_score = "10"
score = int(raw_score)
print(score + 5)
```

```text
15
```

In the example, raw_score stands in for a line someone entered. Follow it through three steps. Read text, convert it to a number, then add with that number. With real input, the first line can be raw_score = input().

## Similar-looking data, different operations

Both expressions start from the text 10 and 5. The first keeps text; the second converts each operand to an integer. Changing the types exposes the difference.

```python
first = "10"
second = "5"
print(first + second)
print(int(first) + int(second))
```

```text
105
15
```

105 is not broken arithmetic; it is correct string concatenation. When a program produces surprising output without an exception, checking input types can be more useful than changing the formula.

## Addition depends on the data type

`"10" + "5"` joins strings into `"105"`; `10 + 5` adds numbers to produce 15. Mixing them as `"10" + 5` raises `TypeError`. Python does not guess whether you intended concatenation or arithmetic.

`int("10")` reads valid integer text. `int("10.5")` fails because that text does not represent an integer in the accepted format. `float("10.5")` can read it, but subsequently converting to `int` truncates toward zero. For ticket counts, silently dropping a fractional part could hide invalid input. Conversion choices must match the meaning of the data.

## Invalid input and prompts

`int("An")` raises `ValueError`: the input is an accepted kind of object, but its contents cannot represent the required value. Without error handling, the program stops. Intermediate lessons will explain how to report and handle such cases.

A prompt also counts as program output. Automated exercises use `input()` without a prompt when only the result is expected. Locally, `input("Nhập điểm: ")` may be friendlier. Both forms return strings.

The program can now accept a new value on each run. Lists will let it retain several values, such as scores from multiple rounds.
