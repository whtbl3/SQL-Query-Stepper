"""System Design content (spec 067): the Data Value family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:data-value"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Data Value"),
        "summary": bilingual(
            "Tạo thông tin có ý nghĩa từ dữ liệu đã thu nhận.",
            "Turn acquired data into meaningful information.",
        ),
        "reading": bilingual(
            """Ngày 15/11/2026, một dashboard thương mại điện tử trong ví dụ này ghi nhận 1.200 đơn hàng nhưng báo cáo của kho dữ liệu lại có 1.240 dòng. Một bảng phân loại sản phẩm chứa hai phiên bản cho cùng một mã; phép join chỉ dựa vào mã đã nhân bản các đơn liên quan. Trong lúc đội dữ liệu sửa lỗi, dashboard hành vi người dùng lại đếm một phiên truy cập thành hai vì phiên đó đi qua ranh giới giữa hai lần chạy. Cả hai pipeline đều đọc đủ dữ liệu, nhưng thông tin tạo ra không còn đúng với ý nghĩa nghiệp vụ.

Data Value tập trung vào bước biến dữ liệu đã thu nhận thành thông tin có thể sử dụng. Câu hỏi đầu tiên không phải chọn engine nào, mà là kết quả phải biểu diễn điều gì và điều kiện nào làm cho kết quả đúng. Có thể tổ chức mười pattern thành bốn nhóm theo trách nhiệm.

**Enrichment and Decoration:** Khi một luồng cần thông tin tham chiếu tương đối ổn định, Static Joiner giúp làm giàu dữ liệu; nếu cả hai phía liên tục phát sinh sự kiện, Dynamic Joiner cần thêm giới hạn thời gian và trạng thái. Wrapper giữ nội dung gốc trong một cấu trúc bao ngoài, còn Metadata Decorator bổ sung thông tin qua metadata mà không thay payload. Chọn dựa trên đối tượng đọc, lịch sử cần giữ và khả năng truyền metadata xuyên suốt.

**Aggregation:** Distributed Aggregator phù hợp khi các dòng cùng khóa nằm rải rác; phải đưa các phần kết quả về cùng nhóm. Local Aggregator chỉ bỏ được lần trao đổi đó nếu sự đồng vị trí của khóa được bảo đảm.

**Sessionization:** Incremental Sessionizer giữ những phiên chưa kết thúc qua các lần chạy batch. Stateful Sessionizer làm tương tự trong luồng liên tục, cần quy tắc đóng phiên dựa trên thời gian và phục hồi state.

**Ordering:** Bin Pack Orderer tổ chức nhiều khóa độc lập vào các lượt gửi bulk khi đích có thể chấp nhận một phần. FIFO Orderer giữ thứ tự đầu vào qua xác nhận tuần tự, đổi throughput lấy đơn giản. Không pattern nào tự bảo đảm đúng một lần qua mọi lần khởi động lại.

Sau khi chọn cơ chế tạo giá trị, hãy nối thiết kế với Error Management và Idempotency để xử lý dữ liệu đến muộn và replay. Data Flow tiếp tục giải quyết cách phối hợp các tác vụ tạo ra những kết quả này.""",
            """On November 15, 2026, an illustrative retail dashboard reports 1,200 orders, while the warehouse produces 1,240 rows. The product classification table has two versions of the same product, and joining on its identifier alone duplicates the affected orders. While the team investigates, another dashboard counts a single browsing session twice because it spans two batch runs. Both pipelines have received their inputs. Neither has produced the intended business meaning.

Data Value patterns address the work between acquiring data and turning it into usable information. Start with the meaning of the output and the invariants that preserve it, not with an engine selection. The ten patterns can be organized into four groups.

**Enrichment and Decoration.** A Static Joiner brings relatively stable reference information into an incoming dataset. A Dynamic Joiner handles two changing inputs and needs a policy for matching events and retiring state. A Wrapper places the original content inside an envelope. A Metadata Decorator attaches context outside the payload when the delivery path supports it. The choice depends on who reads the result, what history must remain reproducible, and which interfaces carry the additional information.

**Aggregation.** A Distributed Aggregator brings together contributions that are scattered across workers. A Local Aggregator avoids that exchange only when the grouping key already determines where all relevant records are processed. A local partial result and a complete local aggregate are not interchangeable.

**Sessionization.** An Incremental Sessionizer carries unfinished sessions across successive batch runs. A Stateful Sessionizer applies the same business rules to continuous input, using recoverable state and an explicit time-progress policy. Neither should mistake an arbitrary batch boundary for the end of a user session.

**Ordering.** A Bin Pack Orderer groups independent keys into successive bulk requests when the destination can accept only part of a request. A FIFO Orderer waits for acknowledgement before advancing an ordered sequence. Both require an explicit definition of the ordering scope and a separate strategy for failures across attempts.

