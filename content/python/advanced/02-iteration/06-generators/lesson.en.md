---
schema_version: 1
title: "Producing Values with yield"
description: "Write a generator that filters records one item at a time."
---

# Producing Values with yield

In the iterator lesson, each call to `next()` moved the source cursor forward by one item. Apply that idea to a Chalkline Store inventory file. Each line records an item count, with blank lines between some entries. The preview screen needs only **the first valid quantity**. We will build a filtered source that lets the screen ask for another result when needed, then work out exactly when Python reaches the remaining lines.

## Where a function that returns a list has to wait

Start with five lines so you can see exactly what the function reads. Lines 1 and 3 are blank. Lines 2, 4, and 5 contain 2, 5, and 3. A familiar solution skips blank lines, converts the rest to integers, and numbers the accepted records. Printing each line number as the function reads it shows how far it goes.

```python
lines = ["\n", " 2\n", "\n", "5\n", " 3\n"]


def collect_quantities(lines):
    quantities = []
    for line_no, raw_line in enumerate(lines, start=1):
        print("read", line_no)
        text = raw_line.strip()
        if text:
            quantities.append((len(quantities) + 1, int(text)))
    return quantities


print("preview", collect_quantities(lines)[0])
```

```text
read 1
read 2
read 3
read 4
read 5
preview (1, 2)
```

The pair `(1, 2)` means that the first valid record has quantity 2. The function has that pair as soon as it reads line 2, but the preview waits while `collect_quantities` finishes the file. Moving an early `return` into the loop would give us the first result sooner. A second call would start the loop again from the beginning. We need a way to send one result back and keep the work in progress.

## yield hands back an item and saves the place

Keep an `accepted` counter to number valid records without storing a list. The rules for skipping blanks and converting quantities stay the same. Python recognizes a function with `yield` as a **generator function**. Calling it gives you a **generator object**, an iterator that can resume the function's execution. The body starts when the consumer first calls `next()`.

```python
def iter_quantities(lines):
    accepted = 0
    for line_no, raw_line in enumerate(lines, start=1):
        print("read", line_no)
        text = raw_line.strip()
        if not text:
            continue
        quantity = int(text)
        accepted += 1
        yield accepted, quantity


stream = iter_quantities(lines)
print("created")
print("preview", next(stream))
```

```text
created
read 1
read 2
preview (1, 2)
```

The line `created` comes before both `read` messages. When `next(stream)` asks for a result, the loop reads line 1, skips it because it is blank, and reads line 2 before pausing at `yield`. One call to `next()` asks for one **result**, so it may read several input lines. The source cursor has passed line 2 and the local variable `accepted` is 1. That is enough information to find and number the next valid record correctly.

## Where the next call resumes

Read this table from top to bottom for the same `stream` object. The “Input read” column follows the source cursor. The `accepted` column tracks the local state at the pause, which gives the next accepted record its number.

| Operation on `stream` | Input read | `accepted` at the pause | Consumer receives |
| --- | --- | ---: | --- |
| Call `iter_quantities(lines)` | none | uninitialized | generator object |
| First `next(stream)` | 1, 2 | 1 | `(1, 2)` |
| Second `next(stream)` | 3, 4 | 2 | `(2, 5)` |
| Third `next(stream)` | 5 | 3 | `(3, 3)` |
| `next(stream, None)` | end of source | function finishes | `None` |

The second call resumes immediately after line 2's `yield`. The loop reads line 3 and skips it. The counter increases at line 4, just before the generator returns `(2, 5)` to the caller. On the fourth request the loop runs out of input. The function reaches its end, as it would after a terminating `return`, and the iterator signals `StopIteration`. The second argument to `next(stream, None)` converts exhaustion into a default value. A `for` loop also understands that signal and stops on its own.

```python
print(next(stream))
print(next(stream))
print(next(stream, None))
```

```text
read 3
read 4
(2, 5)
read 5
(3, 3)
None
```

Think back to the cursor diagram from the iterator lesson. Before you look at it, put yourself at the point just after the preview. Read the positions in the diagram as progress through the source, then use the table above to add the `accepted` counter.

![The iterator cursor moves from item to item and retains its position when the same object is used again.](/images/lessons/python-iterator.svg)

The diagram shows how much of the source has been consumed. The table shows that a blank line still moves the cursor forward between pauses. The counter increases only when the generator produces a result. To start over with the `lines` list, create another `iter_quantities(lines)`. Two generator objects have independent local variables and will create independent cursors for that list. Pass the same source iterator to both, though, and they will take turns advancing its shared cursor.

## Deferring work also defers errors

Replace line 4 with `"bad"` to see when a bad quantity is found. You might put `try` around the call that creates the generator, expecting `int()` to run at that point. The same preview shows which work that `try` block actually covers.

```python
bad_lines = ["\n", " 2\n", "\n", "bad\n", " 3\n"]
try:
    broken = iter_quantities(bad_lines)
except ValueError:
    print("invalid quantity")

print("created")
print("preview", next(broken))
print("next", next(broken))
```

```text
created
read 1
read 2
preview (1, 2)
read 3
read 4
ValueError: invalid literal for int() with base 10: 'bad'
```

Line 2 came back successfully. The exception arrives on the next request, when line 4 reaches `int()`. The generator then finishes because the exception escaped its body. Put the error handling around **consumption**, where the failing operation runs. The generator still owns the filtering rule. The consumer chooses how to report the error or restart with corrected input.

```python
broken = iter_quantities(bad_lines)
print("preview", next(broken))
try:
    print("next", next(broken))
except ValueError:
    print("invalid quantity")
print(next(broken, "done"))
```

```text
read 1
read 2
preview (1, 2)
read 3
read 4
invalid quantity
done
```

Deferring reads also affects resource lifetime. If `lines` is a file opened by `with`, creating `iter_quantities(file)` inside the block and consuming it outside attempts the first read after the file has closed. Run the preview or loop while the file is open. If the generator should own the file, place `with` in its body around the loop. When the consumer stops early, explicitly close that generator so its `with` block can release the resource.

## From one preview to a pipeline

If the source contains only blank lines, the first `next(stream, None)` checks the entire input and returns `None`. On a long input with an early valid line, the preview stops early, just as it did at line 2. In both cases the consumer asks for one item. The source reads up to the point where it can produce that item or reaches the end. If a later step calls `list(stream)`, it consumes all the remaining results and keeps them in memory. The whole pipeline's memory use depends on what each step chooses to retain.

In Practice, use the same reasoning to preview the first nonblank **line of text**. Strip whitespace before deciding whether a line is blank. The first request should stop on a line that has content. An input consisting entirely of blanks runs out before any value is yielded.

A preview knows how to pull a single item. [The itertools lesson](/#/lesson/python-advanced-itertools/learn) uses the same pull mechanism to join two sources, take at most a fixed number of items, or group the items into batches.
