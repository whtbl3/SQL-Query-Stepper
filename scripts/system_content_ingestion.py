"""System Design content (spec 067): the Ingestion family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:ingestion"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Ingestion"),
        "summary": bilingual(
            "Nạp, sao chép và công bố dữ liệu đúng phạm vi, đúng phiên bản và đúng thời điểm.",
            "Load, replicate and publish data with explicit scope, version and readiness boundaries.",
        ),
        "reading": bilingual(
            """Xét hệ thống bán lẻ ngày 15/11/2026. Lúc 06:00, kho dữ liệu bắt đầu tính doanh thu. Một file của nhà cung cấp chưa tới, bảng đơn hàng đã thay đổi trong lúc đọc, còn bản sao dùng cho kiểm thử chứa thông tin khách hàng thật. Ba vấn đề này không thể giải quyết bằng cách tăng số executor hoặc chạy lại toàn bộ pipeline. Chúng liên quan đến phạm vi cần nạp, nội dung được phép di chuyển và điều kiện công bố dữ liệu.

## Chọn phạm vi nạp
Nếu bảng nhỏ, nguồn cho phép đọc nhất quán và người dùng chỉ cần trạng thái hiện tại, Full Loader giảm số trạng thái cần quản lý. Nếu bảng lớn nhưng có dấu thay đổi đáng tin cậy, Incremental Loader giảm lượng dữ liệu phải đọc; cần xác định cách xử lý các bản ghi bị xóa và những thay đổi đến sau khi chốt mốc. Nếu phải nhận cả thay đổi của hàng đã tồn tại lẫn thao tác xóa với độ trễ thấp, Change Data Capture phù hợp hơn khi nguồn có nhật ký thay đổi và chính sách giữ log đủ lâu.

## Sao chép dữ liệu
Khi hai môi trường cần cùng một bản dữ liệu được phép chia sẻ, Passthrough Replicator giữ nội dung nguồn thay vì gọi lại nguồn bên ngoài. Nếu môi trường nhận không được phép chứa một số trường, Transformation Replicator đặt ranh giới chuyển đổi trước khi dữ liệu vượt sang môi trường đó. Cả hai cần xác định phiên bản nguồn và phạm vi metadata được bảo toàn.

## Tổ chức lưu trữ và thời điểm nạp
Compactor gom các file nhỏ mà không đổi tập bản ghi logic. Readiness Marker cho phép bên nhận kiểm tra một phiên bản đã hoàn tất thay vì suy đoán từ giờ chạy. External Trigger dùng thông báo từ bên ngoài để khởi động xử lý khi dữ liệu xuất hiện không đều. Một thông báo đến không tự chứng minh toàn bộ lô đã sẵn sàng; hai pattern cuối có thể kết hợp.

Các pattern này không loại trừ nhau. Một pipeline CDC có thể cần compaction, còn một job nạp toàn bộ có thể đợi marker. Khi đã biết phạm vi và thời điểm nạp, Error Management xử lý bản ghi lỗi và gián đoạn; Idempotency bảo vệ kết quả khi cùng một lần nạp được thực hiện lại.""",
            """Imagine a retail platform on November 15, 2026. Its revenue job starts at 06:00, before the supplier has delivered the final file. Meanwhile, the order table changes during extraction, and a testing environment receives a copy containing real customer contact information. Adding workers or retrying the entire workflow will not fix the underlying contracts. The team needs to define what to move, which version to move and when the result is safe to consume.

## Loading scope
A Full Loader is a reasonable starting point when the entire source fits within the extraction budget, a consistent read is available and consumers need only current state. An Incremental Loader becomes attractive when a large source exposes a reliable way to identify changed records. Its design must account for deletion and changes that become visible after a boundary has been captured. Change Data Capture is useful when committed inserts, updates and deletes must reach consumers quickly and the source provides a recoverable change log.

## Replication
If two environments need the same approved dataset, a Passthrough Replicator copies a specific source version rather than requesting fresh results from an upstream provider. A Transformation Replicator is appropriate when the destination must not receive certain fields or values. It applies the required policy before crossing the trust boundary. In either case, the team should specify whether metadata, keys, history and physical representations are part of the replication contract.

## Layout and coordination
A Compactor reduces the physical fragmentation of a dataset without changing its logical contents. A Readiness Marker tells a consumer which delivery has reached a defined completion boundary. An External Trigger initiates work in response to a notification rather than assuming that an unpredictable arrival follows a fixed schedule. A notification is not proof of completeness, so these two coordination patterns can work together.

