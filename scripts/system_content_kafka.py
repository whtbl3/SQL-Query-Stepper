"""Copied from specs/067-system-interview/incoming/kafka/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): Apache Kafka, a roadmap of topics with links.

Written 2026-12-05 by Claude Opus 5.5. Apache Kafka links use the versioned docs (/44/, the
version kafka.apache.org/documentation/ redirected to on 2026-12-05). Schema Registry is not part
of Apache Kafka, so it links to Confluent's docs. Every link passed the checker.
"""

from system_content import bilingual, vi

G = "tool:kafka"

K = "https://kafka.apache.org/44"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{K}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Apache Kafka"),
        "summary": bilingual(
            "Một log sự kiện phân tán: producer ghi event vào topic, consumer đọc lại theo tốc độ của mình, dữ liệu được giữ theo thời gian cấu hình.",
            "A distributed event log: producers write events to topics, consumers read them at their own pace, and data is kept for a configured time.",
        ),
        "reading": bilingual(
            """
Kafka đứng giữa hệ thống sinh ra sự kiện và hệ thống dùng sự kiện. Producer ghi vào topic, và nhiều nhóm consumer đọc cùng một topic độc lập với nhau. Event không mất khi đã đọc, mà ở lại tới hết thời gian retention, nên có thể đọc lại. Trên Chalkline, Kafka gần với mảng Ingestion, Streaming và các pattern Error Management, Idempotency. Các mục dưới đây đi từ khái niệm tới vận hành.
""",
            """
Kafka sits between the systems that produce events and the systems that use them. Producers write to topics, and many consumer groups read the same topic independently. Reading does not remove events; they stay until retention ends, so they can be replayed. On Chalkline it sits close to the Ingestion and Streaming areas and the Error Management and Idempotency patterns. The topics below go from concepts to operations.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Events, topics and partitions",
                "summary": bilingual(
                    "Event có key, value và timestamp. Topic là nơi chứa event, được chia thành nhiều partition nằm trên các broker khác nhau. Event cùng key luôn vào cùng partition, nên giữ được thứ tự theo key.",
                    "An event has a key, a value and a timestamp. A topic holds events and is split into partitions on different brokers; events with the same key go to the same partition, which keeps their order.",
                ),
                "links": [
                    link("Introduction", "getting-started/introduction/"),
                    link("Quick start", "getting-started/quickstart/", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Producers",
                "summary": bilingual(
                    "Producer chọn partition theo key và gom event thành batch để gửi. `acks=all` chờ mọi replica đồng bộ xác nhận. Idempotent producer bật mặc định, nên retry không ghi trùng.",
                    "The producer picks a partition by key and sends events in batches. `acks=all` waits for all in-sync replicas; the idempotent producer is on by default, so retries do not write duplicates.",
                ),
                "links": [
                    link("Design: the producer", "design/design/#the-producer"),
                    link("Producer configs", "configuration/producer-configs/"),
                ],
            },
            {
                "level": "Basic",
                "name": "Consumers and offsets",
                "summary": bilingual(
                    "Consumer chủ động kéo dữ liệu (pull) và tự nhớ đã đọc tới đâu bằng offset, tức số thứ tự của event trong partition. Commit offset sau khi xử lý xong thì khởi động lại không mất dữ liệu.",
                    "Consumers pull data and track progress with offsets, an event's position in a partition. Commit the offset after processing and a restart loses nothing.",
                ),
                "links": [
                    link("Design: the consumer", "design/design/#the-consumer"),
                    link("Consumer configs", "configuration/consumer-configs/"),
                ],
            },
            {
                "level": "Basic",
                "name": "Consumer groups and rebalancing",
                "summary": bilingual(
                    "Các consumer cùng `group.id` chia nhau các partition: mỗi partition chỉ một consumer trong nhóm đọc. Khi có consumer vào hoặc ra, nhóm chia lại (rebalance). Kafka 4.0 có giao thức rebalance mới (KIP-848).",
                    "Consumers sharing a `group.id` split the partitions, one consumer per partition. When members join or leave, the group rebalances; Kafka 4.0 made the new rebalance protocol (KIP-848) generally available.",
                ),
                "links": [
                    link("Consumer rebalance protocol", "operations/consumer-rebalance-protocol/"),
                    link("Group configs", "configuration/group-configs/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Delivery semantics",
                "summary": bilingual(
                    "At-most-once có thể mất event. At-least-once có thể nhận trùng. Exactly-once cần producer idempotent, transaction, và phía ghi cuối cũng phải idempotent. Phần lớn pipeline chọn at-least-once kèm ghi idempotent.",
                    "At-most-once can lose events, at-least-once can duplicate them, exactly-once needs idempotent producers, transactions and an idempotent sink. Most pipelines choose at-least-once plus idempotent writes.",
                ),
                "links": [
                    link("Message delivery semantics", "design/design/#message-delivery-semantics"),
                    link("Using transactions", "design/design/#using-transactions"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Retention and log compaction",
                "summary": bilingual(
                    "`cleanup.policy=delete` (mặc định) xóa segment cũ khi quá `retention.ms` hoặc quá dung lượng. `compact` giữ lại giá trị mới nhất của mỗi key, hợp cho bảng trạng thái như hồ sơ khách.",
                    "`cleanup.policy=delete`, the default, drops old segments past `retention.ms` or a size limit. `compact` keeps the latest value per key, which suits state such as customer profiles.",
                ),
                "links": [
                    link("Log compaction", "design/design/#log-compaction"),
                    link("Topic configs", "configuration/topic-configs/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Replication and durability",
                "summary": bilingual(
                    "Mỗi partition có một leader và các follower. ISR là tập replica đang theo kịp leader. `min.insync.replicas` kết hợp `acks=all` quyết định cần bao nhiêu bản chép thì một lần ghi mới được tính là xong.",
                    "Each partition has a leader and followers; the ISR is the set keeping up. `min.insync.replicas` with `acks=all` decides how many copies a write needs before it counts.",
                ),
                "links": [
                    link("Replication", "design/design/#replication"),
                    link("Availability and durability guarantees", "design/design/#availability-and-durability-guarantees"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Schema Registry",
                "summary": bilingual(
                    "Schema Registry lưu schema (Avro, Protobuf, JSON Schema) của từng topic và kiểm tra luật tương thích, nên producer không đổi định dạng làm hỏng consumer. Đây là sản phẩm của Confluent, không nằm trong Apache Kafka.",
                    "Schema Registry stores each topic's schema (Avro, Protobuf, JSON Schema) and enforces compatibility rules, so producers cannot break consumers. It is a Confluent product, not part of Apache Kafka.",
                ),
                "links": [
                    {"title": "Schema Registry overview (Confluent)", "url": "https://docs.confluent.io/platform/current/schema-registry/index.html", "type": "docs"},
                ],
            },
            {
                "level": "Intermediate",
                "name": "Kafka Connect",
                "summary": bilingual(
                    "Connect chạy connector có sẵn để chép dữ liệu vào và ra Kafka, không cần viết code: source từ database, sink tới warehouse hay S3. Debezium chạy trên Connect.",
                    "Connect runs ready-made connectors to move data into and out of Kafka without code: sources from databases, sinks to warehouses or S3. Debezium runs on Connect.",
                ),
                "links": [
                    link("Kafka Connect overview", "kafka-connect/overview/"),
                    link("Kafka Connect user guide", "kafka-connect/user-guide/", "tutorial"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Kafka Streams",
                "summary": bilingual(
                    "Thư viện Java để xử lý stream ngay trong ứng dụng: lọc, join, đếm theo window, có state store cục bộ. Không cần dựng một cluster xử lý riêng.",
                    "A Java library for stream processing inside your app: filter, join, count by window, with local state stores; no separate processing cluster.",
                ),
                "links": [
                    link("Kafka Streams introduction", "streams/introduction/"),
                    link("Streams core concepts", "streams/core-concepts/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Share groups (queues)",
                "summary": bilingual(
                    "Share group cho nhiều consumer cùng đọc một partition, mỗi event được xác nhận riêng như một hàng đợi. Dùng khi cần nhiều worker hơn số partition và không cần giữ thứ tự.",
                    "Share groups let many consumers read one partition and acknowledge each event, like a queue; use them when you need more workers than partitions and order does not matter.",
                ),
                "links": [
                    link("The share consumer", "design/design/#the-share-consumer"),
                ],
            },
            {
                "level": "Advanced",
                "name": "KRaft",
                "summary": bilingual(
                    "Từ Kafka 4.0, cluster chỉ chạy ở chế độ KRaft: metadata do các controller của chính Kafka quản lý, không còn ZooKeeper. Cluster cũ phải chuyển sang KRaft qua bản cầu nối 3.9 rồi mới lên 4.x.",
                    "Since Kafka 4.0 clusters run only in KRaft mode: Kafka's own controllers manage metadata and ZooKeeper is gone. Older clusters migrate through the 3.9 bridge release before moving to 4.x.",
                ),
                "links": [
                    link("KRaft", "operations/kraft/"),
                    link("KRaft vs ZooKeeper", "getting-started/zk2kraft/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Monitoring and consumer lag",
                "summary": bilingual(
                    "Theo dõi consumer lag, tức consumer đang chậm hơn event mới nhất bao nhiêu, cùng partition thiếu replica và độ trễ request. Lag tăng đều là dấu hiệu consumer không theo kịp.",
                    "Watch consumer lag (how far consumers trail the newest events), under-replicated partitions and request latency. Steadily growing lag means consumers cannot keep up.",
                ),
                "links": [
                    link("Monitoring", "operations/monitoring/"),
                    link("Basic Kafka operations", "operations/basic-kafka-operations/", "tutorial"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Tiered storage",
                "summary": bilingual(
                    "Đẩy segment cũ sang object storage như S3, broker chỉ giữ phần mới trên đĩa. Nhờ vậy retention dài mà không phải mua thêm đĩa cho broker.",
                    "Move old segments to object storage such as S3 while brokers keep only recent data on disk, so long retention does not need bigger broker disks.",
                ),
                "links": [
                    link("Tiered storage", "operations/tiered-storage/"),
                ],
            },
        ],
    },
]

QUESTIONS = []