Once these transformations are defined, Error Management and Idempotency supply the policies for late arrivals, retries, and corrections. Data Flow addresses the dependencies between the jobs responsible for producing and publishing the resulting datasets.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Làm giàu và bổ sung ngữ cảnh", "Enrichment and Decoration"),
                "items": ["static-joiner", "dynamic-joiner", "wrapper", "metadata-decorator"],
            },
            {
                "label": bilingual("Tổng hợp", "Aggregation"),
                "items": ["distributed-aggregator", "local-aggregator"],
            },
            {
                "label": bilingual("Tạo phiên", "Sessionization"),
                "items": ["incremental-sessionizer", "stateful-sessionizer"],
            },
            {
                "label": bilingual("Thứ tự", "Ordering"),
                "items": ["bin-pack-orderer", "fifo-orderer"],
            },
        ],
        "sources": [
            {
                "title": "Data Engineering Design Patterns, Chapter 5",
                "url": "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/ch05.html",
                "note": "Taxonomy and pattern names only; all scenarios and implementations are original.",
            }
        ],
    },
    {
        "id": P("static-joiner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Static Joiner"),
        "summary": bilingual(
            "Làm giàu dữ liệu bằng bảng tham chiếu có phiên bản.",
            "Enrich records using a versioned reference dataset.",
        ),
        "reading": bilingual(
            """## Bài toán
Ngày 15/11/2026, một job minh họa đọc `orders` gồm 1.200 đơn và bổ sung `category` từ `product_versions`. Sản phẩm p7 đổi nhóm từ Basic sang Plus lúc 10:00. Đơn o17 được đặt lúc 09:00 nhưng đến kho lúc 11:00. Nếu lấy nhóm hiện tại, đơn cũ được xếp vào Plus; nếu join cả hai phiên bản chỉ theo `product_id`, một đơn biến thành hai dòng. Giả sử 40 đơn liên quan đến p7 thì báo cáo có 1.240 dòng thay vì 1.200. Số tiền tổng hợp cũng có thể tăng theo dù nguồn không có đơn mới.

## Cơ chế
Static Joiner sử dụng một phía tham chiếu có thể được cố định cho phạm vi xử lý. Tính tĩnh ở đây là hợp đồng của lần đọc, không có nghĩa sản phẩm vĩnh viễn không đổi. Với yêu cầu lịch sử, job chọn phiên bản có hiệu lực tại thời điểm đặt đơn, đồng thời ghi nhận phiên bản dataset tham chiếu đã dùng. Phạm vi hiệu lực được biểu diễn bằng khoảng nửa mở: v1 từ 00:00 đến trước 10:00, v2 từ 10:00 trở đi. Như vậy o17 chỉ khớp v1; đơn đúng 10:00 chỉ khớp v2. Job dùng left join để giữ cả đơn chưa có thông tin sản phẩm và phân loại chúng thành trường hợp cần đối soát.

::fig static-join-versions

```sql
SELECT o.order_id, o.amount, p.category
FROM orders o LEFT JOIN product_versions p
  ON o.product_id = p.product_id
 AND o.order_time >= p.valid_from
 AND (o.order_time < p.valid_to OR p.valid_to IS NULL);
```

Ví dụ PostgreSQL 16 giả định các bảng có schema như tên cột trong câu lệnh. Việc join đúng không tự bảo đảm không nhân dòng: hai khoảng hiệu lực chồng nhau vẫn có thể cùng khớp. Trước khi xuất báo cáo, kiểm tra số dòng theo `order_id` và đánh dấu đơn thiếu tham chiếu. Điều này tách hai vấn đề: chọn đúng dữ liệu và phát hiện khi dữ liệu tham chiếu không thỏa điều kiện.

## Điều kiện
Mỗi khóa chỉ được có tối đa một phiên bản hợp lệ tại mỗi thời điểm; `order_time` và mốc hiệu lực phải dùng cùng quy ước múi giờ. Phiên bản tham chiếu đã công bố không bị sửa ngầm khi chạy lại. Nếu nguồn sửa lịch sử thì đó là một bản hiệu chỉnh có chủ đích, cần chọn lại phiên bản và ghi revision của kết quả. Một join đọc được tham chiếu hiện tại trong lúc chạy không chứng minh rằng lần chạy ngày mai sẽ cho cùng kết quả. Nếu KPI yêu cầu phân loại theo hiện tại thay vì tại lúc mua, quy tắc chọn phiên bản phải thay đổi rõ ràng.


Khi đối soát o17, người vận hành cần cả order_time lẫn mã bản phát hành của bảng tham chiếu. Mốc đầu giúp tìm phiên bản sản phẩm có hiệu lực; mã thứ hai cho biết tập dữ liệu nào đã được dùng. Hai thông tin này giúp phân biệt lỗi join với việc lịch sử được hiệu chỉnh sau khi báo cáo đã công bố.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:00 | o17 placed | Basic at purchase |
| 10:00 | p7 changes | Plus becomes active |
| 11:00 | o17 arrives | Current-only join labels Plus |
| 11:05 | Both versions joined by key | 1,240 rows |

## Theo từng hệ thống
| Hệ thống | Đặc điểm |
|---|---|
| PostgreSQL 16 | Left join giữ dòng không khớp; nhiều dòng khớp tạo nhiều kết quả. |
| Spark 3.5.6 | Stream-static join không cần state của phép join; broadcast là chiến lược thực thi riêng, không phải điều kiện đúng về lịch sử. `spark.sql.autoBroadcastJoinThreshold` mặc định 10 MiB; đặt -1 để tắt auto-broadcast theo ngưỡng này. |

## Trade-off
Giữ lịch sử và mã phiên bản tốn dung lượng, nhưng cho phép đối soát từng lần chạy. Nếu chỉ cần thuộc tính hiện tại, một bảng duy nhất theo khóa sẽ đơn giản hơn. Nếu cả hai phía đều là luồng sự kiện chưa xuất hiện đầy đủ, chọn Dynamic Joiner. Với tham chiếu lớn, không nên ép broadcast chỉ vì nó được gọi là static.""",
            """## The problem
Consider an illustrative order enrichment job on November 15, 2026. It processes 1,200 `orders` and adds a category from `product_versions`. Product p7 moves from Basic to Plus at 10:00. Order o17 was placed at 09:00 but arrives at 11:00. Joining against today's category puts a historical purchase in Plus. Joining against both product versions on the identifier alone produces two output rows. If 40 orders concern p7, the output now contains 1,240 rows. Nothing has changed in the order source, yet the totals downstream can increase. The job must preserve the meaning of a purchase, rather than simply add a column.

## Mechanism
A Static Joiner uses reference data whose version can be fixed for the processing scope. Static does not imply that product classifications never change. Here, the historical contract selects the category effective at purchase time. Model the effective period as a half-open interval: v1 covers midnight until 10:00, and v2 begins at 10:00. That assigns o17 to Basic and assigns an order placed exactly at 10:00 to Plus. Record the reference dataset version used for this run, independently of the effective-time condition, so that a later replay can select the same reference information.

::fig static-join-versions

```sql
SELECT o.order_id, o.amount, p.category
FROM orders o LEFT JOIN product_versions p
  ON o.product_id = p.product_id
 AND o.order_time >= p.valid_from
 AND (o.order_time < p.valid_to OR p.valid_to IS NULL);
```

This PostgreSQL 16 query assumes the columns shown exist. A left join retains orders for which no reference row matches; the application can mark them for reconciliation instead of silently removing them. The query alone does not enforce a one-to-one result. If two effective intervals overlap, both can match. Check the number of matches per order and separate missing reference data from duplicate matches before publication. A count of output rows is useful, but it is not a substitute for checking individual identifiers, because missing and duplicated records could offset one another.

## Preconditions
The reference intervals for each product must not overlap. Timestamp fields must share a well-defined interpretation, including time zones. The selected reference version must remain retrievable for replay. A deliberate historical correction may select a newer reference version, but that is a new output revision rather than an identical rerun. If the reporting requirement is to classify all purchases using current categories, the historical interval rule is the wrong contract. Agree on that distinction before choosing storage or join strategies.


An operational check can retain two different fields: the business event timestamp and the reference release identifier. The first answers which row should match within the release, while the second answers which collection of rows was available to the run. For a suspected mismatch, select o17 from the published output, retrieve that release, and repeat the effective-time predicate. An audit that stores only the current category cannot distinguish a valid historical classification from a later correction or explain why the value changed.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:00 | o17 placed | Basic at purchase |
| 10:00 | p7 changes | Plus becomes active |
| 11:00 | o17 arrives | Current-only join labels Plus |
| 11:05 | Both versions joined by key | 1,240 rows |

## Implementation boundaries
| System | Relevant behavior |
|---|---|
| PostgreSQL 16 | A left join retains unmatched left rows, and multiple matches produce multiple rows. |
| Spark 3.5.6 | A stream-static join itself is stateless. Broadcast is a physical strategy, not a historical consistency guarantee. `spark.sql.autoBroadcastJoinThreshold` defaults to 10 MiB; -1 disables threshold-based automatic broadcast. |

## Trade-offs
Versioned reference data costs storage and requires quality checks, but it makes past results explainable. A current-state lookup is simpler when historical reproducibility is not required. If both sides consist of independently arriving events, consider a Dynamic Joiner. If the reference is large, avoid forcing broadcast solely because it is described as static; physical execution and semantic correctness are separate design decisions.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16: Table Expressions",
                "url": "https://www.postgresql.org/docs/16/queries-table-expressions.html",
                "note": "JOIN matching, LEFT JOIN and multiplicity.",
            },
            {
                "title": "Spark 3.5.6: Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html",
                "note": "Stream-static and stream-stream joins, watermark bounds and session windows.",
            },
            {
                "title": "Spark 3.5.6: Performance Tuning",
                "url": "https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html",
                "note": "Broadcast threshold, hints and physical join strategy.",
            },
            {
                "title": "PostgreSQL 16: Date/Time Functions and Operators",
                "url": "https://www.postgresql.org/docs/16/functions-datetime.html",
                "note": "Timestamp comparison and timezone interpretation.",
            },
        ],
    },
    {
        "id": P("dynamic-joiner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Dynamic Joiner"),
        "summary": bilingual(
            "Ghép hai tập dữ liệu thay đổi với điều kiện thời gian và state.",
            "Join independently arriving datasets using event-time bounds.",
        ),
        "reading": bilingual(
            '''## Bài toán
Trong ví dụ ngày 15/11/2026, `order_events` và `payment_events` được ghi vào hai luồng độc lập. Đơn o17 có event time 09:00, thanh toán p17 có event time 09:06 nhưng được nhận lúc 09:14. Nghiệp vụ chỉ ghép thanh toán có cùng `order_id` và xảy ra trong vòng mười phút sau lúc đặt. Một lần đọc đơn lúc 09:02 không thấy thanh toán; nếu ghi ngay trạng thái chưa thanh toán như kết quả cuối cùng thì báo cáo sai khi p17 đến. Nếu giữ mọi đơn trong state để chờ vô hạn, lượng thông tin cần lưu sẽ tăng theo tuổi của pipeline.

## Cơ chế
Dynamic Joiner cho phép hai phía đến theo thứ tự bất kỳ. Khi o17 xuất hiện, job giữ thông tin cần để ghép theo `order_id`. Khi p17 đến, job kiểm tra cả khóa lẫn điều kiện thời gian; 09:06 thuộc khoảng từ 09:00 đến 09:10 nên tạo được một kết quả khớp. Nếu thanh toán tới trước, phía thanh toán cũng cần được lưu. Quy tắc chỉ loại state khi tiến độ event time của phía liên quan cho thấy các bản ghi tương lai nằm ngoài phạm vi mà thiết kế chấp nhận. Giới hạn mười phút là quy tắc nghiệp vụ; watermark là cơ chế xác định tiến độ và giới hạn dữ liệu đến muộn. Hai giá trị không thay thế được nhau.

::fig dynamic-join-state

```python
from pyspark.sql import functions as F
orders = order_events.withWatermark("order_time", "20 minutes").alias("o")
payments = payment_events.withWatermark("payment_time", "20 minutes").alias("p")
matched = orders.join(payments, F.expr("""
    o.order_id = p.order_id
    AND p.payment_time >= o.order_time
    AND p.payment_time <= o.order_time + INTERVAL 10 MINUTES
"""), "inner")
```

Đây là đoạn xây dựng DataFrame trong Spark 3.5.6; hai biến đầu vào đã là streaming DataFrame, chưa bao gồm sink. Mốc watermark 20 phút là cấu hình ví dụ, không phải mặc định. Nó không có nghĩa bản ghi được giữ chính xác 20 phút theo đồng hồ. Spark 3.5.6 mặc định chọn watermark toàn cục theo phía tiến chậm hơn (`spark.sql.streaming.multipleWatermarkPolicy=min`); đổi sang `max` có thể loại dữ liệu phía chậm mạnh hơn. Không đổi chính sách này khi khởi động lại từ checkpoint cũ; tài liệu yêu cầu bắt đầu query mới khi thay đổi cấu hình đó. Nếu chỉ cần các cặp khớp thì inner join phù hợp; nếu cần công bố đơn không có thanh toán, phải định nghĩa lúc nào được coi là không khớp hoặc cho phép hiệu chỉnh sau.

## Điều kiện
Nguồn cung cấp event time đáng tin, khóa ghép ổn định và quy tắc một hay nhiều thanh toán cho mỗi đơn. Nếu một đơn có nhiều lần thanh toán, một dòng mỗi cặp không còn tương đương một dòng mỗi đơn. State phải chứa đủ thông tin cho khoảng thời gian đã cam kết, và raw data cần được giữ cho việc sửa lịch sử ngoài giới hạn. Kịch bản không yêu cầu mọi bản ghi đến sau hạn đều bị engine loại; trạng thái thực tế phụ thuộc tiến độ watermark và operator. Việc xử lý đúng một cặp không bảo đảm sink không ghi lặp khi retry.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:02 | o17 only | Pending |
| 09:03 | Naive final output | Unpaid |
| 09:14 | p17 arrives | Missing match if state discarded |
| Repair | Rejoin from retained input | Paid |

## Trade-off
Giữ state lâu hơn hỗ trợ nhiều trường hợp đến muộn nhưng tốn tài nguyên và có thể trì hoãn kết quả không khớp. Theo tài liệu Spark 3.5.6, stream-stream inner join không bắt buộc watermark và điều kiện thời gian, nhưng state có thể tăng không giới hạn; outer join cần điều kiện phù hợp để xác định lúc xuất NULL. Nếu phía thanh toán thực ra là bảng đã hoàn tất theo ngày, batch join theo phiên bản có thể đơn giản hơn. Nếu một phía là tham chiếu ổn định, dùng Static Joiner.''',
            '''## The problem
On November 15, 2026, assume `order_events` and `payment_events` are delivered independently. Order o17 has an event time of 09:00. Its payment p17 occurs at 09:06 but reaches the pipeline at 09:14. The business matches a payment only when it has the same `order_id` and occurs within ten minutes after the order. At 09:02, the order is already available and the payment is not. Publishing an irreversible unpaid status at this point confuses absence in the current input with absence in the business process. Keeping every order forever would avoid that premature decision but introduces a continually expanding state requirement.

## Mechanism
A Dynamic Joiner retains information from both inputs so that the arrival order does not decide the result. When o17 arrives, the operator keeps the fields needed to match it. Once p17 arrives, the equality condition and the time interval both hold, so it can emit the match. If payments arrive first, the same principle applies to payment state. State should be removed only when the progress policy and matching horizon justify doing so. The ten-minute interval is a business rule about which events belong together. A watermark describes event-time progress and the policy for tolerating delayed data. A watermark is not another name for the ten-minute business rule.

::fig dynamic-join-state

```python
from pyspark.sql import functions as F
orders = order_events.withWatermark("order_time", "20 minutes").alias("o")
payments = payment_events.withWatermark("payment_time", "20 minutes").alias("p")
matched = orders.join(payments, F.expr("""
    o.order_id = p.order_id
    AND p.payment_time >= o.order_time
    AND p.payment_time <= o.order_time + INTERVAL 10 MINUTES
"""), "inner")
```

The Spark 3.5.6 fragment assumes two streaming DataFrames and constructs the join rather than starting a sink. Twenty minutes is an explicitly chosen watermark delay, not a default or a wall-clock retention timer. Spark 3.5.6 defaults to the minimum of the input watermarks (`spark.sql.streaming.multipleWatermarkPolicy=min`); using `max` can discard data from a slower stream more aggressively. Do not change this policy while recovering the same checkpoint; Spark documents it as a setting that must remain unchanged across recovery. An inner join is appropriate for emitting matched pairs. An unmatched output requires an additional decision about when absence becomes final or whether a later correction is permitted. The business can expose a provisional status without confusing it with the eventual result.

## Preconditions
The events need stable identifiers, credible timestamps and a clear cardinality contract. If several payment events can correspond to one order, a row per matched pair cannot automatically serve as a row per order. The design also needs a retained raw source for repairs beyond the online matching policy. Do not promise that every record outside the configured watermark delay will be rejected: the actual treatment depends on operator state and progress. Finally, a correctly produced pair can still be written twice if the output operation is replayed without an idempotent publication policy.


For operations, record the difference between a matched pair and an order that is still waiting. The count of unmatched orders at 09:02 is useful for monitoring backlog, but should not be interpreted as the count of failed payments. A repair run can reconstruct the same predicate from the retained event records and compare matched identifiers with the published set. This also makes the treatment of a delayed counterpart observable.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:02 | o17 only | Pending |
| 09:03 | Naive final output | Unpaid |
| 09:14 | p17 arrives | Missing match if state discarded |
| Repair | Rejoin from retained input | Paid |

## Trade-offs
Longer retention tolerates a wider range of delays at the expense of resources and potentially slower unmatched outputs. Spark 3.5.6 permits an inner stream-stream join without watermarks, but state can grow indefinitely without a suitable bound. Outer results need constraints that establish when no future match is expected. If payment data is delivered as a complete daily dataset, a versioned batch join may be cheaper to operate. If one side is a stable reference rather than a stream of events, use a Static Joiner.''',
        ),
        "sources": [
            {
                "title": "Spark 3.5.6: Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html",
                "note": "Stream-static and stream-stream joins, watermark bounds and session windows.",
            },
            {
                "title": "Spark 3.5.6: DataFrame.withWatermark",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.withWatermark.html",
                "note": "Watermark parameter and event time.",
            },
        ],
    },
    {
        "id": P("wrapper"),
        "kind": "pattern",
        "group": G,
        "title": vi("Wrapper"),
        "summary": bilingual(
            "Bao nội dung gốc trong một envelope có ngữ cảnh.",
            "Preserve the original payload inside a contextual envelope.",
        ),
        "reading": bilingual(
            """## Bài toán
Trong kịch bản ngày 15/11/2026, ba ứng dụng cùng gửi 100.000 sự kiện vào bảng `raw_events`. Một sự kiện e17 từ checkout có nội dung `{"event_id":"e17","status":"paid"}`. Nhóm vận hành cần biết sự kiện đến từ ứng dụng nào, được nhận lúc nào và dùng phiên bản schema nào. Nếu thêm trực tiếp các trường vào nội dung gốc, một nhà cung cấp có thể sử dụng tên trường giống hệ thống tiếp nhận. Việc sửa trường `status` thành một trạng thái xử lý còn khiến nhóm nghiệp vụ không biết đâu là trạng thái do checkout phát ra và đâu là kết luận của pipeline. Một lỗi phân tích schema vì thế có thể trở thành lỗi nghiệp vụ mà không dễ truy vết.

## Cơ chế
Wrapper tạo một bản ghi mới với hai phần: phần ngữ cảnh do pipeline sở hữu và phần nội dung gốc do nguồn sở hữu. Với e17, `source=checkout`, `received_at=09:01` và `schema_version=2` nằm ở ngoài `payload`. `payload.status` vẫn có giá trị `paid`. Người đọc có thể xử lý phiên bản schema dựa vào phần ngoài rồi chuyển đúng bộ phân tích cho phần trong. Khi cần xem dữ liệu nguồn, họ chỉ đọc `payload` thay vì phải đoán trường nào được bổ sung trong quá trình ingestion.

::fig wrapper-envelope

```sql
SELECT jsonb_build_object(
    'source', source,
    'received_at', received_at,
    'schema_version', schema_version,
    'payload', payload
) AS envelope
FROM raw_events;
```

Ví dụ PostgreSQL 16 giả định `payload` có kiểu JSONB và các cột ngữ cảnh đã được tạo ở bước thu nhận. Hàm dựng JSON tạo một đối tượng chứa payload như giá trị lồng bên trong. Đây là bảo toàn nội dung logic, không phải cam kết giữ từng byte của văn bản JSON gốc. Nếu đội kiểm toán cần chữ ký hoặc checksum trên dữ liệu đầu vào, phải giữ riêng dữ liệu byte gốc hoặc tham chiếu bất biến tới nó. Không tính lại checksum từ JSON đã phân tích rồi tuyên bố đó là bản gốc.

## Điều kiện
Cần có schema cho envelope và quy tắc phân biệt ai có quyền đặt từng thuộc tính. Trường `received_at` là thời gian lần tiếp nhận được ghi nhận, không thay thế event time do nguồn cung cấp. Nếu cần biết lần tiếp nhận đầu tiên khi replay, phải lưu giá trị đó và giữ lại thay vì ghi đè bằng thời điểm retry. Mỗi reader cần biết phiên bản envelope, còn phiên bản payload có thể thay đổi độc lập. Payload cũ vẫn cần được hỗ trợ hoặc chuyển qua một bước migration rõ ràng. Nếu trường bên trong và bên ngoài có nghĩa trùng nhau, phải định nghĩa trường có thẩm quyền cho mỗi mục đích sử dụng; không tạo hai giá trị song song mà không có quy ước.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:00 | e17 emitted | status=paid |
| 09:01 | Ingestion writes status=accepted into payload | Original status lost |
| 09:05 | Consumer reads modified value | Payment meaning changes |
| Replay | Envelope preserves both meanings | Original paid status |

## Trade-off
Envelope làm tăng kích thước mỗi record và thay đổi đường dẫn mà ứng dụng sử dụng để lấy trường nghiệp vụ. Nếu các client hiện tại bắt buộc đọc JSON phẳng và không thể nâng cấp, Metadata Decorator có thể phù hợp nếu toàn bộ đường truyền giữ metadata. Nếu mục đích chính là bổ sung category hay giá theo khóa, Static Joiner giải quyết việc tra cứu; wrapper chỉ quy định cách đóng gói kết quả, không tự cung cấp thông tin tham chiếu. Cần kiểm tra cả khả năng đọc payload lẫn envelope khi thay đổi schema.""",
            """## The problem
In an illustrative pipeline on November 15, 2026, three applications deliver 100,000 records to `raw_events`. Event e17 comes from checkout with the payload `{"event_id":"e17","status":"paid"}`. Operations wants to identify the originating application, the receipt timestamp and the payload schema version. Inserting those fields directly into the original object seems straightforward until an application uses the same field names for its own purposes. In particular, replacing `status` with an ingestion status such as accepted destroys the distinction between a payment that occurred and a message that was successfully received. Consumers then have to infer the origin and meaning of fields that look identical.

## Mechanism
A Wrapper establishes two namespaces in a new record: an outer context owned by the pipeline and an inner payload owned by the producer. For e17, `source=checkout`, `received_at=09:01` and `schema_version=2` belong to the envelope. The field `payload.status` remains paid. A reader can inspect the outer version information before choosing a parser for the inner data. A troubleshooting tool can extract the original logical payload without reconstructing it from a mixture of source fields and pipeline-generated fields. The envelope makes ownership visible in the structure rather than leaving it to a naming convention.

::fig wrapper-envelope

```sql
SELECT jsonb_build_object(
    'source', source,
    'received_at', received_at,
    'schema_version', schema_version,
    'payload', payload
) AS envelope
FROM raw_events;
```

The PostgreSQL 16 example assumes a JSONB payload and three context columns established during ingestion. Building the enclosing JSON object preserves the logical value of that payload. It is not a byte-for-byte preservation guarantee for the original JSON text. If a downstream audit verifies a signature or checksum of the original message, retain the original bytes or a stable reference to them separately. A reserialized JSON value is not evidence that the signed input was preserved. This distinction matters even if the business fields look unchanged.

## Preconditions
Define which component owns each envelope field and how the envelope version evolves. Receipt time should not be confused with the event time supplied by checkout. If the contract requires the first recorded receipt time to survive replay, store that value and reuse it rather than replacing it with the latest attempt time. Envelope and payload versions may evolve independently, so consumers need a compatibility or migration policy for both. When context and payload contain apparently equivalent information, specify which field is authoritative for each use. The wrapper does not resolve disagreements between the two namespaces by itself.


A practical contract test starts with e17 and additional source fields that deliberately resemble envelope attributes. The expected result preserves the original logical payload, including the colliding field, while the outer context still describes ingestion. A second test reprocesses e17 on the following day and compares the original receipt timestamp and the new attempt identifier. These tests target different errors: accidental field ownership changes and accidental rewriting of historical context. A successful parse alone would not detect either one.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:00 | e17 emitted | status=paid |
| 09:01 | Ingestion writes status=accepted into payload | Original status lost |
| 09:05 | Consumer reads modified value | Payment meaning changes |
| Replay | Envelope preserves both meanings | Original paid status |

## Trade-offs
An envelope increases record size and changes how readers address business attributes. A Metadata Decorator may be preferable for existing clients that must continue to read a flat payload, provided the delivery path retains the metadata. If the work actually consists of looking up a category or price, use a Static Joiner to obtain that value first; a wrapper only determines how the result is represented. Treat consumer compatibility and raw evidence retention as separate concerns when evolving the contract.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16: JSON Functions and Operators",
                "url": "https://www.postgresql.org/docs/16/functions-json.html",
                "note": "jsonb_build_object and JSON extraction.",
            },
            {
                "title": "Kafka 3.9: ProducerRecord",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html",
                "note": "Key, partition, value and headers are separate record attributes.",
            },
            {
                "title": "PostgreSQL 16: JSON Types",
                "url": "https://www.postgresql.org/docs/16/datatype-json.html",
                "note": "JSONB does not preserve the exact input text.",
            },
        ],
    },
    {
        "id": P("metadata-decorator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Metadata Decorator"),
        "summary": bilingual(
            "Bổ sung ngữ cảnh qua metadata mà không thay payload.",
            "Attach context through metadata without changing the payload.",
        ),
        "reading": bilingual(
            """## Bài toán
Ngày 15/11/2026, topic `payments` trong ví dụ có 100.000 bản ghi mỗi ngày. Sáu consumer đã được triển khai, trong đó hai consumer kiểm tra chính xác byte của `value` theo hợp đồng cũ. Bản ghi e17 có key là e17 và chứa thông tin thanh toán; nhóm vận hành muốn thêm `source=checkout` và `schema_version=2` để biết bản ghi được tạo ra từ đâu. Không thể đổi schema payload trong hai tuần tới. Nếu dùng một envelope hoặc sửa đối tượng JSON trực tiếp, hai consumer cũ sẽ nhận nội dung khác hợp đồng. Tuy nhiên, việc không có thông tin bổ sung khiến quá trình xác định nguồn lỗi rất tốn thời gian.

## Cơ chế
Metadata Decorator đặt thông tin bổ sung vào phần metadata của đối tượng lưu trữ hoặc thông điệp, thay vì chỉnh nội dung nghiệp vụ. Trong Kafka, `ProducerRecord` có key, value, timestamp, partition và headers. Với e17, pipeline có thể giữ nguyên key và byte value, rồi bổ sung hai header. Consumer cũ đọc value như trước; công cụ đối soát mới đọc cả headers và value. Điều quan trọng không phải chỉ là dữ liệu đi được tới broker, mà là reader cần thông tin có thể truy cập đúng metadata sau tất cả các bước chuyển tiếp.

::fig metadata-path

Giả sử bộ chuyển tiếp từ topic này sang topic `payments_archive` đọc cả key, value và headers rồi tạo record mới. Nếu giữ cả ba, yêu cầu về thông tin nguồn vẫn được đáp ứng ở topic đích. Nhưng nếu một job xuất chỉ `value` ra JSON, hai header không tự trở thành hai trường trong file JSON. Vì vậy hợp đồng metadata cần có phạm vi: bắt đầu tại đâu, được bảo toàn qua những thành phần nào và kết thúc ở đối tượng nào. Nếu bảng archive phải phục vụ kiểm toán dài hạn, có thể bổ sung cột riêng ở bảng đó mà vẫn giữ byte value nguyên vẹn. Đây là một thay đổi ở đích, không phải thay schema payload trên topic cũ.

## Điều kiện
Metadata cần có quy ước tên, kiểu mã hóa và quyền ghi. Ví dụ `schema_version` dùng chuỗi UTF-8 biểu diễn số phiên bản và chỉ producer đã xác thực được ghi. Đó là hợp đồng ứng dụng, không phải tính năng kiểm tra kiểu tự động của Kafka headers. Không đưa các dữ liệu bắt buộc để diễn giải nghiệp vụ vào header nếu một consumer hợp lệ không thể nhìn thấy chúng. Không dùng header như cơ chế bảo mật: một trường tự khai nguồn không thay thế xác thực danh tính. Hợp đồng giữ nguyên payload cũng phải xác định key có được thay không; đổi key có thể làm thay đổi cách phân phối record và phá vỡ thiết kế thứ tự hiện tại.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:00 | e17 has original value | Legacy client decodes |
| 09:01 | Headers attached | Audit sees source and version |
| 09:05 | Export writes value only | Archive lacks context |
| Repair | Archive includes explicit metadata columns | Evidence restored from retained source |

## Theo từng hệ thống
Kafka 3.9 cho phép producer truyền headers riêng với value. Điều này không khẳng định mọi connector, file sink hoặc công cụ hiển thị đều giữ hoặc đọc được headers. Phải kiểm tra chính adapter đang sử dụng, bằng bản ghi mẫu e17 và đối chiếu từng thuộc tính ở đích.

## Trade-off
Metadata giữ khả năng tương thích của payload nhưng đặt thêm yêu cầu lên toàn bộ đường truyền. Khi một thuộc tính là dữ liệu nghiệp vụ thiết yếu hoặc phải tồn tại qua nhiều định dạng không giữ metadata, Wrapper hoặc schema mới có thể phù hợp hơn. Nếu metadata chỉ phục vụ kiểm tra trong phạm vi Kafka, tránh nhân đôi payload sẽ giảm thay đổi đối với consumer cũ. Quyết định này phụ thuộc khả năng đọc tại đích, không chỉ API gửi.""",
            """## The problem
On November 15, 2026, assume the `payments` topic receives 100,000 records a day. Six consumers are deployed, and two validate the exact bytes of the message value under an existing contract. Operations needs to attach `source=checkout` and `schema_version=2` to event e17, whose key is e17, for troubleshooting. The payload contract cannot change during the next two weeks. Editing the JSON or placing it in a new envelope changes what the older consumers receive. Leaving the data untouched, on the other hand, gives the support team too little context to identify which producer version was responsible for a malformed message.

## Mechanism
A Metadata Decorator places the extra information in a metadata channel rather than modifying the business payload. Kafka's `ProducerRecord` represents headers separately from the key, value, partition and timestamp. For e17, the producer can preserve the key and the original value bytes while attaching two headers. Existing readers can continue to consume the value; a new audit reader can inspect both the headers and the value. The important question is not simply whether the broker accepts this record, but whether every downstream interface that needs the context actually makes it available.

::fig metadata-path

Suppose an adapter forwards messages to `payments_archive` by reading the original key, value and headers and constructing new records. If the adapter retains those fields, the audit information survives that hop. A separate job that exports only the value to a JSON file does not automatically turn the headers into JSON properties. Define the metadata contract across the entire path: where the context is created, which transformations preserve it and which destination exposes it. If the archive must serve long-term audit queries, write the relevant context to explicit archive columns alongside the original value bytes. This changes the archive representation without changing the legacy topic payload.

## Preconditions
Establish header names, encodings and ownership. In this example, the schema version is a UTF-8 string and only an authenticated producer is allowed to assign its value under the application contract. Kafka's header API does not enforce that particular type or authorization rule. A context field required for business interpretation cannot live exclusively in a header if a supported reader is unable to see it. A self-declared source field also does not prove the producer's identity. Finally, preserve the key when required: changing a key can alter the distribution of records and invalidate assumptions made by downstream ordering logic. Keeping the value bytes alone is not sufficient when the original key participates in the contract.


For a rollout, capture a known record before and after each adapter. Compare key and value as bytes, and compare the required metadata fields according to their declared encoding. This gives the team a concrete way to find the first interface that breaks the contract without changing the consumers that are already deployed.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:00 | e17 has original value | Legacy client decodes |
| 09:01 | Headers attached | Audit sees source and version |
| 09:05 | Export writes value only | Archive lacks context |
| Repair | Archive includes explicit metadata columns | Evidence restored from retained source |

## Implementation boundary and trade-offs
Kafka 3.9 provides a distinct header field, but that does not establish preservation by every connector or file writer. Exercise the actual forwarding adapter with e17 and compare its fields at the destination. Metadata decoration avoids a payload migration but introduces an end-to-end transport dependency. When the extra fields become essential business data across formats that cannot retain headers, a Wrapper or a new payload schema is more appropriate. Keep the decorator when the intended consumers can reliably access the metadata without changing the existing business contract.""",
        ),
        "sources": [
            {
                "title": "Kafka 3.9: ProducerRecord",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html",
                "note": "Key, partition, value and headers are separate record attributes.",
            },
            {
                "title": "Kafka 3.9: Producer Configs",
                "url": "https://kafka.apache.org/39/configuration/producer-configs/",
                "note": "Producer idempotence, acknowledgements, retries and in-flight ordering.",
            },
        ],
    },
    {
        "id": P("distributed-aggregator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Distributed Aggregator"),
        "summary": bilingual(
            "Tổng hợp dữ liệu cùng khóa từ nhiều partition.",
            "Combine contributions across distributed partitions.",
        ),
        "reading": bilingual(
            """## Bài toán
Xét job báo cáo ngày 15/11/2026 đọc `orders` trên Spark. Dữ liệu được lưu theo giờ đặt đơn, tổng cộng 20 triệu dòng, nên đơn của một cửa hàng có thể nằm ở nhiều input partition. Ví dụ hai partition chứa đơn của s7: A có 100 đơn tổng giá trị 1.000 đơn vị tiền, B có 10 đơn tổng 500. Nhóm cần một dòng mỗi cửa hàng với số đơn, doanh thu và giá trị trung bình của đơn. Nếu mỗi task tính trung bình của partition rồi lấy trung bình các kết quả, s7 có giá trị 30 thay vì 1.500/110, xấp xỉ 13,64. Sai số phát sinh vì hai nhóm có số đơn khác nhau, không phải vì dữ liệu bị thiếu.

## Cơ chế
Distributed Aggregator đưa các phần đóng góp cùng khóa về một kết quả chung, dù dữ liệu gốc nằm trên nhiều worker. Với phép tính tổng và đếm, mỗi task có thể tạo cặp `(sum_amount, order_count)` cho từng khóa trước khi trao đổi dữ liệu. Khi các cặp của s7 gặp nhau, job cộng riêng từng thành phần rồi mới chia. Như vậy cả 110 đơn đều có trọng số như nhau. Chỉ trao đổi các cặp nhỏ có thể giảm lượng dữ liệu so với trao đổi toàn bộ record, nếu số khóa lặp lại đủ nhiều và engine thực hiện được bước tổng hợp cục bộ.

::fig distributed-partials

```python
from pyspark.sql import functions as F
result = (orders.groupBy("store_id")
    .agg(F.sum("amount").alias("total_amount"),
         F.count("*").alias("order_count"))
    .withColumn("avg_amount", F.col("total_amount") / F.col("order_count")))
```

Ví dụ giả định mỗi dòng là một đơn, `amount` không NULL và được lưu với đơn vị tiền thống nhất. Không lấy số dòng làm số đơn nếu bảng thực tế là chi tiết từng mặt hàng. Trong Spark, việc nhóm lại khóa có thể cần shuffle; kiểm tra physical plan và metric trước khi kết luận nút thắt nằm ở mạng. Một phép tổng hợp gọn theo khóa thường giảm dữ liệu trước shuffle, nhưng lợi ích còn phụ thuộc độ phân tán và số lượng khóa khác nhau trong từng partition.

## Điều kiện
Các phần kết quả phải có thể kết hợp mà không làm mất ý nghĩa. Tổng và đếm có tính cộng được theo các tập không chồng nhau; trung bình cần cả tổng lẫn số lượng. Với count distinct, cộng số lượng khác nhau ở từng partition sẽ đếm trùng ID xuất hiện ở nhiều nơi; cần cơ chế hợp nhất tập hoặc thuật toán phù hợp với yêu cầu độ chính xác. Kịch bản còn giả định input đã được loại bản ghi lặp theo hợp đồng. Nếu một phần đầu vào được chạy lại, thiết kế xuất kết quả phải thay đúng phạm vi hoặc cập nhật theo identity, không cộng lại phần đã công bố.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 06:00 | A: 100 orders, 1,000 | Local avg 10 |
| 06:00 | B: 10 orders, 500 | Local avg 50 |
| 06:02 | Average of local averages | 30 |
| 06:03 | Merge sum and count | 110 orders, avg 13.64 |

## Trade-off
Shuffle tiêu tốn mạng, bộ nhớ và có thể phát sinh spill; khóa quá lớn có thể làm chậm một task. Nếu cần chia tải một khóa cho phép tính cộng được, có thể tổng hợp theo khóa và salt rồi hợp nhất trở lại khóa gốc. Chi phí là thêm bước và khó kiểm tra nếu logic không kết hợp được. Nếu mọi dòng cùng khóa đã được bảo đảm nằm cùng một processing partition, Local Aggregator có thể bỏ lần trao đổi đó. Không đánh đổi tính đúng để bỏ shuffle.""",
            """## The problem
An illustrative Spark reporting job on November 15, 2026 reads 20 million rows from `orders`, stored by order hour. Orders for the same store can therefore appear in different input partitions. Partition A contains 100 orders for s7 worth 1,000 currency units in total. Partition B contains 10 orders worth 500. The desired result has one row per store with the order count, total amount and mean order value. Averaging the two partition means produces 30, although the actual mean is 1,500 divided by 110, or approximately 13.64. The inputs are complete; the error comes from combining intermediate results with the wrong mathematical rule.

## Mechanism
A Distributed Aggregator combines contributions for the same grouping key across workers. Each worker can first reduce its own records to a pair consisting of the amount sum and the order count. Once the pairs for s7 reach the same final group, the job adds corresponding components and divides only after the merge. Every order consequently contributes equal weight to the mean. When local reduction is possible, exchanging compact aggregate state rather than entire records can reduce the volume of the shuffle. The extent of the saving depends on the number of repeated keys within each input partition and on the actual execution plan.

::fig distributed-partials

```python
from pyspark.sql import functions as F
result = (orders.groupBy("store_id")
    .agg(F.sum("amount").alias("total_amount"),
         F.count("*").alias("order_count"))
    .withColumn("avg_amount", F.col("total_amount") / F.col("order_count")))
```

The fragment assumes one row per order, a non-null amount and a common currency unit. Counting rows would be the wrong measure if `orders` actually stored one row per line item. In Spark, grouping records distributed by another key can require a shuffle. Inspect the physical plan and execution metrics before identifying the network as the primary bottleneck. Local aggregation can be effective when input groups repeat, while high cardinality can limit the reduction. The result must still contain a single combined value for each store regardless of how much intermediate data was exchanged.

## Preconditions
The intermediate representation has to support a correct merge. Sums and counts over disjoint input sets can be added; a mean needs the numerator and denominator. Exact distinct counts cannot generally be added across partitions because an identifier may occur in both. They need a different merge representation or a separate exact computation. The example also assumes that duplicate inputs have already been resolved according to the business identity contract. If a batch is replayed, publication must replace the intended scope or otherwise avoid applying the same contribution a second time. A mathematically correct aggregation does not make repeated publication safe.


A useful reconciliation compares the sum and count before and after combining the partial records, not just the final displayed average. In the s7 example, both totals must remain 1,500 and 110. Validate the identities of input contributions separately when retries or overlapping batches are possible. This distinguishes an arithmetic error from a publication error that applies valid arithmetic to the same contribution twice.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 06:00 | A: 100 orders, 1,000 | Local avg 10 |
| 06:00 | B: 10 orders, 500 | Local avg 50 |
| 06:02 | Average of local averages | 30 |
| 06:03 | Merge sum and count | 110 orders, avg 13.64 |

## Trade-offs
A shuffle introduces network transfer, memory use and possible disk spill. For an additive metric, a heavily skewed key can be divided into salted subgroups and merged in a subsequent stage, at the cost of more coordination and computation. If the input layout already guarantees that a complete grouping key belongs to one processing partition, a Local Aggregator may avoid this exchange. Avoiding a shuffle is useful only when the resulting aggregate remains complete.""",
        ),
        "sources": [
            {
                "title": "Spark 3.5.6: RDD Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html",
                "note": "Shuffle and keyed reductions; map-side combination.",
            },
            {
                "title": "PostgreSQL 16: Aggregate Functions",
                "url": "https://www.postgresql.org/docs/16/functions-aggregate.html",
                "note": "SUM, COUNT and AVG semantics.",
            },
            {
                "title": "Spark 3.5.6: Performance Tuning",
                "url": "https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html",
                "note": "Broadcast threshold, hints and physical join strategy.",
            },
            {
                "title": "Spark 3.5.6: DataFrame.groupBy",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.groupBy.html",
                "note": "Grouping and aggregate example API.",
            },
        ],
    },
    {
        "id": P("local-aggregator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Local Aggregator"),
        "summary": bilingual(
            "Tổng hợp ngay tại partition chứa trọn vẹn khóa.",
            "Aggregate where a complete grouping key is already colocated.",
        ),
        "reading": bilingual(
            """## Bài toán
Trong ví dụ ngày 15/11/2026, một topic `store_events` nhận 4 triệu sự kiện mỗi ngày, có tám partition và key là `store_id`. Nhóm phân tích muốn đếm sự kiện theo cửa hàng trong từng giờ. Đối với giờ 09:00, P0 chứa 100 sự kiện của s7, P1 chứa 60 sự kiện của s9. Hợp đồng ban đầu bảo đảm mọi sự kiện cùng cửa hàng trong phạm vi giờ đều nằm ở một partition và được một đơn vị xử lý đọc đầy đủ. Khi tăng số partition lên 12, producer mới đưa 20 sự kiện bổ sung của s7 vào P2 trong lúc P0 còn dữ liệu cũ. Nếu mỗi worker công bố một kết quả cuối cho khóa mà nó nhìn thấy, hệ thống có hai dòng s7 hoặc một dòng bị ghi đè.

## Cơ chế
Local Aggregator dùng sự đồng vị trí sẵn có của dữ liệu để tránh đưa các nhóm qua mạng lần nữa. Khi s7 chỉ có trong P0, worker đọc P0 có đủ đầu vào để tính 100. Worker đọc P1 có đủ thông tin để tính 60 cho s9. Hệ thống có thể xử lý nhiều cửa hàng song song mà mỗi cửa hàng vẫn chỉ có một kết quả hoàn chỉnh. Khác với bước partial aggregation của Distributed Aggregator, kết quả local ở đây không đòi hỏi một bước cộng tiếp giữa các worker. Cơ sở của phép tối ưu là hợp đồng phân phối dữ liệu, không phải việc mỗi worker tự gọi một hàm tổng hợp.

::fig local-key-layout

Trong Spark, `sortWithinPartitions("store_id")` chỉ sắp xếp nội bộ. Nếu cùng một khóa có mặt ở hai processing partition, việc sort không đưa chúng về cùng nơi. Một lệnh `repartition(8, "store_id")` có thể tổ chức lại theo khóa, nhưng bước đó đã thực hiện việc phân phối dữ liệu mà thiết kế local muốn tránh. Trong Kafka Streams, `groupByKey()` sử dụng key hiện tại; nếu trước đó có phép đổi key cần phân phối lại thì thư viện có thể tạo repartition topic. Phải kiểm tra topology và cả cách producer xác định partition; không chỉ đọc tên API rồi kết luận không có trao đổi dữ liệu.

## Điều kiện
Định nghĩa rõ phạm vi hoàn chỉnh: ở đây là một giờ và một `store_id`. Hợp đồng đồng vị trí phải đúng cho mọi nguồn, phiên bản phân phối và replay trong phạm vi ấy. Một storage partition hoặc một file không tự động tương ứng với một processing partition. Nếu dùng nhiều nguồn hoặc chia file để đọc song song, cần chứng minh toàn bộ khóa vẫn được xử lý cùng nhau. Khi thay đổi số partition, có thể hoàn tất các phạm vi cũ rồi chuyển nguồn tại ranh giới đã xác nhận, hoặc phân phối lại toàn bộ phạm vi đang mở. Cần kiểm tra đầy đủ dữ liệu và cách xử lý bản ghi muộn trước khi công bố kết quả.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:20 | P0 holds s7=100 | One local contribution |
| 09:30 | Routing changes | P2 receives s7=20 |
| 10:00 | Local results published | 100 and 20 instead of 120 |
| Repair | Merge both contributions | s7=120 |

## Trade-off
Bố trí theo khóa tiết kiệm một lần phân phối nhưng giới hạn sự linh hoạt khi thay đổi khóa nhóm hoặc mở rộng. Báo cáo theo loại sự kiện không nhất thiết đồng vị trí theo `store_id`. Khi không thể duy trì hợp đồng phân phối, dùng Distributed Aggregator; nếu chỉ một số phạm vi bị ảnh hưởng, sửa riêng chúng với phép hợp nhất đầy đủ. Đừng sửa bằng cách chọn dòng có số đếm lớn nhất, vì không có lý do nào cho rằng phần nhỏ hơn đã nằm trong phần lớn hơn.""",
            """## The problem
In an illustrative deployment on November 15, 2026, `store_events` receives four million events per day through eight Kafka partitions keyed by `store_id`. Analysts need an hourly event count per store. During the 09:00 hour, P0 holds 100 events for s7 and P1 holds 60 for s9. The original routing contract places every event for a store within that hour in one partition, read completely by one processing unit. An expansion to twelve partitions changes the routing. A newer producer sends 20 additional s7 events to P2 while the older contribution remains in P0. Publishing one supposedly final result per key from each worker produces two s7 rows or overwrites one with the other.

## Mechanism
A Local Aggregator exploits an existing placement guarantee so that grouping does not require another network exchange. If s7 exists only in P0, its worker has all the input needed to calculate 100. The P1 worker can independently calculate 60 for s9. Different stores can be processed concurrently while each store still has a complete aggregate. Unlike the partial phase of a Distributed Aggregator, the local result is intended to be final for the declared scope, not an intermediate value waiting for a global reduction. The optimization follows from the placement invariant, not simply from running a group-by function on a worker.

::fig local-key-layout

In Spark, `sortWithinPartitions("store_id")` orders records inside individual partitions. It does not move matching keys together when they are already split. Calling `repartition(8, "store_id")` can establish a new key distribution, but that redistribution is precisely the exchange the local design aims to avoid. In Kafka Streams, `groupByKey()` groups on the current record key, yet a preceding key-changing operation may cause the library to insert a repartition topic. Inspect the actual topology and verify the producer routing contract before declaring the aggregation local. Neither an API name nor a storage layout label is sufficient proof of completeness.

## Preconditions
Define the completeness scope, which is one hour and one `store_id` here. The colocation guarantee must hold across all relevant sources, routing versions and replays. A storage file or directory partition need not map to exactly one processing partition. Parallel reads or multiple sources can split a logical grouping key. During a partition-count migration, finish old scopes before activating a new routing scheme, or explicitly redistribute all data for scopes that remain open. Check late-arrival and publication policies as well: correct placement cannot establish that all records have already arrived. A final aggregate should be labeled final only after the agreed completeness condition is met.


For a migration test, route representative keys through both versions and inspect the actual partition assignments for an open reporting interval. A topology that looked correct before a producer change can cease to satisfy the input invariant. Record the routing version together with the processing scope so the affected interval can be identified during repair.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:20 | P0 holds s7=100 | One local contribution |
| 09:30 | Routing changes | P2 receives s7=20 |
| 10:00 | Local results published | 100 and 20 instead of 120 |
| Repair | Merge both contributions | s7=120 |

## Trade-offs
A stable key layout eliminates an exchange but restricts scaling and the grouping dimensions that can be served locally. Counts by event type may not share the store-based placement. When the invariant cannot be maintained, switch to a Distributed Aggregator, or repair the affected scopes through a complete merge. Choosing the larger local result does not repair a split key because the smaller contribution need not be contained in the larger one. The physical optimization is worthwhile only when it preserves the semantic contract.""",
        ),
        "sources": [
            {
                "title": "Kafka 3.9: KStream",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/streams/kstream/KStream.html",
                "note": "groupByKey may repartition after key-changing transformations.",
            },
            {
                "title": "Kafka 3.9: ProducerRecord",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html",
                "note": "Key, partition, value and headers are separate record attributes.",
            },
            {
                "title": "Spark 3.5.6: sortWithinPartitions",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html",
                "note": "Ordering inside individual partitions, not global grouping.",
            },
            {
                "title": "Spark 3.5.6: repartition",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.repartition.html",
                "note": "Hash partitioning by expressions.",
            },
            {
                "title": "Spark 3.5.6: RDD Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html",
                "note": "Shuffle and keyed reductions; map-side combination.",
            },
        ],
    },
    {
        "id": P("incremental-sessionizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Incremental Sessionizer"),
        "summary": bilingual(
            "Giữ phiên chưa kết thúc giữa các lần chạy batch.",
            "Carry unfinished sessions across batch boundaries.",
        ),
        "reading": bilingual(
            """## Bài toán
Ngày 15/11/2026, bảng `clicks` minh họa có 2 triệu sự kiện mỗi ngày, được thu nhận theo từng giờ. Nhóm báo cáo định nghĩa một phiên theo `user_id`: hai sự kiện liên tiếp cách nhau dưới 20 phút thuộc cùng phiên; từ 20 phút trở lên bắt đầu phiên mới. Người dùng u7 có ba sự kiện lúc 09:50, 10:05 và 10:40. Nếu job tổng hợp từng giờ độc lập, sự kiện 09:50 và 10:05 bị tách vì chúng nằm ở hai lô khác nhau. Báo cáo có ba phiên, trong khi theo quy tắc nghiệp vụ chỉ có hai. Việc chạy batch thường xuyên hơn không tự khắc phục được vấn đề, vì phiên vẫn có thể đi qua bất kỳ ranh giới nào.

## Cơ chế
Incremental Sessionizer giữ lại các phiên đang mở giữa hai lần chạy. Sau khi xử lý giờ 09:00, job lưu state của u7 gồm thời điểm bắt đầu 09:50, thời điểm cuối 09:50, số sự kiện một và identity của các đóng góp cần thiết cho việc loại trùng. Tại lô kế tiếp, sự kiện 10:05 cách 15 phút nên được ghép vào phiên đó. Sự kiện 10:40 cách 35 phút nên bắt đầu phiên khác. Với giả định các sự kiện trước 11:00 đã đầy đủ, phiên thứ nhất kết thúc sau khoảng im lặng đến 10:25; phiên thứ hai đủ điều kiện đóng ở 11:00. Mốc đóng phiên không nhất thiết là thời điểm cuối cùng có hành vi.

::fig batch-session-carry

```sql
WITH ordered AS (
  SELECT user_id, event_id, event_time,
         LAG(event_time) OVER (PARTITION BY user_id
           ORDER BY event_time, event_id) AS previous_time
  FROM clicks
), marked AS (
  SELECT *, CASE WHEN previous_time IS NULL OR
    event_time - previous_time >= INTERVAL '20 minutes'
    THEN 1 ELSE 0 END AS starts_session
  FROM ordered
)
SELECT *, SUM(starts_session) OVER (PARTITION BY user_id
  ORDER BY event_time, event_id ROWS UNBOUNDED PRECEDING) AS session_no
FROM marked;
```

SQL PostgreSQL 16 trên mô tả quy tắc phân nhóm cho một phạm vi đầu vào đầy đủ; chạy riêng trên từng lô sẽ không thực hiện được pattern. Job incremental phải ghép thêm state hoặc dữ liệu phiên đang mở và quản lý việc công bố. Thứ tự phụ `event_id` giúp kết quả nhất quán khi event time bằng nhau. `session_no` chỉ là số thứ tự trong đầu vào được xét, không phải ID bền vững qua mọi backfill.

## Điều kiện
Nguồn phải cung cấp ranh giới đầy đủ đáng tin hoặc quy tắc lateness đã thống nhất. Thời điểm hiện tại của máy chạy không chứng minh rằng mọi sự kiện trước đó đã đến. State pending và tiến độ lô phải được lưu nhất quán với kết quả công bố; nếu không, crash có thể làm mất phần phiên chưa đóng hoặc ghi lại kết quả đã đóng. Dữ liệu đến muộn sau khi chốt có thể nối hai phiên từng được coi là riêng biệt, vì vậy cần sửa lại cả phạm vi phụ thuộc chứ không chỉ cộng thêm một sự kiện. Giữ raw data và revision giúp thực hiện việc này.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 10:00 | Batch closes blindly | Session 09:50 |
| 10:05 | New batch sees u7 | New session |
| 10:40 | Gap 35 min | Third session |
| 11:00 | Correct carry and close | Two sessions |

## Trade-off
State theo lô nhỏ hơn việc đọc toàn bộ lịch sử mỗi giờ, nhưng tạo phụ thuộc giữa các lần chạy. Nếu state bị sai, có thể cần chạy lại nhiều lô liên tiếp hoặc xây dựng lại từ raw data. Khi yêu cầu freshness tính bằng giây và nguồn liên tục, Stateful Sessionizer thích hợp hơn. Nếu chỉ tính một khoảng lịch sử đã đầy đủ một lần, SQL batch toàn phạm vi có thể đủ, không cần duy trì pending state.""",
            """## The problem
Assume the illustrative `clicks` table receives two million events daily on November 15, 2026, in hourly deliveries. A session is defined per `user_id`: consecutive events less than twenty minutes apart belong together, while a gap of twenty minutes or longer begins a new session. User u7 has events at 09:50, 10:05 and 10:40. Processing the hourly inputs independently splits the first two events at the batch boundary. It produces three sessions instead of the two implied by the business rule. Shortening the schedule does not solve this problem, because a sequence of activity can cross any arbitrary processing boundary.

## Mechanism
An Incremental Sessionizer carries unfinished sessions between runs. After processing the 09:00 hour, the job retains u7's session with a first and last event at 09:50, a count of one and the contribution identities needed for duplicate handling. The next run extends it with the 10:05 event, which is fifteen minutes later. The event at 10:40 is separated by thirty-five minutes and starts another session. Assuming the source is complete before 11:00, the first session has accumulated sufficient inactivity by 10:25, and the second becomes eligible for closure at 11:00. A closure boundary is distinct from the timestamp of the last actual user interaction.

::fig batch-session-carry

```sql
WITH ordered AS (
  SELECT user_id, event_id, event_time,
         LAG(event_time) OVER (PARTITION BY user_id
           ORDER BY event_time, event_id) AS previous_time
  FROM clicks
), marked AS (
  SELECT *, CASE WHEN previous_time IS NULL OR
    event_time - previous_time >= INTERVAL '20 minutes'
    THEN 1 ELSE 0 END AS starts_session
  FROM ordered
)
SELECT *, SUM(starts_session) OVER (PARTITION BY user_id
  ORDER BY event_time, event_id ROWS UNBOUNDED PRECEDING) AS session_no
FROM marked;
```

The PostgreSQL 16 query demonstrates grouping within a complete input scope. Running it on each hour independently does not implement the incremental pattern. The job must combine new events with pending state or the relevant pending session input and manage publication explicitly. The event identifier supplies a tie-breaker for equal timestamps. The derived session number is an ordinal within the input being processed, not an immutable identity across arbitrary historical corrections.

## Preconditions
The source must provide a credible completeness boundary or an agreed lateness policy. The scheduler's wall clock is not evidence that all earlier events are available. Persist pending state and batch progress consistently with published results; otherwise a crash can remove unfinished activity or duplicate a completed output. A late event may bridge two sessions previously treated as independent, so correction can require replacing both rather than incrementing one count. Retained raw input and versioned publication provide the basis for such repairs. The design must also specify how state is rebuilt if a historical run changes a session that was carried into later runs.


A practical regression test compares incremental outputs with a full calculation over the same complete input. Feed the 09:50 event into the first run, the two later events into the next, and check both the pending representation and final records. Repeat with a failure between publication and pending-state persistence. That test exercises the dependency between runs rather than only the SQL expression that identifies session boundaries.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 10:00 | Batch closes blindly | Session 09:50 |
| 10:05 | New batch sees u7 | New session |
| 10:40 | Gap 35 min | Third session |
| 11:00 | Correct carry and close | Two sessions |

## Trade-offs
Carrying state reduces repeated reads of history but introduces dependencies between successive runs. A faulty pending state may require replaying several runs in order or rebuilding from retained events. When freshness is measured in seconds and a continuous input is available, a Stateful Sessionizer offers a better fit. For a one-time calculation over a complete historical dataset, the batch SQL calculation alone can be sufficient. Incremental state is useful when repeated scans would otherwise dominate the workload.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16: Window Functions",
                "url": "https://www.postgresql.org/docs/16/functions-window.html",
                "note": "LAG and running aggregate window functions.",
            },
            {
                "title": "PostgreSQL 16: Aggregate Functions",
                "url": "https://www.postgresql.org/docs/16/functions-aggregate.html",
                "note": "SUM, COUNT and AVG semantics.",
            },
            {
                "title": "PostgreSQL 16: Date/Time Functions and Operators",
                "url": "https://www.postgresql.org/docs/16/functions-datetime.html",
                "note": "Timestamp subtraction and interval arithmetic.",
            },
        ],
    },
    {
        "id": P("stateful-sessionizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Stateful Sessionizer"),
        "summary": bilingual(
            "Tạo phiên liên tục bằng state và tiến độ event time.",
            "Build sessions continuously using recoverable event-time state.",
        ),
        "reading": bilingual(
            """## Bài toán
Trong ví dụ ngày 15/11/2026, `click_events` là luồng 2.000 sự kiện mỗi giây. Dashboard muốn thấy hoạt động mới trong vài giây nhưng số phiên chính thức chỉ được chốt theo event time. Gap là 20 phút; khoảng phiên được tạo từ một sự kiện kéo dài thêm 20 phút. u7 có e1 lúc 09:00, e3 lúc 09:32. Sự kiện e2 có event time 09:16 nhưng đến sau e3, khi watermark của operator vẫn ở 09:10. Hai khoảng ban đầu không giao nhau, nhưng e2 nối chúng lại thành một phiên. Nếu job chỉ giữ phiên gần nhất hoặc ghi từng phiên sớm dưới dạng append không sửa được, kết quả đếm hai phiên thay vì một.

## Cơ chế
Stateful Sessionizer lưu các phiên đang hình thành theo khóa. Khi e1 đến, state chứa khoảng [09:00,09:20). e3 tạo khoảng [09:32,09:52). Khi e2 đến, khoảng [09:16,09:36) giao với cả hai; job hợp nhất thành [09:00,09:52). Trong ví dụ này ba sự kiện thuộc một phiên và thời điểm tương tác cuối là 09:32. Khoảng phiên có thêm gap để quyết định khi nào không còn hoạt động nối tiếp. State cần giữ những khoảng chưa thể kết luận và đủ thông tin để hợp nhất chính xác. Với số đếm, có thể cộng các đóng góp không trùng nhau; với danh sách hành vi, cần giữ thứ tự và identity theo yêu cầu.

::fig stream-session-merge

```python
from pyspark.sql import functions as F
sessions = (click_events.withWatermark("event_time", "40 minutes")
    .groupBy("user_id", F.session_window("event_time", "20 minutes"))
    .count())
```

Ví dụ Spark 3.5.6 xây dựng streaming DataFrame; watermark delay 40 phút được chọn riêng, không phải mặc định. Khi dùng append cho kết quả phiên, ứng dụng không thể hứa thấy mọi phiên chính thức trong vài giây. Spark không hỗ trợ Update mode cho session window streaming. Nếu cần hiển thị phiên đang mở, thiết kế một kết quả provisional riêng, có revision và khả năng thay thế các phiên bị hợp nhất. Kịch bản chỉ đóng phiên theo tiến độ event time của operator, không dựa vào đồng hồ treo tường.

## Điều kiện
Cần phân biệt gap nghiệp vụ, watermark và chính sách chấp nhận dữ liệu muộn. Khi e2 đến, state của hai khoảng còn có thể được hợp nhất theo giả định đã nêu. Nếu watermark đã tiến xa đến mức state liên quan không còn, phải xử lý theo hợp đồng late data và có đường hiệu chỉnh từ raw data nếu muốn kết quả lịch sử đầy đủ. Flink 1.20 mặc định chưa bật checkpoint; có thể bật qua `enableCheckpointing(n)` và cấu hình storage bền vững. Checkpoint phục hồi state và tiến độ đầu vào tương thích, nhưng ghi tới hệ thống bên ngoài cần cơ chế phù hợp để không nhân bản kết quả khi replay. Một trường `session_id` dựa vào giờ bắt đầu có thể thay đổi khi sự kiện cũ hơn đến; kết quả provisional cần xóa hoặc thay thế identity cũ.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| e1 arrival | One open interval | One provisional session |
| e3 arrival | Two intervals | Two provisional sessions |
| e2 arrival | Intervals merge | One revised session |
| Watermark past end | Close under policy | One final session |

## Theo từng hệ thống
| Engine | Đặc điểm |
|---|---|
| Spark 3.5.6 | `session_window` theo khóa; streaming Update mode không hỗ trợ. |
| Flink 1.20 | Event-time session windows hợp nhất khoảng; allowed lateness mặc định 0, có thể đặt bằng `allowedLateness(...)` trong Java và cấu hình late side output. |

## Trade-off
State và checkpoint tăng chi phí khi số khóa lớn hoặc gap dài. Nếu báo cáo chỉ cần theo giờ, Incremental Sessionizer tránh việc duy trì dịch vụ streaming liên tục. Nếu cần phiên chính thức gần như tức thời, phải thương lượng lại nghĩa của final hoặc chính sách chấp nhận muộn, không thể giải quyết chỉ bằng cách tăng CPU.""",
            """## The problem
On November 15, 2026, suppose `click_events` delivers 2,000 events per second. The dashboard should reflect recent activity within seconds, but official session counts are based on event time. The inactivity gap is twenty minutes, with each event initially contributing an interval of that length. For user u7, e1 occurs at 09:00 and e3 at 09:32. Event e2 occurred at 09:16 but arrives after e3, while the operator watermark is 09:10. The two original intervals appear separate until e2 connects them. An implementation that retains only the latest session or appends early session results without corrections can report two sessions when there is only one.

## Mechanism
A Stateful Sessionizer retains developing sessions by key. Event e1 creates [09:00,09:20), and e3 creates [09:32,09:52). The delayed e2 contributes [09:16,09:36), overlapping both and merging them into [09:00,09:52). The merged session has three events, with the last actual interaction at 09:32. Its interval extends beyond that timestamp to represent the inactivity gap. State must retain the intervals still eligible for extension or merger, along with the information necessary to combine their contents correctly. Counts can merge disjoint contributions by addition; an ordered history needs enough event identity and ordering information to maintain the intended sequence.

::fig stream-session-merge

```python
from pyspark.sql import functions as F
sessions = (click_events.withWatermark("event_time", "40 minutes")
    .groupBy("user_id", F.session_window("event_time", "20 minutes"))
    .count())
```

This Spark 3.5.6 fragment defines a streaming aggregation, with an explicit forty-minute watermark delay. It does not configure or start a sink. Append-mode publication of completed sessions cannot promise that every official session will appear within seconds. Spark does not support streaming Update mode for session windows. If consumers need open sessions immediately, define a separate provisional representation with revisions and a way to replace sessions that later merge. The scenario ties closure to operator event-time progress, rather than assuming elapsed wall-clock time closes state.

## Preconditions
Distinguish the business gap from watermark progress and the late-arrival policy. The two original intervals remain eligible for merger when e2 arrives under the stated scenario. Once relevant state has been removed, a later bridging event requires treatment according to the late-data contract and may need a historical repair from raw input. Flink 1.20 disables checkpointing by default; enable it via `enableCheckpointing(n)` and choose durable storage. Checkpoint recovery can restore state and compatible source progress, but external publication needs its own replay-safe mechanism. A provisional session identifier based on its first event may change when earlier activity arrives; consumers need a way to retire obsolete identifiers rather than merely inserting the merged result.


A useful test drives the operator with the same three events but controls event-time progress explicitly. First deliver e1 and e3, then e2 while the relevant state remains open. Compare the merged result with a run where the three events arrive in event-time order. Next move the watermark beyond the retention policy before delivering e2, and verify the late-data path instead. The two tests deliberately separate an accepted out-of-order event from a correction beyond the online contract.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| e1 arrival | One open interval | One provisional session |
| e3 arrival | Two intervals | Two provisional sessions |
| e2 arrival | Intervals merge | One revised session |
| Watermark past end | Close under policy | One final session |

## Engine boundaries
| Engine | Relevant behavior |
|---|---|
| Spark 3.5.6 | Keyed `session_window`; streaming Update mode is unsupported. |
| Flink 1.20 | Event-time session windows merge; allowed lateness defaults to zero; Java exposes `allowedLateness(...)` and a late side output. |

## Trade-offs
Large key populations and long gaps increase state and checkpoint costs. Hourly freshness may justify an Incremental Sessionizer instead of maintaining a continuous service. If official sessions are required almost immediately, negotiate what final means and which delays are accepted. Adding compute alone cannot establish that no further qualifying event will arrive.""",
        ),
        "sources": [
            {
                "title": "Flink 1.20: Windows",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/operators/windows/",
                "note": "Event-time sessions, merge, allowed lateness and late side output.",
            },
            {
                "title": "Flink 1.20: Checkpointing",
                "url": "https://nightlies.apache.org/flink/flink-docs-release-1.20/docs/dev/datastream/fault-tolerance/checkpointing/",
                "note": "Checkpoint configuration and recovery scope.",
            },
            {
                "title": "Spark 3.5.6: Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html",
                "note": "Stream-static and stream-stream joins, watermark bounds and session windows.",
            },
        ],
    },
    {
        "id": P("bin-pack-orderer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Bin Pack Orderer"),
        "summary": bilingual(
            "Gom các khóa độc lập vào bulk theo từng lượt có xác nhận.",
            "Batch independent keys into acknowledgement-gated rounds.",
        ),
        "reading": bilingual(
            """## Bài toán
Ngày 15/11/2026, một job minh họa cần chuyển 60.000 sự kiện `shipment_updates` sang Kinesis Data Streams trong 10 phút. Mỗi `shipment_id` có các số thứ tự liên tiếp, chẳng hạn A1, A2, A3; B1, B2; C1. Consumer chỉ yêu cầu đúng thứ tự trong cùng shipment, không cần một thứ tự chung cho tất cả shipment. Nếu gửi A1 và A2 trong một `PutRecords` request, A1 có thể thất bại còn A2 thành công; retry riêng A1 sẽ làm thứ tự ghi thành A2 rồi A1. Chuyển sang gửi từng record tuần tự có thể tránh tình huống đó nhưng không đạt throughput yêu cầu trong giả định của bài toán.

## Cơ chế
Bin Pack Orderer tổ chức dữ liệu thành các lượt bulk mà mỗi lượt có tối đa một record chưa xác nhận của mỗi khóa. Lượt đầu chứa A1, B1, C1; lượt thứ hai chứa A2, B2; lượt thứ ba chứa A3. Job phải biết thứ tự xác định của từng khóa trước khi lập lượt. Sau khi gửi lượt đầu, nếu A1 và C1 được xác nhận thành công còn B1 thất bại rõ ràng, job chỉ gửi lại B1 và chờ kết quả. Lượt thứ hai chưa được gửi trước khi điều kiện xác nhận của lượt đầu được thỏa. Đây là cách dùng rào chắn toàn lượt đơn giản; thiết kế tối ưu hơn có thể cho A2 đi sớm khi A1 đã được xác nhận, miễn B2 không vượt qua B1.

::fig ordered-bins

Lý do cơ chế có ích là một lần chấp nhận từng phần không thể tự làm hai record của cùng khóa đảo vị trí bên trong lượt, vì chúng không xuất hiện cùng nhau. Lập luận này chỉ xét thứ tự của các lần ghi được xác nhận trong một lần chạy với một writer cho mỗi khóa. Không suy ra rằng API bulk bảo đảm FIFO: tài liệu Kinesis nói `PutRecords` không cam kết thứ tự và một lỗi record không chặn các record còn lại. Nếu yêu cầu là cam kết thứ tự ở mức dịch vụ, phải chọn API và hợp đồng đáp ứng yêu cầu đó; Kinesis hướng dẫn dùng `PutRecord` cùng shard và tham số `SequenceNumberForOrdering` cho cùng client và key khi cần sequence number tăng nghiêm ngặt.

## Điều kiện
Mọi record cùng khóa phải được đưa tới cùng bộ điều phối, hoặc có cơ chế độc quyền gửi. Sort nội bộ từng partition không đủ nếu A1 và A2 nằm ở hai partition khác nhau. Khi request timeout và chưa biết B1 đã được ghi hay chưa, không được coi đó là một lỗi chắc chắn chưa ghi. Retry có thể tạo bản sao; nếu không có cơ chế xác nhận hoặc chống lặp đủ mạnh, phải dừng khóa hoặc đối soát trước khi tiến tiếp. Consumer có thể bảo vệ trạng thái nghiệp vụ bằng `shipment_id` và sequence, nhưng điều đó không làm log vật lý hết bản sao hoặc đảo thứ tự. Lưu tiến độ sau mỗi lần xác nhận, đồng thời phân biệt tiến độ với giao dịch nguyên tử của đích.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:00 | Bulk contains A1 and A2 | Both pending |
| 09:01 | A1 fails, A2 succeeds | A2 |
| 09:02 | Retry A1 | A2, A1 |
| Redesign | One per key, acknowledgement gate | No known-failure overtaking |

## Trade-off
Lượt lớn tăng hiệu quả mạng nhưng khóa chậm có thể giữ cả lượt. Với nhiều khóa độc lập, có thể chuyển sang rào chắn từng khóa, đổi lấy bộ điều phối phức tạp hơn. Nếu có ít record, cần gửi ngay và không muốn buffer, FIFO Orderer phù hợp hơn. Nếu tuyệt đối không chấp nhận đảo thứ tự vật lý hoặc bản sao sau crash, cơ chế lập lượt không đủ; phải xét lại khả năng của sink và hợp đồng replay.""",
            """## The problem
On November 15, 2026, suppose a job has ten minutes to send 60,000 `shipment_updates` records to Kinesis Data Streams. Each `shipment_id` has a sequence: A1, A2, A3; B1, B2; C1. Consumers need ordering within a shipment but do not require a single order across all shipments. Placing A1 and A2 in one `PutRecords` call allows A1 to fail while A2 succeeds. Retrying only the failed record then produces A2 followed by A1 in the log. Sending every record sequentially could avoid that particular failure mode, but in this illustrative workload it does not satisfy the required throughput.

## Mechanism
A Bin Pack Orderer constructs bulk rounds that contain at most one outstanding record per ordering key. Round one contains A1, B1 and C1; round two contains A2 and B2; round three contains A3. The sender establishes the order within each key before constructing the rounds. If A1 and C1 receive successful acknowledgements while B1 receives an explicit failure, retry only B1 and await its outcome. Do not advance the next round until the required acknowledgements from the first are satisfied. This simple design uses a global round barrier. A more elaborate coordinator could let A2 proceed earlier after A1 is confirmed, provided B2 never overtakes its unresolved predecessor B1.

::fig ordered-bins

Because a round contains only one record for a given key, a partial acceptance cannot reverse two records of that key within the same round. This is an application-level argument about confirmed writes during one execution under exclusive ownership. It does not turn a bulk API into a service-level FIFO guarantee. Kinesis explicitly documents that `PutRecords` does not guarantee ordering and that one failed entry does not prevent other entries from succeeding. For strict service-level ordering, evaluate the documented single-record path: Kinesis describes `PutRecord` on the same shard and `SequenceNumberForOrdering` for strictly increasing sequence numbers from the same client and partition key. These are different delivery contracts, not interchangeable implementation details.

## Preconditions
All records for a key must reach the same coordinator or be protected by exclusive ownership. Sorting separate partitions cannot establish this invariant if A1 and A2 are split. An ambiguous request timeout must not be treated as a confirmed rejection: B1 may already have been accepted. A retry can create a duplicate. Without a reliable acknowledgement or reconciliation mechanism, stop that key rather than advancing its sequence. A downstream consumer can protect business state using shipment identifiers and sequence numbers, but that does not remove duplicates or out-of-order entries from the physical log. Persist confirmed progress and distinguish it from an atomic transaction at the destination.


Operationally, maintain a status for each outstanding record and its ordering key. A confirmed rejection, a successful acknowledgement and an unknown outcome must be represented differently. These statuses are enough to explain why B2 is still waiting even if other shipments are ready. They do not establish that an unknown record has been written exactly once.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:00 | Bulk contains A1 and A2 | Both pending |
| 09:01 | A1 fails, A2 succeeds | A2 |
| 09:02 | Retry A1 | A2, A1 |
| Redesign | One per key, acknowledgement gate | No known-failure overtaking |

## Trade-offs
Batching saves network calls but a slow key can hold the whole round. A per-key barrier improves independence at the cost of coordination. When there are few records and buffering is undesirable, a FIFO Orderer may be more appropriate. If the requirement is an uncompromising physical log order with no duplicates after crashes, bin construction alone is insufficient; evaluate destination capabilities and the replay contract.""",
        ),
        "sources": [
            {
                "title": "Amazon Kinesis Data Streams: PutRecords",
                "url": "https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecords.html",
                "note": "Partial success and lack of ordering guarantee for bulk API.",
            },
            {
                "title": "Amazon Kinesis Data Streams: PutRecord",
                "url": "https://docs.aws.amazon.com/kinesis/latest/APIReference/API_PutRecord.html",
                "note": "SequenceNumberForOrdering scope: same client and key.",
            },
            {
                "title": "Spark 3.5.6: sortWithinPartitions",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html",
                "note": "Ordering inside individual partitions, not global grouping.",
            },
        ],
    },
    {
        "id": P("fifo-orderer"),
        "kind": "pattern",
        "group": G,
        "title": vi("FIFO Orderer"),
        "summary": bilingual(
            "Gửi theo thứ tự đầu vào, chờ xác nhận trước khi tiến tiếp.",
            "Advance an input sequence only after acknowledgement.",
        ),
        "reading": bilingual(
            """## Bài toán
Trong kịch bản ngày 15/11/2026, job đọc `inventory_updates` và chuyển thay đổi của mỗi kho sang một topic Kafka đích. Có 120 record mỗi phút; với khóa w7, thứ tự tiếp nhận là A1, A2, A3. Consumer áp dụng các thay đổi theo thứ tự đầu vào của từng kho, không yêu cầu thứ tự toàn topic. Giả sử producer hiện tại tắt idempotence, cho phép nhiều request chưa xác nhận và có retry. Nếu request chứa A1 thất bại tạm thời trong khi request chứa A2 được ghi thành công, lần retry A1 có thể đưa nó ra sau A2. Job có thể gửi tuần tự vì throughput thấp và ngân sách thời gian giả định cho phép chờ phản hồi từng record.

## Cơ chế
FIFO Orderer tiến qua hàng đợi theo đúng thứ tự đã được xác định ở đầu vào. Bộ gửi chỉ lấy A2 sau khi nhận xác nhận thành công cho A1; nếu A1 thất bại, nó retry hoặc dừng khóa theo chính sách. Quy tắc tương tự áp dụng trước A3. Thứ tự ở đây là thứ tự tiếp nhận của một khóa, không phải sắp xếp theo event time. Nếu A2 có timestamp nhỏ hơn A1 nhưng đến sau, nó vẫn được gửi sau A1. Việc xác định nguồn thứ tự là bắt buộc trước khi thiết kế hàng đợi.

::fig fifo-ack-gate

KafkaProducer có API `send()` bất đồng bộ; trong Java có thể chờ kết quả của Future trả về trước khi gửi tiếp. Đặt `max.in.flight.requests.per.connection=1` là một cách hạn chế request đồng thời trên mỗi connection, nhưng ứng dụng vẫn cần xử lý lỗi cuối cùng trước khi tiến thứ tự. Với Kafka 3.9, `enable.idempotence` mặc định true nếu không có cấu hình xung đột; để dùng chế độ này cần `acks=all`, retry lớn hơn 0 và `max.in.flight.requests.per.connection` không quá 5. Với cấu hình hợp lệ, producer giữ thứ tự trong partition qua retry nội bộ. Không cần ép về một request nếu hợp đồng cho phép tận dụng cơ chế đó; ví dụ cố ý dùng một đường gửi tuần tự để minh họa nguyên tắc.

## Điều kiện
Một khóa phải được định tuyến tới cùng partition đích và có một nguồn thứ tự, không có hai writer gửi cùng khóa mà không phối hợp. Sau khi nhận ack A2, nếu tiến độ vẫn dừng ở A1 do crash, lần chạy mới có thể gửi lại A2. Idempotence của producer không tự loại mọi lần gửi lại ở cấp ứng dụng hoặc qua phiên producer mới. Nếu đích chứa bản sao, consumer cần event identity hoặc sequence để không áp dụng lại thay đổi. Chẳng hạn với state nghiệp vụ trong PostgreSQL, cập nhật tồn kho và sequence có thể nằm trong cùng transaction của cơ sở dữ liệu đó; nếu yêu cầu log không có bản sao thì phải dùng cơ chế giao dịch phù hợp với cả nguồn và đích. Ack chỉ chứng minh mức xác nhận theo cấu hình, không chứng minh downstream đã cập nhật trạng thái.

## Hỏng ra sao
| Time | State | Reader sees |
|---|---|---|
| 09:00 | A1 and A2 in flight | Pending |
| 09:01 | A2 succeeds | A2 |
| 09:02 | A1 retried | A2, A1 |
| 09:03 | Sequential send with ack | A1 before A2 in new run |
| Crash after ack | Progress not saved | A2 may replay |

## Trade-off
Chờ ack từng record tăng thời gian cho một khóa và có thể làm pipeline không đạt SLA khi tải lớn. Với nhiều khóa, các hàng đợi độc lập có thể chạy song song nếu không phá phạm vi thứ tự. Khi đích có bulk chấp nhận từng phần, Bin Pack Orderer là lựa chọn để tận dụng nhiều khóa trong một request. Khi Kafka idempotent producer đã thỏa yêu cầu thứ tự và độ bền, có thể tăng concurrency trong phạm vi được tài liệu hỗ trợ. Vẫn phải giải quyết riêng việc khôi phục và ghi lặp.""",
            """## The problem
On November 15, 2026, an illustrative job forwards `inventory_updates` into a destination Kafka topic. The input rate is 120 records per minute. For warehouse w7 the accepted input order is A1, A2, A3. The consumer applies changes in arrival order for each warehouse; it does not require a global order across the topic. Assume the existing producer explicitly disables idempotence, allows multiple outstanding requests and enables retries. If the request containing A1 fails temporarily while A2 succeeds, retrying A1 can put it after A2. The workload is small enough, under the scenario's latency budget, to wait for a response before sending the next record of the same key.

## Mechanism
A FIFO Orderer advances through the established input sequence. The sender waits for a successful acknowledgement of A1 before taking A2 from the queue. A failure causes a retry or a halt according to the defined policy, rather than permission to advance. The same rule applies before sending A3. The scope is arrival order within a key, not an event-time sort. If A2 carries an earlier event timestamp but was accepted after A1, it is still sent after A1. Choosing the authority for ordering is a prerequisite to building the queue.

::fig fifo-ack-gate

KafkaProducer exposes asynchronous `send()`; Java callers can wait on the returned Future before advancing. Setting `max.in.flight.requests.per.connection=1` restricts outstanding requests on a connection, but the application still needs to handle terminal failures. Kafka 3.9 enables idempotence by default when no conflicting settings are supplied. Idempotence requires `acks=all`, positive retries and at most five in-flight requests per connection. With compatible settings, producer retry ordering within a partition is preserved. A strictly sequential application is therefore not the only valid Kafka implementation. It illustrates the acknowledgement principle while the producer's documented configuration can provide a higher-throughput alternative.

## Preconditions
Route a key consistently to the same destination partition and define one ordering authority, rather than letting uncoordinated writers compete for it. If the sender receives an acknowledgement for A2 but crashes before saving progress, a new attempt may send A2 again. Producer idempotence does not automatically deduplicate arbitrary application-level resends or resends from a new producer session. If the log can contain duplicates, protect downstream application state with event identity or sequence checks. For example, in a PostgreSQL-backed consumer, inventory state and the sequence marker can be updated within one local database transaction; an exactly-once log contract requires a suitable transaction or equivalent coordination across source progress and destination publication. An acknowledgement establishes only the configured write guarantee, not that a downstream application has applied the change.


For a controlled failure test, pause the sender after the acknowledgement for A2 and before saving progress. Restore the sender and inspect both the log and the consumer state. The acceptance criterion should distinguish a repeated physical record from a repeated inventory change. Measuring only the number of records acknowledged would hide that distinction.

## Failure timeline
| Time | State | Reader sees |
|---|---|---|
| 09:00 | A1 and A2 in flight | Pending |
| 09:01 | A2 succeeds | A2 |
| 09:02 | A1 retried | A2, A1 |
| 09:03 | Sequential send with ack | A1 before A2 in new run |
| Crash after ack | Progress not saved | A2 may replay |

## Trade-offs
Waiting for each acknowledgement reduces concurrency and can violate throughput targets under heavier load. Independent keys can progress concurrently if the ordering scope permits it. For destinations with partial bulk acceptance, a Bin Pack Orderer can exploit independent keys within a request. Where Kafka's idempotent producer already satisfies the ordering contract, use its supported concurrency instead of unnecessary serialization. Recovery and duplicate handling remain separate design responsibilities.""",
        ),
        "sources": [
            {
                "title": "Kafka 3.9: Producer Configs",
                "url": "https://kafka.apache.org/39/configuration/producer-configs/",
                "note": "Producer idempotence, acknowledgements, retries and in-flight ordering.",
            },
            {
                "title": "Kafka 3.9: KafkaProducer",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html",
                "note": "Asynchronous send, Future acknowledgement and producer-session idempotence.",
            },
            {
                "title": "PostgreSQL 16: Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Example of all-or-nothing local sink updates, not a cross-system guarantee.",
            },
        ],
    },
]


