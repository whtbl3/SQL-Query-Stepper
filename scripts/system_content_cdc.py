"""Copied from specs/067-system-interview/incoming/cdc/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): change data capture with Debezium, a roadmap of topics.

Written 2026-12-05 by Claude Opus 5.5. Links use debezium.io/documentation/reference/stable,
which served Debezium 3.7 on 2026-12-05. Anchors were checked against the page ids and every link
passed the checker.
"""

from system_content import bilingual, vi

G = "tool:cdc"

D = "https://debezium.io/documentation/reference/stable"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{D}/{path}", "type": kind}


PG = "connectors/postgresql.html"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("CDC (Debezium)"),
        "summary": bilingual(
            "Đọc log giao dịch của database để biến mỗi INSERT, UPDATE, DELETE thành một event, không phải query lại bảng.",
            "Read a database's transaction log to turn every INSERT, UPDATE and DELETE into an event, without querying the tables.",
        ),
        "reading": bilingual(
            """
CDC (change data capture) đưa mọi thay đổi của database bán hàng sang nơi khác gần như ngay lập tức. Cách làm là đọc log mà database vốn đã ghi, như WAL của PostgreSQL hay binlog của MySQL. Debezium là bộ connector mã nguồn mở làm việc này, thường chạy trên Kafka Connect. Trên Chalkline, CDC gần với mảng Ingestion và các pattern Change Data Capture, Idempotency. Các mục dưới đây đi từ khái niệm tới vận hành.
""",
            """
CDC (change data capture) moves every change in an operational database elsewhere almost immediately, by reading the log the database already writes, such as PostgreSQL's WAL or MySQL's binlog. Debezium is the open-source set of connectors that does this, usually on Kafka Connect. On Chalkline it sits close to the Ingestion area and the Change Data Capture and Idempotency patterns. The topics below go from concepts to operations.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Log-based CDC",
                "summary": bilingual(
                    "So với query định kỳ (`WHERE updated_at > ...`), đọc log bắt được mọi thay đổi kể cả DELETE, có độ trễ chỉ vài millisecond với MySQL hay PostgreSQL, và không bắt database quét bảng.",
                    "Compared with polling (`WHERE updated_at > ...`), reading the log catches every change including deletes, with millisecond delay on MySQL or PostgreSQL, and no table scans.",
                ),
                "links": [
                    link("Debezium features", "features.html"),
                ],
            },
            {
                "level": "Basic",
                "name": "Debezium architecture",
                "summary": bilingual(
                    "Mỗi connector đọc log của một loại database và ghi event vào Kafka, thường là mỗi bảng một topic. Có thể chạy trên Kafka Connect, Debezium Server (gửi tới Kinesis, Pub/Sub…) hoặc nhúng vào ứng dụng Java.",
                    "Each connector reads one database's log and writes events to Kafka, usually one topic per table. Run it on Kafka Connect, Debezium Server (to Kinesis, Pub/Sub…) or embedded in a Java app.",
                ),
                "links": [
                    link("Debezium architecture", "architecture.html"),
                    link("Tutorial", "tutorial.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Change events",
                "summary": bilingual(
                    "Mỗi event có key là khóa chính của dòng, và value chứa `before`, `after`, `op` (c, u, d, r) cùng thông tin nguồn như LSN và thời điểm commit. Hiểu cấu trúc này thì mới ghi xuống đích cho đúng.",
                    "Each event has the row's primary key as its key, and a value with `before`, `after`, `op` (c, u, d, r) and source metadata such as the LSN and commit time. You need this to write it correctly downstream.",
                ),
                "links": [
                    link("PostgreSQL connector: data change events", f"{PG}#postgresql-events"),
                    link("Change event keys", f"{PG}#postgresql-change-events-key"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Initial snapshot",
                "summary": bilingual(
                    "Log không giữ toàn bộ lịch sử, nên lần chạy đầu Debezium chụp lại dữ liệu hiện có (event `op = r`), rồi mới đọc log từ đúng điểm đó. Chọn `snapshot.mode` theo nhu cầu.",
                    "The log does not hold all history, so on first start Debezium snapshots existing rows (events with `op = r`) and then streams the log from that exact point. Choose `snapshot.mode` to fit.",
                ),
                "links": [
                    link("PostgreSQL snapshots", f"{PG}#postgresql-snapshots"),
                    link("Snapshot mode options", f"{PG}#postgresql-connector-snapshot-mode-options"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Incremental snapshots and signals",
                "summary": bilingual(
                    "Muốn chụp lại một bảng mà không dừng streaming, gửi một signal để Debezium đọc bảng theo từng khúc, xen kẽ với event từ log. Hay dùng khi thêm bảng mới hoặc cần nạp lại.",
                    "To re-snapshot a table without stopping streaming, send a signal and Debezium reads it in chunks interleaved with log events. Useful for new tables or reloads.",
                ),
                "links": [
                    link("Incremental snapshots", f"{PG}#postgresql-incremental-snapshots"),
                    link("Sending signals to a Debezium connector", "configuration/signalling.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Ordering and keys",
                "summary": bilingual(
                    "Event dùng khóa chính làm key Kafka, nên mọi thay đổi của một dòng vào cùng partition và giữ thứ tự. Thứ tự giữa các dòng khác nhau thì không được đảm bảo. Nếu khóa chính bị đổi, Debezium phát một DELETE cho khóa cũ và một CREATE cho khóa mới.",
                    "Events use the primary key as the Kafka key, so a row's changes share a partition and stay in order; order across rows is not guaranteed. A primary key update becomes a DELETE plus a CREATE.",
                ),
                "links": [
                    link("Primary key updates", f"{PG}#postgresql-primary-key-updates"),
                    link("Transaction metadata", f"{PG}#postgresql-transaction-metadata"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Deletes and tombstones",
                "summary": bilingual(
                    "DELETE sinh ra một event `op = d` và theo sau là một tombstone, tức event có value rỗng. Nhờ tombstone, Kafka compaction xóa hẳn được khóa đó. Phía đích phải xử lý cả hai loại event.",
                    "A DELETE produces an `op = d` event followed by a tombstone (null value) so Kafka compaction can remove the key. The sink must handle both.",
                ),
                "links": [
                    link("Delete events", f"{PG}#postgresql-delete-events"),
                    link("Tombstone events", f"{PG}#postgresql-tombstone-events"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Schema changes",
                "summary": bilingual(
                    "Khi bảng nguồn thêm hay đổi cột, event mang schema mới. Với MySQL, Debezium lưu lịch sử DDL vào một topic riêng để hiểu đúng các event cũ. Dùng Avro kèm Schema Registry để consumer kiểm tra được tính tương thích.",
                    "When a source table adds or changes columns, events carry the new schema. For MySQL, Debezium keeps DDL history in a topic to interpret older events. Avro with a schema registry lets consumers check compatibility.",
                ),
                "links": [
                    link("MySQL schema history topic", "connectors/mysql.html#mysql-schema-history-topic"),
                    link("Avro serialization", "configuration/avro.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Event flattening",
                "summary": bilingual(
                    "Nhiều đích như JDBC sink hay warehouse chỉ cần trạng thái mới của dòng. SMT `ExtractNewRecordState` bỏ phần bao ngoài, chỉ giữ `after`, và có thể đánh dấu dòng đã bị xóa.",
                    "Many sinks (JDBC, warehouses) only want the row's new state. The `ExtractNewRecordState` SMT strips the envelope, keeps `after` and can mark deleted rows.",
                ),
                "links": [
                    link("New record state extraction", "transformations/event-flattening.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Outbox pattern",
                "summary": bilingual(
                    "Không ghi vào database rồi gửi Kafka ở hai bước tách rời (dual write), vì có thể hỏng giữa chừng. Thay vào đó, ghi event vào bảng `outbox` trong cùng transaction, rồi để Debezium đưa bảng đó ra Kafka.",
                    "Avoid writing to the database and to Kafka as two separate steps (dual write), which can fail halfway. Write the event to an `outbox` table in the same transaction and let Debezium publish it.",
                ),
                "links": [
                    link("Outbox event router", "transformations/outbox-event-router.html"),
                    {
                        "title": "Reliable Microservices Data Exchange With the Outbox Pattern",
                        "url": "https://debezium.io/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern/",
                        "type": "blog",
                    },
                ],
            },
            {
                "level": "Advanced",
                "name": "Replication slots and WAL growth",
                "summary": bilingual(
                    "Với PostgreSQL, Debezium đọc qua một replication slot. Nếu connector dừng lâu, slot giữ lại WAL và đĩa của database đầy dần. Cần theo dõi slot và đặt heartbeat cho các bảng ít thay đổi.",
                    "On PostgreSQL Debezium reads through a replication slot. If the connector stops for long, the slot holds WAL and the database disk fills. Monitor slots and set heartbeats for quiet tables.",
                ),
                "links": [
                    link("WAL disk space consumption", f"{PG}#postgresql-wal-disk-space"),
                    link("Behavior when things go wrong", f"{PG}#postgresql-when-things-go-wrong"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Delivery guarantees",
                "summary": bilingual(
                    "Mặc định Debezium giao at-least-once: sau sự cố có thể phát lại event đã gửi. Exactly-once cần Kafka Connect bật hỗ trợ cho source connector. Phía đích nên ghi idempotent theo khóa và LSN.",
                    "Debezium is at-least-once by default: after a failure it may resend events. Exactly-once needs Kafka Connect's source connector support; sinks should still write idempotently by key and LSN.",
                ),
                "links": [
                    link("Exactly once delivery", "configuration/eos.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Debezium Server and operations",
                "summary": bilingual(
                    "Debezium Server chạy connector mà không cần Kafka, gửi thẳng tới Kinesis, Pub/Sub, Redis. Khi vận hành, theo dõi metric snapshot và streaming qua JMX, nhất là độ trễ so với nguồn.",
                    "Debezium Server runs connectors without Kafka, sending to Kinesis, Pub/Sub or Redis. In operation, watch snapshot and streaming metrics over JMX, especially lag behind the source.",
                ),
                "links": [
                    link("Debezium Server", "operations/debezium-server.html"),
                    link("Monitoring Debezium", "operations/monitoring.html"),
                ],
            },
        ],
    },
]

QUESTIONS = []
