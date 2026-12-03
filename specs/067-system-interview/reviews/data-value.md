# Review: Data Value family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit ff04efa), integrated locally for the owner's review. The author's own score is 3.97/5,
below the 4.2 gate, with conceptual accuracy 4 (gate: 5) and technical rigour 3. Nothing here is
PASS.

## Integration notes (in the repo, 2026-12-03)

- Content: `scripts/system_content_data_value.py`, added to `FAMILY_MODULES`. Built on the first
  run with no conversion (36 nodes, 102 questions in total). 10 patterns, 32 questions
  (30 single, 1 multi, 1 case with 5 steps of 4 options).
- Only edit: removed the case's top-level `options` / `correct` (empty; the build ignores them).
- 10 figures built in `readingFigures.tsx` from the spec (B), checked at 1440px in vi and en.

## Integrator's notes for the owner (not part of the author's self-review)

- The Ingestion lessons landed: no bracket citations, no "Lấy bảng" openings, case steps have
  4 options, and the strongest distractors are full designs that break one constraint (e.g.
  `received_at` instead of `order_time`, `in-flight=1` when 3 are needed). Correct answers sit at
  A/B/C/D 8/8/7/7.
- Still open, for you to decide:
  - The 10 "Hỏng ra sao" timeline tables in the Vietnamese readings are entirely in English
    (`Time | State | Reader sees` and English rows). Ingestion's were Vietnamese. Translate, or
    accept as figure-like labels?
  - Each pattern's three prompts repeat the same 2–3 sentence scenario opening word for word,
    which pads them to the 70-word minimum; a few prompts tack a constraint on after the
    question (`sys-dv-wr-contract`, `sys-dv-md-legacy`, `sys-dv-is-close`).
  - Correct options' `why` often start with "Đúng:"; harmless after submission, but different
    from the other families.
  - Questions are Vietnamese only; `spoken` on Senior questions and the case only.
- I read the whole file and checked the main claims against my own knowledge (Spark
  `multipleWatermarkPolicy` default min, no Update mode for streaming session windows, Flink
  allowed lateness 0 and checkpointing off by default, Kafka 3.9 idempotence default and
  in-flight ≤ 5, Kinesis `PutRecords` without ordering). I found nothing wrong but did not reopen
  the sources. The 09:10 watermark when e3 (09:32) has arrived holds only because the watermark
  is global across users; the reading does not say so.

---

# Data Value — Self-review (Spec 067)

**Trạng thái: self-review, chờ owner review. Chưa đạt ngưỡng duyệt.**

Ngày kiểm tra nguồn: 2026-12-03. Phạm vi: 10 pattern, 11 node, 22 bản đọc, 32 câu hỏi, 10 figure spec.

## 1. Phạm vi và quyết định biên tập

Đối chiếu Chapter 5 của Bartosz Konieczny (O’Reilly 2025) qua trang mục lục chính thức đã mở và các đoạn Chapter 5/appendix trong bản sách người dùng từng cung cấp. Sách có năm nhóm: Enrichment, Decoration, Aggregation, Sessionization, Ordering. Spec giới hạn 2–4 subgroup nên gộp hai nhóm đầu thành Enrichment and Decoration; không gán cách tổ chức bốn nhóm cho tác giả. Tên và nghĩa cốt lõi 10 pattern được đối chiếu. Các tình huống, số liệu, timeline, code và đề phỏng vấn do Chalkline viết mới, không chép sách.

Các nguồn hệ thống được mở và đối chiếu theo Spark 3.5.6, PostgreSQL 16, Kafka 3.9 (Javadoc hiển thị 3.9.2), Flink 1.20 (trang hiển thị 1.20.3) và API Kinesis Data Streams. URL producer config cũ `/39/generated/producer_config.html` không mở được; đã thay bằng URL `/39/configuration/producer-configs/` mở được, không dùng URL lỗi làm bằng chứng. Không khẳng định đây là phiên bản mới nhất.

## 2. Accuracy matrix

Các trạng thái chỉ phản ánh mức hỗ trợ từ tài liệu và mô hình tham chiếu. Verified nghĩa là có nguồn chính thức hỗ trợ, không đồng nghĩa đã chạy engine hay được review độc lập. Các nguồn gắn cả reading và câu hỏi liên quan.

