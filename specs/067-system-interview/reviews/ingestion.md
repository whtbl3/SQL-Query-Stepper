# Review: Ingestion family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(the version with the build schema, commit e2f3c86), integrated locally for the owner's review.
The author's own score is 4.01/5, below the 4.2 gate, with conceptual accuracy 4 (gate: 5) and
distractor quality 3. Nothing here is PASS.

## Integration notes (in the repo, 2026-12-03)

- Content: `scripts/system_content_ingestion.py`, added to `FAMILY_MODULES` in
  `scripts/build_system.py`. The file followed the build schema; it built on the first run
  with no conversion (25 nodes, 70 questions in total).
- Edits, all small:
  - removed the case's top-level `options: []` / `correct: []` (the build ignores them for a case);
  - removed 10 bracket citations such as `[PG isolation]` inside reading tables; no other family
    uses them and they link nowhere (the sources list is under each reading);
  - the 9 Vietnamese readings opened with "Lấy bảng …" (a calque of "Take …"), now "Xét bảng …";
  - `sys-cdc-bootstrap` option C's `why` was garbled ("Không có sự kiện xóa đã bỏ qua"), now
    "Log từ 06:03 không còn sự kiện xóa lúc 06:02, và snapshot nạp sau có thể ghi đè trạng thái mới."
- 8 figures built in `readingFigures.tsx` from the spec (B), simplified to the existing
  primitives, checked at 1440px in vi and en.

## Integrator's notes for the owner (not part of the author's self-review)

- Better than Error Management on the points from last time: options are full proposals,
  `tradeoff` / `changes_when` / `follow_up` are full sentences, `spoken` is natural Vietnamese
  (Senior questions and the case only).
- Still open: questions are Vietnamese only. The right option is often recognisable as the
  one that names every safeguard ("…kiểm tra … rồi công bố"); the author rates distractors 3/5.
  Case steps have 3 short options each.
- I read the whole file and checked the main claims against my own knowledge (PostgreSQL
  REPEATABLE READ snapshot at the first statement, Debezium `snapshot.mode=initial` and `op`
  codes, REPLICA IDENTITY DEFAULT, S3 notifications at-least-once and `sequencer` per key,
  Iceberg `partial-progress.enabled` default false, Airflow datasets updated only by a
  successful task). I did not reopen the sources.

---

# C. Self-review — Ingestion (spec 067)

**Trạng thái: self-review, chờ owner review.**

Ngày kiểm tra nguồn: 03/12/2026. Ngày của tất cả kịch bản: 15/11/2026. Các số liệu, thời điểm và sự cố là giả định minh họa, không phải incident report. Đây là bản biên tập và kiểm tra cấu trúc cục bộ, không phải bản được owner duyệt. Không có repo Chalkline, renderer hoặc bản `reviews/fast-metadata-cleaner.md` thực tế trong môi trường hiện tại; rubric dưới đây dựa trên đặc tả 067 mà owner cung cấp. Không thay đổi repository.

## 1. Phạm vi và đối chiếu taxonomy