The patterns describe separate responsibilities, not competing products. A CDC pipeline may also require compaction; a full extraction may need a readiness marker. Once loading scope and publication timing are clear, Error Management addresses malformed records and interruptions, while Idempotency addresses repeated execution. Together these concerns establish what consumers can reasonably infer from a successful ingestion run.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Phạm vi nạp", "Loading scope"),
                "items": ["full-loader", "incremental-loader", "change-data-capture"],
            },
            {
                "label": bilingual("Sao chép", "Replication"),
                "items": ["passthrough-replicator", "transformation-replicator"],
            },
            {"label": bilingual("Bố trí lưu trữ", "Storage layout"), "items": ["compactor"]},
            {
                "label": bilingual("Điều phối thời điểm", "Readiness and triggers"),
                "items": ["readiness-marker", "external-trigger"],
            },
        ],
        "sources": [
            {
                "title": "Debezium 3.0 — PostgreSQL connector",
                "url": "https://debezium.io/documentation/reference/3.0/connectors/postgresql.html",
                "note": "Snapshot và đọc thay đổi từ WAL.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark procedures",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-procedures/",
                "note": "Rewrite data files.",
            },
            {
                "title": "Amazon S3 — Event Notifications",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html",
                "note": "Thông báo sự kiện có thể được giao nhiều lần.",
            },
        ],
    },
    {
        "id": P("full-loader"),
        "kind": "pattern",
        "group": G,
        "title": vi("Full Loader"),
        "summary": bilingual(
            "Đọc toàn bộ trạng thái nguồn và thay thế một phiên bản đích hoàn chỉnh.",
            "Extract a complete source state and publish it as one replacement version.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét bảng `products` ngày 15/11/2026. PostgreSQL chứa 100.000 sản phẩm, khoảng 200 MB; dữ liệu thay đổi trong ngày nhưng kho phân tích chỉ cần ảnh chụp lúc 06:00. Bản hôm trước có 100.200 sản phẩm. Đội vận hành dành tối đa 15 phút và cho phép đọc 300 MB mỗi lần. Một job đọc đủ 100.000 dòng rồi append vào bảng đích sẽ giữ lại 100.200 dòng cũ. Báo cáo tồn kho không còn biết đâu là trạng thái hiện tại. Nếu job xóa bảng đích trước khi bắt đầu nạp, người đọc lại có thể gặp bảng trống hoặc một phần dữ liệu khi job gặp lỗi.

## Cơ chế

Full Loader lấy toàn bộ tập dữ liệu theo một điểm nhìn đã xác định, ghi vào vùng chuẩn bị và chỉ thay thế phiên bản đang phục vụ sau khi kiểm tra xong. Đích hiện tại và dữ liệu đang nạp là hai trạng thái riêng. Với bảng `products`, job đọc trong cùng một transaction `REPEATABLE READ READ ONLY` của PostgreSQL 16, tạo bản chuẩn bị `products_stage` và kiểm tra số dòng, khóa `product_id` và schema. Việc kiểm tra số dòng phải dựa trên cùng snapshot, không phải truy vấn lại nguồn sau khi transaction kết thúc.

::fig full-load-publish

Đích minh họa là PostgreSQL 16, đã có bảng `products_current` cùng ba cột, và bảng chuẩn bị chỉ chứa kết quả đã xác nhận của một lần nạp. Một writer được phép công bố. Dùng transaction sau để người đọc không phải nhìn thấy trạng thái giữa hai lệnh:

```sql
BEGIN;
DELETE FROM products_current;
INSERT INTO products_current (product_id, name, price)
SELECT product_id, name, price FROM products_stage;
COMMIT;
```

Transaction nguồn và transaction đích là hai transaction khác nhau. Cần lưu nhận dạng của lần nạp cùng kết quả ở đích để khi client không nhận được phản hồi commit, có thể kiểm tra trạng thái thay vì kết luận rằng ghi đã thất bại. Full Loader mô tả phạm vi đọc; cách công bố an toàn là quyết định bổ sung.

## Điều kiện

Bản sao phải đầy đủ theo phạm vi đã thỏa thuận. PostgreSQL 16 mặc định `READ COMMITTED`, nên nhiều câu SELECT trong một transaction thông thường vẫn có thể dùng các snapshot khác nhau. `REPEATABLE READ` giữ điểm nhìn từ câu lệnh đầu tiên không phải lệnh điều khiển transaction. Nhiều kết nối đọc độc lập không tự chia sẻ điểm nhìn đó. Nếu nguồn không cho phép giữ snapshot đủ lâu, phải có cách xuất dữ liệu nhất quán khác hoặc thương lượng lại yêu cầu. Trong ví dụ này, nguồn cho phép một kết nối đọc 200 MB trong ngân sách đã định, và staging không bị writer khác sửa.

## Hỏng ra sao

| Giờ | Trạng thái khi xóa và nạp riêng | Người đọc thấy |
|---|---|---|
| 06:00 | Đích hôm trước | 100.200 dòng |
| 06:03 | DELETE đã commit | 0 dòng |
| 06:05 | Mới ghi 40.000 dòng | 40.000 dòng |
| 06:06 | Job dừng | 40.000 dòng cho đến khi sửa |

Nếu dùng transaction thay thế, trạng thái 40.000 dòng không được công bố như một kết quả độc lập. Một lần nạp thất bại có thể khiến dữ liệu cũ bị trễ, nhưng đó là loại sai lệch khác với việc trả dữ liệu không đầy đủ. Nên hiển thị thời điểm snapshot và tuổi dữ liệu cho người đọc.

## Theo từng hệ thống

| Hệ thống | Cơ chế công bố | Điều kiện |
|---|---|---|
| PostgreSQL 16 | DELETE và INSERT cùng transaction | Một writer, staging cố định |
| Iceberg 1.9.0 + Spark | `INSERT OVERWRITE` toàn bảng ở chế độ static, không có PARTITION clause | Đúng catalog và phạm vi overwrite |

Iceberg công bố overwrite nguyên tử ở phạm vi bảng; không nên suy ra một transaction bao gồm cả bảng control độc lập. Chế độ overwrite mặc định của Spark là static nhưng cấu hình có thể đã bị đổi. Trong cả hai hệ thống, kiểm tra một bảng có đủ dòng không thay thế được kiểm tra tính đầy đủ của nguồn.

## Trade-off

Đọc 200 MB mỗi ngày phù hợp ngân sách 300 MB. Nếu bảng tăng lên 2 GB, cùng một thiết kế vượt ngân sách dù số bản ghi thay đổi rất ít. Khi nguồn có dấu thay đổi đáng tin cậy, Incremental Loader giảm công việc. Nếu phải giữ lịch sử mọi thay đổi, một ảnh chụp mỗi ngày không đủ; cân nhắc Change Data Capture. Đừng dùng append cho một bảng trạng thái hiện tại trừ khi có chủ ý giữ các phiên bản và truy vấn luôn chọn đúng phiên bản.""",
            """## The problem

Consider `products` on November 15, 2026. The PostgreSQL source holds 100,000 products, about 200 MB. Changes occur throughout the day, but analytics requires a point-in-time extract at 06:00. Yesterday's published copy contains 100,200 products. Operations allows a fifteen-minute run and a 300 MB extraction budget. Appending all 100,000 rows to yesterday's table retains obsolete records as well as duplicates. Deleting the old table contents before extraction creates a different problem: consumers can encounter an empty or partially populated result if the loader fails.

## Mechanism

A full load extracts the complete agreed scope from a defined source view, prepares a candidate version and publishes the replacement only after validation. The candidate and the currently published version are distinct states. For `products`, a single PostgreSQL 16 transaction using `REPEATABLE READ READ ONLY` supplies the extraction. The loader writes `products_stage`, checks the schema and uniqueness of `product_id`, and compares counts with the same source snapshot. A fresh count after the extraction transaction is not a valid reference if the source has changed.

::fig full-load-publish

Suppose the destination is also PostgreSQL 16. It already contains `products_current` with the three indicated columns, and the staging table contains only the validated candidate. A single publisher performs the replacement using one transaction:

```sql
BEGIN;
DELETE FROM products_current;
INSERT INTO products_current (product_id, name, price)
SELECT product_id, name, price FROM products_stage;
COMMIT;
```

A reader does not need to see the intermediate deletion as a committed state. The source and destination transactions, however, are separate. Record a load identifier with the destination result so that a lost commit response can be resolved by inspecting durable state rather than assuming failure. The pattern describes extraction scope; atomic publication is a separate design requirement that makes a current-state replica safe to read.

## Preconditions

The extraction must cover the complete agreed dataset. PostgreSQL 16 defaults to `READ COMMITTED`, under which successive queries can observe different committed snapshots. `REPEATABLE READ` establishes its snapshot at the first non-transaction-control statement. Multiple independent sessions do not automatically share that view. If extraction cannot hold a suitable snapshot, the team needs a different consistent export mechanism or must revise the consistency requirement. In this example the source permits a single reader to extract 200 MB within the budget, and no other writer modifies the staging table.

## Failure timeline

| Time | Delete and reload separately | Consumer view |
|---|---|---|
| 06:00 | Yesterday's version | 100,200 rows |
| 06:03 | Deletion committed | 0 rows |
| 06:05 | Partial load committed | 40,000 rows |
| 06:06 | Loader stops | 40,000 rows until repair |

With transactional replacement, the partial result is not published as an independent committed version. A failed extraction may leave yesterday's data available for longer than intended. That is a freshness incident, not the same failure as serving an incomplete current snapshot. Exposing source snapshot time lets consumers distinguish the two. Retrying from a stable candidate can avoid unnecessarily reading a source that has already moved forward.

## System-specific behavior

| System | Publication mechanism | Boundary |
|---|---|---|
| PostgreSQL 16 | DELETE and INSERT in one transaction | Exclusive publisher, immutable stage |
| Iceberg 1.9.0 with Spark | Whole-table `INSERT OVERWRITE` in static mode without a PARTITION clause | Correct catalog and overwrite scope |

Iceberg overwrite is atomic at table scope; it does not automatically include an independent control table in the same commit. Spark defaults to static overwrite mode, but deployments can change this setting. In either implementation, validating a row count is insufficient evidence that the source extraction was complete.

## Trade-offs

A daily 200 MB read fits the 300 MB budget. If the source grows to 2 GB, the same implementation fails that constraint even when few products change. An Incremental Loader is worth considering when a dependable change indicator exists. If consumers require every transition rather than a daily state, consider Change Data Capture. Appending complete copies is valid only for a deliberately versioned destination whose consumers select the intended version.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "READ COMMITTED mặc định; snapshot REPEATABLE READ và khả năng quan sát transaction.",
            },
            {
                "title": "PostgreSQL 16 — DELETE",
                "url": "https://www.postgresql.org/docs/16/sql-delete.html",
                "note": "DELETE không WHERE xóa mọi dòng trong bảng.",
            },
            {
                "title": "PostgreSQL 16 — INSERT",
                "url": "https://www.postgresql.org/docs/16/sql-insert.html",
                "note": "Cú pháp INSERT INTO SELECT.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark Writes",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-writes/",
                "note": "Atomic overwrite; static mode mặc định và phạm vi khi thiếu PARTITION.",
            },
        ],
    },
    {
        "id": P("incremental-loader"),
        "kind": "pattern",
        "group": G,
        "title": vi("Incremental Loader"),
        "summary": bilingual(
            "Chỉ nạp phần thay đổi giữa hai mốc có thể phục hồi.",
            "Load changes between recoverable progress boundaries rather than rereading the full source.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét bảng `inventory` ngày 15/11/2026: 50 triệu dòng, 100 GB, khoảng 40.000 dòng thay đổi mỗi giờ. Job chạy hàng giờ và chỉ được đọc 2 GB. Nguồn cho phép đọc theo index `updated_at, item_id`; mỗi lần cập nhật đều ghi `updated_at`, nhưng transaction có thể mở đến 5 phút và timestamp được gán trước commit. Không có yêu cầu giữ mọi trạng thái trung gian; kho chỉ cần trạng thái hiện tại. Nếu job lấy các dòng có `updated_at > last_seen` rồi lưu timestamp lớn nhất, nó có thể bỏ qua dòng mang timestamp cũ hơn nhưng commit muộn.

## Cơ chế

Incremental Loader chia việc nạp thành những khoảng thay đổi. Trong ví dụ này, job lưu mốc trên của lần thành công, chọn một mốc trên mới trước khi đọc, rồi đọc lại một đoạn chồng lấn 10 phút. Nguồn dùng cùng một đồng hồ UTC với ứng dụng, không cho phép sửa lùi timestamp, transaction có giới hạn 5 phút và sai số đồng hồ được kiểm soát trong khoảng chồng lấn. Đây là hợp đồng của ví dụ, không phải đảm bảo mặc định của PostgreSQL. Mốc tiến độ đại diện cho phạm vi đã đọc và công bố, không phải thời điểm job kết thúc.

::fig incremental-boundary

Giả sử lần trước chốt mốc 06:00. Lần tiếp theo chốt 07:00 và đọc từ 05:50 tới trước 07:00 bằng một snapshot. `item_id` 81 được cập nhật lúc 05:58, commit lúc 06:03; lần trước không thấy nhưng lần này có thể đọc được. Với phiên bản `source_version` tăng theo từng khóa và không tái sử dụng, đích có thể bỏ qua thay đổi cũ hơn. Bảng stage đã có tối đa một bản ghi mới nhất mỗi khóa; đích PostgreSQL có unique constraint trên `item_id`. Ví dụ chỉ thể hiện phần ghi:

```sql
INSERT INTO inventory_current (item_id, quantity, source_version)
SELECT item_id, quantity, source_version FROM inventory_stage
ON CONFLICT (item_id) DO UPDATE
SET quantity = EXCLUDED.quantity,
    source_version = EXCLUDED.source_version
WHERE EXCLUDED.source_version > inventory_current.source_version;
```

Chỉ cập nhật mốc sau khi ghi đích thành công, tốt hơn nếu mốc nằm trong cùng transaction đích. Nếu mất kết nối trước khi xác nhận commit, đọc lại bảng control hoặc lặp phạm vi một cách an toàn. `updated_at` dùng để tìm dòng cần đọc; `source_version` dùng để tránh áp dụng trạng thái cũ. Hai nhiệm vụ khác nhau.

## Điều kiện

Đọc chồng lấn chỉ đúng khi có giới hạn độ trễ và mọi thay đổi đều để lại dấu vết trong bảng. Mười phút không phải giá trị phổ quát. Nếu có transaction dài hơn, timestamp bị sửa lùi hoặc dữ liệu được xóa vật lý, job có thể bỏ sót. Trong hợp đồng hiện tại xóa được biểu diễn bằng `is_deleted`; ví dụ SQL trên dành cho dòng không xóa, còn nhánh xóa phải áp dụng cùng quy tắc version và giữ tombstone hoặc version cuối để replay không hồi sinh bản ghi. Nếu chỉ cần append dữ liệu bất biến, cursor ổn định có thể đơn giản hơn; khi chia trang theo timestamp, cần thêm khóa phụ để không bỏ qua dòng cùng timestamp. PostgreSQL hỗ trợ so sánh tuple theo thứ tự trái sang phải; các thành phần cursor phải không NULL.

## Hỏng ra sao

| Giờ | Cách chỉ đọc sau mốc | Người đọc thấy |
|---|---|---|
| 05:58 | Update item 81, chưa commit | Số lượng cũ |
| 06:00 | Đọc và lưu mốc 06:00 | Số lượng cũ |
| 06:03 | Update commit | Đích chưa đổi |
| 07:00 | Đọc `updated_at > 06:00` | Bỏ sót item 81 |

## Theo từng hệ thống

| Công cụ | Cơ chế | Giới hạn |
|---|---|---|
| PostgreSQL 16 | So sánh tuple; `ON CONFLICT` | Unique key; kiểm soát thứ tự version |
| Iceberg 1.9.0 + Spark | `MERGE INTO` | Cần Spark extensions; mỗi dòng đích chỉ được khớp một dòng cập nhật |

Không nên coi `MERGE` là cơ chế tự khám phá các dòng nguồn bị xóa. Nó chỉ áp dụng dữ liệu đầu vào mà job đã tìm được.

## Trade-off

Phần đọc chồng lấn tăng I/O nhưng làm cho transaction commit muộn trong giới hạn không bị bỏ qua. Cần đo dung lượng theo cả phần chồng lấn và backfill để không vượt 2 GB. Nếu nguồn không thể bảo đảm timestamp và không có tombstone, chuyển sang Change Data Capture hoặc đối soát toàn bảng định kỳ. Với nguồn nhỏ, Full Loader có thể ít rủi ro hơn việc quản lý nhiều mốc tiến độ.""",
            """## The problem

On November 15, 2026, the `inventory` table contains fifty million rows, around 100 GB. Approximately 40,000 rows change each hour. An hourly ingestion job has a 2 GB read budget. The source offers an index on `updated_at, item_id`, and every update assigns `updated_at`. Transactions can remain open for up to five minutes, and the timestamp is assigned before commit. The warehouse needs current state rather than every intermediate transition. A query that reads only rows whose timestamp is greater than the last observed timestamp can miss a change that becomes visible after that boundary was recorded.

## Mechanism

An incremental load divides extraction into recoverable ranges. Here the job stores the upper boundary of the last published run, captures the next upper boundary before extraction, and rereads ten minutes of overlap. The source contract uses a shared UTC clock, disallows backdated change timestamps, limits transaction duration to five minutes and bounds clock error within the overlap. These are application constraints, not defaults supplied by PostgreSQL. The cursor means that a defined range was processed and published; it is not simply the wall-clock time when a job finished.

::fig incremental-boundary

Suppose the previous boundary was 06:00. The next run captures 07:00 and reads from 05:50 inclusive to 07:00 exclusive using a consistent snapshot. Item 81 was updated at 05:58 and committed at 06:03. It was invisible to the first read but becomes eligible in the overlap. A separate `source_version` increases for each key and is never reused. This allows the destination to reject a replay of an older state. The stage contains at most one latest row per key; the PostgreSQL destination has a unique constraint on `item_id`. For non-deletion rows the write can be expressed as:

```sql
INSERT INTO inventory_current (item_id, quantity, source_version)
SELECT item_id, quantity, source_version FROM inventory_stage
ON CONFLICT (item_id) DO UPDATE
SET quantity = EXCLUDED.quantity,
    source_version = EXCLUDED.source_version
WHERE EXCLUDED.source_version > inventory_current.source_version;
```

Advance the cursor only after the destination write succeeds, preferably in the same destination transaction. If the commit response is lost, inspect the durable control state or repeat the range safely. The timestamp identifies candidates; the version protects application order. They serve different purposes.

## Preconditions

Overlap works only under a bounded visibility delay and a reliable change marker. Ten minutes is not a universal safe interval. Long-running transactions, backdated timestamps and physical deletions may defeat the design. Here a deletion is represented by `is_deleted`; deletion processing must obey the same version rule and retain a tombstone or the last applied version to prevent resurrection. The SQL above covers only non-deletion rows. For immutable append-only data a stable cursor can be simpler. When paging by timestamps, include a tie-breaker so rows with equal timestamps are not skipped. PostgreSQL supports lexicographic row comparisons; cursor components should be non-null.

## Failure timeline

| Time | Strict cursor without overlap | Consumer view |
|---|---|---|
| 05:58 | Item 81 updated, uncommitted | Old quantity |
| 06:00 | Read and save boundary | Old quantity |
| 06:03 | Update commits | No destination change |
| 07:00 | Read timestamps after 06:00 | Item 81 missed |

## System-specific behavior

| Tool | Mechanism | Boundary |
|---|---|---|
| PostgreSQL 16 | Row comparison and `ON CONFLICT` | Unique key and version ordering |
| Iceberg 1.9.0 with Spark | `MERGE INTO` | Spark extensions; at most one updating source match per target row |

A merge does not discover source rows that disappeared. It can only apply the changes presented to it. This distinction matters more than the choice of write API.

## Trade-offs

Overlap increases reads but makes the bounded late-commit scenario recoverable. Measure the actual read volume including overlap and repairs against the 2 GB budget. If reliable timestamp and deletion contracts cannot be established, consider Change Data Capture or periodic full reconciliation. For small sources, a Full Loader may be safer than maintaining complex progress state. A narrower cursor can reduce cost, but only if its correctness conditions are preserved.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Row and Array Comparisons",
                "url": "https://www.postgresql.org/docs/16/functions-comparisons.html",
                "note": "So sánh tuple theo thứ tự; ảnh hưởng NULL.",
            },
            {
                "title": "PostgreSQL 16 — INSERT",
                "url": "https://www.postgresql.org/docs/16/sql-insert.html",
                "note": "ON CONFLICT DO UPDATE, điều kiện WHERE và unique index.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "Khả năng quan sát thay đổi đã commit trong snapshot.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark Writes",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-writes/",
                "note": "MERGE INTO và yêu cầu source match duy nhất.",
            },
        ],
    },
    {
        "id": P("change-data-capture"),
        "kind": "pattern",
        "group": G,
        "title": vi("Change Data Capture"),
        "summary": bilingual(
            "Khởi tạo trạng thái và tiếp nhận thay đổi từ nhật ký nguồn có thể phục hồi.",
            "Bootstrap a state replica and consume recoverable changes from the source log.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét bảng `orders` ngày 15/11/2026, gồm 8 triệu đơn hàng trong PostgreSQL 16. Mỗi phút có khoảng 500 lần thêm, sửa hoặc xóa. Bộ phận chăm sóc khách hàng cần bản sao trạng thái mới trong vòng 60 giây khi hệ thống hoạt động bình thường. Đội DBA không cho quét 8 triệu dòng mỗi phút và ứng dụng xóa vật lý các đơn thử nghiệm. Nếu chỉ truy vấn `updated_at`, những đơn bị xóa giữa hai lần đọc sẽ không xuất hiện trong kết quả. Nếu cần biết cả hai lần sửa liên tiếp của một đơn, bảng hiện tại cũng không đủ thông tin.

## Cơ chế

Change Data Capture (CDC) đưa thay đổi từ nguồn sang một luồng có thể tiếp tục đọc. Trong ví dụ, Debezium 3.0 đọc thay đổi của PostgreSQL bằng logical decoding qua `pgoutput`, rồi đưa sự kiện tới Kafka. Nguồn đã có khóa chính `order_id`; các cột minh họa không chứa giá trị TOAST lớn. Một lần khởi tạo phải kết hợp trạng thái ban đầu và điểm bắt đầu đọc log sao cho không bỏ khoảng thay đổi ở giữa. Chế độ `snapshot.mode=initial` là mặc định của connector, thực hiện snapshot ban đầu khi chưa có offset phù hợp, sau đó tiếp tục từ vị trí log đã xác định. Không tự ghép một bản export tùy ý với một LSN lấy sau đó.

::fig cdc-bootstrap

Đơn 42 có trạng thái `NEW` trong snapshot. Lúc 06:01 nó chuyển thành `PAID`; 06:02 nó bị xóa. Sau khi áp dụng sự kiện snapshot và các thay đổi theo thứ tự thích hợp của khóa, đích không còn đơn 42. Sự kiện đọc snapshot, insert, update và delete có thể phân biệt qua trường `op` của Debezium (`r`, `c`, `u`, `d`). Delete event mang thông tin cần thiết để nhận ra bản ghi bị xóa; tombstone có value null là một loại bản ghi riêng, không phải một lần xóa nghiệp vụ thứ hai.

Đích `orders_current` giữ khóa `order_id` và vị trí đã áp dụng. Thiết kế chỉ có một thứ tự đọc cho mỗi khóa; nếu đọc lại, consumer không được cho thay đổi cũ ghi đè trạng thái mới. Vị trí áp dụng và trạng thái đích phải được lưu cùng transaction nếu dùng cơ sở dữ liệu hỗ trợ. Lưu dấu xóa để phát lại một update cũ không làm đơn đã xóa xuất hiện trở lại. Không coi LSN đơn lẻ là một ID duy nhất của mọi sự kiện nếu chưa chứng minh được điều đó; chọn nhận dạng theo hợp đồng nguồn, hoặc topic/partition/offset cho lần đọc cùng log Kafka và xử lý cả khả năng connector phát sinh bản sao mới.

## Điều kiện

Logical decoding, replication slot, publication và quyền đọc phải được cấu hình đúng. `REPLICA IDENTITY DEFAULT` thường chỉ cho biết khóa chính ở phần before đối với update và delete, không phải toàn bộ giá trị cũ. Nếu cần ảnh trước đầy đủ, đánh giá `REPLICA IDENTITY FULL` cùng chi phí WAL. Giữ WAL đủ lâu để connector phục hồi; theo dõi `restart_lsn` và `confirmed_flush_lsn` qua `pg_replication_slots`. Slot không thay thế chính sách dung lượng đĩa. Cần xác định điều gì xảy ra nếu log cần đọc không còn.

## Hỏng ra sao

| Giờ | Nếu snapshot và stream không nối đúng | Người đọc thấy |
|---|---|---|
| 06:00 | Snapshot có order 42 = NEW | NEW |
| 06:01 | Update PAID trong lúc export | NEW |
| 06:02 | DELETE xảy ra trước khi bắt đầu log | NEW |
| 06:03 | Bắt đầu từ vị trí sau DELETE | Đơn 42 tồn tại sai |

Một snapshot và luồng log khớp ranh giới giải quyết khoảng trống trên. Sự cố connector vẫn có thể tạo sự kiện lặp khi chưa ghi offset; phải thiết kế consumer chịu được việc đó. Giữ lịch sử sự kiện và phục vụ trạng thái hiện tại là hai mô hình khác nhau.

## Theo từng hệ thống

| Thành phần | Trách nhiệm | Không tự bảo đảm |
|---|---|---|
| PostgreSQL 16 | Logical replication slot theo dõi vị trí WAL | Ghi thành công tại đích |
| Debezium 3.0 | Snapshot và sự kiện thay đổi | Không lặp trong mọi sự cố |

## Trade-off

CDC tránh quét lại bảng để tìm thay đổi, nhưng thêm hạ tầng, quản lý schema, log lag và xử lý phát lại. Nếu chỉ cần trạng thái theo giờ, nguồn có tombstone và dấu thay đổi đáng tin cậy, Incremental Loader đơn giản hơn. Nếu bảng rất nhỏ, Full Loader có thể đáp ứng được yêu cầu mà không cần giữ replication slot. Độ trễ 60 giây phải đo từ commit nguồn đến khi đích phục vụ được, không chỉ đến lúc connector gửi sự kiện.""",
            """## The problem

Consider an `orders` table on November 15, 2026. PostgreSQL 16 holds eight million orders and receives roughly 500 inserts, updates and deletes per minute. Customer service needs a current-state replica within sixty seconds during normal operation. The database team will not permit a full scan every minute, and the application physically removes test orders. Polling `updated_at` cannot return rows that disappeared between polls. Nor can the current table reconstruct two successive updates to the same order if the business needs both transitions.

## Mechanism

Change Data Capture transports source changes through a recoverable stream. In this design, Debezium 3.0 uses PostgreSQL logical decoding with `pgoutput` and publishes change records to Kafka. The source has a primary key, `order_id`, and the example uses ordinary scalar columns rather than large TOAST values. Bootstrapping requires a consistent initial view and a corresponding log boundary. The connector's default `snapshot.mode=initial` performs the initial snapshot when no suitable offset has been recorded and continues streaming from the established position. An arbitrary export followed by a later log position is not an equivalent bootstrap protocol.

::fig cdc-bootstrap

Order 42 is `NEW` in the initial view. At 06:01 it becomes `PAID`; at 06:02 it is deleted. Applying the snapshot record and subsequent changes in the appropriate per-key order leaves no active order 42. Debezium distinguishes snapshot reads, creates, updates and deletes through its `op` field (`r`, `c`, `u`, `d`). A deletion record identifies the removed row. A null-valued tombstone is a separate record, not a second business deletion.

The `orders_current` destination stores the key and applied position. The design assumes an ordered application stream per key; replay must not allow an earlier change to replace a newer state. When the destination supports transactions, persist the applied progress alongside the resulting state. Retain deletion evidence so that replaying an old update cannot resurrect an order. Do not assume that a bare LSN uniquely identifies every individual event without checking the source contract. A Kafka topic, partition and offset identify a record within that log, but a connector can publish a repeated source event at a different Kafka offset. Recovery design must consider both kinds of replay.

## Preconditions

Logical decoding, the replication slot, the publication and access privileges need appropriate configuration. PostgreSQL's usual `REPLICA IDENTITY DEFAULT` setting does not provide a complete before image for updates and deletes; for a table with a primary key it identifies the old key. If complete previous values are required, evaluate `REPLICA IDENTITY FULL` and the additional logging cost. The source must retain the WAL needed for recovery. Inspect `restart_lsn` and `confirmed_flush_lsn` in `pg_replication_slots`, and monitor available disk space. A replication slot is not an unlimited retention budget. Decide explicitly how to rebootstrap if a required position is no longer recoverable.

## Failure timeline

| Time | Mismatched bootstrap boundary | Consumer view |
|---|---|---|
| 06:00 | Snapshot contains order 42 = NEW | NEW |
| 06:01 | PAID update during export | NEW |
| 06:02 | Deletion before log capture begins | NEW |
| 06:03 | Start reading after deletion | Incorrect surviving order |

A coordinated snapshot and log position close this gap. Connector failures can still repeat records when recent offsets have not been persisted. The destination must tolerate such repetition. An event history and a current-state table also have different purposes; reducing all changes to the latest value discards intermediate transitions by design.

## System boundaries

| Component | Responsibility | Not guaranteed by this component |
|---|---|---|
| PostgreSQL 16 | Track logical replication progress in WAL | Successful destination write |
| Debezium 3.0 | Snapshot and change event capture | Absence of duplicates under every failure |

## Trade-offs

CDC avoids repeatedly scanning the full table for changes but introduces connector operations, schema management, log retention and recovery complexity. If the business needs hourly state and the source has reliable change and deletion markers, an Incremental Loader may be simpler. A small source might satisfy its requirements with a Full Loader. Measure the sixty-second freshness objective from source commit to the moment the destination can serve the change, not just the time at which a connector emits an event.""",
        ),
        "sources": [
            {
                "title": "Debezium 3.0 — PostgreSQL connector",
                "url": "https://debezium.io/documentation/reference/3.0/connectors/postgresql.html",
                "note": "Snapshot, pgoutput, op, delete/tombstone, replica identity, WAL và duplicate khi crash.",
            },
            {
                "title": "PostgreSQL 16 — pg_replication_slots",
                "url": "https://www.postgresql.org/docs/16/view-pg-replication-slots.html",
                "note": "restart_lsn và confirmed_flush_lsn.",
            },
            {
                "title": "Kafka 3.9.2 — KafkaConsumer",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html",
                "note": "Offset định danh record trong partition; committed position và consumer position.",
            },
        ],
    },
    {
        "id": P("passthrough-replicator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Passthrough Replicator"),
        "summary": bilingual(
            "Sao chép một phiên bản đã xác định mà không thay đổi nội dung dữ liệu.",
            "Copy a defined source version without altering its data contents.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét dataset `shipping_rates` ngày 15/11/2026, một lô 12 file Parquet tổng cộng 600 MB được tải từ nhà cung cấp lúc 06:00. Production chạy tính phí vận chuyển bằng lô `r17`; staging cần tái hiện chính xác kết quả của lô này trước 07:00. API của nhà cung cấp có thể trả giá khác lúc 06:20. Dữ liệu đã được phép dùng ở cả hai môi trường, không chứa thông tin khách hàng. Nếu staging gọi lại API thay vì dùng bản production, cùng một bộ code có thể cho kết quả khác và đội kiểm thử không biết lỗi nằm ở dữ liệu hay thuật toán.

## Cơ chế

Passthrough Replicator sao chép dataset giữa các môi trường lưu trữ tương thích mà không thay đổi nội dung. Với ví dụ này, 12 file của `r17` được giữ bất biến trong S3; một manifest ghi danh sách object key, phiên bản hoặc đường dẫn bất biến, kích thước và checksum do bên tạo lô tính. Sao chép theo manifest, không theo toàn bộ prefix đang tiếp tục nhận file của `r18`. Tại đích, xác minh đúng 12 đối tượng và checksum rồi công bố manifest đích tương ứng. Nếu checksum của một file sai, không gắn nhãn `r17` đã sẵn sàng.

::fig passthrough-version

Phạm vi bảo toàn cần được nói rõ. Ở đây yêu cầu giống từng byte của 12 file, cùng schema, cùng dữ liệu và mapping từ phiên bản nguồn sang phiên bản đích. Hợp đồng ứng dụng không yêu cầu S3 version ID ở hai bucket giống nhau; dịch vụ replication có thể bảo toàn version ID. Nếu dữ liệu được đọc rồi ghi lại bằng engine khác, thứ tự dòng hoặc cách mã hóa vật lý có thể thay đổi; khi đó chỉ nên cam kết tương đương logic nếu hợp đồng cho phép. Với một bảng có catalog và snapshot, sao chép file riêng lẻ chưa đủ để tạo một bảng có thể truy vấn: phải có cách công bố metadata đích phù hợp. Ví dụ này dùng file Parquet độc lập, không giả định sao chép tự động toàn bộ catalog.

## Điều kiện

Bên sao chép phải có quyền đọc đúng lô, ghi đúng bucket và sử dụng đường dẫn không bị lô khác ghi đè. Quyền đọc dữ liệu ở staging được phê duyệt trước. Không lấy tên file giống nhau làm bằng chứng nội dung giống nhau; checksum so sánh với manifest nguồn mới có ý nghĩa trong hợp đồng này. Nếu nhà cung cấp sửa file cùng tên, phải pin phiên bản hoặc giữ một bản bất biến trước khi copy. Nếu dùng dịch vụ replication của S3, cần hiểu phạm vi rule, yêu cầu versioning và tính bất đồng bộ; rule live không tự xử lý tất cả object đã tồn tại trước đó. S3 Batch Replication là một phương án riêng cho những object phù hợp cần sao chép lại.

## Hỏng ra sao

| Giờ | Đọc prefix đang thay đổi | Người đọc thấy |
|---|---|---|
| 06:00 | r17 gồm 12 file | Production dùng r17 |
| 06:10 | Staging đã có 8 file r17 | Chưa đủ dữ liệu |
| 06:20 | Nhà cung cấp tạo r18 | Prefix có lô mới |
| 06:25 | Job lấy 4 file từ r18 | Lô trộn, không tái hiện được |

Dùng manifest bất biến giúp xác định rõ file nào phải sao chép. Retry chỉ cần hoàn thành những object còn thiếu hoặc sai checksum. Manifest công bố cuối cùng là ranh giới đọc, không phải thời điểm file đầu tiên đến. Nếu dịch vụ tự sao chép manifest trước các file dữ liệu, bên nhận vẫn phải kiểm tra đủ danh sách trước khi mở quyền truy cập logic vào lô.

## Theo từng hệ thống

| Cách triển khai | Phạm vi | Giới hạn |
|---|---|---|
| Job copy object | Nội dung và metadata theo hợp đồng ứng dụng | Cần tự kiểm tra và công bố |
| S3 live replication | Object phù hợp với rule | Bất đồng bộ; dữ liệu có sẵn cần cơ chế riêng |

## Trade-off

Sao chép thêm 600 MB đổi lấy khả năng tái lập và giảm tải lên API nguồn. Nếu mục tiêu là kiểm thử logic chứ không cần byte-identical, có thể giữ bản dữ liệu tương đương nhỏ hơn. Nếu một trường nhạy cảm xuất hiện, không được tiếp tục copy nguyên lô chỉ vì job vốn hoạt động tốt: Transformation Replicator phù hợp với ranh giới quyền mới.""",
            """## The problem

Consider `shipping_rates` on November 15, 2026. The production pipeline acquires a delivery of twelve Parquet files totaling 600 MB at 06:00. It calculates shipping charges using release `r17`; staging needs exactly that release by 07:00 to reproduce a reported result. The supplier's API might return different prices at 06:20. Both environments are approved to hold this non-customer dataset. If staging calls the supplier again, identical application code can produce different results and the testing team cannot tell whether the discrepancy comes from the input or the calculation.

## Mechanism

A Passthrough Replicator copies a defined dataset between compatible storage environments without modifying its contents. In this example the twelve files of `r17` remain immutable in S3. A manifest records object keys, immutable paths or version references, sizes and checksums computed by the publisher. The replicator follows this manifest rather than listing a mutable prefix that may already contain `r18`. At the destination it verifies all twelve objects and their checksums before publishing a destination manifest. A missing object or a checksum mismatch prevents publication of a complete `r17`.

::fig passthrough-version

Specify the fidelity boundary. The contract here requires identical file bytes, compatible schema and a mapping from the source release to the destination release. The application contract does not require identical S3 version IDs in two buckets, although managed replication can preserve them. Reading and re-encoding a dataset with a different engine can change row order or physical representation; if that is acceptable, describe the guarantee as logical equivalence instead. A table with a catalog and snapshot metadata is a different case. Copying data files alone does not establish a queryable replica of the table: the destination needs an appropriate metadata publication mechanism. This example deliberately uses independent Parquet files rather than claiming to replicate a whole catalog.

## Preconditions

The copy process requires access to the selected source objects and permission to write the approved destination. The destination paths must not be overwritten by an unrelated release. Staging access has already been authorized for the contents. Equal file names are not evidence of equal data; compare the content checksums against the source manifest. If a supplier can replace an object under the same name, pin its version or preserve an immutable copy first. With managed S3 replication, check rule scope, versioning prerequisites and asynchronous delivery. Live replication does not automatically backfill every object that predates the rule. S3 Batch Replication can address eligible existing or previously replicated objects separately.

## Failure timeline

| Time | Copying from a mutable prefix | Consumer view |
|---|---|---|
| 06:00 | Twelve files form r17 | Production uses r17 |
| 06:10 | Staging has eight r17 files | Incomplete replica |
| 06:20 | Supplier publishes r18 | New release in prefix |
| 06:25 | Four r18 files copied | Mixed, irreproducible data |

An immutable manifest identifies what remains to be copied after a failure. A retry can focus on missing objects or checksum mismatches. Publication of the validated manifest is the consumption boundary, not arrival of the first file. If an infrastructure replication service happens to copy the manifest before its data objects, the consumer must still validate membership before exposing the release as usable. This is an application-level protocol rather than an assumption about cross-object arrival order.

## Implementation boundaries

| Implementation | Scope | Limitation |
|---|---|---|
| Object copy job | Contents and selected metadata under application contract | Validation and publication are explicit responsibilities |
| S3 live replication | Objects matching replication configuration | Asynchronous; existing objects require separate handling |

## Trade-offs

Copying 600 MB buys reproducibility and avoids another request to the external provider. If the test requires only logically equivalent input, a smaller representative dataset might be sufficient. When the data begins to include restricted attributes, the existing copy mechanism is no longer justified merely because it worked before. A Transformation Replicator can enforce the new boundary, at the cost of giving up exact source fidelity.""",
        ),
        "sources": [
            {
                "title": "Amazon S3 — Replicating objects within and across Regions",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html",
                "note": "Live replication, Batch Replication, tính bất đồng bộ và versioning.",
            },
            {
                "title": "Amazon S3 — What does Amazon S3 replicate?",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-what-is-isnot-replicated.html",
                "note": "Phạm vi object và metadata theo cấu hình.",
            },
            {
                "title": "Amazon S3 — Requirements and considerations for replication",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html",
                "note": "Versioning cả hai bucket, quyền replication.",
            },
        ],
    },
    {
        "id": P("transformation-replicator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Transformation Replicator"),
        "summary": bilingual(
            "Sao chép dữ liệu có chuyển đổi theo hợp đồng của môi trường nhận.",
            "Replicate data through a transformation that enforces the destination contract.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét bảng `customers` ngày 15/11/2026. Production có 1 triệu khách hàng với `customer_id`, `email`, `phone`, `region` và `status`. Staging cần đủ 1 triệu dòng để kiểm tra join với bảng đơn hàng, nhưng không được nhận email, số điện thoại hoặc ID khách hàng gốc. Quy định cho phép giữ region và status; cần giữ quan hệ giữa khách hàng và đơn hàng qua một khóa thay thế ổn định trong đợt kiểm thử. Dùng dữ liệu tự sinh không tái hiện được phân bố region và status hiện tại. Copy toàn bảng rồi xóa cột ở staging lại vi phạm yêu cầu ngay khi bản gốc tới bucket nhận.

## Cơ chế

Transformation Replicator thực hiện chuyển đổi trước khi dữ liệu vượt qua ranh giới giữa môi trường nguồn và môi trường đích. Job chạy trong vùng tin cậy của production, đọc cùng phiên bản của `customers` và `orders` cần kiểm thử. Một bảng mapping `customer_tokens` được tạo và bảo vệ trong vùng này, với quan hệ một-một giữa `customer_id` và `customer_token` trong phạm vi phiên bản chính sách. Token được cấp bởi dịch vụ hoặc quy trình đã được phê duyệt, không được suy trực tiếp từ ID tuần tự. Cả hai bảng sử dụng cùng mapping. Chỉ các cột được cho phép mới đi qua ranh giới.

::fig transformed-replica

Ví dụ SQL chạy trong vùng production. Mapping đã được kiểm tra không thiếu khóa, không trùng token và chỉ có một dòng mỗi khách hàng. Đầu ra của truy vấn là dữ liệu chuẩn bị để xuất, không phải lệnh sao chép:

```sql
SELECT t.customer_token, c.region, c.status
FROM customers AS c
JOIN customer_tokens AS t ON c.customer_id = t.customer_id;
```

Áp dụng cùng mapping cho khóa ngoại của `orders`. Kiểm tra đủ 1 triệu dòng, tính duy nhất của token, số dòng join không khớp và schema đầu ra. Các cột mới không tự được đưa vào bản sao. Job ghi một candidate trong vùng kiểm soát, kiểm tra quyền và nội dung rồi mới chuyển dữ liệu đã biến đổi sang staging. Nếu bảng mapping thiếu dòng, truy vấn inner join có thể làm mất khách hàng; phải phát hiện điều đó trước khi xuất thay vì chỉ đếm dòng ở staging sau khi chuyển.

## Điều kiện

Khóa thay thế phải ổn định trong phạm vi các bảng và lần chạy cần đối chiếu. Khi đổi mapping hoặc policy, gắn phiên bản cho cả lô; không trộn hai phiên bản giữa các bảng. Việc thay ID bằng token không tự làm dữ liệu trở thành anonymous: region, status và các thuộc tính khác có thể kết hợp để nhận dạng. Đây là thiết kế theo giả định đã có phê duyệt cho bộ trường này, không phải kết luận pháp lý. Mapping, log và file lỗi cũng có thể chứa dữ liệu hạn chế, nên chúng không được xuất sang staging. Cần kiểm tra cả các trường lồng nhau nếu schema sau này có struct hoặc JSON; cách chọn cột minh họa chỉ áp dụng schema phẳng hiện tại.

## Hỏng ra sao

| Giờ | Nếu copy rồi mới lọc | Người đọc thấy |
|---|---|---|
| 06:00 | Đọc 1 triệu khách hàng | Chưa có lô mới |
| 06:10 | File nguyên gốc tới staging | Email và phone lộ ra |
| 06:12 | Job chuyển đổi thất bại | Bản gốc vẫn tồn tại |
| 06:20 | Xóa cột ở staging | Vi phạm trước đó không được hoàn tác |

## Theo từng hệ thống

PostgreSQL 16 có thể thực hiện phép chiếu và join trong truy vấn. Với Spark SQL 3.5.6, cũng có thể dùng phép chiếu rõ tên cột và join mapping trước khi ghi; lựa chọn engine không thay thế việc kiểm soát quyền. Ví dụ không dùng hash trực tiếp của ID làm token vì chưa chứng minh được khả năng chống suy đoán trong mô hình đe dọa này. Ví dụ không chọn thuật toán bảo mật cụ thể vì chưa có yêu cầu về mô hình đe dọa và quản lý khóa.

## Trade-off

Bản sao đã chuyển đổi giúp kiểm thử phân bố và quan hệ dữ liệu nhưng không còn dùng được để kiểm tra lỗi đặc thù của email hoặc phone thật. Cần quản lý mapping, phiên bản chính sách và chi phí kiểm tra. Nếu dataset không có hạn chế và cần bản sao nguyên vẹn, Passthrough Replicator đơn giản hơn. Nếu chỉ cần một số trường tổng hợp, có thể cung cấp dataset tổng hợp thay vì sao chép từng khách hàng.""",
            """## The problem

On November 15, 2026, the production `customers` table contains one million rows with `customer_id`, `email`, `phone`, `region` and `status`. Staging needs all one million customer rows to exercise joins with orders. It is prohibited from receiving email addresses, telephone numbers or original customer identifiers. The approved policy permits region and status, and the test requires a stable replacement key linking customers and orders within a release. Synthetic data does not reproduce the current distribution of these attributes. Copying raw data and removing restricted columns in staging is already a policy violation as soon as the unmodified copy arrives.

## Mechanism

A Transformation Replicator changes the dataset before it crosses the destination's trust boundary. The job runs in a controlled production environment and reads compatible versions of `customers` and `orders`. A protected `customer_tokens` mapping associates each source customer with exactly one replacement token under a given policy version. Tokens come from an approved provisioning process rather than a predictable transformation of sequential IDs. Both tables use the same mapping, and only approved columns cross into staging.

::fig transformed-replica

The following query runs inside the trusted environment. The mapping has been checked for complete coverage and unique source and replacement keys. This query produces the customer candidate; it is not an export operation by itself.

```sql
SELECT t.customer_token, c.region, c.status
FROM customers AS c
JOIN customer_tokens AS t ON c.customer_id = t.customer_id;
```

Apply the same mapping to the foreign key in `orders`. Validate that the customer candidate still contains one million rows, that tokens are unique, that the intended order joins are preserved and that the output schema contains only permitted fields. Newly introduced columns do not automatically enter the replica. Build and inspect the candidate within the controlled environment before transferring it. An incomplete mapping can silently reduce the output of an inner join, so coverage validation must happen before publication, not merely as a post-export count check.

## Preconditions

Replacement keys must remain stable across all tables and retries that belong to a compatible test release. When the mapping or policy changes, label the release with its version and avoid mixing tables built under different mappings. Tokenization does not by itself make a dataset anonymous: combinations of retained attributes can still enable identification. This scenario assumes explicit approval of the retained fields; it makes no legal determination about the resulting dataset. Mapping tables, logs and exception files may contain restricted information and must stay within the appropriate boundary. A future nested schema also requires inspection of nested fields; the example's explicit projection addresses the flat schema that is currently specified.

## Failure timeline

| Time | Copy first, transform later | Consumer view |
|---|---|---|
| 06:00 | Read one million customers | Previous release |
| 06:10 | Unmodified files reach staging | Email and phone exposed |
| 06:12 | Transformation fails | Restricted copy remains |
| 06:20 | Columns removed in staging | Earlier exposure not undone |

Moving transformation before transfer prevents this particular sequence, provided the job also prevents accidental transfer of intermediate results. Validation must include the data routes used on failures as well as the successful path.

## Implementation choices

PostgreSQL 16 can express the projection and mapping join in SQL. Spark SQL 3.5.6 can likewise select explicit columns and join a mapping dataset before a write. Neither engine establishes the access policy by executing a projection alone. The design avoids relying on a bare hash of the identifier because its resistance to guessing has not been established for this threat model. It does not prescribe a specific security algorithm without key-management requirements.

## Trade-offs

The transformed replica retains distributions and join relationships at the cost of exact fidelity. It cannot test issues that depend on original email or telephone values. The mapping, policy version and validation work introduce operational costs. Where the data is approved for exact replication, a Passthrough Replicator is simpler. Where testing requires only aggregate distributions, consider providing an aggregate dataset instead of one row per customer.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — SELECT",
                "url": "https://www.postgresql.org/docs/16/sql-select.html",
                "note": "Phép chiếu và JOIN trong SQL.",
            },
            {
                "title": "Spark 3.5.6 — SELECT",
                "url": "https://spark.apache.org/docs/3.5.6/sql-ref-syntax-qry-select.html",
                "note": "Projection và FROM/JOIN trong Spark SQL.",
            },
        ],
    },
    {
        "id": P("compactor"),
        "kind": "pattern",
        "group": G,
        "title": vi("Compactor"),
        "summary": bilingual(
            "Tổ chức lại các file nhỏ mà không thay đổi tập bản ghi logic.",
            "Consolidate small files without changing the logical record set.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét bảng Iceberg `delivery_events` ngày 15/11/2026, partition theo `event_date`. Partition của ngày này đã có 2.048 data file, trung bình 2 MiB, tức khoảng 4 GiB. Pipeline vẫn append dữ liệu mỗi phút vì người vận hành cần thấy sự kiện mới trong 90 giây. Báo cáo đọc toàn partition bắt đầu mất nhiều thời gian lập kế hoạch và mở file, trong khi tổng dung lượng chưa lớn. Đội vận hành không được thay đổi chu kỳ ghi và có khung bảo trì 20 phút. Tăng kích thước mỗi micro-batch bằng cách chờ lâu hơn có thể làm vi phạm yêu cầu độ trễ.

## Cơ chế

Compactor thay đổi bố trí vật lý của dữ liệu sau khi đã nạp. Đọc một nhóm file nhỏ, ghi lại tập bản ghi tương đương vào ít file hơn, rồi công bố metadata thay thế các file đã đọc bằng các file mới. Khi dùng Iceberg, phải sử dụng cơ chế rewrite hiểu được snapshot, không append các bản sao mới rồi xóa object cũ bằng script. Mục tiêu kích thước 256 MiB cho 4 GiB gợi ý khoảng 16 file nếu dung lượng sau ghi lại không đổi; đây là phép ước lượng, không phải số lượng file được Iceberg bảo đảm. Chênh lệch do compression, nhóm rewrite, partition và dữ liệu mới đến là bình thường.

::fig compact-files

Ví dụ dùng Spark có Iceberg SQL extensions, catalog `lake`, cấu hình Spark cho phép string literal trong dấu ngoặc kép, bảng `logistics.delivery_events` và cột `event_date` kiểu DATE. Thủ tục chọn các file phù hợp với predicate; predicate chọn file ứng viên chứ không cắt bỏ các bản ghi khác trong file.

```sql
CALL lake.system.rewrite_data_files(
  table => 'logistics.delivery_events',
  strategy => 'binpack',
  options => map('target-file-size-bytes', '268435456'),
  where => "event_date = DATE '2026-11-15'"
);
```

Job kiểm tra số file, byte, thời gian lập kế hoạch và kết quả đọc tại một snapshot xác định. Vì ingestion tiếp tục chạy, không thể lấy tổng số dòng trước compaction rồi yêu cầu tổng sau compaction luôn bằng đúng số đó. Cần tách append hợp lệ khỏi thay đổi do rewrite; một phép so sánh trên tập dữ liệu cố định phù hợp hơn. Chỉ chạy cleanup dựa trên chính sách giữ snapshot và khả năng phục hồi, không dựa vào việc đã nhìn thấy file mới.

## Điều kiện

Rewrite phải bảo toàn bản ghi logic và quan hệ với delete file, nếu có. Ví dụ 4 GiB là các file append-only; không suy ra rằng việc ghép các file Parquet thủ công cũng đúng khi bảng có position delete. Iceberg dùng commit và kiểm tra xung đột khi thay đổi bảng. Concurrent append không nhất thiết xung đột, nhưng rewrite hoặc update cùng file có thể khiến commit bị từ chối. Cần xử lý lỗi bằng cách lập kế hoạch lại từ trạng thái hiện tại. `partial-progress.enabled` mặc định false trong thủ tục 1.9.0; khi bật, từng nhóm có thể commit trước khi toàn job kết thúc. Mức thành công của bảo trì khi đó phải được theo dõi theo nhóm, không chỉ trạng thái cuối của job.

## Hỏng ra sao

| Giờ | Script append rồi xóa file | Người đọc thấy |
|---|---|---|
| 06:00 | 2.048 file được tham chiếu | Tập dữ liệu gốc |
| 06:05 | Append bản copy đã gom | Bản ghi xuất hiện hai lần |
| 06:06 | Script xóa object gốc | Snapshot còn tham chiếu file thiếu |
| 06:07 | Job dừng | Truy vấn có thể lỗi hoặc sai |

Thủ tục rewrite thay thế tập file trong metadata commit. Snapshot cũ vẫn có thể cần file cũ; không xóa trực tiếp theo danh sách input của job.

## Theo từng hệ thống

| Cơ chế Iceberg 1.9.0 | Tác dụng |
|---|---|
| `rewrite_data_files` | Thay bố trí vật lý data file |
| `expire_snapshots` | Hết hạn snapshot theo chính sách; có thể xóa file không còn được giữ |

Hai thao tác không đồng nghĩa. Compaction có thể làm tăng dung lượng vật lý tạm thời.

## Trade-off

Giảm file có thể giảm overhead đọc, đổi lại là chi phí đọc và ghi lại khoảng 4 GiB cùng tài nguyên compute. Đừng chạy lại mọi partition sau mỗi micro-batch. Chọn theo số file, độ nhỏ và tải truy vấn; đo hiệu quả thực tế trong khung 20 phút. Nếu tốc độ ghi cho phép gom trước khi công bố mà vẫn giữ SLA 90 giây, điều chỉnh pipeline ghi có thể giảm nhu cầu compaction về sau.""",
            """## The problem

On November 15, 2026, the Iceberg table `delivery_events` is partitioned by `event_date`. The current day's partition contains 2,048 data files averaging 2 MiB, approximately 4 GiB in total. The pipeline appends every minute because operations needs to see new events within ninety seconds. A report scanning the partition spends increasingly long on planning and opening files even though the volume of data is modest. The team cannot change the ingestion cadence and has a twenty-minute maintenance window. Simply waiting for larger ingestion batches may breach the freshness requirement.

## Mechanism

A Compactor reorganizes physical storage after ingestion. It reads a group of small files, writes an equivalent record set into fewer files and publishes metadata that replaces the input files with the new ones. For an Iceberg table, use a snapshot-aware rewrite operation rather than appending copies and deleting old objects with an independent script. A 256 MiB target for 4 GiB suggests roughly sixteen output files if encoded size is unchanged. That is an estimate, not a guaranteed output count. Compression, file grouping, partition boundaries and new arrivals affect the actual result.

::fig compact-files

Assume Spark is configured with Iceberg SQL extensions and a catalog named `lake`, with double-quoted string literals enabled; `logistics.delivery_events` has a DATE column called `event_date`. The procedure selects candidate files using its predicate. It does not discard other records within an eligible file.

```sql
CALL lake.system.rewrite_data_files(
  table => 'logistics.delivery_events',
  strategy => 'binpack',
  options => map('target-file-size-bytes', '268435456'),
  where => "event_date = DATE '2026-11-15'"
);
```

Inspect file counts, bytes, planning duration and query results at defined snapshots. Since ingestion continues, comparing raw table counts before and after maintenance is not enough to prove equivalence: legitimate appends may account for a difference. Isolate a fixed record set or distinguish append commits from maintenance changes. Physical cleanup must follow the snapshot retention and recovery policy, not merely the observation that replacement files exist.

## Preconditions

The rewrite must preserve the logical record set, including the effect of any applicable delete files. The 4 GiB example is append-only; manual concatenation of Parquet files is not a valid general solution for tables with position deletes. Iceberg validates changes during commits. Concurrent appends need not conflict with a rewrite, but concurrent operations on the same files can cause a commit to be rejected. Handle such failures by replanning against the current state. In Iceberg 1.9.0, `partial-progress.enabled` defaults to false for this procedure. When enabled, groups can commit before the complete rewrite finishes, so maintenance progress must be assessed at group level as well as job level.

## Failure timeline

| Time | Append and delete independently | Consumer view |
|---|---|---|
| 06:00 | 2,048 referenced files | Original record set |
| 06:05 | Append consolidated copies | Duplicate logical rows |
| 06:06 | Delete original objects | Snapshots reference missing files |
| 06:07 | Script stops | Queries may fail or return incorrect results |

The rewrite procedure replaces file references through a metadata commit. Old snapshots may still require the old objects; they must not be removed directly using the rewrite input list.

## System-specific operations

| Iceberg 1.9.0 procedure | Purpose |
|---|---|
| `rewrite_data_files` | Reorganize physical data files |
| `expire_snapshots` | Apply snapshot retention and potentially remove unreferenced data files |

These operations are not interchangeable. Compaction can temporarily increase physical storage use while old and new files coexist.

## Trade-offs

Fewer files can reduce read overhead, but rewriting about 4 GiB consumes I/O and compute. Avoid rewriting every partition after every micro-batch. Select candidates based on actual file sizes, counts and query demand, then measure results within the twenty-minute window. If the write pipeline can produce better-sized files while retaining the ninety-second SLA, improving its output layout may reduce future maintenance demand.""",
        ),
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Spark Procedures",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-procedures/",
                "note": "rewrite_data_files, binpack, where, target file size, partial progress mặc định false.",
            },
            {
                "title": "Iceberg 1.9.0 — Reliability",
                "url": "https://iceberg.apache.org/docs/1.9.0/reliability/",
                "note": "Atomic commits, optimistic concurrency và validation khi rewrite.",
            },
            {
                "title": "Iceberg 1.9.0 — Maintenance",
                "url": "https://iceberg.apache.org/docs/1.9.0/maintenance/",
                "note": "Small files và snapshot expiration, physical cleanup.",
            },
            {
                "title": "Spark 3.5.6 — Literals",
                "url": "https://spark.apache.org/docs/3.5.6/sql-ref-literals.html",
                "note": "String literal và cách biểu diễn predicate trong ví dụ SQL.",
            },
        ],
    },
    {
        "id": P("readiness-marker"),
        "kind": "pattern",
        "group": G,
        "title": vi("Readiness Marker"),
        "summary": bilingual(
            "Cho bên đọc một dấu hiệu kiểm chứng được rằng phiên bản dữ liệu đã hoàn tất.",
            "Expose a verifiable completion signal for a specific data version.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét lô `supplier_invoices` cho ngày 15/11/2026. Nhà cung cấp gửi 24 file, mỗi file tương ứng một giờ; báo cáo kế toán chỉ được công bố khi đủ cả lô. Lúc 06:00, 23 file đã tới. File cuối thường tới trước 06:20, nhưng có thể đến muộn hơn. Airflow chạy báo cáo lúc 06:05; SLA hoàn tất là 07:00, và job xử lý cần 20 phút. Chỉ kiểm tra prefix có file hoặc chờ một khoảng cố định không chứng minh đã đủ 24 file. Nếu bắt đầu lúc 06:05, báo cáo có thể thiếu một giờ doanh thu dù task không gặp lỗi kỹ thuật.

## Cơ chế

Readiness Marker là thông tin do bên tạo dữ liệu công bố khi một phiên bản đạt điều kiện hoàn tất. Trong ví dụ, publisher giữ file bất biến dưới đường dẫn của `batch_id`, xác nhận đủ 24 giờ, schema và checksum, rồi tạo manifest `ready.json`. Manifest chứa `batch_id`, `business_date`, `revision`, danh sách file, kích thước và checksum. Bên tiêu thụ chỉ xử lý khi thấy marker của đúng ngày và revision, đồng thời xác minh các đối tượng được liệt kê thực sự có thể đọc. Một file marker không cần mang mọi thông tin nếu có thể tham chiếu tới manifest đã được bảo vệ; một cờ rỗng chỉ đủ khi hợp đồng khác đã xác định được phạm vi.

::fig readiness-gate

Lúc 06:18 file cuối tới, 06:20 publisher hoàn thành kiểm tra và tạo marker. Airflow bắt đầu công việc lúc 06:22 và hoàn tất lúc 06:42, trong SLA. Nếu đến 06:40 vẫn chưa sẵn sàng, cần cảnh báo không còn đủ khoảng đệm cho xử lý 20 phút; không tự hạ điều kiện từ 24 file xuống 23 file chỉ để DAG có màu xanh. Marker là bằng chứng hoàn tất theo hợp đồng của publisher, không phải bằng chứng độc lập rằng mọi hóa đơn đều đúng nghiệp vụ. Các kiểm tra dữ liệu vẫn cần thiết.

## Điều kiện

Phải xác định lô và revision rõ ràng. Nếu publisher sửa file sau khi tạo marker, consumer có thể đọc bộ dữ liệu không tương ứng marker đã thấy. Vì vậy correction tạo revision mới, không thay nội dung dưới phiên bản cũ. Nếu retry tạo lại marker cho cùng revision, consumer kiểm tra trạng thái xử lý đã lưu theo `batch_id, revision`. Với nhiều consumer độc lập, trạng thái hoàn thành của một consumer không được dùng như bằng chứng các consumer còn lại đã xử lý.

Không được coi marker của lần chạy trước là dấu sẵn sàng cho lần hiện tại. Nếu marker đến qua một cơ chế sao chép bất đồng bộ, việc đọc được marker chưa đủ; kiểm tra các file ở chính môi trường nhận. Nếu số lượng file thay đổi theo hợp đồng, danh sách thành viên hoặc phạm vi cần có phải đến từ publisher, không phải quy tắc đếm cứng của consumer. Trong ví dụ này, 24 giờ là hợp đồng rõ ràng.

## Hỏng ra sao

| Giờ | Nếu marker được tạo quá sớm | Người đọc thấy |
|---|---|---|
| 06:00 | 23/24 file | Lô chưa đủ |
| 06:01 | ready.json được công bố | Lô bị hiểu là đủ |
| 06:05 | Consumer xử lý 23 file | Báo cáo thiếu một giờ |
| 06:18 | File cuối tới | Báo cáo đã công bố thiếu |

## Theo từng hệ thống

| Airflow 2.10.5 | Cơ chế | Giới hạn |
|---|---|---|
| Sensor | Chờ điều kiện, mode `reschedule` nhả worker slot giữa các lần kiểm tra | Điều kiện do sensor định nghĩa |
| Dataset scheduling | Task producer thành công mới đánh dấu dataset updated | URI không tự mô tả nội dung hoặc đủ 24 file |

Airflow có thể lên lịch sau khi producer phát tín hiệu thành công, nhưng chính producer phải đặt việc kiểm tra và công bố đúng thứ tự. Việc nhiều dataset được update không tự bảo đảm chúng cùng ngày nghiệp vụ.

## Trade-off

Marker giúp tránh polling dữ liệu phức tạp, nhưng đòi hỏi hợp đồng phiên bản, quyền tạo marker và xử lý correction. Một lịch giờ cố định vẫn có thể dùng để kiểm tra marker nếu độ trễ cho phép. Nếu nguồn xuất dữ liệu không theo lịch và cần bắt đầu ngay khi sẵn sàng, kết hợp External Trigger để giảm thời gian chờ mà vẫn giữ điều kiện hoàn tất.""",
            """## The problem

Consider the November 15, 2026 delivery of `supplier_invoices`. The supplier sends twenty-four files, one for each hour. Accounting must not publish a report until the complete delivery is available. At 06:00, twenty-three files have arrived. The final file usually arrives before 06:20, but occasionally takes longer. Airflow starts the report at 06:05, the deadline is 07:00, and processing requires twenty minutes. A nonempty prefix or a fixed waiting period does not establish that all twenty-four files exist. Running at 06:05 can produce an incomplete report even when every task succeeds technically.

## Mechanism

A Readiness Marker is a producer-owned signal that a specific dataset version has met its completion contract. In this example, the publisher keeps files immutable under a batch identifier, validates the twenty-four hourly deliveries, schema and checksums, and then publishes `ready.json`. The manifest contains `batch_id`, `business_date`, `revision`, file membership, sizes and checksums. The consumer waits for the correct business date and revision and verifies that the listed objects can be read at its own destination. A marker may point to a separate protected manifest rather than containing every detail. A zero-byte flag is sufficient only when a separate contract already identifies what it certifies.

::fig readiness-gate

The last file arrives at 06:18. Validation finishes and the marker appears at 06:20. Airflow starts processing at 06:22 and finishes at 06:42, within the SLA. If readiness has not been established by 06:40, alert that there is no processing buffer left for the twenty-minute job. Do not reduce the requirement from twenty-four files to twenty-three merely to finish before the deadline. The marker is evidence that the publisher fulfilled its declared completion protocol, not independent proof that every invoice is correct. Business-level validation remains necessary.

## Preconditions

The marker must identify a particular batch and revision. If the publisher changes an object after marking its version ready, readers can receive data that no longer matches the marker they observed. Corrections therefore create a new revision rather than altering an already published version. If retrying a publisher recreates a marker for the same revision, a consumer checks its durable processing state keyed by `batch_id, revision`. When several consumers are independent, successful processing by one is not evidence that every other consumer has finished.

A marker from an earlier run is not valid evidence for today's batch. If markers and data move through asynchronous replication, verify the file membership at the destination; receiving the marker alone is insufficient. If the file count varies by delivery, the producer must supply the expected membership or another explicit completion boundary. In this example twenty-four hours are part of the agreed delivery contract.

## Failure timeline

| Time | Marker published prematurely | Consumer view |
|---|---|---|
| 06:00 | 23 of 24 files | Incomplete delivery |
| 06:01 | ready.json published | Mistakenly treated as complete |
| 06:05 | Consumer processes 23 files | One hour missing |
| 06:18 | Last file arrives | Incomplete report already published |

## System-specific behavior

| Airflow 2.10.5 feature | Mechanism | Boundary |
|---|---|---|
| Sensor | Waits for a condition; `reschedule` releases the worker slot between checks | Condition is supplied by the sensor |
| Dataset scheduling | Successful producer task marks its dataset updated | URI does not prove membership of twenty-four files |

Airflow can schedule a consumer after a successful producer signal. The producer still has to validate and publish in the correct order. Updates to several logical datasets do not themselves prove that their business dates match.

## Trade-offs

A marker simplifies consumer coordination but requires agreement on versioning, publication permissions and corrections. A scheduled job can still check the marker when its latency is acceptable. When arrivals are unpredictable and processing must begin promptly, combine the readiness protocol with an External Trigger instead of treating the notification as a replacement for completeness checks.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — Sensors",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/sensors.html",
                "note": "Sensor, poke/reschedule.",
            },
            {
                "title": "Airflow 2.10.5 — Data-aware scheduling",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html",
                "note": "Dataset URI logic; update khi task thành công; lịch nhiều dataset.",
            },
        ],
    },
    {
        "id": P("external-trigger"),
        "kind": "pattern",
        "group": G,
        "title": vi("External Trigger"),
        "summary": bilingual(
            "Khởi động nạp theo thông báo từ nguồn, có cơ chế chống lặp và đối soát.",
            "Initiate ingestion from source notifications with duplicate handling and reconciliation.",
        ),
        "reading": bilingual(
            """## Bài toán

Xét `catalog_releases` ngày 15/11/2026. Nhà cung cấp phát hành danh mục không theo lịch, khoảng hai lần mỗi tuần. Mỗi release gồm dữ liệu và một manifest bất biến `ready.json` được tạo sau khi kiểm tra. Job xử lý cần 4 phút; mục tiêu là phục vụ phiên bản mới trong 10 phút ở điều kiện bình thường. Đội vận hành đang chạy Airflow mỗi 5 phút để quét và chuẩn bị dữ liệu dù hầu hết lần chạy không có gì mới. Chuyển sang lịch mỗi giờ tiết kiệm compute nhưng có thể bỏ lỡ mục tiêu 10 phút. Nguồn có thể gửi thông báo khi marker xuất hiện.

## Cơ chế

External Trigger dùng sự kiện từ nguồn để yêu cầu xử lý thay vì khởi chạy job nặng theo chu kỳ không liên quan đến dữ liệu. Trong ví dụ, S3 gửi thông báo object-created của marker tới SQS. Một handler đọc thông báo, xác thực bucket và key, lấy `release_id, revision` từ manifest đã kiểm tra, rồi ghi yêu cầu vào bảng `ingestion_requests` có khóa duy nhất trên cặp này. Dispatcher chuyển yêu cầu thành lần chạy Airflow với nhận dạng xác định từ cặp khóa. Đây là giao thức ứng dụng; không giả định rằng việc ghi bảng và khởi động DAG là một transaction chung.

::fig event-trigger-ledger

Release `r31`, revision 1, sẵn sàng lúc 06:00. Thông báo đến lúc 06:01 và được giao lại lúc 06:02. Handler chỉ ghi một yêu cầu logic. Nếu dispatcher dừng sau khi gửi yêu cầu khởi động nhưng chưa cập nhật bảng, lần sau kiểm tra run có cùng nhận dạng và trạng thái rồi mới quyết định gọi lại. Job vẫn phải ghi đích theo cách chịu được retry. Không đánh dấu hoàn tất chỉ vì đã gửi lệnh khởi động: chỉ ghi `SUCCEEDED` sau khi kiểm tra kết quả đã công bố. Giữ các trạng thái như `PENDING`, `SUBMITTED`, `SUCCEEDED` để có thể giải quyết phản hồi không rõ ràng.

## Điều kiện

S3 Event Notifications được thiết kế giao ít nhất một lần, có thể chậm; không coi mỗi notification là một lần phát hành mới. Thứ tự đến không nhất thiết trùng thứ tự phát sinh. Trường `sequencer` trong notification có thể dùng để so thứ tự một số sự kiện của cùng object key, không phải thứ tự toàn bộ release. Trong ví dụ, producer cung cấp `release_id` và revision có ý nghĩa nghiệp vụ; consumer không dùng timestamp nhận thông báo làm khóa. Nếu r31 revision 2 đến trước revision 1, quy tắc công bố phải ngăn phiên bản cũ thay thế phiên bản mới. Các quyền và dữ liệu từ thông báo phải được kiểm tra trước khi khởi động job.

Một lịch đối soát nhẹ định kỳ so sánh danh sách marker đã sẵn sàng với bảng yêu cầu giúp tìm release chưa được xử lý. Nó cũng giúp sửa các trường hợp cấu hình sai hoặc handler đã lỗi lâu. Tần suất đối soát là quyết định theo SLA; đường thông báo vẫn là đường chính, không hứa mọi trường hợp sự cố đều hoàn thành trong 10 phút. Phải theo dõi tuổi yêu cầu, thời gian xử lý và lỗi khởi động.

## Hỏng ra sao

| Giờ | Nếu mỗi message tạo run mới | Người đọc thấy |
|---|---|---|
| 06:00 | r31 revision 1 sẵn sàng | Bản cũ |
| 06:01 | Notification tạo run A | Đang xử lý |
| 06:02 | Notification lặp tạo run B | Hai job tranh ghi |
| 06:06 | A và B cùng append | Bản ghi bị nhân đôi nếu đích không chống lặp |

## Theo từng hệ thống

| Thành phần | Bảo đảm hoặc trách nhiệm |
|---|---|
| S3 Event Notifications | At-least-once; có thể trễ; không dùng arrival order làm business order |
| Airflow 2.10.5 | DAG run là một lần thực thi; nhiều run có thể tồn tại đồng thời |
| Bảng yêu cầu | Unique key và quy tắc retry do ứng dụng thiết kế |

## Trade-off

Dùng trigger tiết kiệm các lần khởi động không cần thiết, nhưng tăng số thành phần phải theo dõi và cần xử lý phản hồi không chắc chắn. Nếu dữ liệu xuất hiện rất đều và độ trễ chấp nhận được, lịch định kỳ kèm Readiness Marker có thể đủ. Nếu chỉ một file nhỏ cần xử lý, handler có thể làm việc trực tiếp thay vì khởi động DAG, miễn giữ được hợp đồng retry và công bố.""",
            """## The problem

On November 15, 2026, the `catalog_releases` dataset is supplied at irregular intervals, roughly twice a week. Each release contains data and an immutable `ready.json` manifest published after validation. Processing takes four minutes and the normal-operation target is to serve the new catalog within ten minutes. Airflow currently runs every five minutes to scan and prepare data, even though almost every run has no new input. Switching to an hourly schedule would reduce waste but could violate freshness. The producer can send a notification when a new marker appears.

## Mechanism

An External Trigger starts work in response to a source event rather than launching an expensive job on a schedule unrelated to arrivals. In this example S3 sends an object-created notification for the marker to SQS. A handler validates the bucket and key, reads `release_id, revision` from a verified manifest and records a request in `ingestion_requests`, which has a unique key on that pair. A dispatcher translates requests into Airflow runs using deterministic run identities derived from the pair. This is an application protocol, not a distributed transaction covering the request database and Airflow.

::fig event-trigger-ledger

Release `r31`, revision 1, becomes ready at 06:00. A notification arrives at 06:01 and is delivered again at 06:02. The handler creates one logical request. If a dispatcher crashes after requesting a run but before updating its ledger, the next attempt checks for the same run identity and its state before making another request. The job must still tolerate repeated writes. Submitting a run is not equivalent to finishing ingestion: record `SUCCEEDED` only after checking the published result. States such as `PENDING`, `SUBMITTED` and `SUCCEEDED` allow recovery after uncertain responses rather than prematurely acknowledging business completion.

## Preconditions

S3 Event Notifications are designed for at-least-once delivery and can be delayed. A notification is not a unique business release, and its arrival sequence is not necessarily the order of source changes. The notification's `sequencer` can order applicable events for the same object key; it is not a global release sequence. The producer supplies the business release identifier and revision in this design, so notification receipt time is not the deduplication key. If revision 2 arrives before revision 1, the publication rule must prevent an older revision from replacing the newer state. Check permissions and validate notification-derived inputs before launching a job.

A lightweight periodic reconciliation compares available readiness markers with the request ledger. It can identify work that has not been processed, including incidents caused by misconfiguration or a prolonged handler failure. Choose its frequency according to the SLA. Notifications remain the primary path, and the design does not promise that every outage is resolved within ten minutes. Monitor request age, processing duration and launch failures independently; each points to a different operational problem.

## Failure timeline

| Time | One new run per notification | Consumer view |
|---|---|---|
| 06:00 | r31 revision 1 ready | Previous catalog |
| 06:01 | Notification launches run A | Processing |
| 06:02 | Duplicate launches run B | Two competing writes |
| 06:06 | Both runs append | Duplicate rows if destination lacks protection |

## System boundaries

| Component | Guarantee or responsibility |
|---|---|
| S3 Event Notifications | At-least-once delivery; possible delay; arrival order is not business order |
| Airflow 2.10.5 | A DAG run represents an execution; multiple runs may coexist |
| Request ledger | Application-defined uniqueness and retry rules |

## Trade-offs

Event-driven execution avoids empty job launches but creates more operational boundaries and requires recovery from uncertain submission responses. For regular arrivals with relaxed latency, a time schedule and Readiness Marker may be enough. For a small single-object operation, the handler may perform ingestion directly instead of launching a DAG, provided the same retry and publication requirements remain satisfied.""",
        ),
        "sources": [
            {
                "title": "Amazon S3 — Event Notifications",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html",
                "note": "At-least-once, độ trễ, SQS và cấu hình loại sự kiện.",
            },
            {
                "title": "Amazon S3 — Event message structure",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html",
                "note": "Thứ tự không bảo đảm, sequencer chỉ so sánh cùng key.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "DAG run, external triggers và khả năng nhiều run đồng thời.",
            },
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-fl-scope",
        "title": vi("Bản sao mỗi sáng"),
        "kind": "single",
        "node": P("full-loader"),
        "level": J,
        "skill": "cost",
        "minutes": 4,
        "objective": vi("Chọn phạm vi nạp theo kích thước và nhu cầu trạng thái."),
        "tags": ["pattern:full-loader", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, bảng products trong PostgreSQL có 100.000 dòng, khoảng 200 MB. Bản hôm qua chứa 100.200 dòng. Báo cáo tồn kho chỉ cần trạng thái tại lần đọc 06:00, không cần lịch sử. Nguồn cho phép một lần đọc nhất quán trong 15 phút, với ngân sách 300 MB. Một số sản phẩm bị xóa vật lý và nguồn chưa có nhật ký thay đổi dành cho kho dữ liệu. Bạn chọn cách nạp nào để báo cáo không giữ lại sản phẩm đã bị xóa?"
        ),
        "hints": [
            vi("Ngân sách đọc là bao nhiêu so với kích thước bảng?"),
            vi("Nguồn có thể chỉ ra những dòng bị xóa không?"),
        ],
        "options": [
            opt(
                "Chỉ đọc các dòng có product_id lớn hơn khóa lớn nhất hôm trước.",
                "Bỏ sót cập nhật và xóa khóa cũ.",
            ),
            opt(
                "Đọc toàn bộ snapshot, kiểm tra rồi thay thế bản hiện tại.",
                "Phạm vi đầy đủ vừa ngân sách, phản ánh cả sự vắng mặt của sản phẩm.",
            ),
            opt(
                "Đọc các dòng mới rồi merge theo product_id, giữ các dòng chưa gặp.",
                "Merge không tự nhận ra khóa đã bị xóa.",
            ),
            opt(
                "Giữ mọi snapshot trong cùng bảng append rồi chọn bản ghi mới nhất từng khóa.",
                "Khóa biến mất khỏi snapshot vẫn giữ phiên bản cũ nếu không có dấu xóa.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Nguồn nhỏ hơn ngân sách và báo cáo chỉ cần một trạng thái đầy đủ. Việc đọc toàn bộ snapshot cho biết cả những khóa còn tồn tại lẫn những khóa không còn tồn tại. Thay thế bản hiện tại sau kiểm tra loại bỏ các dòng của phiên bản cũ. Nếu chỉ merge các dòng nhìn thấy, sản phẩm bị xóa vật lý không có bản ghi đầu vào để báo cho đích biết. Không cần xây dựng CDC chỉ để đáp ứng yêu cầu hiện tại."
        ),
        "tradeoff": vi(
            "Chi phí đọc tăng cùng kích thước bảng, nhưng trạng thái tiến độ đơn giản hơn."
        ),
        "changes_when": vi(
            "Nếu bảng tăng vượt 300 MB, cần thương lượng nguồn thay đổi hoặc ngân sách."
        ),
        "follow_up": vi("Nếu cần giữ lịch sử thay đổi giá trong ngày, bạn bổ sung thiết kế gì?"),
    },
    {
        "id": "sys-fl-snapshot",
        "title": vi("Hai trang đọc khác nhau"),
        "kind": "single",
        "node": P("full-loader"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Phân biệt transaction mặc định với snapshot nhất quán."),
        "tags": ["pattern:full-loader", "tool:postgresql"],
        "prompt": vi(
            "Trong lần nạp products ngày 15/11/2026, job chia 100.000 sản phẩm thành nhiều truy vấn trên cùng một kết nối PostgreSQL. Giữa hai truy vấn, ứng dụng đổi giá và xóa một số sản phẩm. Đích phải thể hiện một điểm nhìn của nguồn, không phải tập hợp những trang thuộc các thời điểm khác nhau. DBA cho phép giữ một transaction chỉ đọc trong 15 phút, nhưng không cho khóa toàn bảng. Bạn sẽ tổ chức các truy vấn và phép kiểm tra số dòng như thế nào?"
        ),
        "hints": [
            vi("Mỗi SELECT ở READ COMMITTED có thể thấy snapshot nào?"),
            vi("Điểm nhìn phải được chia sẻ giữa các trang."),
            vi("Số dòng đối chiếu phải đến từ cùng phạm vi đọc."),
        ],
        "options": [
            opt(
                "Dùng READ COMMITTED trong một transaction, đọc lại count sau khi export.",
                "Các câu SELECT vẫn có thể thấy snapshot khác nhau.",
            ),
            opt(
                "Dùng nhiều kết nối REPEATABLE READ độc lập, đối chiếu số dòng cuối cùng.",
                "Các kết nối không tự dùng cùng snapshot.",
            ),
            opt(
                "Dùng một transaction REPEATABLE READ READ ONLY cho các trang và count.",
                "Cùng điểm nhìn trong transaction, đáp ứng hạn chế không khóa ghi toàn bảng.",
            ),
            opt(
                "Đọc từng trang trong transaction riêng, kiểm tra tổng số khóa cuối job.",
                "Count có thể khớp trong khi giá trị và thành viên đã thay đổi.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Ở mức READ COMMITTED, một transaction nhiều câu SELECT vẫn có thể lấy nhiều điểm nhìn. REPEATABLE READ giữ snapshot từ câu lệnh đầu tiên không điều khiển transaction, nên các trang và count trong một kết nối có cùng phạm vi quan sát. Việc khóa toàn bộ bảng không cần thiết trong kịch bản đã cho. Chia sang nhiều session chỉ an toàn nếu có cơ chế chia sẻ snapshot được thiết kế riêng; cùng mức isolation chưa đủ."
        ),
        "tradeoff": vi(
            "Giữ snapshot lâu có chi phí cho hệ thống nguồn và phải nằm trong giới hạn DBA."
        ),
        "changes_when": vi(
            "Nếu một kết nối không đáp ứng thời gian, cần cơ chế export snapshot phối hợp hoặc bản sao nguồn."
        ),
        "follow_up": vi("Bạn sẽ ghi timestamp và ID lần đọc ở đâu để người dùng biết độ mới?"),
    },
    {
        "id": "sys-fl-publish",
        "title": vi("Mất phản hồi khi công bố"),
        "kind": "single",
        "node": P("full-loader"),
        "level": S,
        "skill": "reliability",
        "minutes": 9,
        "objective": vi("Thiết kế thay thế nguyên tử và xác nhận commit."),
        "tags": ["pattern:full-loader", "tool:postgresql"],
        "prompt": vi(
            "Lúc 06:08 ngày 15/11/2026, job products đã chuẩn bị đủ 100.000 dòng và kiểm tra khóa. Đích PostgreSQL đang phục vụ 100.200 dòng cũ. SLA cho phép giữ phiên bản hôm qua nếu job lỗi nhưng tuyệt đối không công bố phiên bản thiếu. Chỉ một writer được phép ghi đích. Sau khi gửi COMMIT, client mất kết nối và không biết server đã commit hay chưa. Bạn phải chọn cách công bố và phục hồi mà không cần đọc lại nguồn đã thay đổi."
        ),
        "hints": [
            vi("Phiên bản chuẩn bị và phiên bản đang phục vụ có cần giống nhau trước commit?"),
            vi("Client mất kết nối không chứng minh server rollback."),
            vi("Dấu lần nạp có thể được lưu cùng transaction nào?"),
        ],
        "options": [
            opt(
                "Thay đích từ staging, lưu load_id cùng commit và tra dấu sau lỗi.",
                "Dấu và trạng thái đích cùng ranh giới, giải quyết commit không rõ kết quả.",
            ),
            opt(
                "Commit DELETE rồi INSERT, chỉ ghi load_id khi insert hoàn thành.",
                "Người đọc có thể thấy bảng trống hoặc thiếu.",
            ),
            opt(
                "Đọc lại toàn bộ nguồn sau lỗi rồi thay đích và ghi load_id ở transaction riêng.",
                "Nguồn mới không tái hiện snapshot cũ và có khoảng trống xác nhận.",
            ),
            opt(
                "Ghi load_id trước khi thay đích, bỏ qua retry nếu thấy ID.",
                "Có thể xác nhận thành công dù transaction dữ liệu chưa commit.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ranh giới cần bảo vệ là phiên bản dữ liệu mà người dùng nhìn thấy. Một transaction đích chứa thay thế từ staging và dấu load_id sẽ làm hai thay đổi xuất hiện cùng nhau. Nếu mất phản hồi, việc kiểm tra dấu đã commit cho biết phiên bản đã công bố hay chưa. Staging bất biến cho phép thực hiện lại cùng phiên bản khi cần. Transaction nguồn và transaction đích không được coi là một transaction phân tán."
        ),
        "tradeoff": vi(
            "Ghi cùng transaction và giữ staging tiêu tốn dung lượng, nhưng giảm sự không chắc chắn khi phục hồi."
        ),
        "changes_when": vi(
            "Nếu đích là Iceberg và control ở PostgreSQL, cần giao thức đối soát hai commit riêng."
        ),
        "follow_up": vi("Bạn kiểm thử crash trước, trong và sau commit bằng những trạng thái nào?"),
        "spoken": vi(
            "Tôi tách dữ liệu chuẩn bị khỏi bản đang phục vụ. Sau khi kiểm tra, tôi thay thế bản hiện tại và lưu dấu lần nạp trong một transaction đích. Nếu mất phản hồi, tôi tra dấu đã ghi trước khi quyết định chạy lại. Tôi giữ staging để lần chạy lại không lấy nhầm trạng thái mới của nguồn. Tôi báo rõ nếu bản cũ vẫn đang được phục vụ."
        ),
    },
    {
        "id": "sys-il-gap",
        "title": vi("Mốc 06:00 và bản ghi 81"),
        "kind": "single",
        "node": P("incremental-loader"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Nhận ra khoảng trống do commit muộn."),
        "tags": ["pattern:incremental-loader", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, inventory có 50 triệu dòng và job chỉ được đọc 2 GB mỗi giờ. Item 81 được cập nhật lúc 05:58, nhưng transaction commit lúc 06:03. Lần nạp 06:00 không nhìn thấy update và lưu mốc 06:00. Đến 07:00, job chỉ đọc updated_at lớn hơn mốc đó. Nguồn bảo đảm transaction tối đa 5 phút, không sửa lùi timestamp, và đội đã tính ngân sách cho đoạn đọc chồng lấn 10 phút. Bạn nên sửa phạm vi đọc ra sao?"
        ),
        "hints": [
            vi("Timestamp được gán lúc nào so với commit?"),
            vi("Item 81 có nằm trong điều kiện đọc lần 07:00 không?"),
        ],
        "options": [
            opt(
                "Đọc từ 06:00 đến 07:00, dùng điều kiện >= thay cho >.",
                "05:58 vẫn nằm ngoài phạm vi.",
            ),
            opt(
                "Đọc từ 05:50 đến trước 07:00, áp dụng theo version từng khóa.",
                "Đoạn chồng lấn chứa update đã commit và version tránh ghi lặp trạng thái cũ.",
            ),
            opt(
                "Đọc lại đúng giờ 06:00–07:00 lần nữa sau khi job hoàn thành.",
                "Lặp phạm vi sai không thể tìm được timestamp 05:58.",
            ),
            opt(
                "Tăng chu kỳ nạp xuống 5 phút, giữ điều kiện sau mốc cũ.",
                "Không giải quyết khác biệt giữa thời điểm gán timestamp và commit.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Item 81 có timestamp 05:58 nên không thuộc khoảng chỉ đọc sau 06:00. Khi job đọc lần đầu, transaction chưa commit; khi dữ liệu trở nên nhìn thấy, cursor đã đi qua timestamp. Khoảng đọc chồng lấn mười phút cho lần 07:00 đưa dòng này trở lại phạm vi. Vì những dòng khác cũng có thể xuất hiện lần nữa, đích cần áp dụng theo khóa và version để không thay trạng thái mới bằng trạng thái cũ."
        ),
        "tradeoff": vi(
            "Đọc trùng một phần dữ liệu làm tăng I/O nhưng vẫn nằm trong ngân sách đã cho."
        ),
        "changes_when": vi(
            "Nếu transaction có thể mở lâu hơn đoạn chồng lấn, cách này không còn bảo đảm."
        ),
        "follow_up": vi("Vì sao tăng tần suất chạy không tự giải quyết lỗi này?"),
    },
    {
        "id": "sys-il-retry",
        "title": vi("Cursor sau lần ghi chưa rõ kết quả"),
        "kind": "single",
        "node": P("incremental-loader"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Đặt tiến độ sau công bố và chống lùi version."),
        "tags": ["pattern:incremental-loader", "tool:postgresql"],
        "prompt": vi(
            "Job inventory ngày 15/11/2026 đang xử lý khoảng 05:50–07:00, với giới hạn đọc 2 GB. Staging đã chọn bản mới nhất của mỗi item_id; item 81 có source_version 12. Đích PostgreSQL có unique key và đang giữ version 13 do một lần phục hồi trước đó. Lần ghi này có thể mất phản hồi commit, còn bảng control đang lưu mốc 06:00. Bạn cần bảo vệ cả dữ liệu mới hơn lẫn khả năng chạy lại cùng phạm vi. Chọn cơ chế ghi và cập nhật tiến độ."
        ),
        "hints": [
            vi("Version nào phải thắng khi cùng một khóa xuất hiện lại?"),
            vi("Cursor đang chứng nhận phạm vi đọc hay phạm vi đã công bố?"),
            vi("Đích và bảng control cùng ở PostgreSQL."),
        ],
        "options": [
            opt(
                "Upsert theo khóa không kiểm tra version, rồi ghi cursor trong cùng transaction.",
                "Version 12 có thể ghi đè version 13.",
            ),
            opt(
                "Chỉ update khi version tăng, nhưng ghi cursor mới trước khi bắt đầu ghi dữ liệu.",
                "Có thể bỏ phạm vi khi ghi thất bại.",
            ),
            opt(
                "Append tất cả version và luôn đọc bản ghi mới nhất theo giờ nạp.",
                "Giờ nạp không phải thứ tự version, mô hình đích thay đổi.",
            ),
            opt(
                "Upsert có điều kiện version tăng và ghi cursor trong cùng transaction.",
                "Không lùi trạng thái và tiến độ khớp với công bố.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Version 13 đã đại diện cho trạng thái mới hơn, nên việc đọc lại version 12 không được phép làm giảm độ mới của bản ghi. Điều kiện cập nhật theo source_version giúp bảo vệ quan hệ này. Cursor 07:00 chỉ nên xuất hiện khi toàn bộ phần ghi tương ứng thành công. Cùng transaction đích có thể gắn hai thay đổi lại với nhau. Khi mất phản hồi, đọc control hoặc lặp an toàn thay vì tự nâng cursor."
        ),
        "tradeoff": vi(
            "Cần duy trì version nguồn và kiểm tra cả dấu xóa, tăng độ phức tạp của bảng đích."
        ),
        "changes_when": vi(
            "Nếu control nằm ở hệ thống khác, phải thiết kế đối soát và retry riêng."
        ),
        "follow_up": vi("Bạn sẽ xử lý tombstone version 14 rồi replay update version 13 thế nào?"),
    },
    {
        "id": "sys-il-contract",
        "title": vi("Khi hợp đồng timestamp bị phá vỡ"),
        "kind": "single",
        "node": P("incremental-loader"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 9,
        "objective": vi("Quyết định thay đổi chiến lược khi không còn bound."),
        "tags": ["pattern:incremental-loader", "tool:postgresql"],
        "prompt": vi(
            "Đội vận hành inventory ngày 15/11/2026 đang giữ ngân sách 2 GB mỗi giờ cho bảng 100 GB. Thiết kế hiện dùng đoạn đọc chồng lấn 10 phút, source_version tăng và xóa logic. Đội ứng dụng sắp cho phép transaction kéo dài không giới hạn và xóa vật lý để phục vụ một quy trình mới. Kho vẫn cần trạng thái chính xác theo giờ; DBA không cho quét toàn bảng mỗi giờ nhưng cho phép triển khai đọc log và giữ WAL có giám sát. Bạn bảo vệ thiết kế mới thế nào?"
        ),
        "hints": [
            vi("Đoạn chồng lấn dựa vào giới hạn nào?"),
            vi("Dòng bị xóa vật lý có còn xuất hiện trong truy vấn timestamp không?"),
            vi("Nguồn có cho phép một đường thu nhận thay đổi khác không?"),
        ],
        "options": [
            opt(
                "Tăng overlap lên một giờ và giữ cơ chế merge theo version hiện tại.",
                "Không có giới hạn transaction và vẫn không thấy xóa vật lý.",
            ),
            opt(
                "Dùng source_version làm cursor toàn bảng, bỏ timestamp và tiếp tục merge theo khóa.",
                "Version theo khóa không phải tiến độ toàn bảng, xóa vẫn mất dấu.",
            ),
            opt(
                "Khởi tạo nhất quán rồi đọc log gồm update và delete, quản lý lag.",
                "Giải quyết hai điều kiện đã mất; cần giới hạn và phục hồi log.",
            ),
            opt(
                "Quét đủ 100 GB mỗi giờ rồi thay đích trong transaction.",
                "Vi phạm ngân sách đọc nguồn đã nêu.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Hợp đồng mới làm mất hai tiền đề của cách nạp hiện tại: giới hạn độ trễ commit và dấu vết của mọi thao tác xóa. Mở rộng overlap chỉ giảm một phần rủi ro, không chứng minh được tính đầy đủ. Đọc log có thể cung cấp thay đổi đã commit, bao gồm delete, nếu khởi tạo và lưu vị trí đúng. Đội phải tính thêm chi phí WAL, sự cố connector và khả năng phát lại; không nên đổi chỉ vì muốn dùng streaming."
        ),
        "tradeoff": vi(
            "Đọc log giảm scan nhưng tạo thêm trạng thái phục hồi và trách nhiệm với nguồn."
        ),
        "changes_when": vi(
            "Nếu ứng dụng giữ lại xóa logic và bound đáng tin cậy, phương án cũ vẫn đáng cân nhắc."
        ),
        "follow_up": vi("Nếu WAL cần thiết bị mất, bạn xác định phạm vi rebootstrap thế nào?"),
        "spoken": vi(
            "Tôi không thể cam kết đúng bằng một overlap cố định khi transaction không có giới hạn. Xóa vật lý cũng không để lại dòng để truy vấn. Tôi sẽ đề xuất snapshot ban đầu nối với luồng thay đổi từ log, rồi áp dụng trạng thái theo thứ tự khóa. Tôi theo dõi lag và dung lượng WAL. Nếu mất log, tôi có quy trình khởi tạo lại và đối soát."
        ),
    },
    {
        "id": "sys-cdc-source",
        "title": vi("Đơn hàng biến mất giữa hai lần đọc"),
        "kind": "single",
        "node": P("change-data-capture"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Nhận ra giới hạn của polling với xóa vật lý."),
        "tags": ["pattern:change-data-capture", "tool:debezium"],
        "prompt": vi(
            "Ngày 15/11/2026, orders có 8 triệu dòng trong PostgreSQL, mỗi phút khoảng 500 thay đổi. Bộ phận chăm sóc khách hàng cần bản sao trạng thái trong 60 giây khi hệ thống bình thường. Ứng dụng xóa vật lý đơn thử nghiệm; DBA không cho quét toàn bảng mỗi phút nhưng cho phép thiết lập logical decoding. Đơn 42 chuyển từ NEW sang PAID lúc 06:01 rồi bị xóa lúc 06:02. Bạn chọn nguồn thay đổi nào để đích phản ánh việc xóa mà không phải tìm toàn bộ khóa mỗi phút?"
        ),
        "hints": [
            vi("Sau DELETE, truy vấn updated_at còn thấy order 42 không?"),
            vi("Nguồn có lưu dấu thay đổi ở đâu?"),
        ],
        "options": [
            opt(
                "Poll updated_at mỗi 15 giây rồi merge theo khóa vào bảng trạng thái đích.",
                "Tăng tần suất không bảo đảm nhìn thấy một dòng đã biến mất.",
            ),
            opt(
                "Quét số lượng dòng theo phút rồi tải lại toàn bảng khi count giảm.",
                "Insert đồng thời có thể che giảm count; scan vượt giới hạn.",
            ),
            opt(
                "Khởi tạo nhất quán rồi đọc log có cả thao tác xóa.",
                "Đáp ứng yêu cầu nhận thay đổi mà không scan toàn bảng mỗi phút.",
            ),
            opt(
                "Chỉ lấy order_id mới và đối chiếu mẫu những khóa cũ.",
                "Không có bằng chứng đầy đủ cho update và delete.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Bảng hiện tại mô tả những dòng đang tồn tại, không mô tả đầy đủ các thao tác đã xảy ra giữa hai lần đọc. Một xóa vật lý khiến khóa không còn nằm trong tập kết quả, vì vậy polling theo timestamp có thể giữ đơn cũ tại đích. Logical decoding cung cấp đường nhận sự kiện thay đổi; consumer phải áp dụng đúng thao tác xóa. Cần snapshot ban đầu tương ứng với vị trí log để tránh bỏ những thay đổi trong lúc khởi tạo."
        ),
        "tradeoff": vi(
            "CDC đòi hỏi cấu hình nguồn và kiểm soát lag thay vì chỉ có câu truy vấn định kỳ."
        ),
        "changes_when": vi(
            "Nếu nguồn chuyển sang xóa logic và chỉ cần dữ liệu theo giờ, polling có thể phù hợp."
        ),
        "follow_up": vi("Bạn phân biệt delete event với tombstone thế nào?"),
    },
    {
        "id": "sys-cdc-bootstrap",
        "title": vi("Khoảng trống khi khởi tạo"),
        "kind": "single",
        "node": P("change-data-capture"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Kết nối snapshot và vị trí WAL."),
        "tags": ["pattern:change-data-capture", "tool:debezium"],
        "prompt": vi(
            "Đội đang khởi tạo orders ngày 15/11/2026 từ PostgreSQL sang Kafka và kho trạng thái. Snapshot bắt đầu lúc 06:00 khi order 42 còn NEW. Trong lúc đọc 8 triệu dòng, order chuyển PAID lúc 06:01 rồi bị xóa lúc 06:02. Một kỹ sư định lấy LSN lúc 06:03, sau khi export xong, để bắt đầu đọc log. Nguồn vẫn hoạt động và không được dừng ghi. Connector Debezium 3.0 hỗ trợ khởi tạo ban đầu. Chọn cách để không tạo khoảng trống."
        ),
        "hints": [
            vi("Snapshot chứa phiên bản nào của order 42?"),
            vi("Vị trí log 06:03 bỏ qua những thay đổi nào?"),
            vi("Connector có thể phối hợp hai phần khởi tạo không?"),
        ],
        "options": [
            opt(
                "Dùng snapshot ban đầu của connector rồi stream từ ranh giới tương ứng.",
                "Thu nhận trạng thái và thay đổi không tạo khoảng trống tùy ý.",
            ),
            opt(
                "Dùng export lúc 06:00, sau khi hoàn tất lấy LSN 06:03 làm mốc đọc.",
                "Bỏ update và delete trong thời gian export.",
            ),
            opt(
                "Bắt đầu log 06:03 rồi nạp snapshot cũ sau mọi sự kiện mới.",
                "Log từ 06:03 không còn sự kiện xóa lúc 06:02, và snapshot nạp sau có thể ghi đè trạng thái mới.",
            ),
            opt(
                "Xuất bảng hai lần rồi lấy kết quả mới hơn theo thời gian tải của từng trang.",
                "Vẫn không xác định ranh giới log nếu nguồn tiếp tục ghi.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ảnh chụp chứa order 42 nhưng log bắt đầu sau DELETE thì không còn thông tin để đích xóa đơn này. Cần khởi tạo với snapshot và vị trí log được phối hợp, không chọn hai thời điểm độc lập. Quy trình snapshot ban đầu của connector được thiết kế cho mục tiêu đó. Sau khi nhận dữ liệu khởi tạo, consumer áp dụng thay đổi theo thứ tự của khóa và xử lý replay; không suy ra đích tự động exactly-once."
        ),
        "tradeoff": vi("Snapshot ban đầu có chi phí đọc và cần giữ WAL trong quá trình bootstrap."),
        "changes_when": vi(
            "Nếu đích đã có một snapshot đáng tin cậy gắn với log position, có thể khởi tạo theo giao thức khác đã kiểm chứng."
        ),
        "follow_up": vi(
            "Nếu connector dừng giữa snapshot, bạn cần quan sát trạng thái nào trước khi tiếp tục?"
        ),
    },
    {
        "id": "sys-cdc-recovery",
        "title": vi("Phục hồi khi connector dừng"),
        "kind": "single",
        "node": P("change-data-capture"),
        "level": S,
        "skill": "operations",
        "minutes": 9,
        "objective": vi("Quản lý WAL và phân biệt replay với mất log."),
        "tags": ["pattern:change-data-capture", "tool:debezium"],
        "prompt": vi(
            "Pipeline orders ngày 15/11/2026 dùng Debezium 3.0 và PostgreSQL 16. Sau khi ghi một số sự kiện, connector dừng trước khi flush offset; đơn 42 đã bị xóa tại đích. WAL tiếp tục tăng trong thời gian dừng. Đội cần duy trì độ trễ 60 giây khi bình thường, không bỏ mất thao tác xóa và không làm đầy đĩa nguồn. DBA yêu cầu có quy trình cho cả trường hợp WAL còn giữ được lẫn trường hợp vị trí cần đọc đã mất. Bạn chọn hướng nào?"
        ),
        "hints": [
            vi("Offset connector và trạng thái kho có cùng transaction không?"),
            vi("Slot cần giữ WAL từ vị trí nào?"),
            vi("Nếu log đã mất, retry tại vị trí cũ có còn thực hiện được không?"),
        ],
        "options": [
            opt(
                "Xóa replication slot khi lag tăng, sau đó đọc tiếp từ offset cũ.",
                "Log có thể không còn, tạo khoảng trống không được kiểm soát.",
            ),
            opt(
                "Tăng dung lượng giữ WAL không giới hạn và append mọi sự kiện trong quá trình khởi động lại.",
                "Không giới hạn rủi ro đĩa và không bảo vệ replay tại đích.",
            ),
            opt(
                "Khởi động lại từ LSN mới nhất rồi giữ bảng đích hiện tại.",
                "Bỏ qua các thay đổi chưa áp dụng nếu chúng nằm trước vị trí mới.",
            ),
            opt(
                "Theo dõi slot, resume khi còn WAL, khởi tạo lại có kiểm soát khi mất.",
                "Tách khả năng phục hồi log khỏi chống lặp tại đích.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Sau crash, connector có thể phát lại những sự kiện chưa flush offset, nên đích cần thứ tự áp dụng và dấu xóa đủ bền vững. Replication slot giúp xác định WAL cần giữ nhưng cũng tạo rủi ro dung lượng. Nếu vị trí cần đọc vẫn còn, resume và đối soát tiến độ là hợp lý. Nếu vị trí đã mất, không thể chỉ nhảy tới log mới nhất rồi tuyên bố đầy đủ; cần khởi tạo hoặc phục hồi từ nguồn đã xác định."
        ),
        "tradeoff": vi(
            "Giữ WAL tăng khả năng khôi phục nhưng phải có ngân sách đĩa và thời hạn sự cố."
        ),
        "changes_when": vi(
            "Nếu có một bản lưu log độc lập đã kiểm chứng, có thể phục hồi khoảng thiếu trước khi rebootstrap."
        ),
        "follow_up": vi("Bạn đo độ trễ đầu cuối và đặt cảnh báo dung lượng slot ra sao?"),
        "spoken": vi(
            "Tôi xem khả năng phục hồi log và khả năng ghi lặp là hai vấn đề khác nhau. Khi WAL còn, tôi tiếp tục từ vị trí đã ghi nhận và để đích xử lý sự kiện lặp. Tôi kiểm tra cả dấu xóa để bản cũ không quay lại. Tôi theo dõi slot và dung lượng đĩa. Nếu mất WAL, tôi không nhảy qua khoảng thiếu mà khởi tạo lại theo quy trình có đối soát."
        ),
    },
    {
        "id": "sys-pr-reproduce",
        "title": vi("Cùng code nhưng khác giá"),
        "kind": "single",
        "node": P("passthrough-replicator"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Chọn bản sao theo phiên bản nguồn."),
        "tags": ["pattern:passthrough-replicator", "tool:s3"],
        "prompt": vi(
            "Ngày 15/11/2026, production tính phí vận chuyển từ shipping_rates phiên bản r17, gồm 12 file Parquet tổng cộng 600 MB. Đội staging cần tái hiện kết quả trước 07:00. Nhà cung cấp có thể thay giá lúc 06:20 và API không hỗ trợ truy vấn phiên bản cũ. Cả hai môi trường được phép giữ toàn bộ dataset; bài kiểm thử yêu cầu đúng từng byte của file production. Bạn chọn cách cung cấp đầu vào cho staging để loại bỏ khác biệt dữ liệu giữa hai môi trường?"
        ),
        "hints": [
            vi("API gọi lại có trả cùng phiên bản không?"),
            vi("Bài kiểm thử yêu cầu tương đương logic hay từng byte?"),
        ],
        "options": [
            opt(
                "Gọi API cùng tham số ở staging và so số dòng với production.",
                "API có thể trả giá khác dù tham số và count giống nhau.",
            ),
            opt(
                "Đọc r17 từ production rồi ghi lại Parquet với cấu hình staging.",
                "Có thể tương đương logic nhưng không bảo đảm giống byte.",
            ),
            opt(
                "Sao chép đúng 12 object của manifest r17 và xác minh checksum.",
                "Bảo toàn bản đã dùng, phù hợp quyền và yêu cầu giống từng byte.",
            ),
            opt(
                "Lấy mẫu từ r17 rồi bổ sung dữ liệu từ API để đủ số dòng.",
                "Kết hợp hai phiên bản không tái lập được kết quả.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Đầu vào kiểm thử phải là chính phiên bản đã tạo kết quả tại production. Một lần gọi API mới có thể thay đổi giá và khiến sai lệch khó phân tích. Copy đúng các object của manifest r17 giữ bản vật lý đã dùng; đối chiếu checksum xác nhận nội dung không bị thay đổi trong quá trình chuyển. Vì dữ liệu đã được phê duyệt ở cả hai môi trường, không có lý do phải biến đổi nó trong kịch bản này."
        ),
        "tradeoff": vi(
            "Bản sao đầy đủ tốn 600 MB lưu trữ và băng thông, nhưng giảm chi phí điều tra lỗi."
        ),
        "changes_when": vi(
            "Nếu chỉ cần tương đương logic, re-encode có thể được chấp nhận với kiểm tra khác."
        ),
        "follow_up": vi("Nếu nhà cung cấp sửa một object cùng tên, bạn pin nguồn như thế nào?"),
    },
    {
        "id": "sys-pr-partial",
        "title": vi("Tám file cũ và bốn file mới"),
        "kind": "single",
        "node": P("passthrough-replicator"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Phục hồi replica bằng manifest bất biến."),
        "tags": ["pattern:passthrough-replicator", "tool:s3"],
        "prompt": vi(
            "Lúc 06:10 ngày 15/11/2026, staging đã nhận 8 trong 12 file của shipping_rates r17 thì job dừng. Đến 06:20, nhà cung cấp tạo r18 với các mức giá khác. Manifest r17 vẫn tồn tại và các object nguồn được giữ bất biến. Deadline 07:00 còn đủ để sao chép bốn file thiếu, nhưng không đủ tải lại cả 600 MB. Đội cần bảo đảm staging chỉ công bố bản giống từng byte của r17. Bạn sẽ tiếp tục công việc thế nào?"
        ),
        "hints": [
            vi("Phạm vi cần hoàn thành được xác định ở đâu?"),
            vi("Tám file có sẵn phải được xác nhận theo phiên bản nào?"),
            vi("Thời điểm công bố khác thời điểm copy file cuối."),
        ],
        "options": [
            opt(
                "Liệt kê prefix mới nhất, lấy bốn file chưa có tên ở staging.",
                "Tên file không chứng minh thuộc r17.",
            ),
            opt(
                "Kiểm tra tám file theo manifest r17, copy bốn file thiếu rồi công bố.",
                "Giữ phạm vi và kiểm tra đúng release trước công bố.",
            ),
            opt(
                "Công bố tám file trước, thêm bốn file khi tải xong.",
                "Consumer có thể đọc lô không đầy đủ.",
            ),
            opt(
                "Chọn r18 làm release đích, giữ tám file cũ nếu checksum nguồn không có.",
                "Không đáp ứng yêu cầu r17 và có thể trộn lô.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Manifest r17 mô tả đầy đủ tập object cần có. Tám file đã nhận có thể tái sử dụng nếu checksum khớp với chính manifest đó; bốn file còn thiếu phải được lấy từ các tham chiếu r17. Việc đọc prefix mới nhất sẽ đưa r18 vào cùng phạm vi. Chỉ sau khi đối soát tất cả thành viên mới công bố release đích. Cách này tránh phải tải lại dữ liệu hợp lệ mà vẫn giữ tính tái lập."
        ),
        "tradeoff": vi("Cần giữ manifest và object nguồn bất biến trong suốt thời gian phục hồi."),
        "changes_when": vi(
            "Nếu các object r17 đã bị xóa, phải phục hồi từ bản lưu hoặc báo không tái lập được."
        ),
        "follow_up": vi("Bạn xử lý file có cùng tên nhưng checksum khác ra sao?"),
    },
    {
        "id": "sys-pr-infra",
        "title": vi("Đổi sang replication hạ tầng"),
        "kind": "single",
        "node": P("passthrough-replicator"),
        "level": S,
        "skill": "operations",
        "minutes": 9,
        "objective": vi("Bảo vệ yêu cầu fidelity khi chuyển cơ chế sao chép."),
        "tags": ["pattern:passthrough-replicator", "tool:s3"],
        "prompt": vi(
            "Đội shipping_rates muốn thay job copy bằng S3 live replication để giảm bảo trì. Ngày 15/11/2026, r17 gồm 12 file và 600 MB đã có trước khi rule được bật. Staging vẫn phải tái hiện r17 trước 07:00 và không được mở lô thiếu. Hai bucket đáp ứng yêu cầu versioning, nhưng chưa có bằng chứng rằng toàn bộ r17 đã được sao chép. Đội có thể chạy một công việc backfill riêng. Bạn thiết kế quá trình chuyển đổi và điều kiện mở release như thế nào?"
        ),
        "hints": [
            vi("Rule live có tự bao phủ object tạo trước khi bật không?"),
            vi("Việc thấy marker ở đích nói gì về 12 object?"),
            vi("Mốc 07:00 phải dựa trên trạng thái thật tại đích."),
        ],
        "options": [
            opt(
                "Bật rule live, đợi marker xuất hiện rồi mở r17 tại staging.",
                "Không kiểm tra object cũ và không chứng minh đủ thành viên.",
            ),
            opt(
                "Bật rule live và dùng replication status của riêng marker làm điều kiện.",
                "Marker thành công không chứng minh từng object trong lô thành công.",
            ),
            opt(
                "Giữ job copy toàn prefix song song, chọn dữ liệu đến đích cuối cùng.",
                "Có thể trộn release và tạo cạnh tranh ghi.",
            ),
            opt(
                "Backfill đúng r17, kiểm tra manifest ở đích; dùng live rule cho lô mới.",
                "Bao phủ dữ liệu cũ và giữ ranh giới công bố rõ ràng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "S3 live replication và việc hoàn thành một release là hai trách nhiệm khác nhau. Các object đã tồn tại trước rule cần cơ chế sao chép phù hợp, chẳng hạn Batch Replication nếu đủ điều kiện. Sau đó phải xác minh từng thành viên theo manifest tại đích, bởi marker có thể không đến cùng các file khác. Không nên cam kết deadline chỉ từ việc bật rule; cần đo tiến độ thật và giữ phương án khôi phục trong thời gian chuyển đổi."
        ),
        "tradeoff": vi(
            "Dịch vụ hạ tầng giảm code copy nhưng vẫn cần đối soát và quản lý quyền, version, chi phí."
        ),
        "changes_when": vi(
            "Nếu không cần r17 lịch sử, có thể chỉ thiết lập live replication cho các release mới."
        ),
        "follow_up": vi("Bạn đo độ trễ ở cấp object hay cấp release và vì sao?"),
        "spoken": vi(
            "Tôi xác định r17 là lô lịch sử cần hoàn tất riêng. Tôi dùng cơ chế backfill phù hợp và kiểm tra đủ mười hai file tại đích. Sau đó tôi dùng rule live cho các lô mới nhưng vẫn giữ kiểm tra manifest. Tôi không xem một marker đã đến là bằng chứng cả lô đã đến. Nếu chưa đủ trước deadline, tôi báo trạng thái chứ không mở lô."
        ),
    },
    {
        "id": "sys-tr-boundary",
        "title": vi("Bản sao dành cho staging"),
        "kind": "single",
        "node": P("transformation-replicator"),
        "level": J,
        "skill": "governance",
        "minutes": 4,
        "objective": vi("Đặt chuyển đổi trước ranh giới quyền."),
        "tags": ["pattern:transformation-replicator", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, customers chứa 1 triệu khách hàng với email, phone, customer_id, region và status. Staging cần giữ số dòng và liên kết với orders để kiểm thử, nhưng bị cấm nhận email, phone và ID gốc kể cả trong file tạm. Production đã có vùng xử lý được phê duyệt và bảng mapping token cho cả hai bảng. Đội chỉ có một ngày để tạo bản sao và không thể thay đổi quyền staging. Bạn chọn phương án chuyển dữ liệu nào?"
        ),
        "hints": [
            vi("Quy định cấm dữ liệu ở staging ngay cả trong file tạm."),
            vi("Hai bảng phải giữ liên kết bằng khóa nào?"),
        ],
        "options": [
            opt(
                "Copy đầy đủ vào bucket staging hạn chế truy cập, sau đó bỏ cột.",
                "Vẫn đưa trường bị cấm qua ranh giới.",
            ),
            opt(
                "Sinh lại một triệu khách hàng và tạo quan hệ ngẫu nhiên với orders.",
                "Không giữ phân bố và quan hệ thật cần kiểm thử.",
            ),
            opt(
                "Bỏ email và phone ở production, giữ customer_id gốc để hai bảng vẫn join được.",
                "ID gốc vẫn bị cấm.",
            ),
            opt(
                "Chiếu cột được phép và thay khóa bằng mapping chung trước khi copy.",
                "Giữ liên kết và không gửi trường cấm.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Ranh giới quyền áp dụng ngay khi dữ liệu tới staging, không chỉ khi người dùng truy vấn bảng cuối. Vì vậy phép chiếu và thay thế khóa phải thực hiện trong vùng production được phép xử lý bản gốc. Mapping dùng chung giúp khách hàng và đơn hàng vẫn có thể join. Sau chuyển đổi, cần kiểm tra số dòng, khóa và schema trước khi xuất; không xem token hóa là bảo đảm ẩn danh trong mọi tình huống."
        ),
        "tradeoff": vi("Bản sao không còn dùng để kiểm tra lỗi phụ thuộc email hoặc phone gốc."),
        "changes_when": vi(
            "Nếu dataset được phê duyệt cho copy nguyên bản, có thể bỏ bước chuyển đổi."
        ),
        "follow_up": vi("Bạn kiểm tra file lỗi và log có chứa dữ liệu cấm không?"),
    },
    {
        "id": "sys-tr-mapping",
        "title": vi("Join bị thiếu sau khi đổi khóa"),
        "kind": "single",
        "node": P("transformation-replicator"),
        "level": M,
        "skill": "modeling",
        "minutes": 6,
        "objective": vi("Kiểm tra tính đầy đủ và ổn định của mapping."),
        "tags": ["pattern:transformation-replicator", "tool:spark"],
        "prompt": vi(
            "Job customers ngày 15/11/2026 cần xuất đủ 1 triệu khách hàng sang staging cùng bảng orders đã thay customer_id bằng customer_token. Sau khi join mapping, bản chuẩn bị khách hàng chỉ còn 999.800 dòng. Đội phát hiện 200 khóa nguồn chưa được cấp token. Quy định cấm gửi ID gốc hoặc mapping ra staging và yêu cầu giữ quan hệ giữa hai bảng. Deadline vẫn cho phép sửa mapping trong vùng production, nhưng không cho phép bỏ khách hàng. Bạn xử lý và công bố bản chuẩn bị thế nào?"
        ),
        "hints": [
            vi("Inner join loại những khóa nào?"),
            vi("Hai bảng có thể dùng hai mapping khác nhau không?"),
            vi("Điều kiện đủ một triệu dòng phải kiểm tra ở đâu?"),
        ],
        "options": [
            opt(
                "Bổ sung mapping trong vùng nguồn, kiểm tra rồi xây lại hai bản chuẩn bị.",
                "Khôi phục độ bao phủ và giữ mapping nhất quán trước transfer.",
            ),
            opt(
                "Dùng LEFT JOIN, xuất token NULL cho 200 khách chưa có mapping.",
                "Đủ count nhưng làm mất khóa và quan hệ cần kiểm thử.",
            ),
            opt(
                "Tạo token riêng cho 200 khách ở mỗi job rồi xuất hai bảng.",
                "Không bảo đảm hai bảng sử dụng cùng token.",
            ),
            opt(
                "Xuất bản chuẩn bị 999.800 dòng và giữ danh sách ID thiếu để bổ sung ở staging.",
                "Vi phạm count và chính sách ID gốc.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Việc thiếu 200 dòng không phải lỗi lưu trữ ở staging mà là hệ quả của inner join với mapping chưa đầy đủ. Cần bổ sung mapping trong vùng được phép, kiểm tra một-một và dùng cùng phiên bản khi tạo lại hai bảng. Dùng NULL có thể làm count đúng nhưng quan hệ sai. Chỉ công bố bản chuẩn bị sau khi kiểm tra độ bao phủ và khóa, vì kiểm tra sau transfer không bảo vệ ranh giới dữ liệu."
        ),
        "tradeoff": vi(
            "Xây lại bản chuẩn bị tốn thời gian, đổi lại tránh trộn các phiên bản mapping."
        ),
        "changes_when": vi(
            "Nếu hợp đồng cho phép bỏ một nhóm khách hàng, phải đổi cả điều kiện đối chiếu và phạm vi orders."
        ),
        "follow_up": vi("Bạn thiết kế kiểm tra độ bao phủ và token trùng nhau bằng SQL ra sao?"),
    },
    {
        "id": "sys-tr-evolution",
        "title": vi("Schema mới trước giờ xuất"),
        "kind": "single",
        "node": P("transformation-replicator"),
        "level": S,
        "skill": "governance",
        "minutes": 9,
        "objective": vi("Thiết kế projection và policy version chống rò rỉ."),
        "tags": ["pattern:transformation-replicator", "tool:spark"],
        "prompt": vi(
            "Trong pipeline customers ngày 15/11/2026, staging được phép giữ customer_token, region và status của 1 triệu dòng, cùng khóa thay thế tương ứng trong orders. Production chuẩn bị thêm cột JSON contact_details chứa email phụ và thông tin địa chỉ. Job hiện lấy schema nguồn rồi loại ba tên cột đã biết. Đội không được gửi dữ liệu chưa phê duyệt sang staging, nhưng cần giữ kiểm thử join và có thể trì hoãn release nếu chính sách chưa rõ. Bạn thay đổi thiết kế thế nào?"
        ),
        "hints": [
            vi("Cột mới có được phép xuất theo hợp đồng hiện tại không?"),
            vi("Blacklist có bao phủ mọi trường mới hoặc lồng nhau không?"),
            vi("Mapping và schema cần được gắn với phiên bản nào?"),
        ],
        "options": [
            opt(
                "Giữ blacklist hiện tại, bổ sung contact_details khi phát hiện trong staging.",
                "Phát hiện sau khi gửi không bảo vệ ranh giới.",
            ),
            opt(
                "Chuyển sang allowlist theo policy version, kiểm tra schema và mapping trước export.",
                "Cột mới không tự đi qua; giữ đúng quan hệ được phép.",
            ),
            opt(
                "Hash toàn bộ contact_details, giữ các trường khác theo schema nguồn.",
                "Không có phê duyệt cho trường mới và hash không tự bảo đảm an toàn.",
            ),
            opt(
                "Tự động xuất mọi trường trừ cột có tên chứa email hoặc phone.",
                "Tên không đủ để phân loại nội dung nhạy cảm.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Quy định hiện tại phê duyệt một tập trường rõ ràng, không phê duyệt mọi thứ trừ vài tên đã biết. Allowlist và kiểm tra schema trước export làm cho cột mới không tự vượt ranh giới. Mapping vẫn phải dùng chung cho các bảng và gắn phiên bản chính sách. Nếu chưa có quyết định về contact_details, giữ trường đó ngoài bản chuẩn bị hoặc dừng công bố khi schema không hợp lệ; không thử đưa sang staging để kiểm tra."
        ),
        "tradeoff": vi(
            "Allowlist cần được cập nhật có kiểm soát và có thể trì hoãn release khi schema đổi."
        ),
        "changes_when": vi(
            "Nếu policy phê duyệt một cấu trúc lồng nhau, cần mở rộng kiểm tra tới các trường con."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra dữ liệu hạn chế trong đường xử lý lỗi ra sao?"),
        "spoken": vi(
            "Tôi chỉ xuất các trường đã được phê duyệt. Cột mới không được tự động đi theo schema nguồn. Tôi giữ cùng phiên bản mapping cho cả khách hàng và đơn hàng. Tôi kiểm tra cấu trúc bản chuẩn bị trước khi truyền, kể cả các trường lồng nhau nếu có. Nếu chưa rõ chính sách, tôi giữ bản staging cũ và yêu cầu phê duyệt."
        ),
    },
    {
        "id": "sys-co-files",
        "title": vi("Bốn GiB nhưng hơn hai nghìn file"),
        "kind": "single",
        "node": P("compactor"),
        "level": J,
        "skill": "cost",
        "minutes": 4,
        "objective": vi("Nhận ra chi phí file nhỏ và chọn rewrite."),
        "tags": ["pattern:compactor", "tool:iceberg"],
        "prompt": vi(
            "Ngày 15/11/2026, partition delivery_events trong Iceberg có 2.048 data file trung bình 2 MiB, khoảng 4 GiB. Báo cáo quét cả partition mất thời gian lập kế hoạch và mở file. Ingestion cần append mỗi phút để giữ SLA 90 giây, nên đội không được kéo dài chu kỳ ghi. Có khung bảo trì 20 phút và mục tiêu file khoảng 256 MiB. Bạn chọn cách nào để cải thiện bố trí vật lý mà không làm thay đổi tập bản ghi logic?"
        ),
        "hints": [
            vi("Vấn đề nằm ở tổng dung lượng hay số lượng file?"),
            vi("Chu kỳ ghi có được thay đổi không?"),
        ],
        "options": [
            opt(
                "Tăng thời gian micro-batch lên 15 phút để file đầu ra lớn hơn.",
                "Có thể giảm file nhưng vi phạm SLA và ràng buộc chu kỳ.",
            ),
            opt(
                "Ghi bản tổng hợp theo ngày rồi chuyển báo cáo sang đọc bảng tổng hợp.",
                "Đổi tập bản ghi và mục tiêu báo cáo.",
            ),
            opt(
                "Rewrite nhóm file nhỏ bằng thủ tục Iceberg và giữ nguyên tập bản ghi.",
                "Giảm phân mảnh mà giữ dữ liệu logic, không phải đổi chu kỳ ingest.",
            ),
            opt(
                "Chia thêm partition theo giờ rồi giữ nguyên các file nhỏ hiện tại.",
                "Tăng phân mảnh và không giải quyết báo cáo quét cả ngày.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Bốn GiB không quá lớn trong kịch bản nhưng được chia thành 2.048 đối tượng nhỏ. Rewrite có thể tổ chức lại các bản ghi thành ít file hơn và cập nhật tham chiếu trong bảng. Mục tiêu 256 MiB cho khoảng 4 GiB gợi ý 16 file nếu kích thước mã hóa không đổi, không phải số chính xác. Vì không được kéo dài micro-batch, công việc bảo trì sau ingestion phù hợp hơn việc chờ thêm dữ liệu."
        ),
        "tradeoff": vi("Rewrite cần đọc và ghi lại dữ liệu, nên phải đo lợi ích so với chi phí."),
        "changes_when": vi(
            "Nếu có thể tăng kích thước ghi mà không ảnh hưởng SLA, tối ưu writer cũng đáng cân nhắc."
        ),
        "follow_up": vi("Bạn đo giảm overhead bằng chỉ số nào ngoài file count?"),
    },
    {
        "id": "sys-co-snapshots",
        "title": vi("File cũ vẫn cần cho snapshot"),
        "kind": "single",
        "node": P("compactor"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Phân biệt rewrite với cleanup vật lý."),
        "tags": ["pattern:compactor", "tool:iceberg"],
        "prompt": vi(
            "Lúc 06:05 ngày 15/11/2026, job bảo trì delivery_events đã ghi các file lớn từ nhóm 2.048 file nhỏ. Bảng Iceberg giữ snapshot cũ để hỗ trợ truy vấn lịch sử và rollback. Một đồng nghiệp muốn xóa ngay các object đầu vào để thu hồi khoảng 4 GiB. Ingestion vẫn chạy mỗi phút và đội phải giữ truy vấn đang dùng snapshot cũ. Bạn cần quyết định cách công bố file mới và khi nào cho phép xóa file vật lý."
        ),
        "hints": [
            vi("File mới đã ghi có nghĩa metadata đã commit chưa?"),
            vi("Snapshot cũ có thể còn tham chiếu file đầu vào không?"),
            vi("Retention và compaction có cùng trách nhiệm không?"),
        ],
        "options": [
            opt(
                "Append file mới, rồi xóa object cũ khi số dòng hiện tại khớp.",
                "Tạo bản sao logic và làm hỏng tham chiếu snapshot.",
            ),
            opt(
                "Rewrite file bằng commit của Iceberg, rồi cleanup theo chính sách retention riêng.",
                "Bảo toàn tham chiếu snapshot còn cần và thay file đúng phạm vi.",
            ),
            opt(
                "Xóa input ngay sau khi tạo file mới, sau đó commit metadata.",
                "Người đọc snapshot cũ có thể gặp file không tồn tại.",
            ),
            opt(
                "Giữ cả file mới lẫn cũ trong snapshot hiện tại đến khi hết hạn.",
                "Nếu cả hai cùng tham chiếu như dữ liệu, bản ghi bị nhân đôi.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Việc tạo file mới chưa thay đổi những file mà bảng đang tham chiếu. Rewrite cần công bố metadata thay thế các file đầu vào, thay vì thêm bản sao logic. Sau commit, snapshot trước vẫn có thể cần file cũ để đọc lịch sử. Vì vậy xóa vật lý phải theo quy trình giữ và hết hạn snapshot, có tính tới thời gian truy vấn. Không dùng danh sách file đầu vào của job làm danh sách xóa trực tiếp."
        ),
        "tradeoff": vi("Dung lượng có thể tăng tạm thời vì file cũ và mới cùng tồn tại."),
        "changes_when": vi(
            "Nếu không cần lịch sử, retention có thể ngắn hơn nhưng vẫn phải bảo vệ truy vấn đang chạy."
        ),
        "follow_up": vi("Làm thế nào bạn nhận biết file nào còn được tham chiếu?"),
    },
    {
        "id": "sys-co-concurrent",
        "title": vi("Rewrite trong khi nguồn vẫn append"),
        "kind": "single",
        "node": P("compactor"),
        "level": S,
        "skill": "operations",
        "minutes": 9,
        "objective": vi("Thiết kế compaction có giới hạn và xử lý xung đột."),
        "tags": ["pattern:compactor", "tool:iceberg"],
        "prompt": vi(
            "Ngày 15/11/2026, đội delivery_events có khung bảo trì 20 phút để xử lý 2.048 file nhỏ, trong khi ingest tiếp tục mỗi phút. Iceberg 1.9.0 được dùng qua Spark. Job rewrite gặp một thao tác cập nhật cùng nhóm file và có thể thất bại ở commit. SLA 90 giây không cho phép dừng ingestion; đội chấp nhận tiến độ bảo trì từng nhóm nếu theo dõi được. Bạn sẽ chọn phạm vi, chế độ commit và cách đánh giá kết quả như thế nào?"
        ),
        "hints": [
            vi("Xung đột cùng file khác với append không liên quan."),
            vi("partial-progress.enabled có mặc định bật không?"),
            vi("Tổng số dòng có thể tăng hợp lệ trong lúc rewrite."),
        ],
        "options": [
            opt(
                "Chạy rewrite toàn bảng, giữ danh sách file ban đầu cho mọi lần retry.",
                "Phạm vi lớn và kế hoạch cũ có thể không còn hợp lệ.",
            ),
            opt(
                "Tạm dừng toàn bộ writer trong 20 phút rồi rewrite partition và kiểm tra kết quả.",
                "Vi phạm SLA đã đặt ra.",
            ),
            opt(
                "Bật partial progress và dùng trạng thái job cuối làm bằng chứng mọi nhóm đã hoàn tất.",
                "Một số nhóm có thể commit trong khi nhóm khác chưa hoàn tất.",
            ),
            opt(
                "Bật partial progress theo partition, theo dõi nhóm đã commit và xử lý lại nhóm xung đột.",
                "Phù hợp giới hạn và bảo vệ dữ liệu trong lúc writer vẫn hoạt động.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Compaction phải làm việc trên file còn hợp lệ tại thời điểm commit. Khi một writer khác thay cùng file, dùng lại kế hoạch cũ không phải cách phục hồi an toàn. Có thể bật partial progress nếu vận hành chấp nhận các nhóm hoàn thành độc lập; cần theo dõi số file đã rewrite và nhóm thất bại. Append hợp lệ làm tổng dòng tăng, nên kiểm tra bảo toàn dữ liệu phải tách phần append khỏi phần rewrite."
        ),
        "tradeoff": vi(
            "Commit từng nhóm giảm phạm vi phải làm lại nhưng tăng số commit và trạng thái theo dõi."
        ),
        "changes_when": vi(
            "Nếu yêu cầu bảo trì phải công bố một lần, giữ partial progress tắt và thu hẹp phạm vi."
        ),
        "follow_up": vi(
            "Bạn sẽ dừng compaction khi vượt ngân sách thời gian mà không xóa file tùy ý thế nào?"
        ),
        "spoken": vi(
            "Tôi chọn các nhóm file nhỏ trong partition cần bảo trì. Tôi giữ ingestion chạy và dùng cơ chế rewrite của Iceberg. Nếu bật partial progress, tôi theo dõi nhóm nào đã commit thay vì chỉ nhìn màu của job. Khi conflict, tôi lập kế hoạch lại từ snapshot hiện tại. Tôi tách việc xóa file cũ sang chính sách retention."
        ),
    },
    {
        "id": "sys-rm-complete",
        "title": vi("Hai mươi ba trên hai mươi bốn file"),
        "kind": "single",
        "node": P("readiness-marker"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Xác định điều kiện hoàn tất lô."),
        "tags": ["pattern:readiness-marker", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, supplier_invoices phải có 24 file tương ứng 24 giờ trước khi kế toán công bố báo cáo. Lúc 06:00 chỉ có 23 file; file cuối đến lúc 06:18. Job Airflow cần 20 phút và deadline 07:00. Publisher có thể xác nhận đủ thành viên và tạo manifest theo batch_id, revision. Đội không được công bố báo cáo thiếu dù chậm SLA. Bạn chọn điều kiện nào để consumer bắt đầu thay vì giữ lịch chạy cố định lúc 06:05?"
        ),
        "hints": [
            vi("Một prefix có file có chứng minh lô hoàn tất không?"),
            vi("Publisher có thể xác nhận những thông tin nào?"),
        ],
        "options": [
            opt(
                "Bắt đầu khi có file đầu tiên và thêm phần thiếu vào báo cáo sau.",
                "Trái hợp đồng chỉ công bố lô đủ.",
            ),
            opt(
                "Chờ cố định đến 06:20 rồi xử lý mọi file trong prefix.",
                "Thời gian cố định không chứng minh đủ dữ liệu khi nguồn đến muộn.",
            ),
            opt(
                "Bắt đầu nếu số lượng file trong prefix không đổi suốt năm phút liên tục.",
                "File cuối có thể chưa đến sau một khoảng yên lặng.",
            ),
            opt(
                "Chờ marker đúng phiên bản và xác minh đủ thành viên đã liệt kê.",
                "Dựa trên điều kiện hoàn tất và phạm vi rõ ràng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Ở 06:00, prefix không rỗng nhưng vẫn thiếu một giờ. Khoảng thời gian không có file mới cũng không chứng minh publisher đã hoàn tất. Marker được tạo sau khi đối chiếu đủ 24 giờ giúp consumer nhận biết lô cụ thể. Việc kiểm tra thành viên tại nơi đọc bảo vệ trường hợp file chưa tới đầy đủ. Với file cuối đến 06:18, công bố marker 06:20 và xử lý 20 phút vẫn có thể đáp ứng deadline."
        ),
        "tradeoff": vi(
            "Consumer phụ thuộc vào hợp đồng marker và có thể phải chờ lâu khi nguồn chậm."
        ),
        "changes_when": vi(
            "Nếu báo cáo được phép provisional, có thể công bố bản thiếu với trạng thái rõ ràng theo hợp đồng khác."
        ),
        "follow_up": vi("Bạn làm gì nếu 06:40 mà lô vẫn chưa đủ?"),
    },
    {
        "id": "sys-rm-revision",
        "title": vi("Marker cũ và lần sửa hóa đơn"),
        "kind": "single",
        "node": P("readiness-marker"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Gắn readiness với revision bất biến."),
        "tags": ["pattern:readiness-marker", "tool:airflow"],
        "prompt": vi(
            "Bên cung cấp supplier_invoices ngày 15/11/2026 đã tạo ready.json cho batch b15 revision 1 với đủ 24 file. Consumer hoàn tất lúc 06:42. Sau đó kế toán phát hiện hóa đơn sai trong một file và publisher cần phát hành correction. Bên nhận lưu trạng thái xử lý theo batch_id và revision, đồng thời vẫn phải tái hiện báo cáo đã công bố. Đội không thể sửa những báo cáo lịch sử mà không lưu dấu. Bạn tổ chức file, marker và retry thế nào?"
        ),
        "hints": [
            vi("Báo cáo đã công bố phụ thuộc vào bộ file nào?"),
            vi("Nếu giữ nguyên ID, consumer có nhận ra correction không?"),
            vi("Một retry khác gì một revision mới?"),
        ],
        "options": [
            opt(
                "Ghi file correction và marker revision 2 mới, giữ revision 1 bất biến.",
                "Có thể phân biệt correction với retry và tái hiện kết quả cũ.",
            ),
            opt(
                "Ghi đè file ở revision 1 rồi giữ nguyên marker đã tạo.",
                "Marker không còn đại diện nội dung đã xác nhận.",
            ),
            opt(
                "Ghi đè marker với checksum mới nhưng vẫn dùng revision 1.",
                "Consumer có thể bỏ qua vì đã hoàn tất cùng khóa.",
            ),
            opt(
                "Xóa trạng thái xử lý của mọi consumer rồi tạo lại marker cũ.",
                "Mất lịch sử xử lý và không định danh được correction.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Một marker phải đại diện một tập dữ liệu xác định. Khi thay đổi file dưới cùng revision, consumer có thể bỏ qua lô vì khóa đã xử lý hoặc đọc một tập không khớp marker cũ. Revision mới biểu diễn thay đổi nghiệp vụ và giữ khả năng tái hiện phiên bản trước. Retry cùng revision chỉ tiếp tục công việc chưa hoàn tất; correction là một phiên bản mới cần quyết định công bố riêng."
        ),
        "tradeoff": vi("Giữ nhiều revision tốn lưu trữ nhưng cung cấp lịch sử có thể đối soát."),
        "changes_when": vi(
            "Nếu dữ liệu chỉ phục vụ trạng thái mới nhất, có thể giảm retention theo hợp đồng nhưng vẫn phải phân biệt revision."
        ),
        "follow_up": vi("Bạn làm thế nào để người đọc nhận ra báo cáo đã được sửa?"),
    },
    {
        "id": "sys-rm-multi",
        "title": vi("Hai dataset đều báo cập nhật"),
        "kind": "single",
        "node": P("readiness-marker"),
        "level": S,
        "skill": "reliability",
        "minutes": 9,
        "objective": vi("Phân biệt tín hiệu điều phối với cùng kỳ nghiệp vụ."),
        "tags": ["pattern:readiness-marker", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, DAG kế toán trong Airflow 2.10.5 được lên lịch theo hai dataset: supplier_invoices và tỷ giá. Hóa đơn cần đủ 24 file, marker revision 1 đã sẵn sàng lúc 06:20. Tỷ giá cũng báo updated, nhưng manifest của nó thuộc ngày 14/11. Job mất 20 phút và deadline 07:00; kế toán không chấp nhận dùng tỷ giá khác ngày. Đội không được đổi scheduler trong tuần này. Bạn bổ sung kiểm tra nào để không đánh đồng hai tín hiệu với một bộ đầu vào nhất quán?"
        ),
        "hints": [
            vi("Dataset URI có tự mang ngày nghiệp vụ không?"),
            vi("Hai update có bắt buộc thuộc cùng ngày không?"),
            vi("Deadline không thay đổi điều kiện chất lượng nào?"),
        ],
        "options": [
            opt(
                "Dùng schedule hai dataset, lấy bản mới nhất của mỗi bảng khi DAG chạy.",
                "Cả hai update không chứng minh cùng ngày.",
            ),
            opt(
                "Gắn business_date và revision vào manifest, kiểm tra hai đầu vào trước xử lý.",
                "Giữ scheduler hiện tại nhưng bảo vệ điều kiện nghiệp vụ.",
            ),
            opt(
                "Thêm lịch 06:25, chỉ kiểm tra hóa đơn đủ 24 file.",
                "Lịch không sửa việc tỷ giá thuộc ngày khác.",
            ),
            opt(
                "Dùng ngày thực thi DAG làm ngày nghiệp vụ của cả hai dataset.",
                "Thời điểm chạy không thay đổi nội dung manifest.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Airflow dataset scheduling phối hợp tín hiệu cập nhật, không tự kiểm tra giá trị business_date của các phiên bản. Hóa đơn ngày 15 và tỷ giá ngày 14 có thể cùng kích hoạt DAG mà không tạo thành đầu vào hợp lệ. Kiểm tra manifest của từng dataset trước khi xử lý giúp giữ nguyên lịch hiện tại và tách điều kiện nghiệp vụ khỏi điều kiện lên lịch. Nếu chưa đủ cặp đúng ngày, cần chờ hoặc báo lỗi SLA."
        ),
        "tradeoff": vi(
            "Kiểm tra thêm trạng thái phiên bản làm tăng việc điều phối nhưng tránh công bố sai kỳ."
        ),
        "changes_when": vi(
            "Nếu nghiệp vụ cho phép tỷ giá ngày gần nhất, phải ghi rõ quy tắc và phiên bản được dùng."
        ),
        "follow_up": vi("Bạn sẽ biểu diễn dependency cùng ngày trong bảng control như thế nào?"),
        "spoken": vi(
            "Tôi không coi hai dataset updated là bằng chứng cùng ngày nghiệp vụ. Tôi dùng manifest để xác định ngày và revision của cả hai nguồn. Tôi chỉ bắt đầu khi cặp đầu vào thỏa hợp đồng kế toán. Nếu tỷ giá chưa tới, tôi giữ báo cáo cũ và cảnh báo deadline. Sau khi đủ dữ liệu, tôi lưu lại hai phiên bản đã sử dụng."
        ),
    },
    {
        "id": "sys-et-frequency",
        "title": vi("Lịch chạy liên tục nhưng ít dữ liệu mới"),
        "kind": "single",
        "node": P("external-trigger"),
        "level": J,
        "skill": "cost",
        "minutes": 4,
        "objective": vi("Chọn cơ chế khởi động theo đặc điểm arrival."),
        "tags": ["pattern:external-trigger", "tool:s3"],
        "prompt": vi(
            "Ngày 15/11/2026, catalog_releases chỉ có khoảng hai bản phát hành mỗi tuần, không theo lịch cố định. Job Airflow hiện chạy mỗi năm phút, dù phần lớn lần không có dữ liệu; khi có release, xử lý mất bốn phút và mục tiêu bình thường là dưới mười phút. Nguồn có thể gửi thông báo S3 khi ready.json của một revision được tạo. Đội được phép thêm handler nhẹ nhưng không muốn tiếp tục chạy job nặng rỗng. Bạn chọn cách điều phối nào?"
        ),
        "hints": [
            vi("Dữ liệu xuất hiện có đều theo lịch không?"),
            vi("Nguồn có tín hiệu nào sau khi hoàn tất release?"),
        ],
        "options": [
            opt(
                "Chuyển lịch job nặng sang mỗi giờ, vẫn quét prefix để tìm release mới.",
                "Giảm cost nhưng có thể vượt mục tiêu mười phút.",
            ),
            opt(
                "Giữ lịch năm phút và thêm worker để giảm thời gian chạy rỗng.",
                "Không giải quyết số lần khởi động không có dữ liệu.",
            ),
            opt(
                "Nhận thông báo marker, xác minh release rồi tạo yêu cầu xử lý.",
                "Khởi động theo arrival thay vì lịch cố định; vẫn cần kiểm tra readiness.",
            ),
            opt(
                "Chạy job nặng mỗi khi bất kỳ file dữ liệu nào xuất hiện.",
                "Có thể xử lý nhiều lần trước khi release hoàn tất.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Mức độ không đều của dữ liệu khiến lịch cố định có nhiều lần chạy không cần thiết. Tín hiệu marker cho phép handler nhận biết khi một phiên bản đã được publisher công bố và tạo yêu cầu cho job. Handler vẫn cần xác minh phiên bản và điều kiện hoàn tất. Cách này giảm số lần chạy rỗng nhưng không bảo đảm mọi thông báo tới đúng hạn; phải đo độ trễ thực tế và có đối soát."
        ),
        "tradeoff": vi(
            "Thêm handler và bảng yêu cầu tạo chi phí vận hành nhỏ để giảm số job nặng rỗng."
        ),
        "changes_when": vi(
            "Nếu nguồn có lịch đều và SLA lỏng hơn, lịch cố định kèm marker có thể đủ."
        ),
        "follow_up": vi("Bạn theo dõi bao nhiêu lần chạy rỗng và bao nhiêu release trễ thế nào?"),
    },
    {
        "id": "sys-et-duplicate",
        "title": vi("Hai thông báo cho cùng release"),
        "kind": "single",
        "node": P("external-trigger"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Khôi phục yêu cầu khi gửi trigger chưa rõ kết quả."),
        "tags": ["pattern:external-trigger", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, catalog_releases r31 revision 1 có marker lúc 06:00. S3 gửi thông báo tới handler lúc 06:01 và giao lại lúc 06:02. Dispatcher đã gửi yêu cầu tạo DAG run rồi dừng trước khi cập nhật trạng thái SUBMITTED. Airflow và bảng ingestion_requests ở hai hệ thống riêng; đích hỗ trợ ghi chịu được retry. Mục tiêu là một yêu cầu logic cho mỗi revision và không bỏ release nếu lần gửi đầu chưa thành công. Bạn phục hồi thế nào?"
        ),
        "hints": [
            vi("Hai message có thể thuộc cùng một revision không?"),
            vi("SUBMITTED được ghi hay chưa không chứng minh run chưa tồn tại."),
            vi("Có nhận dạng ổn định để tra run không?"),
        ],
        "options": [
            opt(
                "Tạo run mới theo ID message cho mỗi lần nhận, để đích chống lặp.",
                "Không bảo vệ một yêu cầu logic và tạo job thừa.",
            ),
            opt(
                "Dùng khóa release_id, revision và run identity ổn định, tra run trước retry.",
                "Xử lý cả thông báo lặp và phản hồi không rõ kết quả.",
            ),
            opt(
                "Đánh dấu SUCCEEDED ngay khi gửi trigger để không tạo run lặp.",
                "Có thể bỏ release khi run chưa được tạo hoặc thất bại.",
            ),
            opt(
                "Chỉ bỏ thông báo thứ hai nếu nhận trong vòng một phút.",
                "Khoảng thời gian không phải nhận dạng release và không giải quyết crash.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Notification thứ hai không phải một release mới vì manifest mang cùng nhận dạng nghiệp vụ. Unique key giúp ledger chỉ có một yêu cầu logic. Sau crash, trạng thái chưa SUBMITTED không chứng minh Airflow chưa tạo run; dispatcher phải tra nhận dạng run ổn định trước khi gửi lại. SUCCEEDED chỉ xuất hiện khi kết quả đích đã công bố. Vì hai hệ thống không chung transaction, job cũng cần ghi chịu được retry."
        ),
        "tradeoff": vi(
            "Ledger và đối soát run làm tăng trạng thái quản lý nhưng xử lý được phản hồi không chắc chắn."
        ),
        "changes_when": vi(
            "Nếu dispatcher và bộ thực thi có giao thức transaction chung đã chứng minh, có thể giảm bước đối soát."
        ),
        "follow_up": vi("Bạn xử lý run đã tồn tại nhưng task cuối thất bại ra sao?"),
    },
    {
        "id": "sys-et-order",
        "title": vi("Bản sửa đến trước bản gốc"),
        "kind": "single",
        "node": P("external-trigger"),
        "level": S,
        "skill": "reliability",
        "minutes": 9,
        "objective": vi("Thiết kế thứ tự công bố và đường đối soát."),
        "tags": ["pattern:external-trigger", "tool:s3"],
        "prompt": vi(
            "Catalog_releases ngày 15/11/2026 có r31 revision 1 và revision 2, mỗi lần xử lý mất bốn phút. Notification revision 2 tới trước revision 1; cả hai manifest đều bất biến và hợp lệ. Người dùng chỉ cần revision mới nhất, không cần chạy đủ mọi phiên bản, và đích không được lùi trạng thái. SLA bình thường là mười phút, nhưng đội cũng phải tìm các release bị bỏ qua do handler gián đoạn. Nguồn cung cấp thứ tự revision rõ ràng. Bạn chọn quy tắc điều phối và công bố nào?"
        ),
        "hints": [
            vi("Thứ tự notification có trùng thứ tự revision không?"),
            vi("Bản cũ có được thay thế bản mới sau khi xử lý xong không?"),
            vi("Cần phát hiện marker chưa có yêu cầu ở đâu?"),
        ],
        "options": [
            opt(
                "Xếp theo revision nguồn, bảo vệ version ở commit và đối soát marker với ledger.",
                "Ngăn lùi trạng thái và phát hiện yêu cầu còn thiếu.",
            ),
            opt(
                "Xử lý theo thứ tự nhận thông báo, commit tuần tự để tránh tranh ghi.",
                "Tuần tự không đồng nghĩa đúng thứ tự nghiệp vụ.",
            ),
            opt(
                "Dùng sequencer trong notification để so sánh thứ tự mọi marker giữa các object key.",
                "Sequencer không phải thứ tự toàn cục giữa key khác nhau.",
            ),
            opt(
                "Chỉ xử lý revision đầu tiên của mỗi release_id, bỏ mọi notification sau.",
                "Có thể bỏ correction mới hơn hoặc bỏ release nếu lần đầu lỗi.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Thứ tự đến chỉ mô tả việc truyền thông báo, không phải thứ tự nghiệp vụ của các revision. Khi người dùng chỉ cần trạng thái mới nhất, consumer có thể bỏ bản cũ theo quy tắc đã thỏa thuận, nhưng điều kiện tại commit vẫn cần ngăn một run chậm ghi đè bản mới. Đối soát định kỳ marker với ledger giúp phát hiện công việc chưa được xử lý khi đường thông báo gặp lỗi. SLA sự cố cần được báo riêng."
        ),
        "tradeoff": vi(
            "Kiểm tra version ở commit và đối soát định kỳ thêm chi phí, nhưng bảo vệ độ mới."
        ),
        "changes_when": vi(
            "Nếu phải xử lý mọi revision vì có tác động nghiệp vụ, cần lưu lịch sử và quy tắc thứ tự khác."
        ),
        "follow_up": vi(
            "Bạn phân biệt trạng thái bị thay thế hợp lệ với release bị bỏ sót thế nào?"
        ),
        "spoken": vi(
            "Tôi sử dụng revision của nguồn thay vì giờ nhận message. Nếu đã công bố revision mới, tôi không cho bản cũ ghi đè dù run cũ hoàn thành sau. Tôi lưu trạng thái xử lý để phân biệt bản bị thay thế với bản chưa nhận. Tôi cũng đối soát marker định kỳ. Tôi báo riêng độ trễ khi đường thông báo gặp sự cố."
        ),
    },
    {
        "id": "sys-in-mixed",
        "title": vi("Ba nguồn trong cùng kho dữ liệu"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "tradeoff",
        "minutes": 6,
        "objective": vi("Ghép quyết định với hợp đồng của từng nguồn."),
        "tags": [
            "pattern:ingestion",
            "pattern:full-loader",
            "pattern:incremental-loader",
            "pattern:change-data-capture",
            "tool:postgresql",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, kho bán lẻ nhận ba nguồn: products 200 MB cần trạng thái mỗi sáng, inventory 100 GB có xóa logic và giới hạn transaction năm phút với ngân sách đọc 2 GB mỗi giờ, orders 8 triệu dòng có xóa vật lý và yêu cầu mới trong 60 giây. DBA cho phép logical decoding đối với orders nhưng không cho quét toàn bảng đó mỗi phút. Đội muốn chọn riêng cách thu nhận cho từng nguồn, tránh hạ tầng không cần thiết. Chọn tất cả phương án phù hợp với các hợp đồng đã nêu."
        ),
        "hints": [
            vi("So kích thước và ngân sách của từng nguồn."),
            vi("Xóa vật lý có để lại dòng cho truy vấn timestamp không?"),
            vi("Các nguồn có cùng mục tiêu độ trễ không?"),
        ],
        "options": [
            opt(
                "Đọc toàn bộ products từ một snapshot và công bố bản thay thế.",
                "Đáp ứng ngân sách và trạng thái mỗi sáng.",
            ),
            opt(
                "Đọc toàn bộ inventory mỗi giờ từ snapshot rồi thay thế bảng hiện tại.",
                "100 GB vượt ngân sách 2 GB.",
            ),
            opt(
                "Đọc inventory theo mốc có overlap được tính ngân sách và version.",
                "Phù hợp bound, xóa logic và yêu cầu trạng thái.",
            ),
            opt(
                "Khởi tạo orders nhất quán rồi đọc log thay đổi có delete.",
                "Đáp ứng yêu cầu xóa vật lý và tránh scan định kỳ.",
            ),
            opt(
                "Poll orders theo updated_at mỗi 15 giây rồi merge vào bảng đích.",
                "Không đảm bảo nhận các xóa vật lý.",
            ),
        ],
        "correct": [0, 2, 3],
        "explain": vi(
            "Ba nguồn có ba hợp đồng khác nhau nên không cần dùng một công nghệ cho tất cả. Products đủ nhỏ để đọc toàn bộ và phản ánh xóa qua tập khóa hiện tại. Inventory có dấu thay đổi và giới hạn độ trễ, phù hợp phạm vi đọc chồng lấn với kiểm soát version. Orders có xóa vật lý và yêu cầu độ trễ thấp nên cần log thay đổi. Mỗi đường vẫn cần cơ chế công bố và phục hồi riêng."
        ),
        "tradeoff": vi(
            "Đa dạng chiến lược tăng số quy trình vận hành nhưng tránh chi phí dùng một cơ chế quá mức cho mọi nguồn."
        ),
        "changes_when": vi(
            "Nếu các hợp đồng nguồn thay đổi, phải đánh giá lại phạm vi và yêu cầu lịch sử."
        ),
        "follow_up": vi("Bạn sẽ chuẩn hóa metric freshness cho ba cách nạp ra sao?"),
    },
    {
        "id": "sys-in-case",
        "title": vi("Thiết kế ingestion cho kho bán lẻ"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 20,
        "objective": vi(
            "Phối hợp phạm vi đọc, bảo mật bản sao, công bố lô và phục hồi trigger trong các ràng buộc độc lập."
        ),
        "tags": [
            "pattern:ingestion",
            "pattern:change-data-capture",
            "pattern:transformation-replicator",
            "pattern:compactor",
            "pattern:readiness-marker",
            "pattern:external-trigger",
            "tool:postgresql",
            "tool:iceberg",
            "tool:airflow",
            "tool:s3",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, bạn tiếp nhận kho bán lẻ đang thiếu dữ liệu xóa ở orders, có nhiều file nhỏ ở delivery_events và thường công bố supplier_invoices trước khi đủ 24 file. Đội kiểm thử cũng cần bản sao customers nhưng bị cấm nhận thông tin liên hệ và ID gốc. Nguồn catalog_releases không theo lịch, có thể gửi notification lặp. Trong tháng này không được thay các hệ thống PostgreSQL, Iceberg và Airflow. Bạn phải thiết kế từng ranh giới để dữ liệu không bị mất, lộ hoặc công bố sai phiên bản."
        ),
        "hints": [
            vi("Xác định hợp đồng riêng của mỗi nguồn thay vì dùng một cơ chế cho mọi đường."),
            vi("Tách ranh giới commit dữ liệu khỏi việc cập nhật tiến độ và điều phối."),
            vi("Xác định điều kiện cần kiểm chứng ở môi trường nhận trước khi công bố."),
        ],
        "requirements": [
            [
                vi("Orders"),
                vi(
                    "8 triệu dòng, 500 thay đổi/phút, xóa vật lý, 60 giây khi bình thường, không full scan mỗi phút."
                ),
            ],
            [
                vi("Customers"),
                vi(
                    "1 triệu dòng; chỉ token, region, status và quan hệ orders đã được phê duyệt; không có ID gốc ở staging."
                ),
            ],
            [
                vi("Delivery events"),
                vi("2.048 file × 2 MiB; append mỗi phút; SLA 90 giây; bảo trì 20 phút."),
            ],
            [
                vi("Invoices"),
                vi("24 file/ngày; đủ trước khi công bố; 20 phút xử lý, deadline 07:00."),
            ],
            [
                vi("Catalog"),
                vi("2 release/tuần; 4 phút xử lý, mục tiêu 10 phút; notification có thể lặp."),
            ],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Thu nhận thay đổi và xóa"),
                "points": 25,
                "prompt": vi(
                    "Orders có 8 triệu dòng và khoảng 500 lần thay đổi mỗi phút. Đơn 42 bị xóa vật lý ngay trong lúc khởi tạo, sau khi snapshot đã bắt đầu. Đội phải phục vụ trạng thái mới trong 60 giây khi bình thường, không được quét toàn bảng mỗi phút, nhưng DBA cho phép đọc log và giám sát WAL. Chọn phương án khởi tạo và thu nhận để không bỏ mất thao tác xóa trong quá trình chuyển sang luồng mới."
                ),
                "options": [
                    opt(
                        "Export rồi lấy LSN mới nhất sau khi export hoàn tất.",
                        "Tạo khoảng trống thay đổi trong lúc export.",
                    ),
                    opt(
                        "Snapshot phối hợp với log boundary; áp dụng theo khóa và theo dõi lag.",
                        "Thu nhận cả delete và có cơ sở khôi phục.",
                    ),
                    opt(
                        "Poll timestamp theo phút, đối chiếu số dòng cuối ngày.",
                        "Có thể bỏ xóa và không đáp ứng độ trễ chính xác.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Ranh giới dữ liệu hạn chế"),
                "points": 20,
                "prompt": vi(
                    "Customers chứa 1 triệu dòng và staging phải kiểm thử quan hệ giữa khách hàng với orders. Quy định chỉ cho phép customer_token, region, status và khóa liên kết tương ứng; email, phone và ID gốc không được xuất hiện ở staging kể cả trong file tạm. Mapping chung đã được bảo vệ tại production và đội có thể kiểm tra độ bao phủ trước khi xuất. Bạn đặt bước chuyển đổi ở đâu để giữ cả điều kiện join lẫn ranh giới dữ liệu?"
                ),
                "options": [
                    opt(
                        "Copy vào vùng tạm staging, rồi lọc trước khi mở quyền đọc.",
                        "Vi phạm ngay khi copy dữ liệu vào staging.",
                    ),
                    opt("Bỏ email và phone ở nguồn, giữ khóa gốc cho join.", "ID gốc cũng bị cấm."),
                    opt(
                        "Trong vùng nguồn, dùng mapping chung và kiểm tra allowlist trước transfer.",
                        "Giữ quan hệ và bảo vệ ranh giới quyền.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Bảo trì vật lý"),
                "points": 15,
                "prompt": vi(
                    "Delivery_events có khoảng 4 GiB được chia thành 2.048 file nhỏ trong partition ngày 15/11/2026. Ingestion tiếp tục append mỗi phút vì SLA 90 giây không cho phép dừng ghi. Đội có khung bảo trì 20 phút và vẫn cần snapshot cũ để rollback. Mục tiêu là giảm overhead mở file, không thay đổi tập bản ghi chi tiết. Chọn cách giảm số file và điều kiện dọn các file cũ mà không làm hỏng truy vấn lịch sử."
                ),
                "options": [
                    opt(
                        "Rewrite nhóm file bằng Iceberg, theo dõi conflict và cleanup theo retention.",
                        "Giữ bản ghi logic và tham chiếu snapshot.",
                    ),
                    opt(
                        "Append file đã gom, xóa input sau khi kiểm tra count.",
                        "Tạo duplicate và có thể làm hỏng snapshot.",
                    ),
                    opt(
                        "Kéo chu kỳ ghi lên 15 phút rồi giảm số file tại writer.",
                        "Không đáp ứng SLA 90 giây.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Điều kiện công bố hóa đơn"),
                "points": 20,
                "prompt": vi(
                    "Lúc 06:00, publisher supplier_invoices đã chuyển 23 trong 24 file; file cuối tới 06:18 và kiểm tra hoàn tất lúc 06:20. Kế toán chỉ cho phép công bố lô đủ, còn Airflow cần 20 phút xử lý và deadline là 07:00. Publisher có thể tạo marker gắn với phiên bản bất biến, nhưng lần sau file cuối có thể đến muộn hơn. Chọn điều kiện bắt đầu và cách xử lý khi không còn đủ thời gian đáp ứng deadline."
                ),
                "options": [
                    opt(
                        "Chạy 06:05 nếu prefix có dữ liệu, bổ sung sau.",
                        "Công bố thiếu trái hợp đồng.",
                    ),
                    opt(
                        "Chờ marker đúng revision, xác minh 24 file và báo nguy cơ trễ.",
                        "Bảo vệ điều kiện hoàn tất mà không che giấu SLA.",
                    ),
                    opt(
                        "Chạy 06:20 theo lịch cố định và lấy mọi file hiện có.",
                        "Không bảo đảm hoàn tất khi nguồn trễ hơn thường lệ.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Phục hồi điều phối"),
                "points": 20,
                "prompt": vi(
                    "Catalog r31 revision 1 sẵn sàng lúc 06:00 và tạo hai notification đến lúc 06:01 và 06:02. Dispatcher mất phản hồi khi tạo run trong Airflow trước khi kịp cập nhật bảng yêu cầu. Hai hệ thống không có transaction chung, còn đích có cơ chế ghi chịu được retry. Mục tiêu là một yêu cầu logic mỗi revision và không bỏ sót release khi handler gặp sự cố. Chọn cách định danh, đối soát run và phát hiện công việc chưa nhận."
                ),
                "options": [
                    opt(
                        "Tạo run theo message ID, chỉ dedup kết quả cuối cùng.",
                        "Có thể tạo nhiều run cho một revision.",
                    ),
                    opt(
                        "Đánh dấu hoàn tất khi gửi trigger, retry nếu có notification mới.",
                        "Có thể mất yêu cầu khi chưa công bố dữ liệu.",
                    ),
                    opt(
                        "Ledger theo release/revision, tra run ổn định và đối soát marker định kỳ.",
                        "Bảo vệ cả thông báo lặp, crash và công việc chưa được nhận.",
                    ),
                ],
                "correct": [2],
            },
        ],
        "explain": vi(
            "Các quyết định giải quyết năm ranh giới khác nhau. Orders cần snapshot nối đúng log và bảo vệ replay; customers cần giữ trường cấm trong vùng nguồn. Compaction thay đổi file chứ không thay đổi dữ liệu logic. Invoices cần bằng chứng đủ lô trước công bố, còn catalog cần một yêu cầu logic theo revision và khả năng phục hồi trigger. Dùng chung một scheduler không tạo transaction chung hay chứng minh tính đúng của từng đường. Mỗi đường cần metric và điều kiện công bố riêng."
        ),
        "tradeoff": vi(
            "Thiết kế nhiều ranh giới làm tăng trạng thái điều phối, nhưng tránh áp dụng một cơ chế cho các hợp đồng không tương thích."
        ),
        "changes_when": vi(
            "Nếu nguồn thay đổi yêu cầu lịch sử, quyền dữ liệu hoặc độ trễ, đánh giá lại từng đường và các điều kiện phục hồi."
        ),
        "follow_up": vi(
            "Hãy vẽ fault matrix cho crash trước công bố, sau công bố trước acknowledgement và khi WAL không còn."
        ),
        "spoken": vi(
            "Tôi chọn phạm vi thu nhận theo hợp đồng của từng nguồn. Với orders, tôi phối hợp snapshot và log để không bỏ thao tác xóa. Dữ liệu kiểm thử được chuyển đổi trước khi rời vùng production. Tôi bảo trì file độc lập với ingestion và kiểm tra đủ lô trước công bố. Cuối cùng tôi quản lý trigger theo nhận dạng release và theo dõi tiến độ thực tế."
        ),
        "pitfalls": [
            vi("Dùng một công nghệ cho mọi nguồn."),
            vi("Đồng nhất trigger với readiness."),
            vi("Đánh đồng commit bảng với transaction xuyên hệ thống."),
        ],
    },
]
