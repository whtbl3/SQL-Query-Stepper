# Review: Error Management family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(revision 2, 2026-12-03), integrated locally for the owner's review. The author's own score is
3.83/5, below the 4.2 gate, with conceptual accuracy 4 (gate: 5). Nothing here is PASS.

## Integration notes (in the repo, 2026-12-03)

- Content: `scripts/system_content_error_management.py`, loaded by `scripts/build_system.py`
  (`FAMILY_MODULES`). Idempotency in `catalog.json` is byte-for-byte unchanged.
- Schema converted only, wording untouched: `kind: group`; subgroups as `label/items`;
  `correct` as lists; case steps use `criterion` (from the step title), the step rubric text and
  ids dropped; requirements as (label, value) pairs with short labels added; `scoring` dropped
  (the multi question uses the existing partial credit).
- One content fix: the English Dynamic Late Data Integrator reading contained the Vietnamese
  phrase "thời hạn lưu snapshot"; now "snapshot retention".
- 7 figures built in `readingFigures.tsx` from the spec (B), checked at 1440px.

## Integrator's notes for the owner (not part of the author's self-review)

- Revision 2 fixed what revision 1 was sent back for: prompts 70–114 words, explanations rewritten,
  implausible distractors replaced and option lengths balanced, the watermark/wall-clock
  contradiction removed, years 2025 → 2026.
- Still open: `tradeoff`, `changes_when`, `follow_up` and `spoken` stay terse and mix English
  ("Fast path" in `sys-wd-finance` spoken). Questions have no English. The Junior
  `sys-sl-scope` and `sys-dy-scope` options stay very short.
- I spot-checked the main documented claims (Kafka Connect error defaults,
  `dropDuplicatesWithinWatermark` since 3.5.0, Flink allowed lateness 0 and checkpointing off by
  default, `foreachBatch` at-least-once, NULL in WHERE/NOT) against my own knowledge; I did not
  reopen every source.

---

# C. Self-review — Error Management, revision 2

**Trạng thái: self-review, chờ owner review.** Không phải review độc lập. Ngày đối chiếu nguồn: 2026-12-03. Không có quyền truy cập repo/renderer hoặc file `reviews/fast-metadata-cleaner.md` trong lần này; đã dùng mẫu và yêu cầu bạn cung cấp, không giả định schema thực tế đã tương thích.

## 0. Revision 2 — phản hồi review nội dung

Review bản 1 của người dùng xác định các thiếu sót về câu hỏi, distractor, tiếng Việt, diễn đạt watermark và contract tích hợp. Bản sửa này **chỉ sửa nội dung**, không sửa schema do người tích hợp cho biết có thể tự xử lý schema trong repo. Các ID, node references, helper calls, hình và khóa đáp án được giữ nguyên để dễ merge; không có commit vào repo.

| Nhận xét | Thay đổi | Bằng chứng |
|---|---|---|
| Đề và explain mỏng | Viết lại prompt/explain của 23/23 item, kể cả 5 step của case | So sánh trực tiếp hai Python fragment; xem thống kê phía dưới |
| Distractor yếu và đáp án dài bất thường | Thay các lựa chọn phi thực tế bằng phương án có cơ sở nhưng sai một ràng buộc, cân bằng độ dài | Bảng kiểm độ dài; chưa có blind test ứng viên |
| Tiếng Việt gượng | Bỏ các cách dùng fast path, false clean, disposition và grain không cần thiết trong bản VI; sửa câu về timestamp và giảm giọng tự quảng bá | Soát văn bản; vẫn giữ thuật ngữ kỹ thuật phổ biến và nhãn hình tiếng Anh |
| Watermark / eviction | Sửa cả VI, EN, sys-wd-replay và dedup-state; 09:40 là mốc quan sát; state đã bị dọn theo tiến độ watermark là giả thiết kiểm thử, không suy ra từ giờ đồng hồ | Mở lại Spark docs 3.5.6 API và guide 3.5.8, xem hàng Accuracy; chưa chạy Spark |
| Năm kịch bản | Chuyển từ 2025 sang 2026; giữ ngày 12/11 và quan hệ các ngày lookback để không làm lệch dữ liệu | Toàn bộ source không còn 2025; không ép cùng ngày 15/11 của Idempotency vì hai family có tình huống riêng |
| Schema không khớp | Giữ nguyên contract của gói v1 theo phạm vi sửa nội dung. Người tích hợp đã chỉ ra lỗi cụ thể; xem mục 6 | Không tuyên bố build/renderer tương thích |

