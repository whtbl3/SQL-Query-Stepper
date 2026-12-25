import { hrefOf } from "../router";

export type IncidentCategory = "oom" | "skew" | "kafka" | "small-files" | "duplicates";

export interface IncidentDrill {
  id: string;
  category: IncidentCategory;
  severity: "P1" | "P2";
  level: "Middle" | "Senior";
  title: { vi: string; en: string };
  symptoms: { vi: string[]; en: string[] };
  snippet: string;
  question: { vi: string; en: string };
  options: { vi: string; en: string }[];
  correct: number;
  explanation: { vi: string; en: string };
  checklist: { vi: string[]; en: string[] };
  relatedHref: string;
  relatedLabel: { vi: string; en: string };
}

export interface LinkedSysDrill {
  id: string;
  category: IncidentCategory;
  title: { vi: string; en: string };
  level: "Junior" | "Middle" | "Senior";
  href: string;
}

export const INCIDENT_CATEGORIES: {
  id: IncidentCategory | "all";
  label: { vi: string; en: string };
}[] = [
  { id: "all", label: { vi: "Tất cả", en: "All" } },
  { id: "oom", label: { vi: "Spark OOM", en: "Spark OOM" } },
  { id: "skew", label: { vi: "Data Skew", en: "Data Skew" } },
  { id: "kafka", label: { vi: "Kafka Lag", en: "Kafka Lag" } },
  { id: "small-files", label: { vi: "Small Files", en: "Small Files" } },
  { id: "duplicates", label: { vi: "Trùng & Lệch số", en: "Duplicates & Drift" } },
];

