---
schema_version: 1
title: "Text, Bytes, and UTF-8"
description: "Encode text and handle invalid UTF-8 bytes."
---

# Text, Bytes, and UTF-8

## Displayed text needs a storage representation

Python can manipulate `"é"` as text, while files and networks carry a concrete byte representation. If writer and reader disagree on encoding, decoding can fail or produce incorrect text.

`str` represents Unicode text; `bytes` represents byte values. **Encoding** turns text into bytes and **decoding** reverses the operation. The course explicitly uses UTF-8 at text-file boundaries.

```text
str "é"
    ↓ encode("utf-8")
bytes b'\xc3\xa9'
    ↓ decode("utf-8")
str "é"
```

One character is not necessarily one byte. This character occupies two UTF-8 bytes. A 100-byte limit is therefore not a 100-character limit.

Earlier `encoding="utf-8"` asked text-file objects to handle this conversion. Separating the steps now makes the boundary visible.

## Follow one execution

```python
text = "é"
payload = text.encode("utf-8")
print(len(text))
print(len(payload))
print(payload.decode("utf-8"))
```

```text
1
2
é
```

The example measures the same data in two forms. Its str length is one. Its UTF-8 representation has two bytes. Decoding restores the original letter. The lengths answer different questions.

## A bytes representation differs from decoded text

The `b` prefix and escapes signal a bytes representation. Two commonly confused conversions produce different text meanings.

```python
payload = "é".encode("utf-8")
print(str(payload))
print(payload.decode("utf-8"))
```

```text
b'\xc3\xa9'
é
```

The first describes binary data for inspection; the second restores user-facing text. Unexpected escapes in a report can indicate use of a debug representation instead of decoding at the correct boundary.

## What does len count?

`len(text)` is 1 for one Unicode code point; `len(payload)` is 2 bytes. Some user-perceived characters consist of several code points, so even string length is not always visual character count.

Arbitrary byte slicing can split a UTF-8 sequence and cause `UnicodeDecodeError`. Decode correctly before character-level operations unless deliberately implementing binary or incremental text processing.

## Do not silently discard encoding problems

Ignoring decode errors may keep execution going while deleting data. That is risky for names and identifiers. Determine the source encoding from its contract or metadata first.

`str(payload)` is not equivalent to `payload.decode("utf-8")`. It commonly produces the bytes object's representation, including `b` and escapes, rather than decoding its contents.

Keep internal text processing in `str` and encode or decode at explicit boundaries. Cleaning, comparison, and formatting then need not guess which kind of data they receive.
