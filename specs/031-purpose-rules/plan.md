# Plan 031: More of the purpose in plain words
From: spec.md (approved in chat 2026-10-31) · Approved by: koldbreaks@gmail.com

## Design
- `meaning.py`: `case_words`, `share` (X / SUM(X) OVER (), times 100, rounded),
  `strip_default` (COALESCE(x, 0)), `expression_words` using them; `values_list` for a
  CTE that is a VALUES list; a VALUES source reads "a fixed list of N rows".
- `narrative.py`: per-key groups described by their output columns (`_output_phrases`,
  phrases sharing a verb joined), id counts as nouns, keys kept only to sort by moved to
  the order ("the segment's sort key"), LEFT JOIN from the keys' table noted.

## Proof
- `test_narrative.py`: the user's query (`tests/rfm_segments.sql`) word for word; the
  other purposes updated to the new wording ("count the orders", "their total").
- `test_meaning.py`: CASE, VALUES and a share in a summary.