export const INCIDENT_DRILLS: IncidentDrill[] = [
  {
    id: "spark-executor-oom",
    category: "oom",
    severity: "P1",
    level: "Senior",
    title: {
      vi: "Spark Executor OOM — Container killed by YARN/K8s (Exit 137)",
      en: "Spark Executor OOM — Container Killed (Exit 137)",
    },
    symptoms: {
      vi: [
        "Job ETL chạy ổn ở staging nhưng chết ở production với `ExecutorLostFailure (Exit code 137)`.",
        "Spark UI cho thấy Peak Execution Memory chạm trần và có Spill (Disk) hàng chục GB ở stage join.",
        "Một đoạn code dùng `broadcast(dim_users)` cho bảng đã phình lên 4.5 GB kèm Python UDF nặng.",
      ],
      en: [
        "ETL job passes staging but crashes in production with `ExecutorLostFailure (Exit code 137)`.",
        "Spark UI shows Peak Execution Memory maxed out with tens of GB spilling to disk at a join stage.",
        "Code forces `broadcast(dim_users)` on a table that grew to 4.5 GB alongside a heavy Python UDF.",
      ],
    },
    snippet: `ExecutorLostFailure (executor 14 exited caused by one of the running tasks)
Reason: Container killed by YARN for exceeding memory limits. 18.2 GB of 16 GB physical memory used.
Hint: broadcast hint on dim_users (4.5 GB compressed Parquet -> ~11 GB deserialized in JVM + Python worker)`,
    question: {
      vi: "Nguyên nhân gốc rễ nào gây ra Exit 137 và hướng xử lý dứt điểm nhất?",
      en: "What is the primary root cause of Exit 137 and the most reliable fix?",
    },
    options: [
      {
        vi: "Tăng `spark.sql.shuffle.partitions` từ 200 lên 2000 là đủ giải quyết broadcast OOM.",
        en: "Increasing `spark.sql.shuffle.partitions` from 200 to 2000 resolves the broadcast OOM.",
      },
      {
        vi: "Bảng `dim_users` quá lớn để broadcast (khi giải nén chiếm RAM cả JVM lẫn off-heap/Python worker) → bỏ hint `broadcast()`, dùng Sort-Merge Join với AQE, đồng thời thay Python UDF bằng hàm native Spark SQL và tăng `memoryOverhead` nếu cần.",
        en: "`dim_users` is far too large to broadcast (deserialized size blows past JVM + off-heap/Python memory) → remove `broadcast()`, switch to AQE Sort-Merge Join, replace the Python UDF with built-in Spark expressions, and size `memoryOverhead` properly.",
      },
      {
        vi: "Gọi `.cache()` lên bảng fact trước khi join để giảm bộ nhớ thực thi.",
        en: "Call `.cache()` on the fact table before the join to reduce execution memory.",
      },
      {
        vi: "Gọi `.collect()` về driver để lọc bớt bản ghi rồi phân phối lại.",
        en: "Call `.collect()` to the driver to filter records before redistributing.",
      },
    ],
    correct: 1,
    explanation: {
      vi: "Exit 137 là dấu hiệu OS/K8s/YARN giết container vì vượt tổng RAM (JVM heap + `memoryOverhead` cho Python worker & off-heap). File Parquet 4.5 GB khi giải nén thành HashMap trên từng executor có thể phình lên >10 GB, cộng thêm Python UDF chạy ngoài JVM khiến container vượt giới hạn ngay lập tức.",
      en: "Exit 137 means the OS/cluster manager OOM-killed the container for exceeding total memory (JVM heap + `memoryOverhead` for off-heap & Python workers). A 4.5 GB Parquet file expands to >10 GB as a deserialized hash map per executor, immediately exceeding limits.",
    },
    checklist: {
      vi: [
        "Gỡ `broadcast()` thủ công trên bảng lớn; để AQE tự quyết định dựa trên ngưỡng `autoBroadcastJoinThreshold`.",
        "Thay Python UDF bằng biểu thức `pyspark.sql.functions` (tránh serialize dữ liệu qua Python worker).",
        "Kiểm tra `spark.executor.memoryOverhead` (tối thiểu 10–20% hoặc cao hơn nếu bắt buộc dùng Python/Pandas UDF).",
        "Giảm kích thước mỗi partition (~128–256 MB) để hạn chế spill và GC pause.",
      ],
      en: [
        "Remove manual `broadcast()` hints on growing tables; let AQE choose join strategies dynamically.",
        "Replace Python UDFs with native `pyspark.sql.functions` to avoid off-JVM Python worker memory.",
        "Tune `spark.executor.memoryOverhead` when off-heap or Pandas UDF memory is required.",
        "Target ~128–256 MB per shuffle partition to minimize disk spill and GC pauses.",
      ],
    },
    relatedHref: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      sub: "shuffle-partition",
    }),
    relatedLabel: { vi: "Xem bài Shuffle & Partition", en: "Open Shuffle & Partition guide" },
  },
  {
    id: "spark-data-skew",
    category: "skew",
    severity: "P1",
    level: "Senior",
    title: {
      vi: "Spark Data Skew — 199/200 task xong trong 40s, 1 task treo 45 phút",
      en: "Spark Data Skew — 199/200 Tasks Done in 40s, 1 Task Stuck 45m",
    },
    symptoms: {
      vi: [
        "Stage join `events` với `users` trên `user_id` hoàn thành 99% rất nhanh rồi đứng yên ở task cuối cùng.",
        "Spark UI Summary Metrics: Median input 120 MB, Max input 48 GB (tập trung ở 1 partition duy nhất).",
        "35% lượng traffic đến từ khách chưa đăng nhập nên `user_id` mang giá trị `NULL` hoặc `0`.",
      ],
      en: [
        "Join stage between `events` and `users` on `user_id` reaches 99% quickly then stalls on 1 straggler task.",
        "Spark UI metrics: Median partition 120 MB, Max partition 48 GB on a single executor.",
        "35% of traffic is anonymous guests with `user_id = NULL` or default `0`.",
      ],
    },
    snippet: `Stage 12 (SortMergeJoin on user_id): 199/200 tasks succeeded
Duration:  Min 18s  |  Median 34s  |  75th 42s  |  Max 44.8 min (Task 147)
Input:     Min 95MB |  Median 118MB |  Max 48.3 GB (Spill Disk: 62 GB)`,
    question: {
      vi: "Cách xử lý chuẩn xác nhất cho trường hợp skew do `user_id` bị NULL / hot key là gì?",
      en: "What is the cleanest way to eliminate skew caused by NULL/default hot keys?",
    },
    options: [
      {
        vi: "Tăng số executor lên gấp đôi để task 147 chạy nhanh hơn.",
        en: "Double the number of executors so task 147 finishes faster.",
      },
      {
        vi: "Tách riêng dòng `user_id IS NULL / 0` khỏi phép join (hoặc gán salt ngẫu nhiên trước khi join rồi `UNION ALL` lại); với hot key thật có giá trị, bật AQE Skew Join (`spark.sql.adaptive.skewJoin.enabled=true`) hoặc áp dụng key salting.",
        en: "Split `user_id IS NULL / 0` rows out of the join (or salt them) and `UNION ALL` back; for real business hot keys, enable AQE Skew Join (`spark.sql.adaptive.skewJoin.enabled=true`) or apply explicit key salting.",
      },
      {
        vi: "Chạy `.repartition(400, col('user_id'))` trước khi join.",
        en: "Run `.repartition(400, col('user_id'))` right before the join.",
      },
      {
        vi: "Đổi định dạng file nguồn từ Parquet sang CSV để chia nhỏ dòng đều hơn.",
        en: "Convert source files from Parquet to CSV for more uniform row splitting.",
      },
    ],
    correct: 1,
    explanation: {
      vi: "Thêm executor hay `repartition` theo `user_id` đều vô ích vì hash của cùng 1 key (`0` hoặc `NULL`) luôn rơi vào đúng 1 partition. Tách các dòng không cần match (guest/null) khỏi phép join loại bỏ ngay 48 GB vô nghĩa; với hot key thật, bật AQE skew join hoặc salting (nhân bản key nhỏ + thêm suffix `0..N` vào key lớn) sẽ chia đều tải ra nhiều task.",
      en: "Adding executors or repartitioning by `user_id` never fixes skew because identical keys always hash to the exact same partition. Separating unmatched null/default rows eliminates wasted shuffle immediately, while AQE skew join or key salting spreads genuine hot keys across multiple tasks.",
    },
    checklist: {
      vi: [
        "Kiểm tra top-N tần suất của join key trước khi tối ưu (`GROUP BY key ORDER BY count DESC LIMIT 10`).",
        "Tách riêng key `NULL` / default không cần join rồi `UNION ALL` sau.",
        "Bật `spark.sql.adaptive.enabled=true` và `spark.sql.adaptive.skewJoin.enabled=true`.",
        "Áp dụng Salting (ví dụ 10–50 bucket) cho `GROUP BY` hai pha hoặc join không hỗ trợ AQE.",
      ],
      en: [
        "Profile top-N key frequencies (`GROUP BY key ORDER BY count DESC LIMIT 10`).",
        "Filter out `NULL`/placeholder keys before the join and `UNION ALL` afterward.",
        "Enable `spark.sql.adaptive.enabled` and `spark.sql.adaptive.skewJoin.enabled`.",
        "Use two-phase salted aggregation or salted joins when AQE cannot split the skew.",
      ],
    },
    relatedHref: hrefOf({
      name: "system",
      section: "pattern",
      item: "observability",
      tab: "questions",
      q: "sys-obs-skew-stage",
    }),
    relatedLabel: { vi: "Làm bài đọc dấu hiệu Skew", en: "Practice Skew detection question" },
  },
  {
    id: "kafka-consumer-lag",
    category: "kafka",
    severity: "P1",
    level: "Senior",
    title: {
      vi: "Kafka Consumer Lag tăng vọt & Rebalance Storm giờ cao điểm",
      en: "Kafka Consumer Lag Spike & Rebalance Storm at Peak",
    },
    symptoms: {
      vi: [
        "Consumer lag tăng từ 2.000 lên 3.5 triệu message trong 20 phút, dashboard real-time trễ gần 1 giờ.",
        "Log consumer liên tục báo `Revoking previously assigned partitions` mỗi 5 phút dù không có deploy mới.",
        "Topic có 12 partition nhưng team vừa scale lên 24 consumer pods; mỗi batch 500 message gọi synchronous HTTP/DB mất ~6 phút.",
      ],
      en: [
        "Consumer lag jumps from 2k to 3.5M messages in 20 minutes; real-time dashboard falls 1 hour behind.",
        "Consumer logs repeatedly print `Revoking previously assigned partitions` every 5 minutes without deployments.",
        "Topic has 12 partitions while the team scaled to 24 consumer pods; each 500-record batch takes ~6 minutes of synchronous DB calls.",
      ],
    },
    snippet: `WARN ConsumerCoordinator: poll() was not called within max.poll.interval.ms (300000 ms).
Leaving group -> triggering rebalance across 24 members (12 partitions: 12 consumers IDLE).
Result: uncommitted offsets reprocessed -> duplicate writes + worsening lag`,
    question: {
      vi: "Tại sao scale lên 24 pods không giảm lag mà còn gây bão rebalance, và cần sửa gì trước tiên?",
      en: "Why did scaling to 24 pods fail to reduce lag and trigger a rebalance storm, and what fixes it?",
    },
    options: [
      {
        vi: "12 partition chỉ dùng tối đa 12 consumer hoạt động (12 pod thừa ngồi chờ), còn thời gian xử lý 1 batch (~6 phút) vượt `max.poll.interval.ms` (5 phút) khiến broker đá consumer ra khỏi group liên tục → giảm `max.poll.records`, tối ưu ghi batch/async xuống sink, đảm bảo sink idempotent và chỉ tăng partition nếu throughput mỗi partition đã bão hòa.",
        en: "12 partitions cap active consumers at 12 (leaving 12 idle), and 6-minute batch processing exceeds `max.poll.interval.ms` (5m), kicking consumers out and looping rebalances → lower `max.poll.records`, batch/optimize sink writes, make writes idempotent, and increase partitions only if per-partition throughput is saturated.",
      },
      {
        vi: "Bật `enable.auto.commit=true` mỗi 1 giây để offset luôn tiến lên trước khi xử lý xong.",
        en: "Enable `enable.auto.commit=true` every 1 second so offsets advance before processing finishes.",
      },
      {
        vi: "Tăng số consumer lên 48 pod để chia tải nhiều hơn.",
        en: "Scale consumer pods to 48 to distribute work further.",
      },
      {
        vi: "Giảm `retention.ms` của topic xuống 10 phút để xóa bớt message tồn đọng.",
        en: "Lower topic `retention.ms` to 10 minutes to drop backlog messages.",
      },
    ],
    correct: 0,
    explanation: {
      vi: "Trong cùng một consumer group, mỗi partition chỉ gán cho tối đa 1 consumer nên 24 pod trên 12 partition lãng phí 12 pod. Quan trọng hơn, xử lý batch chậm hơn `max.poll.interval.ms` khiến consumer bị coi là chết → rebalance liên tục → đọc lại batch cũ chưa commit → lag càng tăng. Bật auto-commit sớm lại gây mất dữ liệu (at-most-once).",
      en: "Within one consumer group, at most one consumer reads a partition (so 24 pods for 12 partitions leaves 12 idle). Worse, batch duration exceeding `max.poll.interval.ms` evicts the consumer, triggering endless rebalances and reprocessing. Blindly enabling auto-commit causes silent data loss.",
    },
    checklist: {
      vi: [
        "Giảm `max.poll.records` (ví dụ 500 → 50) sao cho thời gian xử lý mỗi poll luôn nhỏ hơn rõ rệt `max.poll.interval.ms`.",
        "Gom ghi sink theo bulk upsert thay vì gọi từng dòng 1-1.",
        "Giữ số consumer ≤ số partition; nếu vẫn chạm trần CPU/IO mới tăng partition (lưu ý ảnh hưởng key ordering).",
        "Dùng CooperativeStickyAssignor để giảm stop-the-world khi rebalance.",
      ],
      en: [
        "Lower `max.poll.records` so worst-case batch duration stays well below `max.poll.interval.ms`.",
        "Replace per-record sink writes with bulk idempotent upserts.",
        "Match active consumers to partition count; only expand partitions carefully (watch key-ordering).",
        "Use `CooperativeStickyAssignor` to minimize stop-the-world rebalances.",
      ],
    },
    relatedHref: hrefOf({
      name: "system",
      section: "pattern",
      item: "observability",
      sub: "lag-detector",
    }),
    relatedLabel: { vi: "Xem pattern Lag Detector", en: "Open Lag Detector pattern" },
  },
  {
    id: "small-files-lakehouse",
    category: "small-files",
    severity: "P2",
    level: "Middle",
    title: {
      vi: "Small Files Explosion — 65.000 file Parquet ~80 KB trên S3 / Iceberg",
      en: "Small Files Explosion — 65,000 Tiny 80 KB Parquet Files on S3 / Iceberg",
    },
    symptoms: {
      vi: [
        "Pipeline streaming ghi micro-batch mỗi 30 giây vào bảng Iceberg/Parquet phân vùng theo `(dt, country, device_type)`.",
        "Truy vấn tổng hợp 7 ngày (~12 GB dữ liệu) trên Trino/Spark mất tới 9 phút, phần lớn thời gian nằm ở Planning & S3 GET.",
        "Chi phí S3 LIST/GET tăng đột biến dù dung lượng lưu trữ không đổi.",
      ],
      en: [
        "A 30-second micro-batch stream writes to an Iceberg/Parquet table partitioned by `(dt, country, device_type)`.",
        "A 7-day query over just ~12 GB takes 9 minutes in Trino/Spark, mostly spent in query planning & S3 GETs.",
        "S3 LIST/GET API costs surge even though total stored bytes barely changed.",
      ],
    },
    snippet: `Table: lakehouse.clickstream_events (last 7 days = 11.8 GB total)
File count: 68,420 Parquet files  |  Avg file size: 176 KB  |  Min: 9 KB
Query time: 542s (Planning & S3 metadata open: 410s | Actual scan: 132s)`,
    question: {
      vi: "Giải pháp bền vững nhất để xử lý tận gốc vấn đề Small Files mà vẫn giữ query nhanh là gì?",
      en: "What is the most sustainable fix for Small Files while keeping analytics fast?",
    },
    options: [
      {
        vi: "Xóa ngay tất cả file cũ trên S3 bằng `aws s3 rm` trong khi job streaming đang chạy.",
        en: "Delete old files directly on S3 with `aws s3 rm` while the streaming job is running.",
      },
      {
        vi: "Giảm độ mịn partition (chỉ partition theo `dt`, đưa `country`/`device_type` vào sort order / clustering), tăng chu kỳ ghi micro-batch hợp lý và chạy định kỳ `rewrite_data_files` (compaction) gom file về 128–512 MB + `expire_snapshots` an toàn.",
        en: "Coarsen partitioning (partition by `dt` only; sort/cluster by `country`/`device_type`), tune write intervals, and schedule Iceberg `rewrite_data_files` compaction to 128–512 MB files plus safe `expire_snapshots`.",
      },
      {
        vi: "Tắt nén Snappy/Zstd để mỗi file phình to hơn cho đạt ngưỡng 128 MB.",
        en: "Disable Snappy/Zstd compression so files grow closer to 128 MB.",
      },
      {
        vi: "Tăng thêm cột `hour` và `minute` vào partition key để prune kỹ hơn.",
        en: "Add `hour` and `minute` to the partition key for finer pruning.",
      },
    ],
    correct: 1,
    explanation: {
      vi: "Over-partitioning `(dt, country, device_type)` kết hợp micro-batch 30s nhân số file lên theo tích Descartes. Không bao giờ tự `s3 rm` file của bảng Iceberg/Delta vì sẽ hỏng snapshot đang đọc. Đưa partition về hạt thô hơn (`dt`), tận dụng file-level min/max stats (sort/Z-order) và chạy Compaction + Expire Snapshots định kỳ giải quyết dứt điểm.",
      en: "Over-partitioning by `(dt, country, device_type)` combined with 30s micro-batches multiplies file count combinatorially. Never raw-delete files under an Iceberg/Delta table (it corrupts active snapshots). Coarsen partition granularity, sort/cluster inside partitions, and run periodic compaction + snapshot expiration.",
    },
    checklist: {
      vi: [
        "Giữ mỗi partition có kích thước thực tế đủ lớn (thường vài trăm MB đến vài GB), tránh partition theo cột high-cardinality.",
        "Đặt lịch chạy `CALL system.rewrite_data_files(...)` (Iceberg) hoặc `OPTIMIZE` (Delta) gom về 128–512 MB.",
        "Chạy `expire_snapshots` + `remove_orphan_files` sau ngưỡng retention thay vì xóa file trực tiếp trên S3.",
        "Kết hợp sắp xếp theo cột lọc phổ biến (`country`, `event_ts`) để tận dụng Parquet row-group pruning.",
      ],
      en: [
        "Avoid high-cardinality partition columns; keep partition sizes healthy.",
        "Schedule `rewrite_data_files` (Iceberg) or `OPTIMIZE` (Delta) targeting 128–512 MB files.",
        "Clean old files only via `expire_snapshots` / `VACUUM` respecting active readers.",
        "Sort/cluster files on common filter columns to maximize Parquet min/max pruning.",
      ],
    },
    relatedHref: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-ff-3",
    }),
    relatedLabel: { vi: "Làm bài về Small Parquet Files", en: "Practice Small Files question" },
  },
  {
    id: "acid-table-duplicates",
    category: "duplicates",
    severity: "P1",
    level: "Middle",
    title: {
      vi: "Bảng Delta / Iceberg có ACID Transaction nhưng doanh thu vẫn bị nhân đôi",
      en: "ACID Delta / Iceberg Table Still Shows Doubled Revenue After Retry",
    },
    symptoms: {
      vi: [
        "DAG Airflow chạy lúc 02:00 bị timeout ở bước thông báo cuối cùng sau khi job Spark đã ghi xong bảng `fact_orders`.",
        "Airflow tự động retry toàn bộ task ETL lần 2; cả 2 lần ghi đều commit thành công trên Delta/Iceberg.",
        "Sáng ra báo cáo doanh thu ngày hôm qua tăng đúng gấp 2 lần.",
      ],
      en: [
        "The 02:00 Airflow DAG timed out on a final notification step after Spark had already committed to `fact_orders`.",
        "Airflow retried the ETL task; both runs committed cleanly on the ACID table.",
        "By morning, yesterday's revenue dashboard doubled exactly 2x.",
      ],
    },
    snippet: `# Task code executed twice on Airflow retry:
daily_orders_df.write.format("iceberg").mode("append").saveAsTable("mart.fact_orders")
# Commit #412: +1,420,810 rows (succeeded)
# Commit #413 (retry): +1,420,810 rows (also succeeded!)`,
    question: {
      vi: "Vì sao ACID transaction của Delta/Iceberg không ngăn được dữ liệu trùng và cách sửa đúng là gì?",
      en: "Why didn't Delta/Iceberg ACID transactions prevent duplicate rows, and what is the proper fix?",
    },
    options: [
      {
        vi: "ACID chỉ đảm bảo mỗi lần commit là nguyên tử (all-or-nothing), không tự chống việc chạy `append` 2 lần cho cùng khoảng thời gian → đổi sang ghi Idempotent bằng `replaceWhere` / Dynamic Partition Overwrite theo `order_date` hoặc `MERGE INTO` theo `order_id`.",
        en: "ACID guarantees each commit is atomic (all-or-nothing), not that two `append` calls are deduplicated → switch to idempotent writes using `replaceWhere` / partition overwrite for `order_date` or `MERGE INTO` on `order_id`.",
      },
      {
        vi: "Tắt retry trên Airflow DAG để task không bao giờ chạy lần 2.",
        en: "Disable Airflow retries so the task can never run twice.",
      },
      {
        vi: "Thêm `DISTINCT` vào tất cả truy vấn BI đọc từ bảng `fact_orders`.",
        en: "Add `DISTINCT` to every downstream BI query reading `fact_orders`.",
      },
      {
        vi: "Đổi định dạng từ Iceberg sang JSON trên S3.",
        en: "Switch table format from Iceberg to raw JSON on S3.",
      },
    ],
    correct: 0,
    explanation: {
      vi: "Đây là bẫy kinh điển trong phỏng vấn DE: ACID transaction ngăn partial-write khi crash giữa chừng, nhưng hai lần `mode('append')` là hai transaction hợp lệ độc lập nhau. Pipeline muốn an toàn khi retry hoặc backfill bắt buộc phải thiết kế ghi idempotent (`replaceWhere` / overwrite đúng partition ngày, hoặc `MERGE INTO` theo khóa chính).",
      en: "Classic DE interview trap: ACID prevents torn/partial writes, but two `append` retries are two valid independent commits. Safe retries and backfills require idempotent writes: scoped partition overwrite (`replaceWhere` / `overwritePartitions`) or `MERGE INTO` on a business key.",
    },
    checklist: {
      vi: [
        "Thay `mode('append')` bằng `overwritePartitions()` / `replaceWhere` theo đúng phân vùng ngày đang chạy.",
        "Nếu dữ liệu có update trễ xuyên nhiều ngày, dùng `MERGE INTO` kèm bước khử trùng input trước khi merge.",
        "Thêm bài kiểm tra Data Quality (Audit-Write-Audit-Publish) kiểm tra `COUNT(*) == COUNT(DISTINCT order_id)` trước khi publish.",
        "Tách task gửi Slack/email thông báo khỏi task ghi dữ liệu nặng trong Airflow.",
      ],
      en: [
        "Replace blind `append` with scoped partition overwrite (`replaceWhere` / `overwritePartitions`).",
        "Use deduplicated `MERGE INTO` when late updates span multiple partitions.",
        "Enforce uniqueness checks (WAP / Audit-Write-Audit-Publish) before exposing data.",
        "Decouple notification tasks from heavy write tasks in Airflow DAGs.",
      ],
    },
    relatedHref: hrefOf({
      name: "system",
      section: "pattern",
      item: "idempotency",
      tab: "questions",
      q: "sys-tx-not-idempotent",
    }),
    relatedLabel: { vi: "Làm bài Delta ACID vẫn trùng", en: "Practice ACID duplicates question" },
  },
];