Nguồn được mở lại trong lần sửa: [PySpark 3.5.6 — dropDuplicatesWithinWatermark](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html) và [Spark 3.5.8 Structured Streaming Guide](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html). Hai tài liệu mô tả phạm vi dedup theo event time, yêu cầu watermark và loại input quá muộn. Không cung cấp thời hạn eviction theo đồng hồ thực cho ví dụ p17. Mười ba nguồn còn lại kế thừa từ v1, không tuyên bố mở lại toàn bộ trong revision 2.

## 1. Scope và nguồn

- 8 node: 1 family + 7 pattern; 16 bài đọc (8 VI, 8 EN); 23 item: 21 câu riêng (7 Junior, 7 Middle, 7 Senior), 1 mixed multi Middle, 1 Senior case gồm 5 decision, 100 điểm.
- 7 figure specs; mỗi slug xuất hiện một lần trong từng bản ngôn ngữ của pattern tương ứng.
- O'Reilly Chapter 3 xác nhận đủ tên; đã đối chiếu nội dung trích xuất từ bản sách owner từng cung cấp: static lookback cố định; dynamic chọn phạm vi bị thay đổi; Filter Interceptor nhận diện điều kiện loại; Checkpointer lưu tiến trình, không tự bảo đảm exactly-once. Ba subgroup là cách tổ chức riêng của Chalkline, không phải tên subgroup chính thức của sách. Các tình huống, dữ liệu, code và phân tích do Chalkline soạn riêng.
- Tài liệu kỹ thuật được mở trong lần làm việc ban đầu, ưu tiên phiên bản được nêu cụ thể thay vì gắn nhãn latest. Chỉ phạm vi API/engine được nêu mới được kiểm chứng.

