"""System Design content (spec 067): the Storage family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:storage"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Storage"),
        "summary": bilingual(
            "Tổ chức dữ liệu để giảm công việc đọc và kiểm soát tính nhất quán.",
            "Organize datasets to reduce read work and control consistency.",
        ),
        "reading": bilingual(
            """Ngày 15/11/2026, giả sử một nhóm vận hành lakehouse nhận hai yêu cầu tưởng như giống nhau: báo cáo doanh thu theo ngày phải chạy dưới hai phút, còn đối soát một khách hàng phải tìm được toàn bộ giao dịch trong sáu tháng. Bảng `orders` đang chia theo ngày, nhưng mỗi lần tra khách hàng vẫn mở nhiều file. Nhóm thử tăng số partition theo khách hàng và lập tức gặp thêm hàng nghìn thư mục nhỏ. Một dashboard khác lặp lại phép join giống nhau mỗi lần tải. Vấn đề không còn chỉ là tốc độ tính toán; cách tổ chức dữ liệu đang quyết định công việc mà mỗi truy vấn phải làm.

## Chọn theo phạm vi đọc

Nếu phần lớn truy vấn loại bỏ được những nhóm dòng theo ngày hoặc vùng, Horizontal Partitioner tạo ranh giới vật lý tương ứng. Nếu nhiều người đọc chỉ cần một nhóm thuộc tính, Vertical Partitioner tách các phần của bản ghi để đọc độc lập; với file dạng cột, trước hết cần đo xem column pruning đã đủ hay chưa. Khi khóa có rất nhiều giá trị nhưng truy vấn chủ yếu tìm theo equality, Bucket gom chúng vào số nhóm hữu hạn. Sorter phù hợp khi predicate theo khoảng và các file có thể được tổ chức thành những miền giá trị hẹp hơn.

## Chọn theo chi phí lặp lại

Metadata Enhancer bổ sung thông tin để nhận diện phần dữ liệu không thể khớp trước khi mở file. Dataset Materializer lưu kết quả tính trước nếu nhiều truy vấn lặp lại cùng phép biến đổi và chấp nhận độ trễ refresh. Manifest xác định chính xác danh sách đầu vào, đặc biệt khi listing tốn thời gian hoặc không biểu diễn đúng một phiên bản đã công bố. Ba cách này tối ưu ba công việc khác nhau: chọn file, tính kết quả và xác định tập file.

## Chọn theo trách nhiệm cập nhật

Normalizer đặt dữ kiện ở nơi có trách nhiệm quản lý chúng; Denormalizer sao chép có chủ đích để giảm số phép join. Cần phân biệt thuộc tính tại thời điểm giao dịch với thuộc tính hiện tại. Không có thiết kế nào tự bảo đảm nhanh hoặc đúng nếu chưa đo workload, xác định grain và kiểm tra tính đầy đủ. Bước tiếp theo là Data Quality: xác nhận dữ liệu được tổ chức tốt vẫn giữ đúng nội dung khi cập nhật, retry và công bố.""",
            """Imagine a lakehouse operations team on November 15, 2026. The finance dashboard needs daily sales in under two minutes, while reconciliation needs six months of transactions for one customer. The `orders` table already has a daily layout, yet a customer lookup opens many files. Creating a directory for every customer quickly introduces thousands of small storage groups. A separate dashboard repeats the same expensive join every time it loads. These are not simply compute capacity problems. The physical and logical representation determines which work a reader must perform.

## Reduce the amount of data accessed

Horizontal Partitioner organizes complete rows around a useful selection key such as business date or region. Vertical Partitioner separates attributes that have different access patterns, retaining a reliable relationship between the pieces. In a columnar format, measure projection first: a separate table is not always necessary. Bucket groups a high-cardinality equality key into a bounded number of containers. Sorter is useful when range predicates dominate and nearby values can be placed together in narrower file ranges. A different layout may optimize a different query, so start with representative workload measurements rather than one universal partition key.

## Remove repeated work from the read path

Metadata Enhancer records evidence that can rule out irrelevant blocks without scanning their contents. Dataset Materializer persists an expensive computation when consumers can accept a defined refresh interval. Manifest establishes an explicit file set instead of treating a fresh directory listing as the published input. These patterns address separate costs: candidate selection, computation, and discovery. They can coexist, but a file list alone does not validate the contents or make the write idempotent.

## Define who owns each fact

