"""Copied from specs/067-system-interview/incoming/spark/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): Apache Spark, a roadmap of topics with links.

Rewritten 2026-12-05 by Claude Opus 5.5: the earlier draft had duplicate links, an unsourced
"100x faster" claim and a reading under the length the spec asks for. Links point to the
"latest" docs, which served Spark 4.3.0 on 2026-12-05; each passed the checker.
"""

from system_content import bilingual, vi

G = "tool:spark"

S = "https://spark.apache.org/docs/latest"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{S}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Apache Spark"),
        "summary": bilingual(
            "Engine xử lý dữ liệu lớn: chia dữ liệu thành nhiều partition và chạy song song trên nhiều máy, bằng SQL, Python, Scala hay Java.",
            "An engine for large-scale data: it splits data into partitions and processes them in parallel across machines, from SQL, Python, Scala or Java.",
        ),
        "reading": bilingual(
            """
Spark dùng khi dữ liệu quá lớn cho một máy, hoặc một máy chạy quá lâu. Bạn viết phép biến đổi bằng DataFrame hoặc SQL. Spark lập kế hoạch chạy, chia việc thành nhiều task, rồi giao cho executor trên nhiều máy. Muốn job chạy nhanh, chủ yếu phải hiểu partition, shuffle và kế hoạch chạy. Trên Chalkline, Spark gần với mảng Processing và các pattern Data Value, Storage. Link trỏ tới tài liệu chính thức bản latest, hiện là Spark 4.
""",
            """
Use Spark when data is too big for one machine, or one machine takes too long. You write transformations with DataFrames or SQL; Spark plans the work, splits it into tasks and runs them on executors across machines. Most tuning comes down to partitions, shuffles and the query plan. On Chalkline it sits close to the Processing area and the Data Value and Storage patterns. Links point to the latest official docs, currently Spark 4.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Getting started",
                "summary": bilingual(
                    "Chạy thử Spark trên máy mình bằng `pyspark` hoặc `spark-shell`, đọc một file và đếm dòng. Đây là cách nhanh nhất để thấy DataFrame hoạt động.",
                    "Try Spark locally with `pyspark` or `spark-shell`: read a file and count rows. It is the quickest way to see DataFrames at work.",
                ),
                "links": [
                    link("Quick start", "quick-start.html", "tutorial"),
                    link("PySpark getting started", "api/python/getting_started/index.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Cluster architecture",
                "summary": bilingual(
                    "Driver chạy chương trình của bạn và chia việc thành task. Executor trên các máy worker chạy task đó. Cluster manager (standalone, YARN, Kubernetes) cấp tài nguyên cho chúng.",
                    "The driver runs your program and splits work into tasks; executors on worker machines run them; a cluster manager (standalone, YARN, Kubernetes) provides the resources.",
                ),
                "links": [
                    link("Cluster mode overview", "cluster-overview.html"),
                    link("Submitting applications", "submitting-applications.html"),
                ],
            },
            {
                "level": "Basic",
                "name": "DataFrames and Spark SQL",
                "summary": bilingual(
                    "DataFrame là bảng có schema, chia trên nhiều máy. Viết bằng API DataFrame hay bằng SQL thì đều đi qua cùng một bộ tối ưu, nên tốc độ như nhau.",
                    "A DataFrame is a table with a schema, spread across machines. The DataFrame API and SQL go through the same optimizer, so they perform the same.",
                ),
                "links": [
                    link("Spark SQL, DataFrames and Datasets guide", "sql-programming-guide.html"),
                    link("Getting started with Spark SQL", "sql-getting-started.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "RDDs, transformations and actions",
                "summary": bilingual(
                    "RDD là API cấp thấp nằm dưới DataFrame. Transformation như `filter`, `select` chỉ ghi lại kế hoạch. Đến khi gọi action như `count` hay `write` thì Spark mới thật sự chạy (lazy evaluation).",
                    "The RDD is the low-level API under DataFrames. Transformations such as `filter` and `select` only record a plan; Spark runs nothing until an action such as `count` or `write` (lazy evaluation).",
                ),
                "links": [
                    link("RDD programming guide", "rdd-programming-guide.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Data sources and file formats",
                "summary": bilingual(
                    "Đọc và ghi Parquet, ORC, JSON, CSV, JDBC. Parquet lưu theo cột và giữ schema, nên là lựa chọn mặc định. Ghi theo partition (`partitionBy`) để khi đọc có thể bỏ qua thư mục không cần.",
                    "Read and write Parquet, ORC, JSON, CSV and JDBC. Parquet is columnar and keeps the schema, so it is the usual default. Write with `partitionBy` so reads can skip folders.",
                ),
                "links": [
                    link("Data sources", "sql-data-sources.html"),
                    link("Parquet files", "sql-data-sources-parquet.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Partitions and shuffle",
                "summary": bilingual(
                    "Mỗi partition là một task. `groupBy`, `join` và `repartition` gây shuffle: dữ liệu được chuyển qua mạng giữa các executor. Shuffle thường là phần chậm nhất của một job.",
                    "Each partition is one task. `groupBy`, `join` and `repartition` cause a shuffle, moving data over the network between executors; it is usually the slowest part of a job.",
                ),
                "links": [
                    link("Shuffle operations (RDD guide)", "rdd-programming-guide.html#shuffle-operations"),
                    link("Tuning: level of parallelism", "tuning.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Caching and persistence",
                "summary": bilingual(
                    "Dùng `cache()` hoặc `persist()` khi một DataFrame được dùng lại nhiều lần, để khỏi tính lại từ đầu. Nhớ `unpersist()` khi xong, tránh chiếm bộ nhớ của executor.",
                    "`cache()` or `persist()` a DataFrame you reuse so it is not recomputed; `unpersist()` when done so it stops holding executor memory.",
                ),
                "links": [
                    link("RDD persistence", "rdd-programming-guide.html#rdd-persistence"),
                    link("Caching data (SQL performance tuning)", "sql-performance-tuning.html#caching-data"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Join strategies",
                "summary": bilingual(
                    "Hai bảng lớn thì Spark dùng sort-merge join: shuffle cả hai theo khóa rồi ghép. Một bảng nhỏ thì broadcast nó tới mọi executor, khỏi shuffle bảng lớn; Spark tự làm khi bảng dưới `spark.sql.autoBroadcastJoinThreshold`.",
                    "Two big tables use a sort-merge join: both are shuffled by key, then merged. With a small table, broadcast it to every executor and skip shuffling the big one; Spark does this under `spark.sql.autoBroadcastJoinThreshold`.",
                ),
                "links": [
                    link("Join strategy hints", "sql-ref-syntax-qry-select-hints.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Spark UI and query plans",
                "summary": bilingual(
                    "Spark UI cho xem job, stage, task, lượng shuffle và task chạy chậm. `EXPLAIN` in ra kế hoạch chạy, để biết Spark có lọc sớm, broadcast hay shuffle ở đâu.",
                    "The Spark UI shows jobs, stages, tasks, shuffle sizes and slow tasks. `EXPLAIN` prints the plan, so you can see whether Spark filters early, broadcasts or shuffles.",
                ),
                "links": [
                    link("Web UI", "web-ui.html"),
                    link("EXPLAIN", "sql-ref-syntax-qry-explain.html"),
                    link("Monitoring and instrumentation", "monitoring.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Adaptive Query Execution",
                "summary": bilingual(
                    "AQE (bật mặc định) sửa kế hoạch trong lúc chạy, dựa trên số liệu thật. Nó gộp các partition quá nhỏ sau shuffle, đổi sang broadcast join khi bảng hóa ra nhỏ, và tách partition bị lệch (skew).",
                    "AQE, on by default, re-plans during the run from real statistics: it coalesces tiny shuffle partitions, switches to broadcast joins when a side turns out small, and splits skewed partitions.",
                ),
                "links": [
                    link("Performance tuning: Adaptive Query Execution", "sql-performance-tuning.html#adaptive-query-execution"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Memory and configuration tuning",
                "summary": bilingual(
                    "Chọn số executor, số core và bộ nhớ cho từng executor. Hiểu cách Spark chia bộ nhớ giữa việc tính toán và cache. Lỗi out-of-memory và spill ra đĩa thường đến từ partition quá lớn.",
                    "Choose executor count, cores and memory; understand how Spark splits memory between execution and caching. Out-of-memory errors and disk spill usually come from partitions that are too big.",
                ),
                "links": [
                    link("Tuning Spark", "tuning.html#memory-management-overview"),
                    link("Configuration", "configuration.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Structured Streaming",
                "summary": bilingual(
                    "Viết job streaming bằng đúng API DataFrame. Spark chạy nó thành nhiều micro-batch nối tiếp. Checkpoint giúp job chạy tiếp đúng chỗ sau khi lỗi. Watermark quyết định chờ dữ liệu trễ tới bao lâu.",
                    "Write streaming jobs with the same DataFrame API; Spark runs them as a series of micro-batches. Checkpoints let a job resume after failure; watermarks decide how long to wait for late data.",
                ),
                "links": [
                    link("Structured Streaming programming guide", "streaming/index.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Running on Kubernetes and YARN",
                "summary": bilingual(
                    "Chạy production trên Kubernetes (mỗi executor một pod) hoặc YARN (cụm Hadoop). Dynamic allocation tự thêm bớt executor theo lượng việc.",
                    "Run production on Kubernetes (one pod per executor) or YARN (Hadoop clusters). Dynamic allocation adds and removes executors with the workload.",
                ),
                "links": [
                    link("Running on Kubernetes", "running-on-kubernetes.html"),
                    link("Running on YARN", "running-on-yarn.html"),
                    link("Dynamic resource allocation", "job-scheduling.html#dynamic-resource-allocation"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Spark Connect",
                "summary": bilingual(
                    "Spark Connect tách client khỏi driver. Ứng dụng Python nhỏ gửi kế hoạch query tới một Spark server ở xa, không cần chạy driver trong cùng tiến trình.",
                    "Spark Connect separates the client from the driver: a thin Python app sends query plans to a remote Spark server instead of running the driver in-process.",
                ),
                "links": [
                    link("Spark Connect overview", "spark-connect-overview.html"),
                ],
            },
        ],
    },
]

QUESTIONS = []
