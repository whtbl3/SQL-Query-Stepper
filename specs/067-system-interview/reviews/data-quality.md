# Review: Data Quality family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit da24035), integrated locally for the owner's review. The author's own score is 3.89/5
(3.8875), below the 4.2 gate, with conceptual accuracy below 5. Nothing here is PASS.

## Integration notes (in the repo, 2026-12-04)

- Content: `scripts/system_content_data_quality.py`, added to `FAMILY_MODULES`. Built on the
  first run with no edits (71 nodes, 203 questions in total). 6 patterns in 3 subgroups,
  20 questions (18 single, 1 multi with 5 options, 1 case with 5 steps of 4 options).
- No edits to the content; the case had no top-level `options` / `correct`. Ruff reformatted
  the quotes only.
- 6 figures built in `readingFigures.tsx` from the spec, checked at 1440px in vi and en.
  Simplified from the spec: `dq-schema-transition` is a phase table (which column is written
  and read in each phase) instead of a seven-step timeline, which did not fit one row.

## Integrator's notes for the owner (not part of the author's self-review)

- Smaller family: 6 patterns, so 18 single questions (3 per pattern) rather than 24–27.
  Correct answers sit at A/B/C/D 5/4/4/5 (+ multi [0, 2, 3]).
- Every single question now has `changes_when` and `follow_up`; `spoken` on the 6 Senior
  questions and the case. The case has `pitfalls` (3); the single questions have none.