Normalizer separates entities so that changes have an authoritative location. Denormalizer deliberately duplicates selected attributes to remove joins from recurring queries. Decide whether the copied value describes the transaction at the time it happened or the current reference state. Neither storage layout nor a successful write proves business correctness. Compare representative plans and bytes, validate row identity and freshness, and check recovery behavior. Data Quality builds on those contracts by testing the dataset before and after it is published.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Phân vùng", "Partitioning"),
                "items": ["horizontal-partitioner", "vertical-partitioner"],
            },
            {
                "label": bilingual("Gom nhóm và sắp xếp", "Clustering"),
                "items": ["bucket", "sorter"],
            },
            {
                "label": bilingual("Tối ưu đường đọc", "Read optimization"),
                "items": ["metadata-enhancer", "dataset-materializer", "manifest"],
            },
            {
                "label": bilingual("Biểu diễn dữ liệu", "Data representation"),
                "items": ["normalizer", "denormalizer"],
            },
        ],
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Partitioning",
                "url": "https://iceberg.apache.org/docs/1.9.0/partitioning/",
                "note": "Hidden partitioning, filtering on source columns.",
            },
            {
                "title": "Apache Parquet — File Format",
                "url": "https://parquet.apache.org/docs/file-format/",
                "note": "Column chunks and file footer metadata.",
            },
            {
                "title": "PostgreSQL 16 — Materialized Views",
                "url": "https://www.postgresql.org/docs/16/rules-materializedviews.html",
                "note": "Materialized results are persisted and can become stale.",
            },
            {
                "title": "Amazon Redshift — Using a manifest to specify data files",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/loading-data-files-using-manifest.html",
                "note": "Explicit file list and mandatory flag default false.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Primary key, uniqueness and foreign key enforcement.",
            },
        ],
    },
    {
        "id": P("horizontal-partitioner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Horizontal Partitioner"),
        "summary": bilingual(
            "Chia nhóm dòng theo khóa thường dùng để lọc.",
            "Organize rows by a frequently filtered key.",
        ),
        "reading": bilingual(
            """## Báo cáo một ngày không cần đọc cả tháng

Xét `order_events` trong một lakehouse giả định ngày 15/11/2026. Bảng chứa 30 ngày, trung bình 40 GB mỗi ngày, tổng cộng 1.200 GB dữ liệu nén. 85% lượt đọc lọc một ngày nghiệp vụ theo UTC; một số truy vấn theo `customer_id` không có ngày. Mỗi ngày có khoảng 200.000 khách hàng khác nhau. Đội vận hành muốn giảm I/O cho báo cáo ngày mà không tạo một nhóm file cho từng khách hàng. Số GB là giả định để so sánh phạm vi ứng viên, không phải số đo Spark thực tế.

## Từ predicate tới phạm vi lưu trữ

Horizontal Partitioner đưa các dòng có cùng giá trị phân vùng vào một nhóm vật lý. Chọn ngày của `event_time` thay vì `customer_id` cho workload này. Khi filter chỉ bao phủ ngày 15/11, engine có cơ hội loại 29 nhóm ngày trước khi mở file dữ liệu. Mức 40 GB là tổng kích thước file của ngày đó, không phải cam kết query sẽ đọc đúng 40 GB. Column projection, metadata của file, delete file và compression còn ảnh hưởng đến I/O.

::fig storage-horizontal-pruning

Trong Iceberg 1.9.0 với Spark catalog đã cấu hình, có thể khai báo transform `days(event_time)`. Người đọc lọc cột gốc; Iceberg dùng partition metadata để suy ra phạm vi tương ứng. Đây là hidden partitioning, khác với việc ứng dụng phải tự tính cột thư mục. Với PostgreSQL 16, partition dạng range cũng cho phép loại partition không phù hợp; hai đầu khoảng phải được định nghĩa rõ.

```sql
CREATE TABLE orders_daily (
    event_id BIGINT,
    event_time TIMESTAMP,
    amount DECIMAL(12,2)
) PARTITION BY RANGE (event_time);
CREATE TABLE orders_20261115 PARTITION OF orders_daily
FOR VALUES FROM ('2026-11-15') TO ('2026-11-16');
```

## Điều kiện để giảm được phạm vi đọc

Dữ liệu phải được tổ chức theo thời gian nghiệp vụ mà truy vấn thực sự dùng. Nếu nhà cung cấp chuyển sang giờ địa phương, cần thống nhất phép đổi ngày, không đổi nghĩa của báo cáo mà vẫn giữ tên cũ. Khoảng từ đầu ngày đến trước đầu ngày tiếp theo không bỏ sót phần giây lẻ ở cuối ngày. Kiểm tra query plan và số file ứng viên thay vì suy luận từ tên thư mục. Không có filter ngày thì không có cơ sở loại toàn bộ các nhóm ngày chỉ nhờ layout này.

Ngày đến muộn cũng không được xếp vào ngày nhận một cách tùy tiện. Một giao dịch ngày 15 được ingest ngày 16 vẫn thuộc ngày nghiệp vụ 15. Việc sửa nhóm 15 phải phối hợp với quy tắc retry và công bố phiên bản.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 15/11 23:59 | Có giao dịch cuối ngày chưa tới | Số liệu tạm thời |
| 16/11 00:10 | Writer chia theo ngày nhận thay vì ngày sự kiện | Báo cáo ngày 15 thiếu giao dịch |
| 16/11 01:00 | Truy vấn chỉ đọc nhóm ngày 15 | Không tìm thấy giao dịch nằm sai nhóm |

Lỗi ở đây là contract phân vùng, không phải prune tự làm mất dữ liệu nếu truy vấn dùng đúng predicate trên cột gốc trong Iceberg. Bảng mô tả một writer và reader tự quản lý đường dẫn theo ngày nhận sai.

## Chi phí và giới hạn

Chia theo giờ có thể giảm phạm vi truy vấn ngắn nhưng tăng số nhóm cần quản lý. Iceberg cho phép đổi partition spec mà không tự viết lại file cũ; trong thời gian chuyển tiếp, dữ liệu tháng và ngày có thể cùng tồn tại nếu spec cũ theo tháng. Phải đo riêng dữ liệu lịch sử trước khi hứa cải thiện. PostgreSQL cũng cảnh báo quá nhiều partition có thể tăng thời gian lập kế hoạch và bộ nhớ. Nếu truy vấn tra một khách hàng xuyên ngày mới là trọng tâm, Bucket hoặc Sorter đáng thử. Không tăng số nhóm chỉ vì số core của cluster tăng: partition lưu trữ và partition thực thi không phải một khái niệm.""",
            """## A one-day query should not need a month

Consider `order_events` on November 15, 2026, in a hypothetical lakehouse. Thirty days of history occupy 1,200 GB of compressed data, with an average of 40 GB per day. Eighty-five percent of queries select one UTC business day. A smaller group looks up a `customer_id` across all thirty days. There are approximately 200,000 distinct customers in each day. The objective is to reduce the daily dashboard's read work without introducing a storage group for every customer. These volumes are illustrative candidate-file sizes, not measured runtime I/O.

## Turn predicates into storage boundaries

Horizontal Partitioner groups entire rows by a selected attribute. Here, business date is a useful physical boundary because it matches the dominant predicate. A reader interested only in November 15 can rule out the other twenty-nine days before accessing their contents. The 40 GB figure represents the total compressed file size in the selected day, not a promise about bytes transferred. Projection, file statistics, compression and any applicable delete files can change the actual work.

::fig storage-horizontal-pruning

An Iceberg 1.9.0 table accessed through a configured Spark catalog can use the `days(event_time)` transform. Readers express their predicates on the original timestamp instead of constructing directory paths themselves. Hidden partitioning derives the appropriate partition filter from that expression. PostgreSQL 16 offers a different implementation, declarative range partitions, whose boundaries need to be specified explicitly.

```sql
CREATE TABLE orders_daily (
    event_id BIGINT,
    event_time TIMESTAMP,
    amount DECIMAL(12,2)
) PARTITION BY RANGE (event_time);
CREATE TABLE orders_20261115 PARTITION OF orders_daily
FOR VALUES FROM ('2026-11-15') TO ('2026-11-16');
```

## The physical key must reflect the business contract

A day means something precise. A UTC report and a local-calendar report may have different boundaries. Use a documented time convention and a half-open interval, from the beginning of one day to the beginning of the next. This avoids excluding timestamps in the final fractional second. Inspect the actual query plan and candidate files; a directory name alone is not evidence of pruning. A customer lookup without a day predicate has no basis to eliminate an entire day solely because of this layout.

Late arrivals must follow the same rule. An event that belongs to November 15 but arrives on November 16 should still contribute to November 15. Updating that day requires a publication and retry contract. It is a different concern from choosing the partition key.

## What goes wrong

| Time | State | Reader observation |
|---|---|---|
| Nov 15 23:59 | A final event has not arrived | Provisional totals |
| Nov 16 00:10 | A custom writer routes by arrival date | November 15 is missing an event |
| Nov 16 01:00 | Reader opens only the November 15 path | The misplaced event is absent |

This is a failure of a manually managed layout and its reader contract. It is not a claim that Iceberg pruning discards valid matches when its source-column predicate and metadata are correct.

## Cost and alternatives

Hourly groups can benefit shorter queries but increase the number of storage groups. Iceberg supports partition evolution without rewriting existing files: if old files were grouped by month, those files coexist with the newer daily layout. Benchmark historical reads separately before promising an improvement. PostgreSQL likewise documents planning and memory costs from excessive partition counts. If customer lookups across dates become the primary workload, evaluate Bucket or Sorter instead. A physical partition does not correspond one-to-one with an execution task, so increasing cluster cores is not a reason by itself to increase storage partition cardinality.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Table Partitioning",
                "url": "https://www.postgresql.org/docs/16/ddl-partitioning.html",
                "note": "Range boundaries, partition pruning, planning and partition count.",
            },
            {
                "title": "Iceberg 1.9.0 — Partitioning",
                "url": "https://iceberg.apache.org/docs/1.9.0/partitioning/",
                "note": "Hidden partitioning, filtering on source columns.",
            },
            {
                "title": "Iceberg 1.9.0 — Evolution",
                "url": "https://iceberg.apache.org/docs/1.9.0/evolution/",
                "note": "Old layouts remain after partition and sort order changes.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark DDL",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-ddl/",
                "note": "Partition transforms and sort order DDL.",
            },
        ],
    },
    {
        "id": P("vertical-partitioner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Vertical Partitioner"),
        "summary": bilingual(
            "Tách nhóm thuộc tính để giảm công việc đọc và cập nhật.",
            "Separate attributes with distinct access patterns.",
        ),
        "reading": bilingual(
            """## Bảng rộng nhưng workload hẹp

Ngày 15/11/2026, hệ thống giám sát thiết bị giả định có bảng `device_samples` gồm 10 triệu dòng. Mỗi dòng chứa `sample_id`, `device_id`, `event_time`, `temperature`, `status` và `diagnostics_blob`. Nhóm cột phục vụ giám sát thường ngày chiếm khoảng 100 byte mỗi dòng, còn phần chẩn đoán trung bình 900 byte, chưa tính compression hay overhead. 95% lượt truy vấn chỉ dùng nhóm đầu. 5% cần đủ nội dung khi điều tra lỗi. Hiện các file JSON được đọc theo cả bản ghi và nhóm muốn giảm lượng dữ liệu phải chuyển tới job theo dõi, trong khi vẫn giữ được dữ liệu gốc phục vụ điều tra.

## Tách theo cách sử dụng

Vertical Partitioner tạo `sample_core` và `sample_diagnostics`. Hai phần cùng giữ `sample_id`; bảng thứ nhất chứa thông tin đo, bảng thứ hai chứa nội dung chẩn đoán. Giả sử khóa bổ sung dài 8 byte, tổng phần lõi khoảng 1 GB và phần chẩn đoán khoảng 9,08 GB theo mô hình không nén. Job theo dõi chỉ đọc phần lõi. Đổi lại, truy vấn điều tra phải lấy hai phần. Mục tiêu là tối ưu truy cập, khác với mục đích xóa dữ liệu cá nhân ở family Security.

::fig storage-vertical-columns

Để ghép lại, cần bảo đảm một `sample_id` tương ứng tối đa một bản ghi chẩn đoán trong revision đang công bố. Không ghép theo `device_id`: một thiết bị có nhiều lần đo. Với nguồn có phần chẩn đoán tùy chọn, có thể dùng left join và giữ mẫu thiếu chi tiết; nếu phần chi tiết bắt buộc, trạng thái thiếu phải được báo lỗi chứ không chỉ đổi kiểu join.

```sql
SELECT c.sample_id, c.temperature, d.diagnostics_blob
FROM sample_core AS c
LEFT JOIN sample_diagnostics AS d
  ON c.sample_id = d.sample_id;
```

## Điều kiện: cùng phiên bản và đúng cardinality

Giả định cả hai bảng dùng `sample_id` duy nhất cho mỗi revision. Nếu writer cập nhật lại `sample_core` nhưng thất bại trước khi ghi chi tiết, một truy vấn kết hợp có thể đọc hai revision khác nhau. Công bố theo một cặp version đã xác minh hoặc, nếu cùng PostgreSQL, ghi trong một transaction chung. Không coi hai commit ở hai bảng lakehouse là một transaction đa bảng. Cần lưu bằng chứng count và key coverage; hai bảng cùng có 10 triệu dòng vẫn có thể thiếu và trùng khóa bù cho nhau.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | Hai bảng ở revision 4 | Chi tiết khớp mẫu đo |
| 08:05 | `sample_core` revision 5 được ghi | Mẫu đo mới |
| 08:06 | Ghi `sample_diagnostics` thất bại | Chi tiết cũ hoặc thiếu |
| 08:10 | Reader lấy bản mới nhất của mỗi bảng | Bản ghi kết hợp sai phiên bản |

## Không nhầm với column pruning

Parquet tổ chức dữ liệu theo nhóm dòng và column chunk; reader phù hợp có thể đọc các cột được yêu cầu mà không phải lấy toàn bộ payload của mọi cột. Khi chuyển sang Parquet, cần thử projection trên một bảng trước. Lợi ích của hai bảng có thể vẫn tồn tại nếu phần chi tiết có chu kỳ refresh, file size, hoặc nhu cầu đọc khác hẳn. Tuy nhiên, không thể hứa giảm đúng 90% I/O trên Parquet chỉ dựa vào tỷ lệ byte thô. Với PostgreSQL, primary key hoặc unique constraint kiểm soát cardinality của quan hệ; trên các file tự quản lý phải có bước kiểm tra tương ứng.

## Đổi lại điều gì

Tách thêm bảng tạo thêm khóa, metadata, việc công bố, kiểm tra và phép join. Nếu hầu hết người đọc cần cả hai phần hoặc projection đã đủ nhanh, một bảng dạng cột đơn giản có thể tốt hơn. Nếu thuộc tính lặp lại vì phụ thuộc vào một thực thể khác, chẳng hạn model thiết bị, hãy xem Normalizer thay vì chỉ chia cột của từng mẫu. Cả hai cách đều cần đo workload chứ không dựa vào số cột làm tiêu chí duy nhất.""",
            """## A wide record with a narrow read path

On November 15, 2026, a hypothetical device monitoring service stores ten million rows in `device_samples`. Every row contains `sample_id`, `device_id`, `event_time`, `temperature`, `status`, and a large `diagnostics_blob`. The monitoring attributes occupy approximately 100 bytes per record; diagnostic information averages another 900 bytes before compression and storage overhead. Ninety-five percent of queries need only the first group. The remaining five percent reconstruct the complete record during an incident. The existing JSON read path consumes whole records. The engineering objective is to reduce data movement for monitoring while preserving the complete evidence used for diagnosis.

## Separate the two access paths

Vertical Partitioner creates `sample_core` and `sample_diagnostics`. Both contain `sample_id`, with the monitoring fields in the former and the large payload in the latter. Assuming an additional eight-byte key in the diagnostic table, the simple uncompressed model estimates about 1 GB of core data and 9.08 GB of diagnostics. Monitoring can read the core alone. Incident analysis retrieves both. The objective is storage and access efficiency, rather than the personal data removal specialization of this pattern in Security.

::fig storage-vertical-columns

Reconstruction depends on a stable row identity. Each `sample_id` must have no more than one diagnostic record in the published revision. Joining on `device_id` would combine several readings from the same device. If diagnostic information is optional, a left join retains samples that lack it. If it is mandatory, an absent row is a data quality problem; switching join types does not repair the missing information.

```sql
SELECT c.sample_id, c.temperature, d.diagnostics_blob
FROM sample_core AS c
LEFT JOIN sample_diagnostics AS d
  ON c.sample_id = d.sample_id;
```

## Publish matching versions

Suppose both tables enforce unique sample identifiers within each revision. A writer may still publish a new core table and fail before its corresponding diagnostic update. Selecting the latest version of each table independently could expose a combination that never existed in the source. A publication mechanism should identify the validated pair of versions. If both tables are in the same PostgreSQL database, a shared transaction is another option. Independent commits to two lakehouse tables must not be assumed to form a multi-table transaction.

Validate key coverage as well as row counts. Two tables can each contain ten million rows while a missing identifier is offset by a duplicated one. For mutable records, decide whether the two sides represent a replacement or a historical revision and retain that definition during retry.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Both tables at revision 4 | Matching measurements and detail |
| 08:05 | `sample_core` revision 5 is written | New measurements |
| 08:06 | Diagnostic write fails | Old or missing detail |
| 08:10 | Reader selects latest versions independently | Mixed revision record |

## Compare with column projection first

Parquet organizes data into row groups containing column chunks. A capable reader can project selected columns without reading all payload columns. If the storage format changes to Parquet, benchmark a projected query on one table before introducing another. Separate tables may remain worthwhile when the diagnostic data has a different refresh cadence, file layout, or read pattern. However, the raw 90% payload share is not a measured Parquet I/O reduction. PostgreSQL primary and unique constraints can enforce reconstruction cardinality; independently managed files need corresponding validation.

## Trade-offs

A physical split adds keys, metadata, publication work and a reconstruction join. When most consumers need both pieces, or column projection already meets latency targets, a single columnar table may be preferable. If the duplicated attributes describe a separate business entity, such as a device model rather than a sample, consider Normalizer. Choose based on measured access and update patterns rather than column count alone.""",
        ),
        "sources": [
            {
                "title": "Apache Parquet — File Format",
                "url": "https://parquet.apache.org/docs/file-format/",
                "note": "Column chunks and file footer metadata.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Primary key, uniqueness and foreign key enforcement.",
            },
            {
                "title": "PostgreSQL 16 — Table Expressions",
                "url": "https://www.postgresql.org/docs/16/queries-table-expressions.html",
                "note": "Join semantics and row multiplicity.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "Read Committed statement snapshot; Repeatable Read transaction snapshot.",
            },
        ],
    },
    {
        "id": P("bucket"),
        "kind": "pattern",
        "group": G,
        "title": vi("Bucket"),
        "summary": bilingual(
            "Gom khóa nhiều giá trị vào số nhóm hữu hạn.",
            "Group high-cardinality keys into a bounded set of containers.",
        ),
        "reading": bilingual(
            """## Tra cứu khách hàng trên dữ liệu lớn

Giả sử ngày 15/11/2026, `customer_events` có 600 GB dữ liệu cho một tháng và 2 triệu `customer_id`. Các lượt điều tra chủ yếu tìm một khách hàng bằng equality; báo cáo khoảng theo ID không quan trọng. Tạo một partition cho từng ID làm số nhóm tăng theo số khách hàng. Đội dùng Iceberg 1.9.0 format v2, muốn giữ số nhóm phân vùng theo ID không quá 64 trong layout thử nghiệm, không tính các spec lịch sử. Trước khi thay đổi, nhóm đo kích thước file ứng viên của các lookup, không chỉ thời gian query.

## Băm để gom nhiều khóa

Bucket ánh xạ mỗi khóa vào một trong N nhóm. Trong Iceberg, transform `bucket(64, customer_id)` dùng hàm hash được định nghĩa bởi table specification. Hai khách hàng khác nhau có thể vào cùng bucket. Khi predicate xác định một ID, engine có thể loại các bucket không thể chứa ID đó rồi đọc và lọc các ứng viên trong bucket còn lại. Nếu phân phối byte hoàn toàn đều, một bucket có khoảng 600/64 = 9,375 GB. Đây là phép ước lượng lý tưởng, không phải bảo đảm file hoặc query chỉ đọc lượng đó.

::fig storage-bucket-routing

Ví dụ tạo bảng Iceberg bằng Spark SQL, với catalog `lake` đã được cấu hình:

```sql
CREATE TABLE lake.analytics.customer_events (
    event_id BIGINT,
    customer_id BIGINT,
    event_time TIMESTAMP
) USING iceberg
PARTITIONED BY (bucket(64, customer_id));
```

Không cần tính hash trong query ứng dụng khi reader hỗ trợ hidden partitioning. Vẫn phải có predicate `customer_id = ...` để phân biệt các ID cùng bucket. Bucket là kỹ thuật gom vật lý, không phải index chỉ đến đúng một dòng, cũng không phải bảo đảm join không shuffle. Để bỏ được shuffle, engine phải nhận diện và sử dụng phân phối tương thích ở cả hai phía; điều đó cần kiểm tra riêng bằng execution plan.

## Điều kiện và thay đổi layout

Cần giữ đúng semantics hash, kiểu khóa và partition spec. Không tự thay bằng phép modulo ID vì một hash khác có thể định tuyến cùng giá trị sang nhóm khác. Hash phân phối khóa không làm một khách hàng rất lớn tự tách thành nhiều bucket: tất cả dòng có cùng khóa vẫn vào cùng một nhóm theo spec. Đo phân phối dung lượng, không chỉ số ID.

Nếu đổi từ 32 sang 64 bucket, Iceberg lưu spec của file cũ. Reader đúng phải lập kế hoạch với từng spec; các file cũ không tự đổi vị trí. Việc cố đọc duy nhất đường dẫn bucket mới bỏ qua dữ liệu lịch sử. Muốn có một layout mới đồng nhất phải lên kế hoạch rewrite và kiểm tra chi phí.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | File lịch sử theo spec 32 bucket | Tra cứu đủ lịch sử |
| 09:00 | Đổi spec thành 64 bucket | File mới theo spec mới |
| 09:05 | Reader tự đọc đường dẫn của spec 64 | Thiếu dữ liệu theo spec 32 |
| 10:00 | Reader dùng metadata của cả hai spec | Lấy đủ ứng viên để lọc |

## Chi phí và hướng khác

Bucket phù hợp với equality nhưng không gom các giá trị ID gần nhau thành khoảng liên tục. Với query theo khoảng thời gian nên kết hợp Horizontal Partitioner hoặc Sorter nếu layout và ngân sách cho phép. Tăng số bucket có thể giảm lượng dữ liệu trung bình của lookup nhưng tạo thêm nhóm và file nhỏ nếu lượng ghi mỗi lượt thấp. Một bucket nóng có thể vẫn quyết định latency. Trước khi chọn 64 thay vì 32, hãy so phân phối file size, byte ứng viên và chi phí ghi dưới workload thật. Nếu lookup đơn lẻ cần độ trễ mili giây, một serving store có index có thể phù hợp hơn việc mở file lakehouse.""",
            """## Customer lookups without millions of groups

On November 15, 2026, imagine a `customer_events` table holding 600 GB for a month and two million distinct `customer_id` values. Investigations normally select an exact customer; numerical ranges of customer identifiers are not important. Giving every customer a physical partition would make the number of storage groups grow with the number of customers. The team uses Iceberg 1.9.0 with format v2 and wants no more than 64 customer-based groups in the experimental partition spec, excluding older specs. It will compare candidate file sizes before and after the change rather than drawing conclusions from one elapsed-time measurement.

## Hash many keys into a bounded set

Bucket maps a key into one of N containers. In Iceberg, `bucket(64, customer_id)` uses the hash transformation defined in the table specification. Different customers can share a bucket. An equality predicate can eliminate buckets that cannot contain the requested key; the remaining records still need to be filtered. With perfectly balanced byte volume, a bucket would contain 600/64, or 9.375 GB. This idealized average is not a promise about the amount a particular query will read.

::fig storage-bucket-routing

With a configured Spark Iceberg catalog called `lake`, a possible definition is:

```sql
CREATE TABLE lake.analytics.customer_events (
    event_id BIGINT,
    customer_id BIGINT,
    event_time TIMESTAMP
) USING iceberg
PARTITIONED BY (bucket(64, customer_id));
```

A reader that understands hidden partitioning can derive the bucket filter from the customer predicate. Do not replace the equality predicate with a bucket predicate and return every customer in that bucket. This is storage grouping, not a row-level index. Nor does it automatically guarantee a shuffle-free join: the execution engine has to recognize and exploit compatible distributions on both sides. Inspect that plan separately.

## Preserve the transform and version

Hash semantics, key types and partition specs matter. An application that substitutes its own modulo rule may route a value differently from the format's defined transformation. A well-distributed hash also does not split a very heavy customer across buckets. All rows for that key map to the same bucket within the same spec. Measure byte distribution and write volume as well as counts of distinct keys.

Iceberg partition evolution allows a change from 32 to 64 buckets. The original files retain their old spec and layout; a compatible reader plans them using their own metadata. Opening just the path calculated for the new spec is not a correct way to query historical data. Achieving a physically uniform new layout requires a planned rewrite and a separate estimate of its cost.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Historical files use 32 buckets | Complete lookups |
| 09:00 | Spec changes to 64 buckets | New files use new spec |
| 09:05 | Custom reader opens only a new-spec path | Missing old records |
| 10:00 | Reader plans both specs | Complete candidate set for filtering |

## Alternatives and costs

Hash buckets benefit equality selection; they do not preserve numerical proximity between identifiers. For a range-oriented workload, consider Horizontal Partitioner or Sorter. Increasing the number of buckets can decrease the average bytes in a group, but low-volume writes may create more small files. A single hot bucket can still dominate query latency. Compare candidate bytes, file size distribution, and write cost before choosing 64 instead of 32. When a single-key lookup must return in milliseconds, an indexed serving store may be a better fit than a lakehouse scan.""",
        ),
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Partitioning",
                "url": "https://iceberg.apache.org/docs/1.9.0/partitioning/",
                "note": "Hidden partitioning, filtering on source columns.",
            },
            {
                "title": "Apache Iceberg — Table Specification",
                "url": "https://iceberg.apache.org/spec/",
                "note": "V2 bucket hash, manifest entries, field-level metrics and conservative bounds; scope restricted to V2 semantics.",
            },
            {
                "title": "Iceberg 1.9.0 — Evolution",
                "url": "https://iceberg.apache.org/docs/1.9.0/evolution/",
                "note": "Old layouts remain after partition and sort order changes.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark DDL",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-ddl/",
                "note": "Partition transforms and sort order DDL.",
            },
        ],
    },
    {
        "id": P("sorter"),
        "kind": "pattern",
        "group": G,
        "title": vi("Sorter"),
        "summary": bilingual(
            "Tổ chức file để các giá trị gần nhau nằm gần nhau.",
            "Organize stored blocks around nearby values.",
        ),
        "reading": bilingual(
            """## File đúng ngày nhưng vẫn phải mở gần hết

Ngày 15/11/2026, giả sử `sensor_readings` có 24 file cùng kích thước 1 GB, tất cả thuộc một partition ngày. Các phép đo đến không theo thứ tự event time, nên mỗi file có dữ liệu rải khắp 24 giờ. Dashboard thường truy vấn một giờ. Ngay cả sau khi loại các ngày khác, khoảng thời gian của mỗi file vẫn giao với giờ cần đọc. Nhóm không muốn thêm partition theo giờ vì writer nhỏ và nhiều lần ghi; họ muốn giữ layout ngày nhưng giảm số file ứng viên. Mô hình dưới đây bỏ qua chênh lệch compression và delete file.

## Sắp xếp để thu hẹp khoảng giá trị

Sorter tổ chức dữ liệu khi ghi hoặc rewrite. Nếu các dòng gần nhau về `event_time` được đóng vào cùng file và file boundaries gần trùng giờ, mỗi file có khoảng min/max hẹp hơn. Trong mô hình lý tưởng 24 file, một file mỗi giờ, truy vấn từ 10:00 đến trước 11:00 chỉ cần một file ứng viên thay vì 24. Đây là kết quả giả định của việc phân phối và đóng file, không phải cam kết rằng cứ gọi sort sẽ tạo đúng 24 file. Nếu chỉ sort từng file đã trộn mà không thay đổi tập dòng của file, min/max của file vẫn như cũ.

::fig storage-sort-ranges

Iceberg 1.9.0 cho phép khai báo thứ tự ghi và dùng procedure `rewrite_data_files` với chiến lược `sort` để tổ chức lại file được chọn. Việc thay đổi sort order trong metadata không tự viết lại dữ liệu đã tồn tại. Một phép thử với catalog `lake` và bảng đã được cấu hình extensions có thể chỉ định:

```sql
CALL lake.system.rewrite_data_files(
    table => 'analytics.sensor_readings',
    strategy => 'sort',
    sort_order => 'event_time ASC NULLS LAST'
);
```

Không dựa vào tên procedure để khẳng định mọi file được rewrite; phải xem phạm vi chọn file và kết quả trả về. Cũng không có bảo đảm thứ tự toàn cục của kết quả SELECT. Nếu người dùng cần thứ tự hiển thị, truy vấn phải có `ORDER BY`.

## Chọn khóa dẫn đầu và theo dõi file mới

Với sort key ghép `(device_id, event_time)`, các dòng được ưu tiên nhóm theo thiết bị. Truy vấn chỉ lọc giờ có thể vẫn giao với rất nhiều file nếu mỗi thiết bị có dữ liệu cả ngày. Ngược lại, sort theo thời gian có thể kém hữu ích cho truy vấn theo thiết bị xuyên ngày. Chọn khóa dẫn đầu từ phân bố predicate, sau đó kiểm tra thực tế các khoảng file và row group. Khi có dữ liệu đến muộn, file append có thể phá tính hẹp của các khoảng; cần bảo trì theo ngưỡng đo được, không chỉ lịch cố định.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | 24 file có khoảng thời gian rộng | 24 file ứng viên |
| 08:10 | Chỉ đổi sort order trong metadata | File cũ vẫn rộng |
| 08:20 | Sort riêng bên trong từng file cũ | Khoảng file vẫn rộng |
| 09:00 | Rewrite nhóm file, khoảng giờ hẹp | Một file ứng viên trong mô hình lý tưởng |

## Chi phí và lựa chọn khác

Sort tiêu tốn CPU, bộ nhớ và có thể cần trao đổi dữ liệu để tạo miền giá trị tốt hơn. Chi phí ghi phải được bù bởi số truy vấn lặp lại. Nếu mỗi file đã chỉ chứa một giờ, rewrite thêm có thể ít lợi ích; nếu predicate chủ yếu theo equality trên ID nhiều giá trị, Bucket đáng cân nhắc. Metadata Enhancer bổ sung thống kê để engine nhận ra những khoảng không khớp, nhưng không tự sắp xếp dòng. Hai pattern bổ trợ nhau. Đo tỷ lệ file bị loại, byte đọc, latency và chi phí bảo trì trên cùng một tập dữ liệu trước khi chọn cấu hình lâu dài.""",
            """## Correct day, expensive hour

On November 15, 2026, imagine a `sensor_readings` table containing twenty-four 1 GB files in a single daily partition. Measurements arrive out of event-time order, so every file contains readings spread over most of the day. Dashboards usually request one hour. Even after partition pruning excludes other days, the time range of every file overlaps the requested interval. The writers are small and append frequently, making an additional hourly partition unattractive. The team wants to reduce file candidates without replacing the daily layout. The example ignores compression differences and delete-file overhead to isolate the effect of ordering.

## Narrow the value ranges during writing

Sorter organizes stored records during a write or rewrite. If neighboring event times are placed in the same file and file boundaries happen to align with hours, file-level minimum and maximum timestamps become narrower. In the idealized twenty-four-file layout, a query from 10:00 inclusive to 11:00 exclusive has one candidate file rather than twenty-four. This is an illustrative outcome of distribution and file construction, not a guarantee of a sorting API. Merely sorting the existing rows inside each mixed file does not change that file's value bounds.

::fig storage-sort-ranges

Iceberg 1.9.0 supports declaring a write order and invoking `rewrite_data_files` with the sort strategy. Changing sort order metadata does not reorganize data files already written. With a configured `lake` catalog and Spark Iceberg extensions, a trial could specify:

```sql
CALL lake.system.rewrite_data_files(
    table => 'analytics.sensor_readings',
    strategy => 'sort',
    sort_order => 'event_time ASC NULLS LAST'
);
```

Inspect which files the operation selects and the number actually rewritten; the procedure name is not evidence that every file was reorganized. Storage sorting also does not guarantee globally ordered SQL results. A consumer requiring a particular result order should express it with `ORDER BY`.

## Select the leading field deliberately

A composite order of `(device_id, event_time)` prioritizes grouping by device. An hour-only predicate may still overlap many files if each device has readings throughout the day. Conversely, a time-first layout may provide less benefit for a device lookup across dates. Select the leading field using actual predicate frequency and inspect the resulting file and row-group ranges. Late arriving records can widen the ranges of newly appended files. Maintenance should therefore be driven by observed degradation rather than merely the presence of a daily schedule.

Check the physical distribution as well as the logical sort expression. A job that sorts only small independent inputs may leave overlapping ranges between files. Whether those ranges are narrow enough is an empirical question, not something inferred from the existence of a sort key in table metadata.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Twenty-four broad time ranges | Twenty-four candidate files |
| 08:10 | Sort order metadata changes | Historical ranges unchanged |
| 08:20 | Old files sorted independently | File bounds still broad |
| 09:00 | File group rewritten into narrow ranges | One candidate in ideal model |

## Trade-offs

Sorting consumes CPU and memory and may require data exchange to create useful ranges. Repeated query savings must justify the extra write and maintenance work. If files already contain one hour each, additional rewriting may offer little benefit. Bucket is worth testing for high-cardinality equality lookups. Metadata Enhancer complements sorting by providing evidence for skipping irrelevant ranges, but statistics themselves do not rearrange records. Benchmark skipped files, read bytes, latency and maintenance cost on the same representative dataset before selecting a long-term layout.""",
        ),
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Evolution",
                "url": "https://iceberg.apache.org/docs/1.9.0/evolution/",
                "note": "Old layouts remain after partition and sort order changes.",
            },
            {
                "title": "Iceberg 1.9.0 — Procedures",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-procedures/",
                "note": "rewrite_data_files sort strategy and rewrite scope.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark DDL",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-ddl/",
                "note": "Partition transforms and sort order DDL.",
            },
            {
                "title": "Apache Iceberg — Table Specification",
                "url": "https://iceberg.apache.org/spec/",
                "note": "V2 bucket hash, manifest entries, field-level metrics and conservative bounds; scope restricted to V2 semantics.",
            },
            {
                "title": "PostgreSQL 16 — SELECT",
                "url": "https://www.postgresql.org/docs/16/sql-select.html",
                "note": "ORDER BY required for guaranteed output ordering.",
            },
        ],
    },
    {
        "id": P("metadata-enhancer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Metadata Enhancer"),
        "summary": bilingual(
            "Dùng thông tin phụ để loại file không thể khớp.",
            "Use auxiliary metadata to eliminate impossible candidates.",
        ),
        "reading": bilingual(
            """## Đọc file chỉ để biết nó không liên quan

Ngày 15/11/2026, bảng `payment_events` giả định có ba file ứng viên trong một partition. F1 chứa `amount_cents` từ 100 đến 2.000; F2 từ 5.000 đến 9.000; F3 chưa có thống kê. Tất cả giá trị trong ví dụ là số nguyên không NULL. Nhóm đối soát thường tìm giao dịch đúng 6.000 cent. Nếu không biết khoảng giá trị của file, reader phải xem cả ba. Mục tiêu là loại file chắc chắn không có kết quả mà không làm mất giao dịch nào, kể cả khi thống kê của một file bị thiếu.

## Dùng metadata để chứng minh không khớp

Metadata Enhancer tạo thông tin mô tả tập dữ liệu ngay khi ghi, chẳng hạn giới hạn dưới và trên của một cột cho mỗi file. F1 có giới hạn trên 2.000 nên không thể chứa 6.000. F2 có khoảng bao phủ 6.000 nhưng chưa chắc có giá trị đó. F3 không đủ bằng chứng để loại. Tập ứng viên là F2 và F3. Predicate vẫn được áp dụng trên dữ liệu thật. Nếu F2 chứa 5.000 và 9.000 nhưng không có 6.000, kết quả từ file đó sẽ rỗng dù metadata cho phép đọc.

::fig storage-metadata-bounds

Iceberg format v2 lưu field metrics trong metadata file, gồm các giới hạn giá trị theo field ID khi có. Giới hạn phải bao phủ mọi giá trị liên quan; chúng có thể rộng hơn miền chính xác. Với số nguyên như ví dụ, nếu giới hạn trên nhỏ hơn giá trị cần tìm, ta có thể bỏ file. Đối với kiểu chuỗi và thống kê bị rút gọn, không tự giả định rằng chúng là giá trị min/max chính xác. Iceberg 1.9.0 có cấu hình `write.metadata.metrics.default` mặc định `truncate(16)` và cho phép chọn mode cho từng cột bằng `write.metadata.metrics.column.<column>`. Không cần bật full cho mọi cột chỉ vì có một predicate quan trọng.

## Ràng buộc tính đúng

Một bảng metadata tự quản lý phải gắn với đúng file bất biến và đúng revision của tập dữ liệu. Nếu F1 bị thay tại cùng đường dẫn bằng file có 6.000 nhưng metadata cũ vẫn ghi upper bound 2.000, pruning sẽ loại nhầm. Không cập nhật con trỏ dataset trước khi metadata mới đã sẵn sàng; nếu không đủ thông tin thì đọc file, không đoán nó không khớp. Với Iceberg, sử dụng metadata do writer tạo và snapshot được công bố thay vì cache bounds tùy tiện ngoài catalog.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | F1 có khoảng 100–2.000 | Loại F1 khi tìm 6.000 |
| 08:05 | Writer tự quản thay F1 bằng bản có 6.000 | Metadata cũ không còn đúng |
| 08:06 | Reader vẫn dùng upper bound 2.000 | Bỏ sót giao dịch |
| 08:10 | Gắn bounds với revision hoặc không prune | Không loại nhầm file mới |

## Theo từng hệ thống và trade-off

Parquet lưu thông tin file ở footer; Iceberg đưa một số metrics lên metadata bảng để hỗ trợ lập kế hoạch trước khi mở file dữ liệu. Spark 3.5.6 có `spark.sql.parquet.filterPushdown` mặc định true cho nguồn Parquet. Đừng đồng nhất việc đẩy predicate tới reader với việc không bao giờ mở file. Cần đo riêng số file mở và số byte đọc. Càng nhiều metrics thì chi phí thu thập và lưu trữ càng tăng; nếu các file đều có miền rất rộng, bounds không loại được nhiều. Khi đó Sorter có thể cải thiện layout; Manifest chỉ xác định tập file và không nhất thiết chứa thống kê của từng cột. Chọn cơ chế dựa trên công việc còn lại sau partition pruning.""",
            """## Avoid reading files merely to discover they are irrelevant

On November 15, 2026, imagine a `payment_events` partition with three candidate files. F1 has `amount_cents` between 100 and 2,000, F2 between 5,000 and 9,000, and F3 lacks statistics. All values in the example are non-null integers. Reconciliation frequently looks for payments of exactly 6,000 cents. Without information about file contents, the reader needs to consider all three files. The goal is to eliminate impossible matches without losing any relevant payments, including when statistics are unavailable. This is a correctness requirement before it is a performance optimization.

## Metadata establishes impossibility, not membership

Metadata Enhancer records auxiliary information about a data block at write time, such as lower and upper bounds for a field. F1 cannot contain 6,000 because its upper bound is 2,000. F2 may contain it, but the range does not prove that it does. F3 has insufficient evidence for exclusion. The safe candidate set is F2 and F3, and the predicate is still applied to actual rows. If F2 contains only 5,000 and 9,000, the file contributes no matching rows even though the planner retained it.

::fig storage-metadata-bounds

Iceberg format v2 supports field metrics in file metadata, including value bounds keyed by field ID when available. Bounds must conservatively enclose the applicable values; they need not be exact extrema. In this integer example an upper bound below the requested value is sufficient to eliminate a file. Do not assume that truncated string bounds represent exact extrema. Iceberg 1.9.0 exposes `write.metadata.metrics.default`, with a default of `truncate(16)`, and supports per-column overrides via `write.metadata.metrics.column.<column>`. Collecting full metrics for every field is not necessarily worthwhile when only a few predicates drive reads.

## Attach statistics to the right revision

A custom metadata table must refer to the correct immutable file and dataset revision. If a writer replaces F1 at the same path with a new file containing 6,000, the old upper bound of 2,000 becomes unsafe. Do not publish a new dataset pointer before its associated metadata is ready. When the reader cannot establish a valid bound, it must retain the file rather than guess that it contains no match. For Iceberg tables, use the published snapshot and writer-generated metadata rather than an independently maintained cache with no version contract.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | F1 range is 100–2,000 | F1 excluded for 6,000 |
| 08:05 | Custom writer replaces F1 with a file containing 6,000 | Old bound invalid |
| 08:06 | Reader still uses 2,000 as upper bound | Matching payment omitted |
| 08:10 | Revision-bound metadata or conservative scan | New file not falsely excluded |

## Compare the costs

Parquet keeps file metadata in its footer; Iceberg exposes selected file metrics at the table metadata layer, allowing planning before data files are opened. Spark 3.5.6 defaults `spark.sql.parquet.filterPushdown` to true for the Parquet source. Predicate pushdown is not equivalent to a guarantee that a file never needs to be opened. Measure file opens and read bytes separately. Additional statistics consume metadata space and write-time work. If every file has a broad overlapping range, collecting bounds may yield few exclusions; Sorter can improve the layout in that situation. A Manifest defines file membership but does not necessarily include field statistics. Determine which read-path cost remains after partition pruning, and optimize that cost explicitly.""",
        ),
        "sources": [
            {
                "title": "Apache Iceberg — Table Specification",
                "url": "https://iceberg.apache.org/spec/",
                "note": "V2 bucket hash, manifest entries, field-level metrics and conservative bounds; scope restricted to V2 semantics.",
            },
            {
                "title": "Iceberg 1.9.0 — Configuration",
                "url": "https://iceberg.apache.org/docs/1.9.0/configuration/",
                "note": "Write metrics mode and defaults.",
            },
            {
                "title": "Apache Parquet — File Format",
                "url": "https://parquet.apache.org/docs/file-format/",
                "note": "Column chunks and file footer metadata.",
            },
            {
                "title": "Spark 3.5.6 — Parquet Files",
                "url": "https://spark.apache.org/docs/3.5.6/sql-data-sources-parquet.html",
                "note": "Partition discovery and Parquet filter pushdown settings.",
            },
        ],
    },
    {
        "id": P("dataset-materializer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Dataset Materializer"),
        "summary": bilingual(
            "Tính trước kết quả lặp lại và quản lý độ mới.",
            "Persist repeated computation under an explicit freshness contract.",
        ),
        "reading": bilingual(
            """## Một phép tổng hợp được tính lại quá nhiều lần

Giả sử ngày 15/11/2026, dashboard `store_sales` chạy trên PostgreSQL 16. Truy vấn tổng hợp bảng `sales` theo ngày và cửa hàng, trung bình tốn 40 giây trong phép đo giả định. Trong một giờ có 60 lượt đọc cùng kết quả, mỗi lần chỉ cần độ mới tối đa 15 phút. Nhóm có thể dành một lần refresh mỗi 10 phút, mỗi lần mất 40 giây nếu tải ổn định. Đọc không được bị chặn bởi refresh. Hiện mọi lượt truy cập chạy lại truy vấn gốc; vấn đề là lặp computation chứ không phải thiếu một partition ngày.

## Lưu kết quả thay vì chỉ lưu câu truy vấn

Dataset Materializer công bố một dataset đã tính, có grain `(sale_date, store_id)`. Thay vì 60 lần chạy phép tính lớn trong một giờ, theo lịch lý tưởng có sáu lần refresh. Tổng công tính lớn giảm từ 2.400 xuống 240 giây theo mô hình giản lược; chưa tính query đọc kết quả, chi phí refresh và tải đồng thời. Người đọc lấy doanh thu đã tính từ materialized view. Kết quả có thể cũ hơn dữ liệu nguồn; cần lưu dấu hiệu phạm vi và thời điểm nguồn đã đọc, không chỉ thời điểm job kết thúc.

::fig storage-materialized-refresh

PostgreSQL 16 có materialized view lưu kết quả vật lý. `REFRESH MATERIALIZED VIEW` thay thế toàn bộ nội dung bằng kết quả truy vấn định nghĩa, không phải tự incremental chỉ vì một số dòng nguồn thay đổi. Nếu view đã có dữ liệu và có unique index hợp lệ bao phủ toàn bộ dòng, chỉ dùng tên cột, có thể dùng `CONCURRENTLY` để không khóa các SELECT đồng thời khỏi view. Ví dụ:

```sql
CREATE MATERIALIZED VIEW store_sales AS
SELECT sale_date, store_id, SUM(amount) AS total_amount
FROM sales
GROUP BY sale_date, store_id;
CREATE UNIQUE INDEX store_sales_key
ON store_sales (sale_date, store_id);
REFRESH MATERIALIZED VIEW CONCURRENTLY store_sales;
```

Giả định `sale_date`, `store_id` không NULL và người chạy là owner. PostgreSQL chỉ cho một refresh tại một thời điểm trên cùng materialized view. Dùng concurrent refresh không có nghĩa không còn chi phí hoặc không thể tranh tài nguyên với workload khác.

## Điều kiện để số liệu còn dùng được

Độ mới phải đo bằng mốc nguồn mà kết quả đại diện. Lịch mỗi 10 phút và thời gian chạy 40 giây dự kiến đủ biên cho SLA 15 phút nếu nguồn cập nhật đúng hạn, refresh thành công và không có backlog. Khi refresh thất bại, bản đã công bố trước vẫn là dữ liệu cũ. Không cập nhật `as_of` sang hiện tại chỉ vì task chạy xong một bước kiểm tra. Cần gắn mốc nguồn với chính revision được công bố và báo trạng thái stale nếu đã vượt ngưỡng. Nếu người dùng cần giao dịch vừa ghi tức thì, một view thường hoặc query trực tiếp mới đáp ứng được yêu cầu.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | Refresh từ dữ liệu đến 08:00 thành công sau 40 giây | Bản 08:00 |
| 08:10 | Refresh lỗi | Vẫn bản 08:00 |
| 08:16 | Dashboard chỉ nhìn lịch chạy | Bản đã quá 15 phút |
| 08:20 | Refresh lại thành công | Bản mới khi công bố |

## Chi phí và phương án thay thế

Materialize tăng storage và tải refresh, nhưng đổi lại giảm việc tính lặp. Nếu các query có predicate hoàn toàn khác nhau, một bản aggregate có thể không đủ chi tiết. Nếu refresh toàn bộ quá đắt, một bảng tổng hợp incremental do ứng dụng quản lý là lựa chọn khác; cần thiết kế xử lý update, delete, late data và retry chứ không chỉ thêm dữ liệu. Denormalizer giảm số phép join bằng cách sao chép thuộc tính; materialization giảm computation lặp, có thể là phép tổng hợp không có join. Hai pattern có thể kết hợp nhưng không đồng nghĩa.""",
            """## One expensive calculation, sixty readers

Consider a hypothetical PostgreSQL 16 dashboard on November 15, 2026. Its `store_sales` query aggregates `sales` by business date and store and takes forty seconds in the illustrative baseline. Sixty requests per hour ask for essentially the same result. The consumers can tolerate at most fifteen minutes of source-data age. The team can schedule a refresh every ten minutes, expected to take forty seconds under stable load, and readers must not be blocked by refresh. Repeated execution of the same aggregate, rather than a missing date partition, is the cost to remove.

## Persist the result, not just the query definition

Dataset Materializer publishes a computed dataset with grain `(sale_date, store_id)`. In the ideal schedule, six expensive refreshes replace sixty executions of the base calculation. The simplified compute-time comparison is 2,400 versus 240 seconds per hour, excluding output scans, refresh overhead, and concurrency effects. Readers access precomputed sales totals. A materialized result may be older than the source, so publication needs to identify the source cutoff it represents, not just the time at which a job finished.

::fig storage-materialized-refresh

PostgreSQL 16 materialized views persist query results. `REFRESH MATERIALIZED VIEW` replaces the full contents using the defining query; a small source change does not automatically turn it into an incremental refresh. A populated view with a qualifying unique index using only column names and covering all rows can be refreshed with `CONCURRENTLY`, without locking out simultaneous selects on the view. For example:

```sql
CREATE MATERIALIZED VIEW store_sales AS
SELECT sale_date, store_id, SUM(amount) AS total_amount
FROM sales
GROUP BY sale_date, store_id;
CREATE UNIQUE INDEX store_sales_key
ON store_sales (sale_date, store_id);
REFRESH MATERIALIZED VIEW CONCURRENTLY store_sales;
```

Assume non-null grouping keys and execution by the view owner. Only one refresh can run against a particular materialized view at a time. Concurrent refresh does not eliminate resource contention or the cost of rebuilding the result.

## Establish a freshness contract

Freshness is measured from the source-data cutoff represented by a published result. A ten-minute schedule and forty-second execution provide a margin against a fifteen-minute SLA when source data arrives on time, refreshes succeed and no backlog forms. If a refresh fails, the previously published data remains old. Never advance `as_of` just because a separate monitoring task succeeded. Tie the source cutoff to the specific published revision, and mark the result stale when its age exceeds the contract. A consumer requiring newly committed sales immediately needs a direct query or another design with a suitable update contract.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Refresh based on 08:00 source cutoff completes forty seconds later | 08:00 result |
| 08:10 | Refresh fails | Still 08:00 result |
| 08:16 | Dashboard trusts schedule alone | Data beyond fifteen-minute limit |
| 08:20 | Refresh succeeds again | New result after publication |

## Trade-offs and alternatives

Materialization trades storage and refresh work for less repeated computation. If consumers need widely different filters and levels of detail, one aggregate may not serve them. If complete refresh is too expensive, an application-maintained incremental aggregate can be considered, but updates, deletes, late data and retries must be represented correctly. Simply appending new totals is not enough. Denormalizer reduces join work by copying selected attributes; materialization reduces repeated computation and can persist an aggregate with no join at all. The patterns can be combined, but their objectives should remain distinct. Test freshness and recovery in addition to comparing query latency.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Materialized Views",
                "url": "https://www.postgresql.org/docs/16/rules-materializedviews.html",
                "note": "Materialized results are persisted and can become stale.",
            },
            {
                "title": "PostgreSQL 16 — REFRESH MATERIALIZED VIEW",
                "url": "https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html",
                "note": "Full replacement, concurrent refresh prerequisites and single refresh per view.",
            },
            {
                "title": "PostgreSQL 16 — CREATE VIEW",
                "url": "https://www.postgresql.org/docs/16/sql-createview.html",
                "note": "Ordinary view does not persist computed result.",
            },
        ],
    },
    {
        "id": P("manifest"),
        "kind": "pattern",
        "group": G,
        "title": vi("Manifest"),
        "summary": bilingual(
            "Cố định tập file mà một lần đọc hay nạp đại diện.",
            "Define the exact file set for a read or load.",
        ),
        "reading": bilingual(
            """## Cùng một lần nạp nhưng hai danh sách đầu vào

Xét batch `supplier_orders` ngày 15/11/2026. Đối tác gửi 120 file CSV, mỗi file khoảng 100 MB, tương ứng 12 GB. Tại 08:00, bộ phận tiếp nhận xác nhận đủ 120 file của revision 7. Lần nạp Redshift đầu tiên gặp sự cố; trước lúc retry, đối tác gửi thêm hai file correction thuộc revision 8 vào cùng prefix. Nếu job liệt kê prefix lại, lần retry không còn đọc đúng dữ liệu của revision 7. Dữ liệu mới có thể hợp lệ nhưng không thuộc batch đã được xác nhận. Nhóm cần khả năng phát lại đúng phiên bản và không bỏ qua file bắt buộc.

## Cố định danh sách đầu vào

Manifest mô tả chính xác những file thuộc một tập dữ liệu đã chọn. Thay vì đọc tất cả object hiện có dưới prefix, producer công bố danh sách 120 đường dẫn đầy đủ của revision 7 sau khi đối soát. Consumer đọc manifest đó, kiểm tra quy tắc bắt buộc, và nạp đúng các file trong danh sách. Hai correction chỉ có mặt trong một manifest revision 8 riêng. Với tên object bất biến và retention đủ, retry revision 7 sử dụng lại cùng manifest nên không vô tình mở rộng phạm vi đầu vào.

::fig storage-manifest-replay

Redshift `COPY ... MANIFEST` đọc danh sách file từ JSON manifest. Mỗi entry chứa URL object đầy đủ; `mandatory` mặc định false, vì vậy phải đặt true cho các file bắt buộc trong ví dụ. Nếu một URL được ghi hai lần, Redshift có thể nạp nó hai lần theo tài liệu. Một entry minh họa trong danh sách có dạng `{"url":"s3://demo-orders/r7/part-001.csv","mandatory":true}`. Cần tạo đủ 120 entry thực tế, không phải chỉ một entry này.

```sql
COPY supplier_orders
FROM 's3://demo-orders/manifests/r7.json'
IAM_ROLE default
MANIFEST CSV IGNOREHEADER 1;
```

Ví dụ giả định default IAM role của cluster được cấu hình và có quyền đọc, bảng đích cùng định dạng CSV có một dòng header; bucket và cluster cùng AWS Region. Không coi manifest là cơ chế cấp quyền hoặc checksum của từng file.

## Điều kiện để phát lại thật sự giống nhau

Danh sách đường dẫn giống nhau chưa chắc nội dung giống nhau nếu đối tác được overwrite cùng object key. Phải có quy ước đường dẫn revision bất biến hoặc cơ chế khóa phiên bản nội dung đã được kiểm chứng cho reader. Không công bố manifest khi file chưa hoàn tất; manifest cần được tạo từ một tập đã kiểm tra đủ, không phải từ bất kỳ kết quả listing nào. Kiểm tra trùng URL, count và revision trước khi cho job đọc. Manifest cũng phải còn truy cập được trong thời gian retention phục vụ replay.

Một lần nạp có thể đã commit nhưng mất phản hồi. Retry cùng manifest vẫn có thể tạo bản ghi trùng nếu dùng append. Cần ledger theo batch và transaction công bố, hoặc cơ chế ghi thay thế theo phạm vi đã thiết kế. Danh sách đầu vào cố định chỉ giải quyết identity của tập file, không giải quyết identity của tác động ghi.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | Revision 7 đủ 120 file | Tập 12 GB dự kiến |
| 08:05 | Nạp lần đầu lỗi hoặc mất phản hồi | Kết quả chưa được xác nhận |
| 08:10 | Hai file correction revision 8 tới | Prefix có 122 file |
| 08:15 | Retry bằng listing mới | Đọc lẫn hai revision |
| 08:20 | Retry dùng manifest r7 bất biến | Đọc đúng 120 file đã chọn |

## Chi phí và ranh giới

Iceberg format v2 dùng manifest và manifest list như thành phần metadata của snapshot để lập kế hoạch file; không đồng nhất JSON manifest Redshift với manifest Iceberg. Trong cả hai, danh sách lớn có chi phí lưu và đọc metadata. Nếu tập đầu vào rất nhỏ, listing đơn giản và nguồn bảo đảm không đổi, manifest riêng có thể không đáng thêm công vận hành. Nếu mục tiêu chỉ là biết khi nào đủ file, Readiness Marker có thể bổ trợ. Nếu cần chọn file theo predicate, Metadata Enhancer bổ sung thống kê. Một manifest hợp lệ không tự chứng minh các dòng bên trong không trùng hoặc đúng schema.""",
            """## The retry has a different input set

Consider a hypothetical `supplier_orders` batch on November 15, 2026. A supplier delivers 120 CSV files of approximately 100 MB each, or 12 GB altogether. At 08:00, the receiving team verifies that all 120 files belonging to revision 7 have arrived. The first Redshift load encounters a failure. Before the retry, the supplier delivers two correction files belonging to revision 8 under the same prefix. A job that lists the prefix again no longer consumes the original input. The new files may be valid, but they are not part of the approved revision. The team needs reproducible inputs and must not silently omit required files.

## Make file membership explicit

Manifest identifies the files in a selected dataset. Rather than reading every object currently under a prefix, the producer publishes the 120 complete object paths for revision 7 after validation. A consumer uses that list and checks the required-file contract. The two corrections belong in a distinct revision 8 manifest. Provided object paths identify immutable contents and retention is sufficient, a retry of revision 7 can use the same manifest without unintentionally expanding its scope.

::fig storage-manifest-replay

Redshift `COPY ... MANIFEST` accepts a JSON list of explicit object URLs. The `mandatory` flag defaults to false; set it to true for required files in this example. Repeated entries can cause a file to be loaded twice. One example entry is `{"url":"s3://demo-orders/r7/part-001.csv","mandatory":true}`. The actual manifest must include all 120 entries, not just this illustration.

```sql
COPY supplier_orders
FROM 's3://demo-orders/manifests/r7.json'
IAM_ROLE default
MANIFEST CSV IGNOREHEADER 1;
```

Assume the cluster has a configured default IAM role with appropriate read access, the destination exists, the bucket is in the cluster region, and every CSV has one header row. The manifest does not grant access or validate the contents of each file by itself.

## Reproducibility requires immutable content

An identical list of paths does not imply identical bytes when a supplier can overwrite the same object key. Require immutable revision-specific paths or a reader-supported content version mechanism that has been verified. Publish the manifest only after the file set is complete. Validate duplicate URLs, expected count and revision. Retain the referenced files and manifest for the required replay period.

The first load might commit while its acknowledgement is lost. Loading the identical manifest again using append can duplicate records. Use a batch ledger and an appropriate publication transaction, or a correctly scoped replacement design. Stable input identity does not establish idempotent output effects. Both contracts need explicit recovery behavior.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Revision 7 has 120 files | Expected 12 GB input |
| 08:05 | Initial load fails or loses acknowledgement | Outcome unconfirmed |
| 08:10 | Two revision 8 files arrive | Prefix contains 122 files |
| 08:15 | Retry lists the prefix again | Mixed revisions |
| 08:20 | Retry uses immutable revision 7 manifest | Original 120 files |

## Cost and alternatives

Iceberg format v2 uses manifests and manifest lists within its snapshot metadata to plan files; its format is not the same as the Redshift JSON input manifest. Large lists add metadata storage and read cost. For a very small dataset with a stable, immutable prefix, a separate manifest may add unnecessary operational complexity. Readiness Marker can complement a manifest when the consumer must know that an input is complete. Metadata Enhancer provides field-level information for selecting candidates. A valid file list does not automatically prove that rows are unique, that schemas match, or that a load has been committed exactly once.""",
        ),
        "sources": [
            {
                "title": "Amazon Redshift — Using a manifest to specify data files",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/loading-data-files-using-manifest.html",
                "note": "Explicit file list and mandatory flag default false.",
            },
            {
                "title": "Apache Iceberg — Table Specification",
                "url": "https://iceberg.apache.org/spec/",
                "note": "V2 bucket hash, manifest entries, field-level metrics and conservative bounds; scope restricted to V2 semantics.",
            },
            {
                "title": "Amazon Redshift — COPY",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/r_COPY.html",
                "note": "COPY command syntax and append behavior.",
            },
            {
                "title": "Amazon Redshift — Authorization parameters",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-authorization.html",
                "note": "Configured default IAM role for COPY.",
            },
            {
                "title": "Amazon Redshift — COPY from Amazon S3",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-data-source-s3.html",
                "note": "Repeated manifest entries load repeatedly; required-file semantics.",
            },
            {
                "title": "Amazon Redshift — Managing concurrent write operations",
                "url": "https://docs.aws.amazon.com/redshift/latest/dg/c_Concurrent_writes.html",
                "note": "Transaction block semantics, autocommit, TRUNCATE/VACUUM exceptions.",
            },
        ],
    },
    {
        "id": P("normalizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Normalizer"),
        "summary": bilingual(
            "Tách thực thể theo phụ thuộc dữ liệu và trách nhiệm cập nhật.",
            "Separate entities by dependencies and update ownership.",
        ),
        "reading": bilingual(
            """## Đổi một tên cửa hàng phải sửa nhiều đơn

Ngày 15/11/2026, giả sử PostgreSQL 16 lưu `order_items` gồm hai triệu dòng hàng của 400 cửa hàng. Mỗi dòng lặp `store_id`, `store_name`, `region_code`, `product_id`, `quantity`, `unit_price`. Cửa hàng 17 có 12.000 dòng và được đổi tên lúc 08:00. Đội nghiệp vụ cần tên hiện tại của cửa hàng trong báo cáo, nhưng `unit_price` phải là giá tại thời điểm giao dịch. Việc cập nhật từng dòng lặp tốn công, có thể tạo trạng thái không nhất quán nếu chỉ một phần dòng được cập nhật. Mục tiêu là đưa từng dữ kiện về nơi có trách nhiệm quản lý nó, không phải chỉ chia bảng cho ít cột.

## Tách theo phụ thuộc chức năng

Normalizer nhận diện các thực thể và khóa. Trong mô hình này, `store_id` xác định tên và vùng hiện tại; một `line_id` xác định dòng hàng, số lượng và giá thực tế. Tạo `stores` với một dòng cho mỗi `store_id`, và `order_lines` với `line_id`, `store_id`, `product_id`, `quantity`, `unit_price`. Đổi tên cửa hàng 17 chỉ thay một dòng nguồn thay vì 12.000 dòng hàng. `unit_price` vẫn nằm ở `order_lines`, vì giá thực tế không phụ thuộc duy nhất vào `product_id`. Nếu chuyển giá đã bán sang bảng sản phẩm hiện tại, một lần đổi giá danh mục sẽ làm báo cáo lịch sử sai.

::fig storage-normalized-entities

Trong PostgreSQL, khai báo primary key cho `stores` và `order_lines`, thêm foreign key từ `order_lines.store_id` sang `stores.store_id`. Ví dụ schema rút gọn:

```sql
CREATE TABLE stores (
    store_id BIGINT PRIMARY KEY,
    store_name TEXT NOT NULL,
    region_code TEXT NOT NULL
);
CREATE TABLE order_lines (
    line_id BIGINT PRIMARY KEY,
    store_id BIGINT NOT NULL REFERENCES stores(store_id),
    product_id BIGINT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12,2) NOT NULL
);
```

Báo cáo current name thực hiện join theo khóa. Foreign key đảm bảo tham chiếu hợp lệ theo ràng buộc được khai báo; nó không xác định một tên cửa hàng đúng về nghiệp vụ. Primary key ngăn có hai bản ghi cửa hàng cùng ID. Cần kiểm tra phụ thuộc thực sự, không chỉ dữ liệu mẫu hôm nay tình cờ không trùng.

## Điều kiện về thời gian và grain

Mô hình chỉ đáp ứng yêu cầu tên hiện tại. Nếu báo cáo cần tên tại lúc bán, phải giữ lịch sử của thuộc tính hoặc phiên bản tham chiếu, với khoảng hiệu lực không chồng lấn. Không dùng tên hiện tại rồi gọi đó là lịch sử. Với doanh thu, giá giao dịch và số lượng thuộc grain dòng hàng; khi join thêm bảng một-nhiều, phải giữ hoặc điều chỉnh grain để không nhân tổng. Chạy truy vấn kiểm tra số dòng, tổng tiền và khóa tham chiếu sau migration.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | 12.000 dòng còn tên cũ | Một tên cửa hàng |
| 08:03 | Job sửa 7.000 dòng rồi lỗi | Hai tên cho cùng ID |
| 08:10 | Đọc bảng chuẩn hóa với bản tên mới | Một tên hiện tại |
| 08:20 | Giá danh mục thay đổi | Giá đã bán vẫn giữ nguyên |

## Trade-off

Chuẩn hóa tránh dư thừa có chủ đích và giảm phạm vi cập nhật, nhưng truy vấn cần nhiều thực thể phải join. PostgreSQL thực thi khóa và foreign key; trên pipeline file hoặc table format không có cơ chế thực thi tương ứng, nhóm phải xác minh quan hệ bằng Data Quality, không chỉ đặt tên cột giống nhau. Với dashboard cần tốc độ cao và chấp nhận dữ liệu trễ, có thể giữ mô hình chuẩn hóa làm nguồn rồi tạo Denormalizer hoặc Dataset Materializer phục vụ đọc. Không cố loại mọi join ở nơi dữ liệu thay đổi thường xuyên; cũng không ép mọi dữ liệu vào một dạng chuẩn nếu chi phí và nghĩa nghiệp vụ không phù hợp.""",
            """## One store rename, thousands of repeated updates

On November 15, 2026, suppose PostgreSQL 16 stores two million rows in `order_items` across 400 stores. Each row repeats `store_id`, `store_name`, `region_code`, `product_id`, `quantity`, and `unit_price`. Store 17 has 12,000 order lines and changes its name at 08:00. Business users need the current store name in reports, but the unit price must remain the actual price at the time of sale. Updating repeated store names takes unnecessary work and can expose inconsistent values if only some rows are changed. The goal is to place each fact under the right update responsibility, not merely to create narrower tables.

## Separate facts by their dependencies

Normalizer identifies entities and functional dependencies. Here, `store_id` determines the current name and region; `line_id` determines the transaction line, its quantity and actual sale price. Create `stores`, with one row for each store, and `order_lines`, with the line identifier, store identifier, product identifier, quantity and transaction price. Renaming store 17 now changes one authoritative row rather than 12,000 order lines. Keep `unit_price` on the line because the actual price is not determined by the product identifier alone. Moving the sale price into a current product catalog would let a later catalog change alter historical revenue.

::fig storage-normalized-entities

PostgreSQL can enforce primary keys for both tables and a foreign key from the line's store identifier to `stores`. A simplified schema is:

```sql
CREATE TABLE stores (
    store_id BIGINT PRIMARY KEY,
    store_name TEXT NOT NULL,
    region_code TEXT NOT NULL
);
CREATE TABLE order_lines (
    line_id BIGINT PRIMARY KEY,
    store_id BIGINT NOT NULL REFERENCES stores(store_id),
    product_id BIGINT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12,2) NOT NULL
);
```

Readers join on the store key. The foreign key enforces the declared reference relationship, not the business correctness of a store's name. The primary key prevents duplicate store identifiers. Establish the real dependency rather than assuming that a relationship is universal because today's sample data happens to contain no counterexample.

## Time semantics and row grain still matter

The model answers a current-name query. If a report instead requires the store name at sale time, retain reference history or an explicit version, with nonoverlapping effective intervals for temporal lookup. A current name is not a historical name. Quantity and transaction price belong to the line grain; joining to an additional one-to-many relation can multiply rows and inflate revenue. Validate key coverage, row counts and total amounts after migration. These checks help distinguish structural correctness from the meaning of the facts themselves.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | 12,000 lines carry old name | One store name |
| 08:03 | Update job changes 7,000 lines then fails | Two names for one ID |
| 08:10 | Normalized model exposes new store row | One current name |
| 08:20 | Product catalog price changes | Historical transaction price unchanged |

## Trade-offs

Normalization reduces intentional duplication and the update surface, but queries involving several entities need joins. PostgreSQL enforces the declared key and foreign-key constraints. A file pipeline or a table implementation without equivalent enforcement needs explicit data quality validation rather than relying on similarly named columns. For read-heavy dashboards with a tolerance for stale data, keep the normalized representation authoritative and build a Denormalizer or Dataset Materializer over it. Do not eliminate every join in the update path at the cost of duplicated mutable facts. Equally, do not insist on normalization independently of workload and business semantics.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Primary key, uniqueness and foreign key enforcement.",
            },
            {
                "title": "PostgreSQL 16 — Table Expressions",
                "url": "https://www.postgresql.org/docs/16/queries-table-expressions.html",
                "note": "Join semantics and row multiplicity.",
            },
        ],
    },
    {
        "id": P("denormalizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Denormalizer"),
        "summary": bilingual(
            "Sao chép thuộc tính có chủ đích để giảm phép join.",
            "Duplicate selected attributes deliberately to reduce joins.",
        ),
        "reading": bilingual(
            """## Mỗi dashboard lại nối nhiều bảng

Giả sử ngày 15/11/2026, bảng `sales_lines` có 20 triệu dòng, liên kết `stores`, `products` và `categories`. Dashboard thực hiện 200 lượt đọc mỗi giờ, phần lớn cần doanh thu theo `category_at_sale` và `store_region_current`. Phép join lặp lại là điểm nóng theo phép đo giả định; SLA truy vấn là hai phút và độ mới vùng cửa hàng được phép trễ 30 phút. Danh mục sản phẩm thay đổi hằng tuần, vùng cửa hàng thay đổi ít hơn. Bảng chuẩn hóa vẫn là nguồn có trách nhiệm cập nhật. Nhóm muốn giảm phép join khi đọc nhưng không được làm doanh thu lịch sử thay đổi theo tên danh mục hiện tại.

## Đưa thuộc tính về cùng grain đọc

Denormalizer tạo `sales_enriched` với một dòng cho mỗi `line_id`, chứa giá bán, số lượng, danh mục tại lúc bán và vùng cửa hàng hiện tại theo revision công bố. Giá và số lượng được lấy từ dòng giao dịch. Danh mục tại lúc bán phải dựa vào phiên bản đã ghi hoặc lịch sử hiệu lực; không dùng danh mục hiện tại cho mọi ngày. Vùng hiện tại được sao chép từ `stores` và cập nhật khi bản tham chiếu thay đổi. Bảng này dành cho đọc, không thay thế nguồn quản lý cửa hàng và sản phẩm.

::fig storage-denormalized-revisions

Giả định cửa hàng 17 có 50.000 dòng lịch sử. Lúc 08:00 vùng đổi từ `North` sang `Central`. Nếu contract yêu cầu vùng hiện tại, 50.000 dòng liên quan cần được sửa hoặc tái tạo trong bảng phục vụ. Nếu contract là vùng tại lúc bán, không sửa các giao dịch cũ chỉ vì vùng hiện tại thay đổi. Hai cách có nghĩa khác nhau, không phải hai mức tối ưu của cùng một truy vấn.

Một query dashboard sau khi công bố có thể dùng:

```sql
SELECT category_at_sale, store_region_current,
       SUM(quantity * unit_price) AS revenue
FROM sales_enriched
GROUP BY category_at_sale, store_region_current;
```

## Điều kiện để sao chép không làm sai dữ liệu

Cần bảo vệ grain một dòng mỗi `line_id`: mỗi join nguồn phải có tối đa một bản tham chiếu phù hợp, hoặc xử lý trường hợp nhiều kết quả theo quy tắc đã định. Nếu lịch sử category có hai khoảng hiệu lực chồng lên ngày bán, join có thể nhân dòng và nhân doanh thu. Kiểm tra uniqueness, count và tổng doanh thu theo ngày giữa bản nguồn và bản đã làm giàu.

Việc refresh vùng hiện tại phải có phạm vi và revision rõ ràng. Giả sử lúc 08:10 một job cập nhật 30.000 trong 50.000 dòng rồi bị lỗi. Nếu công bố từng phần như bản final, dashboard phân cùng cửa hàng vào hai vùng. Tính bản sửa trong staging, xác nhận đủ phạm vi, công bố một revision nhất quán. Với PostgreSQL cùng database có thể dùng transaction; nếu kho đích không có transaction phù hợp, dùng cơ chế publication riêng và kiểm chứng ranh giới đọc.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | `stores` đổi vùng cửa hàng 17 | Bản đọc cũ còn North |
| 08:10 | Job mới sửa 30.000/50.000 dòng | North và Central cùng tồn tại |
| 08:11 | Reader coi bản sửa dở là final | Phân bổ vùng không nhất quán |
| 08:20 | Công bố đủ 50.000 dòng ở revision mới | Vùng Central nhất quán |

## Trade-off và cách chọn

Denormalization tăng dữ liệu lặp và phạm vi sửa. Có thể giảm join lúc đọc nhưng chưa chắc nhanh hơn nếu bản mới quá rộng hoặc số lượt đọc ít. Đo scan bytes, latency và chi phí refresh, không chỉ đếm join. Nếu các query luôn dùng cùng aggregate, Dataset Materializer có thể lưu kết quả tổng hợp nhỏ hơn. Nếu dữ kiện phải luôn mới và có nhiều cập nhật, Normalizer cùng join có thể tốt hơn. Mô hình star vẫn có join giữa fact và dimension; denormalization có thể chỉ là làm phẳng dimension chứ không bắt buộc xây One Big Table. Giữ nguồn authoritative và quy định thời gian của từng thuộc tính để việc tái tạo bảng đọc có kết quả có thể giải thích.""",
            """## Recurring dashboards repeat the same joins

Imagine a November 15, 2026 analytics workload with twenty million rows in `sales_lines`, related to `stores`, `products`, and `categories`. The dashboard receives 200 requests per hour, mostly asking for revenue grouped by `category_at_sale` and `store_region_current`. Repeated joins are the measured bottleneck in this fictional scenario. The latency target is two minutes, and the current store region may lag by thirty minutes. Product categories change weekly and store regions less often. The normalized tables remain authoritative. The team wants to reduce join work without redefining historical revenue using today's category assignments.

## Bring the selected attributes to the read grain

Denormalizer builds `sales_enriched`, with one row per `line_id`, holding transaction price, quantity, category at sale time, and current store region as of the published revision. Price and quantity come from the transaction line. The historical category must use a captured version or effective-date history rather than the latest category for every day. Current region is copied from `stores` and refreshed as its reference value changes. The serving table does not become the authoritative writer of store or product information.

::fig storage-denormalized-revisions

Suppose store 17 has 50,000 historical lines. At 08:00 its region changes from `North` to `Central`. Under the current-region contract, those 50,000 affected lines need to be updated or regenerated in the serving table. Under an at-sale region contract, historical lines would instead retain their original region. The choices express different business semantics, not simply different performance settings for one query.

A dashboard query after publication might be:

```sql
SELECT category_at_sale, store_region_current,
       SUM(quantity * unit_price) AS revenue
FROM sales_enriched
GROUP BY category_at_sale, store_region_current;
```

## Protect grain and version consistency

Every reference lookup must produce at most one applicable match per line or follow an explicit resolution policy. Overlapping category history intervals could duplicate a line and its revenue. Validate uniqueness, counts, and revenue totals by business date against the source. A successful write alone does not establish that those invariants hold.

Refresh the current region under a defined scope and revision. Suppose an update modifies 30,000 of the 50,000 affected lines at 08:10 and then fails. If the incomplete revision is exposed as final, one store appears in two regions. Build the correction in staging, validate the full affected scope and publish a consistent revision. In one PostgreSQL database, a shared transaction can be used; in a destination without the appropriate transaction boundary, implement and verify a separate publication mechanism. Readers must know which reference revision is represented.

## Failure timeline

| Time | State | Reader observation |
|---|---|---|
| 08:00 | Store 17 changes region in `stores` | Serving revision still North |
| 08:10 | Job updates 30,000 of 50,000 lines | Both North and Central |
| 08:11 | Reader treats incomplete revision as final | Inconsistent region allocation |
| 08:20 | Complete correction published | Consistent Central region |

## Trade-offs and alternatives

Denormalization increases duplicated attributes and the update surface. Removing joins can improve recurring reads, but a very wide result or infrequent access can erase the benefit. Measure scan bytes, latency, and refresh cost rather than counting joins alone. When queries repeatedly request the same aggregate, a Dataset Materializer may store a smaller computed result. Where attributes change frequently and must always be current, Normalizer with query-time joins may be preferable. A star schema can retain fact-to-dimension joins; denormalization may flatten a dimension hierarchy without creating one big table. Preserve the authoritative source and each attribute's temporal semantics so the serving dataset remains reproducible.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Table Expressions",
                "url": "https://www.postgresql.org/docs/16/queries-table-expressions.html",
                "note": "Join semantics and row multiplicity.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "Read Committed statement snapshot; Repeatable Read transaction snapshot.",
            },
            {
                "title": "Spark 3.5.6 — Performance Tuning",
                "url": "https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html",
                "note": "Join strategies and empirical tuning.",
            },
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-st-hp-layout",
        "title": vi("Chọn phạm vi lưu trữ"),
        "kind": "single",
        "node": P("horizontal-partitioner"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Chọn partition key từ predicate và cardinality."),
        "tags": ["pattern:horizontal-partitioner", "tool:iceberg"],
        "prompt": vi(
            "Ngày 15/11/2026, nhóm quản lý `order_events` có 30 ngày dữ liệu, trung bình 40 GB mỗi ngày. 85% lượt đọc lọc đúng một ngày UTC; phần còn lại tìm khách hàng xuyên ngày. Mỗi ngày có 200.000 khách hàng khác nhau. Writer hiện có ít lượt ghi và không được tạo hàng nghìn nhóm nhỏ. Chỉ được chọn một khóa phân vùng mới cho workload báo cáo ngày. Bạn chọn layout nào?"
        ),
        "hints": [
            vi("Xem predicate xuất hiện nhiều nhất."),
            vi("Xem số nhóm vật lý phát sinh từ từng khóa."),
        ],
        "options": [
            opt(
                "Chia theo từng `customer_id` và lọc ngày khi đọc để hỗ trợ cả điều tra cá nhân.",
                "Cardinality lớn và không khớp predicate chính.",
            ),
            opt(
                "Chia theo giờ của `event_time` và mở đủ 24 nhóm cho mỗi báo cáo ngày.",
                "Không giảm phạm vi ngày so với nhóm ngày, tăng số nhóm nhỏ.",
            ),
            opt(
                "Chia theo tháng của `event_time` và lọc ngày trong file để giảm số nhóm.",
                "Thỏa ít nhóm nhưng kém khả năng loại ngày ở cấp partition.",
            ),
            opt(
                "Chia theo ngày nghiệp vụ của `event_time` và giữ predicate ngày trên cột gốc.",
                "Giảm phạm vi ứng viên cho đa số lượt đọc mà không chia theo từng khách hàng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Báo cáo ngày cần một nhóm trong 30 nhóm dữ liệu thay vì cả tháng. Chia theo giờ vẫn phải đọc đủ 24 giờ cho báo cáo và làm tăng số nhóm khi writer nhỏ. Chia theo khách hàng hỗ trợ workload phụ nhưng tạo nhiều nhóm và không loại được khách hàng nào cho báo cáo toàn ngày. Kích thước 40 GB chỉ là dung lượng ứng viên trung bình, không phải lượng I/O đo được."
        ),
        "tradeoff": vi(
            "Chọn ngày làm giảm chi phí báo cáo chính nhưng không tối ưu tìm khách hàng xuyên ngày."
        ),
        "changes_when": vi(
            "Nếu phần lớn lượt đọc chuyển sang khoảng một giờ và lượng ghi đủ lớn, có thể đánh giá lại layout giờ."
        ),
        "follow_up": vi("Bạn sẽ đo những chỉ số nào trước khi chuyển layout?"),
    },
    {
        "id": "sys-st-hp-boundary",
        "title": vi("Giao dịch qua nửa đêm"),
        "kind": "single",
        "node": P("horizontal-partitioner"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Áp dụng khoảng nửa mở và đúng ngày nghiệp vụ."),
        "tags": ["pattern:horizontal-partitioner", "tool:postgresql"],
        "prompt": vi(
            "Job xử lý `order_events` ngày 15/11/2026 nhận thêm một giao dịch lúc 00:10 ngày 16/11. `event_time` là 23:59:59.750 ngày 15/11 UTC, còn `received_at` thuộc ngày 16. Báo cáo tài chính định nghĩa ngày theo sự kiện và chấp nhận một revision sửa sau khi đến muộn. Không được đổi quy tắc ngày của báo cáo hoặc mất phần giây lẻ. Hai ngày đã có dữ liệu. Bạn chọn cách định tuyến và lọc nào?"
        ),
        "hints": [
            vi("Ngày nhận và ngày nghiệp vụ không giống nhau."),
            vi("Cột timestamp có phần giây lẻ."),
            vi("Revision cần sửa là ngày chứa sự kiện."),
        ],
        "options": [
            opt(
                "Định tuyến theo `event_time`, lọc từ đầu ngày 15 đến hết 23:59:59 UTC và sửa revision của ngày 15.",
                "Điều kiện kết thúc loại mất 0,750 giây.",
            ),
            opt(
                "Định tuyến theo `event_time`, lọc đến hết đầu ngày 16 và sửa revision ngày 15.",
                "Bao gồm cả biên đầu ngày kế tiếp.",
            ),
            opt(
                "Định tuyến theo `event_time`, lọc từ đầu ngày 15 đến trước đầu ngày 16 và sửa revision ngày 15.",
                "Khoảng nửa mở giữ trọn ngày nghiệp vụ.",
            ),
            opt(
                "Định tuyến theo `received_at`, lọc cùng khoảng nửa mở ngày 16 và sửa revision ngày 16.",
                "Ngày nhận không phải ngày tài chính.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Giao dịch thuộc ngày 15 theo event time dù tới sau nửa đêm. Khoảng nửa mở bao gồm mọi thời điểm từ 00:00 ngày 15 đến ngay trước 00:00 ngày 16, kể cả phần giây lẻ. Định tuyến theo ngày nhận chuyển dòng sang phạm vi khác và sửa nhầm revision. Job cần công bố lại ngày 15 theo quy tắc cập nhật đã thống nhất, không thay đổi định nghĩa báo cáo."
        ),
        "tradeoff": vi(
            "Định tuyến theo ngày sự kiện đòi hỏi cơ chế sửa partition lịch sử khi có dữ liệu muộn."
        ),
    },
    {
        "id": "sys-st-hp-evolution",
        "title": vi("Đổi layout không dừng đọc"),
        "kind": "single",
        "node": P("horizontal-partitioner"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Phân biệt evolution metadata và rewrite file."),
        "tags": ["pattern:horizontal-partitioner", "tool:iceberg"],
        "prompt": vi(
            "Nhóm `order_events` quyết định chuyển từ phân vùng tháng sang ngày trên Iceberg 1.9.0. Có 1.200 GB file lịch sử, không đủ ngân sách rewrite trong tuần này và không được đổi kết quả truy vấn ngày 15/11/2026. Consumer hiện lọc trên `event_time`, không truy cập trực tiếp thư mục. Chủ hệ thống muốn hưởng lợi cho các file mới ngay nhưng không cam kết cải thiện lịch sử. Bạn chọn kế hoạch nào?"
        ),
        "hints": [
            vi("File cũ giữ layout nào sau khi đổi spec?"),
            vi("Reader dùng predicate cột gốc hay đường dẫn?"),
            vi("Ngân sách không cho rewrite toàn bộ."),
        ],
        "options": [
            opt(
                "Tạo bảng ngày mới chỉ từ các lần ghi tương lai, chuyển toàn bộ consumer ngay và giữ bảng tháng làm lưu trữ.",
                "Consumer mất lịch sử nếu không kết hợp hai bảng.",
            ),
            opt(
                "Đổi spec cho file mới, giữ predicate gốc và đo lịch sử riêng trước khi lên lịch rewrite.",
                "Cho phép các spec cùng tồn tại và giữ kết quả.",
            ),
            opt(
                "Đổi spec và chạy rewrite toàn bộ trước khi cho phép consumer tiếp tục truy vấn dữ liệu lịch sử.",
                "Vi phạm ngân sách và yêu cầu không dừng đọc.",
            ),
            opt(
                "Đổi spec và sửa consumer chỉ mở các nhóm ngày mới, giữ các file tháng để bảo trì sau.",
                "Bỏ phạm vi file cũ khi đọc.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Partition evolution thay đổi metadata định tuyến ghi mới, không viết lại 1.200 GB file lịch sử. Iceberg lập kế hoạch trên từng spec khi truy vấn cột gốc, vì vậy không cần buộc tất cả file chuyển ngay. Đọc lịch sử vẫn có thể phải mở phạm vi rộng hơn. Đo riêng file cũ và mới giúp xác định giá trị của rewrite mà không đánh đồng một thay đổi metadata với cải thiện vật lý."
        ),
        "tradeoff": vi("Chấp nhận nhiều layout cùng tồn tại để tránh chi phí migration tức thời."),
        "spoken": vi(
            "Tôi sẽ đổi spec cho dữ liệu ghi mới trước. Reader vẫn lọc theo cột thời gian gốc. File tháng cũ chưa tự đổi sang file ngày nên tôi sẽ đo riêng phần lịch sử. Chỉ khi chi phí đọc giảm đủ bù chi phí ghi lại thì tôi mới lên lịch rewrite."
        ),
    },
    {
        "id": "sys-st-vp-split",
        "title": vi("Giảm payload cho giám sát"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Nhận ra tách vật lý phù hợp workload đọc lệch."),
        "tags": ["pattern:vertical-partitioner", "tool:parquet"],
        "prompt": vi(
            "`device_samples` ngày 15/11/2026 có 10 triệu dòng JSON, mỗi dòng khoảng 100 byte dữ liệu giám sát và 900 byte chẩn đoán trước nén. 95% lượt đọc chỉ cần nhiệt độ và trạng thái, nhưng điều tra vẫn phải dựng được từng mẫu đầy đủ. Trong tháng này không thể đổi định dạng JSON; `sample_id` là duy nhất, còn một thiết bị có nhiều mẫu. Bạn chọn cách lưu nào?"
        ),
        "hints": [
            vi("Nhóm cột nào xuất hiện ở đa số lượt đọc?"),
            vi("Khóa nào xác định đúng một mẫu đo?"),
        ],
        "options": [
            opt(
                "Giữ bảng rộng và tạo thêm một bản JSON đầy đủ theo ngày cho dashboard giám sát.",
                "Không giảm payload cần đọc cho dashboard.",
            ),
            opt(
                "Tách bảng lõi và chi tiết, giữ `sample_id` ở cả hai và đọc lõi riêng khi giám sát.",
                "Khóa đúng grain, bỏ payload không cần cho đa số lượt đọc.",
            ),
            opt(
                "Chia JSON thành hai nhóm thuộc tính, dùng `device_id` làm khóa chung và ghép chi tiết khi điều tra.",
                "Nhiều mẫu một thiết bị làm phép join nhân dòng.",
            ),
            opt(
                "Tách bảng lõi và giữ một bản chẩn đoán mới nhất theo thiết bị để truy vấn điều tra.",
                "Làm mất khả năng dựng mẫu lịch sử.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tách nhóm thường đọc khỏi payload lớn giúp job giám sát chỉ mở phần lõi, khoảng 1 GB theo mô hình byte thô. Phần chẩn đoán vẫn tồn tại với cùng khóa mẫu nên điều tra có thể ghép lại. Khóa thiết bị không xác định duy nhất một mẫu và bản mới nhất không thay thế lịch sử. Vì chưa đổi được JSON, lợi ích column projection của định dạng cột chưa giải quyết được ràng buộc này."
        ),
        "tradeoff": vi("Phần lõi nhẹ hơn nhưng truy vấn đầy đủ cần join và lưu thêm khóa."),
    },
    {
        "id": "sys-st-vp-publish",
        "title": vi("Hai bảng lệch revision"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Thiết kế công bố cặp revision đồng bộ."),
        "tags": ["pattern:vertical-partitioner", "tool:postgresql"],
        "prompt": vi(
            "Sau khi tách `device_samples`, revision 4 của hai bảng có đủ 10 triệu mẫu. Lúc 08:05 ngày 15/11/2026, writer ghi xong `sample_core` revision 5 nhưng phần `sample_diagnostics` thất bại. Hai bảng nằm ở hai kho độc lập, không có transaction chung; dữ liệu revision 4 vẫn được giữ. Đội điều tra phải đọc đúng cặp phiên bản, không thể chờ hệ thống đổi kho. Bạn chọn giao thức công bố nào?"
        ),
        "hints": [
            vi("Commit ở một bảng không phải commit cả hai."),
            vi("Cặp revision cũ vẫn còn hợp lệ."),
            vi("Reader phải chọn cặp đã xác minh."),
        ],
        "options": [
            opt(
                "Đọc bản mới nhất mỗi bảng, dùng left join và báo các dòng không có chi tiết để giữ đủ mẫu.",
                "Left join không sửa được trường hợp chi tiết sai revision nhưng vẫn khớp ID.",
            ),
            opt(
                "Giữ cặp 4/4, kiểm tra khóa ở cả hai bản 5 rồi cập nhật một con trỏ cặp revision.",
                "Reader chỉ lấy cặp đã xác minh.",
            ),
            opt(
                "Công bố cặp revision 5/4 rồi bổ sung bản chi tiết mới khi retry thành công.",
                "Công bố cặp không tương ứng cùng nguồn.",
            ),
            opt(
                "Đợi hai writer báo thành công, rồi cho reader tự chọn bản mới nhất ở từng bảng sau mọi lần refresh.",
                "Lần cập nhật kế tiếp có thể tạo lệch revision lại.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "`sample_id` duy nhất chỉ bảo đảm cardinality, không bảo đảm hai bản ghi thuộc cùng revision. Khi kho độc lập không có transaction chung, hai commit có thể xảy ra ở hai thời điểm. Con trỏ công bố một cặp phiên bản đã xác minh giúp reader tiếp tục dùng 4/4 trong thời gian sửa và chuyển sang 5/5 khi cả hai sẵn sàng. Cần duy trì retention và reader tuân thủ con trỏ đó."
        ),
        "tradeoff": vi("Giữ phiên bản cũ và thêm con trỏ làm tăng storage và công việc điều phối."),
    },
    {
        "id": "sys-st-vp-columnar",
        "title": vi("Khi đã có định dạng cột"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("So sánh tách bảng với column projection theo workload."),
        "tags": ["pattern:vertical-partitioner", "tool:parquet"],
        "prompt": vi(
            "Nhóm thiết bị chuyển `device_samples` 10 triệu dòng sang Parquet. Kết quả thử trên dữ liệu ngày 15/11/2026 cho thấy query chỉ chọn cột giám sát đã đạt SLA, cả hai nhóm thuộc tính có cùng chu kỳ refresh và 5% lượt đọc cần toàn bộ mẫu. Nhóm chỉ được duy trì một cơ chế công bố trong quý này, không có yêu cầu cách ly quyền. Bạn chọn layout nào?"
        ),
        "hints": [
            vi("Query projected đã đạt mục tiêu chưa?"),
            vi("Hai nhóm có cần vòng đời riêng không?"),
            vi("Tách bảng tạo thêm contract nào?"),
        ],
        "options": [
            opt(
                "Giữ một bảng Parquet, dùng projection cho giám sát và đọc các cột cần thiết khi điều tra.",
                "Đáp ứng SLA đã đo với một ranh giới công bố.",
            ),
            opt(
                "Giữ JSON đã tách và tạo bản Parquet đầy đủ dùng riêng cho điều tra khi phát sinh sự cố.",
                "Thêm nhiều layout và không tận dụng phép đo projection đã đạt.",
            ),
            opt(
                "Tạo thêm bảng lõi Parquet bên cạnh bảng đầy đủ, refresh đồng bộ theo cặp revision mỗi lần.",
                "Cũng cần quản lý hai sản phẩm công bố.",
            ),
            opt(
                "Tách thành hai bảng Parquet, dùng chung khóa và con trỏ phiên bản để tối ưu riêng nhóm chẩn đoán.",
                "Thiết kế hợp lý khi có vòng đời riêng nhưng vượt ngân sách công bố.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Parquet lưu các cột thành những phần riêng trong row group, nên reader phù hợp có thể bỏ qua payload không được yêu cầu. Phép thử đã xác nhận SLA trên một bảng, và hai nhóm không có vòng đời khác nhau. Tách thêm bảng có thể tối ưu trường hợp khác nhưng trong đề này làm tăng coordination và rủi ro lệch revision mà không có nhu cầu đã đo. Giữ một layout đáp ứng cả hai loại đọc."
        ),
        "tradeoff": vi(
            "Giữ một bảng không tạo được refresh độc lập cho diagnostics nếu yêu cầu thay đổi sau này."
        ),
        "spoken": vi(
            "Tôi sẽ giữ một bảng vì phép thử projection đã đạt SLA. Hai nhóm thuộc tính cũng không có chu kỳ cập nhật riêng. Tách bảng lúc này sẽ thêm phép join và rủi ro lệch phiên bản. Nếu workload thay đổi, tôi sẽ đo lại chi phí trước khi tách."
        ),
    },
    {
        "id": "sys-st-bk-equality",
        "title": vi("Khóa có hai triệu giá trị"),
        "kind": "single",
        "node": P("bucket"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Phân biệt hash grouping với partition theo từng key."),
        "tags": ["pattern:bucket", "tool:iceberg"],
        "prompt": vi(
            "Ngày 15/11/2026, `customer_events` có 600 GB trong tháng và hai triệu khách hàng. Điều tra thường lọc `customer_id` bằng equality, không lọc ngày hay khoảng ID. Nhóm dùng Iceberg 1.9.0 và muốn giới hạn không quá 64 nhóm phân vùng theo khách hàng trong spec mới. Layout phải cho phép suy ra một nhóm ứng viên từ equality của ID. Hash sẽ được đánh giá bằng dữ liệu thử. Bạn chọn phương án nào?"
        ),
        "hints": [
            vi("Phạm vi vật lý không được tăng theo số ID."),
            vi("Equality cần ánh xạ một khóa vào một nhóm."),
        ],
        "options": [
            opt(
                "Chia identity partition theo `customer_id`, rồi compact file nhỏ ở mỗi nhóm.",
                "Compaction không giảm số nhóm identity khác nhau.",
            ),
            opt(
                "Dùng `bucket(64, customer_id)` và tiếp tục lọc equality trên cột khách hàng.",
                "Số nhóm bị giới hạn và reader còn lọc các khóa cùng bucket.",
            ),
            opt(
                "Chia theo ngày, kết hợp sort theo `customer_id` trong mỗi file để giảm byte đọc.",
                "Không tạo nhóm theo khách hàng và lookup không có ngày phải xét mọi ngày.",
            ),
            opt(
                "Chia theo tháng, sort từng file theo ID và chỉ chọn một file dựa trên ID nhỏ nhất.",
                "Không bảo đảm ID chỉ nằm trong một file.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Bucket ánh xạ hai triệu ID vào số nhóm hữu hạn, không cần một partition riêng cho mỗi ID. Equality có thể xác định bucket ứng viên theo transform của Iceberg. Vì nhiều ID chia sẻ bucket, predicate gốc vẫn phải được áp dụng cho dữ liệu. Con số 600 chia 64 chỉ cho mức trung bình trong mô hình byte đều; thực tế cần đo dung lượng từng bucket và số file mở."
        ),
        "tradeoff": vi(
            "Bucketing làm lookup theo khóa có cơ hội đọc ít hơn nhưng không tối ưu khoảng ID liên tiếp."
        ),
    },
    {
        "id": "sys-st-bk-old-spec",
        "title": vi("Tra cứu sau khi tăng bucket"),
        "kind": "single",
        "node": P("bucket"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Đọc đúng dữ liệu tồn tại dưới nhiều partition spec."),
        "tags": ["pattern:bucket", "tool:iceberg"],
        "prompt": vi(
            "Trong `customer_events`, file lịch sử của tháng 11/2026 được ghi khi bảng có 32 bucket; ngày 15/11 nhóm đổi sang 64 bucket. Một dịch vụ tra cứu dùng SDK tự tính vị trí bucket mới và chỉ đọc đường dẫn đó, khiến kết quả thiếu giao dịch. Không đủ thời gian rewrite 600 GB và toàn bộ dữ liệu cũ phải còn truy cập được. Bạn chọn cách sửa dịch vụ nào?"
        ),
        "hints": [
            vi("Đổi spec có di chuyển file cũ không?"),
            vi("Hash mod theo N thay đổi nhóm ứng viên."),
            vi("Reader phải xét mọi spec còn tham chiếu."),
        ],
        "options": [
            opt(
                "Đọc đường dẫn bucket 64 và mở các file có cùng tên bucket trong layout 32.",
                "Không bảo đảm ánh xạ nhóm đúng khi N thay đổi.",
            ),
            opt(
                "Quay về spec 32, chỉ đọc đường dẫn theo hash 32 và giữ file đã viết theo 64.",
                "Bỏ các file được ghi dưới spec 64.",
            ),
            opt(
                "Rewrite toàn bộ file về 64 bucket trước khi mở lại dịch vụ, giữ predicate gốc khi đọc.",
                "Đúng về layout nhưng trái thời hạn và ngân sách.",
            ),
            opt(
                "Dùng reader Iceberg nhận diện từng spec, lập kế hoạch từ predicate khách hàng trên cột gốc.",
                "Đọc đủ file cũ và mới mà không rewrite ngay.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Spec của file cũ không thay đổi khi metadata bảng chọn 64 bucket cho file mới. Việc tính một đường dẫn từ spec mới bỏ qua nhóm file được tổ chức trước đó. Reader Iceberg tương thích sẽ lập kế hoạch theo metadata của từng spec và áp dụng predicate gốc cho các dòng. Cách này tránh yêu cầu rewrite tức thì nhưng cần xác nhận dịch vụ sử dụng đúng snapshot và engine tương thích."
        ),
        "tradeoff": vi(
            "Multiple spec làm việc lập kế hoạch và đo hiệu quả phức tạp hơn trong thời gian chuyển tiếp."
        ),
    },
    {
        "id": "sys-st-bk-skew",
        "title": vi("Khách hàng chiếm phần lớn byte"),
        "kind": "single",
        "node": P("bucket"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Nhận ra hash không chia nhỏ hot key."),
        "tags": ["pattern:bucket", "tool:iceberg"],
        "prompt": vi(
            "Khi thử `customer_events` tháng 11/2026 với 64 bucket, nhóm phát hiện một khách hàng chiếm 180 GB trong tổng 600 GB. Báo cáo lookup khách hàng này có thêm predicate ngày bắt buộc, trong khi các khách hàng khác vẫn tra xuyên ngày. Nhóm cho phép thêm transform ngày vào spec mới nhưng không cho chia một khách hàng thành nhiều ID giả. Bạn chọn thí nghiệm nào để cải thiện riêng lookup nóng?"
        ),
        "hints": [
            vi("Mọi dòng cùng ID vào đâu trong một spec?"),
            vi("Predicate bổ sung nào luôn có ở lookup nóng?"),
            vi("Đo layout mới trước khi cam kết."),
        ],
        "options": [
            opt(
                "Kết hợp ngày với bucket khách hàng, đo lookup nóng theo ngày và chi phí file của lookup xuyên ngày.",
                "Tạo thêm biên lọc ngày mà giữ nhóm hash theo khách hàng.",
            ),
            opt(
                "Tăng từ 64 lên 128 bucket nhưng giữ riêng transform khách hàng và đo lookup ngày của khách nóng.",
                "Một khóa vẫn nằm trong một bucket nên tăng N không tạo biên lọc ngày cho khách nóng.",
            ),
            opt(
                "Chia riêng theo ngày, bỏ bucket khách hàng và chấp nhận đọc mọi khách trong ngày của các lookup khác.",
                "Có thể cải thiện lookup nóng nhưng bỏ layout phục vụ lookup xuyên ngày.",
            ),
            opt(
                "Giữ 64 bucket, dùng sort theo khách hàng để gom tất cả giao dịch của khách nóng vào cùng nhóm.",
                "Khách nóng đã nằm cùng bucket, sort theo ID không sử dụng predicate ngày.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Hash phân phối các khóa khác nhau nhưng không chia một giá trị thành nhiều nhóm. Khách hàng chiếm 180 GB sẽ vẫn tạo tải lớn nếu chỉ tăng N. Predicate ngày của lookup nóng cung cấp một chiều phân vùng độc lập. Kết hợp ngày với bucket có thể thu hẹp tập ứng viên, nhưng tăng số nhóm và file đối với workload xuyên ngày. Cần đo cả hai loại trước khi triển khai."
        ),
        "tradeoff": vi(
            "Chiều ngày làm tăng số tổ hợp partition và có thể tạo file nhỏ khi lưu lượng thấp."
        ),
        "spoken": vi(
            "Tôi không kỳ vọng thêm bucket sẽ chia nhỏ một khách hàng. Khóa này vẫn vào một nhóm trong mỗi spec. Vì lookup nóng luôn có điều kiện ngày, tôi sẽ thử kết hợp ngày với bucket. Tôi cũng đo số file nhỏ và tác động đến lookup xuyên ngày."
        ),
    },
    {
        "id": "sys-st-so-range",
        "title": vi("Hai mươi bốn file cùng ngày"),
        "kind": "single",
        "node": P("sorter"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Chọn cách tổ chức file có khoảng thời gian hẹp."),
        "tags": ["pattern:sorter", "tool:iceberg"],
        "prompt": vi(
            "Ngày 15/11/2026, `sensor_readings` có 24 file 1 GB trong cùng partition ngày. Các file đều chứa dữ liệu trải qua phần lớn 24 giờ, nên truy vấn 10:00 đến trước 11:00 có 24 file ứng viên. Writer nhỏ không được thêm partition giờ, nhưng có ngân sách rewrite file. Mục tiêu là giảm số file ứng viên ở cấp metadata mà vẫn giữ đủ dòng. Bạn chọn cách tổ chức nào?"
        ),
        "hints": [
            vi("Khoảng giá trị hiện tại của mỗi file rất rộng."),
            vi("Thay thứ tự trong một file khác với thay tập dòng của file."),
        ],
        "options": [
            opt(
                "Đổi sort order metadata rồi đo ngay file cũ, chưa tổ chức lại bất kỳ dữ liệu nào.",
                "Không thu hẹp khoảng của file lịch sử.",
            ),
            opt(
                "Rewrite nhóm file theo `event_time` để các giá trị gần nhau nằm trong file có khoảng hẹp.",
                "Tạo điều kiện cho file pruning theo khoảng giờ.",
            ),
            opt(
                "Rewrite nhóm file theo `device_id` trước, sau đó theo thời gian trong từng thiết bị.",
                "Khóa dẫn đầu không khớp predicate chỉ theo giờ.",
            ),
            opt(
                "Sort riêng từng file theo thời gian rồi thay file tại chỗ, giữ nguyên tập dòng của từng file.",
                "Bounds của mỗi file không đổi.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Điều kiện lọc giờ giao với bounds của cả 24 file nên chỉ sắp xếp các dòng trong từng file không đủ. Cần thay đổi tập dòng nằm trong mỗi file để giảm độ chồng lấn giữa các miền thời gian. Kết quả lý tưởng là một file mỗi giờ, nhưng số file thực tế tùy phân phối và kích thước đầu ra. Sau rewrite phải kiểm tra metadata và kế hoạch đọc."
        ),
        "tradeoff": vi(
            "Rewrite có thể tăng CPU, shuffle và chi phí ghi trước khi tiết kiệm lượt đọc."
        ),
    },
    {
        "id": "sys-st-so-metadata",
        "title": vi("Khai báo thứ tự nhưng file không đổi"),
        "kind": "single",
        "node": P("sorter"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Phân biệt sort order metadata với layout thực tế."),
        "tags": ["pattern:sorter", "tool:iceberg"],
        "prompt": vi(
            "Nhóm vận hành `sensor_readings` đổi sort order của Iceberg 1.9.0 lúc 08:10 ngày 15/11/2026. Ngay sau đó, query giờ 10 vẫn chọn 24 file lịch sử mỗi file 1 GB. Kiểm tra cho thấy bounds của file không đổi và chưa chạy bất kỳ procedure rewrite nào. Dữ liệu đang đúng, chỉ có mục tiêu giảm đọc file chưa đạt. Writer mới vẫn hoạt động bình thường. Bạn chọn thao tác tiếp theo nào?"
        ),
        "hints": [
            vi("File được ghi trước hay sau khi khai báo order?"),
            vi("Bounds rộng vẫn giao với giờ lọc."),
            vi("Cần đo phạm vi file thực sự được rewrite."),
        ],
        "options": [
            opt(
                "Chạy rewrite có chiến lược sort trên các file mục tiêu rồi so bounds và query plan trước sau.",
                "Tác động đến layout của file đã chọn.",
            ),
            opt(
                "Chạy compaction kiểu bin-pack và giả định các file đầu ra tự có miền giờ không giao nhau.",
                "Compaction theo kích thước không chứng minh clustering theo giờ.",
            ),
            opt(
                "Thêm `ORDER BY event_time` vào SELECT của dashboard và dùng thứ tự kết quả để suy ra pruning.",
                "Sort kết quả không tổ chức lại file lưu trữ.",
            ),
            opt(
                "Đổi sort order thêm một lần, giữ nguyên file lịch sử rồi cập nhật bảng thống kê của dashboard.",
                "Không thay đổi tập dòng trong file.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Sort order là thông tin định hướng layout ghi, không phải bằng chứng rằng file đã được tổ chức lại. Những file có bounds rộng vẫn là ứng viên cho truy vấn giờ. Rewrite theo khóa thời gian cho phạm vi cần cải thiện mới có thể thay đổi miền giá trị của file. Cần kiểm tra số file thực sự rewrite và bounds đầu ra thay vì coi procedure thành công là mọi file đã đạt mục tiêu."
        ),
        "tradeoff": vi(
            "Rewrite lịch sử tạo thêm chi phí bảo trì và không nên thực hiện toàn bảng nếu chỉ một phần cần cải thiện."
        ),
    },
    {
        "id": "sys-st-so-leading",
        "title": vi("Khóa dẫn đầu trong thứ tự ghép"),
        "kind": "single",
        "node": P("sorter"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Chọn sort key dựa trên predicate, không dựa số cột."),
        "tags": ["pattern:sorter", "tool:iceberg"],
        "prompt": vi(
            "Với `sensor_readings` ngày 15/11/2026, dashboard có 90% query chỉ lọc một giờ và 10% query lọc thiết bị xuyên ngày. Mỗi thiết bị có mẫu rải khắp 24 giờ. Hai cấu hình thử đều tạo 24 file 1 GB, một cấu hình ưu tiên `device_id` và cấu hình kia ưu tiên `event_time`. Không thể duy trì hai bản vật lý trong quý này. Bạn ưu tiên thiết kế thử nghiệm nào?"
        ),
        "hints": [
            vi("Khóa dẫn đầu quyết định cách nhóm giá trị."),
            vi("Mỗi thiết bị có dữ liệu trải cả ngày."),
            vi("Chi phí cho workload phụ vẫn cần đo."),
        ],
        "options": [
            opt(
                "Giữ layout ngày, sort từng file độc lập theo giờ và coi kích thước 1 GB là điều kiện đủ.",
                "Không bảo đảm miền file hẹp nếu tập dòng không đổi.",
            ),
            opt(
                "Ưu tiên `(device_id, event_time)` rồi đánh giá chủ yếu lookup theo thiết bị xuyên ngày.",
                "Tối ưu workload phụ, mỗi miền thiết bị có thể giao mọi giờ.",
            ),
            opt(
                "Dùng hai bản sort riêng, công bố theo cùng revision và chọn bản theo từng predicate.",
                "Thiết kế hợp lý nhưng vượt ngân sách hai bản vật lý.",
            ),
            opt(
                "Ưu tiên `(event_time, device_id)` rồi đo bounds, byte và latency cho cả hai loại query.",
                "Khớp predicate chính và vẫn kiểm tra tác động phụ.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Khi mỗi thiết bị xuất hiện cả ngày, thứ tự ưu tiên thiết bị có thể tạo nhiều file với khoảng thời gian rộng. Thứ tự ưu tiên thời gian phù hợp hơn với phần lớn query chỉ lọc giờ, nhưng cần phân phối và đóng file hợp lý mới tạo được bounds hẹp. Không thể giữ hai bản nên chọn phép thử theo workload chính và đo cả mức suy giảm ở lookup phụ trước khi quyết định."
        ),
        "tradeoff": vi(
            "Layout ưu tiên thời gian có thể kém hữu ích cho lookup một thiết bị trên nhiều ngày."
        ),
        "spoken": vi(
            "Tôi ưu tiên khóa thời gian vì phần lớn truy vấn chỉ lọc giờ. Chỉ khai báo thứ tự ghi chưa đủ để chứng minh file đã hẹp khoảng. Tôi sẽ kiểm tra bounds và số file ứng viên sau rewrite. Sau đó tôi so chi phí bảo trì với lợi ích đọc của cả hai workload."
        ),
    },
    {
        "id": "sys-st-me-candidates",
        "title": vi("Khoảng giá trị và file thiếu thống kê"),
        "kind": "single",
        "node": P("metadata-enhancer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Loại tối đa file không thể khớp bằng bounds bảo thủ."),
        "tags": ["pattern:metadata-enhancer", "tool:iceberg"],
        "prompt": vi(
            "Trong `payment_events` ngày 15/11/2026, F1 có `amount_cents` từ 100 đến 2.000, F2 từ 5.000 đến 9.000, F3 không có thống kê. Cột chứa số nguyên không NULL. Reader cần tìm đúng 6.000 cent và chưa được phép bỏ qua giao dịch chỉ vì thiếu metadata. Các bounds hiện có thuộc đúng revision, nhưng không phải danh sách mọi giá trị. Mục tiêu là giảm file ứng viên tối đa an toàn. Bạn chọn tập file nào để đọc và lọc?"
        ),
        "hints": [
            vi("Giá trị nằm ngoài bounds của file nào?"),
            vi("Thiếu metadata không chứng minh file rỗng."),
        ],
        "options": [
            opt(
                "Đọc F2 và F3 rồi lọc 6.000 trên dòng thật, loại F1 dựa trên giới hạn trên.",
                "Loại đúng file chắc chắn không khớp.",
            ),
            opt(
                "Chỉ đọc F2 rồi lọc giá trị 6.000, xem F3 là file chưa có dữ liệu hợp lệ.",
                "F3 có thể chứa kết quả.",
            ),
            opt(
                "Đọc cả ba file và lọc vì bounds của F2 không chứng minh có 6.000.",
                "An toàn nhưng không tận dụng việc F1 chắc chắn không khớp.",
            ),
            opt(
                "Đọc F1 và F2 rồi lọc, bỏ F3 để giới hạn phạm vi vào file có thống kê.",
                "Đọc file không thể khớp và bỏ file chưa biết.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "F1 có giới hạn trên nhỏ hơn 6.000 nên không thể chứa giá trị cần tìm. F2 chỉ có khả năng khớp vì khoảng của nó bao phủ giá trị đó. F3 thiếu thống kê nên không có căn cứ loại. Reader giữ F2 và F3, sau đó áp dụng predicate trên các dòng thực tế. Đây là pruning bảo thủ: loại được ứng viên không thể khớp nhưng không suy diễn kết quả từ metadata."
        ),
        "tradeoff": vi(
            "Metadata thiếu làm tăng I/O, nhưng đọc thêm file an toàn hơn bỏ nhầm giao dịch."
        ),
    },
    {
        "id": "sys-st-me-stale",
        "title": vi("File bị thay dưới cùng đường dẫn"),
        "kind": "single",
        "node": P("metadata-enhancer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Ngăn false exclusion bằng version-bound metrics."),
        "tags": ["pattern:metadata-enhancer", "tool:iceberg"],
        "prompt": vi(
            "Một catalog tự quản của `payment_events` lưu upper bound 2.000 cho F1 lúc 08:00 ngày 15/11/2026. Lúc 08:05, writer thay nội dung ở cùng đường dẫn bằng file có giao dịch 6.000, nhưng chưa đổi metadata. Không thể đổi sang Iceberg ngay và query tuyệt đối không được thiếu dòng trong phiên bản đã công bố. Nhóm cho phép thay cơ chế publish file và metadata. Bạn chọn phương án nào?"
        ),
        "hints": [
            vi("Tên file không đồng nghĩa identity nội dung."),
            vi("Bounds cũ có thể loại nhầm file mới."),
            vi("Reader phải dùng một revision nhất quán."),
        ],
        "options": [
            opt(
                "Giữ đường dẫn ghi đè, cập nhật metadata trước khi ghi file và cho reader dùng bounds mới ngay.",
                "Thứ tự ngược cũng tạo khoảng lệch giữa file và metadata.",
            ),
            opt(
                "Giữ đường dẫn ghi đè, đặt TTL metadata 5 phút và đọc bounds cũ trong thời gian TTL còn hiệu lực.",
                "Vẫn có cửa sổ loại nhầm.",
            ),
            opt(
                "Ghi file bất biến, gắn metrics với revision mới rồi công bố một tập file và metrics nhất quán.",
                "Loại bỏ cửa sổ ghép nội dung mới với bounds cũ.",
            ),
            opt(
                "Ghi file mới ở đường dẫn riêng, cho reader mở file mới nhưng dùng bounds của revision trước tới khi refresh.",
                "Ghép file và metadata khác revision.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Upper bound 2.000 chỉ có nghĩa đối với nội dung F1 cũ. Sau khi file bị thay, cache metadata dù chưa hết TTL vẫn có thể khiến query bỏ giao dịch 6.000. Dùng file bất biến và công bố một revision chứa đúng file cùng metrics giúp reader không ghép nhầm. Nếu bounds chưa có hoặc không xác minh được, reader phải giữ file ứng viên thay vì cố prune dựa vào metadata cũ."
        ),
        "tradeoff": vi(
            "Giữ file bất biến và revision metadata làm tăng storage và yêu cầu bảo trì vòng đời."
        ),
    },
    {
        "id": "sys-st-me-budget",
        "title": vi("Thu thập thống kê có chọn lọc"),
        "kind": "single",
        "node": P("metadata-enhancer"),
        "level": S,
        "skill": "cost",
        "minutes": 8,
        "objective": vi("Cân bằng metrics mode, layout và hiệu quả pruning."),
        "tags": ["pattern:metadata-enhancer", "tool:iceberg"],
        "prompt": vi(
            "Nhóm `payment_events` chạy Iceberg 1.9.0 ngày 15/11/2026. Predicate đối soát chủ yếu trên `amount_cents`, nhiều cột chuỗi dài hiếm được lọc. Sau thử nghiệm, các file chứa khoảng tiền rộng và tỷ lệ loại file thấp. Ngân sách metadata giới hạn, nhưng nhóm được phép thử rewrite một partition. Không yêu cầu min/max chính xác cho mọi cột. Nhóm cần giải thích lợi ích bằng số file bị loại. Bạn chọn kế hoạch tối ưu nào?"
        ),
        "hints": [
            vi("Metrics rộng có loại được nhiều file không?"),
            vi("Cột chuỗi dài có phục vụ predicate chính không?"),
            vi("Cần phân biệt chất lượng layout và độ chi tiết metrics."),
        ],
        "options": [
            opt(
                "Chỉ thêm manifest danh sách file, không ghi bounds và kỳ vọng loại file theo giá trị tiền.",
                "File membership không chứng minh nội dung không khớp.",
            ),
            opt(
                "Giảm metrics cho mọi cột kể cả tiền, giữ layout hiện tại rồi chỉ đo thời gian listing.",
                "Không đánh giá chi phí predicate chính.",
            ),
            opt(
                "Đo bounds trên `amount_cents`, thử clustering theo cột đó và chọn metrics cần thiết thay vì bật full mọi cột.",
                "Thu hẹp miền file và giữ metadata tập trung vào workload.",
            ),
            opt(
                "Bật full metrics cho mọi cột, giữ nguyên layout và coi thống kê chính xác là đủ để tăng pruning.",
                "Vượt ngân sách và miền chính xác vẫn có thể rất rộng.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Metrics không thay đổi vị trí của các dòng. Nếu miền tiền trong mỗi file quá rộng, giới hạn chính xác hơn cũng có thể không loại thêm ứng viên. Thử clustering cho partition đại diện và thu thập metrics phù hợp với predicate giúp đo lợi ích thực sự của cả layout lẫn metadata. Chọn mode cho từng cột theo nhu cầu tránh tốn ngân sách cho chuỗi dài không được lọc, đồng thời vẫn giữ quy tắc pruning bảo thủ."
        ),
        "tradeoff": vi(
            "Clustering và metrics đều có chi phí ghi; chỉ triển khai nếu lượt đọc lặp đủ bù chi phí."
        ),
        "spoken": vi(
            "Tôi sẽ đo miền giá trị của file trước khi tăng độ chi tiết thống kê. Nếu các miền quá rộng, thống kê chính xác hơn cũng không giúp loại nhiều file. Tôi thử clustering theo tiền trên một partition đại diện. Tôi chỉ thu thập thêm metrics ở những cột có lợi ích đã đo."
        ),
    },
    {
        "id": "sys-st-dm-work",
        "title": vi("Chi phí truy vấn lặp lại"),
        "kind": "single",
        "node": P("dataset-materializer"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Chọn lưu kết quả có refresh thay cho phép tính lặp."),
        "tags": ["pattern:dataset-materializer", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, dashboard `store_sales` đọc PostgreSQL 16 khoảng 60 lần mỗi giờ. Mỗi query tổng hợp `sales` mất 40 giây trong phép đo thử, nhưng người dùng chấp nhận dữ liệu chậm tối đa 15 phút. Nhóm có ngân sách refresh mỗi 10 phút và cần tái sử dụng kết quả giữa các phiên đọc. Truy vấn giữ grain ngày và cửa hàng. Dashboard có nhiều người dùng độc lập. Bạn chọn cách tổ chức nào?"
        ),
        "hints": [
            vi("Các lượt đọc có cùng phép tính không?"),
            vi("Yêu cầu độ mới cho phép tính trước bao lâu?"),
        ],
        "options": [
            opt(
                "Tạo materialized view theo ngày và cửa hàng, refresh mỗi 10 phút và theo dõi tuổi nguồn.",
                "Tái sử dụng kết quả và kiểm tra freshness.",
            ),
            opt(
                "Tạo bảng sao chép toàn bộ `sales` không tổng hợp, chạy lại GROUP BY mỗi lượt dashboard.",
                "Không loại phép tổng hợp lặp.",
            ),
            opt(
                "Tạo bảng tổng hợp mỗi ngày một lần, cho dashboard đọc cả ngày từ một snapshot.",
                "Vượt ngưỡng độ mới 15 phút.",
            ),
            opt(
                "Tạo view thường với query tổng hợp, cho mọi dashboard đọc view và giữ lịch đọc như cũ.",
                "View thường không tự lưu kết quả đã tính.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Mỗi giờ có 60 phép tổng hợp giống nhau, tương ứng 2.400 giây tính lớn theo mô hình đơn giản. Sáu refresh mất khoảng 240 giây, trước khi tính các chi phí phụ. Materialized view giữ kết quả nên các phiên đọc không cần lặp toàn bộ phép tính. Lịch 10 phút có biên cho SLA 15 phút, nhưng phải giám sát mốc nguồn thực tế và lỗi refresh thay vì chỉ dựa vào lịch."
        ),
        "tradeoff": vi(
            "Materialization thêm chi phí refresh và storage, đổi lại query đọc ít computation hơn."
        ),
    },
    {
        "id": "sys-st-dm-concurrent",
        "title": vi("Refresh trong giờ cao điểm"),
        "kind": "single",
        "node": P("dataset-materializer"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Xác định điều kiện dùng concurrent refresh."),
        "tags": ["pattern:dataset-materializer", "tool:postgresql"],
        "prompt": vi(
            "`store_sales` ngày 15/11/2026 đã có dữ liệu trong materialized view PostgreSQL 16. Dashboard không được bị refresh khóa khỏi SELECT, còn job chỉ cần thay toàn bộ kết quả mỗi 10 phút. Hai cột `sale_date` và `store_id` không NULL, duy nhất theo grain. Hiện view chưa có unique index và nhóm có quyền owner để thay đổi cấu hình trước giờ cao điểm. Kết quả vẫn cần sẵn sàng. Bạn chọn cách refresh nào?"
        ),
        "hints": [
            vi("View đã được populate hay chưa?"),
            vi("Index cần bao phủ mọi dòng và dùng cột."),
            vi("CONCURRENTLY không biến refresh thành incremental."),
        ],
        "options": [
            opt(
                "Tạo unique index chỉ trên cửa hàng, dùng concurrent refresh và bỏ ngày khỏi khóa để giảm index size.",
                "Cửa hàng có nhiều ngày nên khóa không duy nhất.",
            ),
            opt(
                "Tạo partial unique index chỉ cho ngày hiện tại, dùng concurrent refresh để cập nhật toàn bộ view.",
                "Index chỉ bao phủ một phần dòng không đáp ứng điều kiện.",
            ),
            opt(
                "Tạo unique index trên `(sale_date, store_id)` bao phủ mọi dòng rồi refresh concurrently.",
                "Đáp ứng điều kiện và không khóa các SELECT khỏi view.",
            ),
            opt(
                "Tạo unique index trên grain đầy đủ rồi refresh mặc định, dựa vào index để reader tiếp tục SELECT.",
                "Refresh mặc định có thể khóa SELECT.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "PostgreSQL 16 yêu cầu view đã có dữ liệu và một unique index phù hợp bao phủ mọi dòng để dùng CONCURRENTLY. Index theo cửa hàng đơn lẻ không đúng grain; partial index không đáp ứng điều kiện. Index trên cả ngày và cửa hàng giúp dùng concurrent refresh, giữ khả năng SELECT đồng thời. Phép refresh vẫn thay toàn bộ nội dung và một view chỉ có một refresh tại một thời điểm."
        ),
        "tradeoff": vi(
            "Concurrent refresh có điều kiện index và có thể tốn thêm tài nguyên so với refresh thông thường."
        ),
    },
    {
        "id": "sys-st-dm-stale",
        "title": vi("Lịch đúng nhưng kết quả quá cũ"),
        "kind": "single",
        "node": P("dataset-materializer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế freshness contract theo mốc nguồn đã công bố."),
        "tags": ["pattern:dataset-materializer", "tool:postgresql"],
        "prompt": vi(
            "Lần refresh `store_sales` lấy nguồn đến 08:00 ngày 15/11/2026 và công bố thành công sau 40 giây. Lần 08:10 lỗi; lúc 08:16 dashboard vẫn có kết quả 08:00. SLA độ mới 15 phút là bắt buộc, nhưng nhóm được phép hiển thị bản cũ có cảnh báo thay vì bỏ hết dashboard. Không thể query bảng `sales` trực tiếp khi lỗi. Bạn chọn trạng thái và cách khôi phục nào?"
        ),
        "hints": [
            vi("Độ mới tính từ mốc nguồn nào?"),
            vi("Lần refresh lỗi có tạo revision mới không?"),
            vi("Bản cũ có thể hiển thị nhưng phải báo trạng thái."),
        ],
        "options": [
            opt(
                "Giữ bản 08:00, đánh dấu mới đến 08:10 vì lịch refresh đã kích hoạt và retry theo lịch.",
                "Mốc kích hoạt không chứng minh dữ liệu nguồn đã được đọc.",
            ),
            opt(
                "Giữ bản 08:00, đặt lại as_of theo thời điểm kiểm tra dashboard và cảnh báo khi SELECT lỗi.",
                "SELECT thành công không làm dữ liệu mới hơn.",
            ),
            opt(
                "Giữ mốc 08:00, báo stale lúc 08:16 và chỉ đổi mốc khi revision refresh mới được công bố.",
                "Đo đúng tuổi nguồn và đáp ứng chế độ hiển thị cho phép.",
            ),
            opt(
                "Giữ bản 08:00 không cảnh báo tới lần refresh 08:20, vì lịch dự kiến vẫn trong chu kỳ 10 phút.",
                "Tuổi dữ liệu đã vượt 15 phút lúc 08:16.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Độ mới thuộc về revision dữ liệu mà dashboard đọc, không phải lịch của orchestrator. Lần 08:10 thất bại nên cutoff vẫn là 08:00; lúc 08:16 đã vượt 15 phút. Giữ bản cũ với cảnh báo là lựa chọn được nghiệp vụ cho phép. Retry cần công bố kết quả và mốc nguồn tương ứng, không sửa timestamp độc lập để làm trạng thái trông mới trong khi giá trị chưa thay đổi."
        ),
        "tradeoff": vi(
            "Phục vụ bản stale giữ tính sẵn sàng nhưng người dùng phải nhận biết và không dùng nó như dữ liệu mới."
        ),
        "spoken": vi(
            "Tôi đo độ mới theo dữ liệu đã công bố, không theo lịch chạy. Lần 08:10 thất bại nên cutoff vẫn là 08:00. Tôi cho dashboard đọc bản cũ kèm cảnh báo stale như nghiệp vụ cho phép. Khi refresh thành công, tôi mới chuyển mốc cùng revision mới."
        ),
    },
    {
        "id": "sys-st-mf-replay",
        "title": vi("Danh sách file thay đổi giữa hai lần nạp"),
        "kind": "single",
        "node": P("manifest"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Cố định input membership cho retry."),
        "tags": ["pattern:manifest", "tool:redshift"],
        "prompt": vi(
            "Batch `supplier_orders` ngày 15/11/2026 gồm 120 file, đã được duyệt revision 7 lúc 08:00. Trong lúc Redshift chờ retry, hai file correction revision 8 xuất hiện dưới cùng prefix. Các file cũ có đường dẫn bất biến và đủ retention. Lần nạp này bắt buộc dùng đúng 120 file đã duyệt; cơ chế chống lặp ở bảng đích đã được xử lý riêng. Không được trộn correction vào batch. Bạn chọn nguồn đầu vào nào?"
        ),
        "hints": [
            vi("Tập file được duyệt thuộc revision nào?"),
            vi("Listing lúc retry khác listing lúc duyệt ở đâu?"),
        ],
        "options": [
            opt(
                "Dùng manifest revision 7 nhưng bổ sung hai file correction để tận dụng dữ liệu mới trước lần nạp.",
                "Thay đổi tập file đã duyệt.",
            ),
            opt(
                "Dùng manifest revision 7 với các đường dẫn bất biến và chỉ nạp 120 file trong danh sách.",
                "Cố định input đúng revision.",
            ),
            opt(
                "Listing lại prefix tại thời điểm retry, lọc những file có ngày nghiệp vụ 15/11 rồi nạp.",
                "Hai correction cũng thuộc ngày này.",
            ),
            opt(
                "Dùng manifest revision 8, giữ ledger revision 7 để không phải thay đổi batch identity của lần retry.",
                "Input và identity batch không còn khớp.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Yêu cầu là phát lại đúng phiên bản đã duyệt chứ không phải nạp mọi file hợp lệ đang có. Listing mới trả 122 file vì có hai correction thuộc revision khác. Manifest r7 chỉ định 120 đường dẫn bất biến, vì vậy có thể dựng lại đúng input trong thời gian retention. Việc chống lặp ở đích là contract riêng đã được đề xử lý; danh sách cố định không tự cung cấp bảo đảm đó."
        ),
        "tradeoff": vi(
            "Giữ manifest và file bất biến làm tăng công việc quản lý phiên bản và retention."
        ),
    },
    {
        "id": "sys-st-mf-required",
        "title": vi("Một file bắt buộc không còn tồn tại"),
        "kind": "single",
        "node": P("manifest"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt mandatory flag, completeness và duplicate paths."),
        "tags": ["pattern:manifest", "tool:redshift"],
        "prompt": vi(
            "Đội nạp `supplier_orders` kiểm tra manifest r7 ngày 15/11/2026 và thấy một trong 120 URL trả về không tồn tại. Do cấu hình mặc định, các entry chưa chỉ định `mandatory`. Hợp đồng yêu cầu đủ mọi file trước khi bản 12 GB được công bố; không được thay file thiếu bằng correction r8. Đội có thể sửa bước xác minh và nội dung manifest rồi retry. Bạn chọn cách vận hành nào?"
        ),
        "hints": [
            vi("Mặc định của mandatory cho phép điều gì?"),
            vi("Một URL lặp không thay thế một file thiếu."),
            vi("Tập file phải đúng revision 7."),
        ],
        "options": [
            opt(
                "Đặt mandatory true cho mọi file, kiểm tra URL duy nhất và phục hồi đúng file r7 trước retry.",
                "Buộc thiếu file là lỗi và giữ đúng input.",
            ),
            opt(
                "Thay URL thiếu bằng correction r8 có cùng tên nghiệp vụ, đặt mandatory true cho mọi entry.",
                "Nạp dữ liệu sai revision.",
            ),
            opt(
                "Đặt mandatory true cho file hiện có, cho entry thiếu giữ false để load hoàn thành rồi cảnh báo.",
                "Chính file cần bắt buộc lại được bỏ qua.",
            ),
            opt(
                "Giữ mandatory mặc định, nạp các file có mặt rồi đánh dấu đủ nếu tổng byte gần 12 GB.",
                "Không kiểm soát đủ file bắt buộc.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Mandatory mặc định false nên không thể dùng một lần COPY thành công để chứng minh đủ mọi file r7. Đặt true cho từng file bắt buộc và xác minh danh sách không lặp giúp thực thi hợp đồng đầu vào. File correction thuộc revision khác không phải bản thay thế tương đương. Khi thiếu file, phải phục hồi đúng nội dung hoặc dừng công bố; kích thước tổng gần 12 GB không chứng minh membership đúng."
        ),
        "tradeoff": vi(
            "Chính sách bắt buộc làm giảm khả năng công bố khi nguồn thiếu nhưng tránh phát hành batch không đầy đủ."
        ),
    },
    {
        "id": "sys-st-mf-commit",
        "title": vi("Mất phản hồi sau lần nạp"),
        "kind": "single",
        "node": P("manifest"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Tách identity đầu vào và idempotent write."),
        "tags": ["pattern:manifest", "tool:redshift"],
        "prompt": vi(
            "`supplier_orders` r7 ngày 15/11/2026 có manifest cố định 120 file. Lần COPY đầu trả kết quả không xác định do mất kết nối; có thể đã ghi đủ dữ liệu. Đích hiện cho phép append và cùng ngày có các batch từ nhà cung cấp khác. Nhóm có thể thêm bảng ledger cùng database và chạy ghi đích cùng ledger trong một transaction, nhưng không được xóa toàn ngày. Bạn chọn giao thức retry nào?"
        ),
        "hints": [
            vi("Manifest ổn định có cho biết commit thành công không?"),
            vi("Phạm vi batch nhỏ hơn cả ngày."),
            vi("Ledger và dữ liệu có thể commit cùng nhau."),
        ],
        "options": [
            opt(
                "Kiểm tra số file trong manifest, nếu vẫn đủ 120 thì append lại và ghi batch identity sau COPY.",
                "Input đủ không chứng minh đích chưa có dữ liệu.",
            ),
            opt(
                "Luôn xóa và nạp lại toàn ngày từ manifest r7 trong transaction, cập nhật ledger cùng dữ liệu.",
                "Xóa dữ liệu của nhà cung cấp khác.",
            ),
            opt(
                "Kiểm tra ledger theo batch, ghi đích và ledger trong cùng transaction, phối hợp để loại attempt trùng.",
                "Bảo vệ tác động ghi theo batch mà không xóa batch khác.",
            ),
            opt(
                "Ghi dữ liệu trong transaction riêng, sau đó ghi ledger batch khi driver nhận được phản hồi thành công.",
                "Mất phản hồi sau commit để lại khoảng trống trước ledger.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Manifest chỉ giữ nguyên danh sách input. Nếu COPY đã commit nhưng phản hồi mất, append lại vẫn tạo tác động lần hai. Với ledger và ghi đích cùng transaction, trạng thái hoàn thành có thể phản ánh chính commit đó; cơ chế loại chạy trùng cần ngăn hai attempt cùng qua bước kiểm tra. Phạm vi batch identity bảo vệ dữ liệu nhà cung cấp khác, khác với việc xóa toàn bộ ngày trước khi nạp lại."
        ),
        "tradeoff": vi(
            "Transaction và cơ chế phối hợp theo batch làm tăng độ phức tạp nhưng bảo vệ retry trong phạm vi đúng."
        ),
        "spoken": vi(
            "Tôi sẽ giữ manifest r7 làm identity của tập đầu vào. Khi mất phản hồi, tôi kiểm tra ledger thay vì append lại ngay. Ledger và dữ liệu phải commit cùng nhau, đồng thời cần loại các lần chạy chồng nhau. Tôi không xóa toàn ngày vì vẫn có batch của nhà cung cấp khác."
        ),
    },
    {
        "id": "sys-st-no-entity",
        "title": vi("Tên cửa hàng lặp trên dòng hàng"),
        "kind": "single",
        "node": P("normalizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Đặt thuộc tính ở thực thể xác định nó."),
        "tags": ["pattern:normalizer", "tool:postgresql"],
        "prompt": vi(
            "`order_items` ngày 15/11/2026 có hai triệu dòng thuộc 400 cửa hàng, riêng cửa hàng 17 có 12.000 dòng. Báo cáo cần tên cửa hàng hiện tại nhưng phải giữ giá bán thực tế của từng dòng hàng. Một sản phẩm có thể bán ở nhiều mức giá khác nhau. Nhóm muốn đổi tên cửa hàng bằng một lần cập nhật nguồn, vẫn giữ được doanh thu lịch sử. Bạn chọn mô hình nào?"
        ),
        "hints": [
            vi("Khóa nào xác định tên hiện tại?"),
            vi("Giá thực tế thuộc sản phẩm hay dòng hàng?"),
        ],
        "options": [
            opt(
                "Tách bảng sản phẩm và lưu giá hiện tại trong đó, giữ tên cửa hàng trên mọi dòng bán.",
                "Không giảm lặp tên, thay đổi nghĩa giá bán.",
            ),
            opt(
                "Tách `stores` và `products`, lấy cả tên hiện tại lẫn giá hiện tại từ hai bảng khi báo cáo.",
                "Giá danh mục thay đổi sẽ làm sai doanh thu lịch sử.",
            ),
            opt(
                "Tách tên cửa hàng thành bảng theo `line_id`, giữ giá dòng hàng và join lại khi đọc.",
                "Vẫn phải sửa 12.000 tên lặp.",
            ),
            opt(
                "Tách `stores` theo `store_id`, giữ giá thực tế ở `order_lines` và join tên theo khóa.",
                "Đúng phụ thuộc và grain.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tên hiện tại và vùng được xác định bởi store_id trong hợp đồng này, nên một dòng stores có thể phục vụ mọi dòng hàng của cửa hàng. Giá bán lại phụ thuộc vào từng giao dịch, không chỉ product_id. Đặt giá thực tế ở order_lines giữ nguyên doanh thu lịch sử khi giá danh mục đổi. Mô hình giảm phạm vi cập nhật tên từ 12.000 xuống một dòng nhưng cần phép join khi đọc."
        ),
        "tradeoff": vi(
            "Tách thực thể giảm dữ liệu lặp nhưng báo cáo cần tham chiếu tên hiện tại phải join."
        ),
    },
    {
        "id": "sys-st-no-keys",
        "title": vi("Kiểm tra sau migration"),
        "kind": "single",
        "node": P("normalizer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Bảo vệ cardinality và tham chiếu khi chuẩn hóa."),
        "tags": ["pattern:normalizer", "tool:postgresql"],
        "prompt": vi(
            "Sau migration `order_items` ngày 15/11/2026, PostgreSQL 16 có `stores` 400 dòng và `order_lines` hai triệu dòng. Tổng doanh thu sau khi join cao hơn nguồn; kiểm tra thấy hai dòng `stores` cùng `store_id=17` nhưng tên khác nhau. Nghiệp vụ xác nhận mỗi cửa hàng chỉ có một tên hiện tại. Nhóm có quyền chỉnh constraint và cần giữ tất cả dòng hàng hợp lệ. Bạn chọn cách xử lý nào?"
        ),
        "hints": [
            vi("Hai kết quả join cho một khóa làm gì với doanh thu?"),
            vi("Khóa phải đại diện thực thể duy nhất."),
            vi("Constraint không tự chọn tên nghiệp vụ đúng."),
        ],
        "options": [
            opt(
                "Khai báo khóa ghép `(store_id, store_name)` ở stores rồi join theo store_id như cũ.",
                "Vẫn cho phép nhiều dòng tham chiếu trên một store_id.",
            ),
            opt(
                "Dùng DISTINCT trên các cột hiển thị sau join, giữ hai dòng stores để lưu lịch sử tên hiện tại.",
                "Không giải quyết ambiguity và có thể loại dòng hàng hợp lệ.",
            ),
            opt(
                "Giữ cả hai dòng stores, join theo store_id và chia doanh thu mỗi dòng cho số tên khớp.",
                "Tổng có thể cân nhưng tên nghiệp vụ và grain vẫn sai.",
            ),
            opt(
                "Đối soát tên đúng, giữ một dòng mỗi store_id rồi thêm primary key và foreign key từ order_lines.",
                "Bảo vệ cardinality của join và tính tham chiếu.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Join một dòng hàng với hai dòng stores làm dòng giao dịch xuất hiện hai lần, do đó tổng tiền tăng. Đề yêu cầu một tên hiện tại nên cần xác định bản ghi đúng từ nguồn có trách nhiệm, không chọn tùy ý. Primary key trên store_id ngăn hai bản ghi cùng khóa; foreign key bảo vệ tham chiếu. Sau sửa phải đối soát lại số dòng và tổng tiền theo grain dòng hàng."
        ),
        "tradeoff": vi(
            "Constraint có chi phí xác minh và duy trì nhưng giảm rủi ro dữ liệu trùng hoặc mất tham chiếu."
        ),
    },
    {
        "id": "sys-st-no-history",
        "title": vi("Yêu cầu tên tại thời điểm bán"),
        "kind": "single",
        "node": P("normalizer"),
        "level": S,
        "skill": "modeling",
        "minutes": 8,
        "objective": vi("Phân biệt current entity với lịch sử thuộc tính."),
        "tags": ["pattern:normalizer", "tool:postgresql"],
        "prompt": vi(
            "Trong mô hình `stores` và `order_lines` ngày 15/11/2026, cửa hàng 17 đổi tên lúc 08:00 và có 12.000 dòng hàng lịch sử. Yêu cầu mới bổ sung báo cáo tên tại lúc bán bên cạnh báo cáo tên hiện tại. Nhóm có lịch sử thay đổi tên đáng tin cậy, được phép tạo bảng version nhưng không được sửa giá thực tế của dòng hàng. Các khoảng hiệu lực không được chồng lấn. Bạn chọn thiết kế nào?"
        ),
        "hints": [
            vi("Tên hiện tại có đủ để tái tạo quá khứ không?"),
            vi("Cần thời điểm giao dịch hoặc version tham chiếu."),
            vi("Giá thực tế không đổi theo tên."),
        ],
        "options": [
            opt(
                "Sao chép tên hiện tại vào mọi dòng lịch sử mỗi lần đổi tên, giữ giá giao dịch không đổi.",
                "Ghi đè tên tại thời điểm bán.",
            ),
            opt(
                "Giữ một bảng stores chỉ có tên hiện tại, dùng ngày bán để đổi cách hiển thị tên cũ từ tên mới.",
                "Không còn dữ kiện lịch sử để tra đúng.",
            ),
            opt(
                "Tạo bảng lịch sử tên theo store_id, join mọi version của cửa hàng rồi lấy tên đầu tiên trong kết quả.",
                "Không ràng buộc version phù hợp thời điểm giao dịch.",
            ),
            opt(
                "Giữ tên hiện tại và lịch sử hiệu lực riêng, join theo khóa và thời điểm bán hoặc version đã ghi.",
                "Đáp ứng cả hai nghĩa thời gian.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Chuẩn hóa không có nghĩa chỉ lưu trạng thái mới nhất của mọi thực thể. Khi tên tại thời điểm bán là một dữ kiện bắt buộc, lịch sử hiệu lực hoặc version tham chiếu phải còn tồn tại. Mỗi giao dịch cần khớp tối đa một version theo thời điểm, đồng thời báo cáo hiện tại dùng trạng thái hiện hành. Giá thực tế vẫn ở grain dòng hàng và không bị cập nhật bởi thay đổi tên."
        ),
        "tradeoff": vi(
            "Lịch sử version làm tăng dữ liệu và độ phức tạp temporal join so với mô hình current-only."
        ),
        "spoken": vi(
            "Tôi giữ riêng trạng thái hiện tại và lịch sử tên cửa hàng. Mỗi dòng hàng phải có mốc thời gian hoặc version tham chiếu để tìm đúng tên lúc bán. Tôi sẽ kiểm tra các khoảng hiệu lực không chồng lấn. Giá giao dịch vẫn thuộc dòng hàng, không bị thay bởi giá danh mục mới."
        ),
    },
    {
        "id": "sys-st-de-grain",
        "title": vi("Giảm phép join khi đọc doanh thu"),
        "kind": "single",
        "node": P("denormalizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Sao chép thuộc tính có chủ đích mà giữ grain."),
        "tags": ["pattern:denormalizer", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, dashboard đọc `sales_lines` 20 triệu dòng khoảng 200 lần mỗi giờ. Phần lớn query cần doanh thu theo danh mục tại thời điểm bán và vùng cửa hàng hiện tại, với độ trễ vùng tối đa 30 phút. Nguồn chuẩn hóa vẫn quản lý sản phẩm và cửa hàng; có lịch sử danh mục đáng tin cậy. Bảng phục vụ phải giữ mỗi `line_id` đúng một dòng. Bạn chọn mô hình đọc nào?"
        ),
        "hints": [
            vi("Thuộc tính nào theo lịch sử, thuộc tính nào theo hiện tại?"),
            vi("Bảng đích phải giữ một dòng cho mỗi line_id."),
        ],
        "options": [
            opt(
                "Tạo `sales_enriched` từ join mọi version category của sản phẩm, giữ vùng hiện tại và giá bán.",
                "Nhiều version có thể nhân dòng và doanh thu.",
            ),
            opt(
                "Tạo `sales_enriched` mỗi line_id một dòng, lấy cả category và vùng theo trạng thái hiện tại.",
                "Sai yêu cầu category tại lúc bán.",
            ),
            opt(
                "Tạo `sales_enriched` mỗi line_id một dòng, lấy category lúc bán và vùng hiện tại theo revision.",
                "Giữ grain và hai semantics thời gian.",
            ),
            opt(
                "Tạo `sales_enriched` mỗi line_id một dòng, giữ cả category và vùng tại thời điểm bán.",
                "Sai yêu cầu vùng hiện tại.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Bảng phục vụ có thể giảm số join khi đọc bằng cách sao chép thuộc tính từ nguồn chuẩn hóa. Tuy nhiên, thuộc tính danh mục phải đại diện thời điểm bán, trong khi vùng cửa hàng cần revision hiện tại. Hai hợp đồng này không thể thay bằng một quy tắc lấy latest chung. Grain một line_id đòi hỏi mỗi lookup nguồn có tối đa một kết quả phù hợp; nếu không, phép tổng doanh thu sẽ bị nhân."
        ),
        "tradeoff": vi(
            "Sao chép giúp đọc thuận tiện hơn nhưng cần cập nhật vùng và kiểm tra consistency theo revision."
        ),
    },
    {
        "id": "sys-st-de-partial",
        "title": vi("Cửa hàng đổi vùng giữa refresh"),
        "kind": "single",
        "node": P("denormalizer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Công bố đủ phạm vi correction trước khi thay revision."),
        "tags": ["pattern:denormalizer", "tool:postgresql"],
        "prompt": vi(
            "Cửa hàng 17 trong `sales_enriched` có 50.000 dòng, vùng chuyển từ North sang Central lúc 08:00 ngày 15/11/2026. Job sửa được 30.000 dòng rồi lỗi lúc 08:10. Dashboard cho phép giữ bản cũ nhất quán trong 30 phút, nhưng không cho hiện cùng cửa hàng ở hai vùng. Bảng nguồn chuẩn hóa còn đủ dữ liệu và staging riêng được phép dùng. Dashboard phải tiếp tục phục vụ. Bạn chọn cách công bố nào?"
        ),
        "hints": [
            vi("Độ mới được phép trễ bao lâu?"),
            vi("Người đọc có được thấy trạng thái 30.000/50.000 không?"),
            vi("Phạm vi correction là cả 50.000 dòng."),
        ],
        "options": [
            opt(
                "Giữ revision cũ, dựng đủ 50.000 dòng trong staging, kiểm tra rồi công bố correction cùng revision.",
                "Đáp ứng yêu cầu nhất quán trong thời gian cho phép.",
            ),
            opt(
                "Chỉ sửa giao dịch mới từ 08:00, giữ 50.000 dòng cũ ở North rồi công bố cùng revision.",
                "Áp dụng nghĩa vùng tại lúc bán thay vì vùng hiện tại.",
            ),
            opt(
                "Công bố 30.000 dòng đã sửa, đánh dấu revision final rồi retry 20.000 dòng còn lại trong 30 phút.",
                "Bản final không nhất quán dù chưa hết SLA.",
            ),
            opt(
                "Tạm dừng toàn dashboard tới khi sửa đủ, dù revision cũ hợp lệ và nằm trong ngưỡng độ mới.",
                "Không tận dụng chế độ giữ bản cũ; nếu cần sẵn sàng thì gây gián đoạn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Vùng hiện tại phải nhất quán trong toàn bộ phạm vi 50.000 dòng của cửa hàng. Công bố từng phần làm báo cáo chia cùng thực thể vào hai nhóm. Vì hợp đồng cho phép đọc bản cũ trong 30 phút, có thể giữ revision North hoàn chỉnh trong lúc sửa, xác minh phạm vi rồi chuyển sang revision Central. Không cập nhật cutoff nếu correction chưa được công bố, và cần cảnh báo khi vượt SLA."
        ),
        "tradeoff": vi(
            "Giữ revision cũ và staging tăng dung lượng tạm thời nhưng tránh hiển thị trạng thái lai."
        ),
    },
    {
        "id": "sys-st-de-alternative",
        "title": vi("Khi query chỉ cần một kết quả tổng hợp"),
        "kind": "single",
        "node": P("denormalizer"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Chọn materialization ở grain nhỏ hơn khi không cần chi tiết."),
        "tags": ["pattern:denormalizer", "tool:postgresql"],
        "prompt": vi(
            "Ở workload `sales_lines` 20 triệu dòng ngày 15/11/2026, nhóm xác nhận toàn bộ 200 lượt đọc dashboard mỗi giờ chỉ cần tổng doanh thu theo ngày, category tại lúc bán và vùng hiện tại. Điều tra chi tiết vẫn đọc nguồn chuẩn hóa riêng. Hai phút là SLA query, độ trễ vùng tối đa 30 phút, ngân sách storage cho bảng phục vụ không đủ 20 triệu dòng nhưng đủ aggregate. Bạn chọn thiết kế nào?"
        ),
        "hints": [
            vi("Dashboard cần grain dòng hàng không?"),
            vi("Bảng nguồn còn phục vụ truy vấn chi tiết."),
            vi("Ngân sách đủ cho grain nào?"),
        ],
        "options": [
            opt(
                "Tạo One Big Table đủ 20 triệu dòng và refresh thuộc tính theo revision, giữ nguyên grain dòng hàng.",
                "Vượt ngân sách dù phù hợp truy vấn chi tiết.",
            ),
            opt(
                "Tính trước aggregate ở grain dashboard, giữ nguồn chuẩn hóa để điều tra và quản lý refresh theo revision.",
                "Giảm storage và computation phù hợp query.",
            ),
            opt(
                "Tạo aggregate theo vùng hiện tại và category hiện tại, refresh mỗi 10 phút để giảm số nhóm lịch sử.",
                "Sai nghĩa category tại lúc bán.",
            ),
            opt(
                "Giữ nguồn chuẩn hóa và chạy đầy đủ phép join, GROUP BY mỗi lượt, dù đo baseline vượt SLA.",
                "Không giải quyết chi phí tính lặp và SLA.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Dashboard không cần từng dòng hàng nên một bảng sao chép 20 triệu dòng là phạm vi lớn hơn nhu cầu. Aggregate đã tính trước có thể giữ các chiều đúng nghiệp vụ trong số nhóm nhỏ hơn, trong khi nguồn chuẩn hóa tiếp tục phục vụ điều tra chi tiết. Thiết kế phải làm mới vùng hiện tại trong SLA, không thay category lịch sử bằng category hiện tại. Cần đo chi phí refresh để xác nhận phương án thực sự khả thi."
        ),
        "tradeoff": vi(
            "Aggregate giảm khả năng truy vấn tùy ý so với bảng chi tiết nên phải giữ đường đọc nguồn cho điều tra."
        ),
        "spoken": vi(
            "Tôi chọn grain nhỏ nhất đáp ứng dashboard, không sao chép 20 triệu dòng nếu không cần. Nguồn chuẩn hóa vẫn phục vụ điều tra chi tiết. Tôi giữ category tại lúc bán và cập nhật vùng hiện tại theo revision. Sau đó tôi kiểm tra thời gian refresh và độ mới trước khi cam kết SLA."
        ),
    },
    {
        "id": "sys-st-mixed",
        "title": vi("Phạm vi đọc, tập file và độ mới"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 6,
        "objective": vi("Phân biệt cơ chế chọn file, identity đầu vào và freshness."),
        "tags": [
            "pattern:metadata-enhancer",
            "pattern:manifest",
            "pattern:dataset-materializer",
            "tool:iceberg",
            "tool:redshift",
            "tool:postgresql",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, ba đội đang sửa ba sản phẩm dữ liệu. `payment_events` thiếu bounds của F3 khi tìm 6.000 cent. `supplier_orders` phải retry revision 7 với 120 file bất biến dù prefix có thêm correction. `store_sales` refresh 08:10 thất bại, bản công bố mới nhất lấy dữ liệu đến 08:00. Không được mất dòng hay báo dữ liệu mới hơn thực tế. Lúc 08:16, những quyết định nào phù hợp với cả ba hợp đồng?"
        ),
        "hints": [
            vi("Thiếu thống kê không tương đương không có kết quả."),
            vi("Retry phải dùng identity đầu vào đã duyệt."),
            vi("Độ mới tính từ cutoff của dữ liệu được đọc."),
        ],
        "options": [
            opt(
                "Giữ F3 trong tập ứng viên và áp dụng predicate khi đọc dòng thật.",
                "Không có bounds hợp lệ để chứng minh F3 không khớp.",
            ),
            opt(
                "Dùng manifest r7 để retry và giữ cơ chế chống lặp ở đích riêng.",
                "Cố định membership nhưng không gán bảo đảm idempotent cho manifest.",
            ),
            opt(
                "Bỏ F3 để duy trì chi phí đọc dự kiến; ghi cảnh báo trong báo cáo cuối.",
                "Cảnh báo không khắc phục việc bỏ sót giao dịch.",
            ),
            opt(
                "Giữ cutoff 08:00 và báo stale cho store_sales ở 08:16.",
                "Tuổi dữ liệu vượt 15 phút.",
            ),
            opt(
                "Giữ manifest r7 nhưng thay file thiếu bằng correction r8 cùng ngày nghiệp vụ.",
                "Thay đổi tập input đã duyệt.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Ba vấn đề nằm ở các ranh giới khác nhau. Metadata của file giúp loại ứng viên khi có bằng chứng không khớp, nhưng F3 chưa có bằng chứng như vậy. Manifest giữ tập file của một revision, còn tác động ghi khi retry phải được bảo vệ riêng. Với materialized view, một lần refresh thất bại không tiến cutoff của bản đã công bố; tại 08:16 dữ liệu từ 08:00 đã vượt SLA 15 phút."
        ),
        "tradeoff": vi(
            "Đọc thêm file, giữ revision và báo stale có chi phí vận hành nhưng bảo toàn contract."
        ),
    },
    {
        "id": "sys-st-case",
        "title": vi("Thiết kế kho phục vụ đối soát và dashboard"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 25,
        "objective": vi(
            "Thiết kế layout, reproducibility và mô hình đọc dưới ràng buộc chi phí và tính nhất quán."
        ),
        "tags": [
            "pattern:horizontal-partitioner",
            "pattern:bucket",
            "pattern:metadata-enhancer",
            "pattern:manifest",
            "pattern:dataset-materializer",
            "pattern:normalizer",
            "pattern:denormalizer",
            "tool:iceberg",
            "tool:redshift",
            "tool:postgresql",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nhóm thương mại cần giảm chi phí kho phân tích nhưng vẫn giữ khả năng đối soát. Hệ thống có `order_events` 1.200 GB trong 30 ngày, `supplier_orders` theo revision và `store_sales` đọc PostgreSQL 16. Một bảng chuẩn hóa quản lý tên cửa hàng hiện tại và giá thực tế ở dòng hàng. Không thể rewrite lịch sử ngay hoặc thay đổi nghiệp vụ. Dashboard chấp nhận độ mới 15 phút. Bạn sẽ chọn kiến trúc và giao thức vận hành nào?"
        ),
        "hints": [
            vi("Xác định phần chi phí cần giảm ở từng bước."),
            vi("Đừng trộn metadata revision với nội dung file hoặc kết quả tính."),
            vi("Xác định grain và nghĩa thời gian của mỗi thuộc tính."),
        ],
        "requirements": [
            [vi("Lịch sử"), vi("30 ngày, 1.200 GB; chưa rewrite trong tuần")],
            [vi("Đầu vào"), vi("Revision 7: 120 file bất biến")],
            [vi("Dashboard"), vi("Refresh 10 phút, tuổi nguồn tối đa 15 phút")],
            [vi("Khả dụng"), vi("SELECT không bị refresh khóa khỏi view")],
            [vi("Mô hình"), vi("Tên hiện tại, giá tại lúc bán")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Chọn layout"),
                "points": 20,
                "prompt": vi(
                    "`order_events` hiện có 30 ngày và trung bình 40 GB mỗi ngày. 85% lượt đọc lọc một ngày UTC theo `event_time`; số khách hàng khác nhau mỗi ngày khoảng 200.000. Writer nhỏ, không tạo hàng nghìn nhóm và tuần này chưa có ngân sách rewrite file lịch sử. Reader Iceberg tương thích lọc cột gốc. Mục tiêu trước mắt là tối ưu cho dữ liệu ghi mới. Bạn chọn cách tiến hóa layout nào?"
                ),
                "options": [
                    opt(
                        "Đổi spec theo ngày và giữ query cột gốc, lên lịch đo và rewrite lịch sử khi có ngân sách.",
                        "Đáp ứng layout mới mà vẫn đọc lịch sử.",
                    ),
                    opt(
                        "Đổi spec theo ngày rồi rewrite toàn bộ lịch sử trước khi công bố file mới để bảo đảm layout đồng nhất.",
                        "Vượt ngân sách tuần này.",
                    ),
                    opt(
                        "Đổi spec theo từng khách hàng và giữ query cột gốc, compact từng nhóm khi có thời gian.",
                        "Cardinality tạo quá nhiều nhóm.",
                    ),
                    opt(
                        "Đổi spec theo tháng rồi giữ query ngày, đo file ứng viên và rewrite dần lịch sử theo tháng.",
                        "Không tối ưu biên lọc chính theo ngày.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Chọn ứng viên"),
                "points": 20,
                "prompt": vi(
                    "Trong một partition thanh toán, F1 có amount từ 100 đến 2.000 cent, F2 từ 5.000 đến 9.000 cent, F3 chưa có bounds. Đối soát tìm đúng 6.000 cent, giá trị đều là số nguyên không NULL. Metadata thuộc revision đã công bố. Reader phải loại tối đa file có thể chứng minh không khớp và không được bỏ dòng vì thiếu thống kê. Bạn chọn kế hoạch đọc nào?"
                ),
                "options": [
                    opt(
                        "Đọc F2, bỏ F3 vì không có metrics và lọc giá trị cần tìm trên dữ liệu thật.",
                        "F3 có thể khớp.",
                    ),
                    opt(
                        "Đọc F2 và F3, loại F1 theo upper bound rồi lọc giá trị cần tìm trên dữ liệu thật.",
                        "Đúng tập ứng viên tối thiểu an toàn.",
                    ),
                    opt(
                        "Đọc cả F1, F2 và F3 rồi lọc giá trị cần tìm trên dữ liệu thật, không dùng bounds.",
                        "Không đạt yêu cầu loại tối đa file chắc chắn không khớp.",
                    ),
                    opt(
                        "Đọc F2 và F3, trả mọi dòng F2 vì 6.000 nằm trong khoảng và chỉ lọc F3.",
                        "Bounds không xác định membership từng dòng.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Giữ input và commit"),
                "points": 20,
                "prompt": vi(
                    "Bản `supplier_orders` revision 7 đã duyệt đủ 120 file, mỗi file có đường dẫn bất biến. Lần COPY đầu mất phản hồi; hai correction r8 đã tới cùng prefix. Đích có batch khác cùng ngày và không được xóa cả ngày. Nhóm có thể phối hợp ledger với ghi đích trong một transaction, cùng cơ chế loại chạy trùng. Bạn chọn giao thức retry nào để giữ đúng input và tác động?"
                ),
                "options": [
                    opt(
                        "Dùng manifest r7, append và ghi ledger ở transaction sau khi nhận phản hồi thành công từ COPY.",
                        "Khoảng trống sau commit vẫn có thể gây lặp.",
                    ),
                    opt(
                        "Dùng manifest r7, thay thế toàn ngày và cập nhật ledger trong cùng transaction trước khi trả thành công.",
                        "Xóa batch khác trong ngày.",
                    ),
                    opt(
                        "Dùng manifest r7, phối hợp attempt theo batch rồi ghi đích và ledger cùng transaction nếu chưa nạp.",
                        "Giữ cả input identity và tác động theo batch.",
                    ),
                    opt(
                        "Dùng manifest r8, phối hợp theo identity r7 và ghi đích cùng ledger trong một transaction duy nhất.",
                        "Input không còn đúng revision đã duyệt.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Chọn mô hình đọc"),
                "points": 20,
                "prompt": vi(
                    "`store_sales` đọc PostgreSQL 16 60 lần mỗi giờ; query tổng hợp mất 40 giây trong thử nghiệm. Dashboard chỉ cần grain ngày và cửa hàng, không cần dòng hàng; báo cáo sử dụng tên hiện tại và giá thực tế từng giao dịch. Nhóm có lịch refresh 10 phút, chỉ đủ storage cho aggregate. View đã populate và có thể tạo unique index đúng grain. Bạn chọn thiết kế phục vụ đọc nào?"
                ),
                "options": [
                    opt(
                        "Giữ mô hình chuẩn hóa, tạo view thường theo grain ngày và cửa hàng rồi query lại aggregate mỗi lượt.",
                        "Không loại phép tính lặp.",
                    ),
                    opt(
                        "Tạo bản chi tiết sao chép tên hiện tại và giá bán, refresh cùng revision rồi aggregate mỗi lượt đọc.",
                        "Vượt storage và vẫn tính aggregate lặp.",
                    ),
                    opt(
                        "Tạo materialized view theo grain ngày, cửa hàng, nhưng tính doanh thu từ giá hiện tại trong danh mục.",
                        "Sai nghĩa giá giao dịch.",
                    ),
                    opt(
                        "Giữ nguồn chuẩn hóa, materialize aggregate đúng grain từ giá giao dịch và refresh theo revision mỗi 10 phút.",
                        "Đúng grain, semantics và storage.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Đảm bảo khả dụng và độ mới"),
                "points": 20,
                "prompt": vi(
                    "Materialized view `store_sales` đã có unique index theo `(sale_date, store_id)` bao phủ mọi dòng. Lần refresh từ nguồn đến 08:00 thành công; lần 08:10 lỗi và hiện tại 08:16. Reader phải tiếp tục SELECT, không được báo sai tuổi nguồn. Nghiệp vụ cho phép giữ bản cũ với cảnh báo khi quá 15 phút. Nhóm có quyền owner và chưa đổi cơ chế refresh. Bạn chọn cách vận hành nào?"
                ),
                "options": [
                    opt(
                        "Giữ cutoff 08:00, báo stale và dùng concurrent refresh khi retry; chỉ cập nhật cutoff lúc công bố thành công.",
                        "Đáp ứng đọc đồng thời và freshness.",
                    ),
                    opt(
                        "Giữ cutoff 08:00, báo stale và dùng refresh mặc định để giảm tài nguyên khi retry.",
                        "Refresh mặc định có thể khóa SELECT.",
                    ),
                    opt(
                        "Dùng concurrent refresh và cập nhật cutoff 08:10 khi task đã bắt đầu, giữ kết quả cũ để phục vụ.",
                        "Cutoff không còn phản ánh nguồn kết quả.",
                    ),
                    opt(
                        "Giữ cutoff 08:00, dùng concurrent refresh nhưng chỉ báo stale sau khi lần 08:20 cũng thất bại.",
                        "Vi phạm giới hạn 15 phút ở 08:16.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Thiết kế cần tách năm quyết định thay vì tìm một công cụ giải quyết tất cả. Layout ngày giảm ứng viên vật lý mà không đòi rewrite ngay; bounds loại file chắc chắn không khớp. Manifest ổn định tập input, còn ledger và transaction bảo vệ tác động ghi. Nguồn chuẩn hóa giữ nghĩa dữ kiện, aggregate đã tính giảm công việc đọc. Refresh đồng thời bảo vệ khả dụng của SELECT nhưng cutoff phải phản ánh đúng revision đã công bố."
        ),
        "tradeoff": vi(
            "Thiết kế tiết kiệm công đọc bằng cách tăng công việc quản lý metadata, refresh và publication."
        ),
        "changes_when": vi(
            "Nếu dashboard cần chi tiết từng dòng hoặc dữ liệu tức thời, cần đánh giá lại bảng phục vụ và refresh."
        ),
        "follow_up": vi(
            "Bạn sẽ đo byte đọc, độ mới và kiểm tra retry sau mất phản hồi bằng fault injection như thế nào?"
        ),
    },
]