Đối chiếu Chapter 2, *Data Engineering Design Patterns*, Bartosz Konieczny (O'Reilly, 2025), bản sách người dùng cung cấp trước đây, cùng bảng tổng kết appendix: các tên Full Loader, Incremental Loader, Change Data Capture, Passthrough Replicator, Transformation Replicator, Compactor, Readiness Marker và External Trigger đúng nhóm Data Ingestion. Chương sách phân biệt loading với replication, và mô tả readiness/pull với event-driven/push. Bốn subgroup của Chalkline là tổ chức biên tập riêng, không phải khẳng định sách có đúng bốn subgroup như vậy. Các giao thức manifest, token mapping, overlap, ledger và kịch bản đều được thiết kế riêng cho gói này. Không chép code, dữ liệu hoặc đoạn văn của sách.

## 2. Accuracy matrix

`Verified` nghĩa là nội dung có tài liệu chính thức đã mở và đối chiếu, không có nghĩa đã thực thi trên engine. Một số hàng gộp những khẳng định cùng một cơ chế/nguồn để tránh lặp lại giữa VI, EN và câu hỏi. Các quy tắc thiết kế do ứng dụng sở hữu được tách khỏi hành vi mặc định của sản phẩm.

| Pattern / claim | Nguồn đã mở | Trạng thái |
|---|---|---|
| Full Loader: PostgreSQL 16 mặc định READ COMMITTED; các SELECT liên tiếp có thể quan sát các snapshot khác nhau; REPEATABLE READ cố định snapshot từ câu lệnh đầu tiên không điều khiển transaction. Session độc lập không tự chia sẻ snapshot. | [PG isolation](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| DELETE không WHERE xóa mọi dòng; INSERT INTO SELECT hợp lệ; các thay đổi trong cùng transaction chỉ trở thành trạng thái committed sau commit. | [PG DELETE](https://www.postgresql.org/docs/16/sql-delete.html), [PG INSERT](https://www.postgresql.org/docs/16/sql-insert.html), [PG isolation](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| Iceberg overwrite là atomic ở phạm vi bảng; Spark mặc định static; thiếu PARTITION clause trong static mode thay toàn bảng; dynamic mode khác. | [Iceberg 1.9.0 Spark writes](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Verified |
| Staging bất biến, một publisher, load_id cùng transaction đích giúp giải quyết phản hồi commit không rõ ràng; nguồn và đích không được giả định chung transaction. | Suy luận từ PG isolation và ranh giới transaction; hợp đồng của ví dụ. | Suy luận, đã nói rõ trong bài |
| 100.000/100.200 dòng, 200 MB, ngân sách 300 MB và 15 phút. | Giả định Chalkline | Minh họa |
| Incremental: PostgreSQL so sánh row constructor theo thứ tự trái sang phải; NULL có thể làm kết quả comparison không xác định. | [PG row comparison](https://www.postgresql.org/docs/16/functions-comparisons.html) | Verified |
| ON CONFLICT DO UPDATE, unique index/constraint và điều kiện WHERE ở update. | [PG INSERT](https://www.postgresql.org/docs/16/sql-insert.html) | Verified |
| Iceberg Spark MERGE yêu cầu extensions; một target row không được có nhiều source row cùng update. | [Iceberg writes](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Verified |
| Timestamp gán trước commit có thể bị bỏ sót khi dùng mốc cứng; overlap 10 phút khắc phục ví dụ nếu tổng độ trễ commit và sai số nằm trong bound, không backdate, dấu thay đổi được duy trì. Cursor và source_version có vai trò khác nhau. | [PG isolation](https://www.postgresql.org/docs/16/transaction-iso.html) + hợp đồng ứng dụng, không phải mặc định DB. | Suy luận, đã nói rõ trong bài |
| Dùng version tăng theo khóa và tombstone/version cuối để tránh hồi sinh bản ghi khi replay; upsert ví dụ chỉ cho dòng không xóa. | PG INSERT + quy tắc ứng dụng | Suy luận, đã nói rõ trong bài |
| 50 triệu dòng, 100 GB, 40.000 thay đổi/giờ, 2 GB/giờ, 5 phút transaction, item 81 05:58→06:03. | Giả định Chalkline | Minh họa |
| CDC: Debezium PostgreSQL dùng pgoutput/logical decoding, yêu cầu slot, publication, quyền thích hợp; snapshot.mode initial mặc định và tiếp tục đọc thay đổi từ ranh giới snapshot. | [Debezium 3.0 PostgreSQL connector](https://debezium.io/documentation/reference/3.0/connectors/postgresql.html), mục How connector works / Snapshots / Setting up | Verified |
| CDC event op r/c/u/d; delete event và tombstone null là hai loại record; REPLICA IDENTITY DEFAULT thường chỉ có khóa cũ đối với bảng có PK, FULL cho thêm before image; TOAST là trường hợp cần chú ý. | [Debezium 3.0 PostgreSQL connector](https://debezium.io/documentation/reference/3.0/connectors/postgresql.html), Data change events / Replica identity / TOAST | Verified |
| Connector crash trước khi ghi offset có thể sinh sự kiện lặp khi resume. LSN cung cấp vị trí nguồn; không coi nó mặc nhiên là ID duy nhất của mọi event. | [Debezium 3.0](https://debezium.io/documentation/reference/3.0/connectors/postgresql.html), Behavior when things go wrong | Verified (replay); Suy luận, đã nói rõ trong bài (identity contract) |
| Kafka offset nhận dạng record trong partition; committed position khác vị trí đang đọc. | [Kafka 3.9.2 KafkaConsumer](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html) | Verified |
| Slot theo dõi restart_lsn (WAL còn có thể cần) và confirmed_flush_lsn (tiến độ đã xác nhận); WAL retention phải được giám sát. | [PG replication slots](https://www.postgresql.org/docs/16/view-pg-replication-slots.html), [Debezium WAL disk space consumption](https://debezium.io/documentation/reference/3.0/connectors/postgresql.html) | Verified |
| Export và LSN độc lập có thể bỏ đoạn thay đổi; đích cần per-key order, xử lý replay và delete; đo SLA commit nguồn→đích phục vụ; rebootstrap nếu mất log. | Suy luận từ CDC protocol, offset và mô hình đích; các chi tiết implementation cần fault test. | Suy luận, đã nói rõ trong bài |
| 8 triệu orders, 500/min, 60 giây; order 42 NEW→PAID→removed. | Giả định Chalkline | Minh họa |
| Passthrough: S3 replication bất đồng bộ; live rule không tự sao chép object có trước rule; Batch Replication dùng cho existing objects đủ điều kiện. | [S3 replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) | Verified |
| S3 replication cần versioning cả hai bucket và quyền phù hợp, có thể bảo toàn version ID; phạm vi metadata và object phụ thuộc điều kiện. | [Requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html), [What does S3 replicate](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-what-is-isnot-replicated.html), [S3 replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) | Verified |
| Manifest immutable, checksum do publisher tính, mapping version nguồn/đích; re-encoding không được mặc nhiên xem là giống từng byte; kiểm tra 12 object tại đích trước mở lô; copy file không đồng nghĩa copy catalog. | Hợp đồng ứng dụng; [Iceberg procedures — rewrite_table_path](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) minh họa metadata paths riêng với file copy. | Suy luận, đã nói rõ trong bài |
| r17, r18, 12 file, 600 MB; 8/12 trước sự cố. | Giả định Chalkline | Minh họa |
| Transformation Replicator: PostgreSQL và Spark SQL hỗ trợ SELECT projection, JOIN; inner join loại khóa không có match. | [PG SELECT](https://www.postgresql.org/docs/16/sql-select.html), [Spark 3.5.6 SELECT](https://spark.apache.org/docs/3.5.6/sql-ref-syntax-qry-select.html) | Verified |
| Mapping một-một có coverage, version dùng chung giữa bảng; allowlist trước ranh giới; dữ liệu đã token hóa không tự chứng minh ẩn danh; không xuất mapping/log restricted. Không chọn thuật toán bảo mật hay kết luận tuân thủ pháp lý. | Hợp đồng chính sách minh họa và suy luận từ projection/join; cần security review nếu triển khai. | Suy luận, đã nói rõ trong bài |
| 1 triệu customers; 200 khóa thiếu mapping ở câu Middle; region/status được phê duyệt. | Giả định Chalkline | Minh họa |
| Compactor: Iceberg rewrite_data_files, binpack, where là predicate chọn file, target-file-size-bytes là target, partial-progress.enabled mặc định false, bật có thể commit từng nhóm. | [Iceberg 1.9.0 Spark procedures](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified |
| SQL sử dụng Spark string literal ngoặc kép bao quanh predicate có DATE literal; giả định cấu hình cho phép. | [Spark 3.5.6 literals](https://spark.apache.org/docs/3.5.6/sql-ref-literals.html), [Iceberg procedures](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified theo tài liệu; chưa chạy engine |
| Iceberg có atomic commit và optimistic concurrency; rewrite có validation tập file, thao tác concurrent cùng file có thể conflict; không phải mọi append đều conflict. | [Iceberg 1.9.0 reliability](https://iceberg.apache.org/docs/1.9.0/reliability/) | Verified |
| Snapshot cũ có thể còn tham chiếu file; expire_snapshots khác rewrite_data_files, cleanup chỉ theo retention; small files tăng overhead. | [Iceberg 1.9.0 maintenance](https://iceberg.apache.org/docs/1.9.0/maintenance/), [Iceberg procedures](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified |
| 2.048×2 MiB=4 GiB; 256 MiB target cho ước tính ~16 file nếu kích thước mã hóa không đổi; tổng count có thể tăng do append hợp lệ. | Phép tính và giả định kịch bản | Minh họa |
| Readiness Marker: sensor chờ điều kiện; reschedule giải phóng worker giữa lần kiểm tra. | [Airflow 2.10.5 sensors](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/sensors.html) | Verified |
| Airflow Dataset logical URI; chỉ successful producer task update dataset, skip/fail không update; multiple datasets schedule theo sự kiện update không kiểm tra business_date. | [Airflow 2.10.5 data-aware scheduling](https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html) | Verified (scheduler); Suy luận, đã nói rõ trong bài (ngày nghiệp vụ) |
| Marker versioned, 24 file và checksum, revision mới cho correction, consumer ledger riêng; deadline không thay thế completeness. | Hợp đồng ứng dụng | Suy luận, đã nói rõ trong bài |
| 23/24 file lúc 06:00, đủ 06:18, marker 06:20, xử lý 06:22→06:42, deadline 07:00. | Giả định Chalkline | Minh họa |
| External Trigger: S3 Event Notifications at-least-once, có thể chậm, có thể gửi tới SQS; notification order không bảo đảm; sequencer chỉ so được cùng object key. | [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html), [Event message structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html) | Verified |
| Airflow DAG runs là từng lần thực thi; có thể nhiều run đồng thời, hỗ trợ external trigger. | [Airflow 2.10.5 DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html) | Verified |
| Unique business key, deterministic run identity, lookup, durable ledger, reconciliation, conditional publication theo revision là thiết kế ứng dụng, không phải distributed transaction hoặc đảm bảo exactly-once execution. | Suy luận từ ranh giới Airflow/S3 và ledger thiết kế riêng | Suy luận, đã nói rõ trong bài |
| r31, revision 1, notifications 06:01/06:02, 2 releases/tuần, 4 phút xử lý, 10 phút bình thường. | Giả định Chalkline | Minh họa |
| SQL runtime, Iceberg concurrency thực tế, connector snapshot→delete/replay, Airflow run ID collision / API response, renderer grading partial credit, schema import trong repo. | Chưa có engine, connector hoặc repo để thử. REST API docs đã mở nhưng không có nội dung đọc được; trang hướng dẫn TriggerDagRun riêng không truy cập được, không dùng làm căn cứ. | Chưa kiểm chứng |

## 3. Competency objectives và kiểm tra định lượng

Đếm bằng `len(text.split())`: bao gồm tiêu đề, bảng và code; không tương đương số từ ngôn ngữ học. Kiểm tra đọc file qua `runpy` với helper giả lập trả về plain dict/string, không dùng renderer thật. Mọi `why` có văn bản. Kiểm tra ngôn ngữ: phát hiện ký tự tiếng Việt có dấu ở EN (không thấy); VI có dấu tiếng Việt, có thuật ngữ kỹ thuật, identifier và bảng/đoạn code tiếng Anh theo yêu cầu. Kiểm tra này không chứng minh văn phong tự nhiên hoặc không có từ tiếng Việt không dấu. Không tự nhận đã review bởi người khác.

| Reading | VI | EN |
|---|---:|---:|
| pattern:ingestion | 411 | 359 |
| full-loader | 807 | 680 |
| incremental-loader | 782 | 677 |
| change-data-capture | 820 | 700 |
| passthrough-replicator | 779 | 671 |
| transformation-replicator | 780 | 673 |
| compactor | 775 | 634 |
| readiness-marker | 762 | 649 |
| external-trigger | 775 | 637 |

| Question | Level | Prompt | Explain | Option min–max | Competency objective |
|---|---|---:|---:|---|---|
| `sys-fl-scope` | J | 87 | 88 | 12–15 | Chọn phạm vi nạp theo kích thước và nhu cầu trạng thái. |
| `sys-fl-snapshot` | M | 89 | 80 | 12–14 | Phân biệt transaction mặc định với snapshot nhất quán. |
| `sys-fl-publish` | S | 85 | 80 | 11–16 | Thiết kế thay thế nguyên tử và xác nhận commit. |
| `sys-il-gap` | J | 82 | 78 | 12–13 | Nhận ra khoảng trống do commit muộn. |
| `sys-il-retry` | M | 88 | 80 | 12–16 | Đặt tiến độ sau công bố và chống lùi version. |
| `sys-il-contract` | S | 94 | 86 | 11–14 | Quyết định thay đổi chiến lược khi không còn bound. |
| `sys-cdc-source` | J | 92 | 88 | 11–14 | Nhận ra giới hạn của polling với xóa vật lý. |
| `sys-cdc-bootstrap` | M | 83 | 82 | 13–17 | Kết nối snapshot và vị trí WAL. |
| `sys-cdc-recovery` | S | 88 | 86 | 13–19 | Quản lý WAL và phân biệt replay với mất log. |
| `sys-pr-reproduce` | J | 89 | 84 | 12–15 | Chọn bản sao theo phiên bản nguồn. |
| `sys-pr-partial` | M | 82 | 80 | 11–14 | Phục hồi replica bằng manifest bất biến. |
| `sys-pr-infra` | S | 88 | 85 | 12–14 | Bảo vệ yêu cầu fidelity khi chuyển cơ chế sao chép. |
| `sys-tr-boundary` | J | 83 | 80 | 13–15 | Đặt chuyển đổi trước ranh giới quyền. |
| `sys-tr-mapping` | M | 90 | 82 | 12–17 | Kiểm tra tính đầy đủ và ổn định của mapping. |
| `sys-tr-evolution` | S | 87 | 82 | 11–13 | Thiết kế projection và policy version chống rò rỉ. |
| `sys-co-files` | J | 83 | 80 | 13–15 | Nhận ra chi phí file nhỏ và chọn rewrite. |
| `sys-co-snapshots` | M | 81 | 81 | 12–14 | Phân biệt rewrite với cleanup vật lý. |
| `sys-co-concurrent` | S | 85 | 80 | 14–17 | Thiết kế compaction có giới hạn và xử lý xung đột. |
| `sys-rm-complete` | J | 81 | 79 | 12–15 | Xác định điều kiện hoàn tất lô. |
| `sys-rm-revision` | M | 85 | 77 | 11–13 | Gắn readiness với revision bất biến. |
| `sys-rm-multi` | S | 89 | 82 | 11–14 | Phân biệt tín hiệu điều phối với cùng kỳ nghiệp vụ. |
| `sys-et-frequency` | J | 84 | 80 | 13–14 | Chọn cơ chế khởi động theo đặc điểm arrival. |
| `sys-et-duplicate` | M | 82 | 76 | 12–14 | Khôi phục yêu cầu khi gửi trigger chưa rõ kết quả. |
| `sys-et-order` | S | 92 | 84 | 13–15 | Thiết kế thứ tự công bố và đường đối soát. |
| `sys-in-mixed` | M | 97 | 83 | 12–14 | Ghép quyết định với hợp đồng của từng nguồn. |
| `sys-in-case` | S | 93 | 89 | -–- | Phối hợp phạm vi đọc, bảo mật bản sao, công bố lô và phục hồi trigger trong các ràng buộc độc lập. |

Senior case (5 steps):

| Criterion | Points | Prompt words |
|---|---:|---:|
| Thu nhận thay đổi và xóa | 25 | 82 |
| Ranh giới dữ liệu hạn chế | 20 | 85 |
| Bảo trì vật lý | 15 | 79 |
| Điều kiện công bố hóa đơn | 20 | 80 |
| Phục hồi điều phối | 20 | 83 |

- 9 nodes; 8 pattern slugs xuất hiện đúng một lần trong 4 subgroups; 26 question IDs duy nhất; 24 single, 1 multi, 1 case. Mức độ: 8 Junior, 9 Middle, 9 Senior.
- 26/26 prompt 70–120, explain 60–100; 5/5 case step prompt 70–120. 16/16 bài pattern và 2/2 bài family trong khoảng yêu cầu.
- 8/8 figure IDs trùng spec và marker VI/EN.
- 24 single: vị trí đáp án đúng A/B/C/D = {1: 7, 2: 6, 0: 5, 3: 6} (0-based). Chênh lệch độ dài option lớn nhất trong câu thường: 6 từ. Correct option dài duy nhất: không có. Đây là heuristic, không phải bằng chứng distractor có độ phân biệt cao.
- 22 URL khác nhau trong `sources`, đã mở để đối chiếu.
- Case points 100, `criterion` / `correct` tại từng step, `requirements` là cặp nhãn–giá trị, top-level `options` và `correct` là danh sách rỗng để giữ contract trường chung (owner cần xác nhận). Không `scoring`, không `rubric` dạng dict, không `ITEMS`.

## 4. Rubric 1–5 và bằng chứng

Điểm là đánh giá biên tập nội bộ, không thay thế review hoặc test. Chấm trung bình các tiêu chí con trong từng nhóm; trọng số áp dụng ở cấp nhóm.

| Nhóm | Tiêu chí | Điểm / 5 | Bằng chứng / hạn chế |
|---|---|---:|---|
| Academic | Độ chính xác khái niệm | 4 | Phân tách snapshot/read boundary, commit, log, notification; CDC per-key ordering và commit recovery chưa có fault test. Không cho 5 chỉ từ tài liệu. |
| Academic | Độ sâu | 4 | Các bài có điều kiện đúng, timeline và sự cố; chưa đào sâu TOAST/schema evolution và trường hợp source failover. |
| Academic | Lập luận cơ chế | 4 | Item 81, order 42, file rewrite, marker và ledger đều có chuỗi nguyên nhân/hệ quả; ledger chưa có state machine thực thi. |
| Academic | Tính chặt chẽ kỹ thuật | 4 | Phiên bản và mặc định rõ; 4 SQL snippets chưa chạy trên engine; full loader SQL minh họa chỉ phần dữ liệu, không có DDL/control. |
| Academic | Tính thực tế production | 4 | Có giới hạn read budget, downtime, freshness, privacy và repair; số liệu đều giả định, chưa benchmark. |
| Academic | Trade-off | 4 | Mỗi pattern có ràng buộc loại trừ và thay thế; chưa lượng hóa chi phí hạ tầng theo workload thực. |
| Academic | Khả năng chuyển giao | 4 | Các ví dụ bao phủ PostgreSQL, Debezium, Kafka, Spark/Iceberg, S3 và Airflow; thiếu triển khai engine thứ hai cho một số pattern. |
| Academic | Bằng chứng | 4 | Nguồn chính thức gắn theo node và accuracy matrix; chưa có kết quả chạy engine. |
| Editorial | Mạch văn / kịch bản | 4 | 8 bài có cùng bảng, ngày, số liệu và timeline; một số đoạn còn dày thuật ngữ. |
| Editorial | VI tự nhiên | 4 | Đề được viết lại đầy đủ, bỏ kiểu ghi chú và cụm fast path/false clean/disposition; còn từ hybrid như candidate, mapping, ledger ở bài đọc. |
| Editorial | EN tự nhiên | 4 | Bản EN viết theo mạch riêng, có từ ngữ bản địa; chưa có editor độc lập. |
| Editorial | Cấu trúc / độ dài | 5 | Đếm toàn bộ bài, prompt/explain và case-step prompt nằm trong khoảng yêu cầu; heading và marker đủ. |
| Assessment | Ràng buộc và đáp án | 4 | 24 tình huống theo ba cấp, có budget/SLA/quyền/scope; case gắn các hợp đồng. Chưa thử với ứng viên. |
| Assessment | Distractor / độ phân biệt | 3 | Option có độ dài gần nhau và lý do sai; một số distractor vi phạm ràng buộc quá trực tiếp, đặc biệt privacy và readiness; cần reviewer xây phương án cạnh tranh khó hơn. |
| Assessment | Hints / explanations | 4 | 2/3 hints theo level, 60–100 từ explain; một số hint vẫn định hướng mạnh. |
| Assessment | Rubric / grading | 4 | Multi dùng correct list, case 5 criterion tổng 100; chưa kiểm tra renderer/điểm từng phần trong repo. |
| Learning | Tiến trình độ khó | 4 | J nhận diện, M xử lý, S bảo vệ thiết kế; Senior vẫn là lựa chọn phương án, chưa đo lập luận tự do. |
| Learning | Trực quan | 4 | 8 spec tập trung vào ranh giới/trạng thái; chưa render component. |
| Learning | Khả năng ôn lại | 4 | Follow-up và changes_when đầy đủ; spoken có ở Senior riêng và case, chưa có tất cả Junior/Middle. |

| Nhóm | Trung bình | Trọng số | Điểm đóng góp |
|---|---:|---:|---:|
| Academic | 4.00 | 35% | 1.400 |
| Editorial | 4.25 | 30% | 1.275 |
| Assessment | 3.75 | 25% | 0.9375 |
| Learning | 4.00 | 10% | 0.400 |
| **Tổng** | | 100% | **4.0125 / 5** |

**Chưa đạt ngưỡng duyệt:** tổng 4.01 < 4.2; độ chính xác khái niệm 4 < 5; tiêu chí thấp nhất 3. Không nâng điểm theo việc đã đủ số lượng. Cần review cơ chế và chạy fault matrix thực tế, tăng độ cạnh tranh của distractor, kiểm tra renderer và chỉnh văn phong VI trước khi owner xem xét publish.

## 5. Câu hỏi mở cho owner / tích hợp

- Spec 067 yêu cầu import `from system_content ...`. Nếu module chính import các family trước khi định nghĩa helper, cần đổi thứ tự import để không circular import. Kiểm tra `P` và `G` theo module riêng. Case top-level `options=[]`, `correct=[]` giữ trường chung; xác nhận build chấp nhận với kind case. Nếu renderer chỉ đọc answer từ step, giữ hoặc bỏ hai trường rỗng theo contract thực tế.
- `pattern:ingestion` group và 4 subgroup là lựa chọn biên tập; xác nhận có muốn nhóm Compactor cùng readiness hay giữ nhóm vật lý riêng. Không gán cách nhóm này cho tác giả.
- Kiểm thử Full Loader: reader song song với DELETE/INSERT, crash sau commit trước ACK, rerun cùng staging. Incremental: late commit tại bound, equal timestamps, delete version rồi replay cũ, transaction rollback. CDC: snapshot→update→delete, connector crash trước flush, duplicate qua offset khác, WAL mất, version identity khi có nhiều record cùng LSN. Không coi per-key order là đảm bảo mặc nhiên của mọi sink.
- Compactor: chạy `CALL` đúng catalog và cấu hình SQL literal, append/concurrent rewrite, partial progress, đọc snapshot cũ, cleanup. Readiness: marker cũ, 23/24, marker đến trước data, correction revision. External Trigger: notification lặp, revision đảo thứ tự, run submission mất ACK, cùng run ID, replay và reconciliation. Xác định API/CLI cụ thể theo deployment, không suy ra bảo đảm từ tên ID.
- Transformation: kiểm thử allowlist và schema mới, 200 token thiếu, mapping version, log/DLQ hạn chế; cần owner/security review chính sách và tokenization. Không xem bản sao là anonymous nếu chưa đánh giá.
- Review distractor theo phong cách FMC: một số phương án sai bị loại dễ vì trực tiếp phá cấm, đặc biệt `sys-tr-boundary`, `sys-rm-complete`; nên thử blind review với ứng viên Middle/Senior. Kiểm tra UI không hiện pattern tags trong lúc làm đề, multi partial credit, case rubric, 8 component trong `readingFigures.tsx`. Bản câu hỏi chỉ có VI theo yêu cầu; chưa bổ sung EN.

---

# B. Figure specifications — Ingestion

**Contract:** 8 component IDs match the `::fig` markers in both localized readings. All visible labels use English, at most four words (values and identifiers are data). Date: November 15, 2026. All scenarios are illustrative; do not add unsupported system guarantees. Render the same figures in VI and EN; accompanying captions may be localized. Use plain tables, arrows and clear commit boundaries; do not depict staging as readable before publication. Color is secondary to labels. On small screens, allow horizontal scroll or stack panels without changing the time order.

## `full-load-publish`

Type: before/after with commit boundary. Show three blocks in reading order: `Source snapshot` (100,000 rows, 200 MB), `Staging` (100,000 rows, checked), `Published table` (100,200 rows). Label arrow from source `Extract`; arrow from staging to published table `Replace in transaction`. Show a second frame `After commit`: published table 100,000 rows. Below, `Failed load` → `Previous version` (100,200 rows). Do not show source and destination as one transaction. Purpose: distinguish extraction completeness from atomic publication.

## `incremental-boundary`

Type: timeline with two lanes. Axis: `05:50`, `05:58`, `06:00`, `06:03`, `07:00`. Upper lane `Source transaction`: `Item 81`, `Timestamp` at 05:58, `Commit` at 06:03. Lower lane `Read range`: show prior boundary at 06:00; strict range 06:00–07:00 misses 05:58. Highlight next range `[05:50, 07:00)` as `Overlap`. Add a state cell `Cursor` (06:00 → 07:00 after successful write). Purpose: show why timestamp assignment and commit visibility can differ and why the bounded overlap recovers item 81.

## `cdc-bootstrap`

Type: aligned timeline. Top `Initial snapshot` contains `Order 42` = `NEW` at 06:00. Bottom `Change log`: 06:01 `UPDATE PAID`; 06:02 `DELETE`. Mark `Log boundary` aligned with snapshot protocol, not a fabricated LSN value. Right `Apply in order`: `NEW` → `PAID` → `Removed`. A contrasting lower track `Late log start` at 06:03 leaves `NEW`; mark `Missing changes`. Purpose: expose the gap between an independent export and later log start.

## `passthrough-version`

Type: flow with versioned membership. Left `Production r17`: 12 small file icons `01`…`12`, total 600 MB, connected to `Source manifest`. A visually separate `Production r18` block appears at 06:20 and has no arrow to r17 destination. Center `Copy by manifest`. Right `Staging r17`: 8 confirmed objects and 4 pending, then 12/12; gate `Verify checksums` → `Publish r17`. Purpose: show resume using an immutable member list instead of copying a moving prefix. No guarantee about object transfer order.

## `transformed-replica`

Type: flow, trust boundary. Left `Production` contains `Customers` (1,000,000 rows), `Orders`, `Token mapping`. A shared arrow from mapping to both transforms `Project and join`. Next `Validate candidate`: row count, `Unique tokens`, `Allowed columns`. Draw vertical `Trust boundary` after validation. Right `Staging` contains `Customers replica` with `customer_token`, `region`, `status` and `Orders replica` with matching `customer_token`. Keep `email`, `phone`, `customer_id` inside production. Purpose: show that both datasets use the same protected mapping and restricted fields do not cross.

## `compact-files`

Type: before/after file layout and snapshot references. Left `Snapshot A` points to a schematic cluster `2,048 files` / `2 MiB average` / `≈4 GiB`. Center `Rewrite files` with `Target 256 MiB`. Right `Snapshot B` points to `≈16 files` (estimate, unchanged encoded size assumed). Keep a line from `Snapshot A` to old files, labelled `Retained snapshot`. Add `Retention cleanup` separately; no delete arrow at rewrite commit. Purpose: distinguish logical replacement of referenced files from physical deletion. Concurrent new appends are not drawn as part of the fixed rewrite input.

## `readiness-gate`

Type: timeline with a gate. `06:00` → `23 of 24` → `06:18` → `24 of 24` → `06:20` → `Ready manifest` → `06:22` → `Consumer starts` → `06:42` → `Report published`. Add separate reference markers `06:40` / `No time buffer`, `07:00` / `Deadline`. Under gate show `Batch ID`, `Revision`, `File list`, `Checksums`. Purpose: show why arrival of any file or a fixed run time is not enough to establish completion.

## `event-trigger-ledger`

Type: event flow with duplicate and uncertain response. `Ready r31 v1` → two notification arrows labelled `06:01`, `06:02` into `Handler`; converge at `Request ledger` with one row `r31 / 1 / PENDING`. Arrow `Submit run` to `Airflow run`; dashed return `Unknown response`. Recovery arrow `Lookup run` from ledger to Airflow. Right `Verify publication` → `SUCCEEDED`; lower arrow `Reconcile markers` back to ledger. Purpose: distinguish multiple deliveries, one logical request, run existence and business completion. Do not imply exactly one execution or a distributed transaction.