export const LINKED_SYS_DRILLS: LinkedSysDrill[] = [
  {
    id: "sys-bt-multi-slow-job",
    category: "oom",
    level: "Middle",
    title: { vi: "Vì sao job Spark chậm bất thường?", en: "Why is this Spark job slow?" },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-multi-slow-job",
    }),
  },
  {
    id: "sys-bt-mr-2",
    category: "oom",
    level: "Middle",
    title: {
      vi: "Thêm count() làm job Spark chậm gấp ba",
      en: "Adding count() tripled Spark job runtime",
    },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-mr-2",
    }),
  },
  {
    id: "sys-bt-sh-1",
    category: "oom",
    level: "Junior",
    title: {
      vi: "Join bảng lớn với bảng sản phẩm nhỏ bị shuffle nặng",
      en: "Unnecessary shuffle when joining small product table",
    },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-sh-1",
    }),
  },
  {
    id: "sys-dv-da-skew",
    category: "skew",
    level: "Senior",
    title: {
      vi: "Một khóa làm chậm toàn bộ job tổng hợp",
      en: "One hot key stalling distributed aggregation",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "data-value",
      tab: "questions",
      q: "sys-dv-da-skew",
    }),
  },
  {
    id: "sys-obs-skew-stage",
    category: "skew",
    level: "Senior",
    title: {
      vi: "Đọc dấu hiệu lệch tải (skew) trên Spark stage",
      en: "Spotting skew signals in Spark stage metrics",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "observability",
      tab: "questions",
      q: "sys-obs-skew-stage",
    }),
  },
  {
    id: "sys-obs-lag-commit",
    category: "kafka",
    level: "Middle",
    title: {
      vi: "Offset đã commit nhưng dữ liệu đích vẫn trễ",
      en: "Committed offset does not reflect sink lag",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "observability",
      tab: "questions",
      q: "sys-obs-lag-commit",
    }),
  },
  {
    id: "sys-obs-lag-isolation",
    category: "kafka",
    level: "Senior",
    title: {
      vi: "Đo Kafka lag sai do lệch isolation level",
      en: "Measuring Kafka lag across isolation levels",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "observability",
      tab: "questions",
      q: "sys-obs-lag-isolation",
    }),
  },
  {
    id: "sys-bt-ff-3",
    category: "small-files",
    level: "Senior",
    title: {
      vi: "Hàng chục nghìn file Parquet nhỏ làm chậm query",
      en: "Tens of thousands of small Parquet files",
    },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-ff-3",
    }),
  },
  {
    id: "sys-co-snapshots",
    category: "small-files",
    level: "Middle",
    title: {
      vi: "Compaction khi file cũ vẫn cần cho snapshot đang đọc",
      en: "Compaction while old files remain in active snapshots",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "ingestion",
      tab: "questions",
      q: "sys-co-snapshots",
    }),
  },
  {
    id: "sys-tx-not-idempotent",
    category: "duplicates",
    level: "Middle",
    title: {
      vi: "Bảng Delta có transaction mà dữ liệu vẫn trùng",
      en: "Delta table with ACID transactions still has duplicates",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "idempotency",
      tab: "questions",
      q: "sys-tx-not-idempotent",
    }),
  },
  {
    id: "sys-cdc-recovery",
    category: "duplicates",
    level: "Senior",
    title: {
      vi: "Phục hồi CDC khi Debezium connector dừng đột ngột",
      en: "Recovering CDC after a connector crash",
    },
    href: hrefOf({
      name: "system",
      section: "pattern",
      item: "ingestion",
      tab: "questions",
      q: "sys-cdc-recovery",
    }),
  },
  {
    id: "sys-sv-multi-numbers-differ",
    category: "duplicates",
    level: "Middle",
    title: {
      vi: "Vì sao hai dashboard báo hai con số doanh thu khác nhau?",
      en: "Why two dashboards disagree on revenue",
    },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "serving",
      tab: "questions",
      q: "sys-sv-multi-numbers-differ",
    }),
  },
];