| Pattern | Khẳng định hoặc ranh giới | Nguồn / bằng chứng | Trạng thái |
|---|---|---|---|
| Family | Tên 10 pattern và năm nhóm của sách; bốn subgroup trong Chalkline là bố trí riêng. | [S01](https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch05.html) | Verified |
| Static Joiner | LEFT JOIN giữ dòng trái thiếu match; nhiều match cho nhiều dòng. | [S02](https://www.postgresql.org/docs/16/queries-table-expressions.html) | Verified |
| Static Joiner | Khoảng hiệu lực nửa mở chọn v1 ở 09:00, v2 ở 10:00; cần quy ước timezone. | [S02](https://www.postgresql.org/docs/16/queries-table-expressions.html), [S05](https://www.postgresql.org/docs/16/functions-datetime.html) | Suy luận, đã nói rõ trong bài |
| Static Joiner | Spark stream-static join không stateful ở cấp join. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) | Verified |
| Static Joiner | Broadcast là chiến lược vật lý; autoBroadcastJoinThreshold mặc định 10485760 byte, -1 tắt theo ngưỡng. | [S04](https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html) | Verified |
| Static Joiner | 1.240 dòng do 40 đơn match hai phiên bản; lưu release để replay. | Mô hình SQLite đơn giản và hợp đồng ví dụ; không phải benchmark. | Minh họa |
| Dynamic Joiner | Stream-stream inner join có thể không dùng watermark; state có thể tăng vô hạn nếu không có giới hạn. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) | Verified |
| Dynamic Joiner | Cần event-time constraints và watermark phù hợp để giới hạn state; outer join cần điều kiện cho kết quả NULL. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html), [S06](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.withWatermark.html) | Verified |
| Dynamic Joiner | multipleWatermarkPolicy mặc định min; max có thể drop phía chậm mạnh hơn; không đổi với checkpoint cũ. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) | Verified |
| Dynamic Joiner | Watermark không phải TTL đồng hồ; event quá delay có thể được xử lý hoặc không. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html), [S06](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.withWatermark.html) | Verified |
| Dynamic Joiner | o17/p17 thỏa khoảng 10 phút, tới ở 09:14; trạng thái order khác grain match. | Python reference + hợp đồng ví dụ. | Minh họa |
| Wrapper | jsonb_build_object tạo JSON object từ các cặp key/value; JSONB không lưu nguyên dạng text input. | [S07](https://www.postgresql.org/docs/16/functions-json.html), [S09](https://www.postgresql.org/docs/16/datatype-json.html) | Verified |
| Wrapper | Envelope riêng namespace; receipt time và attempt, version envelope và payload độc lập là quy ước ứng dụng. | Hợp đồng thiết kế trong bài; không gán cho PostgreSQL. | Suy luận, đã nói rõ trong bài |
| Wrapper | Không thể hứa kiểm tra chữ ký byte nguồn từ JSONB đã mất biểu diễn gốc. | [S09](https://www.postgresql.org/docs/16/datatype-json.html) | Suy luận, đã nói rõ trong bài |
| Metadata Decorator | Kafka ProducerRecord tách key, value và headers; constructor nhận headers. | [S08](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html) | Verified |
| Metadata Decorator | Đổi key có thể thay định tuyến; giữ nguyên key theo hợp đồng; không giả định mọi partitioner giống nhau. | [S08](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html), [S10](https://kafka.apache.org/39/configuration/producer-configs/) | Verified |
| Metadata Decorator | Adapter value-only bỏ headers; context tự khai không xác thực danh tính; gateway và archive là thiết kế giả định. | Hợp đồng ví dụ; không gán chức năng kiểm tra quyền header cho Kafka. | Suy luận, đã nói rõ trong bài |
| Distributed Aggregator | Spark shuffle phân phối lại theo key; keyed reductions có thể tạo state map-side, dùng mạng/disk và spill. | [S11](https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html) | Verified |
| Distributed Aggregator | DataFrame.groupBy và aggregate; SUM/COUNT/AVG là các phép tổng hợp. | [S13](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.groupBy.html), [S12](https://www.postgresql.org/docs/16/functions-aggregate.html) | Verified |
| Distributed Aggregator | Tổng 1.500, count 110, mean 13,64; mean cục bộ 10 và 50 cho sai 30. | Python reference trên số liệu đã nêu. | Minh họa |
| Distributed Aggregator | Distinct count của các tập giao nhau không cộng được; merge sum/count và salt theo order_id có thể chia khóa nóng. | Suy luận đại số và cơ chế shuffle; hiệu quả thực tế phải đo. | Suy luận, đã nói rõ trong bài |
| Local Aggregator | sortWithinPartitions chỉ sort nội bộ, repartition theo biểu thức tạo hash partitioning. | [S15](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html), [S16](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.repartition.html) | Verified |
| Local Aggregator | Kafka Streams groupByKey có thể repartition sau phép đổi key; kiểm tra topology. | [S14](https://kafka.apache.org/39/javadoc/org/apache/kafka/streams/kstream/KStream.html) | Verified |
| Local Aggregator | Cùng key ở một processing partition là điều kiện của local final aggregate; routing đổi giữa giờ làm tách 100 và 20. | Hợp đồng placement của ví dụ; không khẳng định mọi producer đổi số partition đều chuyển s7. | Suy luận, đã nói rõ trong bài |
| Incremental Sessionizer | LAG, SUM OVER và timestamp interval arithmetic; code chỉ tính trên input đầy đủ. | [S17](https://www.postgresql.org/docs/16/functions-window.html), [S12](https://www.postgresql.org/docs/16/functions-aggregate.html), [S05](https://www.postgresql.org/docs/16/functions-datetime.html) | Verified |
| Incremental Sessionizer | 09:50/10:05 cùng phiên, 10:40 phiên khác; 10:23 nối cả hai. | Python reference, gap >=20 bắt đầu phiên mới. | Minh họa |
| Incremental Sessionizer | Completeness frontier không phải giờ scheduler; pending-state/publication và correction phụ thuộc lô trước. | Hợp đồng ứng dụng, không gán cho engine. | Suy luận, đã nói rõ trong bài |
| Stateful Sessionizer | Flink event-time session windows tạo/merge interval; allowed lateness mặc định 0, cấu hình allowedLateness và late side output. | [S18](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/) | Verified |
| Stateful Sessionizer | Spark 3.5.6 session_window streaming không hỗ trợ Update mode; có key bổ sung; append chờ final. | [S03](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html) | Verified |
| Stateful Sessionizer | Flink checkpoint mặc định tắt, enableCheckpointing(n), storage bền vững; state và tiến độ nguồn không tự commit sink ngoài. | [S19](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/) | Verified |
| Stateful Sessionizer | Watermark 09:10 < event e2=09:16; merge ba khoảng khi state còn giữ. Last event 09:32 khác end 09:52. | Python reference và giả định state còn hợp nhất được; không phải trace Spark/Flink thật. | Minh họa |
| Stateful Sessionizer | Provisional revision có thể cần retire identity cũ; external sink cần cơ chế replay-safe. | Thiết kế ứng dụng; sink cụ thể chưa được chọn. | Suy luận, đã nói rõ trong bài |
| Bin Pack Orderer | PutRecords có partial success, một lỗi không chặn các record khác, API không cam kết thứ tự. | [S20](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecords.html) | Verified |
| Bin Pack Orderer | PutRecord trên cùng shard và SequenceNumberForOrdering với cùng client/key có scope cụ thể. | [S20](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecords.html), [S21](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecord.html) | Verified |
| Bin Pack Orderer | Một record/key mỗi lượt, retry confirmed failure trước lượt kế; không bảo đảm log vật lý qua timeout hoặc crash. | Suy luận dưới giả định writer độc quyền và xác nhận rõ; nguồn API: [S20](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecords.html) | Suy luận, đã nói rõ trong bài |
| Bin Pack Orderer | A1/C1 success, B1 rejected, chỉ retry B1; 60.000/10 phút và single-record không đạt là giả định đề. | Python reference cho điều kiện mở lượt; chưa benchmark Kinesis. | Minh họa |
| FIFO Orderer | KafkaProducer.send bất đồng bộ, trả Future; chờ kết quả trước khi tiến. | [S22](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html) | Verified |
| FIFO Orderer | Kafka 3.9 idempotence mặc định true nếu không xung đột; acks=all, retries>0, in-flight<=5; retry reorder khi idempotence=false và in-flight>1. | [S10](https://kafka.apache.org/39/configuration/producer-configs/) | Verified |
| FIFO Orderer | Idempotent producer không loại trùng mọi lần application resend; guarantee giới hạn session producer. | [S22](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html) | Verified |
| FIFO Orderer | PostgreSQL local transaction có thể gộp cập nhật inventory và progress; không suy ra transaction liên hệ thống. | [S23](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| FIFO Orderer | Ack rồi crash trước progress có thể replay A2; contiguous sequence bỏ duplicate, không nhảy gap. | Python reference và hợp đồng một writer; chưa thử crash thật. | Suy luận, đã nói rõ trong bài |
| Tất cả | Khả năng giữ metadata qua connector cụ thể; throughput, state size, latency thực tế; đúng runtime code với Spark/Flink/PostgreSQL và renderer Chalkline. | Không có engine hoặc repo trong môi trường; không cam kết kết quả production. | Chưa kiểm chứng |

### Danh mục URL đã mở

- **S01** — [Data Engineering Design Patterns, Chapter 5](https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch05.html)
- **S02** — [PostgreSQL 16: Table Expressions](https://www.postgresql.org/docs/16/queries-table-expressions.html)
- **S03** — [Spark 3.5.6: Structured Streaming Programming Guide](https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html)
- **S04** — [Spark 3.5.6: Performance Tuning](https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html)
- **S05** — [PostgreSQL 16: Date/Time Functions and Operators](https://www.postgresql.org/docs/16/functions-datetime.html)
- **S06** — [Spark 3.5.6: DataFrame.withWatermark](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.withWatermark.html)
- **S07** — [PostgreSQL 16: JSON Functions and Operators](https://www.postgresql.org/docs/16/functions-json.html)
- **S08** — [Kafka 3.9: ProducerRecord](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html)
- **S09** — [PostgreSQL 16: JSON Types](https://www.postgresql.org/docs/16/datatype-json.html)
- **S10** — [Kafka 3.9: Producer Configs](https://kafka.apache.org/39/configuration/producer-configs/)
- **S11** — [Spark 3.5.6: RDD Programming Guide](https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html)
- **S12** — [PostgreSQL 16: Aggregate Functions](https://www.postgresql.org/docs/16/functions-aggregate.html)
- **S13** — [Spark 3.5.6: DataFrame.groupBy](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.groupBy.html)
- **S14** — [Kafka 3.9: KStream](https://kafka.apache.org/39/javadoc/org/apache/kafka/streams/kstream/KStream.html)
- **S15** — [Spark 3.5.6: sortWithinPartitions](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html)
- **S16** — [Spark 3.5.6: repartition](https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.repartition.html)
- **S17** — [PostgreSQL 16: Window Functions](https://www.postgresql.org/docs/16/functions-window.html)
- **S18** — [Flink 1.20: Windows](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/)
- **S19** — [Flink 1.20: Checkpointing](https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/)
- **S20** — [Amazon Kinesis Data Streams: PutRecords](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecords.html)
- **S21** — [Amazon Kinesis Data Streams: PutRecord](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecord.html)
- **S22** — [Kafka 3.9: KafkaProducer](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html)
- **S23** — [PostgreSQL 16: Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)

## 3. Competency objectives

| ID | Level | Skill | Objective |
|---|---|---|---|
| `sys-dv-sj-version` | J | modeling | Chọn phiên bản theo thời điểm nghiệp vụ. |
| `sys-dv-sj-overlap` | M | diagnosis | Phát hiện lỗi cardinality do khoảng hiệu lực chồng nhau. |
| `sys-dv-sj-replay` | S | reliability | Thiết kế replay với phiên bản tham chiếu cố định. |
| `sys-dv-dj-delay` | J | diagnosis | Nhận ra hai phía đến độc lập và trạng thái chờ. |
| `sys-dv-dj-bound` | M | reliability | Phân biệt join horizon với watermark. |
| `sys-dv-dj-cardinality` | S | modeling | Tách grain của cặp match và trạng thái đơn. |
| `sys-dv-wr-contract` | J | modeling | Phân biệt trường nghiệp vụ và ngữ cảnh tiếp nhận. |
| `sys-dv-wr-bytes` | M | governance | Phân biệt giữ JSON logic với bảo toàn byte. |
| `sys-dv-wr-replay` | S | reliability | Thiết kế version và receipt time khi replay. |
| `sys-dv-md-legacy` | J | governance | Chọn nơi chứa metadata theo hợp đồng tương thích. |
| `sys-dv-md-archive` | M | diagnosis | Tìm điểm mất metadata và sửa đúng tầng. |
| `sys-dv-md-trust` | S | governance | Tách metadata tự khai và chứng cứ xác thực. |
| `sys-dv-da-mean` | J | modeling | Chọn thống kê trung gian có thể hợp nhất đúng. |
| `sys-dv-da-distinct` | M | modeling | Nhận ra distinct count không cộng được trên tập chồng lấp. |
| `sys-dv-da-skew` | S | cost | Thiết kế phân tán khóa nóng với phép cộng được. |
| `sys-dv-la-placement` | J | cost | Nhận biết khi kết quả cục bộ hoàn chỉnh. |
| `sys-dv-la-migrate` | M | reliability | Phục hồi nhóm bị tách sau thay đổi routing. |
| `sys-dv-la-key` | S | tradeoff | Đánh giá lợi ích cục bộ khi thêm chiều nhóm. |
| `sys-dv-is-boundary` | J | modeling | Nhận ra batch boundary không phải session boundary. |
| `sys-dv-is-close` | M | reliability | Tách completeness frontier và thời gian chạy. |
| `sys-dv-is-backfill` | S | reliability | Thiết kế correction khi sự kiện muộn nối hai phiên. |
| `sys-dv-ss-bridge` | J | modeling | Nhận biết session merge theo event time. |
| `sys-dv-ss-output` | M | tradeoff | Tách provisional và final theo giới hạn output mode. |
| `sys-dv-ss-recovery` | S | reliability | Phân biệt checkpoint state với giao dịch sink. |
| `sys-dv-bp-round` | J | reliability | Lập bulk có tối đa một record mỗi khóa chưa xác nhận. |
| `sys-dv-bp-retry` | M | operations | Phân biệt confirmed failure và successful records trong bulk. |
| `sys-dv-bp-uncertain` | S | tradeoff | Không nhầm điều phối gửi với guarantee của dịch vụ. |
| `sys-dv-fo-ack` | J | reliability | Dùng xác nhận trước khi tiến record kế tiếp. |
| `sys-dv-fo-config` | M | operations | Chọn cấu hình idempotent producer hợp lệ. |
| `sys-dv-fo-crash` | S | reliability | Thiết kế replay cho trạng thái nghiệp vụ theo sequence. |
| `sys-dv-mixed-invariants` | M | diagnosis | Nhận diện các điều kiện đúng độc lập của enrichment, aggregation, sessionization và metadata. |
| `sys-dv-case` | S | tradeoff | Phối hợp các ranh giới version, matching, aggregation, session và publication trong một kiến trúc. |

### Rubric của Senior case (100 điểm)

| Step | Điểm | Năng lực |
|---|---:|---|
| Thời điểm tham chiếu | 20 | Chọn thời điểm nghiệp vụ, version và giữ cardinality. |
| Ghép hai luồng | 20 | Giới hạn matching và state theo event time. |
| Kết quả tổng hợp | 20 | Hợp nhất thống kê trung gian đúng đơn vị. |
| Phiên và revision | 20 | Tách provisional và final có revision. |
| Thứ tự và replay | 20 | Bảo vệ thứ tự theo key và tác động qua replay. |

## 4. Kiểm tra thực thi và schema

Chạy chính file Python xuất ra bằng `compile` và `exec` với module `system_content` giả lập gồm J/M/S, vi, bilingual, opt. Kiểm tra set khóa cho node family, pattern, subgroup, câu hỏi và case step; correct luôn list zero-based; unique ID, node refs, level, skills, tags, số hints, số option, 5 case steps tổng 100. Không dùng `ITEMS`, `scoring` hoặc rubric dict. `requirements` dạng cặp. Case có `options=[]`, `correct=[]` ở cấp ngoài để tuân yêu cầu trường bắt buộc; renderer thật vẫn cần xác nhận.

Kiểm tra 10 marker figure ở cả VI/EN, đúng một marker mỗi bài. AST parse toàn bộ block Python trong EN (khối VI giống EN). Kiểm tra không có ký tự dấu tiếng Việt đặc trưng trong reading EN bằng regex; đọc lại VI theo ngữ nghĩa, giữ technical term, code và nhãn tiếng Anh. Regex không phát hiện được tiếng Việt không dấu hoặc bản dịch gượng, do đó không coi đây là kiểm chứng ngôn ngữ tuyệt đối.

Chạy reference test: SQLite trên timestamps dạng text HH:MM để mô phỏng key-only join 1.240 dòng, temporal join 1.200 dòng và boundary 10:00 chọn Plus; Python kiểm tra sum/count/mean, phạm vi join, split/merge session, local contributions, acknowledgement barrier và contiguous sequence replay. Đây là kiểm tra logic minh họa, không phải PostgreSQL dialect, Spark/Flink, Kafka/Kinesis integration hoặc fault injection thực tế.

| Reading | VI (từ) | EN (từ) |
|---|---:|---:|
| Data Value | 425 | 357 |
| static-joiner | 715 | 664 |
| dynamic-joiner | 676 | 675 |
| wrapper | 629 | 621 |
| metadata-decorator | 686 | 628 |
| distributed-aggregator | 628 | 628 |
| local-aggregator | 653 | 621 |
| incremental-sessionizer | 662 | 656 |
| stateful-sessionizer | 678 | 658 |
| bin-pack-orderer | 670 | 613 |
| fifo-orderer | 685 | 621 |

Đếm từ bằng tách whitespace, gồm tiêu đề, code và bảng như Markdown. Family: 300–500; pattern: 500–900. 22/22 nằm trong ngưỡng. 32/32 prompt nằm trong 70–120 (84–113), 32/32 explain nằm trong 60–100 (66–86); 5/5 step prompt case nằm trong 70–120 (71–79).

30/30 single không có đáp án đúng là option dài nhất duy nhất (theo số từ). Đáp án A/B/C/D = 8/8/7/7. Từng case step có 4 option; tổng 20 option case. Một số near-miss dùng cùng kiến trúc nhưng đổi đúng một điều kiện (received_at thay order_time, lưu version cuối ngày thay version lúc công bố, thay barrier toàn lượt bằng barrier theo khóa, sequence lớn nhất thay contiguous sequence, in-flight=1 khi cần ít nhất 3). Kiểm tra độ dài chỉ là heuristic; chưa đo độ phân biệt ứng viên.

## 5. Rubric tự đánh giá (1–5)

Chia đều trọng số trong từng nhóm, sau đó nhân trọng số nhóm. Điểm không phải review độc lập.

| Nhóm | Tiêu chí | Điểm | Bằng chứng / hạn chế |
|---|---|---:|---|
| Academic (35%) | Độ chính xác khái niệm | 4 | Đã đối chiếu Chapter 5 và nguồn kỹ thuật; Bin Pack là ordering ở cấp bộ gửi, không phải guarantee của service. Chưa xác minh độc lập các trường hợp watermark/late merge và ranh giới API. |
| Academic (35%) | Độ sâu | 4 | Mỗi bài có cơ chế, điều kiện, timeline, trade-off; chưa có thực nghiệm về state sizing. |
| Academic (35%) | Lập luận cơ chế | 4 | Join cardinality, merge statistics và session bridge có ví dụ số; fault paths rõ. |
| Academic (35%) | Tính chặt chẽ kỹ thuật | 3 | AST và mô hình Python/SQLite đã chạy; không có engine thực để test SQL dialect, state eviction hay crash. |
| Academic (35%) | Tính thực tế production | 4 | Có SLA, retry, version, revision, routing migration; latency/throughput là giả định. |
| Academic (35%) | Trade-off | 4 | So sánh freshness, state, network, storage và ordering; không có số đo chi phí thực tế. |
| Academic (35%) | Khả năng chuyển giao | 4 | Mỗi pattern có ranh giới chọn thay thế và engine-specific distinction khi cần. |
| Academic (35%) | Bằng chứng | 4 | 23 URL mở được; ma trận nêu phạm vi; không có trace engine hoặc connector thực tế. |
| Editorial (30%) | Mạch văn | 4 | Một kịch bản xuyên suốt mỗi pattern; timeline và cơ chế nối với câu hỏi. |
| Editorial (30%) | Tiếng Việt | 4 | Giảm từ tiếng Anh không cần thiết, nhưng còn nhiều thuật ngữ chuyên ngành như frontier, revision, state. |
| Editorial (30%) | Bản tiếng Anh | 4 | Viết tự nhiên, thêm đoạn operational test riêng; chưa có native review. |
| Editorial (30%) | Định dạng và độ dài | 5 | 22/22 reading, marker và schema qua kiểm tra; năm 2026, không có token citation lạc trong reading. |
| Assessment (25%) | Tình huống và mức độ | 4 | 30 single trải đều J/M/S, 1 multi, 1 case 100 điểm, dùng lại kịch bản. |
| Assessment (25%) | Distractor và ràng buộc | 4 | Có near-miss rõ tại mỗi single; độ dài đáp án đúng không dài nhất duy nhất; vẫn cần thử ứng viên để phát hiện cue. |
| Assessment (25%) | Giải thích và hints | 4 | 32/32 explain và prompt đúng độ dài; đủ hint, từng why gắn ràng buộc. |
| Assessment (25%) | Độ phân biệt năng lực | 3 | Chưa pilot với ứng viên; câu về config và một số lựa chọn tương thích có thể đo nhớ thuật ngữ nhiều hơn thiết kế. |
| Learning (10%) | Mô hình trực quan | 4 | 10 figure specs có marker khớp, không vẽ thêm guarantee; chưa dựng component thật. |
| Learning (10%) | Chuyển giao và phản hồi | 4 | Có objectives, follow-up, changes_when, pitfalls; senior có spoken, chưa thử workflow người học. |

| Nhóm | Trung bình | Trọng số | Điểm đóng góp |
|---|---:|---:|---:|
| Academic (35%) | 3.875 | 35% | 1.3562 |
| Editorial (30%) | 4.250 | 30% | 1.2750 |
| Assessment (25%) | 3.750 | 25% | 0.9375 |
| Learning (10%) | 4.000 | 10% | 0.4000 |
| **Tổng** | | **100%** | **3.9688/5** |

Ngưỡng owner duyệt: ≥4.2; độ chính xác khái niệm = 5; không tiêu chí nào <3. Bản này không đạt hai điều kiện đầu (độ chính xác khái niệm 4/5). Cần xác nhận các tình huống streaming và delivery bằng test thực tế và review độc lập; không tăng điểm chỉ để đạt ngưỡng.

## 6. Câu hỏi mở cho owner và việc cần làm

- Xác nhận cách gộp Enrichment/Decoration (4 subgroup) so với năm mục của sách. Đặc biệt xác nhận Bin Pack Orderer trong Chalkline chỉ hứa điều phối theo key/confirmed success, không hứa FIFO vật lý của Kinesis PutRecords; có muốn minh họa API khác với hợp đồng rõ hơn không?
- Dynamic Joiner: chạy Spark 3.5.6 hai nguồn có tiến độ watermark khác nhau, kiểm tra state cleanup, inner/outer output và khởi động lại với checkpoint; không đổi multipleWatermarkPolicy trên checkpoint cũ. Stateful Sessionizer: test e1/e3/e2 với watermark 09:10, test late bridge sau cleanup và revision retire hai ID cũ. Kiểm tra trường hợp gap đúng 20 phút riêng trên Spark/Flink trước khi khẳng định hành vi biên engine; quy tắc incremental trong bài là hợp đồng ứng dụng, không đồng nhất hai engine.
- Chạy ba đoạn PySpark trên DataFrame có schema cụ thể, chạy SQL temporal join, JSONB wrapper, session grouping trên PostgreSQL 16; mô hình tham chiếu không thay thế engine. Test NULL, duplicate identity, overlap hiệu lực, timezone, salt phân bố và routing migration thực.
- Fault injection: Kinesis partial rejection/timeout, Kafka 3.9 producer retry và restart, Flink checkpoint trước/sau ghi sink, batch session commit/pending state. Kiểm tra logic consumer khi sequence bị gap, không chỉ số record đã ack.
- Merge/import riêng module vào repo thực; xác nhận không trùng ID với family cũ, hình trong readingFigures.tsx, vi/bilingual/opt helper contract, correct index list, multi partial scoring, và renderer case top-level options/correct rỗng. File mẫu reviews/fast-metadata-cleaner.md và mã repo thực chưa được cung cấp trong phiên này, nên rubric dựa trên spec 067, không tuyên bố khớp mẫu tuyệt đối.
- Pilot với ứng viên Junior/Middle/Senior. Yêu cầu owner review đặc biệt các distractor dễ loại ở câu về config, header compatibility và exact distinct. Không dùng trạng thái đã kiểm tra cấu trúc làm căn cứ publish.

**Kết luận:** self-review, chờ owner review. Nội dung A/B/C đủ phạm vi nhưng chưa được duyệt publish.

---

# Data Value — Figure Specifications

Spec 067 · 10 components · 2026-11-15 (illustrative scenarios). All labels inside the illustrations are English; surrounding text may be localized. Do not imply guarantees beyond the corresponding reading.

## `static-join-versions` — Static Joiner

**Type:** Before / after

**Layout and labels:** Two panels: `Key Only` and `Time Bound`. Both receive `Order o17` (p7, 09:00), `Version v1` (Basic, [00:00,10:00)), `Version v2` (Plus, [10:00,∞)). Left has two matched rows (Basic, Plus); right has `Basic` only. Add footer `1,240 vs 1,200` for the full batch.

**Purpose (VI):** Cho thấy join theo khóa không bảo vệ cardinality nếu có lịch sử, còn điều kiện hiệu lực chọn đúng phiên bản khi các khoảng không chồng nhau.

**Render contract:** `::fig static-join-versions`; same data and labels in both languages; preserve legibility at mobile widths.

## `dynamic-join-state` — Dynamic Joiner

**Type:** Timeline / flow

**Layout and labels:** Lanes `Order Stream`, `Payment Stream`, `Join State`, `Output`. Place o17 at event 09:00 and p17 at event 09:06 / arrival 09:14; show `Pending` at 09:02, then `Matched` at arrival. Highlight `Match Horizon` [09:00,09:10]; separate `Watermark Policy` 20 min.

**Purpose (VI):** Cho thấy thời gian sự kiện và thứ tự đến độc lập; state giữ bản ghi cho lần ghép sau, watermark không phải đồng hồ đếm ngược.

**Render contract:** `::fig dynamic-join-state`; same data and labels in both languages; preserve legibility at mobile widths.

## `wrapper-envelope` — Wrapper

**Type:** Before / after

**Layout and labels:** Left `Source Payload`: {event_id:e17,status:paid}. Right `Envelope`, with two nested boxes `Context` (source=checkout, received_at=09:01, schema_version=2) and `Payload` (same fields). Caption `Logical Value` only; do not imply byte fidelity.

**Purpose (VI):** Cho thấy sự phân tách thuộc tính của nguồn và ngữ cảnh pipeline; bảo toàn giá trị logic không đồng nghĩa bảo toàn byte.

**Render contract:** `::fig wrapper-envelope`; same data and labels in both languages; preserve legibility at mobile widths.

## `metadata-path` — Metadata Decorator

**Type:** Flow

**Layout and labels:** Start `Kafka Record`: `Key` e17, `Value` bytes, `Headers` source=checkout/schema_version=2. Branch `Full Adapter` → `Archive Record` retains context and value; `Value-only Export` → `JSON File` lacks context. Use a missing-header marker only on the second path.

**Purpose (VI):** Cho thấy metadata tồn tại ở Kafka nhưng có thể bị bỏ qua tại adapter, dù value không đổi.

**Render contract:** `::fig metadata-path`; same data and labels in both languages; preserve legibility at mobile widths.

## `distributed-partials` — Distributed Aggregator

**Type:** Flow

**Layout and labels:** Two boxes `Partition A` (100,1,000), `Partition B` (10,500), each → `Partial State` (count,sum) → `Shuffle by Store` → `Merge State` (110,1,500) → `Mean` 13.64. Side note `Wrong Mean` 30 from (10+50)/2.

**Purpose (VI):** Cho thấy thống kê trung gian cần lưu đủ thông tin để hợp nhất; không lấy trung bình không trọng số của các trung bình cục bộ.

**Render contract:** `::fig distributed-partials`; same data and labels in both languages; preserve legibility at mobile widths.

## `local-key-layout` — Local Aggregator

**Type:** Before / after

**Layout and labels:** Left `Stable Routing`: P0 s7=100, P1 s9=60, each points to one `Local Result`. Right `Changed Routing`: P0 s7=100 and P2 s7=20 point to two `Partial Results`, then `Merge by Store` → s7=120. Mark `Open Hour` 09:00–10:00.

**Purpose (VI):** Cho thấy tối ưu không shuffle phụ thuộc toàn bộ đóng góp của khóa nằm cùng đơn vị xử lý; thay đổi routing phá điều kiện đó.

**Render contract:** `::fig local-key-layout`; same data and labels in both languages; preserve legibility at mobile widths.

## `batch-session-carry` — Incremental Sessionizer

**Type:** Timeline

**Layout and labels:** Lanes `Batch 09`, `Batch 10`, `Pending State`, `Final Output`. Show u7 09:50 in first batch, 10:05 and 10:40 in second. Connect 09:50 to 10:05 across 10:00 boundary; label `15 min` and `35 min`; final two sessions once `Complete Before` reaches 11:00.

**Purpose (VI):** Cho thấy ranh giới giờ không phải ranh giới phiên, pending state giữ phần phiên đang mở.

**Render contract:** `::fig batch-session-carry`; same data and labels in both languages; preserve legibility at mobile widths.

## `stream-session-merge` — Stateful Sessionizer

**Type:** Timeline / state

**Layout and labels:** Time axis event time 09:00–09:52. Initial `Interval One` [09:00,09:20), `Interval Two` [09:32,09:52). Delayed `Bridge Event` e2=09:16, its interval [09:16,09:36), overlaps both. `Merged Session` [09:00,09:52), count=3, last event=09:32. Mark `Watermark` 09:10 at arrival. A separate arrow `Later Progress` beyond 09:52 indicates eligibility under policy, not wall-clock closure.

**Purpose (VI):** Cho thấy một sự kiện đến lệch thứ tự có thể nối hai phiên còn state, và watermark phải được xét độc lập với giờ nhận.

**Render contract:** `::fig stream-session-merge`; same data and labels in both languages; preserve legibility at mobile widths.

## `ordered-bins` — Bin Pack Orderer

**Type:** Timeline / flow

**Layout and labels:** Three columns `Round One` A1,B1,C1, `Round Two` A2,B2, `Round Three` A3. In first round A1/C1 `Accepted`, B1 `Rejected`; `Retry B1` → `Accepted` → `Round Gate` opens. Unknown timeout appears as alternate branch `Unknown Outcome` → `Hold Key`. No service-level FIFO badge.

**Purpose (VI):** Cho thấy mỗi lượt chứa tối đa một bản ghi theo khóa và xác nhận thành công trước lượt sau; không biến API bulk thành giao dịch.

**Render contract:** `::fig ordered-bins`; same data and labels in both languages; preserve legibility at mobile widths.

## `fifo-ack-gate` — FIFO Orderer

**Type:** Timeline

**Layout and labels:** Queue A1,A2,A3. `Send A1` → `Ack A1` → `Send A2` → `Retry A2` → `Ack A2` → `Send A3`. Second lane `Crash Boundary` after Ack A2 before `Save Progress`, then `Replay A2`. Label `One Key` and `Same Partition`.

**Purpose (VI):** Cho thấy chờ xác nhận giữ thứ tự trong phạm vi đã nêu nhưng crash giữa ack và lưu tiến độ vẫn có thể tạo replay.

**Render contract:** `::fig fifo-ack-gate`; same data and labels in both languages; preserve legibility at mobile widths.