QUESTIONS = [
    {
        "id": "sys-dv-sj-version",
        "title": vi("Phân loại đơn đến muộn"),
        "kind": "single",
        "node": P("static-joiner"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn phiên bản theo thời điểm nghiệp vụ."),
        "tags": ["pattern:static-joiner", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, job xử lý 1.200 đơn từ `orders` và đọc lịch sử nhóm sản phẩm trong `product_versions`. Sản phẩm p7 đổi từ Basic sang Plus lúc 10:00; đơn o17 đặt lúc 09:00 nhưng đến kho lúc 11:00. Báo cáo phải phản ánh nhóm sản phẩm tại lúc đặt, giữ đủ đơn và không nhân dòng. Các khoảng hiệu lực đã được xác nhận không chồng nhau; nhóm chưa cần thay đổi hệ thống lưu trữ. Bạn sẽ chọn quy tắc join nào cho cả đơn đến đúng giờ và đơn đến muộn?"
        ),
        "hints": [
            vi("Báo cáo mô tả nhóm tại thời điểm nào?"),
            vi("Một khóa sản phẩm có thể có bao nhiêu dòng lịch sử?"),
        ],
        "options": [
            opt(
                "Chọn phiên bản hiệu lực lúc đặt, left join theo mã và khoảng thời gian để giữ đơn chưa khớp.",
                "Đúng thời điểm nghiệp vụ và giữ cả đơn chưa có tham chiếu.",
            ),
            opt(
                "Chọn phiên bản hiệu lực lúc nhận, left join theo mã và khoảng thời gian để giữ đơn chưa khớp.",
                "Cùng thiết kế nhưng lấy sai thời điểm đối với o17.",
            ),
            opt(
                "Chọn phiên bản mới nhất trước lúc chạy, left join theo mã và lưu phiên bản dataset để replay.",
                "Có thể replay nhưng phân loại sai đơn lịch sử.",
            ),
            opt(
                "Chọn phiên bản hiệu lực lúc đặt, inner join theo mã và khoảng thời gian để xuất đơn khớp.",
                "Đúng thời điểm nhưng làm mất các đơn chưa có tham chiếu.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tại 09:00, p7 thuộc Basic nên o17 phải được gắn Basic dù kho nhận sau 10:00. Điều kiện theo khoảng hiệu lực đưa đơn tới đúng một dòng tham chiếu khi các khoảng không chồng nhau. Left join giữ đơn không có phiên bản hợp lệ để nhóm kiểm tra. Nếu dùng thời gian tiếp nhận, kết quả phụ thuộc độ trễ ingestion chứ không còn phản ánh thời điểm đặt đơn."
        ),
        "tradeoff": vi("Lưu lịch sử làm tăng dung lượng và cần kiểm tra các khoảng hiệu lực."),
        "changes_when": vi(
            "Nếu KPI phân loại mọi đơn theo nhóm hiện tại, quy tắc lấy phiên bản mới nhất phù hợp hơn."
        ),
        "follow_up": vi("Bạn xử lý khoảng hiệu lực bị thiếu thế nào?"),
        "pitfalls": [
            vi("Dùng received_at để chọn lịch sử nghiệp vụ."),
            vi("Nhầm inner join với giữ đầy đủ đơn."),
        ],
    },
    {
        "id": "sys-dv-sj-overlap",
        "title": vi("Số dòng vượt số đơn"),
        "kind": "single",
        "node": P("static-joiner"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Phát hiện lỗi cardinality do khoảng hiệu lực chồng nhau."),
        "tags": ["pattern:static-joiner", "tool:postgresql", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, job xử lý 1.200 đơn từ `orders` và đọc lịch sử nhóm sản phẩm trong `product_versions`. Sản phẩm p7 đổi từ Basic sang Plus lúc 10:00; đơn o17 đặt lúc 09:00 nhưng đến kho lúc 11:00. Lần chạy 11:05 tạo 1.240 dòng. Nhóm thấy 40 đơn p7 đều có hai dòng kết quả, mặc dù đã dùng điều kiện hiệu lực theo order_time. SLA còn 15 phút, chưa được thay đổi đơn gốc; quy định không cho tự chọn một phiên bản khi dữ liệu tham chiếu mâu thuẫn. Bạn xử lý thế nào?"
        ),
        "hints": [
            vi("Số đơn có thay đổi không?"),
            vi("Có bao nhiêu phiên bản cùng khớp một đơn?"),
            vi("Ai có quyền quyết định phiên bản khi lịch sử mâu thuẫn?"),
        ],
        "options": [
            opt(
                "Dùng row_number theo valid_from giảm dần, chọn một dòng cho mỗi đơn, giữ log các match thừa để xử lý sau.",
                "Không được tự giải quyết xung đột theo phiên bản mới hơn.",
            ),
            opt(
                "Dùng DISTINCT theo order_id và category, giữ bản ghi của cả hai nhóm nếu thuộc tính khác nhau.",
                "Không khắc phục cardinality khi category khác nhau.",
            ),
            opt(
                "Chia kết quả thành đơn khớp và không khớp, công bố mọi dòng khớp với revision mới rồi đối soát.",
                "Vẫn công bố hai dòng cho 40 đơn.",
            ),
            opt(
                "Giữ phần lỗi, kiểm tra match theo order_id, sửa khoảng hiệu lực rồi công bố lại phạm vi lỗi.",
                "Đúng: phát hiện lỗi tham chiếu và không tự đặt quy tắc chọn.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Có 40 đơn bị nhân thêm một dòng, nên tổng 1.240 phản ánh số match chứ không phải số đơn. Khi điều kiện thời gian đã được áp dụng mà vẫn có hai match, cần điều tra các khoảng hiệu lực của p7. Việc chọn bản mới hơn có thể đúng theo một chính sách khác nhưng trái quy định đề bài. Sửa dữ liệu tham chiếu và tính lại phạm vi lỗi mới bảo vệ được ý nghĩa báo cáo."
        ),
        "tradeoff": vi("Tạm giữ công bố phần lỗi có thể làm chậm SLA nhưng tránh số liệu sai."),
        "changes_when": vi(
            "Nếu nghiệp vụ có quy tắc ưu tiên phiên bản rõ ràng, có thể thực hiện lựa chọn xác định."
        ),
        "follow_up": vi(
            "Bạn kiểm tra cả match thiếu và match thừa trong cùng một báo cáo thế nào?"
        ),
        "pitfalls": [
            vi("Dùng DISTINCT để che lỗi cardinality."),
            vi("Tự chọn valid_from mới nhất khi chưa có quy tắc."),
        ],
    },
    {
        "id": "sys-dv-sj-replay",
        "title": vi("Tái tạo báo cáo đã công bố"),
        "kind": "single",
        "node": P("static-joiner"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế replay với phiên bản tham chiếu cố định."),
        "tags": ["pattern:static-joiner", "tool:spark", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, job xử lý 1.200 đơn từ `orders` và đọc lịch sử nhóm sản phẩm trong `product_versions`. Sản phẩm p7 đổi từ Basic sang Plus lúc 10:00; đơn o17 đặt lúc 09:00 nhưng đến kho lúc 11:00. Sau khi công bố báo cáo, quản trị viên sửa lịch sử category p7. Đội kiểm toán yêu cầu tái tạo đúng báo cáo ngày 15/11 và đồng thời cho phép xuất bản hiệu chỉnh khi chủ dữ liệu phê duyệt. Raw orders còn đủ, Spark có thể đọc phiên bản tham chiếu đã lưu. Thiết kế lần chạy lại thế nào?"
        ),
        "hints": [
            vi("Tái tạo và hiệu chỉnh là cùng một yêu cầu không?"),
            vi("Chỉ lưu điều kiện join đã đủ chưa?"),
            vi("Reader cần phân biệt revision nào?"),
        ],
        "options": [
            opt(
                "Luôn đọc tham chiếu mới nhất, lưu order_time và revision báo cáo; khi kiểm toán thì ghi chú lịch sử đã sửa.",
                "Không tái tạo được dữ liệu cũ khi tham chiếu thay đổi.",
            ),
            opt(
                "Lưu bảng tham chiếu theo ngày, luôn dùng phiên bản cuối ngày cho cả replay kiểm toán và correction có revision riêng.",
                "Phiên bản cuối ngày có thể khác phiên bản lần công bố.",
            ),
            opt(
                "Lưu ID phiên bản tham chiếu mỗi lần chạy; replay dùng bản đó, correction dùng bản mới và revision riêng.",
                "Đáp ứng cả hai yêu cầu với cùng raw orders.",
            ),
            opt(
                "Lưu phiên bản tham chiếu ban đầu, sử dụng nó cho mọi replay và correction; giữ một revision báo cáo.",
                "Tái tạo được nhưng không tiếp nhận hiệu chỉnh được phê duyệt.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Điều kiện theo thời điểm đặt đơn chỉ chọn đúng dòng trong một tập tham chiếu nhất định. Nếu chính tập đó thay đổi, chạy lại câu SQL cũ vẫn có thể đổi kết quả. Lưu phiên bản đầu vào cho phép tái tạo báo cáo đã phát hành. Correction là một quyết định nghiệp vụ khác, nên dùng phiên bản tham chiếu được phê duyệt và tạo revision riêng để người đọc phân biệt hai kết quả."
        ),
        "tradeoff": vi("Cần giữ phiên bản nguồn đủ lâu và quản lý revision đầu ra."),
        "changes_when": vi(
            "Nếu chỉ cần KPI hiện tại, có thể bỏ yêu cầu tái tạo lịch sử chính xác."
        ),
        "follow_up": vi("Bạn ghi metadata nào để một người khác tái tạo kết quả?"),
        "spoken": vi(
            "Tôi sẽ lưu phiên bản tham chiếu mà lần công bố đã đọc. Phép join vẫn dùng thời điểm đặt đơn. Khi kiểm toán yêu cầu tái tạo, tôi đọc đúng phiên bản cũ. Nếu lịch sử được sửa có phê duyệt, tôi xuất revision mới thay vì ghi đè ý nghĩa của bản đã công bố."
        ),
        "pitfalls": [vi("Chỉ lưu câu SQL mà không lưu phiên bản tham chiếu.")],
    },
    {
        "id": "sys-dv-dj-delay",
        "title": vi("Ghép thanh toán đến sau"),
        "kind": "single",
        "node": P("dynamic-joiner"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Nhận ra hai phía đến độc lập và trạng thái chờ."),
        "tags": ["pattern:dynamic-joiner", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, `order_events` và `payment_events` đến độc lập. Đơn o17 có event time 09:00, thanh toán p17 có event time 09:06 và đến lúc 09:14. Nghiệp vụ chỉ ghép cùng mã đơn và trong vòng mười phút kể từ lúc đặt. Dashboard chỉ cần các cặp đã khớp, không cần công bố đơn chưa trả tiền. State cho khoảng chờ hữu hạn nằm trong ngân sách, và lúc p17 đến operator vẫn giữ o17. Nhóm không thể trì hoãn tất cả dữ liệu tới cuối ngày. Cơ chế nào tạo kết quả đúng?"
        ),
        "hints": [
            vi("Thời điểm xảy ra khác thời điểm nhận thế nào?"),
            vi("Trước 09:14 hệ thống đã biết thanh toán chưa?"),
        ],
        "options": [
            opt(
                "Ghép các bản ghi trong cùng lần xử lý, kiểm tra mã đơn và event time rồi xuất cặp phù hợp.",
                "Không ghép được hai bản ghi ở các lần xử lý khác nhau.",
            ),
            opt(
                "Giữ đơn đến 09:10 theo giờ máy, sau đó bỏ state; khi có payment thì kiểm tra khoảng event time.",
                "Dữ liệu p17 đến lúc 09:14 dù thuộc khoảng hợp lệ.",
            ),
            opt(
                "Chờ đầy đủ lô cuối ngày, ghép theo mã và event time rồi công bố toàn bộ kết quả.",
                "Không đáp ứng yêu cầu xử lý liên tục.",
            ),
            opt(
                "Giữ hai phía theo khóa và giới hạn event time, phát cặp khi p17 tới trong lúc state còn tồn tại.",
                "Đúng điều kiện và không cần đợi cuối ngày.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "p17 có event time 09:06 nên nằm trong khoảng nghiệp vụ từ 09:00 đến 09:10. Nhưng lúc chạy đầu tiên nó chưa đến, vì thế phép join chỉ nhìn dữ liệu hiện có sẽ bỏ lỡ. State giữ o17 qua các lần xử lý cho đến khi p17 xuất hiện. Giới hạn thời gian nghiệp vụ không phải đồng hồ đếm ngược để loại state sau đúng mười phút kể từ lúc nhận."
        ),
        "tradeoff": vi("Giữ state tăng mức sử dụng bộ nhớ và lưu trữ."),
        "changes_when": vi("Nếu hai phía chỉ đến dưới dạng lô hoàn chỉnh, batch join có thể đủ."),
        "follow_up": vi("Nếu payment đến trước order, bạn giữ thông tin ở đâu?"),
        "pitfalls": [vi("Tính thời hạn giữ state theo đồng hồ máy.")],
    },
    {
        "id": "sys-dv-dj-bound",
        "title": vi("Giới hạn trạng thái phép ghép"),
        "kind": "single",
        "node": P("dynamic-joiner"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phân biệt join horizon với watermark."),
        "tags": ["pattern:dynamic-joiner", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, `order_events` và `payment_events` đến độc lập. Đơn o17 có event time 09:00, thanh toán p17 có event time 09:06 và đến lúc 09:14. Nghiệp vụ chỉ ghép cùng mã đơn và trong vòng mười phút kể từ lúc đặt. Job Spark 3.5.6 dùng inner join; state tăng qua nhiều ngày vì chỉ ghép theo order_id. Chủ nghiệp vụ vẫn yêu cầu khoảng mười phút và chấp nhận chính sách watermark delay 20 phút. Raw data được giữ để sửa dữ liệu quá muộn. Thay đổi nào xử lý nguyên nhân mà vẫn giữ hợp đồng?"
        ),
        "hints": [
            vi("Khóa ghép có tự cho biết khi nào state hết hữu ích không?"),
            vi("Mười phút thuộc điều kiện nào?"),
            vi("Watermark và giới hạn thời gian cần kết hợp ra sao?"),
        ],
        "options": [
            opt(
                "Thêm điều kiện payment_time trong khoảng mười phút, đặt watermark 20 phút hai phía và theo dõi state.",
                "Đúng: kết hợp phạm vi match và tiến độ thời gian.",
            ),
            opt(
                "Đặt watermark 20 phút trên hai phía và giữ join chỉ theo order_id, vì watermark đã biểu diễn tuổi của cặp.",
                "Thiếu giới hạn thời gian cho các match theo hợp đồng.",
            ),
            opt(
                "Thêm điều kiện payment_time trong khoảng mười phút nhưng bỏ watermark để mọi bản ghi muộn được xử lý.",
                "Không có chính sách tiến độ cho việc dọn state.",
            ),
            opt(
                "Đặt watermark mười phút và dùng khoảng join 20 phút để giữ ngân sách state gần với yêu cầu.",
                "Đổi cả nghĩa nghiệp vụ lẫn chính sách lateness.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Chỉ ghép theo mã đơn khiến sự kiện rất cũ vẫn có thể tìm được một đối tác mới. Điều kiện khoảng mười phút loại các cặp không hợp lệ theo nghiệp vụ. Watermark cung cấp thông tin tiến độ để engine có cơ sở thu hồi state với ràng buộc thời gian. Hai điều kiện phối hợp, không thay thế nhau; raw data vẫn cần thiết cho trường hợp phải sửa kết quả ngoài giới hạn trực tuyến."
        ),
        "tradeoff": vi("Giới hạn state làm phát sinh đường xử lý và đối soát dữ liệu muộn."),
        "changes_when": vi(
            "Nếu phải ghép theo mã đơn không giới hạn thời gian, cần thiết kế kho tra cứu hoặc tính lại lịch sử."
        ),
        "follow_up": vi("Bạn theo dõi metric nào để xác định state đang tăng bất thường?"),
        "pitfalls": [vi("Chỉ thêm watermark mà không giới hạn match.")],
    },
    {
        "id": "sys-dv-dj-cardinality",
        "title": vi("Trạng thái một dòng mỗi đơn"),
        "kind": "single",
        "node": P("dynamic-joiner"),
        "level": S,
        "skill": "modeling",
        "minutes": 8,
        "objective": vi("Tách grain của cặp match và trạng thái đơn."),
        "tags": ["pattern:dynamic-joiner", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, `order_events` và `payment_events` đến độc lập. Đơn o17 có event time 09:00, thanh toán p17 có event time 09:06 và đến lúc 09:14. Nghiệp vụ chỉ ghép cùng mã đơn và trong vòng mười phút kể từ lúc đặt. Nhóm xác nhận một đơn có thể có nhiều payment attempt với ID riêng. Dashboard cần một dòng mỗi đơn, chỉ tính thanh toán thành công, sửa được trạng thái khi replay và công bố pending trong vài giây. Không thể coi đơn thiếu payment là thất bại ngay. Thiết kế nào phù hợp?"
        ),
        "hints": [
            vi("Một dòng match có nhất thiết là một dòng order không?"),
            vi("Pending có phải kết luận cuối không?"),
            vi("Replay sẽ tác động lên identity nào?"),
        ],
        "options": [
            opt(
                "Tạo bảng theo order_id, đối soát attempt theo ID và thời gian; công bố pending có revision rồi sửa.",
                "Giữ đúng đơn vị đầu ra và xử lý nhiều attempt.",
            ),
            opt(
                "Tạo bảng trạng thái theo order_id, đối soát attempt theo ID và khoảng thời gian nhưng chốt unpaid khi order xuất hiện.",
                "Chốt quá sớm trong lúc payment còn có thể đến.",
            ),
            opt(
                "Tạo bảng trạng thái theo payment_id, loại lặp theo attempt và công bố pending theo revision cho từng attempt.",
                "Không đáp ứng một dòng mỗi đơn.",
            ),
            opt(
                "Tạo bảng theo order_id, giữ attempt đầu tiên trong khoảng và sửa theo revision nếu attempt đó được replay.",
                "Có thể bỏ attempt thành công đến sau một attempt thất bại.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phép ghép xác định các payment attempt thuộc một đơn nhưng không tự tổng hợp chúng thành trạng thái đơn. Cần theo dõi identity của attempt để retry không tạo thêm đóng góp, rồi áp dụng quy tắc thành công ở mức order_id. Khi dữ liệu phía thanh toán chưa đầy đủ, pending là trạng thái tạm thời. Bản cập nhật có revision giúp người đọc tiếp nhận thay đổi mà không nhân thêm dòng đơn."
        ),
        "tradeoff": vi("Thiết kế cần state theo attempt và quy tắc thay thế trạng thái theo đơn."),
        "changes_when": vi(
            "Nếu chỉ cần audit từng cặp, có thể lưu bảng match riêng không tổng hợp."
        ),
        "follow_up": vi("Bạn công bố trạng thái thế nào khi hai attempt đều thành công?"),
        "spoken": vi(
            "Tôi tách kết quả ghép từng attempt khỏi trạng thái của đơn. Mỗi attempt có ID để replay không làm tăng số lần thanh toán. Trạng thái theo order_id chỉ công bố pending khi chưa đủ dữ liệu. Sau đó tôi cập nhật bằng revision khi có kết quả phù hợp."
        ),
        "pitfalls": [
            vi("Nhầm một dòng mỗi cặp với một dòng mỗi đơn."),
            vi("Chốt unpaid khi payment chưa đến."),
        ],
    },
    {
        "id": "sys-dv-wr-contract",
        "title": vi("Giữ trạng thái do nguồn phát"),
        "kind": "single",
        "node": P("wrapper"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Phân biệt trường nghiệp vụ và ngữ cảnh tiếp nhận."),
        "tags": ["pattern:wrapper", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, ba ứng dụng gửi 100.000 bản ghi vào `raw_events`. Sự kiện e17 từ checkout có payload chứa `event_id=e17` và `status=paid`. Pipeline cần bổ sung `source=checkout`, `received_at=09:01` và `schema_version=2` để vận hành. Ứng dụng nguồn cũng có thể dùng tên status cho mục đích riêng. Các reader mới chấp nhận thay đổi cấu trúc JSON, nhưng phải đọc lại giá trị paid chính xác về mặt logic và phân biệt với trạng thái accepted của ingestion. Bạn chọn cách biểu diễn nào? Nguồn không cam kết danh sách tên trường cố định."
        ),
        "hints": [
            vi("Trường status thuộc về thành phần nào?"),
            vi("Reader mới có thể đọc cấu trúc lồng không?"),
        ],
        "options": [
            opt(
                "Gộp trường vào JSON phẳng, giữ status nguồn và bổ sung ingestion_status cùng các trường context đã thống nhất với nhóm vận hành.",
                "Có thể va chạm với trường nguồn ở các schema khác; chưa tách namespace.",
            ),
            opt(
                "Dùng envelope chứa context và các trường nghiệp vụ được chọn, bỏ thuộc tính nguồn chưa được nhận diện.",
                "Không giữ đầy đủ nội dung gốc.",
            ),
            opt(
                "Tạo envelope với context và payload, đổi payload.status thành accepted và lưu paid trong context để đối soát.",
                "Đảo quyền sở hữu trường và thay đổi payload nghiệp vụ.",
            ),
            opt(
                "Tạo envelope với context do pipeline sở hữu, giữ payload nguồn riêng và đưa trạng thái tiếp nhận vào context.",
                "Tách trách nhiệm và giữ nguyên ý nghĩa nguồn.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "`status=paid` mô tả nghiệp vụ của checkout, còn accepted mô tả công việc tiếp nhận. Khi cả hai dùng chung cấu trúc không có namespace, trường bổ sung có thể xung đột với schema từ ứng dụng khác. Envelope cho phép giữ payload gốc làm một giá trị riêng và để pipeline sở hữu phần context. Reader mới có thể truy cập từng phần bằng đường dẫn rõ ràng mà không phải suy đoán nguồn của thuộc tính."
        ),
        "tradeoff": vi("Envelope làm thay đổi cấu trúc đọc và tăng dung lượng mỗi record."),
        "changes_when": vi("Nếu không thể đổi payload của reader cũ, cần xét kênh metadata riêng."),
        "follow_up": vi("Bạn quy định quyền ghi các trường trong envelope thế nào?"),
        "pitfalls": [vi("Trộn field nguồn và field pipeline trong cùng namespace.")],
    },
    {
        "id": "sys-dv-wr-bytes",
        "title": vi("Bằng chứng đầu vào đã ký"),
        "kind": "single",
        "node": P("wrapper"),
        "level": M,
        "skill": "governance",
        "minutes": 5,
        "objective": vi("Phân biệt giữ JSON logic với bảo toàn byte."),
        "tags": ["pattern:wrapper", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, ba ứng dụng gửi 100.000 bản ghi vào `raw_events`. Sự kiện e17 từ checkout có payload chứa `event_id=e17` và `status=paid`. Pipeline cần bổ sung `source=checkout`, `received_at=09:01` và `schema_version=2` để vận hành. Kiểm toán bổ sung yêu cầu đối chiếu chữ ký trên từng byte JSON ban đầu. Bảng hiện tại lưu payload dạng JSONB và job dựng envelope từ giá trị đó. Có thể thay ingestion để giữ dữ liệu gốc cho các sự kiện sau; không được hứa tái tạo chữ ký của dữ liệu cũ khi byte nguồn không còn. Chọn hướng sửa."
        ),
        "hints": [
            vi("Chữ ký tính trên cấu trúc logic hay chuỗi byte?"),
            vi("JSONB đã trải qua bước phân tích chưa?"),
            vi("Cần lưu bằng chứng từ thời điểm nào?"),
        ],
        "options": [
            opt(
                "Giữ byte gốc hoặc tham chiếu bất biến, dựng envelope logic riêng và báo giới hạn đối với dữ liệu cũ.",
                "Đúng: có cả bằng chứng và dữ liệu truy vấn.",
            ),
            opt(
                "Lưu envelope JSONB cùng checksum của JSON đã chuẩn hóa theo cùng một quy trình, sau đó kiểm tra chữ ký nguồn trên checksum này.",
                "Checksum mới không đại diện chắc chắn cho byte được ký.",
            ),
            opt(
                "Lưu payload JSONB và byte đã serialize lại bằng parser hiện tại, giữ nguyên revision parser cho mọi lần replay.",
                "Không khôi phục được định dạng byte bị mất trước đó.",
            ),
            opt(
                "Chuyển payload thành text từ JSONB trước khi dựng envelope, lưu text và chữ ký do nguồn cung cấp.",
                "Text tạo sau bước parse không nhất thiết là text nguồn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Chữ ký trên byte không chỉ phụ thuộc ý nghĩa của các trường. JSONB có thể không bảo toàn biểu diễn văn bản ban đầu, chẳng hạn khoảng trắng và thứ tự trường. Bọc giá trị đã phân tích chỉ giữ cấu trúc logic. Vì vậy phải lưu byte gốc trước bước parse hoặc lưu tham chiếu bất biến tới dữ liệu ấy. Với bản ghi cũ không còn byte, cần nói rõ giới hạn kiểm chứng."
        ),
        "tradeoff": vi("Lưu đồng thời byte gốc và dữ liệu đã phân tích làm tăng dung lượng."),
        "changes_when": vi(
            "Nếu chữ ký được quy định trên dạng chuẩn hóa cụ thể, có thể dùng đúng quy trình chuẩn hóa đó."
        ),
        "follow_up": vi("Bạn lưu checksum và tham chiếu raw ở đâu để có thể đối soát?"),
        "pitfalls": [vi("Tính lại chữ ký từ JSONB đã parse.")],
    },
    {
        "id": "sys-dv-wr-replay",
        "title": vi("Tiến hóa hợp đồng tiếp nhận"),
        "kind": "single",
        "node": P("wrapper"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế version và receipt time khi replay."),
        "tags": ["pattern:wrapper", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, ba ứng dụng gửi 100.000 bản ghi vào `raw_events`. Sự kiện e17 từ checkout có payload chứa `event_id=e17` và `status=paid`. Pipeline cần bổ sung `source=checkout`, `received_at=09:01` và `schema_version=2` để vận hành. Job retry e17 ngày hôm sau; payload vẫn là schema 2, nhưng phiên bản envelope mới thêm thuộc tính `attempt_id`. Nhóm cần tái tạo ngữ cảnh tiếp nhận lần đầu, đồng thời theo dõi lần xử lý mới. Client phải đọc được cả envelope cũ và mới trong thời gian chuyển đổi. Thiết kế nào thỏa cả ba yêu cầu?"
        ),
        "hints": [
            vi("Received_at mô tả sự kiện hay lần tiếp nhận đầu tiên?"),
            vi("Hai phần schema có thay đổi cùng nhau không?"),
            vi("Thông tin lần retry có thể nằm ở đâu?"),
        ],
        "options": [
            opt(
                "Giữ received_at đầu tiên, bổ sung attempt_id mới khi retry và dùng một schema_version chung cho envelope lẫn payload để hỗ trợ đọc cũ.",
                "Không phân biệt hai vòng đời schema độc lập.",
            ),
            opt(
                "Ghi received_at theo lần retry, giữ schema payload và envelope riêng, thêm attempt_id để đối soát.",
                "Làm mất giá trị tiếp nhận lần đầu đã cam kết.",
            ),
            opt(
                "Giữ received_at và schema payload cũ; version envelope riêng, lưu attempt mới và hỗ trợ cả hai bản envelope.",
                "Đáp ứng lịch sử, phiên bản và theo dõi retry.",
            ),
            opt(
                "Giữ received_at và version riêng, ghi đè envelope cũ bằng schema mới rồi yêu cầu mọi client chuyển ngay.",
                "Không có giai đoạn tương thích cho client cũ.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Một sự kiện có thể được tiếp nhận lần đầu ở 09:01 nhưng được xử lý lại nhiều lần. Nếu ghi đè received_at, báo cáo độ trễ ban đầu sẽ đổi dù nội dung nghiệp vụ không đổi. Version của envelope và payload mô tả hai hợp đồng khác nhau; không nên ép chúng cùng tăng. Lưu attempt riêng và hỗ trợ nhiều phiên bản envelope trong thời gian chuyển đổi giữ được cả lịch sử lẫn khả năng vận hành."
        ),
        "tradeoff": vi("Cần duy trì bộ đọc tương thích và metadata cho mỗi lần xử lý."),
        "changes_when": vi(
            "Nếu dữ liệu chỉ có một reader nâng cấp đồng thời, có thể rút ngắn giai đoạn tương thích."
        ),
        "follow_up": vi("Bạn kiểm thử replay qua hai phiên bản envelope như thế nào?"),
        "spoken": vi(
            "Tôi giữ thời điểm nhận lần đầu của e17. Mỗi lần xử lý lại có attempt_id riêng. Version của envelope không phụ thuộc version của payload. Tôi duy trì bộ đọc hai phiên bản cho đến khi client cũ được nâng cấp."
        ),
        "pitfalls": [vi("Ghi đè thời gian tiếp nhận lần đầu bằng thời gian retry.")],
    },
    {
        "id": "sys-dv-md-legacy",
        "title": vi("Bổ sung ngữ cảnh không đổi value"),
        "kind": "single",
        "node": P("metadata-decorator"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Chọn nơi chứa metadata theo hợp đồng tương thích."),
        "tags": ["pattern:metadata-decorator", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, topic Kafka `payments` nhận 100.000 bản ghi, có sáu consumer đang hoạt động. Hai consumer kiểm tra chính xác byte của value. Với e17, nhóm vận hành muốn thêm `source=checkout` và `schema_version=2`, nhưng không thể đổi payload trong hai tuần. Hai consumer cũ không được nâng cấp; audit reader mới đọc trực tiếp Kafka record và có thể truy cập headers. Key hiện dùng cho phân phối và cũng phải giữ nguyên. Đội chỉ cần thêm ngữ cảnh ở phạm vi topic này trước khi mở rộng archive. Cách nào đáp ứng yêu cầu? Context phải đọc được ngay từ cùng Kafka record, không qua phép ghép phụ."
        ),
        "hints": [
            vi("Consumer cũ kiểm tra phần nào của record?"),
            vi("Audit reader mới đọc được thành phần nào ngoài value?"),
        ],
        "options": [
            opt(
                "Tạo envelope JSON có source và schema_version, giữ payload cũ bên trong và giữ key gốc để không đổi partition.",
                "Value đã thay đổi byte nên client cũ lỗi.",
            ),
            opt(
                "Giữ value nguyên byte, dùng key ghép source và event_id để reader phân tích source và tra schema_version.",
                "Đổi key vi phạm hợp đồng phân phối.",
            ),
            opt(
                "Giữ nguyên key và value, thêm source cùng schema_version qua headers để reader mới đọc riêng.",
                "Đúng: cả key và value được bảo toàn.",
            ),
            opt(
                "Giữ key và value ở topic cũ, đưa context vào topic audit độc lập để đối chiếu theo ID khi cần.",
                "Có thể thiết kế được nhưng không cho reader lấy context trực tiếp cùng record như yêu cầu.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Hợp đồng cũ kiểm tra byte của value và sử dụng key để phân phối dữ liệu. Đặt thông tin bổ sung vào một trong hai phần đó sẽ thay đổi điều client đang dựa vào. Headers là phần riêng của Kafka record mà reader audit có thể đọc. Vì phạm vi đề chỉ là topic hiện tại, không cần thay đổi payload hoặc tạo thêm phép ghép giữa hai topic để lấy thông tin."
        ),
        "tradeoff": vi("Headers phải được bảo toàn nếu sau này thêm adapter hoặc sink."),
        "changes_when": vi(
            "Nếu consumer mới không đọc được metadata, có thể cần envelope hoặc một bảng audit có liên kết."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra key và value không đổi sau triển khai bằng cách nào?"),
        "pitfalls": [vi("Đổi key để chứa thông tin vận hành.")],
    },
    {
        "id": "sys-dv-md-archive",
        "title": vi("Metadata bị mất ở archive"),
        "kind": "single",
        "node": P("metadata-decorator"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Tìm điểm mất metadata và sửa đúng tầng."),
        "tags": ["pattern:metadata-decorator", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, topic Kafka `payments` nhận 100.000 bản ghi, có sáu consumer đang hoạt động. Hai consumer kiểm tra chính xác byte của value. Với e17, nhóm vận hành muốn thêm `source=checkout` và `schema_version=2`, nhưng không thể đổi payload trong hai tuần. Adapter xuất `payments_archive` thành file JSON chỉ chứa value. Audit cần source và schema_version của từng e17 ở archive, còn hai consumer cũ vẫn đọc topic cũ. Raw Kafka record có headers và còn trong thời gian lưu. Đội có thể sửa adapter và schema archive nhưng không thể đổi topic payload. Chọn cách khôi phục."
        ),
        "hints": [
            vi("Headers có xuất hiện trong JSON value không?"),
            vi("Bản ghi gốc còn đủ metadata không?"),
            vi("Hợp đồng nào có thể thay đổi?"),
        ],
        "options": [
            opt(
                "Thêm source và version trực tiếp vào value ở topic nguồn, giữ JSON archive hiện tại và bổ sung bộ đọc mới.",
                "Đổi byte value ở topic cũ, vi phạm ràng buộc.",
            ),
            opt(
                "Sửa adapter đọc headers và value, ghi context thành cột riêng trong archive, nạp lại phạm vi thiếu từ raw Kafka.",
                "Đúng: sửa nơi làm mất thông tin và giữ nguồn cũ.",
            ),
            opt(
                "Giữ adapter value-only, suy ra source từ tên topic và schema_version từ phiên bản ứng dụng tại lúc export.",
                "Không xác định được context thật của từng record.",
            ),
            opt(
                "Ghi context vào một file tổng hợp theo ngày, liên kết theo topic và ngày để audit dùng chung.",
                "Không cung cấp context riêng chính xác cho từng record.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Header tồn tại ở Kafka record nhưng adapter chỉ ghi value ra file nên đã bỏ thông tin đó. Sửa payload ở topic nguồn không cần thiết và còn phá client cũ. Vì bản ghi raw vẫn còn, adapter có thể đọc metadata thực tế và ghi ra các cột archive riêng để truy vấn. Việc nạp lại cần đúng phạm vi bị thiếu, giữ identity của sự kiện để không tạo thêm bản sao."
        ),
        "tradeoff": vi("Archive phải thay schema và có kế hoạch nạp lại dữ liệu thiếu."),
        "changes_when": vi(
            "Nếu raw đã hết hạn, chỉ có thể khôi phục từ nguồn bằng chứng còn giữ metadata."
        ),
        "follow_up": vi("Bạn đối chiếu đủ header theo từng event_id ở archive ra sao?"),
        "pitfalls": [vi("Giả định header tự có trong JSON export.")],
    },
    {
        "id": "sys-dv-md-trust",
        "title": vi("Ranh giới tin cậy của header"),
        "kind": "single",
        "node": P("metadata-decorator"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Tách metadata tự khai và chứng cứ xác thực."),
        "tags": ["pattern:metadata-decorator", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, topic Kafka `payments` nhận 100.000 bản ghi, có sáu consumer đang hoạt động. Hai consumer kiểm tra chính xác byte của value. Với e17, nhóm vận hành muốn thêm `source=checkout` và `schema_version=2`, nhưng không thể đổi payload trong hai tuần. Một producer không thuộc checkout cũng có thể đặt header `source=checkout`. Đội kiểm toán muốn dùng context để phân loại nguồn nhưng không chấp nhận nhầm producer; đồng thời không thể sửa key hoặc value. Hệ thống có gateway xác thực producer và ghi được header trước khi publish. Bạn thiết kế hợp đồng thế nào?"
        ),
        "hints": [
            vi("Ai có thể ghi header hiện tại?"),
            vi("Có thành phần xác thực trước broker không?"),
            vi("Reader cần dữ liệu nguồn hay bằng chứng nguồn?"),
        ],
        "options": [
            opt(
                "Giữ header source do producer khai, kiểm tra source thuộc danh sách hợp lệ và lưu lại header trong archive.",
                "Danh sách hợp lệ không chứng minh producer là checkout.",
            ),
            opt(
                "Gateway xác thực producer, giữ nguyên source tự khai và đánh dấu tất cả record đã qua gateway là đáng tin.",
                "Xác thực không đồng nghĩa kiểm tra quyền khai source cụ thể.",
            ),
            opt(
                "Gateway xác thực producer, ghi source theo danh tính đã xác thực nhưng đổi key sang source để truy vết.",
                "Đổi key vi phạm hợp đồng cũ.",
            ),
            opt(
                "Gateway xác thực producer, gán source theo danh tính được phép, giữ key/value và lưu bằng chứng qua archive.",
                "Đáp ứng ranh giới tin cậy và tương thích.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Header chỉ là thuộc tính do bên gửi cung cấp nếu hệ thống không áp đặt quyền ghi. Kiểm tra giá trị thuộc danh sách không chứng minh ai đã gửi. Gateway có thể dùng danh tính đã xác thực để quyết định source có thẩm quyền, sau đó ghi metadata và giữ key/value nguyên vẹn. Audit cần lưu thông tin ấy xuyên qua archive, nhưng không được coi header tự khai là cơ chế xác thực độc lập."
        ),
        "tradeoff": vi("Gateway trở thành nơi quản lý quyền gán nguồn và cần theo dõi cấu hình."),
        "changes_when": vi(
            "Nếu mọi producer được phép khai nguồn thay mặt nhau, hợp đồng tin cậy sẽ khác."
        ),
        "follow_up": vi("Bạn kiểm tra một producer giả mạo source bằng test nào?"),
        "spoken": vi(
            "Tôi không dùng source tự khai làm chứng cứ xác thực. Gateway xác định producer nào có quyền khai nguồn nào. Gateway giữ key và value nguyên vẹn rồi gán header có thẩm quyền. Tôi kiểm tra adapter archive vẫn giữ được context này."
        ),
        "pitfalls": [vi("Coi metadata tự khai là danh tính đã xác thực.")],
    },
    {
        "id": "sys-dv-da-mean",
        "title": vi("Giá trị trung bình theo cửa hàng"),
        "kind": "single",
        "node": P("distributed-aggregator"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn thống kê trung gian có thể hợp nhất đúng."),
        "tags": ["pattern:distributed-aggregator", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, Spark đọc 20 triệu dòng `orders` theo giờ đặt đơn. Với cửa hàng s7, partition A có 100 đơn tổng giá trị 1.000, partition B có 10 đơn tổng 500. Mỗi dòng là một đơn, amount không NULL và cùng đơn vị tiền. Dashboard chỉ chấp nhận một dòng mỗi cửa hàng, yêu cầu kết quả chính xác và không muốn chuyển toàn bộ đơn chi tiết nếu có thể giảm dữ liệu trước shuffle. Hai partition có kích thước khác nhau. Bạn chọn dữ liệu trung gian nào và công thức cuối nào?"
        ),
        "hints": [
            vi("Số đơn của A và B có bằng nhau không?"),
            vi("Trung bình cần tổng giá trị và đại lượng nào?"),
        ],
        "options": [
            opt(
                "Mỗi partition tính tổng và trung bình; cộng tổng rồi lấy trung bình không trọng số của hai trung bình.",
                "Giá trị 30 sai vì kích thước nhóm khác nhau.",
            ),
            opt(
                "Mỗi partition tính tổng và số đơn; ghép theo store_id, cộng từng thành phần rồi lấy 1.500 chia 110.",
                "Đúng: giữ trọng số của từng đơn.",
            ),
            opt(
                "Mỗi partition tính trung bình và số đơn; cộng số đơn rồi lấy trung bình theo số partition thay vì số đơn.",
                "Có đủ dữ liệu nhưng áp dụng sai trọng số.",
            ),
            opt(
                "Mỗi partition tính tổng và số đơn; công bố kết quả của partition lớn nhất để có một dòng mỗi cửa hàng.",
                "Bỏ mất 10 đơn và 500 giá trị từ B.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Trung bình ở A bằng 10, ở B bằng 50. Hai số này đại diện cho số lượng đơn rất khác nhau nên lấy trung bình trực tiếp sẽ cho 30. Cộng riêng tổng giá trị và số đơn giữ đầy đủ đóng góp của cả hai partition. Sau khi ghép theo khóa s7, kết quả có 110 đơn và tổng 1.500; trung bình xấp xỉ 13,64, đúng yêu cầu."
        ),
        "tradeoff": vi(
            "Thống kê trung gian giảm dữ liệu nhưng vẫn phải có bước hợp nhất theo khóa."
        ),
        "changes_when": vi(
            "Nếu mọi partition có cùng số lượng, trung bình của các trung bình tình cờ cho đúng."
        ),
        "follow_up": vi("Bạn thay đổi công thức thế nào nếu amount có NULL?"),
        "pitfalls": [vi("Lấy trung bình không trọng số của các trung bình.")],
    },
    {
        "id": "sys-dv-da-distinct",
        "title": vi("Số khách hàng khác nhau"),
        "kind": "single",
        "node": P("distributed-aggregator"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Nhận ra distinct count không cộng được trên tập chồng lấp."),
        "tags": ["pattern:distributed-aggregator", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, Spark đọc 20 triệu dòng `orders` theo giờ đặt đơn. Với cửa hàng s7, partition A có 100 đơn tổng giá trị 1.000, partition B có 10 đơn tổng 500. Mỗi dòng là một đơn, amount không NULL và cùng đơn vị tiền. Báo cáo bổ sung số khách mua khác nhau tại s7. Một khách hàng có thể mua ở cả hai partition. Kết quả bắt buộc chính xác, không được dùng xấp xỉ và còn đủ tài nguyên để phân phối lại các cặp khóa. Đội muốn giảm dữ liệu nếu có thể. Chọn phương án."
        ),
        "hints": [
            vi("Một khách có thể xuất hiện ở cả A lẫn B không?"),
            vi("Số đếm cục bộ còn lưu identity không?"),
            vi("Độ chính xác có cho phép ước lượng không?"),
        ],
        "options": [
            opt(
                "Loại trùng customer_id trong từng partition và theo từng store_id, rồi cộng số lượng của mọi partition trong phạm vi.",
                "Khách xuất hiện ở hai partition vẫn bị đếm hai lần.",
            ),
            opt(
                "Tạo sketch distinct ở từng partition rồi hợp nhất sketch theo store_id để tránh chuyển ID.",
                "Ước lượng vi phạm yêu cầu chính xác.",
            ),
            opt(
                "Loại trùng cặp store_id/customer_id cục bộ, hợp nhất toàn phạm vi và đếm theo store_id.",
                "Đúng: loại cả trùng xuyên partition.",
            ),
            opt(
                "Loại trùng customer_id trên toàn dataset trước, lấy một store_id đại diện rồi đếm theo cửa hàng.",
                "Khách mua ở nhiều cửa hàng sẽ bị mất đóng góp.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Đếm distinct cục bộ không lưu thông tin về giao nhau của các tập khách hàng. Vì vậy cộng hai con số có thể đếm một khách hai lần. Với yêu cầu chính xác, cần hợp nhất identity ở phạm vi đúng là cặp cửa hàng và khách hàng rồi đếm. Có thể giảm bản ghi lặp trong mỗi partition trước khi trao đổi dữ liệu, nhưng không được bỏ bước loại trùng xuyên partition."
        ),
        "tradeoff": vi("Việc lưu và trao đổi identity tốn hơn việc cộng các số đếm nhỏ."),
        "changes_when": vi("Nếu chấp nhận sai số, một sketch hợp nhất được có thể giảm chi phí."),
        "follow_up": vi("Bạn kiểm tra khách hàng mua ở hai cửa hàng như thế nào?"),
        "pitfalls": [vi("Cộng distinct count của các tập có thể giao nhau.")],
    },
    {
        "id": "sys-dv-da-skew",
        "title": vi("Một khóa làm chậm job"),
        "kind": "single",
        "node": P("distributed-aggregator"),
        "level": S,
        "skill": "cost",
        "minutes": 8,
        "objective": vi("Thiết kế phân tán khóa nóng với phép cộng được."),
        "tags": ["pattern:distributed-aggregator", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, Spark đọc 20 triệu dòng `orders` theo giờ đặt đơn. Với cửa hàng s7, partition A có 100 đơn tổng giá trị 1.000, partition B có 10 đơn tổng 500. Mỗi dòng là một đơn, amount không NULL và cùng đơn vị tiền. Physical plan và metric cho thấy một cửa hàng lớn có quá nhiều nhóm trung gian dồn vào một task, gây chậm SLA 10 phút; phần còn lại hoàn tất sớm. KPI chỉ gồm sum và count chính xác, không đổi đơn vị đầu ra. Thêm executor không giải quyết riêng task nóng. Chọn thử nghiệm thiết kế tiếp theo."
        ),
        "hints": [
            vi("Metric cho thấy tải lệch theo khóa hay đều?"),
            vi("Sum và count có hợp nhất được không?"),
            vi("Đơn vị đầu ra có được đổi thành store_id/salt không?"),
        ],
        "options": [
            opt(
                "Tổng hợp theo store_id và salt xác định từ order_id, sau đó cộng các tổng và số đếm theo store_id.",
                "Chia khóa nóng rồi trả về đúng đơn vị đầu ra.",
            ),
            opt(
                "Tổng hợp theo store_id và salt xác định từ order_id, xuất một dòng mỗi salt để các task cân bằng.",
                "Đổi đơn vị đầu ra, thiếu hợp nhất cuối.",
            ),
            opt(
                "Tăng số shuffle partition và executor, giữ khóa nhóm chỉ store_id để giảm tải mọi task.",
                "Một khóa vẫn có thể dồn vào một task.",
            ),
            opt(
                "Tổng hợp theo store_id và salt xác định từ store_id, rồi cộng tổng và số đếm theo store_id.",
                "Salt chỉ phụ thuộc store_id nên mọi dòng cùng store nhận cùng salt, không phân chia khóa nóng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Nút thắt ở đây là một khóa lớn chứ không phải thiếu tài nguyên đồng đều trên mọi task. Chia khóa theo salt có thể phân bố các đóng góp qua nhiều nhóm trung gian. Vì sum và count kết hợp được, bước cuối cộng lại theo store_id để bảo toàn KPI. Đây là giả thuyết tối ưu cần đo: thêm một lần tổng hợp và trao đổi có thể tốn hơn nếu skew thực tế không đủ lớn."
        ),
        "tradeoff": vi("Salting thêm công việc và có thể không có lợi với dữ liệu đã cân bằng."),
        "changes_when": vi("Nếu metric là distinct chính xác, cần phương pháp merge khác."),
        "follow_up": vi("Bạn so sánh shuffle bytes và thời gian task trước sau ra sao?"),
        "spoken": vi(
            "Tôi kiểm tra metric để chắc rằng một khóa thực sự là nút thắt. Với sum và count, tôi chia khóa nóng thành các nhóm nhỏ theo salt. Sau khi tổng hợp, tôi cộng các nhóm về store_id ban đầu. Tôi sẽ so chi phí thêm một lần trao đổi với mức giảm thời gian task."
        ),
        "pitfalls": [vi("Tăng partition count nhưng không chia khóa nóng.")],
    },
    {
        "id": "sys-dv-la-placement",
        "title": vi("Tổng hợp tại partition nguồn"),
        "kind": "single",
        "node": P("local-aggregator"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Nhận biết khi kết quả cục bộ hoàn chỉnh."),
        "tags": ["pattern:local-aggregator", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, Kafka topic `store_events` nhận bốn triệu sự kiện mỗi ngày, có tám partition định tuyến theo `store_id`. Trong giờ 09:00, P0 chứa 100 sự kiện s7 và P1 chứa 60 sự kiện s9. Báo cáo cần một dòng cho mỗi cửa hàng trong giờ. Trong phiên bản định tuyến hiện tại, producer bảo đảm mọi sự kiện một cửa hàng trong phạm vi giờ ở cùng partition; reader đọc đủ phạm vi đó. Không cần báo cáo theo khóa khác, và chi phí truyền qua mạng là ưu tiên. Nhóm muốn bỏ một lần phân phối dữ liệu. Bạn chọn gì?"
        ),
        "hints": [
            vi("Một cửa hàng có bao nhiêu partition chứa dữ liệu trong giờ?"),
            vi("Kết quả tại mỗi worker đã đầy đủ chưa?"),
        ],
        "options": [
            opt(
                "Đếm theo store_id tại partition nguồn, công bố khi đủ giờ; giữ placement hiện tại và bỏ bước phân phối lại.",
                "Đúng vì mọi đóng góp cùng khóa được xử lý cùng nơi.",
            ),
            opt(
                "Đếm cục bộ rồi luôn chuyển tất cả kết quả theo store_id về một bước reduce nữa, dù đã xác nhận colocated.",
                "Đúng về số liệu nhưng không đạt mục tiêu bỏ trao đổi dư thừa.",
            ),
            opt(
                "Đếm toàn bộ record ở mỗi partition, dùng partition ID làm store_id để tránh thao tác nhóm.",
                "Một partition có thể chứa nhiều cửa hàng.",
            ),
            opt(
                "Sắp xếp theo store_id trong mỗi partition, lấy số lượng của khóa tại lần đọc đầu tiên rồi công bố ngay.",
                "Chưa có điều kiện đầy đủ cho phạm vi giờ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Worker đọc P0 có đủ 100 sự kiện của s7 vì hợp đồng phân phối đã đặt cả khóa ở đó. P1 cũng có đủ 60 sự kiện của s9. Nếu nhóm theo store_id ngay tại nơi đọc và chờ phạm vi giờ đầy đủ, không cần bước hợp nhất giữa các partition. Điều này khác với tối ưu partial aggregation, nơi kết quả cục bộ còn phải được cộng ở một nơi khác."
        ),
        "tradeoff": vi("Đổi lại, thiết kế phụ thuộc vào tính ổn định của cách định tuyến."),
        "changes_when": vi("Nếu một khóa xuất hiện ở nhiều partition, cần bước hợp nhất toàn cục."),
        "follow_up": vi("Bạn chứng minh hợp đồng colocated bằng kiểm tra nào?"),
        "pitfalls": [vi("Đồng nhất partial aggregate với local final aggregate.")],
    },
    {
        "id": "sys-dv-la-migrate",
        "title": vi("Mở rộng partition giữa giờ"),
        "kind": "single",
        "node": P("local-aggregator"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phục hồi nhóm bị tách sau thay đổi routing."),
        "tags": ["pattern:local-aggregator", "tool:kafka", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, Kafka topic `store_events` nhận bốn triệu sự kiện mỗi ngày, có tám partition định tuyến theo `store_id`. Trong giờ 09:00, P0 chứa 100 sự kiện s7 và P1 chứa 60 sự kiện s9. Báo cáo cần một dòng cho mỗi cửa hàng trong giờ. Lúc 09:30 đội tăng lên 12 partition; producer mới ghi thêm 20 sự kiện s7 vào P2. P0 vẫn giữ 100 sự kiện cũ. Phạm vi giờ chưa đóng, raw còn đủ. Không thể rollback cấu hình producer trước 10:00 và chỉ được công bố một kết quả đầy đủ. Xử lý thế nào?"
        ),
        "hints": [
            vi("P0 và P2 đều chứa đóng góp nào?"),
            vi("Một local count có chứa phần của partition khác không?"),
            vi("Phạm vi nào cần sửa?"),
        ],
        "options": [
            opt(
                "Giữ local aggregation, lấy kết quả từ phiên bản routing mới cho cửa hàng đã chuyển partition, lưu phần cũ để kiểm toán.",
                "Bỏ 100 sự kiện cũ tại P0.",
            ),
            opt(
                "Giữ cả hai local result, xuất revision riêng cho mỗi routing version để consumer chọn revision mới hơn.",
                "Consumer cần một tổng hoàn chỉnh chứ không phải các phần.",
            ),
            opt(
                "Hợp nhất các đóng góp P0 và P2 cho toàn giờ, nhóm theo store_id và công bố s7=120.",
                "Đúng: khôi phục đầy đủ phạm vi.",
            ),
            opt(
                "Dùng sortWithinPartitions theo store_id trên mỗi partition rồi công bố local result theo khóa.",
                "Sort không chuyển s7 từ hai nơi về cùng một nơi.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Thay đổi routing ở giữa phạm vi giờ làm mất điều kiện một khóa ở một nơi. Hai kết quả 100 và 20 không thay thế được nhau mà là hai đóng góp khác nhau. Vì raw còn đủ, hợp nhất các đóng góp của toàn giờ theo store_id và công bố một kết quả 120. Có thể tiếp tục routing mới sau khi thiết lập ranh giới rõ, nhưng không thể bỏ dữ liệu đã nằm ở P0."
        ),
        "tradeoff": vi(
            "Phạm vi bị tách phải chịu chi phí trao đổi mà thiết kế bình thường tránh được."
        ),
        "changes_when": vi(
            "Nếu migration diễn ra sau khi đóng toàn bộ phạm vi cũ, có thể giữ local cho từng phiên bản."
        ),
        "follow_up": vi("Bạn làm gì với sự kiện muộn thuộc giờ cũ sau migration?"),
        "pitfalls": [vi("Dùng sort nội bộ thay cho việc đưa khóa về cùng partition.")],
    },
    {
        "id": "sys-dv-la-key",
        "title": vi("Báo cáo theo khóa khác"),
        "kind": "single",
        "node": P("local-aggregator"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Đánh giá lợi ích cục bộ khi thêm chiều nhóm."),
        "tags": ["pattern:local-aggregator", "tool:kafka", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, Kafka topic `store_events` nhận bốn triệu sự kiện mỗi ngày, có tám partition định tuyến theo `store_id`. Trong giờ 09:00, P0 chứa 100 sự kiện s7 và P1 chứa 60 sự kiện s9. Báo cáo cần một dòng cho mỗi cửa hàng trong giờ. Ngoài số đếm theo cửa hàng, sản phẩm yêu cầu thống kê theo event_type toàn hệ thống trong 10 phút. Một loại sự kiện xuất hiện ở nhiều cửa hàng. Không thể nhân đôi topic hay đổi routing hiện tại trong tháng này. Kết quả phải chính xác và cả hai báo cáo tiếp tục hoạt động. Chọn thiết kế."
        ),
        "hints": [
            vi("Placement hiện dựa vào khóa nào?"),
            vi("event_type có đồng vị trí theo store_id không?"),
            vi("Có thể thay đổi topic không?"),
        ],
        "options": [
            opt(
                "Đổi routing sang event_type cho cả hai báo cáo, tạo state store riêng theo store_id để giữ local aggregation.",
                "Không được đổi routing; store_id có thể bị tách.",
            ),
            opt(
                "Giữ routing hiện tại; báo cáo store dùng kết quả cục bộ, báo cáo event_type hợp nhất đóng góp xuyên partition.",
                "Đáp ứng cả hai với một nguồn.",
            ),
            opt(
                "Giữ routing hiện tại, nhóm event_type bằng local aggregation rồi chọn một kết quả theo partition đầu tiên.",
                "Mất các đóng góp cùng loại ở nơi khác.",
            ),
            opt(
                "Tạo topic thứ hai định tuyến theo event_type, duy trì cả hai topic và dùng local aggregation cho từng báo cáo.",
                "Thiết kế hợp lý nhưng đề không cho nhân đôi topic.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Hợp đồng đồng vị trí chỉ áp dụng cho store_id. Event_type có thể xuất hiện ở nhiều partition do các cửa hàng khác nhau, nên kết quả cục bộ theo loại mới là đóng góp một phần. Giữ báo cáo cũ tận dụng placement hiện tại và dùng một bước hợp nhất riêng cho báo cáo mới. Một topic được định tuyến theo loại có thể tránh trao đổi ở lần đọc nhưng vi phạm ràng buộc triển khai của tháng này."
        ),
        "tradeoff": vi(
            "Báo cáo mới có chi phí shuffle nhưng không cần duy trì thêm bản sao nguồn."
        ),
        "changes_when": vi(
            "Nếu nhu cầu theo event_type chiếm phần lớn tải và được phép nhân đôi, có thể cân nhắc layout riêng."
        ),
        "follow_up": vi("Bạn tính chi phí lưu thêm topic so với chi phí shuffle mỗi giờ thế nào?"),
        "spoken": vi(
            "Tôi giữ cách định tuyến theo store_id vì không được đổi topic. Báo cáo cửa hàng vẫn tận dụng dữ liệu cùng vị trí. Thống kê event_type phải gom các phần từ nhiều partition. Nếu tải báo cáo mới đủ lớn, tôi sẽ tính lại chi phí của việc lưu layout thứ hai."
        ),
        "pitfalls": [vi("Áp dụng điều kiện đồng vị trí của store_id cho event_type.")],
    },
    {
        "id": "sys-dv-is-boundary",
        "title": vi("Phiên đi qua hai giờ"),
        "kind": "single",
        "node": P("incremental-sessionizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận ra batch boundary không phải session boundary."),
        "tags": ["pattern:incremental-sessionizer", "tool:postgresql"],
        "prompt": vi(
            "Bảng `clicks` nhận hai triệu sự kiện mỗi ngày theo từng lô một giờ. Hai sự kiện liên tiếp của cùng một người dùng thuộc hai phiên khác nhau nếu cách nhau ít nhất 20 phút.\n\nNgày 15/11/2026, người dùng `u7` có ba sự kiện lúc 09:50, 10:05 và 10:40.\n\nPipeline chạy mỗi giờ và chỉ có thể đọc lô mới và trạng thái đã lưu, không đọc lại toàn bộ ngày. Chủ báo cáo chấp nhận chờ nguồn đầy đủ trước khi chốt. Với ba sự kiện của u7, thiết kế nào giữ đúng số phiên và đáp ứng giới hạn đọc?"
        ),
        "hints": [
            vi("Khoảng giữa 09:50 và 10:05 là bao nhiêu?"),
            vi("Lô giờ có phải quy tắc đóng phiên không?"),
        ],
        "options": [
            opt(
                "Đóng phiên mỗi cuối giờ, lưu session_id theo giờ rồi gộp các phiên chỉ khi chúng có cùng giờ bắt đầu.",
                "Không ghép được phiên qua 10:00.",
            ),
            opt(
                "Giữ phiên chưa đóng qua lô mới, ghép sự kiện 10:05 vào 09:50 và tạo phiên khác cho 10:40.",
                "Đúng: khoảng 15 và 35 phút cho hai phiên.",
            ),
            opt(
                "Đọc lại toàn bộ ngày mỗi giờ, sort theo user_id và event_time rồi tính tất cả phiên.",
                "Có thể đúng nhưng không được đọc lại toàn ngày.",
            ),
            opt(
                "Giữ mọi sự kiện cùng user_id trong ngày thành một phiên, chỉ công bố sau khi hết ngày.",
                "Bỏ qua khoảng 35 phút vượt gap.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Hai sự kiện đầu cách nhau 15 phút nên thuộc cùng phiên dù khác lô. Sự kiện 10:40 cách sự kiện trước 35 phút nên mở phiên thứ hai. Lô giờ chỉ giới hạn đầu vào của một lần chạy, không phải quy tắc nghiệp vụ. Giữ phiên đang mở cho phép xử lý lô tiếp theo mà không phải quét lại toàn bộ ngày; chốt theo ranh giới đầy đủ của nguồn."
        ),
        "tradeoff": vi("Phải duy trì state giữa các lần chạy và biết khi nào nguồn đã đầy đủ."),
        "changes_when": vi("Nếu toàn bộ ngày luôn có sẵn và chỉ chạy một lần, SQL batch đủ dùng."),
        "follow_up": vi("Bạn lưu những trường nào cho phiên đang mở?"),
        "pitfalls": [vi("Đóng phiên ở ranh giới batch.")],
    },
    {
        "id": "sys-dv-is-close",
        "title": vi("Đóng phiên theo ranh giới nguồn"),
        "kind": "single",
        "node": P("incremental-sessionizer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Tách completeness frontier và thời gian chạy."),
        "tags": ["pattern:incremental-sessionizer", "tool:postgresql"],
        "prompt": vi(
            "Bảng `clicks` nhận hai triệu sự kiện mỗi ngày theo từng lô một giờ. Hai sự kiện liên tiếp của cùng một người dùng thuộc hai phiên khác nhau nếu cách nhau ít nhất 20 phút.\n\nNgày 15/11/2026, người dùng `u7` có ba sự kiện lúc 09:50, 10:05 và 10:40.\n\nĐến 11:00 theo đồng hồ scheduler, nguồn mới xác nhận đầy đủ trước 10:30; lô 10:00 chưa hoàn tất. Job đã thấy sự kiện 10:40 nhưng có thể còn sự kiện chưa tới. KPI chỉ cho công bố final khi không còn sự kiện có thể nối phiên trong phạm vi cam kết. Bạn chọn cách đóng nào? SLA yêu cầu chốt từng phiên ngay ở lần chạy đầu tiên đủ điều kiện."
        ),
        "hints": [
            vi("Frontier hiện được xác nhận tới đâu?"),
            vi("Phiên cuối có thể nối thêm sau 10:40 không?"),
            vi("Clock scheduler có chứng minh dữ liệu đầy đủ không?"),
        ],
        "options": [
            opt(
                "Đóng cả hai phiên lúc 11:00 vì khoảng từ 10:40 đến thời điểm scheduler đúng 20 phút.",
                "Ranh giới dữ liệu mới chỉ tới 10:30.",
            ),
            opt(
                "Đóng phiên 09:50–10:05 theo frontier 10:30, giữ 10:40 pending tới khi frontier đủ để chốt.",
                "Đúng: phiên đầu đã có đủ khoảng im lặng, phiên cuối chưa đủ.",
            ),
            opt(
                "Giữ cả hai phiên pending cho đến cuối ngày, sau đó đọc lại toàn bộ lô để chốt.",
                "An toàn nhưng chậm hơn mức có thể đạt, không tận dụng frontier.",
            ),
            opt(
                "Đóng phiên 10:40 vì là record cuối đã nhận, giữ phiên 09:50 do nó đi qua hai lô.",
                "Đảo điều kiện: record cuối chưa chứng minh không còn sự kiện.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Phiên đầu có sự kiện cuối 10:05, nên một sự kiện nối phiên phải xảy ra trước 10:25. Frontier 10:30 đã bao phủ khoảng đó theo hợp đồng, vì vậy phiên đầu có thể chốt. Phiên 10:40 cần đầy đủ tới ít nhất 11:00. Scheduler đang ở 11:00 nhưng nguồn chưa cam kết đầy đủ đến đó; state pending vẫn cần giữ cho lần chạy sau."
        ),
        "tradeoff": vi("Chờ frontier có thể làm báo cáo final chậm hơn lịch chạy."),
        "changes_when": vi(
            "Nếu nguồn có thể công bố đầy đủ tới 11:00, phiên thứ hai đủ điều kiện chốt."
        ),
        "follow_up": vi("Bạn biểu diễn frontier trong bảng control như thế nào?"),
        "pitfalls": [vi("Dùng giờ scheduler thay cho completeness frontier.")],
    },
    {
        "id": "sys-dv-is-backfill",
        "title": vi("Sửa lịch sử phiên đã chốt"),
        "kind": "single",
        "node": P("incremental-sessionizer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế correction khi sự kiện muộn nối hai phiên."),
        "tags": ["pattern:incremental-sessionizer", "tool:postgresql"],
        "prompt": vi(
            "Bảng `clicks` nhận hai triệu sự kiện mỗi ngày theo từng lô một giờ. Hai sự kiện liên tiếp của cùng một người dùng thuộc hai phiên khác nhau nếu cách nhau ít nhất 20 phút.\n\nNgày 15/11/2026, người dùng `u7` có ba sự kiện lúc 09:50, 10:05 và 10:40.\n\nSau khi chốt hai phiên, một sự kiện u7 lúc 10:23 mới xuất hiện. Nguồn xác nhận đây là dữ liệu hợp lệ cần sửa báo cáo; khoảng cách từ 10:05 tới 10:23 và tới 10:40 đều dưới 20 phút. Raw còn đủ, consumer chỉ đếm phiên final và hỗ trợ thay revision. Thiết kế correction nào phù hợp?"
        ),
        "hints": [
            vi("Sự kiện mới nối được những khoảng nào?"),
            vi("Số phiên cũ còn đúng không?"),
            vi("Consumer cần bỏ những identity nào?"),
        ],
        "options": [
            opt(
                "Thêm sự kiện 10:23 vào phiên gần nhất theo event time, giữ nguyên ID và số phiên còn lại.",
                "Không hợp nhất hai phiên đã bị nối.",
            ),
            opt(
                "Tạo phiên mới tại 10:23, ghi revision cho record mới và giữ nguyên hai phiên cũ để audit.",
                "Tạo ba phiên sai quy tắc.",
            ),
            opt(
                "Tính lại cả hai phiên và sự kiện mới, công bố một phiên thay thế nhưng vẫn giữ hai phiên cũ trong view final.",
                "Consumer sẽ đếm cả cũ lẫn mới.",
            ),
            opt(
                "Tính lại phạm vi phụ thuộc của u7, thay hai phiên cũ bằng một revision mới và cập nhật state kế tiếp.",
                "Đúng: nối cả hai và bảo vệ các kết quả sau.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Sự kiện 10:23 cách 10:05 18 phút và cách 10:40 17 phút. Nó nối hai nhóm trước đây thành một chuỗi liên tục. Chỉ thêm vào phiên gần nhất không sửa được ranh giới còn lại. Cần tính lại phạm vi đủ rộng, thay hai kết quả cũ trong view final bằng một kết quả mới, và kiểm tra state của các lô sau nếu phiên hiệu chỉnh ảnh hưởng đến chúng."
        ),
        "tradeoff": vi(
            "Correction có thể kéo theo nhiều lô phụ thuộc và yêu cầu quản lý revision."
        ),
        "changes_when": vi(
            "Nếu chủ dữ liệu không cho sửa kết quả final, sự kiện phải đi theo chính sách ngoại lệ đã công bố."
        ),
        "follow_up": vi("Bạn tìm điểm dừng của phạm vi backfill ra sao?"),
        "spoken": vi(
            "Tôi xác định các phiên bị nối bởi sự kiện đến muộn. Hai kết quả cũ không còn đúng vì giờ chỉ có một phiên. Tôi tính lại phạm vi phụ thuộc của người dùng rồi công bố revision thay thế. Tôi cũng kiểm tra state của các lô sau trước khi kết thúc correction."
        ),
        "pitfalls": [vi("Chỉ thêm sự kiện muộn vào phiên gần nhất.")],
    },
    {
        "id": "sys-dv-ss-bridge",
        "title": vi("Sự kiện đến muộn nối hai phiên"),
        "kind": "single",
        "node": P("stateful-sessionizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận biết session merge theo event time."),
        "tags": ["pattern:stateful-sessionizer", "tool:flink", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, `click_events` nhận 2.000 sự kiện mỗi giây. Gap là 20 phút; u7 có e1 lúc 09:00, e3 lúc 09:32 và e2 lúc 09:16 nhưng đến sau e3, khi watermark operator vẫn ở 09:10. Job giữ state của cả hai khoảng chưa đóng. Dashboard provisional đang hiển thị hai phiên, nhưng yêu cầu kết quả chính thức theo thời gian sự kiện; mọi e1, e2, e3 đều là bản ghi khác nhau và hợp lệ. Khi e2 tới, điều gì phải xảy ra với state của u7?"
        ),
        "hints": [
            vi("Khoảng của e2 kéo dài tới mấy giờ?"),
            vi("Khoảng đó giao với những khoảng nào?"),
        ],
        "options": [
            opt(
                "Gắn e2 vào phiên đầu theo event time, giữ phiên 09:32 riêng vì nó đã được tạo ở lần nhận trước.",
                "Bỏ sự giao nhau với phiên thứ hai.",
            ),
            opt(
                "Tạo phiên mới cho e2 vì nó đến sau e3, giữ ba phiên provisional tới khi watermark đóng tất cả.",
                "Dùng thứ tự đến thay cho event time.",
            ),
            opt(
                "Hợp nhất cả ba vào một khoảng [09:00,09:52), đếm ba sự kiện và sửa kết quả provisional.",
                "Đúng: e2 nối hai khoảng.",
            ),
            opt(
                "Gắn e2 vào phiên gần nhất theo processing time, giữ một phiên khác và công bố lại số đếm của phiên mới nhất.",
                "Không áp dụng đúng quy tắc gap cho cả hai phía.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "e2 tạo khoảng từ 09:16 đến 09:36, giao với khoảng của e1 và khoảng của e3. Vì state còn giữ cả hai và dữ liệu được chấp nhận, ba khoảng hợp thành một phiên. Thời điểm tương tác cuối là 09:32, còn cuối khoảng là 09:52. Nếu dashboard đã hiển thị hai phiên tạm thời, phải thay kết quả cũ thay vì chỉ thêm một dòng mới."
        ),
        "tradeoff": vi("State cần giữ nhiều khoảng có thể hợp nhất và reader phải xử lý revision."),
        "changes_when": vi(
            "Nếu state liên quan đã bị loại theo chính sách muộn, cần đường correction."
        ),
        "follow_up": vi("Bạn phân biệt session end và last_event_time thế nào?"),
        "pitfalls": [vi("Chỉ giữ phiên gần nhất khi có dữ liệu lệch thứ tự.")],
    },
    {
        "id": "sys-dv-ss-output",
        "title": vi("Kết quả trong vài giây và kết quả final"),
        "kind": "single",
        "node": P("stateful-sessionizer"),
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("Tách provisional và final theo giới hạn output mode."),
        "tags": ["pattern:stateful-sessionizer", "tool:spark"],
        "prompt": vi(
            "Ngày 15/11/2026, `click_events` nhận 2.000 sự kiện mỗi giây. Gap là 20 phút; u7 có e1 lúc 09:00, e3 lúc 09:32 và e2 lúc 09:16 nhưng đến sau e3, khi watermark operator vẫn ở 09:10. Nhóm đang dùng Spark 3.5.6 với session window, watermark delay 40 phút và gap 20 phút. Product cần hiển thị hoạt động trong vài giây, đồng thời không được gắn final cho phiên còn có thể hợp nhất. Consumer cho phép sửa kết quả provisional nhưng chưa thể chuyển engine. Bạn chọn cách công bố nào?"
        ),
        "hints": [
            vi("Spark streaming session window hỗ trợ Update mode không?"),
            vi("Một phiên có thể đổi khi e2 đến không?"),
            vi("Provisional có phải cam kết final không?"),
        ],
        "options": [
            opt(
                "Dùng session window với Update mode cho cả provisional và final, tăng tần suất trigger để đáp ứng vài giây.",
                "Spark 3.5.6 không hỗ trợ mode này cho session window streaming.",
            ),
            opt(
                "Dùng append cho session final và một luồng hoạt động provisional riêng, có revision và xử lý hợp nhất phiên.",
                "Đúng: không hứa final sớm, hỗ trợ cập nhật tạm thời.",
            ),
            opt(
                "Dùng append cho phiên chính thức, giảm watermark delay xuống vài giây để mọi phiên final hiện ngay.",
                "Không bỏ được gap và còn đổi chính sách lateness.",
            ),
            opt(
                "Dùng append cho phiên đã đóng, giữ đúng watermark 40 phút và chỉ cập nhật dashboard mỗi khi có final.",
                "Không đáp ứng yêu cầu hiển thị hoạt động vài giây.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Khi e2 có thể nối hai phiên, kết quả trước đó chưa ổn định. Spark 3.5.6 không hỗ trợ Update mode cho streaming session window, nên không thể chỉ đổi mode để đạt yêu cầu. Giữ append cho phiên đủ điều kiện đóng và dùng đường provisional riêng với revision sẽ phân biệt freshness với tính hoàn chỉnh. Điều đó cũng tránh thay đổi watermark chỉ để làm dashboard nhanh hơn."
        ),
        "tradeoff": vi("Hai đường kết quả cần hợp đồng và đối soát riêng để tránh người đọc nhầm."),
        "changes_when": vi("Nếu sản phẩm chỉ cần phiên đã đóng, có thể bỏ đường provisional."),
        "follow_up": vi(
            "Bạn loại hai phiên provisional cũ khỏi view khi chúng được hợp nhất bằng cách nào?"
        ),
        "pitfalls": [vi("Dùng Update mode cho streaming session window của Spark 3.5.6.")],
    },
    {
        "id": "sys-dv-ss-recovery",
        "title": vi("Khôi phục state và kết quả sau crash"),
        "kind": "single",
        "node": P("stateful-sessionizer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Phân biệt checkpoint state với giao dịch sink."),
        "tags": ["pattern:stateful-sessionizer", "tool:flink"],
        "prompt": vi(
            "Ngày 15/11/2026, `click_events` nhận 2.000 sự kiện mỗi giây. Gap là 20 phút; u7 có e1 lúc 09:00, e3 lúc 09:32 và e2 lúc 09:16 nhưng đến sau e3, khi watermark operator vẫn ở 09:10. Pipeline Flink đã bật checkpoint trên storage bền vững và ghi session final vào đích ngoài. Sau khi phiên u7 được ghi, task crash trước checkpoint tiếp theo; nguồn có thể replay. Sink cho phép upsert theo identity và revision đã xác định nhưng không có giao dịch chung với nguồn. Yêu cầu là một kết quả nghiệp vụ final. Chọn thiết kế."
        ),
        "hints": [
            vi("Checkpoint gần nhất bao phủ kết quả ghi ngoài chưa?"),
            vi("Replay có thể tạo lại phiên nào?"),
            vi("Sink hỗ trợ thao tác gì để không nhân dòng?"),
        ],
        "options": [
            opt(
                "Khôi phục checkpoint và append kết quả tính lại, dùng checkpoint ID để coi mỗi lần ghi là một kết quả hợp lệ.",
                "Có thể tạo nhiều dòng cho cùng phiên.",
            ),
            opt(
                "Khôi phục checkpoint, upsert theo ID phiên nhưng tạo ID mới ngẫu nhiên mỗi attempt để phân biệt replay.",
                "Upsert không hiệu quả nếu identity đổi mỗi lần.",
            ),
            opt(
                "Khôi phục checkpoint, đọc lại nguồn và bỏ kết quả u7 nếu thời điểm ghi cuối của sink lớn hơn thời điểm checkpoint.",
                "Timestamp không chứng minh từng identity đã ghi đúng.",
            ),
            opt(
                "Khôi phục state và source progress, replay rồi upsert theo identity/revision xác định; đối soát output final.",
                "Đúng với mục tiêu một kết quả logic dù có replay.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Kết quả có thể đã tồn tại ở sink dù checkpoint chưa ghi nhận tiến độ tương ứng. Khi khôi phục, nguồn phát lại và operator có thể tính lại phiên u7. Checkpoint giải quyết state của pipeline, không biến commit bên ngoài thành cùng giao dịch. Identity và revision ổn định cho phép sink thay kết quả logic thay vì append thêm dòng. Vẫn cần đối soát và kiểm thử crash tại ranh giới này."
        ),
        "tradeoff": vi(
            "Upsert và quản lý identity làm tăng chi phí lưu trữ, nhưng giảm tác động ghi lặp."
        ),
        "changes_when": vi(
            "Nếu sink và nguồn có cơ chế transaction phối hợp, có thể thiết kế bảo đảm mạnh hơn."
        ),
        "follow_up": vi("Bạn thử lỗi ngay sau sink commit và trước checkpoint như thế nào?"),
        "spoken": vi(
            "Tôi khôi phục state và vị trí đầu vào từ checkpoint tương thích. Kết quả bên ngoài có thể đã được ghi trước crash. Tôi phát lại và dùng identity cùng revision xác định để upsert. Tôi kiểm tra rằng một kết quả final không biến thành hai dù thao tác ghi được thực hiện nhiều lần."
        ),
        "pitfalls": [vi("Coi checkpoint là giao dịch nguyên tử với sink ngoài.")],
    },
    {
        "id": "sys-dv-bp-round",
        "title": vi("Tổ chức lượt gửi nhiều khóa"),
        "kind": "single",
        "node": P("bin-pack-orderer"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Lập bulk có tối đa một record mỗi khóa chưa xác nhận."),
        "tags": ["pattern:bin-pack-orderer", "tool:kinesis"],
        "prompt": vi(
            "Ngày 15/11/2026, job phải chuyển 60.000 dòng `shipment_updates` sang Kinesis trong 10 phút. Thứ tự cần giữ theo từng shipment: A1, A2, A3; B1, B2; C1. API bulk có thể ghi thành công một số record và báo thất bại cho số còn lại. Trong một request, lỗi từng phần được trả về rõ ràng. Nghiệp vụ không cần thứ tự giữa A, B và C, nhưng không chấp nhận B2 vượt B1. Một record một request không đủ throughput giả định. Chọn cách tổ chức các lượt và tiến độ gửi phù hợp."
        ),
        "hints": [
            vi("Có cần A đứng trước B trong log không?"),
            vi("Điều gì xảy ra nếu hai record cùng khóa nằm một request?"),
        ],
        "options": [
            opt(
                "Gửi lượt A1,A2,A3 rồi B1,B2 rồi C1; retry riêng các record thất bại trước khi chuyển khóa.",
                "Partial success trong lượt có thể đảo thứ tự cùng khóa.",
            ),
            opt(
                "Gửi A1,B1,C1 rồi A2,B2 rồi A3; chờ xác nhận đủ lượt trước khi tiến lượt kế tiếp.",
                "Đúng với các lỗi được báo rõ và rào chắn theo lượt.",
            ),
            opt(
                "Gửi lượt A1,B1,C1 rồi A2,B2 rồi A3 song song; retry record thất bại theo từng khóa và giữ tiến độ riêng.",
                "Lượt sau có thể vượt record lỗi lượt trước.",
            ),
            opt(
                "Gửi từng record theo A1,A2,A3,B1,B2,C1, chờ ack rồi tiếp tục để giữ thứ tự đầu vào.",
                "Có thể bảo toàn thứ tự nhưng vi phạm giới hạn throughput của đề.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Vì thứ tự chỉ được yêu cầu theo shipment, A1, B1 và C1 có thể gửi cùng một lượt. Mỗi khóa chỉ xuất hiện một lần nên lỗi từng phần không khiến record tiếp theo của chính khóa đó vượt nó trong lượt. Rào chắn xác nhận trước lượt kế tiếp loại tình huống B2 được gửi khi B1 chưa thành công. Đây là bảo đảm do bộ gửi thiết lập trong phạm vi lỗi xác định, không phải cam kết FIFO của API bulk."
        ),
        "tradeoff": vi("Rào chắn toàn lượt có thể bị chậm bởi một khóa."),
        "changes_when": vi("Nếu khối lượng nhỏ, gửi tuần tự từng record có thể đơn giản hơn."),
        "follow_up": vi("Bạn phân chia các lượt thế nào khi số khóa vượt giới hạn request?"),
        "pitfalls": [vi("Đặt hai record cùng khóa trong một bulk có partial success.")],
    },
    {
        "id": "sys-dv-bp-retry",
        "title": vi("Lỗi từng phần trong một lượt"),
        "kind": "single",
        "node": P("bin-pack-orderer"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt confirmed failure và successful records trong bulk."),
        "tags": ["pattern:bin-pack-orderer", "tool:kinesis"],
        "prompt": vi(
            "Ngày 15/11/2026, job phải chuyển 60.000 dòng `shipment_updates` sang Kinesis trong 10 phút. Thứ tự cần giữ theo từng shipment: A1, A2, A3; B1, B2; C1. API bulk có thể ghi thành công một số record và báo thất bại cho số còn lại. Ở lượt đầu A1, B1, C1, API trả kết quả rõ: A1 và C1 thành công, B1 bị từ chối. Thiết kế hiện dùng rào chắn toàn lượt, không cho tạo bản sao của record đã xác nhận và còn đủ thời gian retry. Bạn thực hiện bước tiếp theo thế nào?"
        ),
        "hints": [
            vi("Những record nào đã được xác nhận?"),
            vi("B1 bị từ chối rõ hay timeout không biết kết quả?"),
            vi("Rào chắn là theo lượt hay theo khóa?"),
        ],
        "options": [
            opt(
                "Gửi lại cả lượt A1,B1,C1 và đợi cả ba thành công trước khi gửi lượt sau.",
                "Tạo nguy cơ lặp A1 và C1 đã xác nhận.",
            ),
            opt(
                "Gửi A2 ngay vì A1 thành công, retry B1 song song và chỉ chờ trước khi gửi B2.",
                "Hợp lý với barrier theo khóa nhưng đề giữ rào chắn toàn lượt.",
            ),
            opt(
                "Chỉ gửi lại B1, chờ xác nhận thành công rồi mới gửi lượt A2,B2.",
                "Đúng với confirmed failure và rào chắn toàn lượt.",
            ),
            opt(
                "Chuyển B1 vào hàng đợi sửa sau, gửi A2,B2 để giữ SLA và đối soát cuối job.",
                "B2 vượt B1 đang chưa thành công.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "A1 và C1 đã có kết quả ghi thành công nên không cần gửi lại. B1 là lỗi được xác định, khác với timeout chưa biết đã ghi hay chưa. Retry đúng record B1 rồi đợi xác nhận hoàn tất lượt hiện tại. Nếu cho A2 tiến độc lập, thiết kế vẫn có thể đúng theo barrier từng khóa, nhưng đó là thay đổi ngoài phạm vi bộ điều phối đang sử dụng."
        ),
        "tradeoff": vi(
            "Rào chắn toàn lượt dễ triển khai hơn nhưng giảm song song khi một khóa bị lỗi."
        ),
        "changes_when": vi(
            "Nếu cho phép barrier theo khóa, A2 có thể đi sau khi A1 được xác nhận."
        ),
        "follow_up": vi("Bạn ánh xạ kết quả từng phần về identity của request ra sao?"),
        "pitfalls": [vi("Retry cả record đã được xác nhận.")],
    },
    {
        "id": "sys-dv-bp-uncertain",
        "title": vi("Timeout và cam kết thứ tự vật lý"),
        "kind": "single",
        "node": P("bin-pack-orderer"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Không nhầm điều phối gửi với guarantee của dịch vụ."),
        "tags": ["pattern:bin-pack-orderer", "tool:kinesis"],
        "prompt": vi(
            "Ngày 15/11/2026, job phải chuyển 60.000 dòng `shipment_updates` sang Kinesis trong 10 phút. Thứ tự cần giữ theo từng shipment: A1, A2, A3; B1, B2; C1. API bulk có thể ghi thành công một số record và báo thất bại cho số còn lại. Bây giờ request chứa B1 timeout, không biết đã được ghi chưa; không có API đối soát chính xác theo identity. Chủ hệ thống đổi yêu cầu: log vật lý không được lặp hoặc đảo thứ tự qua crash, không chỉ consumer cuối. Kinesis bulk chưa thể đổi trong tuần, SLA cho phép tạm dừng khóa lỗi. Bạn quyết định gì?"
        ),
        "hints": [
            vi("Timeout có chứng minh B1 chưa được ghi không?"),
            vi("Consumer dedup có sửa log vật lý không?"),
            vi("API hiện tại có cam kết thứ tự không?"),
        ],
        "options": [
            opt(
                "Dừng B2, lưu trạng thái B1 chưa rõ; báo giới hạn bảo đảm của API và đánh giá sink thay thế.",
                "Đúng: không hứa guarantee vượt khả năng đích.",
            ),
            opt(
                "Retry B1 rồi chờ ack trước B2, lưu tiến độ sau từng xác nhận và dùng sequence để consumer bỏ mọi bản sao phát hiện được.",
                "Bảo vệ logic nhưng không loại bản sao vật lý.",
            ),
            opt(
                "Bỏ B1 vì có thể đã ghi, gửi B2 sau khi ghi audit và cho consumer kiểm tra khoảng trống.",
                "Có thể mất B1 nếu request thực sự thất bại.",
            ),
            opt(
                "Chuyển các lượt xuống một record mỗi request PutRecords, chờ ack và retry timeout để giữ log đúng một lần.",
                "Vẫn không giải quyết kết quả không chắc chắn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Timeout không xác nhận được B1 đã ghi hay chưa. Retry có thể tạo bản sao, còn bỏ qua có thể làm mất dữ liệu. Điều phối theo khóa không cung cấp một giao dịch nguyên tử giữa tiến độ và log đích; PutRecords cũng không có bảo đảm thứ tự dịch vụ. Vì SLA cho phép tạm dừng, giữ trạng thái chưa rõ và không tiến B2 là phù hợp, đồng thời cần thương lượng hoặc thay đổi khả năng của sink."
        ),
        "tradeoff": vi(
            "Tạm dừng khóa bảo vệ hợp đồng nhưng làm tăng backlog và có thể giảm freshness."
        ),
        "changes_when": vi(
            "Nếu chỉ cần trạng thái nghiệp vụ và chấp nhận log có bản sao, consumer sequence-aware có thể phù hợp."
        ),
        "follow_up": vi("Bạn mô tả trạng thái unknown trong bảng tiến độ thế nào?"),
        "spoken": vi(
            "Tôi không coi timeout là lỗi chắc chắn chưa ghi. Tôi giữ trạng thái B1 chưa rõ và dừng B2. Cơ chế lập lượt không làm API bulk có giao dịch hay bảo đảm thứ tự vật lý. Nếu yêu cầu này không thay đổi, tôi cần sink có hợp đồng phù hợp hơn."
        ),
        "pitfalls": [
            vi("Coi timeout là confirmed failure."),
            vi("Coi consumer dedup là xóa bản sao vật lý."),
        ],
    },
    {
        "id": "sys-dv-fo-ack",
        "title": vi("Thứ tự tiếp nhận của một kho"),
        "kind": "single",
        "node": P("fifo-orderer"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Dùng xác nhận trước khi tiến record kế tiếp."),
        "tags": ["pattern:fifo-orderer", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, `inventory_updates` được chuyển sang Kafka đích với tốc độ 120 record mỗi phút. Kho w7 có thứ tự tiếp nhận A1, A2, A3. Producer hiện tắt idempotence, có retry và cho phép nhiều request chưa xác nhận trên một connection. Consumer cần thứ tự tiếp nhận của từng kho; A2 có event time sớm hơn A1 nhưng đến sau. Job có đủ ngân sách để chờ ack mỗi record, và tuần này không thể bật idempotence do thay đổi cấu hình đang đóng băng. Bạn sửa cơ chế gửi ở ứng dụng thế nào?"
        ),
        "hints": [
            vi("Nguồn thứ tự là event time hay thứ tự nhận?"),
            vi("Khi A1 chưa thành công, A2 có được tiến không?"),
        ],
        "options": [
            opt(
                "Gửi A2 trước A1 theo event time, đợi ack mỗi record rồi gửi A3 để tránh reorder do retry.",
                "Sai nguồn thứ tự đã quy định.",
            ),
            opt(
                "Gửi A1,A2,A3 bất đồng bộ theo thứ tự hàng đợi, ghi log callback theo đúng sequence để audit.",
                "Callback không ngăn A2 được ghi trước nếu A1 retry.",
            ),
            opt(
                "Gửi A1 rồi A2, chỉ đợi ack cuối cùng của A2 trước khi gửi A3 để giảm latency.",
                "Có thể đảo thứ tự hai record đầu.",
            ),
            opt(
                "Gửi A1 và chờ ack thành công trước A2, giữ cùng key/partition và dừng nếu lỗi cuối cùng.",
                "Đúng với yêu cầu thứ tự tiếp nhận và cấu hình bị đóng băng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Thứ tự cần bảo vệ được xác định ở lúc tiếp nhận nên A1 vẫn đi trước A2 dù timestamp của A2 nhỏ hơn. Producer không idempotent và cho phép retry, vì vậy các request đồng thời có thể gây vượt thứ tự. Chờ xác nhận thành công trước khi gửi record kế tiếp của khóa loại tình huống này trong lần chạy. Lỗi cuối cùng phải được xử lý thay vì tự động tiến hàng đợi."
        ),
        "tradeoff": vi("Chờ từng ack làm tăng thời gian xử lý một chuỗi record."),
        "changes_when": vi(
            "Nếu được bật idempotence với cấu hình hợp lệ, Kafka có thể giữ thứ tự qua retry nội bộ với concurrency cao hơn."
        ),
        "follow_up": vi("Bạn xử lý lỗi cuối cùng khi A1 không thể ghi ra sao?"),
        "pitfalls": [vi("Sắp xếp theo timestamp trong khi hợp đồng dùng thứ tự đến.")],
    },
    {
        "id": "sys-dv-fo-config",
        "title": vi("Tăng concurrency mà giữ thứ tự retry"),
        "kind": "single",
        "node": P("fifo-orderer"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Chọn cấu hình idempotent producer hợp lệ."),
        "tags": ["pattern:fifo-orderer", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, `inventory_updates` được chuyển sang Kafka đích với tốc độ 120 record mỗi phút. Kho w7 có thứ tự tiếp nhận A1, A2, A3. Producer hiện tắt idempotence, có retry và cho phép nhiều request chưa xác nhận trên một connection. Sau đợt đóng băng, nhóm muốn tăng concurrency để chịu tải đột biến nhưng vẫn giữ thứ tự ghi trong cùng partition qua retry nội bộ của Kafka 3.9. Yêu cầu đúng một lần ở cấp ứng dụng được xử lý riêng, key ổn định và chỉ một producer phụ trách chuỗi. Cần ít nhất ba request in-flight. Chọn cấu hình."
        ),
        "hints": [
            vi("Idempotence yêu cầu acks nào?"),
            vi("Giới hạn in-flight của idempotent producer là bao nhiêu?"),
            vi("Đề có yêu cầu ít nhất ba request không?"),
        ],
        "options": [
            opt(
                "Bật idempotence, acks=all, retries lớn hơn 0, max.in.flight.requests.per.connection=5.",
                "Đúng với giới hạn cấu hình và concurrency.",
            ),
            opt(
                "Bật idempotence, acks=all, retries lớn hơn 0, max.in.flight.requests.per.connection=6.",
                "Vượt giới hạn được hỗ trợ cho idempotence.",
            ),
            opt(
                "Tắt idempotence, acks=all, retries lớn hơn 0, max.in.flight.requests.per.connection=5.",
                "Retry có thể đảo thứ tự khi nhiều request đồng thời.",
            ),
            opt(
                "Bật idempotence, acks=all, retries lớn hơn 0, max.in.flight.requests.per.connection=1.",
                "Bảo toàn thứ tự nhưng không đạt tối thiểu ba request.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Kafka 3.9 hỗ trợ producer idempotent với acks=all, retries dương và tối đa năm request chưa xác nhận trên một connection. Trong phạm vi đó, thứ tự trong partition được giữ qua retry nội bộ. Cấu hình một request cũng có thể đúng về thứ tự nhưng không đáp ứng concurrency tối thiểu. Cần phân biệt bảo đảm của producer với việc ứng dụng gửi lại record qua lần khởi động khác."
        ),
        "tradeoff": vi(
            "Concurrency cải thiện throughput nhưng cần theo dõi lỗi cuối và khả năng ghi của broker."
        ),
        "changes_when": vi(
            "Nếu yêu cầu chỉ là một request mỗi lần, có thể chọn thiết kế tuần tự đơn giản hơn."
        ),
        "follow_up": vi("Cấu hình xung đột với idempotence được Kafka 3.9 xử lý ra sao?"),
        "pitfalls": [vi("Bật idempotence với in-flight lớn hơn 5.")],
    },
    {
        "id": "sys-dv-fo-crash",
        "title": vi("Ack thành công trước khi lưu tiến độ"),
        "kind": "single",
        "node": P("fifo-orderer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế replay cho trạng thái nghiệp vụ theo sequence."),
        "tags": ["pattern:fifo-orderer", "tool:kafka"],
        "prompt": vi(
            "Ngày 15/11/2026, `inventory_updates` được chuyển sang Kafka đích với tốc độ 120 record mỗi phút. Kho w7 có thứ tự tiếp nhận A1, A2, A3. Producer hiện tắt idempotence, có retry và cho phép nhiều request chưa xác nhận trên một connection. Bộ gửi đã nhận ack A2 nhưng crash trước khi lưu tiến độ; lần chạy sau bắt đầu từ A2. Kafka producer mới có thể gửi lại bản ghi đó. Chủ nghiệp vụ chấp nhận log có bản sao nhưng kho đích chỉ được áp dụng mỗi thay đổi một lần và không được bỏ qua khoảng trống. Consumer có state bền vững. Chọn hợp đồng."
        ),
        "hints": [
            vi("Kafka log có thể chứa A2 mấy lần?"),
            vi("Consumer có biết sequence cuối đã áp dụng không?"),
            vi("Cập nhật tiến độ và nghiệp vụ cần nhất quán thế nào?"),
        ],
        "options": [
            opt(
                "Consumer lưu sequence lớn nhất đã thấy, áp dụng bản ghi mới hơn và bỏ tất cả bản ghi nhỏ hơn giá trị này.",
                "Có thể bỏ qua khoảng trống nếu A3 tới trước A2.",
            ),
            opt(
                "Consumer áp dụng sequence kế tiếp, bỏ record đã áp dụng và lưu tiến độ nguyên tử với thay đổi; giữ hoặc báo gap.",
                "Đúng: xử lý replay và không nhảy qua khoảng trống.",
            ),
            opt(
                "Producer bật idempotence ở phiên mới, consumer áp dụng mọi record đã được broker xác nhận theo thứ tự nhận.",
                "Không loại mọi lần gửi lại qua producer session.",
            ),
            opt(
                "Consumer loại trùng theo payload hash, áp dụng record khác hash rồi ghi sequence riêng sau khi xử lý.",
                "Hash có thể trùng giữa sự kiện hợp lệ và tiến độ không nguyên tử.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "A2 có thể đã nằm trong log nhưng tiến độ của bộ gửi vẫn chưa ghi nhận. Producer session mới không tự biết lần gửi trước là cùng một thao tác nghiệp vụ. Consumer phải kiểm tra sequence theo kho, chỉ áp dụng bước kế tiếp và nhận ra bản sao. Nếu cập nhật tiến độ tách khỏi tác động nghiệp vụ, crash ở consumer lại tạo lỗi tương tự; cần lưu chúng nhất quán và không bỏ qua gap."
        ),
        "tradeoff": vi("Thiết kế cần state bền vững và quy tắc xử lý khoảng trống theo từng khóa."),
        "changes_when": vi(
            "Nếu không chấp nhận log có bản sao, phải thay hợp đồng ghi và phối hợp source progress."
        ),
        "follow_up": vi("Bạn phục hồi một khóa bị thiếu A2 nhưng đã thấy A3 bằng cách nào?"),
        "spoken": vi(
            "Tôi coi ack và tiến độ là hai ranh giới khác nhau. A2 có thể được phát lại từ producer mới. Consumer chỉ áp dụng sequence kế tiếp và lưu tiến độ cùng thay đổi nghiệp vụ. Nếu phát hiện khoảng trống, tôi giữ record hoặc báo sự cố thay vì nhảy qua."
        ),
        "pitfalls": [vi("Dùng max sequence đã thấy để bỏ qua gap.")],
    },
    {
        "id": "sys-dv-mixed-invariants",
        "title": vi("Các điều kiện giữ kết quả đúng"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi(
            "Nhận diện các điều kiện đúng độc lập của enrichment, aggregation, sessionization và metadata."
        ),
        "tags": [
            "pattern:static-joiner",
            "pattern:local-aggregator",
            "pattern:incremental-sessionizer",
            "pattern:metadata-decorator",
            "tool:spark",
            "tool:kafka",
            "tool:postgresql",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, một đội vận hành bốn pipeline: báo cáo 1.200 đơn với lịch sử nhóm sản phẩm; thống kê từ nhiều partition; phiên truy cập theo lô giờ; và archive thanh toán. Mỗi pipeline có SLA riêng, raw data được giữ, nhưng không thể đổi công nghệ trong tuần này. Chủ dữ liệu yêu cầu bảo toàn ý nghĩa nghiệp vụ, không chỉ làm cho job chạy thành công. Chọn tất cả các kiểm tra thực sự bảo vệ hợp đồng đã nêu."
        ),
        "hints": [
            vi("Một khóa có nhiều bản ghi hợp lệ cùng lúc không?"),
            vi("Một kết quả cục bộ có chứa mọi đóng góp của khóa không?"),
            vi("Ranh giới giờ và đường chuyển tiếp metadata có tự bảo toàn ngữ nghĩa không?"),
        ],
        "options": [
            opt(
                "Kiểm tra mỗi đơn có tối đa một match theo thời điểm mua, đồng thời giữ phiên bản tham chiếu để replay.",
                "Đúng: bảo vệ cardinality và lịch sử.",
            ),
            opt(
                "Kiểm tra số dòng cuối bằng 1.200 rồi coi mọi order_id đều có chính xác một match hợp lệ.",
                "Sai: thiếu và thừa có thể bù nhau.",
            ),
            opt(
                "Kiểm tra hợp đồng đồng vị trí theo khóa trước khi coi kết quả local là cuối cùng trong một phạm vi.",
                "Đúng: bảo vệ tính đầy đủ của nhóm.",
            ),
            opt(
                "Kiểm tra phiên đã đạt gap theo đồng hồ scheduler rồi chốt, kể cả khi nguồn chưa đầy đủ tới mốc đó.",
                "Sai: chưa biết có sự kiện nối phiên.",
            ),
            opt(
                "Kiểm tra cả byte value lẫn headers cần thiết sau adapter khi archive phải bảo toàn thông tin tiếp nhận.",
                "Đúng: metadata có thể bị mất qua adapter.",
            ),
        ],
        "correct": [0, 2, 4],
        "explain": vi(
            "Mỗi pipeline có một điều kiện khác nhau làm cho kết quả đáng tin. Join cần đúng phiên bản và số match theo từng đơn; tổng hợp local cần đủ đóng góp cùng khóa; archive cần giữ metadata đến nơi đọc. Tổng số dòng có thể che giấu lỗi cardinality, còn giờ scheduler không chứng minh nguồn đã hoàn tất. Kiểm tra theo ranh giới nghiệp vụ và vận chuyển dữ liệu sẽ phát hiện lỗi mà kiểm tra job thành công không phát hiện được."
        ),
        "tradeoff": vi("Kiểm tra theo từng identity và từng ranh giới làm tăng chi phí đối soát."),
        "changes_when": vi(
            "Nếu hợp đồng cho phép kết quả provisional, cần phân biệt lỗi với dữ liệu đang chờ."
        ),
        "follow_up": vi("Bạn chọn metric nào cho mỗi điều kiện?"),
        "pitfalls": [vi("Chỉ kiểm tra tổng số dòng hoặc trạng thái job.")],
    },
    {
        "id": "sys-dv-case",
        "title": vi("Tạo giá trị cho nền tảng bán lẻ"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 20,
        "objective": vi(
            "Phối hợp các ranh giới version, matching, aggregation, session và publication trong một kiến trúc."
        ),
        "tags": [
            "pattern:static-joiner",
            "pattern:dynamic-joiner",
            "pattern:distributed-aggregator",
            "pattern:stateful-sessionizer",
            "pattern:bin-pack-orderer",
            "tool:spark",
            "tool:postgresql",
            "tool:kinesis",
            "tool:kafka",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nền tảng bán lẻ cần kết hợp đơn hàng, thanh toán, hành vi người dùng và cập nhật shipment. Kho đã có lịch sử tham chiếu, Spark xử lý dữ liệu phân tán và Kinesis nhận cập nhật từ nhiều khóa. Đội phải giữ KPI đúng theo từng đơn và cửa hàng, hiển thị hoạt động provisional trong vài giây, bảo toàn phiên final theo event time, và không để record kế tiếp vượt record bị từ chối của cùng shipment. Chưa thể đổi công nghệ trong tuần này. Hãy chọn thiết kế cho từng ranh giới."
        ),
        "hints": [
            vi("Mỗi kết quả cần định nghĩa khóa và thời điểm có thẩm quyền."),
            vi("Dữ liệu đầy đủ và tiến độ event time khác với thời điểm xử lý."),
            vi("Ack, replay và kết quả nghiệp vụ là các ranh giới khác nhau."),
        ],
        "requirements": [
            [vi("Ngày"), vi("2026-11-15")],
            [vi("Đơn hàng"), vi("1.200; category tại lúc đặt")],
            [vi("Join"), vi("10 phút; watermark delay 20 phút")],
            [vi("Aggregation"), vi("20 triệu dòng; một dòng/store")],
            [vi("Phiên"), vi("2.000 events/s; gap 20 phút")],
            [vi("Shipment"), vi("60.000 record/10 phút; thứ tự theo key")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Thời điểm tham chiếu"),
                "points": 20,
                "prompt": vi(
                    "Ngày 15/11/2026, báo cáo cần giữ đủ 1.200 đơn, category tại lúc đặt và tái tạo revision đã công bố. p7 đổi nhóm lúc 10:00, o17 đặt 09:00 nhưng đến lúc 11:00. Kho lưu lịch sử không chồng lấn và các phiên bản đã phát hành. Các đơn chưa có tham chiếu vẫn phải xuất hiện để đối soát; một lần hiệu chỉnh sau đó không được làm mất khả năng đọc revision cũ. Chọn hợp đồng đọc."
                ),
                "options": [
                    opt(
                        "Join theo order_time và khoảng hiệu lực, lưu phiên bản tham chiếu từng revision, giữ đơn thiếu match để đối soát.",
                        "Đáp ứng lịch sử, cardinality và replay.",
                    ),
                    opt(
                        "Join theo received_at và khoảng hiệu lực, lưu phiên bản tham chiếu từng revision, giữ đơn thiếu match để đối soát.",
                        "Sai thời điểm nghiệp vụ.",
                    ),
                    opt(
                        "Join theo order_time và khoảng hiệu lực, luôn đọc phiên bản tham chiếu mới nhất khi replay và giữ đơn thiếu match.",
                        "Không tái tạo revision cũ.",
                    ),
                    opt(
                        "Join theo order_time và khoảng hiệu lực, lưu phiên bản tham chiếu từng revision, chỉ công bố đơn có match hợp lệ.",
                        "Có thể làm thiếu đơn.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Ghép hai luồng"),
                "points": 20,
                "prompt": vi(
                    "Ngày 15/11/2026, o17 lúc 09:00, p17 lúc 09:06 nhưng nhận 09:14. Spark 3.5.6 chỉ cần các cặp hợp lệ, không cần kết quả outer; nghiệp vụ giới hạn thanh toán trong mười phút, watermark delay 20 phút được chấp nhận và raw còn giữ. State phải có cơ sở thu hồi vì job chạy liên tục nhiều ngày, trong khi các cặp quá muộn được phép hiệu chỉnh ở đường khác. Chọn điều kiện join."
                ),
                "options": [
                    opt(
                        "Ghép theo mã đơn và khoảng mười phút, không dùng watermark để tránh bỏ dữ liệu; giữ raw cho correction.",
                        "Thiếu tiến độ event time phục vụ dọn state.",
                    ),
                    opt(
                        "Ghép theo mã đơn và khoảng mười phút, watermark 20 phút hai phía; đối soát ngoài hạn từ raw.",
                        "Đúng cả horizon và tiến độ.",
                    ),
                    opt(
                        "Ghép theo mã đơn và khoảng 20 phút, watermark mười phút hai phía; đối soát ngoài hạn từ raw.",
                        "Đổi quy tắc nghiệp vụ và lateness.",
                    ),
                    opt(
                        "Ghép theo mã đơn và watermark 20 phút hai phía, bỏ giới hạn khoảng thời gian để không mất match.",
                        "Không giới hạn được các match sai về thời gian.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Kết quả tổng hợp"),
                "points": 20,
                "prompt": vi(
                    "Báo cáo ngày 15/11/2026 của s7 gồm 100 đơn tổng 1.000 ở A và 10 đơn tổng 500 ở B, trong tập 20 triệu dòng. Cần một dòng mỗi store với sum, count và mean chính xác. Ngân sách mạng không cho shuffle toàn bộ record chi tiết; physical plan đã xác nhận có thể giảm đầu vào thành thống kê nhỏ trước trao đổi. Các dòng không lặp và amount không NULL. Chọn cách biểu diễn trung gian."
                ),
                "options": [
                    opt(
                        "Giữ sum và mean từng partition; cộng sum theo store và lấy trung bình của các mean để ra KPI.",
                        "Mean không có trọng số.",
                    ),
                    opt(
                        "Giữ sum và count từng partition; xuất mỗi partition một dòng cuối, consumer đọc dòng có count lớn nhất.",
                        "Bỏ một phần đóng góp.",
                    ),
                    opt(
                        "Giữ sum và count theo store từng partition, hợp nhất theo store rồi tính mean từ tổng và count chung.",
                        "Đúng phép merge.",
                    ),
                    opt(
                        "Giữ toàn bộ amount và order_id, shuffle mọi đơn theo store rồi tính sum, count và mean từ raw.",
                        "Kết quả đúng nhưng vượt ngân sách trao đổi raw.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Phiên và revision"),
                "points": 20,
                "prompt": vi(
                    "Luồng click ngày 15/11/2026 có 2.000 sự kiện mỗi giây và dùng Spark 3.5.6 session window, gap 20 phút, watermark delay 40 phút. u7 có e1 lúc 09:00, e3 lúc 09:32, rồi e2 lúc 09:16 đến khi watermark vẫn ở 09:10. Dashboard cần provisional trong vài giây, final theo event time và reader cho phép revision. Không thể chuyển engine hoặc thay chính sách lateness trong tuần. Chọn cách công bố."
                ),
                "options": [
                    opt(
                        "Dùng append với watermark 40 phút cho final, dùng luồng provisional riêng nhưng chỉ thêm dòng khi hai phiên hợp nhất.",
                        "Không thay được hai kết quả cũ.",
                    ),
                    opt(
                        "Dùng session window Update mode cho provisional, append cho final và đối soát revision tại sink.",
                        "Update mode không được hỗ trợ.",
                    ),
                    opt(
                        "Dùng append cho final, giảm watermark còn vài giây và sử dụng final làm dữ liệu provisional cho dashboard.",
                        "Phá hợp đồng final và lateness.",
                    ),
                    opt(
                        "Dùng append cho final theo tiến độ event time, đường provisional có revision thay thế các phiên đã hợp nhất.",
                        "Đúng ranh giới tạm thời và chính thức.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Thứ tự và replay"),
                "points": 20,
                "prompt": vi(
                    "Ngày 15/11/2026, job phải chuyển 60.000 record trong mười phút bằng Kinesis bulk có partial success. A1, B1, C1 là lượt đầu; A1/C1 thành công, B1 bị từ chối rõ. Bộ gửi không được gửi B2 khi B1 chưa được xác nhận. Đích chỉ cần trạng thái nghiệp vụ đúng theo shipment, cho phép bản sao vật lý do timeout; consumer có thể lưu sequence bền vững và cập nhật cùng tác động nghiệp vụ. Chọn thiết kế."
                ),
                "options": [
                    opt(
                        "Mỗi lượt tối đa một record mỗi khóa, retry riêng B1 trước B2; consumer kiểm tra sequence và lưu tiến độ cùng tác động.",
                        "Đúng với phạm vi lỗi và trạng thái logic.",
                    ),
                    opt(
                        "Mỗi lượt tối đa một record mỗi khóa, retry riêng B1 trước B2; consumer bỏ mọi sequence nhỏ hơn số lớn nhất thấy.",
                        "Có thể bỏ qua gap.",
                    ),
                    opt(
                        "Gửi A1,A2,A3 trong cùng lượt; retry record lỗi theo sequence, consumer lưu tiến độ nguyên tử cùng tác động nghiệp vụ.",
                        "Có thể gửi successor trước khi predecessor thành công, trái hợp đồng phía gửi của case.",
                    ),
                    opt(
                        "Mỗi lượt tối đa một record mỗi khóa, retry riêng B1 trước B2; consumer ghi tiến độ sau khi cập nhật nghiệp vụ ở giao dịch riêng.",
                        "Crash giữa hai bước có thể áp dụng lại.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Từng bước kiểm tra một bất biến: phiên bản tham chiếu, khoảng ghép, thống kê hợp nhất, khả năng sửa phiên và thứ tự theo khóa. Khi phối hợp chúng, không thể dùng thành công của một tầng để chứng minh tầng khác đúng. Dữ liệu provisional phải có quy tắc thay thế, còn final cần điều kiện đầy đủ đã thống nhất. Tiến độ của bộ gửi phải phối hợp với cơ chế chống lặp của consumer để bảo vệ tác động nghiệp vụ."
        ),
        "tradeoff": vi(
            "Giữ lịch sử, state và cơ chế đối soát làm tăng chi phí nhưng bảo vệ tính đúng qua retry và dữ liệu muộn."
        ),
        "changes_when": vi(
            "Nếu bắt buộc thứ tự vật lý không bản sao hoặc final tức thời, phải thay đổi hợp đồng hoặc khả năng của hệ thống."
        ),
        "follow_up": vi(
            "Bạn lập fault matrix cho lỗi tại từng ranh giới commit và publication như thế nào?"
        ),
        "spoken": vi(
            "Tôi bắt đầu từ ý nghĩa và khóa của từng đầu ra. Tôi giữ phiên bản tham chiếu, đặt giới hạn join theo nghiệp vụ và hợp nhất đúng các thống kê trung gian. Phiên provisional phải có khả năng thay thế, còn final phụ thuộc tiến độ event time. Cuối cùng tôi bảo vệ thứ tự theo từng shipment và kiểm tra sequence khi replay."
        ),
        "pitfalls": [
            vi("Đánh đồng kết quả provisional với final."),
            vi("Đánh đồng acknowledgement với exactly-once end-to-end."),
        ],
    },
]
