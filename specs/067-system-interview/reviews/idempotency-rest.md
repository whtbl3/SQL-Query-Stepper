# Review: Idempotency, the other six patterns, the mixed questions and the CDC case

Standard: owner's "Academic, Editorial & Interview Assessment Standard" (2026-12-03), applied the
same way as the Fast Metadata Cleaner benchmark (`fast-metadata-cleaner.md`).
Review type: **author self-review only.** The independent review (§11) is done by the owner, who
reads it personally (decided 2026-12-03). No decision below is PASS until then.

## Changes that apply to every item

- **Identifiers are English** (owner, 2026-12-03): tables, columns, values, events and paths
  (`click_events`, `orders`, `customer_id`, `status = 'delivered'`, `processed_events`). Prose stays
  Vietnamese. This applies to the published FMC page too.
- **Readings rewritten as narrative.** Each one follows context → problem → mechanism → failure →
  trade-off. One scenario per pattern, shared with that pattern's questions.
- **Sources** listed under each reading (the "Sources" table below).
- **Hints:** graduated, 2 for Junior and 3 for Middle, 2 per case. None names the pattern or the
  right option.
- **Distractors** rebalanced so the right option is not the longest one or the only specific one.
  Every right option's explanation now starts with "Đúng."

## Accuracy findings fixed

| Where | Previous claim | Problem | Fix |
|---|---|---|---|
| `sys-ow-backfill-90d`, step 1 | Write to a branch, audit, publish | `fast_forward` needs `main` to be an ancestor of the branch. The daily pipeline keeps committing to `main`, so publishing would fail. | Right option: each batch of days becomes a staged WAP snapshot that is cherry-picked into `main`. The branch + fast-forward option stays as a distractor and explains why it fails. |
| `sys-ow-late-rows-wipe`, spoken answer | Roll back to the earlier snapshot | Rolling back the whole table also discards the hourly writes made after it. | Read 14/11 from the earlier snapshot by time travel, then overwrite only that partition. Rolling back the whole table is listed as a pitfall. |
| `sys-merge-or-overwrite` | No constraints given; "overwrite the whole table" was wrong yet also described as correct | **Fairness:** the overwrite option was valid as stated. | The prompt adds a change file and a 2-hour, production-impacting full read. |
| Merger reading | "MERGE does not know a key has disappeared from the source" | Not true for full-snapshot sources: Delta 2.3+/2.4+ has `WHEN NOT MATCHED BY SOURCE`. | States both cases, and warns that the clause deletes in bulk when a source batch is incomplete. |
| `sys-merge-dup-source` | "Delta, Iceberg and Snowflake reject by default" | Snowflake's documentation describes the result as nondeterministic and advises `GROUP BY`. I did not find a source for an error raised by default. | Iceberg/Delta reject; Snowflake nondeterministic. |
| `sys-smerge-out-of-order` | "Producer retry delivers the old event later" | An idempotent producer (the default since Kafka 3.0) keeps order with up to 5 requests in flight. | The scenario states a producer with idempotence off and 5 requests in flight. A new distractor, "enable idempotence and stop there", covers replay and backfill. |
| `sys-keyed-choose-key`, CDC case step 2 | "Producer retry writes the same event at two offsets" | Same reason: idempotent producers deduplicate their own retries. | Duplicates now come from the upstream service resending, or the CDC connector replaying from its last stored position. |
| CDC case step 3 | Tombstone kept "at least 48 h" | The 30-day backfill replays older changes, so a deleted order whose tombstone was purged after 48 h is re-inserted. | Retention must cover the 48 h lateness **and** the backfill window, or the backfill must rebuild from a source snapshot. Trade-off updated. |
| CDC case step 4 | "Spark exactly-once is end-to-end only when…" | The MERGE runs in `foreachBatch`, which the docs say is at-least-once by default. | The prompt states `foreachBatch`; the explanation cites the at-least-once default. |
| CDC case step 5 | "Iceberg retries the commit on conflict" | When stream and backfill rewrite the same files, Iceberg rejects one MERGE (a data conflict) instead of re-applying it. | The job re-runs the rejected batch. That is safe because the LSN-conditioned MERGE gives the same result. |
| Matching question | "Drop/truncate partition only changes metadata" | Same error as the benchmark: Hive managed tables delete the directory. | Guarantees per system stated. |

## Per-item rubric (1–5, self-assessed)

Weights: Academic 35, Editorial 30, Assessment 25, Learning 10. A = Academic average, E = Editorial,
S = Assessment, L = Learning; W = weighted.

