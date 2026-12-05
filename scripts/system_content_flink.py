"""Copied from specs/067-system-interview/incoming/flink/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): Apache Flink, a roadmap of topics with links.

Written 2026-12-05 by Claude Opus 5.5. Links use the release-2.3 docs, the version
flink-docs-stable pointed to on 2026-12-05; page paths were taken from that site's navigation and
every link passed the checker.
"""

from system_content import bilingual, vi

G = "tool:flink"

F = "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{F}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Apache Flink"),
        "summary": bilingual(
            "Engine xử lý stream có state: đọc event liên tục, tính theo event time và window, khôi phục đúng chỗ sau lỗi nhờ checkpoint.",
            "A stateful stream processing engine: it reads events continuously, computes by event time and window, and recovers exactly where it was after a failure thanks to checkpoints.",
        ),
        "reading": bilingual(
            """
Flink chạy job không bao giờ dừng: đọc event từ Kafka hay CDC, tính toán, rồi ghi ra nơi khác. Điểm mạnh của nó là giữ state lớn (đếm, join, gom theo khóa) và vẫn đúng khi event đến trễ hoặc máy hỏng. Viết job bằng DataStream API hoặc bằng SQL. Trên Chalkline, Flink gần với mảng Streaming và các pattern Error Management, Idempotency, Data Flow. Các mục dưới đây đi từ khái niệm tới vận hành.
""",
            """
Flink runs jobs that never stop: read events from Kafka or CDC, compute, write elsewhere. Its strength is keeping large state (counts, joins, per-key aggregates) correct even when events arrive late or machines fail. Write jobs with the DataStream API or SQL. On Chalkline it sits close to the Streaming area and the Error Management, Idempotency and Data Flow patterns. The topics below go from concepts to operations.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Architecture",
                "summary": bilingual(
                    "JobManager lập kế hoạch và điều phối job. TaskManager chạy các task, mỗi máy có nhiều slot. Một job là đồ thị các operator chạy song song theo parallelism.",
                    "The JobManager plans and coordinates jobs; TaskManagers run the tasks in slots. A job is a graph of operators running in parallel.",
                ),
                "links": [
                    link("Flink architecture", "concepts/flink-architecture/"),
                    link("Learn Flink: overview", "learn-flink/overview/", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "DataStream API",
                "summary": bilingual(
                    "Viết job bằng Java hoặc Python: source đọc dữ liệu, các phép `map`, `filter`, `keyBy` biến đổi, rồi sink ghi kết quả. `keyBy` chia stream theo khóa, để mỗi khóa có state riêng.",
                    "Write jobs in Java or Python: a source reads data, `map`, `filter` and `keyBy` transform it, a sink writes results. `keyBy` splits the stream by key so each key has its own state.",
                ),
                "links": [
                    link("DataStream API overview", "dev/datastream/overview/"),
                    link("Learn Flink: intro to the DataStream API", "learn-flink/datastream_api/", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Flink SQL and Table API",
                "summary": bilingual(
                    "Viết job streaming bằng SQL. Flink coi stream là một bảng thay đổi liên tục (dynamic table), và câu query chạy mãi, cập nhật kết quả khi có event mới.",
                    "Write streaming jobs in SQL. Flink treats a stream as a continuously changing table (dynamic table), and the query keeps running, updating results as events arrive.",
                ),
                "links": [
                    link("SQL overview", "sql/overview/"),
                    link("Dynamic tables", "concepts/sql-table-concepts/dynamic_tables/"),
                    link("SQL quickstart", "getting-started/quickstart-sql/", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Event time and watermarks",
                "summary": bilingual(
                    "Event time là lúc sự kiện xảy ra, khác với lúc Flink nhận được nó. Watermark báo rằng event cũ hơn mốc này coi như đã về hết, nên window có thể đóng dù một số event đến trễ.",
                    "Event time is when something happened, not when Flink received it. A watermark says events older than this point have arrived, so windows can close even with late events.",
                ),
                "links": [
                    link("Timely stream processing", "concepts/time/"),
                    link("Generating watermarks", "dev/datastream/event-time/generating_watermarks/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Windows",
                "summary": bilingual(
                    "Gom event theo khoảng thời gian: tumbling (khung cố định không chồng nhau), sliding (khung trượt, có chồng), session (đóng khi ngừng hoạt động một lúc). Event đến quá trễ có thể bỏ hoặc đưa ra side output.",
                    "Group events by time: tumbling (fixed, non-overlapping), sliding (overlapping), session (closes after a gap). Events that are too late can be dropped or sent to a side output.",
                ),
                "links": [
                    link("Windows (DataStream)", "dev/datastream/operators/windows/"),
                    link("Window table-valued functions (SQL)", "sql/reference/queries/window-tvf/"),
                    link("Window aggregation (SQL)", "sql/reference/queries/window-agg/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "State",
                "summary": bilingual(
                    "Operator nhớ dữ liệu giữa các event: tổng theo khách, event trước đó, phần đang chờ join. State gắn với khóa và có thể đặt TTL để tự xóa khi hết hạn.",
                    "Operators remember data between events: per-customer totals, the previous event, the side of a join that is waiting. State is per key and can have a TTL.",
                ),
                "links": [
                    link("Stateful stream processing", "concepts/stateful-stream-processing/"),
                    link("Working with state", "dev/datastream/fault-tolerance/state/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Checkpoints",
                "summary": bilingual(
                    "Định kỳ Flink chụp state của mọi operator cùng vị trí đọc nguồn và lưu ra storage bền. Khi lỗi, job quay về checkpoint gần nhất và đọc lại từ vị trí đó, nên state không bị đếm sai.",
                    "Flink periodically snapshots every operator's state together with source positions to durable storage. On failure it rolls back to the last checkpoint and replays from there, so state is not double-counted.",
                ),
                "links": [
                    link("Checkpointing", "dev/datastream/fault-tolerance/checkpointing/"),
                    link("Checkpoints", "ops/state/checkpoints/"),
                    link("Learn Flink: fault tolerance", "learn-flink/fault_tolerance/", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Connectors: Kafka and files",
                "summary": bilingual(
                    "Connector đọc và ghi Kafka, file trên S3, JDBC, Iceberg và nhiều hệ thống khác. Kafka source lưu offset vào checkpoint, nên đọc lại đúng chỗ khi khôi phục.",
                    "Connectors read and write Kafka, files on S3, JDBC, Iceberg and more. The Kafka source stores offsets in checkpoints, so recovery resumes at the right place.",
                ),
                "links": [
                    link("Apache Kafka connector", "connectors/datastream/kafka/"),
                    link("FileSystem connector", "connectors/datastream/filesystem/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Exactly-once sinks",
                "summary": bilingual(
                    "Checkpoint chỉ bảo vệ state bên trong Flink. Muốn đầu ra cũng không trùng, sink phải ghi trong transaction và commit khi checkpoint xong (two-phase commit), như Kafka sink với `EXACTLY_ONCE`. Nếu không, sink phải ghi idempotent.",
                    "Checkpoints protect Flink's internal state only. For output without duplicates the sink must write in a transaction committed on checkpoint (two-phase commit), like the Kafka sink with `EXACTLY_ONCE`, or write idempotently.",
                ),
                "links": [
                    link("Kafka sink fault tolerance", "connectors/datastream/kafka/#fault-tolerance"),
                    {
                        "title": "An overview of end-to-end exactly-once processing in Apache Flink",
                        "url": "https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/",
                        "type": "blog",
                    },
                ],
            },
            {
                "level": "Advanced",
                "name": "Savepoints and upgrades",
                "summary": bilingual(
                    "Savepoint là bản chụp state do người vận hành chủ động tạo, để dừng job, sửa code hay đổi parallelism rồi chạy tiếp mà không mất state. Checkpoint thì do Flink tự quản lý để khôi phục khi lỗi.",
                    "A savepoint is a state snapshot you trigger on purpose, to stop a job, change code or parallelism and resume without losing state. Checkpoints are managed by Flink for failure recovery.",
                ),
                "links": [
                    link("Savepoints", "ops/state/savepoints/"),
                    link("Checkpoints vs. savepoints", "ops/state/checkpoints_vs_savepoints/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "State backends and large state",
                "summary": bilingual(
                    "State backend quyết định state nằm ở đâu: trên heap bộ nhớ, trên RocksDB ở đĩa local, hoặc ở storage ngoài với ForSt (disaggregated state, Flink 2.x). State càng lớn thì checkpoint càng cần tinh chỉnh.",
                    "The state backend decides where state lives: on the heap, in RocksDB on local disk, or in external storage with ForSt (disaggregated state, Flink 2.x). Bigger state needs checkpoint tuning.",
                ),
                "links": [
                    link("State backends", "ops/state/state_backends/"),
                    link("Disaggregated state management", "ops/state/disaggregated_state/"),
                    link("Tuning checkpoints and large state", "ops/state/large_state_tuning/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Backpressure and monitoring",
                "summary": bilingual(
                    "Khi một operator chậm, các operator phía trước bị chặn lại (backpressure). Checkpoint cũng chậm theo. Theo dõi metric về độ trễ, backpressure và thời gian checkpoint để biết job còn theo kịp hay không.",
                    "When an operator is slow, upstream operators are held back (backpressure) and checkpoints slow down too. Watch latency, backpressure and checkpoint duration metrics.",
                ),
                "links": [
                    link("Checkpointing under backpressure", "ops/state/checkpointing_under_backpressure/"),
                    link("Metrics", "ops/metrics/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Deployment and scaling",
                "summary": bilingual(
                    "Chạy trên Kubernetes, YARN hoặc cluster standalone. Elastic scaling đổi parallelism của job đang chạy theo tài nguyên, không cần tự tạo savepoint rồi chạy lại.",
                    "Run on Kubernetes, YARN or a standalone cluster. Elastic scaling changes a running job's parallelism with the available resources.",
                ),
                "links": [
                    link("Deployment overview", "deployment/overview/"),
                    link("Native Kubernetes", "deployment/resource-providers/native_kubernetes/"),
                    link("Elastic scaling", "deployment/elastic_scaling/"),
                ],
            },
        ],
    },
]

QUESTIONS = []