- **book** — [Data Engineering Design Patterns, Chapter 3 — public contents](https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html): Names and chapter membership only.
- **connect** — [Kafka 3.9 — Connect User Guide, Error Reporting](https://kafka.apache.org/39/kafka-connect/user-guide/): Sink record error reporting, retry and tolerance settings.
- **cfg** — [Kafka 3.9 — Connect Configs](https://kafka.apache.org/39/configuration/kafka-connect-configs/): Sink DLQ configuration and defaults.
- **spark** — [Spark 3.5.8 — Structured Streaming Programming Guide](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html): Watermark semantics, deduplication, checkpoint recovery and sink guarantees.
- **dedup** — [PySpark 3.5.6 — dropDuplicatesWithinWatermark](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html): API introduced in 3.5.0; streaming watermark requirement and event-time distance.
- **flinkwin** — [Flink 1.20 — Windows](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/): Allowed lateness, default zero, window state and late side output.
- **ice** — [Iceberg 1.9.0 — Spark Writes](https://iceberg.apache.org/docs/1.9.0/spark-writes/): Atomic overwrite, static/dynamic partition scope and MERGE behavior.
- **null** — [Spark 3.5.8 — NULL Semantics](https://spark.apache.org/docs/3.5.8/sql-ref-null-semantics.html): Three-valued logic; filter only accepts TRUE.
- **pgins** — [PostgreSQL 16 — INSERT](https://www.postgresql.org/docs/16/sql-insert.html): ON CONFLICT behavior and conflict target.
- **pgkey** — [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html): Primary key uniqueness and non-null requirement.
- **pgtx** — [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html): Atomicity and visibility of database transaction changes.
- **flinkcp** — [Flink 1.20 — Checkpointing](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/): Checkpoint enablement and durable storage configuration.
- **flinkstate** — [Flink 1.20 — Stateful Stream Processing](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/concepts/stateful-stream-processing/): Consistent source positions, state and replay.
- **flinkguar** — [Flink 1.20 — Fault Tolerance Guarantees](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/connectors/datastream/guarantees/): Source and sink participation in end-to-end guarantees.
- **case_sql** — [Spark 3.5.8 — CASE Clause](https://spark.apache.org/docs/3.5.8/sql-ref-syntax-qry-select-case.html): Searched CASE syntax and boolean conditions.

## 2. Accuracy

Các claim lặp trong bản EN, câu hỏi và hình dùng chung hàng evidence tương ứng. `Verified` nghĩa là đối chiếu tài liệu, không phải kết quả kiểm thử engine.

| Claim / scope | Nguồn | Status |
|---|---|---|
| Family membership and spelling of all seven names; grouping into three subgroups is editorial, not the original book grouping. | [book](https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html) | Verified |
| DLQ: Kafka Connect 3.9 fails fast by default; tolerance none, retry timeout 0, blank DLQ topic. | [connect](https://kafka.apache.org/39/kafka-connect/user-guide/); [cfg](https://kafka.apache.org/39/configuration/kafka-connect-configs/) | Verified |
| DLQ: sink converter/transform errors can be reported to configured topic; destination error handling is connector-specific, not blanket outage recovery. | [connect](https://kafka.apache.org/39/kafka-connect/user-guide/); [cfg](https://kafka.apache.org/39/configuration/kafka-connect-configs/) | Verified |
| DLQ: source identity, disposition, protected payload, retry and durable acknowledgement proposed by Chalkline, not atomic multi-sink behavior of Connect. | [connect](https://kafka.apache.org/39/kafka-connect/user-guide/) | Suy luận, đã nói rõ trong bài |
| DLQ: 10,000 − 20 = 9,980; two-minute SLA and repair timeline. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Dedup: Spark 3.5.0 introduced dropDuplicatesWithinWatermark; streaming DF and watermark required; subset selects identity. | [dedup](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html); [spark](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html) | Verified |
| Dedup: guarantee for earliest/latest event-time distance strictly below threshold; this API drops input older than watermark. | [dedup](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html) | Verified |
| Dedup: event-time progress is not wall-clock TTL; 09:40 is an observation only. Replay after assumed eviction with admissible new timestamp may emit again. | [spark](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html); [dedup](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html) | Verified |
| Dedup: same-value events are distinct; p17+p18=100; hypothetical repeat total 150; sizing estimate 600,000 not memory measurement. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Dedup: long-lived primary key non-null uniqueness; ON CONFLICT policy can protect immutable effects when application validates content. | [pgkey](https://www.postgresql.org/docs/16/ddl-constraints.html); [pgins](https://www.postgresql.org/docs/16/sql-insert.html) | Verified |
| Late detector: Flink event-time window end and allowed lateness default 0; retention of window state until cleanup; late side output is configurable. | [flinkwin](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/) | Verified |
| Late detector: default event-time trigger can fire again for admitted late records. | [flinkwin](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/) | Verified |
| Late detector: Spark watermark-based aggregation guarantee is one-sided; old events may or may not be aggregated. | [spark](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html) | Verified |
| Late detector: separate raw classification and reconciliation, not a claim about precise row-level Spark drops; timestamp plausibility guard is design advice. | [spark](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html) | Suy luận, đã nói rõ trong bài |
| Late detector: d3 event 09:03, arrival 09:12, count 2 → 3 after unique correction. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Static: inclusive D−2..D fixed scope; full input pinned across retry; 30 GB theoretical scan and 1,000+80=1,080. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Static: Iceberg 1.9.0 atomic table overwrite, Spark default static; missing PARTITION clause in static mode replaces all; dynamic mode replaces partitions represented in output. | [ice](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Verified |
| Static: missing zero-day output leaves old partition in dynamic mode; calendar spine, scope validation and revision propagation are proposed remedies. | [ice](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Suy luận, đã nói rõ trong bài |
| Dynamic: source/applied version table and selector are application-owned; no automatic metadata API, no automatic source version atomicity. | Thiết kế / dữ liệu minh họa của Chalkline | Suy luận, đã nói rõ trong bài |
| Dynamic: dirty days 7/6, 12/11, clean 9/9; 20 GB vs 900 GB; false-clean timeline 7→8. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Dynamic: target table overwrite atomic, not automatically atomic with a distinct control store. | [ice](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Verified |
| Dynamic: publish before acknowledgement, mark pinned version, serialize/fence writers and retry idempotently; max event_time is inadequate for old arrivals. | Thiết kế / dữ liệu minh họa của Chalkline | Suy luận, đã nói rõ trong bài |
| Filter: Spark comparison with null yields UNKNOWN; WHERE requires TRUE; NOT UNKNOWN remains UNKNOWN. | [null](https://spark.apache.org/docs/3.5.8/sql-ref-null-semantics.html) | Verified |
| Filter: searched CASE syntax for explicit null checks and ordered reasons. | [case_sql](https://spark.apache.org/docs/3.5.8/sql-ref-syntax-qry-select-case.html) | Verified |
| Filter: 920 accepted + 70 explained misses 10 NULL status/positive amount; classification covers 80. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Filter: common snapshot and rule version, unique dispositions, separate destination completion and publication gate. | Thiết kế / dữ liệu minh họa của Chalkline | Suy luận, đã nói rõ trong bài |
| Checkpointer: Flink restore uses consistent state/source position and replay; source must support rewind. | [flinkstate](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/concepts/stateful-stream-processing/) | Verified |
| Checkpointer: Flink checkpointing disabled by default; configurable interval and storage, durable storage needed in proposed production contract. | [flinkcp](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/) | Verified |
| Checkpointer: end-to-end delivery requires compatible sink participation; checkpoint does not undo independent PostgreSQL commits. | [flinkguar](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/connectors/datastream/guarantees/); [pgtx](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| Checkpointer: Spark micro-batch checkpointLocation, recovery compatibility and foreachBatch default at-least-once, batch ID for custom dedup. | [spark](https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html) | Verified |
| Checkpointer: PostgreSQL primary key and ON CONFLICT DO NOTHING for immutable identities; actual content verification and wait-before-ack are separate application conditions. | [pgkey](https://www.postgresql.org/docs/16/ddl-constraints.html); [pgins](https://www.postgresql.org/docs/16/sql-insert.html); [pgtx](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| Checkpointer: C1 next offset 100, 10×50=500, restored sum 5,500, unprotected append 20 rows. | Thiết kế / dữ liệu minh họa của Chalkline | Minh họa |
| Checkpointer: interval versus actual RTO, monitoring, retention and fault injection are proposed operating criteria, not measured performance. | Thiết kế / dữ liệu minh họa của Chalkline | Suy luận, đã nói rõ trong bài |
| Exact behavior of the user’s sink connector, lease/fencing implementation, source version protocol and production recovery time. No automatic guarantee is asserted. | Không có bằng chứng thực nghiệm | Chưa kiểm chứng |
| Code snippets checked by syntax inspection / documentation, not executed against Spark, Flink, Iceberg or PostgreSQL. | Không có bằng chứng thực nghiệm | Chưa kiểm chứng |
| Chalkline actual renderer schema, zero-based correct, case rubric/scoring and subgroup key names. | Không có bằng chứng thực nghiệm | Chưa kiểm chứng |

## 3. Competency objectives

| Item ID | Level / skill | Competency objective |
|---|---|---|
| `sys-dlq-continuity` | J / diagnosis | Phân biệt lỗi bản ghi và lỗi toàn job. |
| `sys-dlq-outage` | M / operations | Phân biệt cấu hình tolerance với khả năng phục hồi lỗi hệ thống. |
| `sys-dlq-replay` | S / reliability | Thiết kế replay và đối soát theo identity nguồn. |
| `sys-wd-key` | J / diagnosis | Chọn định danh đúng cấp độ sự kiện thay vì giá trị nghiệp vụ. |
| `sys-wd-replay` | M / reliability | Giải thích giới hạn event-time và state. |
| `sys-wd-finance` | S / tradeoff | Tách chống lặp gần thời gian thực khỏi ràng buộc tài chính dài hạn. |
| `sys-ld-window` | J / diagnosis | Xác định event time và ranh giới cửa sổ. |
| `sys-ld-boundary` | M / operations | Phân biệt watermark và allowed lateness. |
| `sys-ld-audit` | S / governance | Thiết kế audit không gán nhầm guarantee của engine. |
| `sys-sl-scope` | J / diagnosis | Tính chính xác phạm vi lookback inclusive. |
| `sys-sl-empty` | M / reliability | Chẩn đoán dynamic overwrite với output rỗng. |
| `sys-sl-retry` | S / reliability | Thiết kế sửa lịch sử deterministic trong ngân sách. |
| `sys-dy-scope` | J / cost | Chọn phạm vi theo version nguồn và version đã áp dụng. |
| `sys-dy-race` | M / reliability | Xử lý race giữa pinned source và acknowledgement. |
| `sys-dy-crash` | S / reliability | Thiết kế thứ tự commit và coordination chống bỏ sót. |
| `sys-fi-null` | J / diagnosis | Hiểu logic ba giá trị khi đối soát filter. |
| `sys-fi-priority` | M / modeling | Chọn thứ tự ưu tiên và cấp độ đối soát. |
| `sys-fi-audit` | S / governance | Thiết kế audit bảo đảm tính đầy đủ và rule consistency. |
| `sys-cp-state` | J / diagnosis | Tính state sau restore và replay. |
| `sys-cp-sink` | M / reliability | Phân biệt exactly-once state với external effect. |
| `sys-cp-contract` | S / reliability | Thiết kế hợp đồng source, state, sink và retention. |
| `sys-em-mixed` | M / diagnosis | Chọn biện pháp theo loại lỗi và không đánh đồng trách nhiệm. |
| `sys-em-case` | S / tradeoff | Thiết kế một pipeline có ranh giới lỗi, progress, correction và publication rõ ràng trong ngân sách. |

Case rubric (mỗi decision single, đúng nhận điểm toàn bộ, sai 0):

| Decision | Points | Evidence |
|---|---:|---|
| isolate | 20 | Cách ly record, không coi pending là đã giao. |
| dedup | 20 | Stable identity và ranh giới bảo đảm lâu dài. |
| repair | 25 | Scope theo dirty version, thứ tự commit và concurrency. |
| restore | 25 | Consistent state, replayable source và sink contract. |
| publish | 10 | Publication contract và evidence. |
| **Total** | **100** | |

Mixed multi: +1/3 mỗi lựa chọn đúng, −1/2 mỗi lựa chọn sai, clamp [0,1]. Không chọn gì được 0. Chọn tất cả được 0. Công thức là proposal để renderer tích hợp, chưa xác nhận renderer hỗ trợ `scoring`.

## 4. Editorial / structural validation

| Reading | VI words* | EN words* | Figure |
|---|---:|---:|---|
| Error Management | 462 | 365 | — |
| Dead-Letter | 643 | 596 | dlq-flow |
| Windowed Deduplicator | 680 | 625 | dedup-state |
| Late Data Detector | 625 | 577 | late-window-route |
| Static Late Data Integrator | 602 | 553 | fixed-lookback |
| Dynamic Late Data Integrator | 651 | 578 | dirty-partitions |
| Filter Interceptor | 634 | 582 | filter-reasons |
| Checkpointer | 628 | 589 | checkpoint-replay |

\* Đếm token tách bằng khoảng trắng, có tính heading, code và bảng; tiếng Việt không phải word segmentation ngôn ngữ học.

Đã chạy `ast.parse` và thực thi module với helper mô phỏng (`vi`, `bilingual`, `opt`, `J/M/S`, `P`); kiểm tra số node/item, unique ID, node references, các trường bắt buộc, số hint theo level, index đáp án, tổng case 100, figure marker và độ dài. Không chạy integration tests của Chalkline. Không chạy SQL/PySpark trên engine tương ứng. Câu hỏi chỉ có VI; EN optional chưa thực hiện. Spoken/pitfalls tập trung vào Senior thay vì mọi câu vì hai trường này là khuyến nghị.


Thống kê từ theo khoảng trắng (min / median / max; không tính case steps vào số từ của root):

| Field | V1 | V2 |
|---|---:|---:|
| `prompt` | 26 / 38 / 60 | 70 / 86 / 114 |
| `explain` | 7 / 15 / 28 | 62 / 83 / 101 |

Năm câu được chỉ ra có độ dài option sau sửa (số từ theo khoảng trắng; đáp án đúng in đậm):

| ID | A | B | C | D |
|---|---:|---:|---:|---:|
| `sys-dlq-outage` | 16 | 19 | 19 | **19** |
| `sys-wd-finance` | 17 | 18 | 16 | **17** |
| `sys-dy-crash` | 14 | **17** | 13 | 17 |
| `sys-fi-audit` | 17 | 16 | 17 | **18** |
| `sys-cp-contract` | 17 | 16 | **15** | 16 |

Độ dài tương đương chỉ giúp giảm một dấu hiệu lộ đáp án; không chứng minh distractor đạt độ phân biệt tốt. Chưa có thử nghiệm mù với ứng viên.

## 5. Rubric 1–5

Điểm nhóm là trung bình đều các tiêu chí bên trong nhóm; tổng có trọng số theo đặc tả. Thang điểm: 1 thiếu nghiêm trọng; 2 yếu; 3 đạt mức cơ bản nhưng cần bổ sung; 4 khá đầy đủ có hạn chế; 5 đầy đủ với bằng chứng trong phạm vi review. Không coi việc mở docs là chứng minh vận hành production.

| Group | Criterion | Score /5 | Evidence and limitation |
|---|---|---:|---|
| Academic | Độ chính xác khái niệm | 4 | Sửa mâu thuẫn watermark ở 4 vị trí và mở lại nguồn Spark; giữ 4 vì chưa có review độc lập/fault tests đầy đủ. |
| Academic | Độ sâu | 4 | Có state, null, repair scope, race và commit; chưa triển khai lease/fencing cụ thể. |
| Academic | Lập luận cơ chế | 4 | Timeline có failure và hệ quả; chưa mô tả protocol chi tiết cho mọi connector. |
| Academic | Tính chặt chẽ kỹ thuật | 3 | Code chỉ là snippet; chưa chạy engine, chưa kiểm chứng integration. |
| Academic | Tính thực tế production | 4 | SLA, ngân sách, retention, ownership và crash; không phải số đo thật. |
| Academic | Trade-off | 4 | Alternatives và giới hạn; không có benchmark. |
| Academic | Khả năng chuyển giao | 4 | Spark, Flink, Iceberg, PostgreSQL; ví dụ chưa phủ nhiều connector. |
| Academic | Bằng chứng | 4 | URL đã mở, bảng claims; chưa có thực nghiệm và owner review. |
| Editorial | Narrative continuity | 4 | Một kịch bản/pattern, câu hỏi dùng lại; vài case giả định thay đổi ràng buộc có nêu. |
| Editorial | Song ngữ | 4 | 16 bài, EN viết lại; chưa native/editor review. |
| Editorial | Markdown/figures | 4 | 7 figure marker và specs; chưa render trên UI. |
| Editorial | Độ dài/giọng văn | 4 | Tất cả trong khoảng khi đếm whitespace; chưa kiểm tra reading time trên web. |
| Assessment | Coverage/levels | 4 | 21 câu riêng + 1 multi + case 5 bước. |
| Assessment | Distractors / ambiguity | 3 | Đã thay các lựa chọn phi thực tế và cân bằng độ dài các câu được chỉ ra. Giữ điểm 3 vì độ phân biệt chưa được blind review. |
| Assessment | Hints / explanations | 4 | 23 explain đã viết lại theo chuỗi nguyên nhân → cơ chế → hệ quả, 62 từ trở lên; hint rủi ro đã chỉnh. Chưa blind test. |
| Assessment | Scoring / renderer | 3 | Case 100 và partial formula kiểm tra được; chưa tích hợp renderer thật. |
| Learning | Chuyển từ chẩn đoán sang thiết kế | 4 | J/M/S dùng lại tình huống, có spoken Senior. |
| Learning | Feedback / transfer | 4 | Explain, tradeoff, changes_when, follow_up; chưa đo kết quả người học. |

| Group | Weight | Group mean /5 | Weighted contribution |
|---|---:|---:|---:|
| Academic | 35% | 3.875 | 1.3562 |
| Editorial | 30% | 4.000 | 1.2000 |
| Assessment | 25% | 3.500 | 0.8750 |
| Learning | 10% | 4.000 | 0.4000 |
| **Total** | **100%** | | **3.8312/5** |

**Chưa đạt ngưỡng owner duyệt**: 3.83 < 4.2 và độ chính xác khái niệm tự chấm 4, chưa đạt yêu cầu 5. Không có tiêu chí dưới 3. So với v1 (3.77), chỉ tăng tiêu chí Hints / explanations từ 3 lên 4 dựa trên nội dung đã viết lại. Không tăng điểm độ chính xác khái niệm, distractors hay integration chỉ vì đã sửa văn bản. Không nâng điểm để qua ngưỡng. Việc cần làm: review độc lập các guarantee, chạy code với fixture thực trên các phiên bản đã pin, fault injection, đối chiếu contract renderer, blind test distractors và hints.

## 6. Câu hỏi mở / quyết định cần owner xác nhận

1. Contract đã được người tích hợp báo rõ: build cần `kind=group`, subgroups `label/items`, `correct` dạng list, case có `criterion` và `correct` ở từng step, requirements dạng cặp nhãn/giá trị; bỏ `scoring` không có renderer, dùng `QUESTIONS` và hằng family không trùng `G` của Idempotency. Gói v2 chủ đích giữ schema v1 để không chồng thay đổi tích hợp. Khi merge, cần áp dụng các chuyển đổi này và dựng 7 figure trong `readingFigures.tsx`. Repo thực tế chưa có trong môi trường kiểm tra.
2. Static và Dynamic Late Data Integrator được diễn giải bằng các partition theo ngày, full recomputation và version control của Chalkline; sách có ví dụ khác. Owner có muốn bổ sung variant entity-level và orchestration không?
3. Windowed Deduplicator chọn Spark watermark và key-based state; owner có cần thêm ví dụ tumbling-window boundary và duplicate xuyên hai window? Đây là một implementation khác, không nên đánh đồng với watermark API.
4. Filter Interceptor dùng first-match precedence; cần owner xác nhận mục tiêu audit một lý do hay tất cả predicate failures. Checkpointer minh họa checkpoint Flink có state; manual batch progress checkpoint là một biến thể chưa đi sâu.
5. Đề nghị dev chạy test: converter lỗi riêng lẻ và sink outage, DLQ publish failure; duplicate within/outside watermark; Flink late side output và late firing; Iceberg empty partition, overwrite scope, concurrent repair + crash after commit; SQL null/priority; restore C1 và crash giữa commit PostgreSQL và checkpoint acknowledgement.
6. Cần thử rubric partial multi trên UI, xác nhận tags không lộ trong đề và các trường `why` chỉ hiện sau trả lời. Hình chưa dựng nên chưa kiểm tra renderer/mobile layout.

Không publish trực tiếp. Các file là candidate content để owner review và tích hợp. Revision 2 chưa đạt ngưỡng 4.2 và chưa đạt conceptual accuracy 5/5; cần đánh giá độc lập, chạy engine và build thực tế trước khi duyệt.

---

# B. Figure specifications — Error Management

Component specs only; all labels English. Keep actual visual elements inside figure, explanations in article. All scenarios take place in 2026. The 09:40 dedup replay is conditional on event-time watermark progress, confirmed state removal, and admissible replay event time; 09:40 is an observation, not an eviction deadline.

## `dlq-flow` — Dead-Letter

- **Type:** Flow
- **Layout:** Input → Converter → hai nhánh; nhánh lỗi có đường sửa rồi replay về đích. Không biểu diễn transaction chung.
- **Cells / labels / values:** `Input` 10,000 → `Converter` → `Valid` 9,980 → `Orders`; `Error` 20 → `DLQ` → `Repair` → `Replay` → `Orders`.
- **Meaning:** Thể hiện đường chính không phụ thuộc vào thời điểm sửa lỗi riêng lẻ.

## `dedup-state` — Windowed Deduplicator

- **Type:** Timeline / state
- **Layout:** Ba hàng đầu mô tả các event đến. Trước hàng cuối, đặt một nút riêng `Watermark advanced` → `p17 evicted` (assumed in test), không vẽ mũi tên từ đồng hồ 09:40 đến eviction. Hàng cuối là replay có timestamp mới được nhận.
- **Cells / labels / values:** `Time` | `Event` | `State keys` | `Total`: 09:01 p17 {p17} 50; 09:05 p17 {p17} 50; 09:06 p18 {p17,p18} 100; 09:40 (observation) p17 `p17 reinserted` 150 (if appended).
- **Meaning:** Cho thấy state hữu hạn loại bản sao theo định danh, không loại giao dịch cùng amount. Việc dọn state phụ thuộc tiến độ event time, không phải thời gian đã trôi qua trên đồng hồ.

## `late-window-route` — Late Data Detector

- **Type:** Timeline / flow
- **Layout:** Trục event time và arrival time riêng; đánh dấu cửa sổ đóng, d3 vào nhánh late.
- **Cells / labels / values:** `Event time` 09:00–09:05; `d3` 09:03; `Window closed` (watermark past end); `Arrival` 09:12; `Main count` 2; `Late stream` d3; `After repair` 3.
- **Meaning:** Cho thấy cửa sổ của event không đổi theo giờ nhận và detection chưa sửa count.

## `fixed-lookback` — Static Late Data Integrator

- **Type:** Before/after / scope
- **Layout:** Dải partition có 08–12 Nov; chỉ tô 09–11 Nov. Dải dưới thể hiện kết quả thay thế từ nguồn đầy đủ.
- **Cells / labels / values:** `Outside scope` 08 Nov; `Lookback` 09,10 Nov; `Target` 11 Nov; `Run date` 12 Nov; `Old total` 10 Nov 1,000 → `New total` 1,080; `Full input` 30 GB.
- **Meaning:** Cho thấy phạm vi thay thế là ba ngày đầy đủ, không phải chỉ các dòng đến muộn.

## `dirty-partitions` — Dynamic Late Data Integrator

- **Type:** State table / timeline
- **Layout:** Bảng ba ngày và cột action, bên dưới minh họa race v7/v8.
- **Cells / labels / values:** `Date` | `Source` | `Applied` | `Action`: 03 Oct 7 6 Repair; 10 Nov 12 11 Repair; 11 Nov 9 9 Skip. `Pin v7` → `Source v8` → `Publish v7` → `Applied v7` → `Still dirty`.
- **Meaning:** Cho thấy chỉ dirty partition được sửa và version đọc khác version mới nhất.

## `filter-reasons` — Filter Interceptor

- **Type:** Flow / count
- **Layout:** Một đầu vào, một classification, bốn nhóm output có dữ liệu; nhóm missing amount zero.
- **Cells / labels / values:** `Input` 1,000 → `Rule v1` → `Accepted` 920; `Not paid` 50; `Invalid amount` 20; `Missing status` 10; `Missing amount` 0. `Excluded` 80.
- **Meaning:** Cho thấy mỗi record có một lý do theo priority và số lượng đối soát đủ.

## `checkpoint-replay` — Checkpointer

- **Type:** Timeline / commit boundary
- **Layout:** Hai track state và sink; đường quay lại C1 chỉ áp dụng source/state.
- **Cells / labels / values:** `C1` next 100 sum 5,000 → `Process` 100–109 sum 5,500 → `Crash` before C2 → `Restore C1` → `Replay` sum 5,500. Sink track `Committed` 10 → `Append again` 20 (unprotected) or `Unique keys` 10.
- **Meaning:** Phân biệt ranh giới recovery state với external writes đã commit.
