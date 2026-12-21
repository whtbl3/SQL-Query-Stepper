# Review: Patterns Overview, "Introducing Data Engineering Design Patterns"

Standard: owner's "Academic, Editorial & Interview Assessment Standard" (2026-12-03).
Review type: **author self-review only.** The owner does the independent review personally.
Nothing here is PASS until then.

Where: `frontend/src/learn/system/PatternsOverview.tsx` (the article is in the component, because
its figures are components, not Markdown). Written vi and en side by side; figure labels and code
comments are English in both (owner, 2026-12-03), and figures carry short labels only. Route `#/system/pattern`; the library is
`#/system/pattern/library`.

## Structure

Six sections in one continuous article. Each section picks up a thread from the one before it:

1. **Why patterns matter.** One `daily_revenue` job. Figure 1 shows four failure points, each linked
   to its family. One failure (a retry appending twice) is followed in time (Figure 2) and in data
   (the before/after tables).
2. **What a pattern is.** Definition, its history (Alexander 1977, GoF 1994), and a comparison with
   algorithm, tool and best practice.
3. **Software to data.** A comparison table, then the same job with two write calls, one of which
   is Data Overwrite.
4. **Anatomy.** Six parts (Figure 3), then Dead-Letter as the worked example: a flow (Figure 4) and
   the six parts filled in. Its limit (ledgers) and its consequence (replay must be idempotent)
   lead into the next family.
5. **Landscape.** Three flow families and six cross-cutting ones (Figure 5), then one CDC pipeline
   that touches five of them.
6. **Interviews.** Four-step reasoning (Figure 6), then a weak and a strong answer to the same
   question. Ends by pointing to Idempotency, using its live pattern and question counts.

## Accuracy

| Claim | Status |
|---|---|
| Konieczny, *Data Engineering Design Patterns*, O'Reilly, April 2025; Ch. 1 "Introducing Data Engineering Design Patterns" | Verified (O'Reilly listing, ch01 page) |
| The nine families follow the book's grouping | **Not fully verified.** Chapters 4, 6, 8, 9 and 10 and the appendix were confirmed; 2, 3, 5 and 7 were not. The text says the grouping only "tham khảo" the book. |
| Alexander et al., *A Pattern Language*, 1977: a pattern is a recurring problem plus the core of its solution, reusable without repeating it exactly | Paraphrased. Published copies of the quote differ in wording, so it is not quoted. |
| GoF 1994, 23 patterns, Observer / Factory Method / Adapter | Common knowledge |
| `overwritePartitions()` replaces only the partitions in the DataFrame (Iceberg) | Verified earlier: iceberg.apache.org/docs/nightly/spark-writes |
| `INSERT OVERWRITE` without `PARTITION` in `static` mode may replace the whole table | Same source |
| A consumer restarts from the last committed offset, so it hits the same bad record again | Standard Kafka consumer behaviour |
| Dead-Letter does not fit when every record must be applied (ledger) | Reasoning, stated as such |
| The incident timeline and the revenue numbers | **Illustrative scenario**, not a reported incident. The text frames it as an example ("Lấy một job…"). |

## Self-assessed rubric (1–5)

| Dimension | Score | Note |
|---|---|---|
| Conceptual accuracy | 4.5 | One unverified grouping claim, worded softly |
| Narrative continuity | 4.5 | One job runs through sections 1 to 3; Dead-Letter links to Idempotency |
| Mechanistic reasoning | 4.5 | The retry failure is traced in time and in data |
| Cognitive load | 4 | Five tables plus six figures; the interview table may be one too many |
| Visual pedagogy | 4.5 | Each figure carries something prose carries badly |
| Interview relevance | 4 | One worked answer; no exercise on this page (by design: the library holds them) |

Weighted (A35/E30/S25/L10, S scored as interview relevance): about **4.4**. My scores; not raised
to clear the gate.

## Owner decisions (2026-12-03)

- Approved ("Duyệt") the overview and the reading figures.
- The six-part anatomy is **not** the book's structure. Chapter 1 lists these traits: predefined and
  customizable template, contextualization, reusability, consequences, and time saving with a common
  vocabulary (the last two in one bullet). Source: the owner, from the book.
- The article now has two separate sections:
  - "What makes a design pattern?" follows those traits, in Chalkline's own words and examples
    (Data Overwrite scope, Merger for a 50M-row table, Dead-Letter across Kafka, Spark and Flink).
  - "How Chalkline analyzes a pattern" is Chalkline's own six-part framework (Context & Problem,
    Constraints, Solution & Mechanism, Applicability, Consequences & Trade-offs, Implementation).
    The text says it is Chalkline's framework, not the book's. Figure 3 and the Dead-Letter table
    use it, and the table gains an Implementation row (`foreachBatch`; a `orders.dlq` topic before
    committing the offset).

## Open questions for the owner

2. The English text is my own translation and has had no separate pass yet.

## Update 2026-12-03: figures in the pattern readings

Each of the seven pattern readings now has one figure, placed by a `::fig <name>` line where the
mechanism is explained (`readingFigures.tsx`; the build rejects unknown names):

| Pattern | Figure | Shows |
|---|---|---|
| Fast Metadata Cleaner | `fmc-mechanism` | Before → metadata remove → rebuild |
| Data Overwrite | `do-scope` | Which partitions each write mode replaces |
| Merger | `merger-merge` | Target + changes → result (update, insert) |
| Stateful Merger | `smerge-order` | Out-of-order arrivals with and without the lsn check |
| Keyed Idempotency | `keyed-boundary` | Key and effect inside one transaction |
| Transactional Writer | `tx-commit` | Invisible files → one commit → readers |
| Proxy | `proxy-swap` | The view before and after the swap |

Claims in the figures repeat the readings (already reviewed above and in `idempotency-rest.md`);
no new facts were added.
