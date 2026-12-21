# Review: Fast Metadata Cleaner (editorial benchmark)

Standard: owner's "Academic, Editorial & Interview Assessment Standard" (2026-12-03).
Review type: **author self-review only.** No independent technical or editorial review has
taken place yet (§11). The decision below is therefore not a PASS.

| Field | Value |
|---|---|
| Content | `pattern:idempotency/fast-metadata-cleaner`: reading, `sys-fmc-why-fast`, `sys-fmc-gap` |
| Type | Pattern reference + 2 interview questions (single choice) |
| Levels | Junior (`sys-fmc-why-fast`), Middle (`sys-fmc-gap`). No Senior question yet |
| Decision | **Ready for independent review** (self-assessed scores meet the gate; not PASS until §11 is done) |

## Update 2026-12-03 (after owner approval of the benchmark)

Identifiers are English, as the owner asked: `su_kien_click` → `click_events`, `ngay` → `event_date`,
`ma_nguoi_dung` → `user_id`, and the run directory → `.../event_date=2026-11-15/run=.../`.
The owner approved the benchmark's direction and does the independent review personally.

## Competency objectives

- `sys-fmc-why-fast`: explain why dropping a whole partition costs far less than a row-level
  delete on a file-based table, and what each cost depends on.
- `sys-fmc-gap`: recognise a failure caused by delete and write sitting in two commit
  boundaries, and choose a way to replace a partition on a table without transactions so
  readers never see it empty.

## What changed from the previous version, and why

| Previous passage | Problem (criterion) | Revision |
|---|---|---|
| "Xóa cả phạm vi bằng thao tác chỉ đổi metadata: TRUNCATE, DROP PARTITION…" | **Conceptual accuracy:** a Hive managed `DROP PARTITION` also deletes the partition directory (on S3, object by object). On an external table it leaves the files in place. Iceberg's `DELETE` is metadata-only only when the filter covers whole partitions. | A per-system table that separates what each operation actually does. |
| Junior option "DROP PARTITION chỉ bỏ tham chiếu tới thư mục/file" marked right | **Incorrect reference answer** for Hive managed tables (blocking condition §10). | The question now uses Iceberg, where the claim is documented; the Hive behaviour moved to "changes when". |
| Four bullets: idea / when / risk / mitigation | **Narrative continuity, mechanistic reasoning:** no causal chain; "rủi ro chính: xóa và ghi là hai bước" was stated without showing the state. | Prose that runs from context to failure to fix, with one scenario (`su_kien_click`, `2026-11-15`, 1.2 billion rows, 9,000 files) throughout, and a failure timeline table. |
| Middle prompt used `doanh_thu`, a table unrelated to the reading | **Contextual completeness:** the scenario changed without a reason. | The same `su_kien_click`, stated as "still on Hive". |
| "Lúc 02:17 một executor bị thu hồi và job fail" | **Conceptual accuracy:** losing one executor makes Spark retry the task; it does not fail the job. | "executor bị thu hồi nhiều lần, task hết số lần thử lại, job fail". |
| Middle right option longer and more specific than the distractors | **Distractor quality:** the answer could be spotted by its length. | Options balanced in length and detail; the directory example moved into the explanation. |
| Tags `pattern:…` sent to the browser with every question | **Answer leakage** in mixed questions. | Tags and objectives now return only with the verdict (server side, tested). |
| No hints | **Scaffolding.** | Graduated hints: 2 for Junior, 3 for Middle. Each points at a constraint or a system state, never at the answer. |
| Middle distractor "Đổi DROP PARTITION thành DELETE" | **Distractor quality:** not a mistake an engineer would actually make here. | Replaced by Spark `INSERT OVERWRITE`. It is a plausible fix that still leaves a gap on Hadoop-FS tables (SPARK-24194). |

## Rubric (1–5, self-assessed, evidence in the column on the right)

