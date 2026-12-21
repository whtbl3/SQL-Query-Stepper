# Ghi chú nguồn: area:cases

Viết 2026-12-05 bởi Claude Opus 5.5. Mọi URL đã mở được ngày 2026-12-05. Case dẫn sang các mảng
và pattern đã có; chỉ ghi ở đây những khẳng định mới mà case tự nói.

| Khẳng định | Nguồn |
|---|---|
| Incremental model: `is_incremental()` đúng khi bảng đã có, không `--full-refresh`, materialized incremental; `unique_key` | https://docs.getdbt.com/docs/build/incremental-models |
| Chiến lược incremental merge, delete+insert, insert_overwrite, microbatch (theo `event_time`) | https://docs.getdbt.com/docs/build/incremental-strategy |
| Source freshness: `warn_after`, `error_after`, `loaded_at_field` | https://docs.getdbt.com/reference/resource-configs/freshness |
| Data test unique, not_null, accepted_values, relationships | https://docs.getdbt.com/docs/build/data-tests |
| Airflow 3: cron string `@daily` dùng CronTriggerTimetable, data_interval_start = end; muốn cửa sổ cả ngày dùng CronDataIntervalTimetable; catchup | https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html |
| Airflow best practices: INSERT khi chạy lại gây trùng, dùng UPSERT; đọc/ghi theo partition, dùng data_interval_start; không dùng now() trong task | https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html |
| Kafka: event cùng key vào cùng partition; consumer đọc một partition đúng thứ tự ghi | https://kafka.apache.org/44/getting-started/introduction/ |
| Kafka: read_committed chỉ trả message của transaction đã commit; log compaction giữ ít nhất giá trị cuối của mỗi key | https://kafka.apache.org/44/design/design/ |
| Spark Structured Streaming: withWatermark, session_window (đóng khi không có input trong gap), dropDuplicatesWithinWatermark | https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html |
| Iceberg: snapshot tích tụ tới khi expire; rewriteDataFiles gộp file nhỏ; deleteOrphanFiles | https://iceberg.apache.org/docs/latest/maintenance/ |
| Iceberg Spark: MERGE INTO với nhiều WHEN MATCHED (ví dụ `op = 'delete' THEN DELETE`), DELETE FROM | https://iceberg.apache.org/docs/latest/spark-writes/ |
| Debezium PostgreSQL: snapshot nhất quán lần đầu, rồi stream thay đổi; mỗi bảng một topic; đổi primary key → delete + create; tombstone sau delete (mặc định) cho log compaction; khi có lỗi có thể gửi trùng, consumer phải chịu được trùng; connector dừng thì thay đổi nằm trong WAL, chạy lại thì tiếp tục | https://debezium.io/documentation/reference/stable/connectors/postgresql.html |
| PostgreSQL: replication slot giữ WAL cần thiết kể cả khi không có kết nối, tốn chỗ; slot không cần nữa thì drop | https://www.postgresql.org/docs/current/logicaldecoding-explanation.html |
| Flink: event time, watermark, chờ event đến trễ có giới hạn | https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/concepts/time/ |
| Flink: tumbling window, allowed lateness, side output cho dữ liệu trễ | https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/dev/datastream/operators/windows/ |
| Flink checkpoint: exactly-once hoặc at-least-once | https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/dev/datastream/fault-tolerance/checkpointing/ |
| Flink KafkaSink EXACTLY_ONCE: ghi trong transaction, commit khi checkpoint; consumer read_committed; độ trễ hiển thị theo checkpoint; transactionalIdPrefix riêng; transaction.timeout.ms > checkpoint + restart | https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/connectors/datastream/kafka/ |
| GDPR Điều 17: xóa "without undue delay" khi có căn cứ; ngoại lệ khi phải giữ theo nghĩa vụ pháp lý | https://gdpr-info.eu/art-17-gdpr/ |
| GDPR Điều 12(3): trả lời trong một tháng, gia hạn thêm hai tháng nếu cần | https://gdpr-info.eu/art-12-gdpr/ |
| GDPR Điều 4(5): định nghĩa pseudonymisation, thông tin bổ sung giữ riêng | https://gdpr-info.eu/art-4-gdpr/ |
| Delta VACUUM: ngưỡng giữ file mặc định 7 ngày | https://docs.delta.io/delta-utility/ |
| Snowflake Fail-safe: 7 ngày sau khi hết Time Travel, chỉ Snowflake khôi phục | https://docs.snowflake.com/en/user-guide/data-failsafe |
| Snowflake Time Travel: mặc định 1 ngày, Enterprise tới 90 | https://docs.snowflake.com/en/user-guide/data-time-travel |

Kịch bản: cùng cửa hàng đồ gia dụng của các mảng trước (Modeling, Platform). Số liệu minh họa.
Không dẫn Nghị định 13/2023 vì chưa kiểm được hiệu lực hiện tại (xem self-review Governance).
