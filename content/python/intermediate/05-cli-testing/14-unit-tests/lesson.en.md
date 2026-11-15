---
schema_version: 1
title: "Testing with unittest"
description: "Write checks for normal and empty inputs."
---

# Testing with unittest

After every code change, inspecting output by eye and deciding whether it is right takes time. A **unit test** records input, expected result, and a comparison so the program can check for you. A useful test also states which behavior must survive later changes.

## Check a small function

When a test fails, `unittest` distinguishes a **failure** from a wrong assertion and an **error** from an unexpected exception. A failure usually shows actual versus expected; an error may be a bug that prevented the test from reaching its assertion. These signals call for different investigations. After changing implementation, read both the error traceback and test name before deciding whether code or an expected rule needs correction.

```python
import unittest

def total(values):
    return sum(values)

class TestTotal(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(total([]), 0)

    def test_multiple_values(self):
        self.assertEqual(total([2, 3]), 5)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestTotal)
result = suite.run(unittest.TestResult())
print(result.wasSuccessful())
```

```text
True
```

`TestTotal` groups test cases. Each method beginning with `test_` describes a behavior. `assertEqual(actual, expected)` reports a failure if the values differ. On a local machine, the usual way to run a test file is `python -m unittest`; creating a `suite` here only makes the standalone example's output deterministic.

The two tests do not repeat one example. `[]` checks the starting value of the sum; `[2, 3]` checks multiple elements. If a function breaks in one case, the test name identifies the broken contract. A test that only repeats the public example leaves other boundaries unprotected.

Tests should observe **behavior**, not require a particular loop or variable name. That lets us refactor while the test still means something. When a test fails, read the assertion, input, and actual result before changing code; do not change a test merely to turn red into green.

## An assertion expresses a contract

Every test should have a reason to exist. `test_empty` establishes that the total of an empty collection is 0; `test_multiple_values` establishes that values are added. If you test only `[2, 3]`, a faulty implementation that always returns 5 passes. The empty case eliminates that bug, but still does not prove every input. Choose cases representing distinct rules: zero elements, one element, several elements, negative values if allowed, and invalid input if the function should reject it. Tests do not prove the program has no bugs; they make important promises repeatably checkable.

`assertEqual(actual, expected)` compares the value a function returns. If you accidentally write a function that only calls `print(sum(values))`, the screen may show the right number but the function returns `None`, so the assertion fails. That is why processing code often returns data and the interface decides what to print. `assertRaises` applies when an exception is the expected behavior; a test should check the correct type rather than accept any error. A function rejecting a negative score should raise `ValueError`, not `NameError` from a misspelled variable. A test name should state the case and behavior so a failure explains what broke.

## Tests should run independently

One test should not depend on another running first. If the first changes a shared list and the second reads it, results can depend on execution order and hide the real bug. `setUp()` can create fresh data before each test method; for a pure function such as `total`, create input inside each test. Keep values small and expected results easy to calculate by hand so the test itself does not become another complicated program. When a test fails, read its input, expected value, and actual value before changing implementation; sometimes the expected value describes the wrong rule.

The example suite uses `suite.run(unittest.TestResult())` to produce a compact `True` result in the lesson. In a project, `python -m unittest` discovers and runs tests according to `unittest` configuration. If you deliberately change `total` to return the number of elements instead of their sum, `test_empty` still passes because both give 0, but `test_multiple_values` fails because actual is 2 and expected is 5. This shows why one boundary test is insufficient: different tests must protect different parts of behavior.
## Variation: check an expected exception

When a function must reject bad input, test the precise error type rather than merely “some error”:

```python
import unittest

def score(value):
    if value < 0:
        raise ValueError("negative score")
    return value

class TestScore(unittest.TestCase):
    def test_negative(self):
        with self.assertRaises(ValueError):
            score(-1)

result = unittest.TestResult()
TestScore("test_negative").run(result)
print(result.wasSuccessful())
```

```text
True
```

`assertRaises(ValueError)` passes only when that error arises inside the block. If the function raises nothing, the test fails; if it raises `NameError`, the test records an error. This protects the actual policy for rejecting negative scores.

## Three ways tests can mislead you

**An incorrect expected value.** The framework reports a failure, but you must revisit the requirement and the test:

```python
import unittest

class TestMath(unittest.TestCase):
    def test_double(self):
        self.assertEqual(4 * 2, 9)

result = unittest.TestResult()
TestMath("test_double").run(result)
print(len(result.failures), len(result.errors))
```

```text
1 0
```

The arithmetic result is 8, so change the expected value to 8. Do not alter the implementation to satisfy an incorrect expectation. A failure means the assertion is false, not that one particular side has been proved wrong.

**An exception before an assertion.** This is an error, not a failure:

```python
import unittest

class TestMath(unittest.TestCase):
    def test_missing(self):
        value = {}["score"]
        self.assertEqual(value, 0)

result = unittest.TestResult()
TestMath("test_missing").run(result)
print(len(result.failures), len(result.errors))
```

```text
0 1
```

`KeyError` occurs before `assertEqual`. Fix input preparation or the function behavior, then rerun so the assertion is actually reached. The test name and traceback identify the broken step.

**Sharing mutable state among tests.** If the first test edits a shared list, later tests can change with test order. Create a fresh list per test or in `setUp`, which `unittest` runs before each method:

```python
import unittest

class TestList(unittest.TestCase):
    def setUp(self):
        self.items = []

    def test_add(self):
        self.items.append("A")
        self.assertEqual(self.items, ["A"])

    def test_empty(self):
        self.assertEqual(self.items, [])

result = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromTestCase(TestList).run(result)
print(result.wasSuccessful())
```

```text
True
```

Each test gets a new `self.items`, so order is irrelevant. This is the **corrected** version of shared-list trouble; putting the list on the class and reusing it would lose that independence.

## Edge cases

An empty-list test can pass even if an implementation is wrong on several elements, for example if it returns `len(values)` instead of their total. Add cases with multiple values, negative values when valid, and specified error branches. Tests should inspect meaningful return values or exceptions, not internal variable names. `unittest` reports a failure for a false assertion and an error for an unexpected escaping exception. Read the traceback and input before fixing either. A passing test today does not prove every input, but it preserves one concrete promise across edits.

## Summary

- A unit test records input, expected value, and an assertion for one behavior.
- `assertEqual` checks values; `assertRaises` checks an expected exception type.
- A failure is a false assertion; an error is an unexpected exception.
- Give each test its own data so test order does not matter.
- Empty, ordinary, and boundary cases protect different rules.

The next lesson uses `argparse` to bring input from the command line while keeping core logic testable.
