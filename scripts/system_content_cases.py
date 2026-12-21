"""Copied from specs/067-system-interview/incoming/cases/ for local review (2026-12-05)."""

"""System Design content (spec 067): the Cases area, five end-to-end design cases.

Written 2026-12-05 by Claude Opus 5.5 from official docs (dbt, Airflow, Kafka, Spark, Iceberg,
Delta Lake, Debezium, PostgreSQL, Flink, Snowflake) and the GDPR text. Each topic is one case and
links back to the areas and patterns that explain the parts. Running example: the same home-goods
shop as the Modeling and Platform areas. Numbers are illustrative.
"""

from system_content import S, bilingual, opt, vi

G = "area:cases"


def P(slug: str) -> str:
    return f"{G}/{slug}"


def src(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


DBT = "https://docs.getdbt.com"
AF = "https://airflow.apache.org/docs/apache-airflow/stable"
FL = "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs"
ICE = "https://iceberg.apache.org/docs/latest"
SRC_DBT_INCR = src("Incremental models (dbt Docs)", f"{DBT}/docs/build/incremental-models", "is_incremental(), unique_key.")
SRC_DBT_STRAT = src("Incremental strategy (dbt Docs)", f"{DBT}/docs/build/incremental-strategy", "merge, delete+insert, insert_overwrite, microbatch.")
SRC_DBT_FRESH = src("freshness (dbt Docs)", f"{DBT}/reference/resource-configs/freshness", "warn_after, error_after, loaded_at_field.")
SRC_DBT_TESTS = src("Data tests (dbt Docs)", f"{DBT}/docs/build/data-tests", "unique, not_null, accepted_values, relationships.")
SRC_AF_DAGRUN = src("Dag runs (Airflow)", f"{AF}/core-concepts/dag-run.html", "Data intervals, timetables, catchup.")
SRC_AF_BEST = src("Best practices (Airflow)", f"{AF}/best-practices.html", "Re-runs: UPSERT instead of INSERT, read and write one partition, no now() in tasks.")
SRC_KAFKA_INTRO = src("Introduction (Apache Kafka)", "https://kafka.apache.org/44/getting-started/introduction/", "Same key, same partition, read in write order.")
SRC_KAFKA_DESIGN = src("Design (Apache Kafka)", "https://kafka.apache.org/44/design/design/", "read_committed isolation, log compaction.")
SRC_SPARK_SS = src("Structured Streaming APIs (Apache Spark)", "https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html", "Watermarks, session windows, dropDuplicatesWithinWatermark.")
SRC_ICE_MAINT = src("Maintenance (Apache Iceberg)", f"{ICE}/maintenance/", "Expire snapshots, rewrite data files, delete orphan files.")
SRC_ICE_WRITES = src("Spark writes (Apache Iceberg)", f"{ICE}/spark-writes/", "MERGE INTO with conditional WHEN MATCHED clauses, DELETE FROM.")
SRC_DBZ_PG = src("Debezium connector for PostgreSQL", "https://debezium.io/documentation/reference/stable/connectors/postgresql.html", "Initial snapshot, change events, tombstones, behaviour on failure.")
SRC_PG_SLOTS = src("Logical decoding concepts (PostgreSQL)", "https://www.postgresql.org/docs/current/logicaldecoding-explanation.html", "Replication slots keep required WAL even with no connection.")
SRC_FL_TIME = src("Timely stream processing (Flink)", f"{FL}/concepts/time/", "Event time and watermarks.")
SRC_FL_WIN = src("Windows (Flink)", f"{FL}/dev/datastream/operators/windows/", "Tumbling windows, allowed lateness, side output for late data.")
SRC_FL_CKPT = src("Checkpointing (Flink)", f"{FL}/dev/datastream/fault-tolerance/checkpointing/", "Exactly-once or at-least-once checkpoints.")
SRC_FL_KAFKA = src("Kafka connector (Flink)", f"{FL}/connectors/datastream/kafka/", "KafkaSink EXACTLY_ONCE commits a transaction on checkpoint.")
SRC_GDPR17 = src("Art. 17 GDPR: Right to erasure", "https://gdpr-info.eu/art-17-gdpr/", "Erase without undue delay; exceptions such as legal obligations.")
SRC_GDPR12 = src("Art. 12 GDPR: Transparent information", "https://gdpr-info.eu/art-12-gdpr/", "Answer within one month, extendable by two months.")
SRC_GDPR4 = src("Art. 4 GDPR: Definitions", "https://gdpr-info.eu/art-4-gdpr/", "Pseudonymisation: extra information kept separately.")
SRC_DELTA_VACUUM = src("Table utility commands (Delta Lake)", "https://docs.delta.io/delta-utility/", "VACUUM keeps files for 7 days by default.")
SRC_SF_FAILSAFE = src("Understanding and viewing Fail-safe (Snowflake)", "https://docs.snowflake.com/en/user-guide/data-failsafe", "7 days after Time Travel ends; recovery only by Snowflake.")
SRC_SF_TT = src("Understanding & using Time Travel (Snowflake)", "https://docs.snowflake.com/en/user-guide/data-time-travel", "1 day by default, up to 90 on Enterprise.")


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Case tổng hợp"),
        "summary": bilingual(
            "Năm bài toán end-to-end, mỗi bài ghép kiến thức của nhiều mảng: từ database bán hàng tới dashboard, từ click trên web tới session, từ CDC tới lakehouse, từ stream tới cảnh báo, và xóa dữ liệu khách theo yêu cầu.",
            "Five end-to-end problems, each combining several areas: sales database to dashboard, web clicks to sessions, CDC to lakehouse, stream to alerts, and erasing a customer's data on request.",
        ),
        "reading": bilingual(
            """
## Vì sao có mảng này

Vòng phỏng vấn system design cho Data Engineer hiếm khi hỏi "incremental model là gì". Người phỏng vấn thường nói: "Cửa hàng muốn dashboard doanh thu cập nhật mỗi giờ. Bạn thiết kế đi." Rồi họ đổi ràng buộc: đơn bị sửa sau 3 ngày, database nguồn không chịu thêm tải, một job chạy hai lần. Câu trả lời tốt đi qua từng quyết định, nói vì sao chọn, và nói cái giá phải trả.

Các mảng trước dạy từng mảnh: Modeling dạy grain, Batch dạy partition, Platform dạy CI. Mảng này ghép chúng lại. Mỗi chủ đề là một case. Bài đọc đi qua thiết kế, còn câu hỏi bắt bạn ra quyết định từng bước, có chấm điểm.

## Năm case

1. **Pipeline đơn hàng**: từ PostgreSQL bán hàng tới dashboard doanh thu theo giờ, khi đơn còn bị sửa sau khi tạo.
2. **Clickstream**: sự kiện web qua Kafka, xử lý event đến trễ và bị trùng, cắt session, ghi xuống lake mà không đẻ ra hàng triệu file nhỏ.
3. **CDC lên lakehouse**: đưa mọi INSERT, UPDATE, DELETE của PostgreSQL vào bảng Iceberg, kể cả lúc connector dừng.
4. **Cảnh báo tồn kho bằng streaming**: đếm đơn theo cửa sổ thời gian, cảnh báo khi sắp hết hàng, không cảnh báo trùng khi job khởi động lại.
5. **Xóa dữ liệu khách theo yêu cầu**: tìm và xóa dữ liệu một người ở mọi nơi, kể cả bản lịch sử và backup.

## Nên làm theo thứ tự nào

Bắt đầu với pipeline đơn hàng: chỉ cần batch và dbt. Clickstream và CDC thêm Kafka và dữ liệu đến không theo thứ tự. Cảnh báo tồn kho cần event time và checkpoint, khó nhất về streaming. Xóa dữ liệu khách đi cuối, vì nó cắt ngang mọi hệ thống ở bốn case trước.

Khi làm case, hãy đọc kỹ phần yêu cầu và nói mỗi quyết định phục vụ yêu cầu nào. Nói thêm bạn sẽ theo dõi gì khi chạy production. Distractor thường là một thiết kế hợp lý, chỉ sai đúng một ràng buộc trong đó. Mọi con số là minh họa.

Liên quan: mỗi case dẫn sang mảng và pattern giải thích chi tiết từng mảnh.
""",
            """
## Why this area exists

A system design round for data engineers rarely asks "what is an incremental model". The interviewer says: "The shop wants an hourly revenue dashboard. Design it." Then they change the constraints: orders get edited 3 days later, the source database cannot take more load, a job runs twice. A good answer walks through each decision, says why, and names the price.

Earlier areas teach the pieces: Modeling teaches grain, Batch teaches partitions, Platform teaches CI. This area puts them together. Each topic is one case. The reading walks through a design; the question makes you decide step by step, with a score.

## The five cases

1. **Order pipeline**: from the sales PostgreSQL to an hourly revenue dashboard, while orders keep changing after creation.
2. **Clickstream**: web events through Kafka, handling late and duplicate events, cutting sessions, writing to the lake without millions of small files.
3. **CDC to a lakehouse**: every PostgreSQL INSERT, UPDATE and DELETE into an Iceberg table, including when the connector stops.
4. **Streaming stock alerts**: count orders per time window, alert when stock runs low, no duplicate alerts after a restart.
5. **Erasing a customer's data on request**: find and delete one person's data everywhere, including history and backups.

## Suggested order

Start with the order pipeline: it needs only batch and dbt. Clickstream and CDC add Kafka and out-of-order data. Stock alerts need event time and checkpoints, the hardest streaming case. Erasure comes last because it cuts across every system in the first four.

When you work a case, read the requirements closely and say which one each decision serves. Name what you would watch in production too. Distractors are usually a sensible design that breaks exactly one of them. All numbers are illustrative.

Related: each case links to the areas and patterns that explain its pieces.
""",
        ),
        "subgroups": [
            {"label": bilingual("Batch", "Batch"), "items": ["order-pipeline"]},
            {"label": bilingual("Streaming và CDC", "Streaming and CDC"), "items": ["clickstream", "cdc-lakehouse", "stock-alerts"]},
            {"label": bilingual("Cắt ngang hệ thống", "Cross-cutting"), "items": ["erasure-request"]},
        ],
        "sources": [SRC_DBT_INCR, SRC_KAFKA_INTRO, SRC_DBZ_PG, SRC_FL_TIME, SRC_GDPR17],
    },
    {
        "id": P("order-pipeline"),
        "kind": "pattern",
        "group": G,
        "title": vi("Pipeline đơn hàng tới dashboard theo giờ"),
        "summary": bilingual(
            "Lấy đơn hàng thay đổi từ PostgreSQL mỗi giờ, merge vào bảng fact theo khóa, chặn số sai trước khi lên dashboard, và chạy lại không sinh trùng.",
            "Pull changed orders from PostgreSQL every hour, merge them into a fact table by key, stop bad numbers before the dashboard, and re-run without duplicates.",
        ),
        "reading": bilingual(
            """
## Bài toán

Cửa hàng có database bán hàng PostgreSQL với bảng `orders` khoảng 20 triệu dòng, mỗi ngày thêm 60.000 đơn. Ban giám đốc muốn dashboard doanh thu cập nhật mỗi giờ, trễ tối đa 90 phút. Ràng buộc:

- Đơn bị sửa sau khi tạo: đổi trạng thái sang `returned` tới 30 ngày sau. Mỗi lần sửa, cột `updated_at` được cập nhật.
- Database nguồn đang phục vụ website, team ứng dụng không cho quét cả bảng mỗi giờ.
- Kế toán đối chiếu doanh thu cuối ngày. Số trên dashboard không được trùng hay thiếu.

## Thiết kế

**Lấy dữ liệu.** Mỗi giờ lấy các dòng có `updated_at` trong cửa sổ của lần chạy, cộng thêm một khoảng đệm nhỏ cho giao dịch commit trễ. Cần index trên `updated_at` để không quét cả bảng. Lấy theo `updated_at` không thấy được dòng bị xóa cứng, nên phải hỏi team ứng dụng. Ở đây đơn chỉ đổi trạng thái, không bị xóa.

**Lịch chạy.** Tài liệu Airflow 3 lưu ý: một cron string như `@daily` mặc định dùng CronTriggerTimetable, nên `data_interval_start` bằng `data_interval_end`. Muốn mỗi lần chạy phủ đúng một khoảng liền nhau thì dùng CronDataIntervalTimetable. Task đọc đúng cửa sổ của nó, không dùng `now()`. Chạy lại giờ 14 thì lấy lại đúng dữ liệu giờ 14.

**Ghi vào kho.** Model dbt `fct_orders` là incremental với `unique_key = 'order_id'` và chiến lược `merge`. Đơn đã có thì được cập nhật, đơn mới thì được thêm. Tài liệu Airflow cũng nói thẳng: INSERT khi chạy lại sẽ gây trùng, hãy dùng UPSERT. Merge theo khóa chính là UPSERT.

::fig cs-order-pipeline

**Chặn số sai.** Trước khi dashboard đọc, chạy test `unique` và `not_null` trên `order_id`, `accepted_values` trên `status`, `relationships` tới `dim_customer`. Test hỏng thì không publish bản mới, dashboard giữ số của giờ trước. Đây là pattern Audit-Write-Audit-Publish. Thêm source freshness với `warn_after` 2 giờ và `error_after` 3 giờ trên `loaded_at_field`, để biết khi nguồn ngừng đổ dữ liệu.

## Sai ở đâu

| Lựa chọn sai | Người dùng thấy gì |
|---|---|
| `INSERT` thay cho merge, rồi job giờ 14 chạy lại | Doanh thu giờ 14 gấp đôi |
| Chỉ lấy đơn mới tạo (`created_at`) | Đơn trả hàng vẫn tính là doanh thu |
| Dùng `now()` để tính cửa sổ | Chạy lại hôm sau lấy nhầm dữ liệu |
| Publish trước, test sau | Dashboard hiện số sai trong một giờ |

## Trade-off

Merge theo khóa tốn hơn append, vì kho phải tìm dòng khớp. Tài liệu dbt có `incremental_predicates` để giới hạn phần bảng đích bị quét. Đơn đổi tới 30 ngày sau nên không thể chỉ quét vài ngày gần nhất theo ngày tạo đơn. Nếu nguồn có xóa cứng, hoặc cần mọi lần đổi trạng thái, hãy chuyển sang CDC (case thứ ba).

## Phỏng vấn hay hỏi gì

- *"Job chạy hai lần thì sao?"* Merge theo `order_id`, đọc đúng cửa sổ của lần chạy, nên chạy lại cho cùng kết quả.
- *"Đơn đổi trạng thái sau 3 tuần thì sao?"* Lấy theo `updated_at`, không theo `created_at`, rồi merge cập nhật dòng cũ.
- *"Làm sao số sai không lên dashboard?"* Test chặn trước khi publish, cộng freshness để báo khi nguồn dừng.
""",
            """
## The problem

The shop's sales database is PostgreSQL, with an `orders` table of about 20 million rows growing by 60,000 a day. Management wants a revenue dashboard refreshed every hour, at most 90 minutes behind. Constraints:

- Orders change after creation: status can become `returned` up to 30 days later. Every change updates `updated_at`.
- The source database serves the website; the app team will not allow a full table scan every hour.
- Accounting reconciles revenue daily. The dashboard must not double count or miss orders.

## The design

**Extract.** Each hour, pull rows whose `updated_at` falls in the run's window, plus a small overlap for transactions that commit late. An index on `updated_at` avoids scanning the table. Pulling by `updated_at` cannot see hard-deleted rows, so ask the app team; here orders only change status, they are never deleted.

**Schedule.** The Airflow 3 docs warn that a cron string such as `@daily` uses CronTriggerTimetable by default, so `data_interval_start` equals `data_interval_end`. For runs that each cover one contiguous window, use CronDataIntervalTimetable. Tasks read their own window and never call `now()`. Re-running hour 14 pulls hour 14's data again.

**Load.** The dbt model `fct_orders` is incremental with `unique_key = 'order_id'` and the `merge` strategy: existing orders are updated, new ones inserted. The Airflow docs say it plainly: an INSERT during a re-run causes duplicates; use UPSERT. A merge on the primary key is an UPSERT.

::fig cs-order-pipeline

**Stop bad numbers.** Before the dashboard reads, run `unique` and `not_null` on `order_id`, `accepted_values` on `status`, and `relationships` to `dim_customer`. If a test fails, the new version is not published and the dashboard keeps the previous hour. This is the Audit-Write-Audit-Publish pattern. Add source freshness with `warn_after` 2 hours and `error_after` 3 hours on a `loaded_at_field`, so you know when the source stops sending data.

## What goes wrong

| Wrong choice | What users see |
|---|---|
| `INSERT` instead of merge, then hour 14 re-runs | Hour 14 revenue doubled |
| Pull only new orders (`created_at`) | Returned orders still count as revenue |
| Compute the window with `now()` | A re-run the next day pulls the wrong data |
| Publish first, test later | The dashboard shows wrong numbers for an hour |

## Trade-offs

A merge on a key costs more than an append, because the warehouse must find matching rows. dbt's `incremental_predicates` can limit how much of the target is scanned, but orders change up to 30 days later, so you cannot scan only the last few days by order date. If the source hard-deletes rows, or you need every status change, move to CDC (the third case).

## What interviews ask

- *"What if the job runs twice?"* Merge on `order_id` and read the run's own window, so a re-run gives the same result.
- *"What if an order changes status 3 weeks later?"* Pull by `updated_at`, not `created_at`, and the merge updates the old row.
- *"How do you keep wrong numbers off the dashboard?"* Tests gate the publish, and freshness alerts when the source stops.
""",
        ),
        "sources": [SRC_DBT_INCR, SRC_DBT_STRAT, SRC_DBT_TESTS, SRC_DBT_FRESH, SRC_AF_DAGRUN, SRC_AF_BEST],
    },
    {
        "id": P("clickstream"),
        "kind": "pattern",
        "group": G,
        "title": vi("Clickstream gần real-time"),
        "summary": bilingual(
            "Sự kiện web qua Kafka theo key, bỏ trùng và chờ event trễ có giới hạn bằng watermark, cắt session theo khoảng lặng, và gộp file nhỏ trên lake.",
            "Web events through Kafka by key, deduplicate and wait for late events up to a watermark, cut sessions by inactivity gaps, and compact small files on the lake.",
        ),
        "reading": bilingual(
            """
## Bài toán

Website và app của cửa hàng gửi khoảng 3.000 sự kiện mỗi giây lúc cao điểm: xem trang, thêm vào giỏ, thanh toán. Team marketing muốn bảng `sessions` cập nhật trong 15 phút để theo dõi chiến dịch. Ràng buộc:

- App trên điện thoại gửi lại sự kiện khi mất mạng, nên có event trùng, và có event đến trễ vài giờ.
- Mỗi sự kiện có `event_id` duy nhất do client sinh, và `event_time` lúc người dùng bấm.
- Dữ liệu nằm trên object storage dạng Iceberg để Spark và Trino cùng đọc.

## Thiết kế

**Thu thập.** Một collector nhận HTTP rồi ghi vào topic Kafka `web_events` với key là `user_id`. Tài liệu Kafka: event cùng key vào cùng partition, và consumer đọc một partition đúng thứ tự ghi. Nhờ vậy sự kiện của một người nằm cùng chỗ, thuận cho cắt session.

**Xử lý.** Một job Spark Structured Streaming đọc topic:

- Tính theo `event_time`, không theo giờ nhận. Event ghi trong giờ 9 nhưng đến lúc 11 vẫn thuộc giờ 9.
- `withWatermark("event_time", "2 hours")`: chờ event trễ tối đa 2 giờ, sau đó bỏ state cũ để bộ nhớ không tăng mãi.
- Bỏ trùng theo `event_id` trong watermark. Spark có `dropDuplicatesWithinWatermark` cho trường hợp này.
- Cắt session bằng `session_window` với khoảng lặng 30 phút. Session mở ra khi có event, kéo dài khi có event mới trong khoảng lặng, và đóng khi không có event nào trong 30 phút.

::fig cs-clickstream

**Ghi xuống lake.** Mỗi micro-batch vài phút ghi ra file mới. Sau một ngày có hàng nghìn file nhỏ mỗi partition, và query của Trino chậm vì phải mở từng file. Chạy `rewriteDataFiles` của Iceberg mỗi đêm để gộp file nhỏ thành file lớn hơn, rồi expire snapshot cũ. Đây là pattern Compactor.

**Event trễ hơn watermark.** Event đến sau 2 giờ bị job streaming bỏ qua. Ghi chúng ra một bảng riêng, và job batch hằng đêm tính lại session của ngày hôm trước từ dữ liệu thô. Marketing biết số trong ngày là tạm, số sáng hôm sau là chốt.

## Sai ở đâu

| Lựa chọn sai | Người dùng thấy gì |
|---|---|
| Tính theo giờ nhận | Event offline dồn vào giờ sau, biểu đồ có đỉnh giả |
| Không bỏ trùng | Lượt thêm giỏ hàng cao hơn thật |
| Không có watermark | Bộ nhớ job tăng mãi tới khi chết |
| Không gộp file | Query một ngày từ vài giây thành vài phút |

## Trade-off

Watermark dài thì bắt được nhiều event trễ hơn, nhưng state lớn hơn và kết quả chốt muộn hơn. Watermark ngắn thì ngược lại. Bỏ trùng chỉ trong watermark nên event trùng đến sau watermark vẫn lọt, cần job batch dọn lại. Nếu marketing chỉ cần số hôm qua, một job batch hằng đêm đơn giản và rẻ hơn nhiều (xem case batch trong mảng Batch).

## Phỏng vấn hay hỏi gì

- *"Event đến trễ 3 giờ thì sao?"* Watermark quyết định chờ bao lâu. Quá thì vào bảng riêng, batch tính lại.
- *"Làm sao bỏ trùng?"* Theo `event_id` do client sinh, trong khoảng watermark.
- *"Vì sao query trên lake chậm dần?"* File nhỏ. Gộp định kỳ và expire snapshot.
""",
            """
## The problem

The shop's website and app send about 3,000 events per second at peak: page views, add to cart, checkout. Marketing wants a `sessions` table refreshed within 15 minutes to watch campaigns. Constraints:

- The mobile app resends events after losing connection, so there are duplicates, and some events arrive hours late.
- Each event has a unique client-generated `event_id` and an `event_time` from when the user tapped.
- Data lives on object storage as Iceberg so Spark and Trino can both read it.

## The design

**Collect.** A collector takes HTTP and writes to the Kafka topic `web_events` keyed by `user_id`. The Kafka docs: events with the same key go to the same partition, and a consumer reads a partition in the order it was written. One person's events sit together, which helps sessionization.

**Process.** A Spark Structured Streaming job reads the topic:

- It works on `event_time`, not arrival time. An event recorded at 9 that arrives at 11 still belongs to 9.
- `withWatermark("event_time", "2 hours")` waits up to 2 hours for late events, then drops old state so memory does not grow forever.
- It deduplicates on `event_id` within the watermark; Spark has `dropDuplicatesWithinWatermark` for this.
- It cuts sessions with `session_window` and a 30-minute gap. A session starts with an event, grows while new events arrive within the gap, and closes after 30 minutes without one.

::fig cs-clickstream

**Write to the lake.** Every micro-batch of a few minutes writes new files. After a day each partition holds thousands of small files, and Trino queries slow down opening them. Run Iceberg's `rewriteDataFiles` nightly to merge small files into larger ones, then expire old snapshots. This is the Compactor pattern.

**Events later than the watermark.** The streaming job drops events that arrive after 2 hours. Write them to a separate table, and a nightly batch job recomputes the previous day's sessions from raw data. Marketing knows same-day numbers are provisional and next-morning numbers are final.

## What goes wrong

| Wrong choice | What users see |
|---|---|
| Using arrival time | Offline events pile into the next hour, a fake spike |
| No deduplication | Add-to-cart counts higher than reality |
| No watermark | Job memory grows until it dies |
| No compaction | A one-day query goes from seconds to minutes |

## Trade-offs

A longer watermark catches more late events but keeps more state and finalizes later; a shorter one does the opposite. Deduplication only works within the watermark, so duplicates arriving after it slip through and the batch job must clean up. If marketing only needs yesterday's numbers, a nightly batch job is much simpler and cheaper (see the batch case in the Batch area).

## What interviews ask

- *"An event arrives 3 hours late?"* The watermark decides how long to wait; beyond it, a side table and a batch recompute.
- *"How do you deduplicate?"* On the client-generated `event_id`, within the watermark.
- *"Why do lake queries get slower?"* Small files. Compact regularly and expire snapshots.
""",
        ),
        "sources": [SRC_KAFKA_INTRO, SRC_SPARK_SS, SRC_ICE_MAINT],
    },
    {
        "id": P("cdc-lakehouse"),
        "kind": "pattern",
        "group": G,
        "title": vi("CDC từ PostgreSQL lên lakehouse"),
        "summary": bilingual(
            "Debezium đọc WAL của PostgreSQL, Kafka giữ thứ tự theo primary key, và MERGE vào Iceberg áp dụng cả DELETE; theo dõi replication slot để WAL không làm đầy ổ đĩa.",
            "Debezium reads the PostgreSQL WAL, Kafka keeps order by primary key, and a MERGE into Iceberg applies deletes too; watch the replication slot so WAL does not fill the disk.",
        ),
        "reading": bilingual(
            """
## Bài toán

Case đơn hàng lấy dữ liệu theo `updated_at` mỗi giờ. Giờ yêu cầu đổi: team chống gian lận cần bảng `customers` và `orders` trên lakehouse trễ dưới 5 phút, và **thấy cả dòng bị xóa**. Ràng buộc:

- Database PostgreSQL 400 GB, không được khóa bảng lâu.
- Team ứng dụng thỉnh thoảng xóa cứng khách hàng giả.
- Lakehouse dùng Iceberg, Spark ghi.

## Thiết kế

**Đọc log, không query bảng.** Debezium đọc WAL của PostgreSQL qua một replication slot. Lần đầu kết nối, connector chụp một snapshot nhất quán của các bảng, rồi stream mọi thay đổi đã commit. Mặc định mỗi bảng một topic Kafka. Mỗi event có thao tác (`c`, `u`, `d`, và `r` cho dòng đọc trong snapshot), dữ liệu trước và sau khi đổi.

**Giữ thứ tự theo khóa.** Key của event là primary key của dòng. Kafka đưa cùng key vào cùng partition và giữ thứ tự trong partition, nên các thay đổi của một khách hàng đến đúng thứ tự. Tài liệu Debezium có một chỗ cần nhớ: đổi primary key thì connector gửi một event delete cho key cũ và một event create cho key mới.

**Áp dụng vào Iceberg.** Mỗi vài phút, job Spark lấy các event mới, giữ event cuối cùng của mỗi key trong batch, rồi chạy:

```sql
MERGE INTO lake.customers t
USING latest_changes s ON t.id = s.id
WHEN MATCHED AND s.op = 'd' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED AND s.op != 'd' THEN INSERT *
```

Iceberg hỗ trợ nhiều mệnh đề `WHEN MATCHED` có điều kiện, nên DELETE được áp dụng như một thao tác bình thường.

::fig cs-cdc-lakehouse

**Chịu được event trùng.** Tài liệu Debezium nói rõ: khi Kafka Connect chết đột ngột, task mới chạy lại từ offset đã lưu gần nhất, nên có thể gửi lại một số event. Consumer phải chịu được trùng. MERGE theo key có tính idempotent: áp dụng cùng thay đổi hai lần cho cùng kết quả.

**Theo dõi replication slot.** Khi connector dừng, PostgreSQL vẫn giữ WAL cho slot, để connector chạy lại thì đọc tiếp. Tài liệu PostgreSQL cảnh báo: slot giữ WAL cần thiết kể cả khi không có kết nối, và tốn chỗ. Connector dừng cả cuối tuần là WAL tăng liên tục. Cần cảnh báo độ trễ của slot, và drop slot khi không dùng nữa.

## Sai ở đâu

| Lựa chọn sai | Người dùng thấy gì |
|---|---|
| Append mọi event vào bảng | Một khách có 40 dòng, khách bị xóa vẫn còn |
| Bỏ qua event `d` | Khách giả đã xóa vẫn trong báo cáo gian lận |
| Không gom event cuối mỗi key trong batch | MERGE lỗi vì nhiều dòng nguồn khớp một dòng đích |
| Không theo dõi slot | Ổ đĩa database đầy, website ngừng ghi |

## Trade-off

CDC trễ thấp và thấy DELETE, nhưng thêm Kafka, Kafka Connect và một slot phải trông. MERGE mỗi vài phút đẻ nhiều snapshot và file nhỏ, nên cần gộp file và expire snapshot như case clickstream. Nếu trễ một giờ là đủ và không có xóa cứng, cách lấy theo `updated_at` ở case đơn hàng rẻ hơn nhiều.

## Phỏng vấn hay hỏi gì

- *"Sao không query `updated_at` mỗi 5 phút?"* Không thấy xóa cứng, và tạo tải lặp lại lên database.
- *"Connector chết thì có mất dữ liệu không?"* Không mất, vì slot giữ WAL, nhưng có thể trùng. MERGE theo key chịu được trùng.
- *"Rủi ro vận hành lớn nhất?"* Slot giữ WAL làm đầy ổ đĩa khi connector dừng lâu.
""",
            """
## The problem

The order case pulls by `updated_at` every hour. Now the requirement changes: the fraud team needs `customers` and `orders` on the lakehouse less than 5 minutes behind, **including deleted rows**. Constraints:

- The PostgreSQL database is 400 GB; tables must not be locked for long.
- The app team sometimes hard-deletes fake customers.
- The lakehouse uses Iceberg, written by Spark.

## The design

**Read the log, not the tables.** Debezium reads the PostgreSQL WAL through a replication slot. On first connect it takes a consistent snapshot of the tables, then streams every committed change. By default each table gets its own Kafka topic. Each event carries an operation (`c`, `u`, `d`, and `r` for rows read during the snapshot) and the row before and after.

**Keep order by key.** The event key is the row's primary key. Kafka sends the same key to the same partition and keeps order within it, so one customer's changes arrive in order. One detail from the Debezium docs: when a primary key changes, the connector sends a delete for the old key and a create for the new one.

**Apply to Iceberg.** Every few minutes a Spark job takes new events, keeps the last event per key in the batch, and runs:

```sql
MERGE INTO lake.customers t
USING latest_changes s ON t.id = s.id
WHEN MATCHED AND s.op = 'd' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED AND s.op != 'd' THEN INSERT *
```

Iceberg supports several conditional `WHEN MATCHED` clauses, so deletes are applied like any other change.

::fig cs-cdc-lakehouse

**Tolerate duplicates.** The Debezium docs are explicit: when Kafka Connect crashes, replacement tasks resume from the last recorded offset and may resend some events, so consumers must expect duplicates. A merge by key is idempotent: applying the same change twice gives the same result.

**Watch the replication slot.** While the connector is stopped, PostgreSQL keeps WAL for the slot so the connector can resume. The PostgreSQL docs warn that a slot keeps the WAL it needs even with no connection, and that this uses storage. A connector down all weekend means WAL keeps growing. Alert on slot lag, and drop slots you no longer use.

## What goes wrong

| Wrong choice | What users see |
|---|---|
| Append every event | One customer has 40 rows; deleted customers remain |
| Ignore `d` events | Deleted fake customers stay in fraud reports |
| Don't keep the last event per key in a batch | MERGE fails: several source rows match one target row |
| No slot monitoring | The database disk fills and the website stops writing |

## Trade-offs

CDC is low-latency and sees deletes, but adds Kafka, Kafka Connect and a slot to watch. Merging every few minutes creates many snapshots and small files, so compaction and snapshot expiry are needed, as in the clickstream case. If an hour of delay is fine and nothing is hard-deleted, the `updated_at` pull from the order case is much cheaper.

## What interviews ask

- *"Why not query `updated_at` every 5 minutes?"* It misses hard deletes and adds repeated load to the database.
- *"Does a connector crash lose data?"* No, the slot keeps the WAL, but there may be duplicates; a merge by key tolerates them.
- *"Biggest operational risk?"* A slot holding WAL fills the disk while the connector is down for long.
""",
        ),
        "sources": [SRC_DBZ_PG, SRC_PG_SLOTS, SRC_KAFKA_INTRO, SRC_ICE_WRITES, SRC_ICE_MAINT],
    },
    {
        "id": P("stock-alerts"),
        "kind": "pattern",
        "group": G,
        "title": vi("Cảnh báo tồn kho bằng streaming"),
        "summary": bilingual(
            "Đếm đơn theo cửa sổ event time trong Flink, xử lý event trễ bằng watermark và allowed lateness, và dùng checkpoint cùng Kafka transaction để không gửi cảnh báo trùng khi khởi động lại.",
            "Count orders in event-time windows in Flink, handle late events with watermarks and allowed lateness, and use checkpoints plus Kafka transactions so restarts don't send duplicate alerts.",
        ),
        "reading": bilingual(
            """
## Bài toán

Trong đợt giảm giá, một món hàng có thể bán hết trong 20 phút. Team vận hành kho muốn nhận cảnh báo khi một mã hàng bán quá 200 cái trong 5 phút, để kịp bổ sung hàng hay tạm ẩn món đó. Ràng buộc:

- Cảnh báo trễ tối đa 1 phút.
- Event đơn hàng đến từ nhiều server, không đúng thứ tự; vài event trễ tới 30 giây.
- Cảnh báo đi vào topic Kafka `stock_alerts`, một dịch vụ khác đọc rồi gửi tin nhắn. Gửi trùng thì người trực bị gọi hai lần.

## Thiết kế

**Event time và watermark.** Tài liệu Flink: event time là lúc sự kiện xảy ra trên thiết bị sinh ra nó, và thời gian trong job tiến theo dữ liệu, không theo đồng hồ máy. Watermark báo cho Flink "thời gian đã tới đâu". Đặt watermark chậm 30 giây so với event lớn nhất đã thấy, vì đó là độ trễ đã quan sát được.

**Cửa sổ.** Gom theo `sku_id`, dùng tumbling window 5 phút: cửa sổ cố định, không chồng lên nhau. Khi watermark qua cuối cửa sổ, Flink tính tổng và phát cảnh báo nếu vượt 200.

```java
orders
  .keyBy(o -> o.skuId)
  .window(TumblingEventTimeWindows.of(Duration.ofMinutes(5)))
  .allowedLateness(Duration.ofMinutes(1))
  .sideOutputLateData(lateTag)
  .aggregate(new CountUnits());
```

**Event trễ.** Allowed lateness giữ cửa sổ thêm 1 phút sau watermark. Event trễ trong khoảng đó làm cửa sổ được tính lại. Event trễ hơn thì vào side output, để đếm và điều tra. Lưu ý: tính lại có thể phát thêm một kết quả cho cùng cửa sổ, nên dịch vụ gửi tin nhắn phải bỏ trùng theo `(sku_id, window_end)`.

::fig cs-stock-alerts

**Khởi động lại không gửi trùng.** Bật checkpoint ở chế độ exactly-once. KafkaSink chạy với `DeliveryGuarantee.EXACTLY_ONCE`: theo tài liệu Flink, sink ghi mọi message trong một Kafka transaction và commit khi checkpoint xong. Consumer phải đọc với `isolation.level=read_committed`, để chỉ thấy message của transaction đã commit. Mỗi job cần `transactionalIdPrefix` riêng. `transaction.timeout.ms` phải lớn hơn thời gian checkpoint dài nhất cộng thời gian khởi động lại, nếu không Kafka có thể hủy transaction chưa commit và mất dữ liệu.

**Cái giá về độ trễ.** Message chỉ hiện ra khi checkpoint commit. Checkpoint mỗi 5 phút thì cảnh báo trễ tới 5 phút, vi phạm yêu cầu 1 phút. Đặt checkpoint khoảng 20–30 giây.

## Sai ở đâu

| Lựa chọn sai | Người dùng thấy gì |
|---|---|
| Dùng processing time | Đơn đến trễ bị tính sang cửa sổ sau, cảnh báo sai |
| Watermark 0 giây | Nhiều event bị coi là trễ, đếm thiếu |
| At-least-once sink, consumer không bỏ trùng | Người trực bị gọi hai lần sau mỗi lần job khởi động lại |
| EXACTLY_ONCE nhưng consumer đọc `read_uncommitted` | Vẫn thấy message của transaction bị hủy |
| Checkpoint mỗi 5 phút | Cảnh báo trễ 5 phút |

## Trade-off

Exactly-once đổi lấy độ trễ: kết quả chỉ hiện ra theo nhịp checkpoint. Checkpoint dày thì tốn tài nguyên hơn. Nhiều team chọn at-least-once kèm bỏ trùng ở phía nhận theo một khóa như `(sku_id, window_end)`. Cách này đơn giản hơn và trễ thấp hơn, chỉ cần phía nhận làm đúng.

## Phỏng vấn hay hỏi gì

- *"Vì sao dùng event time?"* Đơn đến không theo thứ tự. Đếm theo giờ đến thì đặt đơn vào sai cửa sổ.
- *"Job khởi động lại có gửi cảnh báo trùng không?"* Không, nếu checkpoint exactly-once, Kafka transaction và consumer read_committed. Hoặc dùng at-least-once và bỏ trùng theo khóa ở phía nhận.
- *"Exactly-once tốn gì?"* Độ trễ theo nhịp checkpoint, và phải chỉnh timeout của transaction.
""",
            """
## The problem

During a sale an item can sell out in 20 minutes. The warehouse team wants an alert when a SKU sells more than 200 units in 5 minutes, so they can restock or hide it. Constraints:

- Alerts at most 1 minute late.
- Order events come from many servers, out of order; some arrive up to 30 seconds late.
- Alerts go to the Kafka topic `stock_alerts`; another service reads it and sends messages. A duplicate pages the on-call person twice.

## The design

**Event time and watermarks.** The Flink docs: event time is when the event happened on the device that produced it, and time in the job advances with the data, not with wall clocks. A watermark tells Flink how far time has progressed. Set it 30 seconds behind the largest event time seen, because that is the observed lateness.

**Windows.** Key by `sku_id` and use a 5-minute tumbling window: fixed, non-overlapping. When the watermark passes the window end, Flink sums it and emits an alert if it exceeds 200.

```java
orders
  .keyBy(o -> o.skuId)
  .window(TumblingEventTimeWindows.of(Duration.ofMinutes(5)))
  .allowedLateness(Duration.ofMinutes(1))
  .sideOutputLateData(lateTag)
  .aggregate(new CountUnits());
```

**Late events.** Allowed lateness keeps the window for 1 more minute after the watermark; late events in that time make the window fire again. Anything later goes to a side output to count and investigate. Note that refiring can emit another result for the same window, so the messaging service must deduplicate on `(sku_id, window_end)`.

::fig cs-stock-alerts

**Restarts without duplicates.** Enable exactly-once checkpoints and run KafkaSink with `DeliveryGuarantee.EXACTLY_ONCE`: per the Flink docs, the sink writes all messages in a Kafka transaction committed when a checkpoint completes. Consumers must read with `isolation.level=read_committed` to see only committed transactions. Each job needs its own `transactionalIdPrefix`. `transaction.timeout.ms` must exceed the longest checkpoint plus restart time, or Kafka may abort an uncommitted transaction and data is lost.

**The latency cost.** Messages appear only when a checkpoint commits. Checkpoints every 5 minutes mean alerts up to 5 minutes late, breaking the 1-minute requirement. Checkpoint every 20 to 30 seconds.

## What goes wrong

| Wrong choice | What users see |
|---|---|
| Processing time | Late orders land in the next window; wrong alerts |
| 0-second watermark | Many events treated as late; undercounting |
| At-least-once sink, no dedup at the consumer | On-call paged twice after every restart |
| EXACTLY_ONCE but consumer reads `read_uncommitted` | Messages from aborted transactions still visible |
| Checkpoints every 5 minutes | Alerts 5 minutes late |

## Trade-offs

Exactly-once trades latency: results appear at checkpoint pace, and frequent checkpoints cost resources. Many teams choose at-least-once plus deduplication at the receiver on a key such as `(sku_id, window_end)`: simpler and lower latency, as long as the receiver does it right.

## What interviews ask

- *"Why event time?"* Orders arrive out of order; counting by arrival puts them in the wrong window.
- *"Will a restart send duplicate alerts?"* Not with exactly-once checkpoints, Kafka transactions and read_committed consumers; or use at-least-once with key-based dedup at the receiver.
- *"What does exactly-once cost?"* Latency tied to checkpoints, and transaction timeouts to tune.
""",
        ),
        "sources": [SRC_FL_TIME, SRC_FL_WIN, SRC_FL_CKPT, SRC_FL_KAFKA, SRC_KAFKA_DESIGN],
    },
    {
        "id": P("erasure-request"),
        "kind": "pattern",
        "group": G,
        "title": vi("Xóa dữ liệu khách theo yêu cầu"),
        "summary": bilingual(
            "Biết dữ liệu một người nằm ở đâu, xóa ở bảng hiện tại, dọn các bản lịch sử còn giữ, tách định danh khỏi dữ liệu sự kiện, và ghi lại đã xóa gì, khi nào.",
            "Know where one person's data lives, delete it from current tables, clean the history copies still kept, separate identity from event data, and record what was deleted and when.",
        ),
        "reading": bilingual(
            """
## Bài toán

Một khách hàng ở châu Âu gửi yêu cầu xóa dữ liệu cá nhân. Điều 17 của GDPR yêu cầu xóa "without undue delay" khi có căn cứ. Điều 12 cho phép trả lời trong một tháng, gia hạn thêm hai tháng nếu yêu cầu phức tạp. Dữ liệu của khách nằm ở:

- PostgreSQL bán hàng (`customers`, `orders`).
- Topic Kafka từ case CDC, với retention 7 ngày.
- Bảng Iceberg trên lake, có snapshot cũ.
- Snowflake, với Time Travel 30 ngày cho bảng `dim_customer`.
- Bảng `sessions` từ clickstream, theo `user_id`.

Kế toán phải giữ hóa đơn theo luật thuế. Điều 17 có ngoại lệ khi việc xử lý là cần để thực hiện nghĩa vụ pháp lý.

## Thiết kế

**Biết dữ liệu nằm ở đâu.** Không xóa được thứ mình không biết là có. Catalog và lineage (mảng Governance) cho biết cột nào chứa dữ liệu cá nhân, và bảng nào dẫn xuất từ bảng nào. Không có chúng, mỗi yêu cầu là một cuộc dò tìm bằng tay.

**Tách định danh khỏi sự kiện.** Bảng sự kiện và fact chỉ giữ một khóa giả như `customer_key`, không giữ tên, email, số điện thoại. Mọi thông tin định danh nằm trong một bảng riêng. GDPR gọi cách này là pseudonymisation: dữ liệu không còn gắn được với một người nếu không có thông tin bổ sung, và thông tin đó được giữ riêng. Khi xóa, bạn xóa dòng trong bảng định danh. Hàng trăm triệu dòng sự kiện không phải viết lại. Lưu ý: dữ liệu đã pseudonymise vẫn là dữ liệu cá nhân, nên đây là cách giảm số chỗ phải xóa, không phải lý do để bỏ qua phần còn lại.

::fig cs-erasure

**Xóa ở từng hệ thống, kể cả bản lịch sử.**

| Hệ thống | Xóa ở bảng hiện tại | Bản lịch sử còn giữ |
|---|---|---|
| Iceberg | `DELETE FROM` theo `customer_key` | Snapshot cũ vẫn trỏ tới file chứa dòng đó, cho tới khi expire. Sau đó dọn orphan file |
| Delta | `DELETE` | File cũ còn tới khi `VACUUM`, ngưỡng mặc định 7 ngày |
| Snowflake | `DELETE` | Time Travel giữ bản cũ theo retention, rồi Fail-safe thêm 7 ngày mà chỉ Snowflake khôi phục được |
| Kafka | Không xóa từng message | Hết retention 7 ngày thì tự mất. Topic compaction thì một tombstone cho key sẽ xóa giá trị cũ |

Thời gian từ lúc nhận yêu cầu tới khi bản cuối cùng biến mất phải nằm trong hạn trả lời. Nếu Time Travel dài, hãy tính nó vào kế hoạch.

**Giữ những gì luật yêu cầu.** Hóa đơn giữ lại theo luật thuế, kèm ghi chú căn cứ. Phần còn lại xóa.

**Ghi lại.** Một bảng `erasure_log` ghi mã yêu cầu, ngày nhận, hệ thống đã xóa, ngày xóa, và căn cứ giữ lại nếu có. Bảng này không chứa dữ liệu cá nhân của người đã yêu cầu xóa.

## Sai ở đâu

| Lựa chọn sai | Người dùng thấy gì |
|---|---|
| Chỉ xóa trong PostgreSQL | Lần sync CDC hay batch sau vẫn còn bản ở lake và kho |
| Xóa bảng hiện tại, quên snapshot | Time travel về hôm qua vẫn thấy khách |
| Email nằm trong mọi bảng fact | Mỗi yêu cầu phải viết lại hàng trăm triệu dòng |
| Xóa cả hóa đơn | Vi phạm nghĩa vụ lưu hóa đơn |

## Trade-off

Tách định danh làm query phức tạp hơn một join, và cần phân quyền chặt cho bảng định danh. Expire snapshot sớm làm mất khả năng time travel để sửa lỗi. Đó là cái giá để xóa thật. Với khách ở Việt Nam, hãy hỏi pháp chế về luật dữ liệu cá nhân đang có hiệu lực. Bài này chỉ dẫn GDPR.

## Phỏng vấn hay hỏi gì

- *"Xóa một khách khỏi data lake thế nào?"* Xóa ở bảng hiện tại, rồi expire snapshot và dọn file cũ, trong thời hạn.
- *"Thiết kế thế nào để việc xóa rẻ?"* Tách định danh vào một bảng riêng, bảng sự kiện chỉ giữ khóa giả.
- *"Có được giữ gì không?"* Những gì luật bắt buộc giữ, kèm căn cứ ghi lại.
""",
            """
## The problem

A customer in Europe asks for their personal data to be erased. Article 17 of the GDPR requires erasure "without undue delay" when the grounds apply, and Article 12 allows one month to respond, extendable by two months for complex requests. The customer's data lives in:

- The sales PostgreSQL (`customers`, `orders`).
- The Kafka topic from the CDC case, with 7-day retention.
- Iceberg tables on the lake, with old snapshots.
- Snowflake, with 30-day Time Travel on `dim_customer`.
- The clickstream `sessions` table, by `user_id`.

Accounting must keep invoices under tax law; Article 17 has an exception where processing is needed to meet a legal obligation.

## The design

**Know where the data is.** You cannot delete what you don't know exists. A catalog and lineage (Governance area) tell you which columns hold personal data and which tables derive from which. Without them, every request is a manual hunt.

**Separate identity from events.** Event and fact tables keep only a surrogate such as `customer_key`, never name, email or phone; identifying details live in one separate table. The GDPR calls this pseudonymisation: data that can no longer be tied to a person without extra information kept separately. To erase, you delete the row in the identity table, and hundreds of millions of event rows need no rewrite. Note that pseudonymised data is still personal data, so this reduces the places to delete; it is not a reason to skip the rest.

::fig cs-erasure

**Delete in each system, including history copies.**

| System | Delete from the current table | History still kept |
|---|---|---|
| Iceberg | `DELETE FROM` by `customer_key` | Old snapshots still point at files with the row until expired; then remove orphan files |
| Delta | `DELETE` | Old files remain until `VACUUM`, 7-day threshold by default |
| Snowflake | `DELETE` | Time Travel keeps old versions for the retention period, then Fail-safe adds 7 days only Snowflake can recover |
| Kafka | No per-message delete | Gone when the 7-day retention ends; on a compacted topic a tombstone for the key removes old values |

The time from receiving the request until the last copy disappears must fit the response deadline. If Time Travel is long, plan for it.

**Keep what the law requires.** Keep invoices under tax law and record the legal basis. Delete the rest.

**Record it.** An `erasure_log` table holds the request id, date received, systems cleaned, dates, and any legal basis for keeping data. It holds no personal data of the person who asked to be erased.

## What goes wrong

| Wrong choice | What users see |
|---|---|
| Delete only in PostgreSQL | Copies remain in the lake and warehouse after the next sync |
| Delete current tables, forget snapshots | Time travel to yesterday still shows the customer |
| Email in every fact table | Every request rewrites hundreds of millions of rows |
| Delete invoices too | Breaks the legal duty to keep invoices |

## Trade-offs

Separating identity adds a join to queries and needs tight access control on the identity table. Expiring snapshots early removes time travel for fixing mistakes; that is the price of real deletion. For customers in Vietnam, ask legal which personal data law is in force; this reading cites only the GDPR.

## What interviews ask

- *"How do you erase a customer from a data lake?"* Delete from current tables, then expire snapshots and remove old files, within the deadline.
- *"How do you make erasure cheap?"* Keep identity in one separate table; event tables hold only a surrogate key.
- *"Can you keep anything?"* What the law requires you to keep, with the basis recorded.
""",
        ),
        "sources": [SRC_GDPR17, SRC_GDPR12, SRC_GDPR4, SRC_ICE_WRITES, SRC_ICE_MAINT, SRC_DELTA_VACUUM, SRC_SF_TT, SRC_SF_FAILSAFE, SRC_KAFKA_DESIGN, SRC_DBZ_PG],
    },
]


