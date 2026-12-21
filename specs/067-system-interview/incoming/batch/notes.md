# Ghi chú nguồn: area:batch

Viết 2026-12-05 bởi Claude Opus 5.5. Mọi URL đã mở được ngày 2026-12-05. Spark docs "latest" là
4.3.0; DuckDB "stable" chuyển hướng tới 2.0; Flink dùng release-2.3.

| Khẳng định | Nguồn |
|---|---|
| Batch xử lý dữ liệu có giới hạn (bounded), có thể đọc hết rồi mới ra kết quả; stream là unbounded | https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/learn-flink/overview/ |
| Structured Streaming viết như batch; mặc định micro-batch, độ trễ tới ~100 ms, exactly-once | https://spark.apache.org/docs/latest/streaming/index.html |
| MapReduce: map sinh cặp key/value trung gian, reduce gộp theo key; tự song song hóa | https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/ |
| Input/output của job MapReduce nằm trên file system; nối nhiều job bằng cách dùng output làm input | https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html |
| Spark persist/cache trong bộ nhớ, action sau nhanh hơn (thường >10x); transformation lazy | https://spark.apache.org/docs/latest/rdd-programming-guide.html |
| Executor sống suốt application | https://spark.apache.org/docs/latest/cluster-overview.html |
| Shuffle tốn disk I/O, serialization, network I/O; thao tác gây shuffle: repartition, coalesce, ByKey, join | https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations |
| spark.sql.shuffle.partitions = 200; maxPartitionBytes = 128 MB; autoBroadcastJoinThreshold = 10 MB; AQE bật mặc định từ 3.2.0; coalesce partition sau shuffle; skew join tách task lệch | https://spark.apache.org/docs/latest/sql-performance-tuning.html |
| Partition discovery theo thư mục `col=value` | https://spark.apache.org/docs/latest/sql-data-sources-parquet.html |
| Parquet: row group → column chunk → page; metadata ghi sau dữ liệu | https://parquet.apache.org/docs/concepts/ , https://parquet.apache.org/docs/file-format/ |
| ORC: columnar, type-aware, index, predicate pushdown bỏ qua stripe | https://orc.apache.org/docs/ |
| Avro: schema luôn đi kèm dữ liệu, file lưu schema, đọc bằng schema khác được (schema resolution) | https://avro.apache.org/docs/ , https://avro.apache.org/docs/1.12.0/specification/ |
| Trino: distributed query engine, coordinator + worker, connector/catalog, không phải OLTP database | https://trino.io/docs/current/overview/concepts.html , https://trino.io/docs/current/overview/use-cases.html |
| DuckDB: in-process, không có server, nhắm tới OLAP; đẩy filter và projection vào Parquet scan | https://duckdb.org/why_duckdb , https://duckdb.org/docs/stable/data/parquet/overview |

Không dùng: bài "Questioning the Lambda Architecture" (oreilly.com trả 403).

Kịch bản xuyên suốt (minh họa): cửa hàng đồ gia dụng ở Modeling, lưu sự kiện web (clickstream)
và dòng hàng trong data lake dạng Parquet trên object storage, khoảng 40 GB sự kiện mỗi ngày.