| Area | Criterion | Score | Evidence |
|---|---|---|---|
| Academic 35% | Conceptual accuracy | 5 | Each per-system claim is tied to a source below. Guarantees are separated: metadata-only delete vs directory delete vs atomic replace. |
| | Pedagogical depth | 4 | Covers why the problem exists (files are not edited in place), how it works, how it fails, when it applies and when it does not. No Senior question yet. |
| | Mechanistic reasoning | 5 | Timeline shows the state at each moment. Commit boundary named as the root cause. |
| | Engineering rigor | 4 | Version- and type-dependent behaviour is flagged (external vs managed, Trash vs PURGE). Hive external partition behaviour rests on Cloudera docs and a community answer, not on the Apache manual. |
| | Production realism | 4 | Retry exhaustion, dashboard at 09:00, a constraint against migrating this quarter. Numbers (9,000 files, 1.2 billion rows) drive the cost argument. |
| | Trade-off reasoning | 4 | Double storage, cleanup timing, partition-at-a-time replacement, over-fine partitioning. |
| | Transferability | 4 | Same principle across Iceberg, Delta, PostgreSQL and Hive, with different guarantees stated. BigQuery left out: sources disagree on whether partition-decorator replace is atomic. |
| | Evidence | 4 | 5 sources with URLs. One claim (Hive external) still needs the Apache manual checked. |
| Editorial 30% | Narrative continuity | 4 | Each paragraph sets up the next. The per-system table interrupts the prose, but it is the clearest form for that comparison. |
| | Cognitive load | 4 | copy-on-write and merge-on-read are introduced in one sentence; acceptable for Junior+, could use one more clause. |
| | Structural pacing | 5 | Context, problem, mechanism, failure, fix, limits. |
| | Clarity | 4 | Concrete throughout. |
| | Contextual completeness | 5 | One table, one date, one set of numbers across the reading and both questions. |
| | Information density | 4 | No repeated summaries. |
| | Terminology | 5 | commit vs transaction, partition vs file, managed vs external are kept distinct. |
| | Natural writing | 4 | Vietnamese with established English terms (partition, snapshot, commit). Needs a native reviewer pass. |
| Assessment 25% | Validity | 5 | Junior tests the cost model; Middle tests diagnosing a commit boundary. |
| | Difficulty calibration | 4 | Middle requires knowing that Hive has no multi-statement transaction without ACID. |
| | Clarity | 4 | Constraints rule out migrating ("chưa thể chuyển sang table format khác trong quý này"), which separates B from the Iceberg answer. |
| | Distractor quality | 4 | Each distractor is a real engineering mistake. Lengths balanced. |
| | Decision authenticity | 5 | Both are decisions taken in production. |
| | Leakage prevention | 4 | Tags hidden. The page itself names the pattern: acceptable on a pattern page, not in mixed questions. |
| | Fairness | 4 | Single-answer questions; alternatives that would work under other constraints are acknowledged in "changes when". |
| Learning 10% | Active engagement | 4 | A decision before any explanation. |
| | Scaffolding | 4 | Graduated hints. |
| | Feedback quality | 4 | Per-option reasoning, the objective, the trade-off, when the answer changes, a follow-up. |
| | Tone | 5 | Neutral, no praise or blame. |
| | Adaptability | N/A | Not implemented; nothing claims it is. |
| | Visual pedagogy | 3 | Tables only (comparison table, failure timeline). No sequence diagram of the commit boundary yet. |

Weighted (N/A excluded): Academic 4.25, Editorial 4.38, Assessment 4.29, Learning 4.0, which
gives **≈ 4.28 / 5**. Conceptual accuracy 5. No criterion below 3. Narrative continuity and
mechanistic reasoning are ≥ 4.

## Verified sources

- Apache Iceberg, Spark writes: `DELETE FROM` is metadata-only when the filter matches whole
  partitions. https://iceberg.apache.org/docs/nightly/spark-writes/
- Apache Hive, LanguageManual DDL (Drop Partitions; Trash and PURGE):
  https://hive.apache.org/docs/latest/language/languagemanual-ddl/
- HIVE-9086, PURGE for dropped partitions: https://issues.apache.org/jira/browse/HIVE-9086
- PostgreSQL TRUNCATE (transaction-safe): https://www.postgresql.org/docs/current/sql-truncate.html
- SPARK-24194, static partition overwrite deletes before the job commits:
  https://issues.apache.org/jira/browse/SPARK-24194
- Cloudera, external table data on DROP (`external.table.purge`):
  https://docs.cloudera.com/runtime/7.3.3/using-hiveql/topics/hive_drop_external_table_data.html

## Remaining limitations

1. The Hive `DROP PARTITION` wording for external tables is not yet checked against the Apache
   manual page. The search results showed the page but not that section.
2. SPARK-24194 was listed as unresolved when searched; behaviour may differ by Spark version
   and by `spark.sql.hive.convertMetastoreParquet`.
3. No Senior question. The level shows "Sắp ra mắt".
4. No English text.
5. Visual pedagogy is 3: a sequence diagram of the two commits would help.
6. Independent technical and editorial review (§11) has not been done.
