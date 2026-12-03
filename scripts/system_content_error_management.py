"""System Design content (spec 067): the Error Management family.

Written outside the repo from specs/067-system-interview/authoring-prompt.md (revision 2,
2026-12-03) and converted to the build's schema here. Self-review: 3.83/5, below the 4.2 gate;
awaiting the owner's review (specs/067-system-interview/reviews/error-management.md).
"""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:error-management"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Error Management"),
        "summary": bilingual(
            "Xử lý lỗi bản ghi, dữ liệu muộn và khôi phục tiến trình.",
            "Handle record failures, late data and recoverable progress.",
        ),
        "subgroups": [
            {
                "label": bilingual("Kiểm soát bản ghi", "Record control"),
                "items": ["dead-letter", "windowed-deduplicator", "filter-interceptor"],
            },
            {
                "label": bilingual("Xử lý dữ liệu muộn", "Late data handling"),
                "items": [
                    "late-data-detector",
                    "static-late-data-integrator",
                    "dynamic-late-data-integrator",
                ],
            },
            {"label": bilingual("Khôi phục tiến trình", "Recovery"), "items": ["checkpointer"]},
        ],
        "reading": bilingual(
            """## Khi lỗi không còn là một ngoại lệ
Lấy pipeline đơn hàng ngày 12/11/2026. Dashboard cần cập nhật trong hai phút, nhưng một số message không đọc được, một số lần gửi lại mang cùng định danh, và một số giao dịch của ngày trước chỉ xuất hiện hôm nay. Nếu job dừng mỗi khi gặp một bản ghi lỗi, dữ liệu hợp lệ cũng đến trễ. Nếu bỏ qua tất cả bản ghi bất thường, dashboard có thể chạy đúng giờ nhưng không còn phản ánh hoạt động kinh doanh. Nếu chạy lại toàn bộ pipeline sau mỗi lần lỗi, kết quả có thể bị cộng hai lần.

## Cách chọn pattern
**Kiểm soát bản ghi (Record control).** Nếu không thể giải mã hoặc xử lý riêng một bản ghi, Dead-Letter giữ nó ở một luồng ngoại lệ có thể điều tra và sửa. Nếu bản ghi đọc được nhưng lặp lại trong một khoảng thời gian dự kiến, Windowed Deduplicator ghi nhớ định danh trong giới hạn đó. Nếu bản ghi đọc được nhưng không thỏa điều kiện nghiệp vụ, Filter Interceptor ghi nhận chính điều kiện khiến nó bị loại. Ba loại này không đồng nghĩa: một giao dịch bị loại hợp lệ không nhất thiết là dữ liệu hỏng.

**Phát hiện và tích hợp dữ liệu muộn (Late data handling).** Nếu một sự kiện đến sau lúc kết quả đã đóng, Late Data Detector xác định và chuyển nó sang quy trình phù hợp. Nếu nghiệp vụ chấp nhận sửa một khoảng ngày cố định, Static Late Data Integrator đọc lại khoảng ngày đó. Nếu bản ghi có thể đến rất muộn và chỉ một số partition cần sửa, Dynamic Late Data Integrator chọn phạm vi từ dấu vết thay đổi thực tế. Phát hiện muộn không tự động sửa kết quả đã công bố; cần định nghĩa phạm vi, nguồn đọc lại và cách cập nhật downstream.

**Khôi phục tiến trình (Recovery).** Nếu một job chết giữa chừng, Checkpointer giúp xác định tiến trình nào có thể khôi phục an toàn. Vị trí đọc và state phải phù hợp nhau; còn tác động đã ghi ra ngoài cần một cơ chế riêng để chống ghi lặp.

## Ranh giới trách nhiệm
Trước khi chọn, hãy xác định đơn vị lỗi, giới hạn trễ, thời gian lưu nguồn và cam kết với người đọc. Một hệ thống có thể phối hợp nhiều pattern, nhưng mỗi pattern giải quyết một vấn đề khác nhau. Family Idempotency bổ sung cách áp dụng lại một lần ghi mà không nhân đôi tác động; Data Quality bổ sung quy tắc và điều kiện công bố; Observability cung cấp tín hiệu về tỷ lệ lỗi, backlog và dữ liệu chưa được sửa.""",
            """## When failures become part of the workload
Consider an order pipeline on 12 November 2026. Its dashboard must refresh within two minutes, but some messages cannot be decoded, some producers resend the same logical event, and some yesterday's transactions only become available today. Stopping the entire job on every malformed record delays valid traffic. Silently discarding everything unusual keeps the dashboard fresh at the cost of correctness. Restarting all processing after every failure can apply some effects twice. Error handling therefore needs an explicit contract rather than a generic retry policy.

## Choosing a pattern
**Record control.** Choose Dead-Letter when an individual record cannot be processed and must remain available for investigation. Choose Windowed Deduplicator when a stable event identity can be remembered for a bounded period. Choose Filter Interceptor when the record is readable but a business predicate excludes it and the reason matters. A deliberately excluded transaction is not necessarily corrupt, and a duplicated transaction is not necessarily late.

**Late data handling.** Late Data Detector identifies records whose relevant result has already closed, preserving the evidence needed for a decision. When the business permits corrections within a fixed range of dates, Static Late Data Integrator revisits that range on each scheduled run. When delay is unpredictable and only a few historical partitions change, Dynamic Late Data Integrator derives its repair scope from change evidence. Detecting a late event is distinct from correcting a published result; a repair also needs an authoritative input, replacement or merge semantics, and a downstream notification contract.

**Recovery.** Checkpointer preserves progress that can be restored after a job fails. Recovery must associate input position with compatible processing state. External effects need their own consistency contract: remembering how far the reader progressed does not automatically establish what the destination committed.

## Responsibility boundaries
Start by establishing the failure unit, tolerated delay, source retention, and what consumers are promised. These patterns can coexist, but each has a different responsibility. The Idempotency family addresses safe repeated effects, Data Quality governs validation and publication, and Observability supplies signals for failure rates, recovery backlog and uncorrected data. A reliable design connects these contracts instead of treating any one pattern as a universal guarantee.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            }
        ],
    },
    {
        "id": P("dead-letter"),
        "kind": "pattern",
        "group": G,
        "title": vi("Dead-Letter"),
        "summary": bilingual(
            "Cách ly bản ghi không xử lý được mà vẫn giữ khả năng sửa và phát lại.",
            "Isolate unprocessable records while retaining a repair and replay path.",
        ),
        "reading": bilingual(
            """## Một bản ghi hỏng chặn cả luồng
Lấy sink Kafka Connect chuyển topic `orders` vào kho đơn hàng ngày 12/11/2026. Trong 10.000 message có 9.980 message giải mã được và 20 message lỗi converter do producer mới gửi amount dạng chuỗi không hợp schema. SLA yêu cầu dữ liệu hợp lệ đến trong hai phút; 20 message vẫn phải được điều tra. Giả sử lỗi chỉ nằm ở từng message, không phải dịch vụ đích mất kết nối. Nếu task dừng ở lỗi đầu tiên, nhiều đơn hợp lệ phía sau cũng bị trì hoãn. Nếu cấu hình bỏ qua lỗi mà không lưu bằng chứng, nhóm vận hành không thể xác định đơn nào chưa được ghi.

## Tách đường xử lý và đường sửa lỗi
Dead-Letter định tuyến message không xử lý được sang `orders_dlq`. Với mỗi bản ghi lỗi, một cách thiết kế là lưu định danh nguồn (topic, partition, offset), phiên bản converter, thời điểm và nhóm lỗi. Payload gốc chỉ được giữ theo chính sách truy cập và thời hạn lưu; nếu có dữ liệu nhạy cảm, có thể lưu tham chiếu tới vùng raw bảo mật. Đường bình thường vẫn chuyển các message hợp lệ tới sink. Khi sửa converter, worker replay đọc lại đúng 20 message, kiểm tra lại và ghi vào đích bằng định danh ổn định. Đích cần tự chống ghi trùng nếu worker chạy lại. Không coi số dòng DLQ bằng số đơn hàng: cùng một message có thể xuất hiện nhiều lần trong quá trình sửa lỗi.

::fig dlq-flow

Đặt một trạng thái xử lý cho từng định danh nguồn: accepted, pending repair hoặc rejected theo quyết định nghiệp vụ. Mục tiêu là đối soát số định danh đã nhận với các kết quả cuối, không phải yêu cầu hai topic luôn có tổng số dòng bằng đầu vào. Trạng thái pending không được tính là đã giải quyết.

## Khi nào có thể tiếp tục
Kafka Connect 3.9 mặc định `errors.tolerance=none`, retry timeout bằng 0, DLQ không được đặt. Với sink connector, lỗi converter hoặc transform thuộc cơ chế báo lỗi có thể được đưa vào topic cấu hình; xử lý lỗi tại chính sink phụ thuộc connector. Bật `errors.tolerance=all` không biến mọi lỗi hạ tầng thành lỗi bản ghi. Trong ví dụ, nếu đích mất kết nối thì retry có giới hạn và tạm dừng/alert phù hợp hơn việc chuyển toàn bộ 10.000 message sang DLQ. Cần thử nghiệm connector cụ thể, kể cả khi topic DLQ không ghi được. Không xác nhận tiến trình cho bản ghi lỗi trước khi bằng chứng của nó được lưu bền vững trong thiết kế tự triển khai.

## Khi đường ngoại lệ không bền vững
| Time | State | Reader sees |
|---|---|---|
| 09:00 | 10,000 received | Previous data |
| 09:02 | 9,980 accepted; 20 skipped without evidence | 9,980 orders |
| 10:00 | Converter fixed; no repair manifest | 20 missing |

Ngay cả khi báo cáo sức khỏe task là bình thường, 20 message vẫn chưa xuất hiện. Nếu raw còn lưu thì có thể khôi phục bằng đối soát nguồn, nhưng chi phí truy tìm tăng lên. Đặt cảnh báo tỷ lệ lỗi và tuổi bản ghi pending, phân quyền replay, giới hạn số lần replay để tránh vòng lặp.

## Đánh đổi
Một DLQ thêm lưu trữ, kiểm soát dữ liệu và quy trình sở hữu lỗi. Nếu pipeline yêu cầu toàn bộ lô hợp lệ trước khi công bố, chặn publish có thể đúng hơn tiếp tục với kết quả thiếu. Bản ghi giải mã được nhưng không thỏa điều kiện nghiệp vụ thuộc Filter Interceptor; lỗi dịch vụ diện rộng thuộc chiến lược retry và Checkpointer. DLQ không phải bằng chứng cho exactly-once, cũng không thay thế reconciliation với nguồn.""",
            """## One malformed record blocks a healthy stream
Consider a Kafka Connect sink delivering `orders` on 12 November 2026. Of 10,000 messages, 9,980 are decodable and 20 fail conversion because a new producer sends an amount in an incompatible string representation. Valid traffic must reach the destination within two minutes, and the remaining messages must be investigated. Assume the errors are local to individual records rather than a destination outage. Stopping the task at the first exception delays healthy traffic behind it. Ignoring the exception without preserving evidence may keep the task running, but operators can no longer identify which orders are missing.

## Separate ingestion from repair
A Dead-Letter design routes unprocessable messages to `orders_dlq`. For this scenario, retain the source topic, partition and offset, converter version, failure time and error category. Preserve the original payload only under an appropriate retention and access policy; a reference to protected raw storage can be preferable for sensitive data. The normal route continues to deliver valid messages. After repairing the converter, a dedicated replay worker reads the 20 affected identities, validates them again and applies their effects using a stable identity. The destination must tolerate repeated repair attempts. The count of records in the exception topic is not the number of failed business orders because the same source message might be reported or retried multiple times.

::fig dlq-flow

Maintain a processing disposition for each source identity: accepted, pending repair or rejected by an explicit business decision. Reconcile identities rather than assuming that physical row counts from two destinations always sum to the input count. A pending repair remains an unresolved obligation even if the ingestion task reports no errors during its next run.

## Conditions for continuing
Kafka Connect 3.9 defaults to `errors.tolerance=none`, a zero retry timeout and no configured dead-letter topic. Its sink error reporting mechanism can route eligible converter and transformation errors to a configured topic; errors raised by the destination connector depend on the connector's implementation. Changing `errors.tolerance` to `all` does not make every infrastructure failure an isolated record problem. A destination outage in this example calls for a bounded retry and an operational pause or alert rather than routing all 10,000 messages away. Test the actual connector's behavior, including failure to publish to the exception topic. A custom design should not acknowledge a failed record's progress before its evidence is durable.

## What an unreliable exception route hides
| Time | State | Reader sees |
|---|---|---|
| 09:00 | 10,000 received | Previous data |
| 09:02 | 9,980 accepted; 20 skipped without evidence | 9,980 orders |
| 10:00 | Converter fixed; no repair manifest | 20 missing |

A green task status says nothing about the missing 20. Retained raw input might make reconciliation possible, but recovery now requires discovering the affected identities. Monitor the failure fraction and the oldest pending item. Assign ownership, restrict replay permissions, and limit attempts so an unrepaired record cannot circulate indefinitely between the primary and exception routes.

## Trade-offs and alternatives
Dead-letter handling introduces retention costs, access controls, and a repair workflow that someone must own. When business rules forbid incomplete batch publication, blocking publication can be more appropriate than serving partial data. Readable records intentionally excluded by business logic call for Filter Interceptor, whereas broad service failures call for retry and Checkpointer. The exception topic alone establishes neither an exactly-once destination nor proof of source completeness. A useful acceptance test exercises both valid traffic continuity and the recovery of an individual failed record without increasing the destination's logical order count on a second replay.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Kafka 3.9 — Connect User Guide, Error Reporting",
                "url": "https://kafka.apache.org/39/kafka-connect/user-guide/",
                "note": "Sink record error reporting, retry and tolerance settings.",
            },
            {
                "title": "Kafka 3.9 — Connect Configs",
                "url": "https://kafka.apache.org/39/configuration/kafka-connect-configs/",
                "note": "Sink DLQ configuration and defaults.",
            },
        ],
    },
    {
        "id": P("windowed-deduplicator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Windowed Deduplicator"),
        "summary": bilingual(
            "Ghi nhớ định danh sự kiện trong phạm vi thời gian hữu hạn.",
            "Suppress repeated event identities within a bounded event-time contract.",
        ),
        "reading": bilingual(
            """## Gửi lại không phải là giao dịch mới
Lấy stream `payments` ngày 12/11/2026. Message `p17` có amount 50, event_time 09:00, được nhận lúc 09:01. Lúc 09:05, producer gửi lại cùng `event_id` nhưng gán event time mới là 09:04 thay vì giữ 09:00. `p18` là giao dịch khác trị giá 50, nhận lúc 09:06. Nếu tổng hợp mọi dòng, doanh thu là 150 thay vì 100. Nếu loại trùng theo amount, hai giao dịch thật lại bị gộp thành một. Giả sử `event_id` là định danh bất biến của một lần thanh toán và mọi lần gửi lại thông thường có khoảng cách event time dưới 10 phút; hệ thống chỉ giữ state hữu hạn.

## Nhớ định danh, không nhớ toàn bộ lịch sử
Khi thấy `p17` lần đầu, toán tử giữ dấu vết định danh và phát một dòng. Khi bản sao đến và định danh vẫn còn trong state, toán tử không phát thêm dòng. `p18` có khóa khác nên được phát bình thường. Watermark biểu thị tiến độ của event time và giúp giới hạn state; nó không phải đồng hồ đếm thời gian từ lúc nhận từng message. Với Spark 3.5, có thể dùng `dropDuplicatesWithinWatermark` (API từ 3.5.0) sau khi xác định watermark trên cột timestamp; so sánh theo `event_id`, không đưa timestamp thay đổi vào khóa.

```python
# payments: streaming DataFrame with timestamp event_time
unique_payments = payments.withWatermark('event_time', '10 minutes').dropDuplicatesWithinWatermark(['event_id'])
```

::fig dedup-state

Khoảng 10 phút được chọn dựa trên giả định nghiệp vụ, không phải mặc định của API. Theo tài liệu Spark, cơ chế này bảo đảm loại trùng khi khoảng cách giữa event time của các bản sao nhỏ hơn ngưỡng đã cấu hình; API loại bản ghi cũ hơn watermark. Với các bản ghi được chấp nhận trong ví dụ, `p17` chỉ đóng góp 50. Không suy ra rằng đúng 10 phút theo giờ hệ thống state bị xóa; tiến độ dữ liệu quyết định khi nào có thể dọn state.

## Điều kiện về identity và vòng đời
Khóa phải phân biệt những lần thanh toán thực sự khác nhau. Nếu cập nhật trạng thái của cùng payment dùng chung khóa thì cần identity cho từng event hoặc quy tắc version riêng; dedup không tự chọn bản mới nhất. Timestamp phải có ý nghĩa ổn định và không nhảy vô lý vào tương lai. Ước tính dung lượng state dựa trên số định danh khác nhau trong khoảng thời gian chúng còn được giữ; chẳng hạn 1.000 identity mới mỗi giây trong 600 giây tương ứng khoảng 600.000 identity theo mô hình đơn giản, chưa tính overhead hay state tồn tại lâu hơn. Đây không phải phép đo RAM thực tế.

## Khi hợp đồng thời gian bị phá vỡ
| Time | State | Reader sees |
|---|---|---|
| 09:01 | p17 retained | 50 |
| 09:05 | Repeat suppressed | 50 |
| 09:06 | p18 accepted | 100 |
| 09:40 (observation) | Watermark advanced; p17 evicted; replay admitted | 150 if appended |

Mốc 09:40 chỉ là thời điểm quan sát. Giả sử các sự kiện khác đã làm watermark tiến đủ xa và state của `p17` thực sự được dọn; bản replay có timestamp mới đủ để được nhận. Đây không phải TTL 10 phút theo giờ hệ thống. Nếu bản replay giữ timestamp quá cũ, nó có thể bị loại vì muộn thay vì lọt qua. Phải kiểm thử cả hai tình huống. Một sink append không tự ngăn một identity được phát lại sau khi state không còn.

## Đánh đổi
Tăng ngưỡng giữ state làm tăng phạm vi chống lặp, nhưng cần thêm tài nguyên và thời gian khôi phục. Nếu tiền không được cộng hai lần dù replay sau nhiều ngày, cần sink có ràng buộc identity lâu dài, ví dụ khóa chính PostgreSQL và ghi xung đột theo hợp đồng nghiệp vụ. Với dữ liệu muộn hợp lệ, chuyển sang Late Data Detector và cơ chế tích hợp thay vì giả định dedup giải quyết mọi dạng đến muộn.""",
            """## A resend is not a new payment
Consider the `payments` stream on 12 November 2026. Event `p17`, worth 50, has an event time of 09:00 and arrives at 09:01. The producer retries it with the same `event_id` but a regenerated event time of 09:04; it arrives at 09:05. Event `p18` is another genuine payment worth 50, received at 09:06. Summing every input record gives 150 rather than 100. Deduplicating on amount is no better because it collapses independent payments. Assume `event_id` identifies an immutable payment event, typical copies differ by less than ten minutes in event time, and unlimited streaming state is not affordable.

## Remember identities instead of history
When `p17` first arrives, the operator remembers its identity and emits one record. A repeated copy is suppressed while the relevant identity remains represented in state. The distinct key `p18` is emitted independently. A watermark represents progress in event time and enables state cleanup; it is not a timer started when an individual message reaches a machine. In Spark 3.5, use `dropDuplicatesWithinWatermark`, available since 3.5.0, after defining a watermark on the timestamp column. Compare identities without including a regenerated timestamp in the duplicate key.

```python
# payments: streaming DataFrame with timestamp event_time
unique_payments = payments.withWatermark('event_time', '10 minutes').dropDuplicatesWithinWatermark(['event_id'])
```

::fig dedup-state

Ten minutes is a chosen threshold, not an API default. Spark documents duplicate suppression when the timestamp distance between copies is smaller than the configured threshold; this API drops input older than its watermark. Among admitted records in the example, `p17` contributes 50 once. Do not infer a promise that the identity disappears at exactly ten minutes of wall-clock time. Cleanup depends on observed event-time progress and the operator's behavior.

## Identity and lifecycle conditions
A key must distinguish genuinely independent business events. If payment status transitions reuse a payment identifier, introduce an event identity or a version-aware update contract; duplicate suppression does not automatically select the newest revision. Timestamps must be meaningful and protected from unrealistic future values. Estimate state using the rate of distinct identities and their retention horizon. For instance, 1,000 new identities per second over a nominal 600 seconds yields 600,000 identities in a simplified sizing model, before state overhead or longer retention. That is not a measured memory requirement. Validate observed state size and recovery cost under realistic arrival patterns instead of treating the estimate as an engine capacity figure.

## A broken time contract
| Time | State | Reader sees |
|---|---|---|
| 09:01 | p17 retained | 50 |
| 09:05 | Repeat suppressed | 50 |
| 09:06 | p18 accepted | 100 |
| 09:40 (observation) | Watermark advanced; p17 evicted; replay admitted | 150 if appended |

09:40 is the observation time only. Assume other events advance the watermark sufficiently, the state for `p17` is confirmed evicted, and the regenerated timestamp is admitted. This is not a ten-minute wall-clock expiry rule. If the replay preserves an old timestamp, it might instead be discarded as too late. Test both variants. An append-only destination does not independently protect an identity that is emitted after the operator has forgotten it. Monitoring should distinguish repeated identities from late unique records, as the operational response differs.

## Trade-offs and alternatives
A larger threshold covers a wider range of copies but increases state requirements and potentially recovery cost. If a financial effect must never be applied twice even after a replay days later, use a destination with durable identity enforcement, such as a PostgreSQL primary key and an appropriate conflict policy. Valid late events need Late Data Detector and an integration strategy, rather than a broader deduplication key. A useful test suite includes independent same-value payments, repeated identities with different timestamps, old replays, and corrections that are not duplicates.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Spark 3.5.8 — Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html",
                "note": "Watermark semantics, deduplication, checkpoint recovery and sink guarantees.",
            },
            {
                "title": "PySpark 3.5.6 — dropDuplicatesWithinWatermark",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.dropDuplicatesWithinWatermark.html",
                "note": "API introduced in 3.5.0; streaming watermark requirement and event-time distance.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Primary key uniqueness and non-null requirement.",
            },
            {
                "title": "PostgreSQL 16 — INSERT",
                "url": "https://www.postgresql.org/docs/16/sql-insert.html",
                "note": "ON CONFLICT behavior and conflict target.",
            },
        ],
    },
    {
        "id": P("late-data-detector"),
        "kind": "pattern",
        "group": G,
        "title": vi("Late Data Detector"),
        "summary": bilingual(
            "Nhận diện sự kiện đến sau ranh giới xử lý và giữ bằng chứng để sửa.",
            "Identify events beyond a processing boundary and retain correction evidence.",
        ),
        "reading": bilingual(
            """## Đúng dữ liệu nhưng sai thời điểm
Lấy stream `deliveries` ngày 12/11/2026. Dashboard công bố số lần giao hàng theo cửa sổ event time 5 phút, từ 09:00 đến trước 09:05. Hai sự kiện `d1`, `d2` đến trong cửa sổ và kết quả là 2. Sự kiện `d3` thực sự xảy ra 09:03, nhưng tới lúc 09:12. Giả sử watermark của Flink đã vượt cuối cửa sổ và allowed lateness là 0. Kết quả trực tuyến đã đóng. Nếu đếm `d3` vào cửa sổ theo giờ nhận thì khoảng 09:10–09:15 bị cộng sai; nếu bỏ im lặng thì lịch sử mất một lần giao hàng.

## Định nghĩa ranh giới trước khi phân luồng
Late Data Detector so sánh sự kiện với ranh giới của phép tính, không chỉ tính hiệu giữa giờ hiện tại và timestamp. Trong ví dụ, `d3` thuộc cửa sổ 09:00–09:05; khi nó đến, cửa sổ đó không còn nhận thêm dữ liệu. Lưu `event_id`, event_time, arrival_time, window_start và nguyên nhân vào `late_deliveries`. Cửa sổ chính vẫn hiển thị 2. Quy trình sửa lịch sử có thể đọc luồng này để đánh dấu cửa sổ cần cập nhật; sau khi xác nhận duy nhất và tính lại, kết quả mong muốn mới là 3. Việc phát hiện không tự thay đổi dashboard.

::fig late-window-route

Cần phân biệt event đến sau thời điểm xảy ra với event quá muộn cho một operator. Một event có độ trễ lớn vẫn có thể được nhận nếu cửa sổ của nó chưa hết hạn. Ngược lại, khi nguồn nhảy timestamp về tương lai, watermark có thể tiến nhanh bất thường và làm nhiều event hợp lệ bị phân loại muộn. Kiểm tra phạm vi timestamp trước khi dùng nó làm tiến độ.

## Điều kiện và khác biệt giữa hệ thống
| System | Boundary | Capture |
|---|---|---|
| Flink 1.20 DataStream window | Window end plus configured allowed lateness (default 0) | `sideOutputLateData` configured before window function; read side output |
| Spark 3.5 Structured Streaming | Watermark and stateful operator rules | Design a separate raw capture and classification path; do not assume a native late-row side output from an aggregation |

Flink giữ state cửa sổ đến hết thời gian cho phép; nếu tăng allowed lateness, dữ liệu đến sau lần phát kết quả đầu tiên nhưng chưa hết hạn vẫn có thể cập nhật cửa sổ. Trong Spark, watermark của phép aggregation bảo vệ dữ liệu có độ trễ nhỏ hơn ngưỡng theo event time; dữ liệu cũ hơn không chắc luôn bị bỏ. Không lấy một phép so sánh timestamp đơn giản để khẳng định chính xác Spark đã loại dòng nào. Nếu cần audit từng dòng, dùng quy tắc phân loại do ứng dụng sở hữu hoặc đối soát raw và kết quả.

## Khi bỏ qua ranh giới
| Time | State | Reader sees |
|---|---|---|
| 09:05+ | Watermark beyond window end; count 2 | 2 |
| 09:12 | d3 arrives, silently dropped | 2 |
| 10:00 | No late record retained | 2, correction unknown |

## Đánh đổi
Giữ raw và luồng late làm tăng lưu trữ nhưng cho phép truy vết; nếu chỉ cần thống kê xấp xỉ và có thỏa thuận bỏ dữ liệu muộn, có thể lưu số lượng thay vì payload. Nếu KPI phải chính xác, cần xác định thời hạn sửa, quy trình đối soát và thông báo cho downstream. Tăng allowed lateness giúp nhận thêm dữ liệu nhưng giữ state lâu hơn và có thể tạo nhiều lần phát kết quả, nên sink phải hiểu cập nhật. Chọn Static hoặc Dynamic Late Data Integrator khi cửa sổ đã đóng và cần sửa lịch sử.""",
            """## Correct data, wrong time
Consider `deliveries` on 12 November 2026. A dashboard counts deliveries in five-minute event-time windows. Events `d1` and `d2` belong to the interval from 09:00 up to, but not including, 09:05, and the published count is two. Event `d3` actually occurred at 09:03 but arrives at 09:12. Assume the Flink watermark has advanced beyond the end of its window and allowed lateness is zero. The online result is closed. Counting the event in the 09:10–09:15 arrival-time window misattributes the delivery; silently dropping it leaves historical reporting incomplete.

## Establish the boundary before routing
Late Data Detector evaluates an event against the boundary of the computation that needs it, not merely the difference between the current clock and its timestamp. Here `d3` belongs to the 09:00–09:05 window, which no longer accepts records. Capture its `event_id`, event time, arrival time, window start and classification reason in `late_deliveries`. The primary window still displays two. A correction process can use this evidence to identify the affected window, verify uniqueness and recompute the intended count of three. Detection by itself does not modify a dashboard.

::fig late-window-route

An event that arrives long after its occurrence is not necessarily too late for a particular operator. The relevant window may still be open. Conversely, an implausibly advanced source timestamp can distort event-time progress and cause ordinary records to be classified as late. Timestamp plausibility is therefore part of the input contract. Record the boundary used for classification so an operator can reproduce the decision instead of interpreting it against a newer watermark.

## Conditions and engine differences
| System | Boundary | Capture |
|---|---|---|
| Flink 1.20 DataStream window | Window end plus configured allowed lateness (default 0) | Configure `sideOutputLateData` before the window function; read the side output |
| Spark 3.5 Structured Streaming | Watermark and stateful operator rules | Use a separate raw capture and classification path; do not assume a native late-row side output from an aggregation |

Flink retains window state until allowed lateness expires. Increasing that setting can admit records after an initial window result but before cleanup. Spark provides a one-sided watermark guarantee for watermark-based aggregation: data within the specified delay is protected from being dropped for lateness, whereas older data is not guaranteed to be discarded. A simple application timestamp comparison is therefore not proof of the exact rows that a Spark operator discarded. For record-level auditability, own the classification rule explicitly or reconcile authoritative raw input against materialized results.

## Failure without evidence
| Time | State | Reader sees |
|---|---|---|
| 09:05+ | Watermark beyond window end; count 2 | 2 |
| 09:12 | d3 arrives, silently dropped | 2 |
| 10:00 | No late record retained | 2, correction unknown |

## Trade-offs and alternatives
Retaining raw data and a late-event stream costs storage but permits reconstruction. Approximate metrics with an explicit loss budget may require only counts, not original payloads. Exact historical reporting requires a correction horizon, reconciliation procedure and downstream notification contract. Increasing allowed lateness preserves state longer and may produce further window results; destinations must understand that those results are updates rather than independent totals. Use Static or Dynamic Late Data Integrator once a closed historical result needs to be repaired. Test events that arrive before the first firing, after the first firing but before cleanup, and after the allowed-lateness boundary; these are different cases even if their wall-clock delays are similar.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Flink 1.20 — Windows",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/",
                "note": "Allowed lateness, default zero, window state and late side output.",
            },
            {
                "title": "Spark 3.5.8 — Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html",
                "note": "Watermark semantics, deduplication, checkpoint recovery and sink guarantees.",
            },
        ],
    },
    {
        "id": P("static-late-data-integrator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Static Late Data Integrator"),
        "summary": bilingual(
            "Tính lại một khoảng partition lịch sử cố định theo hợp đồng sửa dữ liệu.",
            "Recompute a fixed historical partition range under a correction policy.",
        ),
        "reading": bilingual(
            """## Báo cáo hôm qua vẫn có thể thay đổi
Lấy job daily `daily_sales` chạy lúc 06:00 ngày 12/11/2026, xử lý ngày đã kết thúc gần nhất là 11/11. Bảng `orders_raw` giữ bản ghi theo `order_date`. Ngày 10/11 hiện có doanh thu 1.000 trong bảng tổng hợp, nhưng thêm đơn 80 đến trước 06:00 ngày 12/11. Ngày 09/11 cũng có đơn đến muộn trị giá 20. Nghiệp vụ cho phép sửa ngày mục tiêu và đúng hai ngày trước nó; mỗi ngày nguồn có khoảng 10 GB. Job chỉ đọc 11/11 thì không sửa được hai ngày cũ. Cộng thẳng 80 và 20 vào tổng hiện tại lại cần chứng minh chúng chưa từng được áp dụng khi retry.

## Lookback cố định và thay thế đầy đủ
Static Late Data Integrator xác định ngày mục tiêu `D=2026-11-11`, chọn khoảng từ D−2 đến D, tức 09–11/11 inclusive. Job đọc một snapshot nguồn đầy đủ, đã xử lý duplicate theo identity, cho ba ngày. Tính lại doanh thu theo ngày, rồi thay thế kết quả của đúng ba ngày; ngày 10/11 thành 1.080. Dùng bảng kết quả có một dòng mỗi ngày, kể cả ngày có zero đơn, nếu muốn overwrite tất cả partition đã chọn. Giả sử lịch sử đã được khử trùng và không có nghiệp vụ thay đổi múi giờ. Snapshot nguồn được cố định cho retry của một lần chạy; lần chạy sau có thể dùng snapshot mới.

::fig fixed-lookback

Ví dụ với Iceberg 1.9.0, Spark và bảng `lake.analytics.daily_sales` partition theo identity `order_date`, có cột `revenue`. `calendar_days` có đúng một dòng cho mỗi ngày cần xử lý; `orders_clean` là view từ snapshot nguồn đã chọn. Cấu hình dynamic overwrite dưới đây thay các partition có dòng đầu ra, không chỉ các dòng đến muộn.

```sql
SET spark.sql.sources.partitionOverwriteMode=dynamic;
INSERT OVERWRITE lake.analytics.daily_sales
SELECT c.order_date, COALESCE(SUM(o.amount), 0) AS revenue
FROM calendar_days c
LEFT JOIN orders_clean o ON o.order_date = c.order_date
WHERE c.order_date BETWEEN DATE '2026-11-09' AND DATE '2026-11-11'
GROUP BY c.order_date;
```

## Điều kiện để retry đúng
Iceberg hỗ trợ overwrite atomic ở mức bảng; Spark mặc định static, nếu bỏ `PARTITION` trong static mode thì có thể thay toàn bảng. Dynamic mode chỉ thay partition có dòng output. Nếu không dùng calendar spine và một ngày không còn đơn, partition cũ có thể tồn tại vì output không có dòng cho ngày đó. Không chạy song song hai job sửa cùng phạm vi mà không điều phối hoặc xử lý conflict. Một commit bảng không làm mọi bảng downstream cùng thay đổi; cần đánh dấu revision và lập lịch lại phép tính phụ thuộc nếu có.

## Khi chỉ ghi phần tăng thêm
| Time | State | Reader sees |
|---|---|---|
| 05:59 | Old 10 Nov total | 1,000 |
| 06:02 | Append delta 80 | 1,080 if summed |
| 06:04 | Retry appends delta 80 again | 1,160 if summed |
| 06:10 | Full recomputation replaces total | 1,080 |

## Đánh đổi
Đọc ba ngày tốn khoảng 30 GB mỗi lần theo mô hình minh họa, ngay cả khi không có dữ liệu muộn. Đơn đến sau thời hạn phải được ghi nhận để xử lý ngoại lệ hoặc bỏ theo chính sách rõ ràng; không được giả vờ rằng KPI đã đầy đủ. Nếu khoảng trễ biến động hoặc cần sửa ngày rất cũ, Dynamic Late Data Integrator tránh đọc lại các ngày không đổi. Nếu dữ liệu không thể đọc lại đầy đủ, dùng thay đổi theo identity hoặc ledger có cơ chế idempotent thay vì overwrite bằng một tập con.""",
            """## Yesterday's report is still revisable
A daily `daily_sales` job starts at 06:00 on 12 November 2026 and targets the most recent completed day, 11 November. The `orders_raw` dataset retains orders by `order_date`. The published total for 10 November is 1,000, but an additional order worth 80 arrives before the next run. A late order worth 20 also arrives for 9 November. Business rules permit correction of the target date and exactly two earlier dates, each containing about 10 GB of source data. Processing only 11 November leaves both historical totals stale. Simply adding the two late amounts requires a separate proof that neither increment was applied during a previous attempt.

## Fixed lookback and complete replacement
Static Late Data Integrator chooses target date D = 11 November and the inclusive range D−2 through D: 9–11 November. Read a complete, deduplicated source snapshot for those dates. Recompute the totals and replace the results for those three dates; 10 November becomes 1,080. Represent days with no remaining orders explicitly when the output contract requires one row per date. Assume stable business time-zone rules and deduplicated source identities. Pin the source snapshot across retries of a particular run; a subsequent scheduled run may read a newer snapshot. This separates retry determinism from legitimate business revisions.

::fig fixed-lookback

For Iceberg 1.9.0 with Spark, assume `lake.analytics.daily_sales` uses identity partitioning on `order_date` and contains `revenue`. `calendar_days` has one row per required date, and `orders_clean` is a view of the selected source snapshot. The dynamic overwrite below replaces partitions represented in the output, not just newly arrived rows.

```sql
SET spark.sql.sources.partitionOverwriteMode=dynamic;
INSERT OVERWRITE lake.analytics.daily_sales
SELECT c.order_date, COALESCE(SUM(o.amount), 0) AS revenue
FROM calendar_days c
LEFT JOIN orders_clean o ON o.order_date = c.order_date
WHERE c.order_date BETWEEN DATE '2026-11-09' AND DATE '2026-11-11'
GROUP BY c.order_date;
```

## Conditions for a safe retry
Iceberg documents atomic table overwrites. Spark's default overwrite mode is static; omitting a partition specification in that mode can replace the entire table. Dynamic mode replaces partitions with rows in the query result. Without the calendar spine, a day whose orders were all removed might produce no result and retain its stale partition. Coordinate jobs that repair overlapping scopes or handle conflicts explicitly. Atomic publication of one table does not make every downstream table change at once; expose a revision and schedule dependent recomputations where required. Consumers must understand whether a daily total is provisional or final under the correction policy.

## Reapplying an increment
| Time | State | Reader sees |
|---|---|---|
| 05:59 | Old 10 Nov total | 1,000 |
| 06:02 | Append delta 80 | 1,080 if summed |
| 06:04 | Retry appends delta 80 again | 1,160 if summed |
| 06:10 | Full recomputation replaces total | 1,080 |

## Trade-offs and alternatives
The illustrative three-day scan reads approximately 30 GB per run, including days with no changes. Orders arriving after the correction horizon need an explicit exception or discard policy; they cannot be silently treated as already included. Dynamic Late Data Integrator is attractive when delay varies significantly or very old dates remain correctable. If a complete historical source cannot be reconstructed, use identity-based changes or an idempotent ledger instead of overwriting a partition with a partial dataset. Test zero-order days and repeated runs, not merely days containing new orders.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark Writes",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-writes/",
                "note": "Atomic overwrite, static/dynamic partition scope and MERGE behavior.",
            },
        ],
    },
    {
        "id": P("dynamic-late-data-integrator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Dynamic Late Data Integrator"),
        "summary": bilingual(
            "Chọn phạm vi sửa dựa trên phiên bản thay đổi thực tế của từng partition.",
            "Select historical repair scope using actual partition change evidence.",
        ),
        "reading": bilingual(
            """## Một cửa sổ cố định không đủ
Lấy `daily_sales` ngày 12/11/2026. Hệ thống lưu 90 ngày `orders_raw`, mỗi ngày 10 GB, và có thể sửa bất kỳ ngày nào trong thời hạn đó. Chỉ 03/10 và 10/11 vừa nhận dữ liệu mới, tăng doanh thu lần lượt 40 và 80. Chạy lại 90 ngày cần đọc khoảng 900 GB; ngân sách mỗi lần chỉ 30 GB, bỏ ngày 03/10 lại vi phạm hợp đồng. Cần xác định ngày nào có nguồn mới chưa được phản ánh vào bảng tổng hợp.

## Dựa vào thay đổi thực tế thay vì số ngày
Có thể dùng bảng theo dõi tiến trình `partition_state(order_date, source_version, applied_version)` với version tăng đơn điệu theo từng ngày và được cấp khi dữ liệu nguồn đã có thể đọc. Trước lần chạy, 03/10 có source/applied là 7/6, 10/11 là 12/11; 11/11 là 9/9. Chọn các ngày có source_version lớn hơn applied_version, pin version của mỗi ngày và đọc đầy đủ snapshot tương ứng. Giả sử đây là job sửa lịch sử riêng, không tính chi phí job nạp ngày mới. Sau khi ghi thành công kết quả thay thế của một ngày, cập nhật applied_version tới đúng version đã đọc. Bảng control phải bền vững và phản ánh cả delete hoặc correction, không chỉ append.

::fig dirty-partitions

| order_date | source_version | applied_version | action |
|---|---:|---:|---|
| 2026-10-03 | 7 | 6 | Repair |
| 2026-11-10 | 12 | 11 | Repair |
| 2026-11-11 | 9 | 9 | Skip |

```sql
SELECT order_date, source_version
FROM partition_state
WHERE source_version > applied_version;
```

Đây là bảng theo dõi do ứng dụng thiết kế, không phải một API metadata Iceberg. Không dùng max event_time để nhận diện thay đổi vì bản ghi đến muộn có thể có timestamp nhỏ hơn mọi bản ghi đã biết.

## Điều kiện về commit và cạnh tranh
Cần một snapshot nguồn khớp version đã chọn. Trong ví dụ, đích Iceberg có thể thay partition atomically trong một commit với phạm vi đầy đủ. Tuy nhiên bảng theo dõi và bảng đích không mặc nhiên cùng transaction. Thiết kế chọn một writer cho mỗi ngày, giữ quyền ghi độc quyền đến khi ghi đích và ghi nhận applied_version, rồi giải phóng; nếu dùng lease/fencing, đích phải thực sự từ chối writer mất quyền; retry phải thay thế kết quả idempotent. Nếu crash sau commit đích nhưng trước cập nhật control, ngày vẫn cần sửa và được tính lại. Nếu source tiến từ 7 lên 8 trong lúc đang xử lý 7, chỉ đánh dấu 7 đã áp dụng; 8 vẫn cần sửa. Không dùng thời điểm kết thúc job thay cho version nguồn thực đọc.

## Khi đánh dấu nhầm đã hoàn tất
| Time | State | Reader sees |
|---|---|---|
| 06:00 | Pin version 7 for 03 Oct | Old total |
| 06:01 | Source advances to 8 | Old total |
| 06:03 | Publish version 7; mark applied=8 incorrectly | Total including v7 only |
| 06:05 | Selector sees 8=8, skips | v8 missing |

## Đánh đổi
Ví dụ đọc khoảng 20 GB thay 900 GB, chưa tính chi phí metadata và các bước xử lý phía sau. Cần quản lý phiên bản, thời hạn lưu snapshot, lock, retry và reconciliation nếu bảng theo dõi mất dấu một thay đổi. Đặt ngân sách theo ngày, ưu tiên ngày có SLA gấp, tránh bỏ vĩnh viễn ngày cũ khi backlog tăng. Nếu mọi ngày đều đổi, chiến lược này không tiết kiệm scan. Nếu hợp đồng chỉ cho sửa hai ngày và scan rẻ, Static Late Data Integrator đơn giản hơn. Nếu chỉ có vài định danh cần sửa và đích hỗ trợ cập nhật đúng cấp độ dữ liệu, Merger có thể giảm phạm vi ghi nhưng cần xử lý delete, version và conflict.""",
            """## A fixed horizon is no longer enough
Consider `daily_sales` on 12 November 2026. The system retains 90 days of `orders_raw`, about 10 GB per date, and any date in that horizon remains eligible for correction. Only 3 October and 10 November have received new orders, adding 40 and 80 to their respective totals. Recomputing all 90 days would read roughly 900 GB against a 30 GB repair budget. Ignoring October violates the business contract. The repair scheduler must discover which historical results no longer represent their source data.

## Select using change evidence
One implementation uses a control table, `partition_state(order_date, source_version, applied_version)`. Versions increase monotonically per date and are assigned only when the matching source data is readable. At the start, source/applied pairs are 7/6 for 3 October, 12/11 for 10 November and 9/9 for 11 November. Select dates whose source version exceeds the applied version, pin each selected version, and recompute from its complete source snapshot. This example concerns a dedicated historical repair job, excluding normal ingestion costs. After publishing the replacement for a date, advance its applied version only to the version actually read. The control mechanism must capture deletions and corrections as well as appended data.

::fig dirty-partitions

| order_date | source_version | applied_version | action |
|---|---:|---:|---|
| 2026-10-03 | 7 | 6 | Repair |
| 2026-11-10 | 12 | 11 | Repair |
| 2026-11-11 | 9 | 9 | Skip |

```sql
SELECT order_date, source_version
FROM partition_state
WHERE source_version > applied_version;
```

This is application-owned metadata, not an Iceberg metadata API. Maximum event time is not reliable change evidence: a newly arrived record may predate every previously observed event.

## Commit and concurrency conditions
A pinned version must correspond to a readable snapshot. An Iceberg target can publish a complete partition replacement atomically within a table commit, but that does not automatically coordinate a separate control table. This design serializes writers for a date using exclusive ownership through destination publication and acknowledgement; if using leases or fencing, the destination must actually reject stale writers. Replacement must be idempotent. A crash after the data commit but before updating the control table leaves the date dirty and permits safe recomputation. If source version 8 arrives while version 7 is being processed, record only version 7 as applied. Version 8 remains pending. A job completion timestamp is not a substitute for the version represented in the output.

## A premature acknowledgement hides work
| Time | State | Reader sees |
|---|---|---|
| 06:00 | Pin version 7 for 03 Oct | Old total |
| 06:01 | Source advances to 8 | Old total |
| 06:03 | Publish version 7; mark applied=8 incorrectly | Total including v7 only |
| 06:05 | Selector sees 8=8, skips | v8 missing |

## Trade-offs and alternatives
The example reads roughly 20 GB instead of 900 GB, excluding metadata and downstream work. In return, the team must maintain change evidence, snapshot retention, writer coordination, retries and periodic reconciliation. Bound work by the scan budget, prioritize time-sensitive dates, and prevent an old date from starving when the backlog grows. If all dates change, this design does not save scanning. A cheap, fixed two-day correction policy favors Static Late Data Integrator. If affected entities can be isolated and the target supports the required grain, a Merger may further reduce writes, but the implementation must handle deletions, versions and conflicts rather than simply appending corrections.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark Writes",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-writes/",
                "note": "Atomic overwrite, static/dynamic partition scope and MERGE behavior.",
            },
        ],
    },
    {
        "id": P("filter-interceptor"),
        "kind": "pattern",
        "group": G,
        "title": vi("Filter Interceptor"),
        "summary": bilingual(
            "Giữ lý do loại bản ghi tại chính ranh giới của điều kiện nghiệp vụ.",
            "Capture the predicate responsible for excluding an otherwise readable record.",
        ),
        "reading": bilingual(
            """## Vì sao số dòng biến mất?
Lấy job Spark ngày 12/11/2026 đọc `orders` để tính số đơn đủ điều kiện thanh toán. Trong 1.000 bản ghi đọc được, 920 có status `PAID` và amount dương, 50 có status khác `PAID`, 20 có status `PAID` nhưng amount không dương, 10 có status `NULL`. Các nhóm không giao nhau trong ví dụ. Kết quả 920 đúng theo chính sách, nhưng bộ phận đối soát cần biết lý do của 80 dòng bị loại. Nếu chỉ `WHERE status = 'PAID' AND amount > 0`, job không để lại dấu vết cho từng trường hợp. Đặc biệt, dùng `WHERE NOT (...)` để lấy phần còn lại không tự bao gồm kết quả UNKNOWN.

## Biến điều kiện thành quyết định có giải thích
Filter Interceptor giữ cùng logic lọc nhưng làm rõ mỗi bản ghi đi qua hay không. Tạo `reason_code` theo thứ tự ưu tiên đã thống nhất, sau đó dùng kết quả này cho cả luồng accepted và excluded. Trong ví dụ, status thiếu được phân biệt với status chưa thanh toán; sau đó kiểm tra amount. Giả sử 20 dòng amount không dương không có NULL. Cột `rule_version` giúp giải thích quyết định khi chính sách thay đổi sau này.

```sql
SELECT order_id, status, amount,
       CASE
         WHEN status IS NULL THEN 'MISSING_STATUS'
         WHEN status <> 'PAID' THEN 'NOT_PAID'
         WHEN amount IS NULL THEN 'MISSING_AMOUNT'
         WHEN amount <= 0 THEN 'INVALID_AMOUNT'
         ELSE 'ACCEPTED'
       END AS reason_code,
       'v1' AS rule_version
FROM orders;
```

::fig filter-reasons

Kết quả phân loại là 920, 50, 20 và 10 theo bốn nhóm đã có dữ liệu; `MISSING_AMOUNT` có zero. Nếu một đơn vừa không thanh toán vừa có amount âm, nó chỉ được gán lý do đầu tiên theo chính sách v1. Nếu yêu cầu biết mọi điều kiện vi phạm, dùng các cờ riêng rồi xây một quy tắc phân luồng duy nhất; tổng số lỗi khi đó có thể lớn hơn số dòng bị loại.

## Điều kiện để số liệu đối soát có ý nghĩa
Spark SQL 3.5 dùng logic ba giá trị: biểu thức so sánh với NULL thường trả UNKNOWN, và WHERE chỉ nhận TRUE. Vì vậy cả điều kiện gốc lẫn phủ định có thể cùng không nhận một dòng NULL. Dùng CASE với nhánh NULL rõ ràng. Giữ `order_id` hoặc identity nguồn ở output audit; nếu một đơn có nhiều bản ghi, đối soát ở mức từng bản ghi chứ không theo số đơn duy nhất. Hai output cần dùng cùng snapshot và rule version; khi công bố riêng, ghi nhận trạng thái của từng output và đối soát trước khi tuyên bố hoàn tất. Không giả định hai sink được commit chung.

## Khi phủ định điều kiện không phải phần bù
| Time | State | Reader sees |
|---|---|---|
| 06:00 | 1,000 decoded | Input 1,000 |
| 06:02 | WHERE admits 920 | 920 accepted |
| 06:03 | NOT predicate captures 70; NULL omitted | 70 explained |
| 06:05 | Explicit classification | 80 explained |

Trong ví dụ giả sử amount của 10 dòng NULL status đều dương, nên phủ định vẫn UNKNOWN. 10 dòng thiếu không được giải thích bằng hai phép lọc. Đây là lỗi đối soát dù số accepted không thay đổi.

## Đánh đổi
Lưu lý do trên từng bản ghi tăng I/O và có thể chứa dữ liệu nhạy cảm; nếu chỉ cần phát hiện drift, dùng số lượng theo reason và version, giữ mẫu có kiểm soát. Nếu phải sửa bản ghi không giải mã được, Dead-Letter phù hợp hơn. Nếu một quy tắc phải chặn cả dataset trước publish, xem Constraints Enforcer hoặc Audit-Write-Audit-Publish. Không thay đổi predicate chỉ để làm cho tỷ lệ loại trông đẹp hơn.""",
            """## Where did the rows go?
On 12 November 2026, a Spark job reads `orders` to determine which orders qualify for payment reporting. Of 1,000 readable records, 920 have status `PAID` and a positive amount, 50 have another status, 20 are paid but have a nonpositive amount, and 10 have a null status. The groups are disjoint in this example. The output count of 920 is correct, yet reconciliation requires an explanation for the other 80. A plain `WHERE status = 'PAID' AND amount > 0` produces the desired rows but does not preserve the reason for exclusion. Adding a second filter with the negated predicate does not automatically account for unknown results.

## Make the filtering decision explainable
Filter Interceptor preserves the business predicate while making its decision observable. Derive a `reason_code` with an explicit priority, then use that common classification for accepted and excluded outputs. Missing status differs from an unpaid order; amount is evaluated afterwards. Assume the 20 nonpositive amounts are non-null. Record `rule_version` so a later policy change does not make historical decisions impossible to explain.

```sql
SELECT order_id, status, amount,
       CASE
         WHEN status IS NULL THEN 'MISSING_STATUS'
         WHEN status <> 'PAID' THEN 'NOT_PAID'
         WHEN amount IS NULL THEN 'MISSING_AMOUNT'
         WHEN amount <= 0 THEN 'INVALID_AMOUNT'
         ELSE 'ACCEPTED'
       END AS reason_code,
       'v1' AS rule_version
FROM orders;
```

::fig filter-reasons

The observed groups contain 920, 50, 20 and 10 rows; `MISSING_AMOUNT` has zero. An order that is both unpaid and negative receives only the first matching reason under version v1. If analysts require every violated condition, retain independent boolean flags and derive a single routing outcome from them. Counts of individual violations can then exceed the number of excluded records, which is an important distinction when presenting reconciliation statistics.

## Conditions for meaningful reconciliation
Spark SQL 3.5 uses three-valued logic: comparisons involving null generally yield UNKNOWN, and WHERE retains only TRUE. Consequently, neither a predicate nor its negation necessarily retains a null row. Explicit null branches avoid that ambiguity. Keep a record-level identity in the audit output; if one order has multiple records, reconcile at the record grain rather than the distinct order grain. Both output branches must use the same input snapshot and rule version. If published independently, track their completion and reconcile before claiming both are complete. Do not presume a transaction spanning two unrelated destinations. The reason vocabulary should also remain stable enough that operational alerts can distinguish an expected exclusion from a sudden increase in missing data.

## Negation is not a complete complement
| Time | State | Reader sees |
|---|---|---|
| 06:00 | 1,000 decoded | Input 1,000 |
| 06:02 | WHERE admits 920 | 920 accepted |
| 06:03 | NOT predicate captures 70; NULL omitted | 70 explained |
| 06:05 | Explicit classification | 80 explained |

Assume all ten null-status rows have positive amounts, so the negated predicate remains UNKNOWN for them. Ten rows disappear from both branches even though the accepted count is unchanged.

## Trade-offs and alternatives
Record-level reasons increase storage and can expose sensitive fields. If monitoring only needs drift signals, aggregate counts by reason and rule version and retain controlled samples. Dead-Letter addresses records that cannot be decoded; dataset-wide publication gates belong to Constraints Enforcer or Audit-Write-Audit-Publish. Do not loosen the predicate merely to improve an acceptance-rate metric. A good test includes multiple failed conditions and unknown values, verifies the precedence policy, and demonstrates that every input identity has exactly one routing disposition.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Spark 3.5.8 — NULL Semantics",
                "url": "https://spark.apache.org/docs/3.5.8/sql-ref-null-semantics.html",
                "note": "Three-valued logic; filter only accepts TRUE.",
            },
            {
                "title": "Spark 3.5.8 — CASE Clause",
                "url": "https://spark.apache.org/docs/3.5.8/sql-ref-syntax-qry-select-case.html",
                "note": "Searched CASE syntax and boolean conditions.",
            },
        ],
    },
    {
        "id": P("checkpointer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Checkpointer"),
        "summary": bilingual(
            "Lưu tiến độ và state tương thích để khôi phục, không tự bảo đảm tác động ở hệ thống đích đúng một lần.",
            "Restore consistent progress and state without assuming external effects occur exactly once.",
        ),
        "reading": bilingual(
            """## Job chết sau khi đã ghi kết quả
Lấy stream `payment_events` ngày 12/11/2026, một Kafka partition, Flink 1.20 tính tổng theo merchant và ghi từng payment vào PostgreSQL `payments`. Giả sử checkpoint C1 hoàn thành lúc 09:00 lưu next offset 100 và state tổng 5.000. Sau đó job xử lý offsets 100–109, mỗi event trị giá 50, ghi thành công mười dòng. Job chết trước checkpoint kế tiếp. Nếu chỉ lưu offset 110 mà không lưu state tương ứng thì sau restart state 5.000 thiếu 500. Nếu replay từ offset 100 mà sink append không chống trùng, mười dòng có thể xuất hiện hai lần.

## Khôi phục một ranh giới nhất quán
Checkpointer lưu điểm tiến trình có thể khôi phục cùng state tương ứng. Flink kết hợp checkpoint và replay: khi khôi phục C1, source quay về vị trí đã lưu, toán tử khôi phục tổng 5.000 và xử lý lại 100–109. State logic sau replay là 5.500, không phải 6.000. Nhưng giao dịch PostgreSQL trước crash đã ghi mười dòng; checkpoint không tự rollback các giao dịch đó. Với payment bất biến, có thể dùng `event_id` làm primary key và insert có xử lý conflict; mỗi lần replay chỉ được coi là thành công sau khi commit đích hoặc xác nhận identity đã tồn tại đúng nội dung.

::fig checkpoint-replay

```sql
INSERT INTO payments (event_id, merchant_id, amount)
VALUES ('p100', 'm1', 50)
ON CONFLICT (event_id) DO NOTHING;
```

Giả sử `p100` luôn đại diện cùng một payment bất biến; ứng dụng kiểm tra conflict có nội dung khác và báo lỗi. Không dùng `DO NOTHING` để bỏ qua một correction hợp lệ. Để bảo đảm không mất dữ liệu, sink trong thiết kế này phải chờ các ghi cần thiết hoàn tất trước khi xác nhận checkpoint tương ứng; chỉ có primary key là chưa đủ.

## Điều kiện và phạm vi cam kết
| System | Recovery | External effects |
|---|---|---|
| Flink 1.20 | Enable checkpointing; durable storage; replayable source | End-to-end guarantee requires compatible sink behavior |
| Spark 3.5 micro-batch | Persistent `checkpointLocation` and compatible query | `foreachBatch` defaults to at-least-once; design destination deduplication |

Flink mặc định chưa bật checkpointing; cấu hình interval theo RTO, tải và chi phí state, lưu vào storage bền vững. Spark `foreachBatch` có batch ID để xây cơ chế chống ghi lặp, nhưng phải gắn nó với định danh query phù hợp và commit đích. Không chia sẻ tùy tiện checkpoint cho query khác. Source retention cần đủ để đọc lại từ checkpoint cũ nhất còn được dùng. Thử restore và đo thời gian thật, không coi interval là RTO.

## Khi sink không chống lặp
| Time | State | Reader sees |
|---|---|---|
| 09:00 | C1: next offset 100; sum 5,000 | Previous rows |
| 09:01 | 100–109 written; state 5,500 | 10 new rows |
| 09:02 | Crash before C2 | 10 new rows |
| 09:03 | Restore C1; replay; append again | 20 new rows |

Khôi phục state đúng nhưng sink sai. Nếu dùng khóa và hợp đồng ở trên, lần replay giữ mười identity duy nhất. Theo dõi checkpoint age, thời gian hoàn thành và lỗi sink; một checkpoint đang chạy chưa phải điểm khôi phục đã hoàn tất.

## Đánh đổi
Checkpoint thường xuyên có thể giảm lượng replay nhưng thêm I/O và coordination; state lớn hoặc backlog có thể kéo dài thời gian checkpoint. Nếu batch nhỏ, đọc lại đầy đủ với idempotency có thể đơn giản hơn tự xây checkpoint chi tiết. Nếu bắt buộc đồng nhất tác động ở nhiều đích, cần transactional protocol hoặc thiết kế reconciliation riêng. Checkpointer phối hợp với Windowed Deduplicator và Idempotency; không thay chúng.""",
            """## Failure after a destination write
Consider `payment_events` on 12 November 2026. A single Kafka partition feeds a Flink 1.20 job that aggregates payments by merchant and writes individual events to PostgreSQL `payments`. Assume checkpoint C1 completes at 09:00 with next offset 100 and aggregate state of 5,000. The job subsequently processes offsets 100–109, each worth 50, and commits ten destination rows. It fails before the next checkpoint completes. Saving offset 110 without the corresponding state would restore a total missing 500. Replaying from 100 into an unprotected append destination can instead produce ten duplicate rows.

## Restore a consistent boundary
Checkpointer preserves a recoverable progress position and compatible state. Flink combines checkpoints with source replay. Restoring C1 returns the source to its recorded position and the operator to a total of 5,000. Reprocessing offsets 100–109 produces logical state of 5,500, not 6,000. However, the PostgreSQL transactions that completed before the failure are external effects; the checkpoint does not undo them. For immutable payments, this design uses `event_id` as a primary key and conflict-aware insertion. An attempt succeeds only once its destination write commits or an existing identity is confirmed to represent the same payment.

::fig checkpoint-replay

```sql
INSERT INTO payments (event_id, merchant_id, amount)
VALUES ('p100', 'm1', 50)
ON CONFLICT (event_id) DO NOTHING;
```

Assume `p100` always represents the same immutable event. The application must detect conflicting content rather than silently accepting it. A legitimate correction needs a different contract. To avoid loss, the sink design must also finish the required durable writes before acknowledging the corresponding checkpoint; a primary key alone is not a delivery guarantee. These conditions are part of the proposed integration, not features attributed automatically to every JDBC connector.

## Conditions and guarantee boundaries
| System | Recovery | External effects |
|---|---|---|
| Flink 1.20 | Enable checkpointing; durable storage; replayable source | End-to-end guarantees require compatible sink behavior |
| Spark 3.5 micro-batch | Persistent `checkpointLocation` and compatible query | `foreachBatch` defaults to at-least-once; design destination deduplication |

Flink disables checkpointing by default. Choose an interval based on recovery objectives, state workload and overhead, and use durable checkpoint storage. Spark supplies a batch ID to `foreachBatch` that can help deduplicate output, but the destination must apply it within an appropriate query identity and commit boundary. Do not reuse a checkpoint indiscriminately for a different query. Source retention must cover the oldest checkpoint that may be restored. Test actual recovery time rather than treating the configured checkpoint interval as a recovery-time objective.

## Correct state, duplicated effects
| Time | State | Reader sees |
|---|---|---|
| 09:00 | C1: next offset 100; sum 5,000 | Previous rows |
| 09:01 | 100–109 written; state 5,500 | 10 new rows |
| 09:02 | Crash before C2 | 10 new rows |
| 09:03 | Restore C1; replay; append again | 20 new rows |

The restored operator state is correct while the sink is wrong. With the key and integration contract described above, replay preserves ten unique destination identities. Monitor checkpoint age, completion duration and sink failures; an in-progress checkpoint is not yet a completed recovery point.

## Trade-offs and alternatives
More frequent checkpoints can reduce replay work but add storage and coordination overhead. Large state or congestion can prolong checkpoint completion. A small batch with deterministic, idempotent full recomputation may not need fine-grained progress tracking. Coordinated effects across multiple destinations need a transactional protocol or an explicit reconciliation design. Checkpointer complements Windowed Deduplicator and the Idempotency family; it does not replace them.""",
        ),
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 3 — public contents",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch03.html",
                "note": "Names and chapter membership only.",
            },
            {
                "title": "Flink 1.20 — Checkpointing",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/",
                "note": "Checkpoint enablement and durable storage configuration.",
            },
            {
                "title": "Flink 1.20 — Stateful Stream Processing",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/concepts/stateful-stream-processing/",
                "note": "Consistent source positions, state and replay.",
            },
            {
                "title": "Flink 1.20 — Fault Tolerance Guarantees",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/connectors/datastream/guarantees/",
                "note": "Source and sink participation in end-to-end guarantees.",
            },
            {
                "title": "Spark 3.5.8 — Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.8/structured-streaming-programming-guide.html",
                "note": "Watermark semantics, deduplication, checkpoint recovery and sink guarantees.",
            },
            {
                "title": "PostgreSQL 16 — INSERT",
                "url": "https://www.postgresql.org/docs/16/sql-insert.html",
                "note": "ON CONFLICT behavior and conflict target.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Primary key uniqueness and non-null requirement.",
            },
            {
                "title": "PostgreSQL 16 — Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Atomicity and visibility of database transaction changes.",
            },
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-dlq-continuity",
        "title": vi("20 message không đọc được"),
        "kind": "single",
        "node": P("dead-letter"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Phân biệt lỗi bản ghi và lỗi toàn job."),
        "tags": ["pattern:dead-letter", "tool:kafka-connect"],
        "prompt": vi(
            "Bạn vận hành Kafka Connect sink cho topic `orders` vào ngày 12/11. Trong 10.000 message nhận được, 20 message không qua converter vì một producer gửi `amount` sai schema. Kho dữ liệu đích vẫn hoạt động bình thường. Đội producer chỉ có thể sửa vào ngày hôm sau; trong khi đó 9.980 message hợp lệ phải tới đích trong vòng hai phút. Đội vận hành còn phải xác định và phát lại từng message lỗi sau khi sửa. Bạn chọn phương án nào?"
        ),
        "hints": [
            vi("Lỗi có ảnh hưởng mọi message không?"),
            vi("Đội sửa lỗi cần nhận diện lại 20 message."),
        ],
        "options": [
            opt(
                "Tạm dừng task ở lỗi đầu tiên, giữ offset và phát lại khi producer đã sửa.",
                "Giữ khả năng phục hồi nhưng các message hợp lệ phía sau phải chờ đến ngày hôm sau.",
            ),
            opt(
                "Tiếp tục message hợp lệ, lưu riêng message lỗi kèm định danh và trạng thái sửa.",
                "Giữ SLA cho phần hợp lệ và cho phép xác định từng message cần sửa.",
            ),
            opt(
                "Cho phép bỏ qua lỗi converter, ghi số lỗi theo partition và phát lại cả ngày khi sửa.",
                "Không xác định được đúng message cần sửa từ số đếm; phát lại cả ngày tạo phạm vi không cần thiết.",
            ),
            opt(
                "Tăng thời gian retry converter và giữ task chạy đến khi producer gửi schema mới.",
                "Retry cùng payload sai schema không sửa lỗi và làm chậm phần dữ liệu hợp lệ.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Lỗi chỉ ảnh hưởng từng message, không ảnh hưởng khả năng ghi của sink. Vì vậy có thể tiếp tục chuyển 9.980 message hợp lệ, đồng thời lưu định danh nguồn và bằng chứng lỗi để sửa 20 message còn lại. Chỉ đánh dấu những message đó đã xử lý sau khi có kết quả ghi bền vững hoặc quyết định loại bỏ theo nghiệp vụ. Đếm số lỗi mà không giữ định danh sẽ không đủ cho việc phát lại có chọn lọc."
        ),
        "tradeoff": vi("Tốn thêm storage và ownership cho replay."),
        "changes_when": vi("Nếu yêu cầu atomic cả lô, chặn publish có thể hợp lý."),
        "follow_up": vi("Bạn sẽ đo backlog sửa lỗi như thế nào?"),
    },
    {
        "id": "sys-dlq-outage",
        "title": vi("Đích mất kết nối"),
        "kind": "single",
        "node": P("dead-letter"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt cấu hình tolerance với khả năng phục hồi lỗi hệ thống."),
        "tags": ["pattern:dead-letter", "tool:kafka-connect"],
        "prompt": vi(
            "Sau khi xử lý 20 message lỗi converter trong luồng `orders` ngày 12/11, task bắt đầu nhận lỗi kết nối trên mọi lần ghi. Kho đích đang ngừng hoạt động; topic Kafka vẫn giữ dữ liệu đủ để phát lại. Bạn chưa kiểm thử khả năng báo lỗi tại sink của connector hiện tại. SLA hai phút có thể bị vi phạm trong thời gian sự cố, nhưng không được mất đơn hoặc báo đã giao khi chưa ghi được. Bạn sẽ cấu hình và vận hành task như thế nào?"
        ),
        "hints": [
            vi("So sánh phạm vi lỗi lúc converter hỏng và lúc mất kết nối."),
            vi("Dữ liệu còn ở đâu nếu đích chưa nhận được?"),
            vi("Khả năng báo lỗi tại sink đã được kiểm thử đến mức nào?"),
        ],
        "options": [
            opt(
                "Tăng tolerance, giữ task hoạt động và dựa vào báo lỗi của connector để phát lại.",
                "Khả năng báo lỗi của connector tại sink chưa được xác nhận; không thể dựa vào đó để bảo vệ dữ liệu.",
            ),
            opt(
                "Chuyển sang topic dự phòng, tiếp tục xác nhận đã giao và đồng bộ lại khi đích phục hồi.",
                "Topic dự phòng có thể là một thiết kế hợp lệ nếu có hợp đồng bàn giao, nhưng trạng thái đã giao ở đây không đúng.",
            ),
            opt(
                "Kéo dài retry tới khi kết nối trở lại, không chuyển trạng thái sự cố nếu task vẫn chạy.",
                "Retry có thể phù hợp, nhưng không báo SLA bị vi phạm và không có chính sách kết thúc retry.",
            ),
            opt(
                "Giới hạn retry, giữ vị trí có thể phát lại và tạm dừng kèm cảnh báo khi vẫn lỗi.",
                "Không coi lỗi hạ tầng là lỗi riêng từng bản ghi; bảo vệ dữ liệu và báo sự cố đúng lúc.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Lỗi kết nối xảy ra với mọi lần ghi nên không còn là lỗi độc lập của từng message. `errors.tolerance=all` không bảo đảm mọi lỗi do connector hoặc dịch vụ đích gây ra đều được ghi DLQ. Trong thời gian đích chưa phục hồi, cần bảo vệ vị trí đọc có thể phát lại, giới hạn retry theo chính sách và báo sự cố khi vượt ngưỡng. Nếu chưa biết kết quả ghi cuối cùng, đích cũng cần cơ chế chống ghi lặp khi khôi phục."
        ),
        "tradeoff": vi("Tạm dừng làm tăng lag nhưng bảo vệ khả năng khôi phục."),
        "changes_when": vi(
            "Nếu sink hỗ trợ giao dịch và reconnect tự động, có thể tinh chỉnh recovery."
        ),
        "follow_up": vi("Kịch bản test khi topic ngoại lệ không ghi được?"),
    },
    {
        "id": "sys-dlq-replay",
        "title": vi("Phát lại sau khi sửa converter"),
        "kind": "single",
        "node": P("dead-letter"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế replay và đối soát theo identity nguồn."),
        "tags": ["pattern:dead-letter", "tool:kafka-connect"],
        "prompt": vi(
            "Đội producer đã sửa converter cho 20 message `orders` bị cách ly ngày 12/11. Worker phát lại có thể mất kết nối ngay sau khi kho đích commit, trước khi cập nhật trạng thái xử lý. Mỗi message đại diện một sự kiện bất biến có định danh nguồn ổn định; payload chứa thông tin khách hàng chỉ nhóm được cấp quyền mới được đọc. Bạn cần cho phép worker retry mà không tạo thêm đơn hàng và vẫn đối soát được từng message. Hợp đồng xử lý nào phù hợp nhất?"
        ),
        "hints": [
            vi("Hai lần chạy có thể ghi cùng identity."),
            vi("Phạm vi truy cập payload và metadata lỗi có giống nhau không?"),
            vi("Pending khác với accepted."),
        ],
        "options": [
            opt(
                "Ghi chống lặp theo định danh nguồn, xác nhận sau commit và phân quyền đọc payload.",
                "Giữ được định danh ổn định, thời điểm xác nhận đúng và quyền truy cập cần thiết.",
            ),
            opt(
                "Ghi theo ID lần replay, lưu ánh xạ tới định danh nguồn và phân quyền đọc payload.",
                "Ánh xạ phục vụ audit nhưng khóa ghi thay đổi giữa các lần thử, nên không chống ghi lặp.",
            ),
            opt(
                "Đánh dấu đã sửa theo định danh nguồn trước khi ghi, sau đó retry các lỗi được trả về.",
                "Crash không trả lỗi sau bước đánh dấu có thể làm mất dấu bản ghi chưa ghi.",
            ),
            opt(
                "Ghi append theo định danh nguồn, đối soát và xóa bản sao bằng job cuối ngày.",
                "Có thể phát hiện trùng sau đó nhưng không đáp ứng yêu cầu không nhân đôi tác động khi retry.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Nếu worker chết sau khi đích commit, lần phát lại sẽ gặp cùng định danh nguồn. Ghi theo định danh ổn định với cơ chế chống lặp tại đích cho phép retry mà không tạo thêm tác động; cần xác minh nội dung nếu cùng khóa lại mang dữ liệu khác. Chỉ sau khi xác nhận ghi thành công mới chuyển trạng thái sửa lỗi. Việc lưu bằng chứng theo chính sách phân quyền giúp truy vết mà không mở quyền đọc payload cho mọi người."
        ),
        "tradeoff": vi("Kiểm soát quyền và đối soát tăng chi phí nhưng giảm nguy cơ mất dấu."),
        "changes_when": vi("Nếu một event có correction hợp lệ, thêm version và quy tắc cập nhật."),
        "follow_up": vi("Đối soát theo offset hay order_id khi một order có nhiều event?"),
        "spoken": vi(
            "Tôi sẽ lưu identity nguồn và trạng thái sửa. Payload chỉ truy cập theo quyền. Replay sử dụng khóa ổn định và ghi idempotent. Sau khi ghi bền vững mới xác nhận kết quả. Tôi sẽ đo backlog và đối soát số identity chưa giải quyết."
        ),
        "pitfalls": [vi("Coi DLQ count là số order mất"), vi("Đánh dấu repaired trước commit")],
    },
    {
        "id": "sys-wd-key",
        "title": vi("Hai thanh toán cùng amount"),
        "kind": "single",
        "node": P("windowed-deduplicator"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Chọn định danh đúng cấp độ sự kiện thay vì giá trị nghiệp vụ."),
        "tags": ["pattern:windowed-deduplicator", "tool:spark"],
        "prompt": vi(
            "Trong luồng `payments` ngày 12/11, sự kiện `p17` có giá trị 50 và event time 09:00. Producer gửi lại cùng `event_id` nhưng ghi timestamp mới là 09:04. Sự kiện `p18` là một giao dịch độc lập, cùng giá trị 50, có thể thuộc cùng merchant. Cả ba bản ghi tới trong phạm vi mà operator có thể nhận và loại trùng; `event_id` là định danh bất biến của mỗi lần thanh toán. Bạn chọn khóa nào để tổng tiền đúng là 100?"
        ),
        "hints": [
            vi("Hai amount bằng nhau chưa chắc cùng payment."),
            vi("Timestamp của p17 thay đổi khi gửi lại."),
        ],
        "options": [
            opt("amount", "Loại nhầm p18."),
            opt("event_id, event_time", "Hai bản p17 có khóa khác."),
            opt("event_id", "Giữ hai identity thực và loại bản gửi lại."),
            opt("merchant_id, amount", "Hai giao dịch cùng merchant và amount có thể bị gộp."),
        ],
        "correct": [2],
        "explain": vi(
            "Khóa loại trùng phải biểu diễn một lần thanh toán thực sự. `p17` có hai bản sao khác timestamp nhưng cùng `event_id`, còn `p18` có định danh khác dù cùng amount. Dùng `event_id` giữ lại đúng hai giao dịch. Đưa timestamp biến đổi hoặc amount vào quyết định nhận dạng sẽ làm lọt bản sao hoặc loại nhầm giao dịch hợp lệ."
        ),
        "tradeoff": vi("Khóa event không tự xử lý correction nếu reuse identity."),
        "changes_when": vi("Nếu status update là event riêng, cần identity theo event/version."),
        "follow_up": vi("Nếu event_id bị null thì sao?"),
    },
    {
        "id": "sys-wd-replay",
        "title": vi("Replay sau khi state hết hạn"),
        "kind": "single",
        "node": P("windowed-deduplicator"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Giải thích giới hạn event-time và state."),
        "tags": ["pattern:windowed-deduplicator", "tool:spark"],
        "prompt": vi(
            "Luồng `payments` ngày 12/11 đã ghi `p17` và `p18` vào đích, mỗi giao dịch 50. Spark 3.5 dùng `dropDuplicatesWithinWatermark` với ngưỡng 10 phút và khóa `event_id`. Đến lần quan sát lúc 09:40, các sự kiện khác đã làm watermark tiến đủ xa; giả sử theo thiết lập kiểm thử, state của `p17` đã được dọn. Producer phát lại `p17` với event time mới đủ để operator chấp nhận. Đích ghi append, không có ràng buộc định danh. Nếu lần ghi này thành công, số tiền trong đích sẽ là bao nhiêu?"
        ),
        "hints": [
            vi("Xác định điều gì đã được quan sát về state trước lúc replay."),
            vi("So sánh event time của bản replay với điều kiện nhận dữ liệu."),
            vi("Đích có kiểm tra định danh khi ghi hay không?"),
        ],
        "options": [
            opt(
                "100, vì khóa `event_id` tiếp tục được kiểm tra trong toàn bộ lịch sử đã ghi.",
                "Operator không giữ lịch sử vô hạn; đích không có ràng buộc định danh.",
            ),
            opt(
                "150, vì `p17` có thể được phát thêm một lần và đích ghi thêm 50.",
                "Đúng với hai giả thiết state đã dọn và timestamp mới được chấp nhận.",
            ),
            opt(
                "100, vì event time ban đầu của `p17` sẽ được dùng khi kiểm tra bản replay.",
                "Bản replay mang timestamp mới; không có state cũ để dùng lại timestamp ban đầu.",
            ),
            opt(
                "100, vì checkpoint trước đó vẫn buộc operator dùng toàn bộ các khóa đã xử lý.",
                "Checkpoint lưu state nhất quán tại một thời điểm, không buộc operator giữ khóa đã dọn.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Watermark không phải TTL tính từ 09:01 theo giờ hệ thống. Đề đã xác định riêng hai điều kiện: state chứa `p17` không còn và timestamp của bản phát lại đủ mới để operator nhận. Khi đó `p17` có thể được phát như một sự kiện chưa từng thấy; nếu sink append thành công, tổng 100 tăng thành 150. Nếu timestamp cũ hơn watermark hoặc đích có cơ chế chống lặp, kết quả có thể khác."
        ),
        "tradeoff": vi(
            "State dài hơn giảm rủi ro trong phạm vi, không thay thế uniqueness lâu dài."
        ),
        "changes_when": vi("Nếu replay giữ event_time cũ, có thể bị loại do quá muộn."),
        "follow_up": vi("Bạn kiểm thử timestamp mới và cũ ra sao?"),
    },
    {
        "id": "sys-wd-finance",
        "title": vi("Giữ state hữu hạn, tiền không được cộng hai lần"),
        "kind": "single",
        "node": P("windowed-deduplicator"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Tách chống lặp gần thời gian thực khỏi ràng buộc tài chính dài hạn."),
        "tags": ["pattern:windowed-deduplicator", "tool:spark", "tool:postgresql"],
        "prompt": vi(
            "Nhóm thanh toán dùng Spark 3.5 cho `payments`. Phần lớn bản sao của `p17` có event time cách nhau dưới 10 phút, nhưng một lần phát lại sau sự cố có thể xảy ra sau bảy ngày với timestamp mới. Tài nguyên state chỉ đủ cho khoảng 10 phút thông thường. Đích PostgreSQL hiện tại phải giữ một dòng cho mỗi `event_id` bất biến, kể cả khi replay dài ngày. Sự kiện hợp lệ đến muộn vẫn cần một đường sửa riêng. Bạn chọn thiết kế nào?"
        ),
        "hints": [
            vi("Ngưỡng 10 phút không bao phủ 7 ngày."),
            vi("Định danh bất biến có thể được giữ lâu hơn state ở đâu?"),
            vi("Không được bỏ bản ghi mới chỉ vì amount trùng."),
        ],
        "options": [
            opt(
                "Mở rộng watermark lên bảy ngày, tiếp tục append và cấp thêm dung lượng state khi cần.",
                "Vượt giới hạn tài nguyên đã nêu và không bảo vệ replay ngoài khoảng đó.",
            ),
            opt(
                "Giữ watermark 10 phút, chạy job đối soát cuối ngày và xóa các dòng trùng sau công bố.",
                "Có thể sửa sau nhưng không ngăn thanh toán bị cộng hai lần trong thời gian chờ.",
            ),
            opt(
                "Giữ watermark 10 phút, lưu riêng mọi sự kiện ngoài ngưỡng và không tích hợp lại.",
                "Sự kiện hợp lệ chưa từng được ghi cũng có thể nằm ngoài ngưỡng; không đáp ứng yêu cầu sửa.",
            ),
            opt(
                "Giữ watermark 10 phút, dùng khóa duy nhất tại đích và có luồng sửa dữ liệu muộn.",
                "Giới hạn state và bảo vệ định danh lâu dài, không bỏ sự kiện muộn hợp lệ.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Hai ràng buộc yêu cầu hai lớp bảo vệ. State hữu hạn giảm số bản sao phải xử lý trong luồng thời gian thực, nhưng không lưu toàn bộ lịch sử định danh. PostgreSQL có thể giữ khóa duy nhất lâu dài và áp dụng chính sách ghi lại không nhân đôi tác động, với kiểm tra nội dung khi gặp xung đột. Đường xử lý dữ liệu muộn bảo vệ những sự kiện chưa được ghi, thay vì đánh đồng mọi bản phát lại với bản sao đã xử lý."
        ),
        "tradeoff": vi("Index và kiểm tra conflict có chi phí ghi."),
        "changes_when": vi("Nếu sự kiện có update, dùng version-aware merge thay DO NOTHING."),
        "follow_up": vi("Tại sao không dùng watermark 7 ngày?"),
        "spoken": vi(
            "Tôi chọn event_id bất biến. Fast path giảm bản sao thông thường bằng state hữu hạn. Sink giữ uniqueness lâu dài. Các event muộn chưa từng ghi vẫn có quy trình tích hợp. Tôi sẽ thử replay sau bảy ngày và kiểm tra tổng không tăng hai lần."
        ),
        "pitfalls": [vi("Dùng amount làm identity"), vi("Coi watermark là TTL wall-clock")],
    },
    {
        "id": "sys-ld-window",
        "title": vi("Một lần giao hàng đến sau cửa sổ"),
        "kind": "single",
        "node": P("late-data-detector"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Xác định event time và ranh giới cửa sổ."),
        "tags": ["pattern:late-data-detector", "tool:flink"],
        "prompt": vi(
            "Dashboard giao hàng nhóm dữ liệu theo event time. Ngày 12/11, cửa sổ 09:00–09:05 của `deliveries` đã công bố count 2. Sự kiện `d3` xảy ra lúc 09:03 nhưng chỉ tới lúc 09:12; Flink dùng allowed lateness bằng 0 và cửa sổ đã hết hạn theo watermark. Chủ báo cáo yêu cầu vẫn phản ánh đúng thời điểm giao hàng, không đổi cách phân nhóm hiện có. Bạn sẽ xử lý `d3` như thế nào?"
        ),
        "hints": [vi("Event thuộc cửa sổ nào?"), vi("Cửa sổ còn nhận được dữ liệu không?")],
        "options": [
            opt(
                "Giữ `d3` trong cửa sổ lúc nhận và bổ sung nhãn event time để người đọc lọc.",
                "Nhãn không sửa được count của cửa sổ event time gốc.",
            ),
            opt(
                "Tăng allowed lateness cho lần chạy sau, giữ nguyên kết quả đã công bố hôm nay.",
                "Thay đổi cấu hình tương lai không sửa kết quả của cửa sổ đã hết hạn.",
            ),
            opt(
                "Lưu `d3` vào raw, báo số sự kiện muộn tổng hợp theo ngày và không sửa cửa sổ cũ.",
                "Có dấu vết nhưng không đáp ứng yêu cầu sửa KPI theo event time.",
            ),
            opt(
                "Lưu `d3` kèm cửa sổ gốc, đối soát định danh và chuyển sang quy trình tính lại.",
                "Giữ thời điểm nghiệp vụ, kiểm tra chưa tính trùng và sửa đúng cửa sổ.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "`d3` thuộc cửa sổ 09:00–09:05 theo event time, không thuộc cửa sổ lúc hệ thống nhận bản ghi. Khi cửa sổ đã hết hạn, việc lưu lại sự kiện cùng cửa sổ gốc cung cấp đầu vào cho quy trình sửa kết quả. Nếu đối soát xác nhận `d3` là giao dịch chưa được tính, count sẽ được sửa từ 2 thành 3. Định tuyến dữ liệu muộn không tự thay đổi kết quả đã công bố."
        ),
        "tradeoff": vi("Cần thêm luồng và job sửa."),
        "changes_when": vi("Nếu báo cáo theo arrival time, cách phân nhóm thay đổi."),
        "follow_up": vi("Count đúng sau sửa là bao nhiêu?"),
    },
    {
        "id": "sys-ld-boundary",
        "title": vi("Cửa sổ phát lần đầu chưa chắc hết hạn"),
        "kind": "single",
        "node": P("late-data-detector"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt watermark và allowed lateness."),
        "tags": ["pattern:late-data-detector", "tool:flink"],
        "prompt": vi(
            "Bạn điều chỉnh luồng `deliveries` để chấp nhận thêm dữ liệu sau lần công bố đầu tiên. Cửa sổ 09:00–09:05 ngày 12/11 đã phát count 2. Allowed lateness được đặt 10 phút, Flink 1.20 dùng event-time window và trigger mặc định cho event time. Khi `d3` (event time 09:03) tới lúc 09:12, watermark của operator là 09:12. Đích phải duy trì một kết quả hiện hành cho mỗi cửa sổ. Bạn dự đoán điều gì xảy ra?"
        ),
        "hints": [
            vi("Phân biệt lần phát đầu tiên với thời điểm dọn state."),
            vi("Xác định ranh giới từ cuối cửa sổ và allowed lateness."),
            vi("Đích lưu một kết quả cho mỗi cửa sổ bằng cách nào?"),
        ],
        "options": [
            opt(
                "`d3` có thể vào cửa sổ gốc và phát count mới; đích cần cập nhật theo cửa sổ.",
                "Watermark chưa đến ranh giới cleanup, trigger mặc định có thể phát thêm kết quả.",
            ),
            opt(
                "`d3` vào late side output ngay sau lần phát đầu; đích giữ count ban đầu.",
                "Allowed lateness cho phép nhận thêm trước khi hết hạn.",
            ),
            opt(
                "`d3` được giữ trong state nhưng chỉ phát khi watermark tới cuối allowed lateness.",
                "Trigger event time mặc định có thể phát ngay khi nhận bản ghi muộn còn hợp lệ.",
            ),
            opt(
                "`d3` được cộng vào cửa sổ gốc nhưng chỉ hiện trong checkpoint, không ra đích.",
                "Checkpoint và phát kết quả là hai cơ chế khác nhau; không có quy tắc như vậy ở đây.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Lần phát kết quả đầu tiên không đồng nghĩa với việc state cửa sổ đã bị dọn. Với allowed lateness 10 phút, watermark 09:12 vẫn chưa đến ranh giới dọn state xấp xỉ 09:15 trong ví dụ. `d3` có thể được nhận vào cửa sổ gốc và trigger mặc định có thể phát lại kết quả count 3. Đích cần cập nhật kết quả của cùng cửa sổ thay vì cộng cả count 2 và count 3 như hai cửa sổ độc lập."
        ),
        "tradeoff": vi("State sống lâu hơn và có thể nhiều lần phát."),
        "changes_when": vi("Nếu watermark vượt 09:15, d3 thuộc đường quá muộn theo giả định."),
        "follow_up": vi("Side output khác main update thế nào?"),
    },
    {
        "id": "sys-ld-audit",
        "title": vi("Truy vết từng sự kiện quá muộn"),
        "kind": "single",
        "node": P("late-data-detector"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế audit không gán nhầm guarantee của engine."),
        "tags": ["pattern:late-data-detector", "tool:spark"],
        "prompt": vi(
            "Nhóm vận hành chuyển pipeline `deliveries` ngày 12/11 sang Spark 3.5 Structured Streaming. Khi đối soát cửa sổ 09:00–09:05, `d3` có trong raw nhưng không được tính vào kết quả hiện tại. Trong một tuần, bạn phải bổ sung khả năng truy vết từng sự kiện cần sửa; raw vẫn giữ định danh và có thể đọc lại. Bạn không được thay đổi định nghĩa KPI hoặc coi watermark cuối query là bằng chứng chính xác của mọi dòng Spark đã loại. Thiết kế audit nào phù hợp?"
        ),
        "hints": [
            vi("Phân biệt quy tắc ứng dụng với quyết định operator."),
            vi("Raw có thể dùng đối soát."),
            vi("Cần identity của event bị thiếu."),
        ],
        "options": [
            opt(
                "Đánh dấu record đến chậm quá 5 phút so với processing time và dùng danh sách đó làm dropped log.",
                "Đo độ trễ theo đồng hồ khác với quyết định của operator dựa vào watermark.",
            ),
            opt(
                "Lưu watermark cuối mỗi batch, so với event time rồi coi mọi record cũ hơn là bị loại.",
                "Ranh giới này không đủ chứng minh quyết định đối với từng record trong aggregation.",
            ),
            opt(
                "Lưu raw, ghi ranh giới phân loại riêng và đối soát định danh với bằng chứng đóng góp.",
                "Cho phép truy vết mà không gán nhầm quy tắc ứng dụng cho Spark.",
            ),
            opt(
                "Tái tính tổng từ raw theo cửa sổ, ghi chênh lệch count và lưu mẫu record muộn.",
                "Phát hiện sai số nhưng không đủ để truy vết từng định danh như yêu cầu.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Một quy tắc phân loại do ứng dụng quản lý cần ghi rõ định danh, cửa sổ gốc và ranh giới tại lúc ra quyết định. Quy tắc đó không mặc nhiên là log quyết định của toán tử Spark; với aggregation, tài liệu chỉ nêu bảo đảm một chiều đối với ngưỡng watermark. Đối soát raw với bằng chứng đóng góp hoặc kết quả tái tính theo định danh mới cho biết những sự kiện cần sửa. Phân biệt hai loại bằng chứng giúp tránh báo cáo một danh sách dropped không có căn cứ."
        ),
        "tradeoff": vi("Thêm storage, cấp độ đối soát và chi phí đối soát."),
        "changes_when": vi(
            "Nếu chuyển Flink và dùng late side output, có thể lấy evidence trực tiếp ở operator đó."
        ),
        "follow_up": vi("Bạn sẽ lưu revision và rule version thế nào?"),
        "spoken": vi(
            "Tôi giữ nguồn raw có identity. Tôi định nghĩa ranh giới phân loại riêng và ghi lại tại lúc quyết định. Tôi không suy ra danh sách Spark dropped chỉ từ watermark cuối. Tôi đối soát các identity đã đóng góp hoặc cần sửa. Sau đó quy trình sửa lịch sử cập nhật revision."
        ),
        "pitfalls": [
            vi("Đánh đồng lateness wall-clock với watermark"),
            vi("Coi detector là integrator"),
        ],
    },
    {
        "id": "sys-sl-scope",
        "title": vi("Khoảng sửa báo cáo buổi sáng"),
        "kind": "single",
        "node": P("static-late-data-integrator"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Tính chính xác phạm vi lookback inclusive."),
        "tags": ["pattern:static-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Job `daily_sales` chạy lúc 06:00 ngày 12/11 để công bố doanh thu ngày 11/11. Chính sách cho phép tính lại ngày mục tiêu và hai ngày trước đó. Mỗi ngày có khoảng 10 GB dữ liệu; ngân sách cho một lần đọc là 30 GB. Dữ liệu mới tới làm doanh thu 10/11 tăng 80 và 09/11 tăng 20. Để tính lại toàn bộ doanh thu theo đúng chính sách, job cần đọc những ngày nào?"
        ),
        "hints": [vi("Target không phải ngày chạy."), vi("Hai ngày trước target cộng với target.")],
        "options": [
            opt("10–12/11", "Lấy ngày chạy làm mốc, thiếu 09/11."),
            opt("09–11/11", "Đúng ba ngày được phép sửa."),
            opt("09–10/11", "Thiếu target 11/11."),
            opt("08–11/11", "Thêm ngày ngoài phạm vi và vượt scan 30 GB."),
        ],
        "correct": [1],
        "explain": vi(
            "Ngày mục tiêu D là 11/11, không phải ngày job chạy. Khoảng D−2 đến D, tính cả hai đầu, gồm 09/11, 10/11 và 11/11, tương ứng 30 GB trong ví dụ. Cả hai ngày có dữ liệu muộn đều được tính lại và ngày mục tiêu vẫn được công bố. Những ngày trước 09/11 nằm ngoài chính sách tự động và phải đi theo quy trình ngoại lệ nếu cần sửa."
        ),
        "tradeoff": vi("Dữ liệu trước 09/11 cần policy ngoại lệ."),
        "changes_when": vi("Nếu chính sách nói 2 ngày tổng cộng thì chỉ chọn 10–11/11."),
        "follow_up": vi("Bạn đặt time zone của order_date ở đâu?"),
    },
    {
        "id": "sys-sl-empty",
        "title": vi("Một partition không có đơn"),
        "kind": "single",
        "node": P("static-late-data-integrator"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Chẩn đoán dynamic overwrite với output rỗng."),
        "tags": ["pattern:static-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Job `daily_sales` ngày 12/11 tính lại ba partition 09–11/11 bằng dynamic overwrite trên Iceberg. Sau một đợt correction, snapshot `orders_clean` đầy đủ nhưng không còn đơn nào của ngày 09/11. Query `GROUP BY order_date` chỉ sinh hai ngày còn lại. Bảng đích vẫn yêu cầu đúng một dòng mỗi ngày, kể cả doanh thu bằng 0. Bạn cần thay đổi cách tính hoặc ghi như thế nào để không giữ lại doanh thu cũ?"
        ),
        "hints": [
            vi("So sánh danh sách ngày trong output với phạm vi ngày cần sửa."),
            vi("Grain đích là một dòng mỗi ngày."),
            vi("Nguồn snapshot đã đầy đủ."),
        ],
        "options": [
            opt(
                "Giữ dynamic overwrite, ghi lại hai ngày có output và lưu ngày rỗng trong bảng audit.",
                "Bảng đích vẫn giữ doanh thu cũ cho 09/11.",
            ),
            opt(
                "Dùng static overwrite theo tháng, lọc input còn ba ngày và giữ nguyên schema đích.",
                "Phạm vi thay theo tháng có thể xóa các ngày ngoài chính sách.",
            ),
            opt(
                "Left join danh sách ba ngày với tổng hợp, dùng COALESCE để sinh doanh thu 0.",
                "Đưa đủ ba partition vào đầu ra và duy trì đúng một dòng mỗi ngày.",
            ),
            opt(
                "Xóa partition 09/11 rồi ghi hai ngày còn lại bằng dynamic overwrite.",
                "Loại doanh thu cũ nhưng không duy trì dòng doanh thu 0 mà bảng đích yêu cầu.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Dynamic overwrite chỉ thay những partition có dữ liệu đầu ra. Khi query không sinh dòng cho 09/11, partition cũ có thể vẫn còn dù snapshot nguồn không còn đơn. Tạo danh sách đủ ba ngày, left join với kết quả tổng hợp và dùng `COALESCE` để sinh doanh thu 0 sẽ đưa cả ba partition vào phạm vi ghi. Cần kiểm tra danh sách ngày không trùng và phạm vi ghi đúng với chính sách."
        ),
        "tradeoff": vi("Cần nguồn lịch không trùng và kiểm tra phạm vi output."),
        "changes_when": vi(
            "Nếu cấp độ dữ liệu của bảng đích không yêu cầu zero row, cần delete có scope thay vì giữ stale partition."
        ),
        "follow_up": vi("Cách xử lý ngày có nhiều partition con?"),
    },
    {
        "id": "sys-sl-retry",
        "title": vi("Retry sau lần ghi 80"),
        "kind": "single",
        "node": P("static-late-data-integrator"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế sửa lịch sử deterministic trong ngân sách."),
        "tags": ["pattern:static-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Trong lần chạy `daily_sales` lúc 06:00 ngày 12/11, doanh thu đã công bố của 10/11 là 1.000; dữ liệu muộn tăng thêm 80, còn ngày 09/11 tăng thêm 20. Nguồn lưu snapshot đầy đủ. Một lần chạy có ngân sách đọc 30 GB, đủ cho ba ngày, nhưng scheduler có thể retry sau khi Iceberg đã commit và trước khi job báo thành công. Không được nhân đôi doanh thu hoặc thay đổi ngày ngoài phạm vi; retry của cùng lần chạy phải giữ nguyên revision và đầu vào. Bạn chọn hợp đồng ghi nào?"
        ),
        "hints": [
            vi("Xét trường hợp lần ghi đầu thành công nhưng scheduler chưa nhận được kết quả."),
            vi("Mỗi ngày 10 GB."),
            vi("Cần cùng input cho retry và scope output."),
        ],
        "options": [
            opt(
                "Dùng cùng snapshot, tính đủ ba ngày và thay đúng partition theo phiên bản lần chạy.",
                "Thay thế cùng kết quả cho retry; phạm vi đáp ứng ngân sách.",
            ),
            opt(
                "Dùng cùng snapshot, cộng delta vào tổng cũ và ghi bảng log sau khi commit.",
                "Crash giữa commit và log có thể khiến cùng delta được cộng lại.",
            ),
            opt(
                "Đọc snapshot mới nhất mỗi attempt, thay ba ngày và coi mọi lần retry là cùng phiên bản.",
                "Có thể công bố hai nội dung khác nhau dưới cùng phiên bản; không còn hợp đồng retry xác định.",
            ),
            opt(
                "Chỉ đọc hai ngày có dữ liệu muộn, ghi delta theo ngày và cập nhật ngày mục tiêu riêng.",
                "Không có hợp đồng chống cộng lặp và không tính đủ phạm vi chính sách trong một lần.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tổng hợp lại đủ dữ liệu của 09–11/11 từ cùng snapshot tạo ra kết quả xác định cho lần chạy, trong đó ngày 10/11 là 1.080. Ghi thay thế đúng ba partition cho phép retry tạo lại cùng giá trị thay vì cộng thêm 80 lần nữa. Cần ngăn writer khác ghi đè kết quả mới bằng một snapshot cũ, đồng thời thông báo phiên bản kết quả cho downstream. Atomic overwrite của một bảng không tự cập nhật mọi bảng phụ thuộc."
        ),
        "tradeoff": vi("Scan lặp 30 GB, thêm coordination và thông báo revision."),
        "changes_when": vi(
            "Nếu nguồn chỉ giữ CDC, cần reconstruct state hoặc version-aware ledger."
        ),
        "follow_up": vi("Vì sao commit một bảng chưa đủ cho downstream?"),
        "spoken": vi(
            "Tôi chọn target và hai ngày trước. Mỗi attempt dùng cùng snapshot và tổng hợp đủ ba ngày. Tôi thay đúng partition và không append delta. Tôi tránh writer chồng phạm vi. Downstream nhận revision để sửa các kết quả phụ thuộc."
        ),
        "pitfalls": [vi("Nhầm static lookback với static overwrite"), vi("Bỏ partition zero")],
    },
    {
        "id": "sys-dy-scope",
        "title": vi("Hai ngày dirty trong 90 ngày"),
        "kind": "single",
        "node": P("dynamic-late-data-integrator"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Chọn phạm vi theo version nguồn và version đã áp dụng."),
        "tags": ["pattern:dynamic-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Bảng `daily_sales` lưu 90 ngày; mỗi ngày cần đọc khoảng 10 GB để tính lại. Lúc 06:00 ngày 12/11, bảng `partition_state` ghi các cặp `(source_version, applied_version)`: 03/10=(7,6), 10/11=(12,11), 11/11=(9,9); mọi ngày khác có hai version bằng nhau. Doanh nghiệp yêu cầu xử lý mọi thay đổi còn tồn đọng trong phạm vi 90 ngày, với ngân sách đọc tối đa 30 GB cho lượt này. Job nên chọn những ngày nào?"
        ),
        "hints": [vi("So source với applied."), vi("Ngày cũ vẫn nằm trong 90 ngày.")],
        "options": [
            opt("03/10 và 10/11, khoảng 20 GB.", "Đúng hai ngày chưa cập nhật."),
            opt("10/11 và 11/11, khoảng 20 GB.", "Bỏ ngày dirty 03/10, đọc ngày sạch."),
            opt("Cả 90 ngày, khoảng 900 GB.", "Vượt budget."),
            opt("Chỉ 03/10, khoảng 10 GB.", "Bỏ ngày dirty 10/11 dù budget đủ."),
        ],
        "correct": [0],
        "explain": vi(
            "Hai version bằng nhau cho biết kết quả đã đại diện phiên bản nguồn theo hợp đồng của bảng theo dõi. Chỉ 03/10 và 10/11 có source version lớn hơn applied version, nên cả hai cần sửa. Đọc hai ngày tốn khoảng 20 GB, đáp ứng ngân sách. Chọn ngày gần nhất thay vì dựa vào thay đổi sẽ bỏ sót ngày 03/10 dù dữ liệu vẫn còn trong thời hạn sửa."
        ),
        "tradeoff": vi("Cần bảng theo dõi tin cậy để không bỏ sót thay đổi."),
        "changes_when": vi("Nếu mọi ngày dirty, phải chia lịch theo budget."),
        "follow_up": vi("Vì sao max event_time không đủ?"),
    },
    {
        "id": "sys-dy-race",
        "title": vi("Nguồn tăng version trong lúc chạy"),
        "kind": "single",
        "node": P("dynamic-late-data-integrator"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Xử lý race giữa pinned source và acknowledgement."),
        "tags": ["pattern:dynamic-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Job sửa `daily_sales` ngày 12/11 lấy snapshot của 03/10 ở source version 7, khi applied version đang là 6. Lúc 06:01, dữ liệu mới làm source version tăng lên 8. Lúc 06:03, job commit thành công kết quả tính từ snapshot version 7. Chỉ một writer có quyền ghi ngày này; bảng theo dõi vẫn giữ source version 8. Sau commit, bạn cập nhật applied version như thế nào để không bỏ sót lần thay đổi mới?"
        ),
        "hints": [
            vi("Kết quả đích đại diện version nào?"),
            vi("Nguồn vẫn còn thay đổi chưa áp dụng."),
            vi("Không dùng thời điểm finish làm dấu đã xử lý."),
        ],
        "options": [
            opt(
                "Cập nhật applied=8 vì lúc commit nguồn đã có version 8.",
                "Đích chỉ phản ánh version 7, nên đánh dấu 8 làm bỏ sót dữ liệu.",
            ),
            opt(
                "Giữ applied=6 cho tới khi source không đổi, rồi lên lịch tính lại.",
                "Không bỏ sót nhưng không ghi nhận được tiến trình version 7 đã commit; gây công việc lặp không cần thiết.",
            ),
            opt(
                "Cập nhật applied=7, giữ source=8 và để scheduler nhận biết còn thay đổi.",
                "Phản ánh đúng phiên bản đã đọc và giữ dấu vết version 8 chưa áp dụng.",
            ),
            opt(
                "Ghi timestamp kết thúc vào control thay version, chỉ sửa khi update time lớn hơn.",
                "Version 8 xuất hiện trước thời điểm kết thúc; có thể bị bỏ qua bởi so sánh thời gian.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Kết quả vừa ghi chỉ phản ánh nguồn version 7, nên applied version phải là 7. Source version vẫn là 8; chênh lệch đó cho scheduler biết cần tính lại ngày 03/10 trong một lượt sau. Đánh dấu applied=8 chỉ vì version 8 tồn tại khi job kết thúc sẽ làm mất dấu thay đổi chưa được đọc. Giữ nguyên version 6 có thể an toàn hơn ghi nhầm 8, nhưng gây xử lý lại version 7 không cần thiết."
        ),
        "tradeoff": vi("Thêm một lần scan để áp dụng v8."),
        "changes_when": vi("Nếu chưa commit đích, applied phải giữ 6."),
        "follow_up": vi("Nếu crash sau commit trước update thì sao?"),
    },
    {
        "id": "sys-dy-crash",
        "title": vi("Hai hệ thống, một điểm crash"),
        "kind": "single",
        "node": P("dynamic-late-data-integrator"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế thứ tự commit và coordination chống bỏ sót."),
        "tags": ["pattern:dynamic-late-data-integrator", "tool:iceberg"],
        "prompt": vi(
            "Hai ngày 03/10 và 10/11 của `daily_sales` cần sửa từ source version 7 và 12. Iceberg và bảng theo dõi nằm ở hai hệ thống không có transaction chung. Nguồn có snapshot để đọc lại, mỗi attempt được đọc tối đa 30 GB, và hai scheduler có thể đồng thời nhận cùng một ngày. Bạn phải chịu được cả crash sau khi ghi đích lẫn việc writer cũ tiếp tục chạy sau khi mất quyền. Hợp đồng nào ngăn bỏ sót thay đổi và giữ retry an toàn?"
        ),
        "hints": [
            vi("Liệt kê hai hệ thống có commit độc lập."),
            vi("Xem trạng thái scheduler thấy nếu crash xảy ra giữa hai lần ghi."),
            vi("Một writer đã mất quyền có thể còn chạy không?"),
        ],
        "options": [
            opt(
                "Độc quyền writer, cập nhật applied trước rồi ghi replacement từ snapshot đã chọn.",
                "Crash sau cập nhật applied nhưng trước ghi có thể khiến ngày bị bỏ qua.",
            ),
            opt(
                "Chặn writer cũ tại lúc ghi, thay đúng snapshot rồi cập nhật applied bằng version đã đọc.",
                "Thứ tự tránh bỏ sót và ngăn ghi đè cũ; retry có thể lặp cùng kết quả.",
            ),
            opt(
                "Ghi replacement song song, dùng compare-and-set cho applied và giữ version lớn nhất.",
                "Compare-and-set ở control không ngăn writer cũ ghi đè đích sau writer mới.",
            ),
            opt(
                "Dùng lock có thời hạn, ghi replacement rồi cập nhật applied; không kiểm tra lock tại commit.",
                "Writer hết quyền vẫn có thể ghi đè kết quả mới khi lock được cấp cho writer khác.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Nếu cập nhật applied trước khi ghi đích, một crash có thể làm scheduler tưởng ngày đã sửa dù kết quả cũ vẫn còn. Ghi thay thế từ snapshot đã chọn trước, rồi cập nhật đúng applied version khiến crash giữa hai bước chỉ để lại công việc cần thử lại. Cần độc quyền ghi thật sự hoặc fencing được kiểm tra ở ranh giới ghi để writer cũ không ghi đè kết quả mới. Đây là thiết kế phối hợp hai commit độc lập, không phải transaction tự có của Iceberg."
        ),
        "tradeoff": vi("Có thể đọc lại sau crash; cần fencing thực sự ở ranh giới ghi."),
        "changes_when": vi(
            "Nếu control và target cùng transaction thì có thể commit cả hai atomically."
        ),
        "follow_up": vi("Fencing phải được kiểm tra ở đâu?"),
        "spoken": vi(
            "Tôi pin version nguồn. Tôi giới hạn writer cho từng ngày và ngăn writer cũ publish sau khi mất quyền. Tôi ghi replacement trước khi cập nhật applied. Nếu crash sau commit, ngày vẫn cần sửa và có thể tính lại. Tôi đối soát control với revision đích định kỳ."
        ),
        "pitfalls": [
            vi("Cập nhật applied theo version hiện tại"),
            vi("Lock hết hạn mà writer cũ vẫn publish"),
        ],
    },
    {
        "id": "sys-fi-null",
        "title": vi("Mười dòng biến mất khỏi hai nhánh"),
        "kind": "single",
        "node": P("filter-interceptor"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Hiểu logic ba giá trị khi đối soát filter."),
        "tags": ["pattern:filter-interceptor", "tool:spark"],
        "prompt": vi(
            "Job Spark SQL ngày 12/11 đọc 1.000 bản ghi `orders`: 920 bản ghi `PAID` có amount dương; 50 bản ghi có status khác `PAID`; 20 bản ghi `PAID` có amount không dương; 10 bản ghi có status NULL và amount dương. Các nhóm không giao nhau, các giá trị ở nhóm còn lại đều không NULL. Nhánh báo cáo dùng `WHERE status = 'PAID' AND amount > 0`; nhánh audit dùng `WHERE NOT (status = 'PAID' AND amount > 0)`. Hai nhánh sẽ trả bao nhiêu dòng?"
        ),
        "hints": [
            vi("SQL phân biệt những giá trị logic nào khi có NULL?"),
            vi("Xét cả predicate và NOT predicate cho nhóm status NULL."),
        ],
        "options": [
            opt("920 và 80", "NOT UNKNOWN vẫn UNKNOWN, không giữ 10 dòng."),
            opt("930 và 70", "NULL status không được accepted."),
            opt("920 và 70", "10 dòng UNKNOWN không vào hai nhánh."),
            opt("910 và 90", "Không có lý do loại thêm 10 PAID hợp lệ."),
        ],
        "correct": [2],
        "explain": vi(
            "Với 920 bản ghi hợp lệ, predicate trả TRUE. Với 70 bản ghi không đạt điều kiện có giá trị xác định, predicate trả FALSE và phủ định trả TRUE. Mười bản ghi status NULL có predicate UNKNOWN do amount dương; phủ định UNKNOWN vẫn UNKNOWN, nên cả hai `WHERE` đều không giữ chúng. Kết quả là 920 và 70, thiếu 10 bản ghi audit; cần phân loại NULL rõ ràng."
        ),
        "tradeoff": vi("Phân loại NULL rõ ràng để có đủ evidence."),
        "changes_when": vi(
            "Nếu predicate được coalesce thành boolean không-null, phép phủ định mới là phần bù."
        ),
        "follow_up": vi("Vì sao amount dương là giả thiết quan trọng?"),
    },
    {
        "id": "sys-fi-priority",
        "title": vi("Một dòng vi phạm hai điều kiện"),
        "kind": "single",
        "node": P("filter-interceptor"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Chọn thứ tự ưu tiên và cấp độ đối soát."),
        "tags": ["pattern:filter-interceptor", "tool:spark"],
        "prompt": vi(
            "Bộ phận đối soát muốn mỗi bản ghi `orders` ngày 12/11 chỉ có một mã lý do loại trừ để tổng số theo reason bằng số bản ghi bị loại. Quy tắc v1 kiểm tra lần lượt `MISSING_STATUS`, `NOT_PAID`, `MISSING_AMOUNT`, `INVALID_AMOUNT`, cuối cùng `ACCEPTED`. Một bản ghi mới có status khác `PAID` và amount âm; nhóm phân tích không được thay đổi v1 trong kỳ báo cáo. Bạn phân loại bản ghi này thế nào?"
        ),
        "hints": [
            vi("Hai lỗi có thể cùng tồn tại."),
            vi("Yêu cầu đúng một reason."),
            vi("Rule version phải tái hiện được quyết định."),
        ],
        "options": [
            opt(
                "Ghi hai dòng reason cho cùng định danh, tính số dòng audit làm số bản ghi bị loại.",
                "Đếm một bản ghi hai lần, trái hợp đồng.",
            ),
            opt(
                "Gán NOT_PAID theo thứ tự v1, lưu định danh và phiên bản quy tắc.",
                "Đúng thứ tự ưu tiên và có thể tái hiện quyết định.",
            ),
            opt(
                "Gán INVALID_AMOUNT vì quy tắc tài chính quan trọng hơn status, giữ nguyên v1.",
                "Thay đổi thứ tự đã chốt mà không đổi phiên bản.",
            ),
            opt(
                "Gán mã kết hợp NOT_PAID_INVALID_AMOUNT để giữ đủ hai lỗi, tiếp tục báo cáo theo v1.",
                "Mã kết hợp không thuộc tập reason của v1; thay đổi phân nhóm đã thống nhất.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Hai điều kiện đều vi phạm, nhưng hợp đồng v1 yêu cầu đúng một mã lý do theo thứ tự ưu tiên. `NOT_PAID` xuất hiện trước `INVALID_AMOUNT`, nên bản ghi nhận lý do `NOT_PAID`. Lưu định danh và rule version giúp tái hiện quyết định sau này. Nếu cần theo dõi cả hai lỗi, có thể bổ sung các cờ độc lập, nhưng phải phân biệt số lần vi phạm với số bản ghi bị loại."
        ),
        "tradeoff": vi("Một reason mất thông tin thứ cấp nếu không lưu flags."),
        "changes_when": vi(
            "Nếu yêu cầu mọi lỗi, thay contract đếm theo violation và record riêng."
        ),
        "follow_up": vi("Làm sao tính tỷ lệ theo rule khi version thay đổi?"),
    },
    {
        "id": "sys-fi-audit",
        "title": vi("Đối soát hai đích độc lập"),
        "kind": "single",
        "node": P("filter-interceptor"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế audit bảo đảm tính đầy đủ và rule consistency."),
        "tags": ["pattern:filter-interceptor", "tool:spark"],
        "prompt": vi(
            "Job Spark ngày 12/11 phân loại 1.000 bản ghi `orders`, trong đó 920 đạt điều kiện và 80 bị loại. Hai nhánh ghi vào hai hệ thống độc lập; một nhánh có thể commit trước khi nhánh kia lỗi. Khi retry, snapshot nguồn và quy tắc nghiệp vụ có thể đã thay đổi. Bộ phận kiểm toán yêu cầu tái hiện từng quyết định theo bản ghi nguồn, không chỉ đối chiếu tổng số. Không thể thay đổi hai đích hiện tại. Bạn chọn kiến trúc nào?"
        ),
        "hints": [
            vi("Xác định tập đầu vào của mỗi nhánh trong một lần retry."),
            vi("Đếm đủ 1.000 dòng có chứng minh từng định danh xuất hiện đúng một lần không?"),
            vi("Xét crash sau khi một đích đã commit."),
        ],
        "options": [
            opt(
                "Tính hai nhánh từ snapshot riêng, ghi theo định danh và đối chiếu tổng count cuối ngày.",
                "Mỗi nhánh có thể đúng riêng nhưng không phản ánh cùng tập bản ghi.",
            ),
            opt(
                "Dùng chung snapshot, chạy lại cả hai nhánh khi lỗi và append theo ID lần chạy.",
                "Retry sau một commit có thể tạo thêm dòng dưới ID lần chạy khác.",
            ),
            opt(
                "Dùng chung snapshot và rule, lưu số lượng theo reason thay vì định danh từng bản ghi.",
                "Không đáp ứng yêu cầu truy vết từng quyết định; count khớp vẫn có thể thiếu hoặc trùng định danh.",
            ),
            opt(
                "Dùng chung snapshot và rule, ghi chống lặp từng nhánh rồi đối soát định danh trước công bố.",
                "Bảo vệ tính nhất quán của phân loại, retry và hoàn tất hai đích.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Hai nhánh phải xuất phát từ cùng tập bản ghi và cùng phiên bản quy tắc để tránh một bản ghi bị thiếu hoặc có mặt ở cả hai nhánh. Việc ghi chống lặp theo định danh giúp xử lý crash sau một commit; trạng thái riêng của từng đích cho biết nhánh nào cần retry. Đối soát tập định danh và chỉ công bố hoàn tất khi cả hai nhánh đáp ứng hợp đồng sẽ phát hiện lỗi mà đối chiếu count đơn thuần không thấy. Cùng một Spark job không bảo đảm transaction giữa hai hệ thống."
        ),
        "tradeoff": vi("Tăng storage, latency và metadata trạng thái."),
        "changes_when": vi("Nếu chỉ cần drift monitoring, aggregate reason có thể đủ."),
        "follow_up": vi(
            "Nếu branch excluded ghi thành công còn accepted thất bại, trạng thái publish là gì?"
        ),
        "spoken": vi(
            "Tôi pin snapshot nguồn và rule version. Mỗi record nhận một trạng thái xử lý xác định. Hai đích ghi theo identity và có trạng thái riêng. Tôi đối soát tập identity chứ không chỉ đếm dòng. Chỉ sau đó tôi xác nhận audit hoàn tất."
        ),
        "pitfalls": [
            vi("Coi NOT predicate là phần bù đầy đủ"),
            vi("Coi hai sink chung transaction"),
        ],
    },
    {
        "id": "sys-cp-state",
        "title": vi("Khôi phục tổng tiền"),
        "kind": "single",
        "node": P("checkpointer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Tính state sau restore và replay."),
        "tags": ["pattern:checkpointer", "tool:flink"],
        "prompt": vi(
            "Luồng `payment_events` ngày 12/11 có một Kafka partition. Checkpoint C1 lưu next offset 100 và tổng tiền trong state là 5.000. Job xử lý offsets 100–109, mỗi sự kiện có giá trị 50, rồi chết trước khi C2 hoàn tất. Kafka còn giữ toàn bộ 10 sự kiện. Sau khi Flink khôi phục đúng C1 và xử lý lại đến offset 109, tổng tiền trong state sẽ là bao nhiêu?"
        ),
        "hints": [vi("C1 chưa chứa 10 event mới."), vi("Replay từ next offset 100.")],
        "options": [
            opt("5.000", "Chưa replay 500."),
            opt("6.000", "Cộng 500 lên state sau crash thay vì state C1."),
            opt("5.450", "Thiếu một event trong dãy inclusive 100–109."),
            opt("5.500", "5.000 + 10 × 50."),
        ],
        "correct": [3],
        "explain": vi(
            "C1 lưu một cặp nhất quán: state 5.000 và vị trí tiếp theo cần đọc là offset 100. Khi khôi phục, job không giữ tổng tạm 5.500 của lần chạy thất bại. Nó xử lý lại 10 sự kiện, cộng 500 một lần vào state được khôi phục, nên tổng trở lại 5.500. Số dòng ghi ở PostgreSQL không thể suy ra chỉ từ kết quả này."
        ),
        "tradeoff": vi("Không nói gì về số dòng đã ghi ở sink."),
        "changes_when": vi(
            "Nếu checkpoint C2 đã hoàn thành với next offset 110, không replay 100–109 từ C2."
        ),
        "follow_up": vi("Sink có thể có bao nhiêu dòng nếu append?"),
    },
    {
        "id": "sys-cp-sink",
        "title": vi("State đúng nhưng đích có 20 dòng"),
        "kind": "single",
        "node": P("checkpointer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phân biệt exactly-once state với external effect."),
        "tags": ["pattern:checkpointer", "tool:flink", "tool:postgresql"],
        "prompt": vi(
            "Trong luồng `payment_events` ngày 12/11, C1 lưu next offset 100 và tổng 5.000. Mười sự kiện tiếp theo đã commit thành công vào PostgreSQL bằng append trước khi Flink chết, nhưng C2 chưa hoàn tất. Job khôi phục C1 và phát lại 10 sự kiện đó. State sau khôi phục là 5.500, trong khi bảng đích có 20 dòng mới thay vì 10. Nhóm vận hành cho rằng checkpoint của Flink bị lỗi. Bạn giải thích thế nào?"
        ),
        "hints": [
            vi("Checkpoint không rollback giao dịch PostgreSQL đã commit."),
            vi("Append không kiểm tra identity."),
            vi("State và external write có ranh giới khác."),
        ],
        "options": [
            opt(
                "Checkpoint interval quá dài; giảm interval sẽ loại bỏ khả năng ghi lặp tại đích.",
                "Giảm interval chỉ giảm phạm vi replay; vẫn có thể crash giữa commit và checkpoint.",
            ),
            opt(
                "State được khôi phục đúng, nhưng sink append ghi lại các payment đã commit.",
                "Checkpoint không tự hoàn tác giao dịch PostgreSQL đã commit.",
            ),
            opt(
                "Lỗi do Kafka chưa commit consumer offset; commit offset 110 sẽ đủ để phục hồi.",
                "Khởi động sau 109 khi state vẫn là C1 có thể làm mất 500 khỏi state.",
            ),
            opt(
                "Đích có 20 dòng vì Flink đã xử lý mỗi event hai lần trong state khi replay.",
                "State 5.500 khớp một lần xử lý từ C1, không phải 6.000.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "State 5.500 là kết quả mong đợi của việc quay về C1 rồi xử lý lại 10 sự kiện. Các giao dịch PostgreSQL đã commit trước crash không nằm trong ranh giới rollback của checkpoint Flink trong thiết kế này. Sink append tiếp nhận cùng 10 sự kiện lần nữa, tạo tổng cộng 20 dòng mới. Cần cơ chế chống lặp ở đích hoặc một giao thức commit phối hợp với checkpoint; thay đổi interval không tự giải quyết vấn đề."
        ),
        "tradeoff": vi("Idempotent sink hoặc protocol phối hợp cần thêm công việc."),
        "changes_when": vi(
            "Nếu sink có giao dịch phối hợp checkpoint, hành vi external có thể khác."
        ),
        "follow_up": vi("Khóa event_id giúp gì và không giúp gì?"),
    },
    {
        "id": "sys-cp-contract",
        "title": vi("Khôi phục không mất và không nhân đôi payment"),
        "kind": "single",
        "node": P("checkpointer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế hợp đồng source, state, sink và retention."),
        "tags": ["pattern:checkpointer", "tool:flink", "tool:postgresql"],
        "prompt": vi(
            "Bạn chịu trách nhiệm phục hồi `payment_events` trên Flink 1.20 và PostgreSQL 16. C1 lưu next offset 100 và tổng 5.000; 10 sự kiện đã commit vào PostgreSQL trước crash, nhưng C2 chưa hoàn tất. Kafka giữ dữ liệu ít nhất bảy ngày, thời gian gián đoạn dự kiến nằm trong khoảng này, và mỗi event có định danh bất biến. Không thể thay PostgreSQL; phải kiểm thử RTO và bảo đảm không bỏ sót hoặc nhân đôi payment sau khôi phục. Bạn chọn hợp đồng nào?"
        ),
        "hints": [
            vi("Đối chiếu offset với state trong C1."),
            vi("Xét một lần ghi đã commit và một lần chưa commit trước crash."),
            vi("RTO cần dựa trên thông số hay kết quả thử nghiệm nào?"),
        ],
        "options": [
            opt(
                "Khôi phục từ checkpoint bền vững, append tại đích và đối soát theo batch sau sự cố.",
                "Đích có thể ghi trùng trước đối soát; không đáp ứng bảo đảm.",
            ),
            opt(
                "Giữ checkpoint và khóa event_id; xác nhận tiến trình ngay khi gửi ghi bất đồng bộ.",
                "Checkpoint có thể hoàn tất trước khi ghi thành công; crash khi đó làm mất tác động.",
            ),
            opt(
                "Giữ checkpoint và nguồn replay, kiểm tra khóa/nội dung tại đích, xác nhận sau commit.",
                "Đáp ứng state, nguồn và external effect; cần thử nghiệm restore để đo RTO.",
            ),
            opt(
                "Lưu offset đã ghi ở PostgreSQL, dùng offset này thay vị trí source trong checkpoint C1.",
                "Offset và state không còn nhất quán; có thể bỏ qua 10 sự kiện cần khôi phục state.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Phục hồi đúng cần checkpoint bền vững chứa state và vị trí nguồn nhất quán, cùng nguồn còn dữ liệu để phát lại. Đích cần ràng buộc định danh, xác minh nội dung khi xung đột và chỉ xác nhận tiến trình khi các lần ghi liên quan đã bền vững. Khi crash xảy ra sau commit PostgreSQL nhưng trước C2, replay khôi phục state mà không tạo thêm tác động ở đích. RTO phải được đo bằng thử nghiệm khôi phục, không thể suy ra từ checkpoint interval."
        ),
        "tradeoff": vi("Tăng chi phí index, checkpoint và độ trễ ack."),
        "changes_when": vi("Nếu event có correction, cần quy tắc version-aware."),
        "follow_up": vi("Nếu retention hết trước restore, kế hoạch phục hồi từ raw ra sao?"),
        "spoken": vi(
            "Tôi bật checkpoint trên storage bền vững. Tôi giữ source đủ lâu để replay. Đích enforce event_id bất biến và kiểm tra conflict. Sink chỉ xác nhận checkpoint khi các ghi cần thiết hoàn tất. Tôi đo RTO qua fault injection thay vì suy từ interval."
        ),
        "pitfalls": [vi("Coi checkpoint là transaction đa hệ thống"), vi("Coi interval là RTO")],
    },
    {
        "id": "sys-em-mixed",
        "title": vi("Ba tín hiệu trong cùng pipeline"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 6,
        "objective": vi("Chọn biện pháp theo loại lỗi và không đánh đồng trách nhiệm."),
        "tags": [
            "pattern:dead-letter",
            "pattern:windowed-deduplicator",
            "pattern:late-data-detector",
            "tool:kafka-connect",
            "tool:spark",
            "tool:flink",
        ],
        "prompt": vi(
            "Ngày 12/11, bạn nhận ba cảnh báo trong cùng hệ thống: 20 message `orders` không qua converter dù sink đang khỏe; `p17` trong `payments` được gửi lại trong khoảng 10 phút; `d3` trong `deliveries` thuộc cửa sổ event time đã hết hạn. Raw giữ đủ bảy ngày. SLA yêu cầu bản ghi hợp lệ tới đích trong hai phút, không cộng tiền hai lần, đồng thời vẫn sửa đúng cửa sổ KPI lịch sử. Chọn tất cả quyết định phù hợp với ba ràng buộc này."
        ),
        "hints": [
            vi("Tách vấn đề theo khả năng giải mã, identity và ranh giới event time."),
            vi("Không phải mọi record bất thường đều cần cùng nhánh."),
            vi("Sửa lịch sử khác với chỉ ghi nhận một event muộn."),
        ],
        "options": [
            opt(
                "Lưu 20 message lỗi kèm định danh, giữ luồng hợp lệ và phát lại sau khi sửa.",
                "Giữ SLA cho bản ghi hợp lệ và khả năng điều tra.",
            ),
            opt(
                "Retry converter trong suốt cửa sổ SLA, giữ task dừng nếu payload chưa sửa.",
                "Lỗi schema không tự hết và chặn cả traffic hợp lệ.",
            ),
            opt(
                "Loại bản sao p17 theo định danh trong state hữu hạn, bảo vệ định danh ở đích.",
                "Giảm bản sao thông thường và bảo vệ tác động dài hạn.",
            ),
            opt(
                "Tăng allowed lateness cho lần chạy sau rồi giữ nguyên cửa sổ đã công bố.",
                "Không sửa được cửa sổ cũ đã hết hạn, trái yêu cầu hiện tại.",
            ),
            opt(
                "Lưu d3 theo cửa sổ gốc, đối soát và chuyển tới quy trình tích hợp lịch sử.",
                "Giữ đúng event time và cho phép sửa KPI.",
            ),
        ],
        "correct": [0, 2, 4],
        "explain": vi(
            "Ba sự cố có nguyên nhân khác nhau. Lỗi converter cần giữ bằng chứng để sửa và phát lại mà không chặn bản ghi hợp lệ. Bản sao `p17` cần được nhận dạng theo định danh ổn định, có lớp bảo vệ tại đích nếu phát lại dài ngày. Sự kiện `d3` phải được gắn với cửa sổ event time gốc và chuyển đến quy trình sửa lịch sử. Một chính sách thời gian hoặc retry chung không đáp ứng đủ ba trách nhiệm."
        ),
        "tradeoff": vi("Thêm các luồng kiểm soát nhưng tránh biến mọi ngoại lệ thành một loại."),
        "changes_when": vi("Nếu KPI chỉ theo arrival time, cách xử lý d3 thay đổi."),
        "follow_up": vi("Khi nào cần dừng cả pipeline thay vì cách ly?"),
    },
    {
        "id": "sys-em-case",
        "title": vi("Đơn hàng, lịch sử sửa và khôi phục sau crash"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 20,
        "objective": vi(
            "Thiết kế một pipeline có ranh giới lỗi, progress, correction và publication rõ ràng trong ngân sách."
        ),
        "tags": [
            "pattern:dead-letter",
            "pattern:windowed-deduplicator",
            "pattern:late-data-detector",
            "pattern:static-late-data-integrator",
            "pattern:dynamic-late-data-integrator",
            "pattern:checkpointer",
            "tool:kafka-connect",
            "tool:spark",
            "tool:flink",
            "tool:iceberg",
            "tool:postgresql",
        ],
        "prompt": vi(
            "Bạn thiết kế lại cách xử lý sự cố cho hệ thống bán hàng ngày 12/11/2026 mà không thay đổi stack hiện có. Kafka Connect 3.9 chuyển 10.000 message đơn hàng, trong đó 20 message lỗi converter; Spark 3.5 phục vụ KPI tạm tính; Flink 1.20 xử lý thanh toán; Iceberg 1.9.0 lưu `daily_sales`; PostgreSQL 16 lưu từng payment bất biến. Raw giữ định danh nguồn và có thể đọc lại trong 90 ngày. Trong một buổi review thiết kế, bạn phải bảo vệ năm quyết định: cô lập lỗi, chống ghi lặp, sửa lịch sử, khôi phục state và công bố kết quả. Mỗi quyết định phải thỏa điều kiện riêng bên dưới."
        ),
        "hints": [
            vi("Phân loại lỗi trước khi chọn ranh giới retry."),
            vi("So version đã đọc với version đã áp dụng và xác định ranh giới commit."),
            vi("Tách freshness, correctness, state và external effect."),
        ],
        "requirements": [
            [
                vi("Lỗi converter"),
                vi(
                    "Các message đơn hàng hợp lệ phải được chuyển tới đích trong 2 phút khi lỗi chỉ ở từng record; 20 bản ghi phải truy vết được."
                ),
            ],
            [
                vi("Bản sao thanh toán"),
                vi(
                    "Bản sao p17 thông thường cách nhau dưới 10 phút nhưng replay có thể sau 7 ngày; không nhân đôi tác động payment."
                ),
            ],
            [
                vi("Sửa lịch sử"),
                vi(
                    "Sửa ngày lịch sử trong 90 ngày; chỉ 03/10 và 10/11 dirty, mỗi ngày 10 GB; budget 30 GB mỗi attempt."
                ),
            ],
            [
                vi("Khôi phục sau crash"),
                vi(
                    "Sau crash trước checkpoint C2 phải khôi phục state và ghi đúng identity; không được coi hai sink là cùng transaction."
                ),
            ],
            [
                vi("Công bố KPI"),
                vi("KPI provisional phải công bố revision và theo dõi lỗi chưa xử lý."),
            ],
        ],
        "steps": [
            {
                "criterion": vi("Xử lý lỗi converter"),
                "kind": "single",
                "prompt": vi(
                    "Kho đích còn hoạt động, nhưng 20 message không qua converter. Đội producer sửa vào ngày mai. Chọn cách giữ SLA hai phút cho phần hợp lệ và vẫn theo dõi được 20 message."
                ),
                "options": [
                    opt(
                        "Tạm dừng ở lỗi đầu, giữ offset rồi phát lại khi producer đã sửa.",
                        "Giữ dữ liệu nhưng không đáp ứng SLA đối với message phía sau.",
                    ),
                    opt(
                        "Tiếp tục message hợp lệ, lưu định danh lỗi và theo dõi trạng thái sửa.",
                        "Đáp ứng cả hai yêu cầu nếu connector được kiểm thử đúng phạm vi lỗi.",
                    ),
                    opt(
                        "Bỏ qua lỗi converter, ghi số lượng theo partition và phát lại toàn topic.",
                        "Không giữ được danh sách từng message lỗi để sửa có chọn lọc.",
                    ),
                ],
                "correct": [1],
                "points": 20,
            },
            {
                "criterion": vi("Bảo vệ tác động thanh toán"),
                "kind": "single",
                "prompt": vi(
                    "p17 có thể được gửi lại sau bảy ngày với timestamp mới. State chỉ đủ khoảng 10 phút thông thường, đích PostgreSQL không đổi và sự kiện đến muộn hợp lệ cần được tích hợp. Chọn lớp bảo vệ tác động thanh toán."
                ),
                "options": [
                    opt(
                        "Tăng watermark bảy ngày, giữ append và mở rộng dung lượng state.",
                        "Không phù hợp tài nguyên state, không bảo vệ replay ngoài ngưỡng.",
                    ),
                    opt(
                        "Giữ state 10 phút, append tại đích rồi xóa bản sao khi đối soát cuối ngày.",
                        "Tác động có thể bị nhân đôi trước khi job đối soát chạy.",
                    ),
                    opt(
                        "Giữ state hữu hạn, ràng buộc event_id tại đích và sửa sự kiện muộn hợp lệ.",
                        "Bảo vệ cả luồng chính và tác động dài hạn.",
                    ),
                ],
                "correct": [2],
                "points": 20,
            },
            {
                "criterion": vi("Chọn ngày sửa và acknowledge"),
                "kind": "single",
                "prompt": vi(
                    "03/10 có source/applied=7/6, 10/11=12/11. Trong lúc đọc snapshot 7, nguồn 03/10 tăng lên 8. Đích và bảng theo dõi không có transaction chung, nhiều scheduler có thể chạy, ngân sách 30 GB. Chọn hợp đồng xử lý."
                ),
                "options": [
                    opt(
                        "Chặn writer cũ, sửa hai ngày từ snapshot đã chọn rồi xác nhận đúng version.",
                        "Đọc 20 GB; version 8 vẫn còn cần sửa, và writer cũ không ghi đè.",
                    ),
                    opt(
                        "Chặn writer cũ, cập nhật applied theo version mới nhất rồi ghi snapshot đã chọn.",
                        "Applied có thể báo đã sửa trước khi ghi và bỏ sót version 8.",
                    ),
                    opt(
                        "Sửa hai ngày song song, giữ applied lớn nhất và không kiểm tra quyền ở commit.",
                        "Writer cũ có thể ghi đè kết quả mới dù control giữ version lớn.",
                    ),
                ],
                "correct": [0],
                "points": 25,
            },
            {
                "criterion": vi("Khôi phục sau crash"),
                "kind": "single",
                "prompt": vi(
                    "C1 lưu next offset 100 và tổng 5.000. Mười payment tiếp theo đã commit ở PostgreSQL trước crash, nhưng C2 chưa hoàn tất. Kafka còn dữ liệu. Chọn cách khôi phục state và bảo vệ đích."
                ),
                "options": [
                    opt(
                        "Khôi phục C1, append khi replay rồi đối soát bản sao cuối ngày.",
                        "State có thể đúng, nhưng tác động bên ngoài đã lặp trong thời gian chờ.",
                    ),
                    opt(
                        "Khôi phục C1, replay theo định danh và chỉ xác nhận ghi sau commit đã kiểm tra.",
                        "State trở về 5.500 và tác động không nhân đôi trong hợp đồng đã nêu.",
                    ),
                    opt(
                        "Khôi phục C1, lấy offset 110 từ đích và bỏ qua mười event đã commit.",
                        "State C1 sẽ thiếu 500 vì không replay từ offset 100.",
                    ),
                ],
                "correct": [1],
                "points": 25,
            },
            {
                "criterion": vi("Công bố kết quả"),
                "kind": "single",
                "prompt": vi(
                    "KPI còn các ngày chờ sửa; nhánh audit đã ghi một phần, chưa đối soát toàn bộ. Người đọc cần kết quả tạm tính đúng SLA và phải biết lúc nào kết quả cuối cùng có thể sử dụng. Chọn hợp đồng công bố."
                ),
                "options": [
                    opt(
                        "Công bố final khi luồng chính commit, xử lý các lỗi còn lại trong lần chạy sau.",
                        "Commit luồng chính không xác nhận đủ dữ liệu hay audit.",
                    ),
                    opt(
                        "Giữ lại toàn bộ kết quả mới cho tới khi mọi nhánh hoàn tất và không còn ngoại lệ.",
                        "Không đáp ứng SLA tạm tính, dù có thể phù hợp với hợp đồng all-or-nothing khác.",
                    ),
                    opt(
                        "Công bố provisional kèm revision và backlog; chỉ đánh dấu final sau đối soát.",
                        "Giữ freshness đồng thời phân biệt rõ dữ liệu chưa hoàn tất.",
                    ),
                ],
                "correct": [2],
                "points": 10,
            },
        ],
        "explain": vi(
            "Không có một cấu hình duy nhất giải quyết cả năm yêu cầu. Việc cô lập lỗi giữ dữ liệu hợp lệ tiếp tục đi qua nhưng phải duy trì khả năng sửa các bản ghi còn tồn đọng. Định danh ổn định bảo vệ thanh toán khi phát lại vượt khoảng state, còn version nguồn xác định chính xác ngày cần tính lại. Khôi phục phải ghép đúng state với vị trí đọc và phối hợp với commit tại đích. Cuối cùng, trạng thái công bố KPI phải phản ánh phần đã hoàn tất và phần còn chờ đối soát."
        ),
        "tradeoff": vi(
            "Tăng storage, coordination, index và chi phí audit để có thể tiếp tục luồng bản ghi hợp lệ, sửa lịch sử có ngân sách và phục hồi."
        ),
        "changes_when": vi(
            "Nếu SLA yêu cầu all-or-nothing, cần thay provisional publication bằng gate toàn lô; nếu correction thay đổi payment identity contract, cần version-aware merge."
        ),
        "follow_up": vi(
            "Hãy vẽ fault matrix cho crash sau data commit, trước applied update, và sau payment commit trước checkpoint."
        ),
        "spoken": vi(
            "Tôi tách lỗi record khỏi lỗi hệ thống và theo dõi pending repair. Tôi dùng event identity ở luồng xử lý chính và sink. Job sửa lịch sử chọn dirty version, pin snapshot và publish trước acknowledgement. Checkpoint khôi phục state nhưng sink phải chống lặp và không xác nhận sớm. KPI có revision provisional và chỉ final khi đối soát đạt."
        ),
        "pitfalls": [
            vi("Coi DLQ là thành công cuối"),
            vi("Coi watermark là lịch sử vô hạn"),
            vi("Coi checkpoint là giao dịch đa hệ thống"),
        ],
    },
]
