---
schema_version: 1
title: "Combining, Slicing, and Batching with itertools"
description: "Combine streams and batch them while consuming on demand."
---

# Combining, Slicing, and Batching with itertools

## Reuse common traversal operations

Processing several sources often involves chaining, previewing, and grouping items. Handwritten loops for each can obscure the task behind cursor and counter management.

`itertools` supplies iterator-building tools. `chain` concatenates sources, `islice` selects a positional portion, and `batched` groups items into tuples. `batched` is available in the course's Python 3.12 target.

```text
["A", "B"] + ["C", "D", "E"]
        ↓ chain, no combined list yet
Stream A → B → C → D → E
        ↓ islice(..., 2)
Preview A, B; original stream now has C, D, E
```

Previewing consumes the iterator. To process those items again, retain and reconnect them or choose a different source design.

The example stores two preview items and uses `chain(preview, stream)` to recover the complete processing sequence while retaining only the bounded preview.

## Follow one execution

```python
from itertools import batched, chain, islice
first = ["A", "B"]
second = ["C", "D", "E"]
stream = chain(first, second)
preview = list(islice(stream, 2))
print("Preview:", preview)
for batch in batched(chain(preview, stream), 2):
    print(batch)
```

```text
Preview: ['A', 'B']
('A', 'B')
('C', 'D')
('E',)
```

islice pulls A and B from stream. The stream now resumes at C. A second chain puts the previewed items back at the front of processing. The batches are A B, C D, and E.

## Groupby groups adjacent runs

Separate runs of A around B reveal that `groupby` does not globally collect equal keys. Each group is consumed while it is current.

```python
from itertools import groupby

for key, group in groupby(["A", "A", "B", "A"]):
    print(key, list(group))
```

```text
A ['A', 'A']
B ['B']
A ['A']
```

There are two separate A groups. Global grouping needs another design, such as sorting when reordering is appropriate. Group iterators also share the underlying source, so consume or store needed data before advancing further.

## The last batch may be short

Five items batched by two produce `('A', 'B')`, `('C', 'D')`, and `('E',)`. A shorter last batch is normal in Python 3.12. Applications requiring full batches must define how to handle the remainder. Batch size must be a supported positive integer.

`islice` advances an iterator rather than jumping randomly through a list. Skipping an initial segment consumes it, and negative indexing from an unknown stream end is unsupported.

## Recognize tasks rather than memorize the catalog

`pairwise` supplies neighboring pairs; `accumulate` supplies running results. `groupby` groups adjacent equal keys, not all equal keys scattered through a source. Global grouping requires appropriate ordering or another aggregation approach.

`tee` exposes separate consumers but may buffer values when one falls behind. It is not a memory-free duplication mechanism. Infinite sources such as `count` need bounds for finite tasks; converting them directly to a list never finishes.

Recognize chaining, slicing, and batching needs, then consult the tool's limits. Next we manage resource cleanup when such workflows complete or fail.
