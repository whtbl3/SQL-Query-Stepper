---
schema_version: 1
title: "Text, Bytes, and UTF-8"
description: "Encode text and handle invalid UTF-8 bytes."
---

# Text, Bytes, and UTF-8

## Characters and bytes are different things

A `str` is text: Python works with its characters. A `bytes` object is a sequence of byte values from 0 to 255. When text must cross a file or interface that accepts bytes, an **encoding** converts the string to bytes. When bytes arrive, we need the encoding that was used to **decode** them back into text.

UTF-8 is a common encoding. Do not assume that one character is one byte: many characters need several UTF-8 bytes. Nor does `str(bytes_value)` decode content; it creates a representation of the bytes object instead of interpreting it with an encoding.

## Two directions of conversion

```python
text = "café"
raw = text.encode("utf-8")
print(raw.hex())
print(raw.decode("utf-8"))
```

```text
636166c3a9
café
```

`encode` goes from `str` to `bytes`; `decode` goes from `bytes` to `str`. The hex string shows that the final character uses more than one byte. With the wrong encoding or invalid byte sequences, `decode` can raise `UnicodeDecodeError`.

## Encoding is a boundary decision

Python strings are text; binary files and sockets carry bytes. To cross that boundary, both sides must agree on an encoding. `text.encode("utf-8")` does more than change type: it chooses a representation for characters as bytes. `raw.decode("utf-8")` reverses that rule. If one side encodes with one scheme and the other decodes with another, the result can be wrong even without an exception. Encoding is therefore part of the data contract, much like a file format.

In the example, the first three characters of `"café"` match single ASCII bytes, while the last character uses `c3 a9` in UTF-8. `len(text)` and `len(raw)` need not match. For a field-length limit, ask whether the limit concerns characters or storage bytes. An API that accepts at most 20 bytes cannot always be validated by assuming every character in a `str` occupies one byte.

## Keep the boundary clear

In text-processing code, keep data as `str` for as long as practical. Convert to `bytes` at a boundary that actually requires bytes, then decode when bytes enter from that boundary. A common mistake is mixing `str` and `bytes` as though they were the same type; Python cannot guess an encoding for us.

When reading a text file, supplying an explicit encoding to `open()` makes results consistent across machines. For undecodable bytes, the program must decide whether to report an error, replace bad characters, or discard data. That is a data-handling decision, not something to hide inside a vague conversion.

## Decide how to handle decode errors

Bytes invalid under UTF-8 make `decode` raise `UnicodeDecodeError` by default. That is useful when data must be exact: the error identifies bad input at the boundary. `errors="replace"` inserts replacement characters, while `errors="ignore"` drops offending bytes. These options may help display untrusted content, but they lose information. Silently discarding bytes is a poor choice for identifiers or data that must be compared exactly.

Distinguish decoding failure from display failure. Correctly decoded text can still look wrong if a font lacks a glyph or a terminal is misconfigured. Changing encodings at random stages usually makes the source harder to locate. Inspect the source bytes, the declared encoding, and then the display environment.

## Keep types consistent through the pipeline

`b"hello"` is bytes; `"hello"` is str. They look similar when printed but cannot be concatenated directly. A content-processing function should clearly accept either decoded text or raw bytes. For text, decode once at the file or network boundary. For a binary protocol, keep bytes and decode only fields that are truly text.

Check: `text` is a `str` of four characters and `raw` is a `bytes` object of five bytes. `str(raw)` produces a representation of the bytes object; `raw.decode("utf-8")` actually interprets its contents as text.
## Variation: count bytes and handle invalid bytes

A character limit differs from a byte limit. For undecodable data, `errors="replace"` marks the bad position with a replacement character:

```python
text = "café"
raw = text.encode("utf-8")
print(len(text), len(raw))
print(b"A\xffB".decode("utf-8", errors="replace"))
```

```text
4 5
A�B
```

`é` uses two UTF-8 bytes, so byte count exceeds character count. Byte `ff` is invalid UTF-8 and becomes `�`. Replacement is useful when the aim is to display readable portions; for identifiers requiring exactness, it can lose important information.

## Three text/bytes boundary mistakes

**Concatenating `str` and `bytes` directly.** Python does not pick an encoding for you:

```python
text = "Hello "
raw = b"Maya"
print(text + raw)
```

```text
TypeError: can only concatenate str (not "bytes") to str
```

If `raw` is UTF-8 text, use `text + raw.decode("utf-8")`. If the output should be bytes, encode `text` and then join two bytes objects. Choose one consistent type at the boundary.

**Decoding invalid bytes as UTF-8.** The default reports an error rather than silently changing data:

```python
raw = b"A\xffB"
print(raw.decode("utf-8"))
```

```text
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 1
```

Use the source's actual encoding if it is not UTF-8. If only readable display matters, deliberately choose `errors="replace"`. `errors="ignore"` drops bad bytes and can make distinct identifiers look alike.

**Using `str(raw)` as if it decoded.** That call creates a representation of the bytes object:

```python
raw = "café".encode("utf-8")
print(str(raw))
print(raw.decode("utf-8"))
```

```text
b'caf\xc3\xa9'
café
```

Use `.decode("utf-8")` when text is needed. The `b'...'` representation helps debug bytes but is not the original text content.

## Edge cases and limits

An empty string encodes to `b""`; empty bytes decode to `""`. ASCII belongs to UTF-8, so `"A"` occupies one byte, while many other characters need more. `len(str)` counts Python code points and may not match how readers count visible characters with combining marks. An API whose limit is in bytes needs `len(text.encode("utf-8"))`, not only `len(text)`. For display trouble, distinguish source bytes, decoding, and font or terminal. Random encoding changes can further corrupt data.

## Summary

- `encode` changes `str` to `bytes` under a chosen encoding.
- `decode` changes `bytes` to `str` under the same encoding.
- Character count and UTF-8 byte count can differ.
- Do not directly join `str` and `bytes`, and do not use `str(raw)` to decode.
- Choose bad-byte handling based on whether accuracy or partial display is required.

The next lesson uses closures and decorators to wrap function calls while keeping track of where state lives.