- Readings use the fixed headings again ("Bài toán / Cơ chế / Điều kiện / Hỏng ra sao /
  Trade-off") in Vietnamese; the English side uses its own headings.
- I opened all 11 source URLs (all 200). Checked against the pages: PostgreSQL 16 CHECK "is
  satisfied if the check expression evaluates to true or the null value"; `ADD ... NOT VALID`
  only for foreign key and CHECK, skips the scan, still enforced on subsequent inserts and
  updates; Confluent "default compatibility type is BACKWARD, not BACKWARD_TRANSITIVE";
  Iceberg 1.9.0 `fast_forward` moves one branch to the latest snapshot of another; PySpark
  3.5.6 `DataFrame.observe` with a string name works for batch and streaming, reports at the end
  of each streaming epoch, "Continuous execution is currently not supported yet"; `Observation`
  "does not support streaming datasets". Other claims (Avro reader defaults, COUNT(*) vs
  COUNT(col), READ COMMITTED statement snapshots) match what I know; I did not reread those
  pages.
- Still open, for you to decide: questions are Vietnamese only (as in every family so far).

---

# Data Quality — Self-review

**Trạng thái: self-review, chờ owner review.**

Spec 067 theo file `Văn bản đã dán (1)(20261204-050258).txt`. Phạm vi: 6 patterns, 7 nodes, 14 bài đọc VI/EN, 18 single, 1 multi, 1 case 5 bước. Case không có options/correct ngoài steps. Chưa có source repository hoặc mẫu `reviews/fast-metadata-cleaner.md`; cấu trúc báo cáo dựa trên đặc tả người dùng, không khẳng định tương thích build thực.

## Đối chiếu phạm vi sách

Đã đọc các đoạn liên quan từ Chapter 9 và mục lục của *Data Engineering Design Patterns* (Bartosz Konieczny, O’Reilly, 2025), bản người dùng đã cung cấp trong Library. Ba subgroup bám theo Quality Enforcement, Schema Consistency và Quality Observation. Ví dụ, câu hỏi và figure được viết mới. Không dùng nội dung sách làm bằng chứng cho hành vi engine. Không gán yêu cầu phải tắt transitive compatibility cho mọi migration: có thể duy trì contract cũ hoặc tạo contract mới. Tên pattern được giữ theo đặc tả.

## Accuracy

Verified = đã mở tài liệu chính thức và đối chiếu hành vi, không phải kiểm thử runtime. Mọi số liệu kịch bản năm 2026 là minh họa. Thiết kế coordinator, identity metric, cảnh báo và lịch migration là đề xuất với điều kiện nêu trong bài.

| Pattern | Khẳng định / phạm vi | Nguồn | Trạng thái |
|---|---|---|---|
| AWAP | Branch-based WAP; fast_forward tiến head đích tới head nguồn; yêu cầu lịch sử cho phép | [icebranch](https://iceberg.apache.org/docs/1.9.0/branching/); [iceproc](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified |
| AWAP | Coordinator độc quyền cả hai head, snapshot audit, quyền đọc ứng viên; không có transaction xuyên bảng giả định | [icebranch](https://iceberg.apache.org/docs/1.9.0/branching/); [iceproc](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Suy luận, đã nói rõ trong bài |
| AWAP | 4 vùng, 75k/100k, 500 dòng nhân; tổng, distinct và số dòng không đủ chứng minh từng giá trị | — | Minh họa |
| Constraints | CHECK chấp nhận TRUE hoặc NULL; NOT NULL, PK/UNIQUE và FK có phạm vi riêng; CHECK không bảo vệ tùy ý nhiều dòng | [pgcon](https://www.postgresql.org/docs/16/ddl-constraints.html) | Verified |
| Constraints | ADD CHECK NOT VALID bỏ scan ban đầu, kiểm tra INSERT/UPDATE tiếp theo; VALIDATE scan lịch sử; vẫn có khóa | [pgalter](https://www.postgresql.org/docs/16/sql-altertable.html) | Verified |
| Constraints | 80 dòng lịch sử; refund ở bảng khác; sửa theo nguồn, không retry lỗi xác định vô hạn | — | Minh họa |
| Compatibility | Avro reader default khi writer thiếu trường, không biến field thành tùy chọn khi encode; field resolution theo tên | [avro](https://avro.apache.org/docs/1.11.4/specification/) | Verified |
| Compatibility | BACKWARD mặc định, kiểm tra bản liền trước; BACKWARD_TRANSITIVE mọi bản đăng ký; FORWARD/FULL và thứ tự rollout | [confluent](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) | Verified |
| Compatibility | V1 thiếu zone, V2 có default, V3 bỏ default: V2 đọc V1, V3 đọc V2, V3 không đọc V1 | [avro](https://avro.apache.org/docs/1.11.4/specification/); [confluent](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) | Suy luận, đã nói rõ trong bài |
| Compatibility | Registry không thay kiểm tra giá trị hoặc kiểm soát tất cả đường phát; giữ default cho replay và validate mã vùng lúc ghi | [avro](https://avro.apache.org/docs/1.11.4/specification/); [confluent](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) | Suy luận, đã nói rõ trong bài |
| Migrator | ALTER TABLE thêm/bỏ cột có khóa; chuyển đổi precision cần điều kiện dữ liệu | [pgalter](https://www.postgresql.org/docs/16/sql-altertable.html) | Verified |
| Migrator | Writer duy trì hai biểu diễn trong transaction; UPDATE trực tiếp từ row và kiểm tra NULL với writer cùng giao thức; cần xử lý retry | [pgiso](https://www.postgresql.org/docs/16/transaction-iso.html) | Suy luận, đã nói rõ trong bài |
| Migrator | 4 triệu dòng, 40k/ngày, cent sang USD; deadline không phải bằng chứng retirement | — | Minh họa |
| Migrator | Avro evolution khác SQL DDL; có thể duy trì contract cũ hoặc tạo contract khác thay vì nới policy | [avro](https://avro.apache.org/docs/1.11.4/specification/); [confluent](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) | Suy luận, đã nói rõ trong bài |
| Offline | COUNT(*) đếm mọi dòng; COUNT(expr) chỉ non-null | [pgagg](https://www.postgresql.org/docs/16/functions-aggregate.html) | Verified |
| Offline | READ COMMITTED mặc định snapshot từng statement; REPEATABLE READ có ảnh đọc nhất quán trong transaction | [pgiso](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| Offline | 190k/1.9k và 10k/2k; tổng 1.95%; không có group cho kênh không có dòng; không suy ra metric thiếu là 0 | [pgagg](https://www.postgresql.org/docs/16/functions-aggregate.html) | Suy luận, đã nói rõ trong bài |
| Offline | Revision bất biến và key metric, baseline kênh, lịch 02:00 đến 08:00, tài nguyên độc lập về dependency không bảo đảm I/O riêng | — | Minh họa |
| Online | observe giữ dữ liệu qua điểm đo, aggregate kể từ completion trước; string hỗ trợ streaming, Observation object chỉ batch | [observe](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html); [observation](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.Observation.html) | Verified |
| Online | Query progress có thể được thu bởi listener; không khẳng định metric được lưu bền hay commit cùng sink | [observe](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html); [stream](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) | Suy luận, đã nói rõ trong bài |
| Online | B42: 60k dòng, 3k NULL, 5%; identity generation/query/batch/point, upsert, cảnh báo thiếu và đối soát phạm vi | — | Minh họa |
| Cross-family | Thời gian thực thi, chi phí audit và khả năng đạt SLA hai phút trong production | — | Chưa kiểm chứng |
| Online | Continuous execution không hỗ trợ bởi observe trong Spark 3.5.6 | [observe](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html) | Verified |

### Danh mục nguồn đã mở (11 URL)

- [Iceberg 1.9.0 — Branching and Tagging](https://iceberg.apache.org/docs/1.9.0/branching/) — Nhánh audit, kiểm tra rồi công bố qua fast_forward.
- [Iceberg 1.9.0 — Spark Procedures](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) — fast_forward cập nhật nhánh đích tới head của nhánh nguồn.
- [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html) — CHECK, NOT NULL, UNIQUE, PRIMARY KEY và FOREIGN KEY.
- [PostgreSQL 16 — ALTER TABLE](https://www.postgresql.org/docs/16/sql-altertable.html) — ADD CHECK NOT VALID, VALIDATE CONSTRAINT và khóa DDL.
- [PostgreSQL 16 — Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html) — READ COMMITTED mặc định; REPEATABLE READ dùng snapshot nhất quán trong transaction.
- [PostgreSQL 16 — Aggregate Functions](https://www.postgresql.org/docs/16/functions-aggregate.html) — COUNT(*) và COUNT(expression); aggregate trên tập rỗng.
- [Apache Avro 1.11.4 — Specification](https://avro.apache.org/docs/1.11.4/specification/) — Schema resolution, reader default, field names và type promotion.
- [Confluent Platform — Schema Evolution and Compatibility (current)](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) — BACKWARD mặc định, hướng tương thích, transitive và rollout.
- [PySpark 3.5.6 — DataFrame.observe](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html) — Đo aggregate tại điểm quan sát, theo query hoặc epoch; tên quan sát dạng string hỗ trợ streaming.
- [PySpark 3.5.6 — Observation](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.Observation.html) — Observation lấy metric từ action đầu tiên; chỉ hỗ trợ batch.
- [Spark 3.5.6 — Structured Streaming Programming Guide](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) — Query progress và foreachBatch; delivery guarantee phụ thuộc sink.

Tài liệu Spark StreamingQueryListener và Delta constraints ở URL thử trực tiếp không truy cập được; không dùng chúng làm nguồn. Dùng tài liệu observe và Observation đã mở cho phạm vi Spark; không đưa hành vi Delta vào bài. Confluent sử dụng URL current, không khẳng định phiên bản cài đặt cụ thể; cần pin version theo deployment.

## Competency objectives

| ID | Level | Mục tiêu | Phương án gần đúng nhất và ràng buộc bị vi phạm |
|---|---|---|---|
| `sys-dq-awap-input` | J | Nhận diện completeness độc lập với dữ liệu thực tế. | Đọc ba manifest đúng: thiếu vùng bắt buộc. |
| `sys-dq-awap-output` | M | Đối chiếu grain và ledger trước publication. | Sửa join rồi chỉ đếm dòng: thiếu kiểm tra grain và ledger. |
| `sys-dq-awap-race` | S | Bảo vệ ranh giới kiểm tra và công bố. | Khóa main nhưng không khóa audit: head có thể đổi. |
| `sys-dq-ce-null` | J | Phân biệt CHECK và nullability. | CHECK không âm NOT VALID: bỏ sót NULL. |
| `sys-dq-ce-history` | M | Phân biệt enforcement và validation. | Sửa 80 dòng rồi báo lịch sử đạt: chưa VALIDATE theo hợp đồng. |
| `sys-dq-ce-grain` | S | Chọn grain và phạm vi constraint. | Khóa ghép payment/order: không bảo vệ payment_id toàn cục. |
| `sys-dq-sce-direction` | J | Nhận diện hướng schema compatibility. | BACKWARD: chỉ so bản liền trước; FULL_TRANSITIVE chặt hơn yêu cầu. |
| `sys-dq-sce-default` | M | Phân tích tương thích không có tính bắc cầu. | Đổi transitive và bỏ default: producer hiện tại không thay đổi V1. |
| `sys-dq-sce-semantics` | S | Thiết kế kiểm soát ngữ nghĩa bên cạnh structural compatibility. | Kiểm tra theo giờ: phát giá trị sai trước khi phát hiện. |
| `sys-dq-sm-expand` | J | Chọn chiến lược chuyển tiếp không phá consumer cũ. | Backfill rồi đổi writer: cửa sổ cập nhật cột cũ. |
| `sys-dq-sm-race` | M | Tránh ghi đè giá trị mới bằng dữ liệu đã đọc trước. | Đọc snapshot rồi ghi transaction khác: có race. |
| `sys-dq-sm-contract` | S | Thiết kế điều kiện rút bỏ hợp đồng cũ. | Xác nhận app online nhưng bỏ replay. |
| `sys-dq-off-segment` | J | Tính và diễn giải metric theo phân đoạn. | Tỷ lệ tổng đúng: bỏ sót partner. |
| `sys-dq-off-snapshot` | M | Định danh tập dữ liệu và bảo vệ tính nhất quán. | REPEATABLE READ nhưng không lưu revision: mất khả năng so sánh. |
| `sys-dq-off-missing` | S | Phân biệt thiếu quan sát với tỷ lệ bằng không. | Điền 0 và cảnh báo job: sai mẫu số. |
| `sys-dq-on-place` | J | Xác định mẫu số tại điểm quan sát streaming. | Observe trước filter: sai tập đo. |
| `sys-dq-on-identity` | M | Thiết kế khóa metric idempotent. | Upsert theo batch/day: thiếu generation. |
| `sys-dq-on-deadline` | S | Thiết kế đường cảnh báo có hạn phát hiện. | Đợi job đêm: vượt hạn phát hiện. |
| `sys-dq-mixed-contracts` | M | Phân biệt cấu trúc, enforcement và quan sát. | BACKWARD và chặn NULL hợp lệ: sai scope và chính sách. |
| `sys-dq-case` | S | Thiết kế nhiều lớp chất lượng có phạm vi và ranh giới công bố độc lập. | Xem bảng từng criterion bên dưới. |

### Case criteria

| Criterion | Points | Competency | Distractor gần đúng |
|---|---:|---|---|
| Ranh giới công bố | 20 | Audit đúng snapshot và head | Khóa main nhưng audit head còn đổi được. |
| Kiểm soát ghi | 20 | Enforcement trước validation | CHECK không âm nhưng thiếu nullability. |
| Khả năng replay | 20 | Transitive và reader default | FULL_TRANSITIVE thêm chiều không cần thiết; giữ default nhưng không validate giá trị. |
| Chuyển đổi biểu diễn | 20 | Expand, dual write, backfill, retire | Đúng ghi và backfill nhưng bỏ cột theo lịch. |
| Hạn cảnh báo | 20 | Metric missing và phạm vi phục hồi | Đối soát đúng batch nhưng đưa collector thành gate. |

## Validation đã thực thi

- `compile` và `exec` với module helper giả lập (`vi`, `bilingual`, `opt`, J/M/S); kiểm tra NODES/QUESTIONS thực xuất, keys cho group/pattern/case, ID, node references, subgroup coverage, số đáp án, hints, tổng điểm, marker và các câu cuối kết thúc bằng dấu hỏi. Không chạy build thật.
- Kiểm tra độ dài bằng `len(text.split())`; cách đếm từ tiếng Việt là theo khoảng trắng, không phải phân tách từ ngôn ngữ học.
- EN: regex dò ký tự có dấu ngoài ASCII Latin; không phát hiện ký tự có dấu. VI: xem xét prose/timeline thủ công trong lúc soạn, giữ thuật ngữ, code và identifier tiếng Anh; không có bộ phân loại ngôn ngữ tự động nên không chứng minh mọi câu VI tự nhiên.
- `ast.parse` đoạn PySpark; chưa chạy Spark. SQL đã đối chiếu cú pháp tài liệu; chưa chạy PostgreSQL/Iceberg. SQLite kiểm tra mô hình CHECK NULL và COUNT; không suy rộng kết quả SQLite thành behavior PostgreSQL. Python Decimal kiểm tra quy đổi cents và tỷ lệ, mô hình reader/writer đơn giản kiểm tra trường thiếu, không phải Avro runtime.

### Độ dài bài đọc

| Node | VI | EN |
|---|---:|---:|
| Data Quality | 416 | 358 |
| Audit-Write-Audit-Publish | 701 | 611 |
| Constraints Enforcer | 636 | 595 |
| Schema Compatibility Enforcer | 616 | 589 |
| Schema Migrator | 688 | 601 |
| Offline Observer | 641 | 579 |
| Online Observer | 643 | 594 |

### Độ dài assessment

| ID | Prompt | Explain | Options (số từ) | Đáp án zero-based |
|---|---:|---:|---|---|
| `sys-dq-awap-input` | 86 | 74 | 20, 22, 19, 22 | [2] |
| `sys-dq-awap-output` | 83 | 74 | 19, 20, 20, 20 | [0] |
| `sys-dq-awap-race` | 83 | 72 | 23, 23, 21, 22 | [3] |
| `sys-dq-ce-null` | 86 | 72 | 20, 19, 21, 22 | [1] |
| `sys-dq-ce-history` | 87 | 72 | 22, 23, 21, 21 | [3] |
| `sys-dq-ce-grain` | 87 | 68 | 19, 20, 21, 20 | [0] |
| `sys-dq-sce-direction` | 83 | 65 | 17, 16, 19, 18 | [1] |
| `sys-dq-sce-default` | 81 | 69 | 17, 18, 16, 21 | [2] |
| `sys-dq-sce-semantics` | 84 | 73 | 21, 21, 20, 18 | [0] |
| `sys-dq-sm-expand` | 85 | 71 | 19, 18, 19, 19 | [3] |
| `sys-dq-sm-race` | 83 | 70 | 20, 24, 18, 21 | [2] |
| `sys-dq-sm-contract` | 81 | 72 | 19, 22, 22, 23 | [1] |
| `sys-dq-off-segment` | 78 | 67 | 22, 20, 20, 24 | [1] |
| `sys-dq-off-snapshot` | 85 | 74 | 21, 21, 19, 21 | [3] |
| `sys-dq-off-missing` | 87 | 70 | 20, 21, 21, 18 | [0] |
| `sys-dq-on-place` | 84 | 66 | 22, 19, 18, 19 | [2] |
| `sys-dq-on-identity` | 94 | 71 | 19, 19, 19, 18 | [3] |
| `sys-dq-on-deadline` | 86 | 70 | 22, 22, 20, 23 | [0] |
| `sys-dq-mixed-contracts` | 81 | 74 | 20, 17, 18, 21, 18 | [0, 2, 3] |
| `sys-dq-case` | 90 | 78 | Trong steps | Trong steps |
| Case: Ranh giới công bố | 75 | — | 18, 18, 18, 18 | [1] |
| Case: Kiểm soát ghi | 75 | — | 20, 20, 22, 19 | [3] |
| Case: Khả năng replay | 71 | — | 16, 18, 18, 19 | [0] |
| Case: Chuyển đổi biểu diễn | 75 | — | 17, 21, 21, 19 | [2] |
| Case: Hạn cảnh báo | 77 | — | 20, 20, 22, 21 | [1] |

18/18 single và 5/5 case step không có đáp án đúng dài nhất duy nhất theo số từ. Phân bố đáp án single A/B/C/D = 5/4/4/5; xáo vị trí, không dùng chu kỳ cố định. 20/20 prompt và explain đạt giới hạn; 5/5 case prompt đạt giới hạn. Cân bằng từ và vị trí không chứng minh distractor đủ khó.

## Rubric 1–5

| Nhóm | Tiêu chí | Điểm | Bằng chứng / điểm yếu |
|---|---|---:|---|
| Academic | Độ chính xác khái niệm | 4 | Tách gate/constraint/schema/observer; chưa có runtime và review độc lập. |
| Academic | Độ sâu | 4 | Có head race, NOT VALID, reader default, revision/epoch; chưa có phân tích nhiều engine cho từng pattern. |
| Academic | Lập luận cơ chế | 4 | Chuỗi nguyên nhân và hệ quả theo timeline. |
| Academic | Tính chặt chẽ kỹ thuật | 4 | Nguồn versioned trừ Confluent current; coordinator là giả định, chưa chạy fault injection. |
| Academic | Tính thực tế production | 4 | Có deadline, nhiều writer, correction và retention; chưa đo chi phí. |
| Academic | Trade-off | 4 | Có điều kiện không nên dùng và pattern thay thế. |
| Academic | Khả năng chuyển giao | 4 | Nêu các ranh giới tổng quát, ít so sánh engine. |
| Academic | Bằng chứng | 4 | 11 URL đã mở, chưa có runtime fixture đầy đủ. |
| Editorial | Mạch bài | 4 | Một kịch bản mỗi pattern, timeline có trạng thái người đọc. |
| Editorial | Ngôn ngữ | 4 | VI tự soạn và EN viết lại; chưa có biên tập viên song ngữ. |
| Editorial | Cấu trúc | 4 | 14/14 đạt khoảng từ; 12 marker, 6 figure specs. |
| Editorial | Nhất quán | 4 | Các số liệu đã kiểm tra bằng chương trình; chưa có owner review. |
| Assessment | Competency coverage | 4 | Mỗi pattern đủ J/M/S, multi và case 100 điểm. |
| Assessment | Ràng buộc và prompt | 4 | 20/20 đạt giới hạn; prompt kết thúc bằng câu hỏi. |
| Assessment | Distractor | 3 | Có phương án gần đúng nhưng một số phương án trực tiếp vi phạm yêu cầu và dễ loại; chưa có pilot. |
| Assessment | Hints và giải thích | 4 | Đúng số hint và giới hạn explain; hint có thể còn gợi quá rõ. |
| Learning | Khả năng đọc và tiến triển | 4 | Từ tình huống đến cơ chế, điều kiện, timeline và trade-off. |
| Learning | Khả năng thực hành và chuyển giao | 3 | Có SQL và PySpark snippet nhưng chưa có lab chạy engine thật. |

| Nhóm | Trọng số | Trung bình | Điểm đóng góp |
|---|---:|---:|---:|
| Academic | 35% | 4.000 | 1.4000 |
| Editorial | 30% | 4.000 | 1.2000 |
| Assessment | 25% | 3.750 | 0.9375 |
| Learning | 10% | 3.500 | 0.3500 |
| Tổng | 100% | — | 3.8875 / 5 |

Ngưỡng owner: >= 4.2; độ chính xác khái niệm = 5; không tiêu chí dưới 3. Chưa đạt cả điểm tổng và độ chính xác khái niệm. Không tự nâng điểm.

## Câu hỏi mở cho owner / việc cần sửa trước publish

- Repo: xác nhận schema helper, tags `tool:schema-registry`, IDs không trùng, case không có options/correct cấp ngoài, renderer multi partial credit và 6 figure components.
- Iceberg: thử fast_forward khi main/head thay đổi và mất phản hồi; kiểm tra coordinator với tất cả writer, quyền đọc branch và commit lineage.
- PostgreSQL 16: chạy ADD CHECK NOT VALID, VALIDATE với dữ liệu sai, DDL lock timeout và concurrency của backfill; kiểm tra số tiền biên numeric(14,2).
- Avro: dùng serializer/deserializer thật với V1/V2/V3, pin phiên bản Confluent đang dùng và thử policy trên subject; kiểm tra semantic validation ngoài Registry.
- Spark: chạy named observe micro-batch 3.5.6, xác minh điểm đo, retry, checkpoint reset, collector outage và thời hạn hai phút. Không xem missing-metric alert là đã phát hiện tỷ lệ 5%; muốn bảo đảm phát hiện actual anomaly cần kiểm thử recovery path trong SLA.
- Review song ngữ độc lập; thử đề với ứng viên, đặc biệt câu chọn BACKWARD_TRANSITIVE/FULL_TRANSITIVE, constraint validation và observer missing.
- Xác nhận mức độ chi tiết khác sách: AWAP dùng branch + coordinator tự thiết kế, Schema Migrator dùng expand/contract ở relational; không yêu cầu nới transitive compatibility chung cho mọi migration.

**Kết luận:** self-review, chờ owner review; chưa đủ điều kiện duyệt publish.

---

# Data Quality — Figure specifications

Nhãn hiển thị dùng tiếng Anh. Các số liệu là minh họa; không phải benchmark. Không dựng component trong phạm vi này.

## `dq-awap-gate`

**Loại:** Luồng + trạng thái.

**Thành phần:** Expected Inputs: North 30k, South 25k, East 20k, West 25k; Input Audit → Candidate S1 (100,500 rows) → Output Audit → Rejected; Candidate S2 (100,000 rows) → Approved → Main S2. Main S0 vẫn phục vụ trước công bố.

**Thông điệp:** Bản ghi ứng viên và bản công bố có ranh giới khác nhau; audit phải gắn đúng snapshot.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.

## `dq-constraints-boundary`

**Loại:** Trạng thái trước/sau.

**Thành phần:** App A, App B, Backfill → Write Gate → Valid Rows; Invalid Rows → Rejected. History: 80 invalid → Reconciled → Validated.

**Thông điệp:** Một constraint mới kiểm soát ghi tiếp theo dù lịch sử chưa xác thực.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.

## `dq-schema-matrix`

**Loại:** Bảng trạng thái.

**Thành phần:** Writer V1: shipment_id; Writer V2: +zone; Reader V2: V1 yes, V2 yes; Reader V3: V1 no, V2 yes. Highlight Adjacent Check vs Historical Check.

**Thông điệp:** Một thay đổi qua kiểm tra liền kề vẫn có thể phá replay phiên bản xa hơn.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.

## `dq-schema-transition`

**Loại:** Timeline.

**Thành phần:** Legacy: amount_cents; Expand: +amount_usd; Dual Write; Backfill; Reconcile; Consumer Cutover; Retire Legacy (conditional).

**Thông điệp:** Hai biểu diễn cùng tồn tại đến khi dữ liệu và consumer được xác nhận.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.

## `dq-offline-segments`

**Loại:** Bảng trạng thái.

**Thành phần:** Web: 190,000 rows, 1,900 null, 1%; Partner: 10,000 rows, 2,000 null, 20%; Overall: 200,000 rows, 3,900 null, 1.95%. Publish → Independent Profile → Channel Alert.

**Thông điệp:** Tỷ lệ tổng che khuất vấn đề theo kênh và observer chạy ngoài đường công bố.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.

## `dq-online-epoch`

**Loại:** Luồng + timeline.

**Thành phần:** Transform → Observe → Existing Sink; Observe → Progress → Metric Collector → Alert. B42: 60,000 rows, 3,000 null, 5%. Duplicate B42 → Same Identity; Missing B42 → Unknown.

**Thông điệp:** Đo tại đúng vị trí, theo epoch; metric không tự có transaction chung với sink.

**Layout:** Đọc từ trái sang phải hoặc từ trên xuống theo các mũi tên; phân biệt trạng thái chờ, được chấp nhận và bị từ chối bằng nhãn, không chỉ màu.