| Item | A | E | S | L | W | Conceptual accuracy | Lowest criterion | Self-assessed status |
|---|---|---|---|---|---|---|---|---|
| Data Overwrite (reading, 3 questions, ordering, case) | 4.4 | 4.3 | 4.3 | 4.0 | **4.31** | 5 | Visual pedagogy 3 | Ready for owner review |
| Merger (reading, 3 questions) | 4.3 | 4.3 | 4.1 | 4.0 | **4.23** | 5 | Pedagogical depth 3 (no Senior) | Ready for owner review |
| Stateful Merger (reading, 1 question) | 4.1 | 4.3 | 3.7 | 3.8 | **4.03** | **4, see open question 1** | Assessment coverage 3 | REVISE |
| Keyed Idempotency (reading, 2 questions) | 4.3 | 4.3 | 4.1 | 4.0 | **4.22** | 5, see open question 2 | No Senior 3 | Ready for owner review |
| Transactional Writer (reading, 1 question) | 4.3 | 4.3 | 3.6 | 3.8 | **4.07** | 5 | Assessment coverage 3 | REVISE (needs a Junior question) |
| Proxy (reading, 1 question) | 4.1 | 4.2 | 3.5 | 3.8 | **3.97** | 5 | Assessment coverage 3 | REVISE (needs Middle) |
| Overview + 2 mixed questions | 4.2 | 4.1 | 4.2 | 4.0 | **4.15** | 5 | Overview reading is still list-shaped (narrative continuity 3) | REVISE |
| CDC case (`sys-idem-order-pipeline`) | 4.4 | 4.2 | 4.3 | 4.0 | **4.29** | 5 after fixes | Distractor length 3 (some one-line distractors) | Ready for owner review |

The scores are mine. I did not raise any score to clear the gate. The items marked REVISE fail
it for lack of questions, not because of accuracy. Adding questions there is completing the
Idempotency family, not adding a new pattern family.

## Open questions for the owner

1. **Stateful Merger naming.** As I remember the book, Stateful Merger keeps a state table that
   maps each run to the target table's version, so a backfill can restore that version before
   re-merging. The reading covers both that and the per-row version comparison (LSN), but the
   question only tests the per-row version. You have the book: if its definition is the state
   table, the question belongs under Merger and Stateful Merger needs a question about restoring
   the version.
2. **Keyed Idempotency naming.** As I remember it, the book's version derives output keys
   deterministically so that a rerun writes the same keys. The reading and questions here are about
   idempotency keys for side effects. Both are keyed idempotency; please check which one the book
   means.
3. The overview reading is still four questions in a list. Rewrite it as prose, or keep the
   checklist because it is the group page?

## Sources used (verified by search on 2026-12-03)

| Claim | Source |
|---|---|
| Static vs dynamic overwrite, `overwritePartitions()` | https://iceberg.apache.org/docs/nightly/spark-writes/ |
| Iceberg prefers MERGE INTO over INSERT OVERWRITE | https://iceberg.apache.org/docs/1.8.0/spark-writes |
| WAP with branches, `fast_forward` | https://iceberg.apache.org/docs/1.6.1/branching/ |
| Optimistic commits, re-apply when assumptions hold | https://iceberg.apache.org/docs/1.7.2/reliability |
| MERGE data conflicts are not auto-retried | https://aws.amazon.com/blogs/big-data/manage-concurrent-write-conflicts-in-apache-iceberg-on-the-aws-glue-data-catalog (vendor blog) |
| `WHEN NOT MATCHED BY SOURCE` versions | https://docs.delta.io/3.1.0/delta-update.html |
| Multiple source rows matching one target row | https://learn.microsoft.com/en-gb/azure/databricks/sql/language-manual/delta-merge-into, https://docs.snowflake.com/en/sql-reference/sql/merge |
| Cherry-pick only append / dynamic overwrite | https://github.com/apache/iceberg/blob/main/docs/docs/spark-procedures.md |
| `txnAppId`/`txnVersion` | https://docs.delta.io/2.0.2/delta-streaming.html |
| `foreachBatch` at-least-once by default | https://learn.microsoft.com/azure/databricks/structured-streaming/foreach |
| Producer reordering when idempotence is off | https://kafka.apache.org/36/configuration/producer-configs, KAFKA-10595 |
| Debezium records the WAL position per event; may re-send after restart | Red Hat Debezium 2.3 PostgreSQL guide; DBZ-897 (issue tracker) |
| Stripe idempotency keys kept ≥ 24 h | https://docs.stripe.com/api/idempotent_requests |

## Not verified, and worded to avoid depending on it

- Cherry-pick limited to append and dynamic overwrite snapshots: confirmed in the Iceberg Spark
  procedures doc (https://github.com/apache/iceberg/blob/main/docs/docs/spark-procedures.md), so
  each backfill batch must use dynamic overwrite (`overwritePartitions()`), not static.
- The per-row LSN monotonicity rests on PostgreSQL row locks (a later writer of the same row waits
  for the earlier one to commit). This is reasoning from the locking docs, not a Debezium
  guarantee.
- The Iceberg multi-match error comes from a mailing-list copy of a PR, not from the user docs.

## Update 2026-12-03: questions added to the thin patterns

| Pattern | New question | Level | Objective |
|---|---|---|---|
| Stateful Merger | `sys-smerge-version-source` | Junior | Choose a version column that reflects the order of changes at the source |
| Transactional Writer | `sys-tx-half-visible` | Junior | Recognise partial reads when files appear one by one; choose a commit mechanism |
| Proxy | `sys-proxy-cleanup` | Middle | Clean old versions without breaking running queries or the version in use |

Each has graduated hints, balanced options and a "why" for every option. With these, the three
patterns have a Junior and a Middle question each. Self-assessed Assessment coverage rises from 3
to 4, which moves Stateful Merger (pending open question 1), Transactional Writer and Proxy to
about 4.2. None has a Senior question yet. Still awaiting the owner's review.