QUESTIONS = [
    {
        "id": "sys-cs-case-orders",
        "title": vi("Dashboard doanh thu cập nhật mỗi giờ"),
        "kind": "case",
        "node": P("order-pipeline"),
        "level": S,
        "skill": "reliability",
        "minutes": 15,
        "objective": vi("Thiết kế pipeline batch theo giờ từ PostgreSQL tới dashboard: lấy phần đổi, ghi idempotent, chặn số sai."),
        "tags": ["tool:dbt", "tool:airflow", "tool:postgresql", "pattern:incremental-loader", "pattern:audit-write-audit-publish"],
        "prompt": vi(
            """
**Dashboard doanh thu theo giờ.** Bảng `orders` trong PostgreSQL bán hàng có 20 triệu dòng, mỗi ngày thêm 60.000 đơn.
Đơn có thể đổi sang `returned` tới 30 ngày sau, và mỗi lần đổi thì `updated_at` được cập nhật. Database đang phục vụ website.
Kế toán đối chiếu số mỗi ngày, nên dashboard không được trùng hay thiếu. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Đơn cũ vẫn đổi được: lấy theo cột nào thì thấy thay đổi đó?"),
            vi("Job chạy lại thì ghi thế nào để không trùng?"),
            vi("Số sai bị chặn trước hay sau khi dashboard đọc?"),
        ],
        "requirements": [
            [vi("Nguồn"), vi("PostgreSQL `orders`, 20 triệu dòng, +60.000 mỗi ngày, có index trên `updated_at`")],
            [vi("Thay đổi"), vi("Trạng thái đổi tới 30 ngày sau; không xóa cứng")],
            [vi("Độ trễ"), vi("Dashboard trễ tối đa 90 phút")],
            [vi("Tải nguồn"), vi("Không được quét cả bảng mỗi giờ")],
            [vi("Đúng số"), vi("Không trùng, không thiếu khi job chạy lại")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Lấy dữ liệu"),
                "points": 20,
                "prompt": vi("Mỗi giờ bạn lấy dữ liệu từ PostgreSQL thế nào?"),
                "options": [
                    opt("Lấy đơn có `created_at` trong giờ vừa qua.", "Đơn trả hàng sau vài ngày không bao giờ được lấy lại, doanh thu cao hơn thật."),
                    opt("Lấy các dòng có `updated_at` trong cửa sổ của lần chạy, cộng một khoảng đệm nhỏ, dùng index trên `updated_at`.", "Thấy cả đơn mới lẫn đơn cũ vừa đổi, không quét cả bảng."),
                    opt("Copy toàn bộ bảng mỗi giờ.", "Quét 20 triệu dòng mỗi giờ, trái ràng buộc về tải nguồn."),
                    opt("Lấy 60.000 đơn mới nhất theo `order_id`.", "Không thấy đơn cũ đổi trạng thái, và số đơn mỗi giờ không cố định."),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Lịch chạy"),
                "points": 15,
                "prompt": vi("Task xác định cửa sổ dữ liệu của mình thế nào?"),
                "options": [
                    opt("Dùng data interval của lần chạy (timetable có cửa sổ liền nhau), không dùng `now()`.", "Chạy lại giờ 14 thì đọc lại đúng giờ 14."),
                    opt("Lấy `now() - 1 hour` tới `now()`.", "Chạy lại hôm sau thì lấy nhầm cửa sổ."),
                    opt("Lấy từ lần chạy thành công gần nhất tới hiện tại, lưu trong một biến.", "Chạy lại một giờ cũ không làm được, và biến hỏng là mất dấu."),
                    opt("Không cần cửa sổ, luôn lấy 2 giờ gần nhất.", "Trễ hơn 2 giờ là mất dữ liệu, và chạy lại thì đọc dữ liệu khác."),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Ghi vào kho"),
                "points": 25,
                "prompt": vi("Model `fct_orders` ghi dữ liệu thế nào?"),
                "options": [
                    opt("Incremental append mọi dòng lấy được.", "Đơn đổi trạng thái thành hai dòng, chạy lại thì trùng."),
                    opt("Build lại toàn bộ bảng mỗi giờ.", "Đúng số nhưng tốn và chậm dần khi bảng lớn."),
                    opt("Incremental với `unique_key = 'order_id'`, chiến lược merge.", "Đơn có rồi thì cập nhật, đơn mới thì thêm. Chạy lại cho cùng kết quả."),
                    opt("Xóa các dòng của giờ đó theo `created_at` rồi insert lại.", "Đơn cũ đổi trạng thái có `created_at` ở ngày khác, nên dòng cũ không bị xóa và bị trùng."),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Chặn số sai"),
                "points": 25,
                "prompt": vi("Làm sao để số sai không lên dashboard?"),
                "options": [
                    opt("Chạy test mỗi sáng và báo lỗi qua chat.", "Dashboard đã hiện số sai cả đêm trước khi ai biết."),
                    opt("Tin vào merge, không cần test.", "Merge không bắt được lỗi join làm trùng dòng hay trạng thái lạ."),
                    opt("Cho dashboard đọc thẳng bảng staging để có số mới nhất.", "Không có bước kiểm tra nào trước khi người dùng thấy."),
                    opt("Chạy test `unique`, `not_null`, `accepted_values`, `relationships` trước khi publish. Hỏng thì giữ bản giờ trước. Thêm source freshness để báo khi nguồn dừng.", "Số sai bị chặn trước khi người dùng thấy, và biết ngay khi nguồn ngừng đổ."),
                ],
                "correct": [3],
            },
            {
                "kind": "multi",
                "criterion": vi("Khi nào đổi thiết kế"),
                "points": 15,
                "prompt": vi("Thay đổi nào sau đây khiến bạn nên chuyển sang CDC? Chọn tất cả."),
                "options": [
                    opt("Team ứng dụng bắt đầu xóa cứng đơn.", "Lấy theo `updated_at` không thấy dòng bị xóa."),
                    opt("Dashboard cần trễ dưới 5 phút.", "Batch theo giờ không đạt."),
                    opt("Số đơn mỗi ngày tăng từ 60.000 lên 80.000.", "Batch theo giờ vẫn xử lý được."),
                    opt("Cần lưu mọi lần đổi trạng thái, không chỉ trạng thái cuối.", "Lấy theo `updated_at` mỗi giờ bỏ lỡ các lần đổi giữa hai lần chạy."),
                ],
                "correct": [0, 1, 3],
            },
        ],
        "explain": vi(
            "Lấy theo `updated_at` trong cửa sổ của lần chạy để thấy cả đơn cũ vừa đổi mà không quét cả bảng. Merge theo `order_id` nên chạy lại không trùng. "
            "Test chặn trước khi publish, freshness báo khi nguồn dừng. Xóa cứng, trễ vài phút hay cần mọi lần đổi là lúc chuyển sang CDC."
        ),
        "tradeoff": vi("Merge tốn hơn append, và vì đơn đổi tới 30 ngày sau nên không giới hạn được phần bảng đích bị quét theo ngày tạo đơn."),
        "pitfalls": [
            vi("Lấy theo `created_at`: đơn trả hàng không bao giờ được cập nhật."),
            vi("Dùng `now()` trong task: chạy lại cho kết quả khác."),
        ],
    },
    {
        "id": "sys-cs-case-clickstream",
        "title": vi("Bảng session cập nhật trong 15 phút"),
        "kind": "case",
        "node": P("clickstream"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi("Thiết kế clickstream gần real-time: key Kafka, event time, watermark, bỏ trùng, session, gộp file nhỏ."),
        "tags": ["tool:kafka", "tool:spark", "tool:iceberg", "pattern:windowed-deduplicator", "pattern:stateful-sessionizer", "pattern:compactor"],
        "prompt": vi(
            """
**Clickstream cho marketing.** Website và app gửi 3.000 sự kiện mỗi giây lúc cao điểm. Marketing cần bảng `sessions` trễ dưới 15 phút.
App gửi lại sự kiện khi mất mạng, nên có event trùng và event trễ vài giờ. Mỗi event có `event_id` duy nhất và `event_time`.
Dữ liệu ghi lên Iceberg để Spark và Trino cùng đọc. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Session của một người cần sự kiện của họ nằm ở đâu?"),
            vi("Event ghi lúc 9 giờ nhưng đến lúc 11 giờ thì thuộc giờ nào?"),
            vi("Ghi vài phút một lần trong cả ngày thì lake có bao nhiêu file?"),
        ],
        "requirements": [
            [vi("Lưu lượng"), vi("3.000 sự kiện/giây lúc cao điểm")],
            [vi("Độ trễ"), vi("`sessions` trễ dưới 15 phút; số chốt sáng hôm sau")],
            [vi("Chất lượng"), vi("Có event trùng (`event_id`) và event trễ tới vài giờ")],
            [vi("Session"), vi("Kết thúc sau 30 phút không có hoạt động")],
            [vi("Lưu trữ"), vi("Iceberg, đọc bằng Spark và Trino")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Key Kafka"),
                "points": 15,
                "prompt": vi("Topic `web_events` dùng key nào?"),
                "options": [
                    opt("Không có key, để Kafka chia đều.", "Sự kiện của một người rải ra nhiều partition, mất thứ tự trong từng người."),
                    opt("`event_id`.", "Chia đều nhưng sự kiện của một người vẫn rải ra nhiều partition."),
                    opt("`page_url`.", "Trang chủ dồn vào một partition, lệch tải nặng."),
                    opt("`user_id`.", "Sự kiện của một người vào cùng partition, đọc đúng thứ tự ghi."),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Thời gian và event trễ"),
                "points": 25,
                "prompt": vi("Job streaming xử lý thời gian thế nào?"),
                "options": [
                    opt("Theo `event_time`, watermark 2 giờ; event trễ hơn ghi ra bảng riêng, batch hằng đêm tính lại.", "Event offline vào đúng giờ, state có giới hạn, và event rất trễ vẫn được tính trong số chốt."),
                    opt("Theo giờ nhận, không cần watermark.", "Event offline dồn sang giờ sau, tạo đỉnh giả."),
                    opt("Theo `event_time`, không có watermark để không bỏ event nào.", "State tăng mãi tới khi job hết bộ nhớ."),
                    opt("Theo `event_time`, watermark 24 giờ.", "Bắt hết event trễ nhưng session chỉ chốt sau một ngày, trái yêu cầu 15 phút."),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Bỏ trùng và session"),
                "points": 20,
                "prompt": vi("Bỏ trùng và cắt session thế nào?"),
                "options": [
                    opt("Bỏ trùng theo `(user_id, event_time)`, session cố định mỗi giờ.", "Event gửi lại có thể khác `event_time`; session theo giờ cắt đôi người đang dùng lúc 9:59."),
                    opt("Bỏ trùng theo `event_id` trong watermark; session window với khoảng lặng 30 phút.", "Bỏ đúng event gửi lại, session đóng sau 30 phút không có hoạt động như yêu cầu."),
                    opt("Không bỏ trùng trong streaming, để batch dọn.", "Số trong ngày bị thổi phồng suốt cả ngày."),
                    opt("Bỏ trùng theo `event_id` trên toàn bộ lịch sử.", "State lớn mãi, và không cần vì trùng chỉ xảy ra trong vài giờ."),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("File nhỏ"),
                "points": 20,
                "prompt": vi("Sau một tuần, query Trino trên một ngày từ vài giây thành vài phút. Bạn làm gì?"),
                "options": [
                    opt("Tăng gấp đôi số worker của Trino.", "Tốn hơn mà không sửa gốc là quá nhiều file nhỏ."),
                    opt("Giảm micro-batch xuống mỗi 30 giây.", "Nhiều file nhỏ hơn nữa."),
                    opt("Gộp file nhỏ mỗi đêm bằng `rewriteDataFiles`, rồi expire snapshot cũ.", "Ít file hơn, metadata nhỏ hơn, query nhanh lại."),
                    opt("Chuyển sang ghi CSV.", "File không nén, không có thống kê cột, chậm hơn."),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Trade-off"),
                "points": 20,
                "prompt": vi("Những nhận định nào đúng về thiết kế này? Chọn tất cả."),
                "options": [
                    opt("Watermark dài hơn bắt được nhiều event trễ hơn nhưng state lớn hơn và chốt muộn hơn.", "Đúng bản chất watermark."),
                    opt("Event trùng đến sau watermark vẫn có thể lọt qua streaming.", "Bỏ trùng chỉ nhớ trong khoảng watermark."),
                    opt("Có streaming rồi thì không cần job batch nữa.", "Vẫn cần batch để tính lại với event rất trễ."),
                    opt("Nếu marketing chỉ cần số hôm qua, một job batch hằng đêm rẻ và đơn giản hơn.", "Streaming chỉ đáng khi cần trễ thấp."),
                ],
                "correct": [0, 1, 3],
            },
        ],
        "explain": vi(
            "Key theo `user_id` để sự kiện một người cùng partition. Tính theo `event_time` với watermark có giới hạn, bỏ trùng theo `event_id` trong watermark, session theo khoảng lặng 30 phút. "
            "Event quá trễ đi bảng riêng, batch tính lại cho số chốt. Gộp file và expire snapshot giữ query nhanh."
        ),
        "tradeoff": vi("Hai đường song song (streaming tạm, batch chốt) nghĩa là hai bộ code phải cho cùng kết quả."),
        "pitfalls": [
            vi("Tính theo giờ nhận: event offline tạo đỉnh giả."),
            vi("Không có watermark: state tăng tới khi job chết."),
        ],
    },
    {
        "id": "sys-cs-case-cdc",
        "title": vi("Đưa PostgreSQL lên Iceberg trễ dưới 5 phút"),
        "kind": "case",
        "node": P("cdc-lakehouse"),
        "level": S,
        "skill": "reliability",
        "minutes": 15,
        "objective": vi("Thiết kế CDC từ PostgreSQL qua Kafka vào Iceberg, có DELETE, chịu được trùng, và vận hành replication slot."),
        "tags": ["tool:debezium", "tool:kafka", "tool:iceberg", "tool:postgresql", "pattern:change-data-capture"],
        "prompt": vi(
            """
**CDC cho team chống gian lận.** Team cần bảng `customers` và `orders` trên lakehouse Iceberg trễ dưới 5 phút, và phải thấy cả khách bị xóa cứng.
Database PostgreSQL 400 GB, không được khóa bảng lâu, và đang phục vụ website. Team ứng dụng thỉnh thoảng xóa cứng khách giả, và không muốn thêm trigger hay bảng log nào vào database. Spark ghi vào Iceberg, đã có sẵn cụm Kafka.
Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Cách nào thấy được dòng đã bị xóa?"),
            vi("Thay đổi của một khách cần đến theo thứ tự nào?"),
            vi("Connector dừng cả cuối tuần thì database giữ gì?"),
        ],
        "requirements": [
            [vi("Độ trễ"), vi("Dưới 5 phút")],
            [vi("Xóa"), vi("Khách bị xóa cứng phải biến mất khỏi lakehouse")],
            [vi("Nguồn"), vi("PostgreSQL 400 GB, không khóa bảng lâu, đang phục vụ website")],
            [vi("Đích"), vi("Iceberg, Spark ghi")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Cách lấy thay đổi"),
                "points": 20,
                "prompt": vi("Bạn lấy thay đổi từ PostgreSQL thế nào?"),
                "options": [
                    opt("Query `WHERE updated_at > ...` mỗi phút.", "Không thấy xóa cứng, và tạo tải lặp lại lên database đang phục vụ website."),
                    opt("Trigger ghi mọi thay đổi vào một bảng log trong cùng database.", "Thêm việc ghi cho mỗi giao dịch của website, và vẫn phải lấy bảng log ra."),
                    opt("Debezium đọc WAL qua replication slot: snapshot ban đầu, rồi stream mọi INSERT, UPDATE, DELETE đã commit.", "Thấy cả DELETE, không query bảng, trễ thấp."),
                    opt("Dump toàn bộ database mỗi 5 phút.", "400 GB mỗi 5 phút là không thể."),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Thứ tự"),
                "points": 15,
                "prompt": vi("Event trong Kafka dùng key nào?"),
                "options": [
                    opt("Primary key của dòng.", "Thay đổi của cùng một dòng vào cùng partition, đến đúng thứ tự."),
                    opt("Tên bảng.", "Cả bảng dồn vào một partition, không song song được."),
                    opt("Không có key.", "Hai lần đổi của một khách có thể vào hai partition, áp dụng sai thứ tự."),
                    opt("Thời điểm commit.", "Mỗi event một key, mất thứ tự theo dòng."),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Áp dụng vào Iceberg"),
                "points": 25,
                "prompt": vi("Job Spark ghi event vào bảng Iceberg thế nào?"),
                "options": [
                    opt("Append mọi event vào bảng.", "Một khách có nhiều dòng, khách bị xóa vẫn còn."),
                    opt("MERGE thẳng mọi event trong batch theo `id`, có nhánh DELETE khi `op = 'd'`.", "Một khách đổi hai lần trong batch thì hai dòng nguồn khớp một dòng đích, và Iceberg báo lỗi."),
                    opt("Ghi đè cả bảng mỗi batch.", "Viết lại cả bảng mỗi vài phút, quá tốn."),
                    opt("Giữ event cuối mỗi key trong batch, rồi MERGE theo `id` với `WHEN MATCHED AND op = 'd' THEN DELETE`, update và insert.", "Áp dụng đúng trạng thái cuối, kể cả xóa. Chạy lại cho cùng kết quả."),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Lỗi và trùng"),
                "points": 20,
                "prompt": vi("Kafka Connect chết đột ngột rồi tự chạy lại. Chuyện gì xảy ra và bạn cần gì?"),
                "options": [
                    opt("Mất các event lúc chết; cần chụp snapshot lại.", "Slot giữ WAL nên không mất. Snapshot lại không cần."),
                    opt("Có thể nhận lại một số event đã xử lý; MERGE theo key là idempotent nên chịu được.", "Debezium nói rõ consumer phải chịu được trùng; MERGE theo key cho cùng kết quả."),
                    opt("Không có gì xảy ra, Debezium luôn exactly-once.", "Khi có lỗi, Debezium chỉ bảo đảm at-least-once."),
                    opt("Phải xóa topic và chạy lại từ đầu.", "Không cần, connector chạy tiếp từ offset đã lưu."),
                ],
                "correct": [1],
            },
            {
                "kind": "multi",
                "criterion": vi("Vận hành"),
                "points": 20,
                "prompt": vi("Những việc vận hành nào cần có? Chọn tất cả."),
                "options": [
                    opt("Cảnh báo khi replication slot tụt xa, vì slot giữ WAL khi connector dừng.", "Không có cảnh báo thì ổ đĩa database có thể đầy."),
                    opt("Drop slot khi không dùng connector nữa.", "Slot bị bỏ quên vẫn giữ WAL."),
                    opt("Gộp file nhỏ và expire snapshot của bảng Iceberg.", "MERGE mỗi vài phút sinh nhiều snapshot và file nhỏ."),
                    opt("Tắt tombstone để topic nhỏ hơn.", "Tombstone giúp compaction xóa hẳn giá trị của key đã bị xóa."),
                ],
                "correct": [0, 1, 2],
            },
        ],
        "explain": vi(
            "Đọc WAL bằng Debezium để thấy cả DELETE mà không query bảng. Key là primary key để giữ thứ tự theo dòng. Giữ event cuối mỗi key rồi MERGE có nhánh DELETE. "
            "Khi có lỗi có thể nhận trùng, MERGE theo key chịu được. Slot giữ WAL khi connector dừng nên phải theo dõi."
        ),
        "tradeoff": vi("Thêm Kafka, Kafka Connect và một slot phải trông. Nếu trễ một giờ là đủ và không có xóa cứng, lấy theo `updated_at` rẻ hơn."),
        "pitfalls": [
            vi("Bỏ qua event `d`: dòng bị xóa vẫn còn trên lake."),
            vi("Quên slot của connector đã ngừng: WAL tăng tới khi ổ đĩa đầy."),
        ],
    },
    {
        "id": "sys-cs-case-stock",
        "title": vi("Cảnh báo bán quá nhanh trong đợt giảm giá"),
        "kind": "case",
        "node": P("stock-alerts"),
        "level": S,
        "skill": "reliability",
        "minutes": 15,
        "objective": vi("Thiết kế job Flink đếm theo cửa sổ event time, xử lý event trễ và không gửi cảnh báo trùng khi khởi động lại."),
        "tags": ["tool:flink", "tool:kafka", "pattern:late-data-detector", "pattern:checkpointer"],
        "prompt": vi(
            """
**Cảnh báo tồn kho.** Team kho muốn nhận cảnh báo khi một mã hàng bán quá 200 cái trong 5 phút, trễ tối đa 1 phút.
Event đơn hàng đến từ nhiều server, không đúng thứ tự, vài event trễ tới 30 giây. Cảnh báo ghi vào topic `stock_alerts`,
một dịch vụ khác đọc và gọi người trực. Gửi trùng là người trực bị gọi hai lần. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Đơn đến lúc 10:05:10 nhưng đặt lúc 10:04:50 thì thuộc cửa sổ nào?"),
            vi("Đã quan sát được event trễ tối đa bao lâu?"),
            vi("Kết quả của sink exactly-once hiện ra khi nào?"),
        ],
        "requirements": [
            [vi("Luật"), vi("Hơn 200 cái mỗi mã hàng trong 5 phút")],
            [vi("Độ trễ"), vi("Cảnh báo trễ tối đa 1 phút")],
            [vi("Dữ liệu"), vi("Không đúng thứ tự, trễ tới 30 giây")],
            [vi("Đầu ra"), vi("Topic Kafka `stock_alerts`; không gửi trùng khi job khởi động lại")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Thời gian"),
                "points": 20,
                "prompt": vi("Job đếm theo thời gian nào, với watermark ra sao?"),
                "options": [
                    opt("Processing time, không cần watermark.", "Đơn đến trễ bị tính sang cửa sổ sau."),
                    opt("Event time, watermark 0 giây.", "Mọi event không đúng thứ tự bị coi là trễ, đếm thiếu."),
                    opt("Event time, watermark 10 phút.", "Đếm đủ nhưng cảnh báo trễ 10 phút, trái yêu cầu 1 phút."),
                    opt("Event time, watermark chậm 30 giây so với event lớn nhất đã thấy.", "Khớp độ trễ đã quan sát, cảnh báo vẫn trong 1 phút."),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Cửa sổ"),
                "points": 15,
                "prompt": vi("Bạn dùng cửa sổ nào?"),
                "options": [
                    opt("Session window theo `sku_id`, khoảng lặng 5 phút.", "Mã hàng bán liên tục thì session không bao giờ đóng, không có cảnh báo."),
                    opt("Tumbling window 5 phút theo `sku_id`.", "Cửa sổ cố định, không chồng nhau, khớp luật 5 phút."),
                    opt("Global window, đếm từ lúc job chạy.", "Không bao giờ đóng, không đúng luật trong 5 phút."),
                    opt("Tumbling window 1 giờ.", "Không khớp luật 5 phút."),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Event trễ"),
                "points": 20,
                "prompt": vi("Event đến sau watermark thì sao?"),
                "options": [
                    opt("Allowed lateness 1 phút để tính lại cửa sổ; trễ hơn thì vào side output; phía nhận bỏ trùng theo `(sku_id, window_end)` vì cửa sổ có thể phát lại.", "Bắt thêm event hơi trễ, không mất dấu event rất trễ, và lần phát lại không gọi người trực hai lần."),
                    opt("Bỏ qua, mặc định của Flink.", "Mất dấu đơn trễ, không biết có bao nhiêu."),
                    opt("Allowed lateness 1 giờ.", "State giữ cả giờ, và cửa sổ có thể phát lại rất muộn."),
                    opt("Allowed lateness 1 phút, phía nhận không cần làm gì.", "Cửa sổ tính lại có thể phát kết quả thứ hai, người trực bị gọi hai lần."),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Không trùng khi khởi động lại"),
                "points": 25,
                "prompt": vi("Job khởi động lại sau lỗi. Làm sao không gửi cảnh báo trùng?"),
                "options": [
                    opt("Checkpoint at-least-once, consumer đọc bình thường.", "Sau khởi động lại có thể phát lại kết quả, gọi trùng."),
                    opt("KafkaSink EXACTLY_ONCE với checkpoint mỗi 5 phút.", "Không trùng, nhưng message chỉ hiện khi checkpoint commit, nên trễ tới 5 phút."),
                    opt("Checkpoint exactly-once mỗi 20–30 giây, KafkaSink EXACTLY_ONCE với `transactionalIdPrefix` riêng, consumer `read_committed`, `transaction.timeout.ms` lớn hơn checkpoint cộng thời gian khởi động lại.", "Không trùng, và message hiện ra trong yêu cầu 1 phút."),
                    opt("KafkaSink EXACTLY_ONCE, consumer giữ `read_uncommitted` mặc định.", "Consumer vẫn thấy message của transaction bị hủy."),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Trade-off"),
                "points": 20,
                "prompt": vi("Những nhận định nào đúng? Chọn tất cả."),
                "options": [
                    opt("Exactly-once làm kết quả hiện ra theo nhịp checkpoint.", "Message chỉ hiện khi transaction commit."),
                    opt("At-least-once kèm bỏ trùng ở phía nhận theo khóa cũng là lựa chọn hợp lệ.", "Đơn giản hơn, trễ thấp hơn, nếu phía nhận làm đúng."),
                    opt("Checkpoint dày hơn không tốn gì thêm.", "Tốn tài nguyên hơn."),
                    opt("Watermark dài hơn thì đếm đủ hơn nhưng cảnh báo muộn hơn.", "Đúng bản chất watermark."),
                ],
                "correct": [0, 1, 3],
            },
        ],
        "explain": vi(
            "Event time với watermark 30 giây khớp độ trễ đã thấy. Tumbling window 5 phút theo mã hàng khớp luật. Allowed lateness cộng side output xử lý event trễ, phía nhận bỏ trùng theo cửa sổ. "
            "Exactly-once cần checkpoint, Kafka transaction và consumer read_committed, với checkpoint đủ dày để giữ trễ dưới 1 phút."
        ),
        "tradeoff": vi("Exactly-once đổi lấy độ trễ theo checkpoint và thêm cấu hình transaction. At-least-once cộng bỏ trùng ở phía nhận là lựa chọn đơn giản hơn."),
        "pitfalls": [
            vi("Bật EXACTLY_ONCE nhưng consumer vẫn read_uncommitted."),
            vi("Checkpoint thưa làm cảnh báo trễ theo checkpoint."),
        ],
    },
    {
        "id": "sys-cs-case-erasure",
        "title": vi("Một khách yêu cầu xóa dữ liệu"),
        "kind": "case",
        "node": P("erasure-request"),
        "level": S,
        "skill": "governance",
        "minutes": 15,
        "objective": vi("Lên kế hoạch xóa dữ liệu một người ở mọi hệ thống, kể cả bản lịch sử, trong thời hạn, và giữ những gì luật bắt buộc."),
        "tags": ["tool:iceberg", "tool:snowflake", "tool:kafka", "pattern:pseudo-anonymizer", "pattern:anonymizer"],
        "prompt": vi(
            """
**Yêu cầu xóa dữ liệu.** Một khách ở châu Âu yêu cầu xóa dữ liệu cá nhân, và pháp chế xác nhận yêu cầu có căn cứ theo GDPR.
Dữ liệu của khách nằm ở PostgreSQL, topic Kafka retention 7 ngày, bảng Iceberg có snapshot cũ, Snowflake với Time Travel 30 ngày, và bảng `sessions`.
Kế toán phải giữ hóa đơn theo luật thuế. Pháp chế muốn xong trong một tháng. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Muốn xóa ở đâu thì trước hết phải biết gì?"),
            vi("Xóa dòng trong bảng hiện tại thì bản cũ còn ở đâu?"),
            vi("Có dữ liệu nào luật bắt phải giữ không?"),
        ],
        "requirements": [
            [vi("Thời hạn"), vi("Một tháng")],
            [vi("Hệ thống"), vi("PostgreSQL, Kafka (retention 7 ngày), Iceberg, Snowflake (Time Travel 30 ngày), `sessions`")],
            [vi("Ngoại lệ"), vi("Hóa đơn phải giữ theo luật thuế")],
            [vi("Kiểm toán"), vi("Phải chứng minh được đã xóa gì, khi nào")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Tìm dữ liệu"),
                "points": 15,
                "prompt": vi("Bước đầu tiên là gì?"),
                "options": [
                    opt("Xóa khách trong PostgreSQL, các hệ thống khác sẽ tự đồng bộ.", "Bản ở lake, kho và snapshot không tự mất."),
                    opt("Grep email của khách trong mọi bucket.", "Chậm, bỏ sót dữ liệu không chứa email, và không lặp lại được."),
                    opt("Hỏi từng team xem họ có dữ liệu của khách không.", "Dựa vào trí nhớ, dễ sót."),
                    opt("Dùng catalog và lineage để liệt kê mọi bảng có dữ liệu cá nhân của khách và các bảng dẫn xuất.", "Biết đủ chỗ cần xóa trước khi xóa."),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Thiết kế để xóa rẻ"),
                "points": 20,
                "prompt": vi("Bảng sự kiện có hàng trăm triệu dòng. Thiết kế nào giúp mỗi lần xóa không phải viết lại chúng?"),
                "options": [
                    opt("Định danh chỉ nằm trong một bảng riêng; bảng sự kiện và fact chỉ giữ khóa giả `customer_key`.", "Xóa dòng định danh, phần lớn dữ liệu sự kiện không phải viết lại."),
                    opt("Mã hóa email trong mọi bảng bằng một khóa chung.", "Vẫn là dữ liệu của khách trong mọi bảng; khóa chung không xóa riêng được một người."),
                    opt("Hash email bằng SHA-256 trong bảng sự kiện.", "Hash của email vẫn tra ngược được bằng cách hash email đã biết."),
                    opt("Giữ email trong bảng sự kiện, xóa khi có yêu cầu.", "Mỗi yêu cầu viết lại hàng trăm triệu dòng."),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Bản lịch sử"),
                "points": 25,
                "prompt": vi("Đã chạy `DELETE` trên bảng Iceberg và Snowflake. Còn phải làm gì?"),
                "options": [
                    opt("Không còn gì, DELETE là xong.", "Snapshot Iceberg và Time Travel của Snowflake vẫn giữ bản cũ."),
                    opt("Xóa topic Kafka ngay.", "Phá pipeline CDC; retention 7 ngày đã tự dọn trong thời hạn."),
                    opt("Expire snapshot Iceberg cũ hơn lần xóa rồi dọn orphan file; tính Time Travel 30 ngày và Fail-safe 7 ngày của Snowflake vào thời hạn, giảm retention nếu cần.", "Bản cũ thật sự biến mất, và kế hoạch nằm trong một tháng."),
                    opt("Expire snapshot Iceberg nhưng giữ Time Travel 30 ngày như cũ mà không tính.", "30 ngày Time Travel cộng 7 ngày Fail-safe vượt một tháng."),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Ngoại lệ"),
                "points": 20,
                "prompt": vi("Hóa đơn của khách thì sao?"),
                "options": [
                    opt("Xóa luôn cho chắc.", "Vi phạm nghĩa vụ lưu hóa đơn."),
                    opt("Giữ hóa đơn theo luật thuế, ghi căn cứ giữ lại; xóa dữ liệu cá nhân khác.", "Điều 17 có ngoại lệ khi phải giữ để thực hiện nghĩa vụ pháp lý."),
                    opt("Giữ mọi dữ liệu của khách vì đã có hóa đơn.", "Ngoại lệ chỉ áp dụng cho phần cần giữ, không cho mọi thứ."),
                    opt("Từ chối yêu cầu vì có hóa đơn.", "Ngoại lệ không làm cả yêu cầu mất hiệu lực."),
                ],
                "correct": [1],
            },
            {
                "kind": "multi",
                "criterion": vi("Ghi lại"),
                "points": 20,
                "prompt": vi("Bảng `erasure_log` nên ghi gì? Chọn tất cả."),
                "options": [
                    opt("Mã yêu cầu và ngày nhận.", "Để chứng minh thời hạn."),
                    opt("Hệ thống đã xóa và ngày xóa.", "Để chứng minh đã xóa ở đâu."),
                    opt("Căn cứ giữ lại phần hóa đơn.", "Để giải thích vì sao còn dữ liệu."),
                    opt("Email và số điện thoại của khách để tra cứu sau.", "Giữ lại chính dữ liệu đã được yêu cầu xóa."),
                ],
                "correct": [0, 1, 2],
            },
        ],
        "explain": vi(
            "Catalog và lineage cho biết dữ liệu nằm đâu. Tách định danh khỏi sự kiện để mỗi lần xóa chỉ xóa một dòng. DELETE chưa đủ: phải expire snapshot, dọn file cũ, và tính Time Travel cùng Fail-safe vào thời hạn. "
            "Giữ hóa đơn theo luật kèm căn cứ, và ghi log không chứa dữ liệu cá nhân."
        ),
        "tradeoff": vi("Tách định danh thêm một join và cần phân quyền chặt. Expire snapshot sớm làm mất khả năng time travel để sửa lỗi."),
        "pitfalls": [
            vi("Chỉ xóa ở nguồn: bản trên lake và kho vẫn còn."),
            vi("Quên Time Travel và Fail-safe khi tính thời hạn."),
        ],
    },
]
