---
schema_version: 1
title: "Testing with unittest"
description: "Write checks for normal and empty inputs."
---

# Testing with unittest

## Stop repeating manual checks

Basic used small inputs and visual comparisons. With many functions and cases, manual repetition becomes easy to skip. Tests record expectations so the computer can repeat the comparisons.

`unittest` is Python's built-in testing library. A **test case** describes a situation and expected behavior. `assertEqual` records a failure when actual and expected values differ. It is a testing method, not application input validation via an `assert` statement.

```text
Prepare small input
        ↓
Call the behavior under test
        ↓
Compare actual and expected results
        ├─ equal → pass
        └─ different → fail and inspect the difference
```

A test class derives from `unittest.TestCase`. Discovery looks for methods beginning with `test_`. Behavioral names such as `test_empty` explain failures.

The demonstration uses `sum` only to keep the testing mechanics small. Project tests should target our own behavior rather than multiplying tests of standard-library functions.

## Follow one execution

```python
import unittest
class TestTotal(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sum([]), 0)
    def test_two_items(self):
        self.assertEqual(sum([2, 3]), 5)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestTotal)
print(suite.run(unittest.TestResult()).wasSuccessful())
```

```text
True
```

The example suite gathers two checks. One confirms that the empty total is zero, the other confirms the sum for two items. If only the first fails, the empty-input path is where to look.

## Test your own behavior

This small function applies a discount starting at 100. Two adjacent boundary cases protect the application rule rather than merely retesting a library operation.

```python
import unittest

def due(subtotal):
    if subtotal >= 100:
        return subtotal - 10
    return subtotal

class TestDue(unittest.TestCase):
    def test_below_threshold(self):
        self.assertEqual(due(99), 99)

    def test_at_threshold(self):
        self.assertEqual(due(100), 90)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestDue)
result = suite.run(unittest.TestResult())
print(result.testsRun, result.wasSuccessful())
```

```text
2 True
```

Both tests pass. Changing `>=` to `>` would fail the exact-threshold case while preserving the below-threshold case. These tests isolate the policy change without claiming complete coverage of future requirements.

## Reading test results

The demonstration builds a suite, runs it, and prints `wasSuccessful()`. Locally, save tests in `test_*.py` files and run `python -m unittest -v` for names and diagnostics.

A failed assertion is a failure: behavior differs from the expectation. An unexpected exception is an error: execution did not complete as intended. These often suggest different causes.

## Test behavior rather than implementation lines

For discount logic, empty input and values below, at, and above the threshold represent meaningful rules. Computing expected results by copying the implementation can reproduce its bug.

Tests should not depend on execution order or leftover files. Use small fixtures and temporary directories for file behavior; test calculations directly where possible.

Passing tests establish only the recorded expectations. Add a focused regression case when a real defect is found.

Next, `argparse` lets users choose input and output files without editing source.
