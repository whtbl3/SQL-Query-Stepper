"""System Design content (spec 067): pattern groups, patterns and scenario questions.

Vietnamese first (owner, 2026-12-02), with English where available. Every scenario is written in
Chalkline's own words with its own names and data: pattern names are general ideas, no
text is taken from a book or a site.

Levels (owner review, 2026-12-03):
    Junior  recognise the problem and the solution
    Middle  implement it and handle failure scenarios
    Senior  design under constraints, weigh trade-offs, defend the decision

Readings stay short: the questions, follow-ups and rubrics carry the value.

Kinds:
    single    one right option
    multi     several right options; partial credit
    ordering  steps; `must` lists the (before, after) pairs that must hold, others may swap
    matching  left items each paired with one right item
    case      a Senior design case: requirements, then decision steps (single or multi), each
              scored against a rubric criterion; the points add up to 100 and stay hidden
              until the case is submitted

Every question needs: level, skill, minutes, tags, prompt, a `why` for every option (or pair,
or step), explain and tradeoff. Optional: changes_when, follow_up, spoken, pitfalls.
scripts/build_system.py refuses an item that misses a required field.
"""

J, M, S = "Junior", "Middle", "Senior"


def vi(text: str) -> dict:
    return {"vi": text.strip()}


def bilingual(vietnamese: str, english: str) -> dict:
    return {"vi": vietnamese.strip(), "en": english.strip()}


def opt(text: str, why: str) -> dict:
    return {"text": vi(text), "why": vi(why)}


G = "pattern:idempotency"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Idempotency"),
        "summary": bilingual(
            "Giữ kết quả đúng khi cùng một tác vụ được chạy nhiều lần.",
            "Keep results correct when the same job runs more than once.",
        ),
        "reading": bilingual(
            """
## Chạy lại an toàn

Tác vụ đã ghi doanh thu ngày 15/11 nhưng Airflow chưa nhận được báo cáo thành công. Airflow
chạy lại tác vụ. Nếu lần chạy này ghi thêm một dòng vào bảng, báo cáo sẽ tính doanh thu ngày
đó hai lần.

Một phép ghi có **tính lũy đẳng (idempotency)** nếu sau mỗi lần ghi với cùng đầu vào và cùng
phạm vi ghi, dữ liệu ở đích vẫn ở trạng thái như sau lần ghi đầu tiên. Nếu nguồn được bổ sung đơn hàng, lần chạy lại có thể cập nhật
doanh thu để phản ánh dữ liệu mới.

## Chọn cách ghi theo dữ liệu đầu vào

Nếu nguồn còn đủ đơn hàng ngày 15/11, **Data Overwrite** tính lại doanh thu rồi thay cả phân
vùng của ngày đó. Mỗi lần chạy phải tính lại cả ngày, kể cả khi chỉ một đơn hàng thay đổi.

Nếu nguồn chỉ gửi các bản ghi đã thay đổi và có khóa ổn định, **Merger** cập nhật theo khóa.
Chẳng hạn, có thể áp dụng thay đổi vào bảng đơn hàng theo `order_id` trước khi tính doanh thu.
Nếu các thay đổi có thể đến sai thứ tự, **Stateful Merger** có thể giữ phiên bản đã áp dụng
để một bản cập nhật cũ đến muộn không ghi đè bản mới.

## Khi cần tránh lặp hiệu ứng phụ

Nếu tác vụ gửi thông báo sau khi ghi, thay phân vùng chỉ xử lý việc ghi bảng. **Keyed
Idempotency** dùng một khóa ổn định để nhận ra yêu cầu gửi đã được xử lý. Việc gửi qua dịch vụ
bên ngoài còn cần cơ chế chống gửi trùng ở dịch vụ nhận.

Người đọc cũng cần thấy dữ liệu đầy đủ trong lúc tác vụ cập nhật. Tính nguyên tử giúp công bố
một bản hoàn chỉnh trong một lần, chẳng hạn bằng giao dịch hoặc bằng cách chuyển con trỏ sang
bản mới đã ghi xong. Hai lần ghi nối tiếp, dù mỗi lần đều nguyên tử, vẫn có thể tạo hai dòng
doanh thu cho cùng ngày.
""",
            """
## Safe retries

The job has written revenue for 15 November, but Airflow hasn't received a success report.
Airflow retries the job. If the retry appends another row, the report will count that day's
revenue twice.

A write is **idempotent** when repeating it with the same input and scope leaves the target
in the same state as the first run. If more orders appear at the source, a rerun can update
the revenue to reflect the new data.

## Choose the write based on the input

If the source still has all orders for 15 November, **Data Overwrite** recomputes revenue
and replaces the whole partition for that day. Every run recomputes the whole day, even if
only one order changes.

If the source sends only changed records and provides stable keys, **Merger** applies
changes by key. For example, merge changes into the orders table by `order_id` before
calculating revenue. If changes can arrive out of order, **Stateful Merger** can track the
version already applied so an older update arriving late can't replace a newer one.

## Avoid repeating side effects

If the job sends a notification after writing, replacing the partition addresses the table
write. **Keyed Idempotency** uses a stable key to recognize a send request it has already
handled. Sending through an external service also calls for deduplication at the receiver.

Readers also need to see a complete version while the job updates the table. Atomicity can
publish a complete version in one step, for example with a transaction or by moving a
pointer to a fully written version. Two appends can still create two revenue rows for the
same day even if each write is atomic.
""",
        ),
        "subgroups": [
            {"label": bilingual("Ghi đè", "Overwriting"), "items": ["fast-metadata-cleaner", "data-overwrite"]},
            {"label": bilingual("Cập nhật theo khóa", "Updates by key"), "items": ["merger", "stateful-merger"]},
            {
                "label": bilingual("Khóa chống trùng và giao dịch", "Deduplication keys and transactions"),
                "items": ["keyed-idempotency", "transactional-writer"],
            },
            {"label": bilingual("Dữ liệu bất biến", "Immutable datasets"), "items": ["proxy"]},
        ],
    },
    {
        "id": P("fast-metadata-cleaner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fast Metadata Cleaner"),
        "summary": bilingual(
            "Bỏ dữ liệu cũ của cả một phạm vi bằng thao tác trên siêu dữ liệu.",
            "Remove old data for an entire scope with a metadata operation.",
        ),
        "reading": vi(
            """
## Bài toán

Mỗi đêm, một job Spark tính lại toàn bộ ngày hôm trước của bảng `click_events`, partition theo
`event_date`, khoảng 1,2 tỷ dòng nằm trong 9.000 file Parquet mỗi ngày. Để lần chạy lại cho ra đúng một
bản dữ liệu của ngày `2026-11-15`, dữ liệu cũ của ngày đó phải biến mất trước khi dữ liệu mới thay
vào. Câu hỏi là xóa nó bằng cách nào.

## Vì sao xóa theo dòng tốn kém

Với bảng lưu dưới dạng file như Parquet, file không được sửa tại chỗ. Một lệnh `DELETE` theo điều
kiện dòng buộc engine đọc từng file có thể chứa dòng bị xóa, rồi viết lại file đó (copy-on-write)
hoặc ghi thêm delete file đánh dấu các dòng đã xóa (merge-on-read). Khi điều kiện xóa trùng khít
với cả một partition, toàn bộ việc đọc và viết lại này là thừa: mọi dòng trong các file đó đều bị
bỏ.

## Xóa bằng metadata

Fast Metadata Cleaner tận dụng điều đó. Thay vì xử lý dòng, nó thay đổi metadata để bảng không còn
tham chiếu tới các file của phạm vi cần bỏ. Chi phí khi đó phụ thuộc vào số partition và số file,
không phụ thuộc vào số dòng. Cách thực hiện khác nhau theo hệ thống, và mỗi cách đi kèm một đảm bảo
khác nhau:

::fig fmc-mechanism

| Hệ thống | Thao tác | Điều thực sự xảy ra |
|---|---|---|
| Iceberg | `DELETE FROM click_events WHERE event_date = DATE '2026-11-15'` | Khi điều kiện phủ trọn partition, Iceberg tạo snapshot mới không còn tham chiếu các data file đó, không viết lại file nào. File vật lý chỉ bị xóa khi snapshot cũ hết hạn. |
| Hive, bảng managed | `ALTER TABLE ... DROP PARTITION (event_date='2026-11-15')` | Xóa partition khỏi metastore và xóa thư mục của nó (vào Trash nếu không có `PURGE`). Trên S3, xóa thư mục là xóa từng object, nên chi phí tăng theo số file. |
| Hive, bảng external | Cùng lệnh | Chỉ xóa metadata. File vẫn nằm trong thư mục: nếu lần chạy sau ghi vào cùng thư mục rồi thêm lại partition, file cũ được đọc lẫn với file mới. |
| PostgreSQL | `TRUNCATE` partition con | Bỏ toàn bộ dữ liệu của partition mà không quét dòng, và có thể nằm trong cùng transaction với lệnh ghi. |

## Khoảng trống giữa xóa và ghi

Dù thực hiện bằng cách nào, pattern này chỉ lo phần xóa. Lần chạy lại vẫn còn bước thứ hai là ghi
dữ liệu mới, và rủi ro chính nằm ở khoảng giữa hai bước. Nếu lệnh xóa đã commit còn lệnh ghi chưa,
người đọc thấy một partition trống. Ví dụ với bảng Hive:

| Thời điểm | Thao tác | Người đọc thấy ngày 15/11 |
|---|---|---|
| 02:00 | `DROP PARTITION` commit | Không còn partition |
| 02:01 | Spark bắt đầu ghi lại | 0 dòng |
| 02:17 | Executor bị thu hồi nhiều lần, task hết số lần thử lại, job fail | 0 dòng |
| 09:00 | Dashboard được mở | Số click ngày 15/11 bằng 0 |

## Đưa xóa và ghi vào một commit

Nguyên nhân không nằm ở tốc độ xóa mà ở **ranh giới commit**: xóa và ghi là hai lần commit tách
rời. Cách khắc phục là đưa cả hai vào cùng một ranh giới. Trên Iceberg hoặc Delta, `INSERT
OVERWRITE` hay `overwritePartitions()` thay partition trong một snapshot commit. Trong PostgreSQL,
`TRUNCATE` và `INSERT` đặt trong cùng một transaction. Với bảng Hive, có thể ghi ra một thư mục mới,
kiểm tra, rồi đổi location của partition sang thư mục đó bằng một lần cập nhật metastore. Ba cách
này không cho cùng một đảm bảo: snapshot của table format cho phép truy vấn đang chạy tiếp tục đọc
bản cũ, còn đổi location trên Hive buộc bạn tự quyết định khi nào xóa thư mục cũ mà không làm hỏng
truy vấn đang đọc dở.

## Khi nào không nên dùng

Pattern này chỉ đúng khi phạm vi chạy lại trùng với một đơn vị metadata. Nếu lần chạy chỉ tính lại
một phần của ngày, chẳng hạn vài event đến trễ, xóa cả partition sẽ bỏ luôn phần không được tính
lại. Partition chia quá mịn (theo giờ, theo khách hàng) làm số partition và số file tăng lên, và
chi phí metadata bắt đầu đáng kể. Cuối cùng, xóa bằng metadata thường chưa giải phóng dung lượng
ngay: file cũ còn đó cho tới khi snapshot hết hạn hoặc Trash được dọn.
"""
        ),
        "sources": [
            {
                "title": "Apache Iceberg: Spark writes, DELETE FROM",
                "url": "https://iceberg.apache.org/docs/nightly/spark-writes/",
                "note": "Điều kiện phủ trọn partition dẫn tới metadata-only delete.",
            },
            {
                "title": "Apache Hive: LanguageManual DDL, Drop Partitions",
                "url": "https://hive.apache.org/docs/latest/language/languagemanual-ddl/",
                "note": "DROP PARTITION, Trash và PURGE. Hành vi với bảng external cần kiểm tra theo phiên bản.",
            },
            {
                "title": "HIVE-9086: skip trash khi drop partition (PURGE)",
                "url": "https://issues.apache.org/jira/browse/HIVE-9086",
                "note": "PURGE ở mức partition.",
            },
            {
                "title": "PostgreSQL: TRUNCATE",
                "url": "https://www.postgresql.org/docs/current/sql-truncate.html",
                "note": "TRUNCATE an toàn về transaction: rollback được nếu transaction không commit.",
            },
            {
                "title": "SPARK-24194: overwrite xóa dữ liệu partition trước khi job commit",
                "url": "https://issues.apache.org/jira/browse/SPARK-24194",
                "note": "Overwrite trên bảng Hadoop-FS không nguyên tử với người đọc.",
            },
        ],
    },
    {
        "id": P("data-overwrite"),
        "kind": "pattern",
        "group": G,
        "title": vi("Data Overwrite"),
        "summary": bilingual(
            "Tính lại toàn bộ phạm vi cần ghi rồi thay dữ liệu cũ trong phạm vi đó.",
            "Recompute the entire write scope and replace the existing data in it.",
        ),
        "reading": vi(
            """
## Bài toán

Job Spark mỗi đêm tính đơn hàng của ngày hôm trước và ghi vào bảng Iceberg `orders`, partition
theo `order_date`. Bản đầu tiên dùng `INSERT INTO`. Một đêm, job đã commit xong thì task bị kill vì
quá thời gian, Airflow retry, và doanh thu ngày 15/11 gấp đôi. Scheduler không biết lần đầu đã
commit; append thì mỗi lần chạy lại cộng thêm một bản.

## Thay trọn phạm vi

Data Overwrite đổi câu hỏi "đã ghi chưa?" thành "phạm vi này nên chứa gì?". Lần chạy cho ngày 15/11
sở hữu partition `order_date = 2026-11-15`: nó tính lại toàn bộ ngày đó từ nguồn rồi thay cả
partition. Chạy một lần hay năm lần, partition đều chứa đúng một bản kết quả, vì kết quả chỉ phụ
thuộc dữ liệu nguồn của ngày đó chứ không phụ thuộc số lần chạy.

## Điều kiện: tái tạo trọn vẹn

Điều kiện của pattern nằm ở chữ **trọn vẹn**. Ghi đè thay *mọi thứ* trong phạm vi, nên nếu lần chạy
chỉ có một phần dữ liệu của phạm vi, phần còn lại bị xóa. Lỗi hay gặp nhất là phạm vi đọc lệch với
phạm vi ghi: job đọc event *nhận được* trong giờ qua nhưng ghi đè theo *ngày xảy ra*. Vài event đến
trễ của ngày 14/11 đủ để thay cả ngày 14/11 bằng đúng mấy dòng đó.

## Phạm vi bị thay theo cách ghi

Phạm vi bị thay còn phụ thuộc cách gọi lệnh ghi. Với Spark, `spark.sql.sources.partitionOverwriteMode`
mặc định là `static`: `INSERT OVERWRITE` không có mệnh đề `PARTITION` thay **mọi** partition của
bảng. Ở chế độ `dynamic`, hoặc với `writeTo(...).overwritePartitions()`, chỉ những partition có
dòng trong kết quả mới bị thay.

::fig do-scope

| Cách ghi | Phạm vi bị thay | Người đọc thấy gì trong lúc ghi |
|---|---|---|
| `INSERT INTO` | Không thay gì, chỉ thêm | Dữ liệu cũ, rồi cũ cộng mới |
| `INSERT OVERWRITE` không `PARTITION`, chế độ `static` | Cả bảng | Iceberg: bản cũ hoặc bản mới |
| `overwritePartitions()` trên Iceberg/Delta | Các partition có trong kết quả | Bản cũ hoặc bản mới, một commit |
| Ghi đè thư mục Parquet/Hive | Các partition có trong kết quả | Có thể thấy partition trống hoặc lẫn |

## Ghi đè và commit

Ghi đè làm cho lần chạy lại an toàn, còn việc người đọc có thấy trạng thái dở dang hay không là
chuyện của commit. Trên Iceberg hay Delta, một lần ghi đè là một snapshot commit. Trên bảng Hive
thông thường thì không, và cần thêm cách ghi ra chỗ khác rồi đổi chỗ (xem Fast Metadata Cleaner và
Proxy).

## Trade-off

Cái giá là tính lại cả phạm vi dù chỉ vài dòng thay đổi. Khi phần thay đổi nhỏ so với phạm vi, hoặc
không gói được trong một partition, Merger thường rẻ hơn. Iceberg cũng khuyên dùng `MERGE INTO`
thay `INSERT OVERWRITE` khi chỉ một phần file bị ảnh hưởng, vì phạm vi bị thay của ghi đè đổi theo
cách partition của bảng.
"""
        ),
        "sources": [
            {
                "title": "Apache Iceberg: Spark writes, INSERT OVERWRITE và overwritePartitions",
                "url": "https://iceberg.apache.org/docs/nightly/spark-writes/",
                "note": "Chế độ static thay mọi partition khi không có PARTITION; dynamic chỉ thay partition có dòng.",
            },
            {
                "title": "Apache Iceberg 1.8.0: Spark writes (khuyến nghị MERGE INTO)",
                "url": "https://iceberg.apache.org/docs/1.8.0/spark-writes",
                "note": "MERGE INTO được ưu tiên hơn INSERT OVERWRITE.",
            },
            {
                "title": "SPARK-24194: overwrite xóa dữ liệu partition trước khi job commit",
                "url": "https://issues.apache.org/jira/browse/SPARK-24194",
                "note": "Ghi đè trên bảng dạng Hadoop-FS không nguyên tử với người đọc.",
            },
            {
                "title": "Apache Iceberg: Spark procedures (cherrypick_snapshot, fast_forward)",
                "url": "https://github.com/apache/iceberg/blob/main/docs/docs/spark-procedures.md",
                "note": "Chỉ snapshot append và ghi đè động mới cherry-pick được.",
            },
            {
                "title": "Apache Iceberg: Branching and tagging (Write-Audit-Publish)",
                "url": "https://iceberg.apache.org/docs/1.6.1/branching/",
                "note": "Ghi vào branch rồi fast_forward main.",
            },
        ],
    },
    {
        "id": P("merger"),
        "kind": "pattern",
        "group": G,
        "title": vi("Merger"),
        "summary": bilingual(
            "Cập nhật các bản ghi theo khóa và chèn bản ghi có khóa mới.",
            "Update records by key and insert records with new keys.",
        ),
        "reading": vi(
            """
## Bài toán

Bảng `customers` có 50 triệu dòng và không partition theo thời gian. Mỗi ngày khoảng 20 nghìn
khách đổi email, số điện thoại hay địa chỉ, và các thay đổi rơi vào khách bất kỳ. Ghi đè cả bảng
vẫn đúng nếu dựng lại đủ 50 triệu dòng từ nguồn, nhưng đó là đọc và ghi 2.500 lần lượng dữ liệu
thực sự thay đổi. Merger chỉ chạm vào các dòng đổi: `MERGE INTO customers USING changes ON customer_id`,
khớp thì cập nhật, chưa có thì thêm.

::fig merger-merge

## MERGE không tự idempotent

Một lần MERGE có thể chạy lại an toàn, nhưng đó không phải tính chất của câu lệnh. Nó phụ thuộc
vào ba điều.

Thứ nhất là **biểu thức cập nhật**. `SET email = src.email` gán một giá trị tuyệt đối: chạy lại
gán lại đúng giá trị đó. `SET balance = wallets.balance + src.amount` phụ thuộc giá trị cũ: chạy lại là
cộng hai lần. Câu lệnh vẫn là MERGE, nhưng lần ghi không còn idempotent.

Thứ hai là **khóa trong nguồn phải duy nhất**. Nếu lô thay đổi có hai dòng cho `customer_id = 88`, engine
không biết dòng nào thắng. Iceberg trên Spark và Delta báo lỗi khi một dòng đích khớp nhiều dòng
nguồn. Snowflake coi đó là kết quả không xác định và khuyên `GROUP BY` nguồn trước. Cách sửa
chung là giữ một dòng mỗi khóa trong lô, theo phiên bản ở nguồn.

Thứ ba là **thứ tự**. Nếu một thay đổi cũ đến sau thay đổi mới, MERGE đơn giản sẽ ghi đè bản mới
bằng bản cũ. Khi thứ tự đến không được đảm bảo, cần so phiên bản (xem Stateful Merger).

## Delete

Delete cần được nghĩ riêng. Khi nguồn chỉ chứa phần thay đổi, MERGE không biết một khóa đã bị xóa,
nên nguồn phải mang cờ xóa (`WHEN MATCHED AND src.is_deleted THEN DELETE`). Khi nguồn là bản đầy đủ,
một số engine có `WHEN NOT MATCHED BY SOURCE THEN DELETE` (Delta từ bản 2.3 với API, 2.4 với SQL),
nhưng mệnh đề này chạm vào mọi dòng đích không có trong nguồn, nên một lô nguồn bị thiếu sẽ xóa
nhầm hàng loạt.

## Trade-off

Cái giá của Merger nằm ở vận hành: mỗi lần MERGE viết lại file hoặc ghi delete file, bảng sinh nhiều
file nhỏ và cần compaction định kỳ. MERGE còn dễ xung đột với writer khác vì nó vừa đọc vừa ghi.
"""
        ),
        "sources": [
            {
                "title": "Delta Lake: Table deletes, updates, and merges",
                "url": "https://docs.delta.io/3.1.0/delta-update.html",
                "note": "WHEN NOT MATCHED BY SOURCE: API từ Delta 2.3, SQL từ 2.4.",
            },
            {
                "title": "Databricks: MERGE INTO (nhiều dòng nguồn khớp một dòng đích)",
                "url": "https://learn.microsoft.com/en-gb/azure/databricks/sql/language-manual/delta-merge-into",
                "note": "Lỗi khi nhiều dòng nguồn cùng cập nhật một dòng đích; cảnh báo về NOT MATCHED BY SOURCE.",
            },
            {
                "title": "Snowflake: MERGE",
                "url": "https://docs.snowflake.com/en/sql-reference/sql/merge",
                "note": "Một dòng đích khớp nhiều dòng nguồn cho kết quả không xác định; dùng GROUP BY ở nguồn.",
            },
            {
                "title": "Apache Iceberg PR #7646: kiểm tra một dòng đích khớp nhiều dòng nguồn",
                "url": "https://mail-archive.com/issues@iceberg.apache.org/msg96372.html",
                "note": "Thông báo lỗi của Iceberg trên Spark (nguồn thứ cấp: lưu trữ thảo luận PR).",
            },
        ],
    },
    {
        "id": P("stateful-merger"),
        "kind": "pattern",
        "group": G,
        "title": vi("Stateful Merger"),
        "summary": bilingual(
            "Theo dõi phiên bản đã áp dụng để bản cập nhật cũ đến muộn không ghi đè bản mới.",
            "Track which version was applied so a late update cannot overwrite a newer one.",
        ),
        "reading": vi(
            """
## Bài toán

Bảng `orders_current` giữ trạng thái mới nhất của mỗi đơn, nhận thay đổi CDC từ PostgreSQL qua
Kafka. Đơn 1042 chuyển `shipping` rồi `delivered`. Nếu thay đổi `shipping` đến muộn hơn, một MERGE
gán thẳng `SET status = src.status` sẽ đưa đơn quay về `shipping`. Kết quả của Merger
phụ thuộc trạng thái đang có của bảng đích và thứ tự lô đến. Stateful Merger thêm vào đúng phần trạng
thái còn thiếu để kết quả không còn phụ thuộc thứ tự.

::fig smerge-order

## Vì sao thứ tự bị đảo

Thay đổi đến sai thứ tự không hiếm. Producer Kafka không bật idempotence mà cho phép nhiều request
đang bay (`max.in.flight.requests.per.connection` lớn hơn 1) có thể ghi một lô retry sau lô kế tiếp.
Một job backfill phát lại thay đổi cũ cũng tạo ra cùng hiện tượng.

## So phiên bản theo từng dòng

Cách thứ nhất là **so phiên bản theo từng dòng**. Mỗi dòng đích lưu phiên bản của thay đổi cuối cùng
đã áp, và MERGE chỉ cập nhật khi phiên bản nguồn lớn hơn:
`WHEN MATCHED AND src.lsn > tgt.lsn THEN UPDATE`. Phiên bản phải do nguồn sinh ra một lần cho mỗi
thay đổi, ví dụ vị trí trong WAL mà connector CDC ghi kèm event. Với cùng một dòng của PostgreSQL,
thay đổi sau luôn có vị trí WAL lớn hơn, vì transaction sau phải chờ khóa dòng của transaction
trước được giải phóng. `updated_at` do ứng dụng ghi thì không có đảm bảo này khi nhiều máy chủ có
đồng hồ lệch nhau.

## Tombstone

Delete là chỗ dễ sai nhất. Nếu xóa hẳn dòng của đơn 1042, một update cũ đến sau không còn gì để so
và được chèn lại như đơn mới. Vì vậy delete được giữ thành **tombstone** (`is_deleted = true` kèm phiên
bản) cho tới khi không còn thay đổi cũ nào của khóa đó có thể đến nữa. Khoảng giữ phải dài hơn cả
độ trễ tối đa lẫn khoảng thời gian một đợt backfill có thể phát lại.

## Nhớ trạng thái theo từng lần chạy

Cách thứ hai là **nhớ trạng thái theo từng lần chạy**: một bảng ghi lại phiên bản (snapshot) của
bảng đích sau mỗi lần chạy. Khi cần chạy lại lần chạy của ngày 15/11, job khôi phục bảng đích về
phiên bản trước lần chạy đó rồi merge lại, thay vì merge chồng lên trạng thái mới hơn. Cách này phù
hợp với batch có thứ tự lần chạy rõ ràng, nhưng mọi lần chạy sau đó cũng phải chạy lại theo thứ tự.

## Trade-off

Cả hai cách đều thêm trạng thái phải quản lý: một cột phiên bản và tombstone cần dọn, hoặc một bảng
lịch sử phiên bản phải giữ lâu hơn khoảng thời gian có thể cần chạy lại.
"""
        ),
        "sources": [
            {
                "title": "Apache Kafka: Producer configs (max.in.flight.requests.per.connection, enable.idempotence)",
                "url": "https://kafka.apache.org/36/configuration/producer-configs",
                "note": "Retry khi tắt idempotence và nhiều request đang bay có thể đảo thứ tự.",
            },
            {
                "title": "KAFKA-10595: tài liệu về đảo thứ tự khi bật idempotence",
                "url": "https://issues-test.apache.org/jira/browse/KAFKA-10595",
                "note": "Idempotence giữ thứ tự với tối đa 5 request đang bay.",
            },
            {
                "title": "Red Hat build of Debezium 2.3: PostgreSQL connector",
                "url": "https://docs.redhat.com/en/documentation/red_hat_build_of_debezium/2.3.4/html/debezium_user_guide/debezium-connector-for-postgresql",
                "note": "Connector ghi vị trí WAL (LSN) cho mỗi event.",
            },
            {
                "title": "PostgreSQL: Explicit locking (row-level locks)",
                "url": "https://www.postgresql.org/docs/current/explicit-locking.html",
                "note": "UPDATE trên cùng dòng phải chờ transaction đang giữ khóa dòng kết thúc.",
            },
        ],
    },
    {
        "id": P("keyed-idempotency"),
        "kind": "pattern",
        "group": G,
        "title": vi("Keyed Idempotency"),
        "summary": bilingual(
            "Dùng khóa ổn định để nhận ra và bỏ qua sự kiện đã xử lý.",
            "Use a stable key to recognize and skip an event that was already processed.",
        ),
        "reading": vi(
            """
## Bài toán

Dịch vụ thanh toán phát event `charge_requested` lên Kafka. Một consumer đọc event, gọi API thanh toán để
trừ tiền, rồi commit offset. Kafka giao event ít nhất một lần: consumer chết trước khi commit offset
thì sau khi khởi động lại nó đọc lại chính event đó. Với một bảng, ta ghi đè được; với một lần trừ
tiền đã thực hiện hay một email đã gửi thì không. Cách duy nhất là nhận ra việc đã làm.

## Khóa định danh sự kiện

Keyed Idempotency gắn cho mỗi sự kiện một khóa, và nơi thực hiện tác động nhớ những khóa đã xử lý.
Khóa phải định danh **sự kiện**, không phải lần giao: nó được sinh một lần tại nơi tạo sự kiện
(`event_id` của dịch vụ thanh toán) và giữ nguyên qua mọi lần gửi lại. Offset Kafka không dùng được:
khi dịch vụ phía trước gửi lại event sau một timeout ở tầng ứng dụng, cùng sự kiện nằm ở hai offset
khác nhau. Hash của payload cũng không dùng được: payload có thể mang thời điểm gửi, và hai sự kiện
hợp lệ có thể giống hệt nhau.

## Khoảng hở giữa khóa và tác động

Có khóa rồi vẫn còn câu hỏi khó hơn: ghi nhận khóa và thực hiện tác động có cùng thành công hay cùng
thất bại không? Nếu consumer gọi API trước rồi mới ghi `event_id` vào bảng `processed_events`, chết ở giữa
nghĩa là tiền đã trừ mà khóa chưa được ghi: lần sau trừ thêm lần nữa. Đảo thứ tự lại thì chết ở
giữa nghĩa là khóa đã ghi mà tiền chưa trừ: giao dịch bị mất. Không thứ tự nào đúng khi hai việc
nằm ở hai hệ thống.

## Cùng một ranh giới nguyên tử

Lời giải là đặt khóa và tác động vào **cùng một ranh giới nguyên tử**. Nếu tác động là ghi vào
database của chính bạn, ghi khóa và ghi dữ liệu trong cùng một transaction. Nếu tác động nằm ở hệ
thống khác, chuyển khóa sang hệ thống đó. Ví dụ Stripe nhận header `Idempotency-Key`, lưu kết quả
của lần gọi đầu, và trả lại đúng kết quả đó cho lần gọi lặp.

::fig keyed-boundary

## Giữ khóa bao lâu

Khóa chỉ có tác dụng trong thời gian nó còn được giữ. Stripe giữ khóa ít nhất 24 giờ rồi có thể
xóa; một lần gửi lại sau đó được coi là yêu cầu mới. Kho khóa của bạn cũng vậy: phải giữ lâu hơn
khoảng thời gian một sự kiện có thể bị giao lại, kể cả khi có replay hay backfill.
"""
        ),
        "sources": [
            {
                "title": "Stripe API: Idempotent requests",
                "url": "https://docs.stripe.com/api/idempotent_requests",
                "note": "Header Idempotency-Key; khóa giữ ít nhất 24 giờ; lần lặp trả lại kết quả đã lưu.",
            },
            {
                "title": "Stripe: Advanced error handling",
                "url": "https://docs.stripe.com/error-low-level",
                "note": "Retry trong vòng 24 giờ với cùng khóa và tham số.",
            },
        ],
    },
    {
        "id": P("transactional-writer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Transactional Writer"),
        "summary": bilingual(
            "Gộp các bước ghi vào một giao dịch để kết quả xuất hiện cùng lúc.",
            "Group writes in one transaction so their results become visible together.",
        ),
        "reading": vi(
            """
## Bài toán

Một job Spark ghi kết quả của một lần chạy vào bảng `transactions` bằng 200 task, mỗi task một file.
Trên một thư mục Parquet thông thường, file hiện ra lần lượt khi từng task xong: một truy vấn chạy
lúc đó có thể thấy 120 file, và nếu job chết thì 120 file ấy nằm lại. Người đọc thấy một kết quả
không bao giờ tồn tại.

## Một commit cho cả lần ghi

Transactional Writer gom toàn bộ một lần ghi vào **một commit**. Với database đó là transaction.
Với Iceberg hay Delta, các task ghi file ra nhưng chưa ai thấy chúng; chỉ khi driver commit một
snapshot mới (Iceberg) hay một mục mới trong transaction log (Delta) thì cả 200 file mới cùng hiện
ra. Job chết trước commit thì không có gì hiện ra cả, chỉ còn các file mồ côi chờ được dọn.

::fig tx-commit

## Nguyên tử không phải idempotent

Pattern này giải bài toán **đọc dở dang**, không giải bài toán **ghi lặp**. Giả sử commit đã thành
công nhưng task Airflow bị timeout trước khi nhận phản hồi và được retry. Lần retry là một commit
nguyên tử thứ hai, hợp lệ không kém lần đầu, và với append thì dữ liệu được thêm hai lần. Nguyên
tử nói rằng mỗi lần ghi hiện ra trọn vẹn; nó không nói gì về việc lần ghi đó đã xảy ra chưa.

## Định danh cho lần ghi

Vì vậy Transactional Writer thường đi cùng một trong các cách làm lần ghi trở nên idempotent: ghi đè
đúng phạm vi, merge có điều kiện, hoặc gắn định danh cho chính lần ghi. Delta hỗ trợ cách cuối bằng
hai tùy chọn `txnAppId` và `txnVersion`: một lần ghi có cùng `txnAppId` và `txnVersion` đã thấy sẽ
bị bỏ qua. `txnVersion` phải tăng dần và ổn định giữa các lần retry, ví dụ suy ra từ ngày chạy hay
batch id của stream, chứ không phải một số ngẫu nhiên sinh lại mỗi lần. Tài liệu Delta cũng lưu ý:
nếu xóa checkpoint của stream rồi chạy lại từ đầu với cùng `txnAppId`, các lần ghi mới sẽ bị bỏ
qua, nên phải đổi `txnAppId`.

## Trade-off

Cái giá của commit là xung đột khi có nhiều writer. Iceberg và Delta dùng kiểm soát đồng thời lạc
quan: commit được kiểm tra với trạng thái mới nhất của bảng; nếu các giả định của lần ghi vẫn
đúng thì commit được áp lại, nếu không thì lần ghi thất bại và phải chạy lại.
"""
        ),
        "sources": [
            {
                "title": "Delta Lake 2.0.2: Idempotent table writes in foreachBatch (txnAppId, txnVersion)",
                "url": "https://docs.delta.io/2.0.2/delta-streaming.html",
                "note": "Bỏ qua lần ghi trùng appId và version; lưu ý khi đổi checkpoint.",
            },
            {
                "title": "Apache Iceberg: Reliability",
                "url": "https://iceberg.apache.org/docs/1.7.2/reliability",
                "note": "Commit lạc quan: kiểm tra giả định với trạng thái hiện tại rồi áp lại.",
            },
        ],
    },
    {
        "id": P("proxy"),
        "kind": "pattern",
        "group": G,
        "title": vi("Proxy"),
        "summary": bilingual(
            "Ghi một bản dữ liệu mới rồi chuyển con trỏ sang bản đó khi đã hoàn tất.",
            "Write a new version of the data, then point readers to it once it is complete.",
        ),
        "reading": vi(
            """
## Bài toán

Bảng `leaderboard` được dựng lại từ đầu mỗi đêm, mất 40 phút: xóa sạch rồi ghi lại. Trong 40
phút đó dashboard đọc phải một bảng trống hoặc đầy một nửa. Nếu job chết giữa chừng, bảng ở nguyên
trạng thái dở dang cho tới lần chạy sau.

## Dựng và công bố tách rời

Proxy tách hai việc đang bị trộn lẫn: dựng dữ liệu và công bố dữ liệu. Mỗi lần chạy ghi vào một
bản mới, ví dụ bảng `leaderboard_20261115`, và không bao giờ sửa bản cũ. Người đọc không đọc
bảng đó trực tiếp mà đi qua một lớp trỏ: một view, một alias, hay một tag. Khi bản mới đã dựng xong
và qua kiểm tra, đổi lớp trỏ sang nó. Việc công bố khi đó là một thao tác metadata thay vì 40 phút
ghi.

::fig proxy-swap

## Ba lợi ích

Pattern này cho ba thứ cùng lúc. Người đọc luôn thấy một bản hoàn chỉnh. Chạy lại chỉ tạo thêm một
bản mới bên cạnh, không đụng bản đang được đọc. Khi bản mới sai, quay lại chỉ là trỏ về bản hôm
trước.

## Bước đổi trỏ

Mức đảm bảo của bước đổi trỏ phụ thuộc hệ thống. Trong PostgreSQL, `CREATE OR REPLACE VIEW` là một
lệnh DDL có transaction: truy vấn mới thấy định nghĩa cũ hoặc mới. Snowflake có
`ALTER TABLE ... SWAP WITH` đổi tên hai bảng trong một thao tác. Với Iceberg, tag hay branch đóng
vai trò lớp trỏ tới một snapshot. Truy vấn đang chạy dở lúc đổi trỏ có tiếp tục đọc bản cũ hay
không cũng tùy engine, nên bản cũ chỉ được xóa sau khoảng thời gian dài hơn truy vấn lâu nhất.

## Trade-off

Cái giá là dung lượng và kỷ luật dọn dẹp. Phải giữ ít nhất hai bản cùng lúc, cần một job xóa các
bản cũ theo chính sách, và mọi người đọc phải đi qua lớp trỏ: một dashboard đọc thẳng
`leaderboard_20261114` sẽ dừng lại ở ngày đó mà không ai biết.
"""
        ),
        "sources": [
            {
                "title": "PostgreSQL: CREATE VIEW",
                "url": "https://www.postgresql.org/docs/current/sql-createview.html",
                "note": "CREATE OR REPLACE VIEW thay định nghĩa view.",
            },
            {
                "title": "PostgreSQL: Transactional DDL (trong tài liệu MVCC và BEGIN)",
                "url": "https://www.postgresql.org/docs/current/sql-begin.html",
                "note": "DDL chạy được trong transaction.",
            },
            {
                "title": "Snowflake: ALTER TABLE ... SWAP WITH",
                "url": "https://docs.snowflake.com/en/sql-reference/sql/alter-table",
                "note": "Đổi tên hai bảng trong một thao tác.",
            },
            {
                "title": "Apache Iceberg: Branching and tagging",
                "url": "https://iceberg.apache.org/docs/1.6.1/branching/",
                "note": "Tag và branch là tham chiếu có tên tới snapshot.",
            },
        ],
    },
]

QUESTIONS = [
    # ===================================================================== group: overview
    {
        "id": "sys-idem-not-idempotent",
        "title": vi("Thao tác nào thiếu tính lũy đẳng?"),
        "kind": "multi",
        "node": G,
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Phân biệt thao tác cho cùng trạng thái đích khi chạy lại với thao tác phụ thuộc số lần chạy: append, cộng dồn, tác động ra ngoài."),
        "tags": ["pattern:keyed-idempotency", "pattern:merger"],
        "prompt": vi(
            """
Bộ lập lịch cho chạy lại một tác vụ với cùng dữ liệu đầu vào. Thao tác nào làm dữ liệu thay đổi thêm
hoặc lặp lại một tác động bên ngoài bảng ở lần chạy thứ hai? Chọn tất cả đáp án đúng.
"""
        ),
        "hints": [
            vi("Hãy so sánh số dòng và giá trị trong bảng sau lần chạy đầu tiên và sau lần chạy thứ hai."),
            vi("Ngoài dữ liệu trong bảng, người nhận có thể thấy điều gì khác sau lần chạy thứ hai?"),
        ],
        "options": [
            opt(
                "`INSERT INTO transactions SELECT ... FROM staging_today` (không có khóa).",
                "Mỗi lần chạy thêm một bản sao của cùng dữ liệu: append thuần.",
            ),
            opt(
                "`MERGE INTO customers USING updates ON customer_id` với `SET address = updates.address`.",
                "Lần chạy thứ hai gặp cùng khóa và gán lại cùng giá trị: an toàn, miễn là `updates` không có hai dòng cùng `customer_id`.",
            ),
            opt(
                "`UPDATE wallets SET balance = balance + 50000 WHERE customer_id = 7`.",
                "Giá trị mới phụ thuộc giá trị cũ: chạy hai lần là cộng hai lần.",
            ),
            opt(
                "Ghi đè partition `event_date = '2026-11-15'` bằng kết quả tính lại toàn bộ ngày đó.",
                "Lần chạy sau thay đúng partition đó bằng cùng kết quả: an toàn.",
            ),
            opt(
                "Gửi email \"Your order has been delivered\" cho mỗi đơn có `status = 'delivered'` hôm nay.",
                "Email đã gửi không thu hồi được: khách nhận hai email. Cần lưu mã đơn đã gửi.",
            ),
        ],
        "correct": [0, 2, 4],
        "explain": vi(
            "Một thao tác an toàn khi chạy lại nếu trạng thái đích chỉ phụ thuộc đầu vào, không phụ "
            "thuộc nó đã chạy bao nhiêu lần. Append, cộng dồn và tác động ra ngoài đều phụ thuộc số "
            "lần chạy."
        ),
        "tradeoff": vi(
            "Làm cho cộng dồn hay gửi email an toàn cần lưu thêm khóa đã xử lý, và ghi khóa phải "
            "nguyên tử với chính thao tác đó."
        ),
        "pitfalls": [
            vi(
                "Kiểm tra khóa rồi mới ghi ở hai bước tách rời: hai lần chạy song song cùng thấy "
                "\"chưa có\" và cùng ghi."
            ),
        ],
    },
    {
        "id": "sys-idem-match-patterns",
        "title": vi("Nối mỗi tình huống với cách ghi phù hợp"),
        "kind": "matching",
        "node": G,
        "level": J,
        "skill": "tradeoff",
        "minutes": 3,
        "objective": vi("Chọn họ giải pháp theo phạm vi thay đổi (partition, khóa, tác động ngoài, công bố nhiều phần cùng lúc)."),
        "tags": [
            "pattern:fast-metadata-cleaner",
            "pattern:merger",
            "pattern:keyed-idempotency",
            "pattern:transactional-writer",
            "pattern:proxy",
        ],
        "prompt": vi("Nối mỗi tình huống với pattern phù hợp nhất."),
        "hints": [
            vi("Với mỗi tình huống, hỏi: phạm vi thay đổi là một partition, một tập khóa, hay một tác động ra ngoài?"),
            vi("Hai tình huống nói về chuyện người đọc thấy gì, không phải chuyện chạy lại. Chúng khác nhau ở đâu?"),
        ],
        "pairs": [
            {
                "left": vi("Bảng partition theo ngày rất lớn; lần chạy lại cần bỏ dữ liệu cũ của ngày đó thật nhanh."),
                "right": vi("Fast Metadata Cleaner"),
                "why": vi("Bỏ trọn partition bằng thao tác trên metadata hoặc partition, không xử lý từng dòng. Mức đảm bảo khác nhau theo hệ thống: Hive managed vẫn xóa thư mục, Iceberg chỉ tạo snapshot mới."),
            },
            {
                "left": vi("Khách hàng đổi địa chỉ bất kỳ lúc nào; bảng đích giữ bản mới nhất theo mã khách."),
                "right": vi("Merger"),
                "why": vi("Thay đổi rải rác theo khóa, không gói trong một partition: gộp theo khóa."),
            },
            {
                "left": vi("Consumer gọi API trừ tiền; cùng một event có thể được giao hai lần."),
                "right": vi("Keyed Idempotency"),
                "why": vi("Không ghi đè được một lần trừ tiền: cần khóa ổn định để nhận ra việc đã làm."),
            },
            {
                "left": vi("Một lần ghi tạo 200 file; người đọc không được thấy khi mới có 120 file."),
                "right": vi("Transactional Writer"),
                "why": vi("Một commit cho cả lần ghi. Lưu ý: chỉ giải quyết đọc dở dang, không chống trùng khi chạy lại."),
            },
            {
                "left": vi("Mỗi lần chạy dựng một bảng mới hoàn chỉnh; báo cáo phải chuyển sang bảng mới trong một bước."),
                "right": vi("Proxy"),
                "why": vi("Người đọc đi qua view/alias; đổi chỗ trỏ là chuyển xong, lỗi thì trỏ về bản cũ."),
            },
        ],
        "explain": vi(
            "Chọn pattern theo phạm vi thay đổi và loại tác động: theo partition thì ghi đè hoặc xóa "
            "nhanh; theo khóa thì merge; ra ngoài hệ thống thì cần khóa; cần hiện ra cùng lúc thì "
            "cần giao dịch hoặc lớp trỏ."
        ),
        "tradeoff": vi(
            "Transactional Writer và Proxy cần chỗ lưu bản cũ lẫn bản mới trong lúc chuyển; Keyed "
            "Idempotency cần kho khóa sống lâu hơn khoảng replay."
        ),
    },
    {
        "id": "sys-idem-order-pipeline",
        "title": vi("Pipeline đơn hàng từ CDC, 500 GB mỗi ngày"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi("Thiết kế cách ghi CDC chịu được replay, thứ tự đến sai, delete, xử lý lại sau crash và backfill song song, và nêu trade-off vận hành."),
        "tags": [
            "pattern:stateful-merger",
            "pattern:keyed-idempotency",
            "pattern:transactional-writer",
            "pattern:proxy",
            "tool:kafka",
            "tool:spark",
            "tool:iceberg",
        ],
        "prompt": vi(
            """
**Thiết kế pipeline đơn hàng idempotent.** Một sàn thương mại điện tử đưa thay đổi của bảng
`orders` (CDC từ PostgreSQL) qua Kafka, Spark Structured Streaming xử lý và ghi vào bảng
Iceberg `orders_current` (mỗi đơn một dòng, trạng thái mới nhất) bằng `foreachBatch`. Dashboard
vận hành đọc bảng này. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Mỗi yêu cầu trong bảng là một cách để cùng một thay đổi đến hai lần hoặc đến sai thứ tự. Hãy liệt kê chúng trước."),
            vi("Backfill 30 ngày phát lại thay đổi cũ tới mức nào? So với thời gian bạn giữ dấu vết của một delete."),
        ],
        "requirements": [
            [vi("Khối lượng"), vi("500 GB/ngày")],
            [vi("Kafka"), vi("At-least-once: một event có thể đến nhiều lần")],
            [vi("Thao tác CDC"), vi("INSERT, UPDATE, DELETE")],
            [vi("Dữ liệu trễ"), vi("Tối đa 48 giờ")],
            [vi("Backfill"), vi("30 ngày, chạy khi pipeline vẫn hoạt động")],
            [vi("Độ tươi"), vi("5 phút")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Chọn cách ghi"),
                "points": 20,
                "prompt": vi("Bạn ghi vào `orders_current` bằng cách nào?"),
                "options": [
                    opt(
                        "Append mọi event, dashboard tự lấy dòng mới nhất.",
                        "Bảng phình mãi, mọi truy vấn phải dedupe, và DELETE không bao giờ được áp.",
                    ),
                    opt(
                        "Ghi đè cả bảng mỗi micro-batch.",
                        "Đúng về nguyên tắc nhưng mỗi 5 phút ghi lại toàn bộ bảng là không khả thi ở quy mô này.",
                    ),
                    opt(
                        "`MERGE` theo `order_id`, có điều kiện phiên bản và xử lý delete.",
                        "Thay đổi rải rác theo khóa, có update và delete: merge theo business key là phù hợp; điều kiện phiên bản xử lý ở bước sau.",
                    ),
                    opt(
                        "Ghi đè partition theo ngày đặt hàng.",
                        "Một micro-batch chỉ chứa vài thay đổi của một ngày cũ; ghi đè partition bằng chúng sẽ xóa các đơn còn lại của ngày đó.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Chống trùng và business key"),
                "points": 15,
                "prompt": vi("Kafka replay làm cùng một event đến hai lần. Bạn dựa vào gì để nhận ra?"),
                "options": [
                    opt(
                        "Offset Kafka của message.",
                        "Khi connector CDC khởi động lại, nó phát lại thay đổi từ vị trí đã lưu gần nhất, và các thay đổi đó được ghi ở offset mới. Offset định danh vị trí trong topic, không định danh thay đổi.",
                    ),
                    opt(
                        "Thời điểm consumer nhận được message.",
                        "Mỗi lần giao lại có thời điểm khác: không nhận ra được trùng.",
                    ),
                    opt(
                        "`order_id` kèm LSN (vị trí trong WAL) của thay đổi.",
                        "Đúng. LSN do nguồn sinh một lần cho mỗi thay đổi; với cùng một dòng, thay đổi sau luôn có LSN lớn hơn. Nó vừa nhận ra bản lặp, vừa cho biết thứ tự.",
                    ),
                    opt(
                        "Hash của toàn bộ payload.",
                        "Hai thay đổi hợp lệ giống hệt nhau sẽ bị gộp nhầm, còn trường metadata khác nhau lại làm event trùng thành khác.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Thứ tự CDC và delete"),
                "points": 20,
                "prompt": vi(
                    "Một UPDATE cũ của đơn 1042 đến sau UPDATE mới, và đôi khi sau cả DELETE. Những "
                    "điều nào cần có? Chọn tất cả."
                ),
                "options": [
                    opt(
                        "`WHEN MATCHED AND src.lsn > tgt.lsn THEN UPDATE`.",
                        "Chỉ áp thay đổi mới hơn: update cũ đến trễ bị bỏ qua.",
                    ),
                    opt(
                        "Trong mỗi micro-batch, chỉ giữ thay đổi có LSN lớn nhất của mỗi `order_id` trước khi merge.",
                        "Nguồn của MERGE phải duy nhất theo khóa, nếu không MERGE báo lỗi hoặc ra kết quả không xác định.",
                    ),
                    opt(
                        "DELETE được giữ thành tombstone (`is_deleted = true`, kèm LSN) lâu hơn mọi thay đổi cũ có thể quay lại.",
                        "Không có tombstone, update cũ đến sau delete sẽ chèn lại đơn đã xóa. Khoảng giữ phải phủ cả 48 giờ trễ lẫn 30 ngày mà backfill có thể phát lại.",
                    ),
                    opt(
                        "Sắp xếp theo thời điểm Spark nhận message.",
                        "Thời điểm nhận không phản ánh thứ tự thay đổi ở nguồn.",
                    ),
                ],
                "correct": [0, 1, 2],
            },
            {
                "kind": "single",
                "criterion": vi("Phục hồi khi lỗi"),
                "points": 20,
                "prompt": vi(
                    "Spark commit snapshot Iceberg thành công rồi chết trước khi checkpoint ghi nhận "
                    "batch đó. Khởi động lại sẽ xử lý lại batch. Chuyện gì xảy ra với thiết kế của bạn?"
                ),
                "options": [
                    opt(
                        "Dữ liệu bị nhân đôi; phải xóa tay.",
                        "Chỉ đúng với append. Với MERGE có điều kiện LSN, lần áp lại không thay đổi gì.",
                    ),
                    opt(
                        "Batch được áp lại nhưng không đổi kết quả, vì MERGE chỉ cập nhật khi LSN mới hơn.",
                        "Đúng: điều kiện phiên bản làm cho lần ghi lặp trở thành không làm gì. Đây là lý do idempotency phải nằm ở lần ghi, không chỉ ở checkpoint.",
                    ),
                    opt(
                        "Không thể xảy ra vì Spark đảm bảo exactly-once.",
                        "Theo tài liệu, `foreachBatch` mặc định chỉ đảm bảo at-least-once: cùng một batch id có thể được chạy lại. Exactly-once đầu-cuối cần lần ghi idempotent hoặc dedupe theo batch id.",
                    ),
                    opt(
                        "Phải tắt checkpoint và tự quản lý offset.",
                        "Không giải quyết gì: offset tự quản lý cũng có cùng khoảng hở giữa ghi và ghi nhận.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Backfill và chạy song song"),
                "points": 15,
                "prompt": vi("Backfill 30 ngày chạy cùng lúc với stream. Làm sao để backfill không đè trạng thái mới hơn?"),
                "options": [
                    opt(
                        "Tạm dừng stream trong lúc backfill.",
                        "Vi phạm SLA 5 phút trong nhiều giờ.",
                    ),
                    opt(
                        "Backfill dùng chung MERGE có điều kiện LSN; MERGE bị từ chối vì xung đột thì chạy lại batch đó.",
                        "Đúng. Dữ liệu backfill cũ hơn thua dữ liệu mới theo LSN, nên thứ tự chạy không còn quan trọng. Khi stream và backfill cùng viết lại một file, Iceberg từ chối một trong hai MERGE thay vì tự áp lại; chạy lại batch đó an toàn vì MERGE theo LSN cho cùng kết quả.",
                    ),
                    opt(
                        "Backfill ghi đè bảng bằng snapshot dựng lại từ đầu.",
                        "Mất các thay đổi stream đã ghi trong lúc dựng lại.",
                    ),
                    opt(
                        "Cho backfill ghi sau cùng để thắng.",
                        "Backfill chứa dữ liệu cũ; để nó thắng là quay ngược trạng thái đơn.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Trade-off khi đọc"),
                "points": 10,
                "prompt": vi("Làm sao để dashboard không đọc kết quả dở dang?"),
                "options": [
                    opt(
                        "Mỗi micro-batch là một commit Iceberg; dashboard chỉ thấy snapshot đã commit.",
                        "Commit nguyên tử của table format là đủ cho trường hợp này, không cần thêm lớp nào.",
                    ),
                    opt(
                        "Cho dashboard đọc lag 1 giờ để chắc chắn.",
                        "Vi phạm SLA 5 phút mà không thêm đảm bảo nào.",
                    ),
                    opt(
                        "Copy bảng sang bảng báo cáo mỗi 5 phút.",
                        "Tốn gấp đôi, và chính bước copy lại cần cơ chế chống đọc dở dang.",
                    ),
                    opt(
                        "Khóa bảng trong lúc ghi.",
                        "Iceberg không khóa người đọc; người đọc luôn đọc một snapshot đã commit.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Thiết kế đúng ghép ba thứ: MERGE theo business key (đúng phạm vi thay đổi), điều kiện "
            "phiên bản từ nguồn (LSN) để thứ tự đến và việc xử lý lại không làm sai kết quả, và commit "
            "nguyên tử của table format để người đọc không thấy trạng thái dở dang. Khi lần ghi đã "
            "idempotent theo phiên bản, replay, retry và backfill đều trở thành cùng một bài toán."
        ),
        "tradeoff": vi(
            "MERGE mỗi 5 phút trên bảng lớn tạo nhiều file nhỏ và delete file: cần compaction định kỳ. "
            "Tombstone làm bảng lớn hơn và chỉ được dọn khi không còn thay đổi cũ nào có thể quay lại: 48 "
            "giờ cho dữ liệu trễ, nhưng 30 ngày nếu backfill phát lại CDC cũ. Cách khác là cho backfill dựng "
            "trạng thái từ một snapshot của nguồn thay vì phát lại thay đổi; khi đó tombstone chỉ cần giữ "
            "48 giờ. Nếu cần độ tươi dưới 1 phút, MERGE "
            "trên Iceberg có thể không theo kịp và nên cân nhắc merge-on-read hoặc một kho phục vụ khác."
        ),
        "follow_up": vi(
            "Nếu nguồn không có LSN và `updated_at` có thể bị đồng hồ lệch giữa hai máy chủ, bạn lấy "
            "thứ tự ở đâu?"
        ),
        "spoken": vi(
            "Tôi merge theo mã đơn, chỉ áp thay đổi có LSN lớn hơn, dedupe trong từng batch, và giữ "
            "delete thành tombstone lâu hơn khoảng backfill có thể phát lại. Nhờ vậy replay của Kafka, việc Spark xử lý lại sau crash, "
            "và backfill chạy song song đều không làm sai bảng. Mỗi batch là một commit Iceberg nên "
            "dashboard không thấy dữ liệu dở. Cái giá là compaction định kỳ và chi phí giữ tombstone."
        ),
        "pitfalls": [
            vi("Tin vào exactly-once của Spark mà quên rằng sink vẫn phải idempotent."),
            vi("Dùng `updated_at` của ứng dụng làm phiên bản khi nhiều máy chủ ghi với đồng hồ lệch nhau."),
        ],
    },
    # ===================================================================== Fast Metadata Cleaner
    {
        "id": "sys-fmc-why-fast",
        "title": vi("Hai lệnh DELETE trên cùng một ngày, thời gian chạy chênh nhau rất xa"),
        "kind": "single",
        "node": P("fast-metadata-cleaner"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi(
            "Giải thích vì sao bỏ trọn một partition rẻ hơn nhiều so với xóa theo dòng trên bảng dạng file, "
            "và chi phí của mỗi cách phụ thuộc vào gì."
        ),
        "tags": ["pattern:fast-metadata-cleaner", "tool:iceberg"],
        "prompt": vi(
            """
Bảng Iceberg `click_events` (Spark, format v2) partition theo `event_date`. Mỗi ngày có khoảng 1,2 tỷ
dòng trong 9.000 file Parquet. Trên cùng bảng và cùng ngày, hai lệnh sau có thời gian chạy rất khác
nhau:

- `DELETE FROM click_events WHERE event_date = DATE '2026-11-15'` xong sau vài giây.
- `DELETE FROM click_events WHERE event_date = DATE '2026-11-15' AND user_id = 42` mất nhiều phút.

Điều gì giải thích khác biệt này?
"""
        ),
        "hints": [
            vi("So sánh điều kiện của mỗi lệnh với cách bảng được partition."),
            vi("Để xóa các dòng của người dùng 42, engine cần biết những gì về từng file? Lệnh thứ nhất có cần biết điều đó không?"),
        ],
        "options": [
            opt(
                "Điều kiện thứ nhất phủ trọn partition, nên Iceberg chỉ tạo snapshot mới bỏ tham chiếu tới các file của ngày đó.",
                "Đúng. Không file nào phải đọc hay viết lại; chi phí nằm ở việc ghi metadata cho 9.000 file, không phụ thuộc 1,2 tỷ dòng. Lệnh thứ hai phải tìm dòng của người dùng 42 trong từng file rồi viết lại file hoặc ghi delete file.",
            ),
            opt(
                "Điều kiện thứ hai không dùng được partition pruning, nên Iceberg phải quét file của mọi ngày trong bảng.",
                "Lệnh thứ hai vẫn có `event_date = ...` nên vẫn chỉ đọc partition 15/11. Nó chậm vì phải xử lý dòng trong 9.000 file của ngày đó, không phải vì quét các ngày khác.",
            ),
            opt(
                "Lệnh thứ nhất xóa song song 9.000 file vật lý trên S3, còn lệnh thứ hai phải xóa lần lượt từng dòng.",
                "Lệnh thứ nhất không xóa file vật lý nào: các file vẫn nằm trên S3 và còn được snapshot cũ tham chiếu, cho tới khi snapshot đó hết hạn.",
            ),
            opt(
                "Lệnh thứ nhất ghi một delete file đánh dấu 1,2 tỷ dòng (merge-on-read), nên không phải viết lại data file.",
                "Khi cả partition bị bỏ, Iceberg không cần delete file: nó bỏ tham chiếu tới chính các data file. Delete file chỉ cần khi một phần dòng trong file bị xóa.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Bảng dạng file không sửa file tại chỗ, nên xóa một phần dòng trong file luôn tốn công: đọc file, "
            "rồi viết lại nó hoặc ghi delete file. Khi điều kiện xóa trùng với ranh giới partition, mọi dòng "
            "trong các file đó đều bị bỏ, nên Iceberg chỉ cần một snapshot mới không còn liệt kê các file ấy. "
            "Chi phí khi đó tăng theo số file và số partition, không theo số dòng."
        ),
        "tradeoff": vi(
            "Cách xóa này chỉ áp dụng được khi phạm vi cần xóa trùng với ranh giới partition. Nó cũng không "
            "giải phóng dung lượng ngay: file cũ còn trên S3 cho tới khi snapshot hết hạn."
        ),
        "changes_when": vi(
            "Trên bảng Hive managed, `DROP PARTITION` xóa thật thư mục của partition. Trên S3 đó là xóa từng "
            "object, nên thời gian tăng theo số file thay vì gần như tức thì. Trên bảng Hive external, lệnh "
            "chỉ xóa metadata và file vẫn còn trong thư mục."
        ),
        "pitfalls": [
            vi(
                "Cho rằng lệnh xóa nhanh nghĩa là dung lượng lưu trữ đã giảm, trong khi file cũ còn nguyên cho tới "
                "khi chạy `expire_snapshots`."
            ),
        ],
    },
    {
        "id": "sys-fmc-gap",
        "title": vi("Dashboard báo 0 click sau một đêm job lỗi"),
        "kind": "single",
        "node": P("fast-metadata-cleaner"),
        "level": M,
        "skill": "reliability",
        "minutes": 4,
        "objective": vi(
            "Nhận ra lỗi do xóa và ghi nằm ở hai ranh giới commit khác nhau, và chọn cách thay một partition "
            "để người đọc không bao giờ thấy nó trống, trên một bảng không có transaction."
        ),
        "tags": ["pattern:fast-metadata-cleaner", "pattern:proxy", "tool:hive", "tool:spark"],
        "prompt": vi(
            """
Bảng `click_events` vẫn là bảng Hive managed, lưu Parquet trên S3, không bật ACID. Job hằng đêm
chạy lại ngày hôm trước bằng hai lệnh:

1. `ALTER TABLE click_events DROP PARTITION (event_date='2026-11-15')`
2. Spark `INSERT INTO click_events PARTITION (event_date='2026-11-15') SELECT ...`

Đêm qua lệnh 1 chạy xong lúc 02:00. Lúc 02:17 job fail vì executor bị thu hồi nhiều lần và task hết số
lần thử lại. Đến 09:00,
dashboard vẫn báo số click ngày 15/11 bằng 0. Cụm Spark và metastore vẫn giữ nguyên, chưa thể
chuyển sang table format khác trong quý này. Bạn đổi cách chạy lại thế nào?
"""
        ),
        "hints": [
            vi("Từ 02:00 tới 09:00, metastore nói gì về partition 15/11?"),
            vi("Có bao nhiêu lần commit trong một lần chạy, và người đọc thấy gì giữa chúng?"),
            vi("Bảng này không có transaction. Thao tác nào trên Hive thay đổi partition chỉ bằng một lần cập nhật metastore?"),
        ],
        "options": [
            opt(
                "Bọc hai lệnh trong `BEGIN TRANSACTION ... COMMIT` để chúng được commit cùng một lúc.",
                "Bảng Hive không bật ACID không có transaction nhiều lệnh. Lệnh `DROP PARTITION` vẫn commit ngay khi chạy xong.",
            ),
            opt(
                "Ghi mỗi lần chạy vào một thư mục mới, kiểm tra số dòng, rồi `SET LOCATION` của partition sang thư mục đó.",
                "Đúng. Ví dụ thư mục `.../event_date=2026-11-15/run=20261116T0200/`. Partition cũ vẫn hiển thị trong suốt lúc ghi và kiểm tra; việc thay partition chỉ là một lần cập nhật metastore. Job fail lúc 02:17 chỉ để lại một thư mục dở mà không ai đọc tới.",
            ),
            opt(
                "Thay hai lệnh bằng một lệnh Spark `INSERT OVERWRITE ... PARTITION (event_date='2026-11-15')`.",
                "Gọn hơn nhưng không nguyên tử với người đọc: trên bảng dạng Hadoop-FS, Spark có thể xóa file cũ trước khi job commit (SPARK-24194). Khoảng trống ngắn hơn nhưng vẫn còn, và job fail vẫn có thể để lại partition trống.",
            ),
            opt(
                "Giữ hai lệnh, thêm retry có backoff cho bước `INSERT`, và cảnh báo khi vẫn lỗi.",
                "Lần chạy sẽ thành công thường xuyên hơn, nhưng partition vẫn trống trong suốt thời gian ghi và chờ retry. Lỗi thiết kế vẫn còn đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Lỗi nằm ở chỗ một lần chạy lại có hai lần commit: lệnh xóa làm partition biến mất ngay lúc 02:00, "
            "còn dữ liệu mới chỉ xuất hiện khi lệnh ghi xong. Mọi thứ xảy ra giữa hai lần commit, kể cả job "
            "fail, đều lộ ra cho người đọc. Ghi ra thư mục mới rồi đổi location gom việc \"bỏ bản cũ\" và \"hiện "
            "bản mới\" thành một lần cập nhật metastore. Bản cũ chỉ bị thay khi bản mới đã hoàn chỉnh và qua "
            "kiểm tra."
        ),
        "tradeoff": vi(
            "Trong lúc chuyển, cần dung lượng cho cả hai bản của ngày đó. Bạn phải tự dọn thư mục cũ, và không "
            "được dọn khi còn truy vấn đang đọc nó. Cách này cũng chỉ thay từng partition một: nếu một lần chạy "
            "chạm nhiều ngày, các ngày được thay lần lượt chứ không cùng lúc."
        ),
        "changes_when": vi(
            "Nếu chuyển được sang Iceberg hoặc Delta, `INSERT OVERWRITE` hay `overwritePartitions()` thay "
            "partition trong một snapshot commit, và truy vấn đang chạy vẫn đọc snapshot cũ. Khi đó không cần "
            "tự quản lý thư mục."
        ),
        "follow_up": vi(
            "Khi nào thì an toàn để xóa thư mục cũ của ngày 15/11, nếu có truy vấn kéo dài tới 2 giờ?"
        ),
        "spoken": vi(
            "Partition trống vì một lần chạy có hai lần commit: lệnh xóa commit trước, còn dữ liệu mới thì chưa. "
            "Bảng không có transaction, nên tôi ghi ra một thư mục mới cho mỗi lần chạy, kiểm tra số dòng, rồi "
            "đổi location của partition sang đó. Người đọc thấy bản cũ hoặc bản mới, không bao giờ thấy partition "
            "trống. Cái giá là dung lượng cho hai bản, và tôi phải dọn thư mục cũ sau khoảng thời gian dài hơn "
            "truy vấn lâu nhất."
        ),
        "pitfalls": [
            vi(
                "Ghi lại vào chính thư mục cũ của một bảng external rồi thêm lại partition: các file của lần chạy trước "
                "vẫn còn đó và được đọc lẫn với file mới."
            ),
        ],
    },
    # ===================================================================== Data Overwrite
    {
        "id": "sys-idem-partition-retry",
        "title": vi("Doanh thu gấp đôi sau khi Airflow retry"),
        "kind": "single",
        "node": P("data-overwrite"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Giải thích vì sao append bị nhân đôi khi scheduler chạy lại một lần đã commit, và chọn cách ghi thay thế."),
        "tags": ["pattern:data-overwrite", "tool:spark", "tool:airflow", "tool:iceberg"],
        "prompt": vi(
            """
Job Spark mỗi đêm `INSERT INTO` đơn hàng của ngày hôm trước vào bảng Iceberg `orders`, partition
theo `order_date`. Đêm 15/11 job ghi và commit xong, nhưng task bị kill vì quá thời gian trước khi
kịp báo thành công. Airflow tự retry. Sáng ra, doanh thu ngày 15/11 gấp đôi. Nên sửa thế nào?
"""
        ),
        "hints": [
            vi("Lần chạy đầu đã commit. Lần retry ghi vào một bảng đang có gì?"),
            vi("Cách ghi nào cho cùng kết quả dù chạy một hay hai lần?"),
        ],
        "options": [
            opt(
                "Thêm `DISTINCT` vào các view và dashboard đang đọc bảng `orders`.",
                "Chỉ che triệu chứng: bản trùng vẫn nằm trong bảng, và mọi người đọc khác phải tự lọc.",
            ),
            opt(
                "Đổi sang ghi đè đúng partition `order_date` của ngày đang chạy thay vì append.",
                "Đúng. Lần đầu đã commit, `INSERT INTO` lần hai thêm lại cùng dữ liệu. Ghi đè thay toàn bộ ngày đó: chạy 1 lần hay 5 lần đều cho cùng kết quả, và chỉ đụng tới một partition.",
            ),
            opt(
                "Đặt `retries=0` cho task để Airflow không bao giờ chạy lại nó.",
                "Mất khả năng tự phục hồi khi lỗi tạm thời, và người vận hành chạy lại bằng tay vẫn nhân đôi dữ liệu.",
            ),
            opt(
                "Chuyển bảng sang Parquet thường vì commit của Iceberg bị lặp.",
                "Iceberg làm đúng: hai lần chạy là hai commit hợp lệ. Lỗi nằm ở cách ghi append; Parquet thường còn mất luôn tính nguyên tử.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "`INSERT INTO` là append: mỗi lần chạy cộng thêm. Scheduler không biết lần đầu đã commit, nên "
            "lần chạy lại thêm dữ liệu lần nữa. Khi một lần chạy tính lại trọn một ngày, ghi đè partition "
            "của ngày đó là cách đơn giản nhất để chạy lại an toàn."
        ),
        "tradeoff": vi("Mỗi lần chạy phải tính lại cả partition, kể cả khi chỉ vài dòng thay đổi."),
        "changes_when": vi(
            "Nếu bảng là Parquet/Hive thông thường, ghi đè không có commit nguyên tử: người đọc có thể "
            "thấy partition trống hoặc lẫn trong lúc thay. Khi đó cần ghi ra chỗ khác rồi đổi chỗ."
        ),
        "follow_up": vi("Nếu đơn hàng có thể đến trễ tới 3 ngày, bạn đổi thiết kế thế nào?"),
        "spoken": vi(
            "Append không idempotent nên retry ghi thêm một lần. Tôi đổi sang ghi đè đúng partition của "
            "ngày đang chạy; trên Iceberg đó là một commit nên người đọc không thấy dữ liệu dở. Cái giá là "
            "tính lại cả partition."
        ),
        "pitfalls": [
            vi(
                "Dùng `INSERT OVERWRITE` không có mệnh đề `PARTITION` ở chế độ `static` (mặc định của Spark): "
                "cả bảng bị thay chứ không chỉ ngày đang ghi."
            ),
        ],
    },
    {
        "id": "sys-ow-iceberg-write",
        "title": vi("Ghi lại một ngày 100 GB vào bảng Iceberg"),
        "kind": "single",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Chọn API ghi trên Iceberg thay đúng một partition trong một commit, và nhận ra bẫy chế độ overwrite tĩnh."),
        "tags": ["pattern:data-overwrite", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
Spark xử lý khoảng 100 GB mỗi ngày và ghi vào bảng Iceberg `orders`, partition theo `order_date`.
Mỗi lần chạy tính lại trọn vẹn **một** ngày từ dữ liệu thô. Yêu cầu: retry không tạo dữ liệu trùng,
không đụng partition khác, và người đọc không bao giờ thấy ngày đó trống. Cấu hình Spark để mặc
định. Bạn ghi thế nào?
"""
        ),
        "hints": [
            vi("Mỗi lựa chọn tạo ra bao nhiêu commit?"),
            vi("Với cấu hình mặc định, lệnh ghi đè nào thay cả bảng thay vì một ngày?"),
            vi("`df` chứa những partition nào?"),
        ],
        "options": [
            opt(
                "`df.writeTo(\"orders\").overwritePartitions()`, với `df` chỉ chứa ngày đang chạy.",
                "Đúng. Thay đúng các partition có trong `df` (một ngày) trong một commit: chạy lại cho cùng kết quả, không đụng ngày khác, người đọc thấy bản cũ hoặc bản mới.",
            ),
            opt(
                "`DELETE FROM orders WHERE order_date = X` rồi `df.writeTo(\"orders\").append()`.",
                "Hai commit riêng: job chết giữa hai lệnh thì ngày đó trống cho tới lần chạy sau.",
            ),
            opt(
                "`INSERT OVERWRITE orders SELECT * FROM tmp_day` không có mệnh đề `PARTITION`.",
                "Ở chế độ `static` mặc định, thiếu mệnh đề `PARTITION` nghĩa là thay mọi partition: cả bảng chỉ còn một ngày.",
            ),
            opt(
                "Append vào bảng, rồi một job dedupe theo `order_id` chạy mỗi giờ sau đó.",
                "Giữa hai lần dedupe người đọc thấy dữ liệu trùng, và chi phí dedupe tăng theo kích thước bảng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ghi đè động theo partition trên Iceberg gộp \"bỏ dữ liệu cũ\" và \"ghi dữ liệu mới\" vào một "
            "commit, nên vừa chạy lại được vừa không lộ trạng thái dở. Điều kiện là `df` chứa trọn vẹn mọi "
            "partition nó chạm vào."
        ),
        "tradeoff": vi(
            "Commit ghi đè có thể xung đột với một writer khác ghi cùng partition cùng lúc. Khác partition "
            "thì Iceberg thường chỉ cần áp lại commit; cùng partition thì lần ghi bị từ chối và phải chạy lại."
        ),
        "follow_up": vi(
            "`df` lỡ chứa vài dòng của ngày hôm trước (dữ liệu đến trễ). `overwritePartitions()` sẽ làm "
            "gì với ngày hôm trước?"
        ),
        "pitfalls": [
            vi("Đếm sai phạm vi: `overwritePartitions()` thay mọi partition xuất hiện trong `df`, kể cả khi chỉ có một dòng."),
        ],
    },
    {
        "id": "sys-ow-late-rows-wipe",
        "title": vi("Ngày 14/11 chỉ còn 312 dòng, log không có lỗi"),
        "kind": "single",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Chẩn đoán mất dữ liệu do phạm vi đọc (thời điểm nhận) lệch với phạm vi ghi đè (ngày xảy ra)."),
        "tags": ["pattern:data-overwrite", "pattern:merger", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
Job hằng giờ đọc các event **nhận được** trong giờ qua và ghi vào bảng Iceberg `click_events`,
partition theo **ngày xảy ra** (`event_date`), bằng `overwritePartitions()`. Sáng nay, ngày 14/11 tụt
từ 2,1 triệu dòng xuống còn 312 dòng. Không có lỗi nào trong log. Nguyên nhân là gì?
"""
        ),
        "hints": [
            vi("Lô của giờ vừa qua có thể chứa event của những ngày nào?"),
            vi("`overwritePartitions()` thay những partition nào?"),
            vi("312 có liên quan gì tới lô vừa ghi không?"),
        ],
        "options": [
            opt(
                "Lô giờ qua có 312 event trễ của ngày 14/11, và ghi đè động đã thay cả ngày đó bằng chúng.",
                "Đúng. Phạm vi ghi đè là mọi partition có trong lô, nhưng lô chỉ chứa một phần của ngày 14/11: phần còn lại bị xóa.",
            ),
            opt(
                "Compaction của Iceberg chạy đêm qua đã viết lại và làm mất các file của ngày 14/11.",
                "Compaction viết lại file nhưng giữ nguyên dữ liệu trong cùng một commit; nó không làm mất dòng.",
            ),
            opt(
                "Airflow retry đã chạy job hai lần, và lần thứ hai ghi đè lên kết quả của lần đầu.",
                "Chạy lại một lần ghi đè với cùng lô chỉ cho lại cùng kết quả; không giải thích được việc mất dòng.",
            ),
            opt(
                "Job `expire_snapshots` đã xóa các snapshot chứa dữ liệu cũ của ngày 14/11.",
                "Expire snapshot chỉ bỏ lịch sử; snapshot hiện tại vẫn giữ mọi file nó tham chiếu.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ghi đè chỉ an toàn khi lần chạy tái tạo trọn vẹn phạm vi nó ghi đè. Ở đây phạm vi đọc (giờ "
            "nhận) khác phạm vi ghi (ngày xảy ra), nên mỗi event trễ biến thành lệnh xóa cả một ngày."
        ),
        "tradeoff": vi(
            "Sửa bằng cách tính lại trọn các ngày bị chạm tới từ dữ liệu thô (tốn hơn), hoặc chuyển dữ "
            "liệu trễ sang MERGE theo khóa event (thêm chi phí merge và cần khóa ổn định)."
        ),
        "changes_when": vi(
            "Nếu partition theo ngày nhận thay vì ngày xảy ra, ghi đè lại an toàn, nhưng truy vấn theo "
            "ngày xảy ra phải quét nhiều partition hơn."
        ),
        "follow_up": vi("Khôi phục ngày 14/11 thế nào mà không làm mất dữ liệu các giờ khác đã ghi từ sáng tới giờ?"),
        "spoken": vi(
            "Phạm vi đọc và phạm vi ghi đè lệch nhau: tôi đọc theo giờ nhận nhưng ghi đè theo ngày xảy "
            "ra, nên vài event trễ đã thay cả ngày 14/11. Trước mắt tôi đọc ngày 14/11 từ snapshot trước "
            "lỗi bằng time travel và ghi đè lại riêng partition đó, chứ không rollback cả bảng, vì "
            "rollback sẽ mất các giờ đã ghi sau đó. Lâu dài, hoặc tính lại trọn các ngày bị chạm tới, hoặc "
            "merge riêng phần đến trễ."
        ),
        "pitfalls": [
            vi("Kiểm thử chỉ với dữ liệu đúng giờ, nên lỗi chỉ lộ ra khi có dữ liệu trễ thật."),
            vi("Rollback cả bảng về snapshot cũ để cứu một partition, làm mất các lần ghi hợp lệ sau đó."),
        ],
    },
    {
        "id": "sys-idem-rerun-steps",
        "title": vi("Sửa 30 ngày doanh thu sai khi DAG vẫn chạy"),
        "kind": "ordering",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Sắp xếp quy trình sửa dữ liệu lịch sử sao cho không có hai luồng ghi chồng nhau và không ai đọc số chưa kiểm chứng."),
        "tags": ["pattern:data-overwrite", "tool:airflow"],
        "prompt": vi(
            """
Bảng `daily_revenue` bị tính sai từ 01/09 đến 30/09 do một lỗi logic, và DAG vẫn đang chạy hằng
đêm. Job ghi đè theo partition ngày. Sắp xếp các bước để sửa dữ liệu an toàn.
"""
        ),
        "hints": [
            vi("Bước nào có thể ghi đè lên chính phần bạn đang sửa?"),
            vi("Trước khi chạy lại 30 ngày, bạn cần chắc chắn điều gì về logic mới?"),
            vi("Khi nào thì người dùng được đọc lại bảng?"),
        ],
        "steps": [
            vi("Xác định các partition bị ảnh hưởng (01/09 → 30/09) và các bảng phía sau dùng chúng."),
            vi("Tạm dừng DAG để lần chạy đêm nay không ghi đè lên lúc đang sửa."),
            vi("Sửa logic và chạy thử trên staging với một vài ngày mẫu."),
            vi("Chạy lại từng partition bị ảnh hưởng, giới hạn số lần chạy song song."),
            vi("Đối soát số dòng và tổng tiền của các ngày đã chạy lại với hệ thống nguồn."),
            vi("Bật lại DAG và báo cho các bên đang dùng bảng."),
        ],
        "must": [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5]],
        "why": [
            vi("Biết phạm vi trước thì mới chạy lại đúng và báo đúng người."),
            vi("Nếu DAG vẫn chạy, lần chạy đêm có thể ghi đè giữa chừng bằng logic cũ."),
            vi("Chạy lại hàng loạt với logic chưa kiểm tra chỉ nhân lỗi lên 30 lần."),
            vi("Ghi đè theo partition nên chạy lại không trùng; giới hạn song song để không làm nghẽn warehouse."),
            vi("Đối soát trước khi mở lại, để không ai đọc phải số chưa kiểm chứng."),
            vi("Mở lại cuối cùng, khi dữ liệu đã đúng."),
        ],
        "explain": vi(
            "Thứ tự cốt lõi: dừng nguồn ghi đè, sửa và kiểm tra logic, chạy lại, đối soát, rồi mới mở "
            "lại. Xác định phạm vi, tạm dừng DAG và sửa logic có thể đổi chỗ cho nhau, miễn là đều "
            "trước khi chạy lại."
        ),
        "tradeoff": vi(
            "Tạm dừng DAG làm dữ liệu hôm nay đến trễ; đổi lại không có hai luồng ghi chồng lên nhau."
        ),
        "follow_up": vi("Nếu không được dừng DAG (bảng phải có số mỗi sáng), bạn sửa 30 ngày cũ thế nào?"),
    },
    {
        "id": "sys-ow-backfill-90d",
        "title": vi("Backfill 90 ngày, 2 TB mỗi ngày, pipeline vẫn chạy"),
        "kind": "case",
        "node": P("data-overwrite"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 12,
        "objective": vi("Thiết kế backfill lớn chạy song song với pipeline: cô lập, ghi đồng thời, nhất quán khi đọc, phục hồi và giới hạn tài nguyên."),
        "tags": ["pattern:data-overwrite", "pattern:transactional-writer", "pattern:proxy", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
**Backfill 90 ngày khi pipeline vẫn chạy.** Bảng Iceberg `click_events` nhận khoảng 2 TB mỗi ngày,
partition theo `event_date`. Một lỗi logic buộc phải tính lại 90 ngày gần nhất. Pipeline hằng ngày
vẫn phải commit ngày mới vào nhánh chính (`main`) của bảng, và dashboard không được đọc dữ liệu
chưa kiểm tra.
"""
        ),
        "hints": [
            vi("Trong lúc backfill, `main` vẫn nhận commit mới mỗi ngày. Cách công bố nào vẫn chạy được khi `main` đã đi tiếp?"),
            vi("Đơn vị nào vừa đủ nhỏ để chạy lại khi lỗi, vừa là một lần ghi đè trọn vẹn?"),
        ],
        "requirements": [
            [vi("Khối lượng"), vi("2 TB/ngày, 90 ngày cần tính lại (khoảng 180 TB)")],
            [vi("Pipeline hằng ngày"), vi("Vẫn chạy, commit partition của hôm nay vào `main`")],
            [vi("Người đọc"), vi("Không thấy dữ liệu dở dang hay chưa kiểm tra")],
            [vi("Cụm tính toán"), vi("Dùng chung với pipeline hằng ngày")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Cô lập phần ghi backfill"),
                "points": 25,
                "prompt": vi("Backfill ghi vào đâu, và công bố thế nào?"),
                "options": [
                    opt(
                        "Ghi đè thẳng từng partition của bảng production, theo thứ tự từ ngày cũ nhất.",
                        "Mỗi partition thay xong là hiện ngay cho dashboard, trước khi được kiểm tra.",
                    ),
                    opt(
                        "Mỗi lô ngày ghi thành một snapshot staged (WAP), kiểm tra, rồi cherry-pick vào `main`.",
                        "Đúng. Snapshot staged không hiện cho người đọc. Cherry-pick áp thay đổi của một lần ghi đè động lên trạng thái hiện tại của `main`, nên vẫn chạy được khi pipeline hằng ngày đã commit thêm. Theo tài liệu Iceberg, chỉ snapshot append và ghi đè động mới cherry-pick được.",
                    ),
                    opt(
                        "Ghi cả 90 ngày vào một branch `backfill`, kiểm tra xong thì `fast_forward` `main` sang nó.",
                        "`fast_forward` chỉ được khi `main` là tổ tiên của branch. Pipeline hằng ngày commit vào `main` trong lúc backfill, nên tới lúc công bố `main` đã đi tiếp và fast-forward thất bại.",
                    ),
                    opt(
                        "Tạm dừng pipeline hằng ngày cho tới khi backfill xong rồi mới ghi đè trực tiếp.",
                        "Dữ liệu mới bị trễ, có thể nhiều ngày ở quy mô 180 TB, và vẫn không có bước kiểm tra trước khi hiện ra.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Ghi đồng thời"),
                "points": 20,
                "prompt": vi("Pipeline hằng ngày và backfill cùng commit vào bảng. Iceberg xử lý thế nào?"),
                "options": [
                    opt(
                        "Iceberg khóa cả bảng trong lúc ghi, nên backfill chặn pipeline hằng ngày.",
                        "Iceberg không khóa bảng; nó dùng kiểm soát đồng thời lạc quan.",
                    ),
                    opt(
                        "Người commit sau âm thầm đè lên thay đổi của người commit trước.",
                        "Không: commit được kiểm tra với snapshot mới nhất trước khi được chấp nhận.",
                    ),
                    opt(
                        "Commit được kiểm tra với snapshot mới nhất: khác partition thì áp lại được, cùng dữ liệu thì bị từ chối.",
                        "Đúng: ghi vào các partition khác nhau thường chỉ cần áp lại commit; nên tách phạm vi để tránh xung đột thật.",
                    ),
                    opt(
                        "Iceberg chỉ cho một writer mỗi bảng, nên phải tắt pipeline trong lúc backfill.",
                        "Iceberg hỗ trợ nhiều writer đồng thời nhờ commit lạc quan.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Nhất quán khi đọc"),
                "points": 25,
                "prompt": vi("Những cơ chế nào giúp dashboard không đọc dữ liệu dở dang hay chưa kiểm tra? Chọn tất cả."),
                "options": [
                    opt(
                        "Mỗi lần ghi là một commit nguyên tử của Iceberg.",
                        "Người đọc thấy snapshot cũ hoặc mới, không bao giờ một nửa.",
                    ),
                    opt(
                        "Chỉ công bố sau khi bước kiểm tra (số dòng, tổng, null) đạt.",
                        "Nguyên tử chưa đủ: dữ liệu hoàn chỉnh nhưng sai vẫn không được hiện ra.",
                    ),
                    opt(
                        "Dashboard đọc qua view trỏ tới snapshot hoặc tag đã kiểm tra.",
                        "Lớp trỏ cho phép chuyển và quay lại trong một bước (Proxy).",
                    ),
                    opt(
                        "Chờ 10 phút sau mỗi lần ghi rồi mới cho dashboard đọc.",
                        "Thời gian chờ không bảo đảm gì về tính đúng.",
                    ),
                    opt(
                        "Ghi Parquet thẳng vào thư mục của bảng rồi refresh metadata.",
                        "Bỏ qua commit của Iceberg: file không được bảng tham chiếu, hoặc người đọc thấy trạng thái lẫn lộn.",
                    ),
                ],
                "correct": [0, 1, 2],
            },
            {
                "kind": "single",
                "criterion": vi("Phục hồi"),
                "points": 20,
                "prompt": vi("Backfill chết ở ngày thứ 47. Bạn làm gì?"),
                "options": [
                    opt(
                        "Chạy lại cả 90 ngày từ đầu cho chắc chắn.",
                        "Đúng về kết quả nhưng phí 46 ngày đã tính xong.",
                    ),
                    opt(
                        "Ghi nhận trạng thái từng ngày; chạy lại các ngày chưa hoàn tất bằng ghi đè.",
                        "Đúng. Mỗi ngày là một lần ghi đè trọn partition, nên chạy lại một ngày dở chỉ thay nó bằng bản đúng.",
                    ),
                    opt(
                        "Rollback cả bảng về snapshot trước backfill rồi làm lại.",
                        "Mất luôn các ngày mới mà pipeline hằng ngày đã ghi từ lúc đó.",
                    ),
                    opt(
                        "Công bố 46 ngày đã xong và bỏ phần còn lại.",
                        "Để lại 44 ngày sai mà không ai biết ranh giới ở đâu.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Trade-off tài nguyên"),
                "points": 10,
                "prompt": vi("Chạy 90 ngày với độ song song thế nào?"),
                "options": [
                    opt(
                        "Một job lớn cho cả 90 ngày.",
                        "Shuffle khổng lồ, lỗi giữa chừng mất hết, và chiếm cụm của pipeline hằng ngày.",
                    ),
                    opt(
                        "Từng ngày một, tuần tự.",
                        "An toàn nhưng có thể mất nhiều tuần.",
                    ),
                    opt(
                        "Theo lô vài ngày, giới hạn số lô song song, ưu tiên pipeline hằng ngày.",
                        "Cân bằng giữa thời gian và rủi ro; lỗi chỉ ảnh hưởng một lô.",
                    ),
                    opt(
                        "Song song tối đa để xong nhanh nhất.",
                        "Tranh tài nguyên với pipeline hằng ngày và tăng xung đột commit.",
                    ),
                ],
                "correct": [2],
            },
        ],
        "explain": vi(
            "Backfill an toàn ghép ba lớp: mỗi ngày là một lần ghi đè idempotent (chạy lại được), dữ "
            "liệu mới được cô lập và kiểm tra trước khi công bố (người đọc không thấy dữ liệu chưa kiểm "
            "tra), và độ song song được giới hạn để không làm hỏng pipeline đang chạy. Cách công bố phải "
            "chịu được việc `main` tiếp tục nhận commit: cherry-pick từng lô thì được, fast-forward một "
            "branch tách ra từ 90 ngày trước thì không."
        ),
        "tradeoff": vi(
            "Write-Audit-Publish giữ hai bản dữ liệu của các ngày đang chờ công bố, và file cũ còn trên "
            "storage cho tới khi snapshot hết hạn: ở quy mô này là hàng chục tới 180 TB thêm. Công bố từng "
            "lô nghĩa là trong vài ngày, dashboard thấy một phần đã sửa, một phần chưa: cần báo trước ranh "
            "giới."
        ),
        "follow_up": vi("Bảng phía sau (tổng hợp theo tuần) đọc bảng này. Bạn backfill nó thế nào và khi nào?"),
        "spoken": vi(
            "Tôi tính lại từng lô vài ngày bằng ghi đè partition, ghi thành snapshot staged, kiểm tra rồi "
            "cherry-pick vào main. Fast-forward một branch không dùng được vì pipeline hằng ngày vẫn commit "
            "vào main. Tôi giới hạn song song để nhường tài nguyên cho pipeline, và ghi nhận trạng thái "
            "từng ngày để chạy tiếp khi lỗi."
        ),
    },
    # ===================================================================== Merger
    {
        "id": "sys-merge-or-overwrite",
        "title": vi("Cập nhật 20 nghìn thay đổi vào bảng 50 triệu khách"),
        "kind": "single",
        "node": P("merger"),
        "level": J,
        "skill": "tradeoff",
        "minutes": 2,
        "objective": vi("Chọn giữa merge và ghi đè dựa trên tỷ lệ thay đổi và khả năng tái tạo đủ phạm vi."),
        "tags": ["pattern:merger", "pattern:data-overwrite"],
        "prompt": vi(
            """
Bảng `customers` có 50 triệu dòng, không partition theo thời gian. Mỗi ngày khoảng 20 nghìn khách
đổi thông tin; nguồn xuất ra một file các dòng đã thay đổi trong ngày. Đọc lại toàn bộ 50 triệu dòng
từ database nguồn mất khoảng 2 giờ và làm chậm hệ thống bán hàng. Bạn cập nhật bảng hằng ngày thế
nào?
"""
        ),
        "hints": [
            vi("Phần thay đổi chiếm bao nhiêu phần trăm bảng?"),
            vi("Ràng buộc nào loại bỏ việc dựng lại toàn bộ bảng mỗi ngày?"),
        ],
        "options": [
            opt(
                "`MERGE` file thay đổi vào `customers` theo `customer_id`.",
                "Đúng. Chỉ chạm vào các dòng đổi: phù hợp khi thay đổi rải rác theo khóa và nhỏ so với bảng.",
            ),
            opt(
                "Đọc lại cả 50 triệu dòng từ nguồn rồi ghi đè cả bảng.",
                "Cũng chạy lại an toàn nếu dựng đủ 50 triệu dòng, nhưng ở đây mỗi ngày tốn 2 giờ và làm chậm hệ thống bán hàng. Hợp lý khi bảng nhỏ hoặc không lấy được phần thay đổi.",
            ),
            opt(
                "Append 20 nghìn dòng thay đổi vào cuối bảng.",
                "Mỗi khách sẽ có nhiều dòng; người đọc phải tự chọn bản mới nhất.",
            ),
            opt(
                "Ghi đè partition của ngày hôm nay bằng file thay đổi.",
                "Bảng không partition theo thời gian; thay đổi rơi vào khách bất kỳ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Có update không có nghĩa bắt buộc phải merge: ghi đè vẫn đúng nếu tái tạo đủ phạm vi. Merge "
            "thắng ở đây vì phần thay đổi rất nhỏ so với bảng và việc dựng lại toàn bộ bị ràng buộc chặn."
        ),
        "tradeoff": vi("Merge cần khóa duy nhất trong nguồn và để lại nhiều file nhỏ cần compaction."),
        "changes_when": vi(
            "Nếu nguồn không xuất được phần thay đổi (không có CDC hay cột cập nhật đáng tin), ghi đè cả "
            "bảng có thể là lựa chọn duy nhất đúng, dù tốn."
        ),
    },
    {
        "id": "sys-merge-balance-trap",
        "title": vi("Mọi ví được cộng tiền hai lần"),
        "kind": "single",
        "node": P("merger"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Nhận ra MERGE không tự idempotent khi biểu thức cập nhật phụ thuộc giá trị cũ, và đề xuất cách sửa."),
        "tags": ["pattern:merger", "pattern:keyed-idempotency"],
        "prompt": vi(
            """
Job cộng tiền nạp vào ví bằng:

`MERGE INTO wallets w USING top_ups t ON w.customer_id = t.customer_id WHEN MATCHED THEN UPDATE SET balance = w.balance + t.amount`

Job bị retry sau khi đã commit, và mọi ví được cộng hai lần. Đồng nghiệp nói "MERGE thì luôn
idempotent mà". Điều gì đúng?
"""
        ),
        "hints": [
            vi("Kết quả của `SET balance = ...` có phụ thuộc giá trị đang có trong bảng không?"),
            vi("Lần chạy thứ hai có cách nào biết khoản nạp nào đã được cộng?"),
            vi("`top_ups` có dòng trùng không, hay cả lô được áp hai lần?"),
        ],
        "options": [
            opt(
                "MERGE luôn idempotent, nên lỗi phải nằm ở bước đọc `top_ups`.",
                "MERGE chỉ cho cùng kết quả khi chạy lại nếu giá trị gán không phụ thuộc trạng thái trước đó của dòng đích.",
            ),
            opt(
                "Biểu thức phụ thuộc số dư cũ; cần lưu mã khoản nạp đã áp, hoặc tính số dư từ sổ giao dịch.",
                "Đúng. Cộng dồn không thể chạy lại an toàn nếu không biết khoản nạp nào đã được áp.",
            ),
            opt(
                "Thêm `DISTINCT` vào `top_ups` để loại các khoản nạp trùng.",
                "Nguồn không có dòng trùng; vấn đề là cả lô được áp hai lần.",
            ),
            opt(
                "Tăng mức isolation của transaction lên `SERIALIZABLE`.",
                "Isolation bảo vệ các transaction chạy cùng lúc, không ngăn một lần chạy lại tuần tự sau khi đã commit.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "MERGE là cơ chế ghi, còn việc chạy lại có an toàn hay không đến từ biểu thức cập nhật. Gán "
            "giá trị tuyệt đối thì an toàn; cộng dồn thì cần biết giao dịch đã áp hay chưa."
        ),
        "tradeoff": vi(
            "Lưu mã giao dịch cần thêm một bảng và phải cập nhật nó trong cùng transaction với ví; tính lại "
            "từ sổ giao dịch thì đơn giản về logic nhưng tốn hơn khi sổ lớn."
        ),
        "spoken": vi(
            "MERGE không tự idempotent; ở đây biểu thức cộng dồn phụ thuộc số dư cũ. Tôi sẽ lưu mã khoản "
            "nạp đã áp trong cùng transaction và chỉ áp mã chưa có, hoặc tính số dư từ sổ giao dịch."
        ),
    },
    {
        "id": "sys-merge-dup-source",
        "title": vi("MERGE báo lỗi vì hai thay đổi của khách 88"),
        "kind": "single",
        "node": P("merger"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 2,
        "objective": vi("Xử lý lô nguồn có nhiều thay đổi cho cùng khóa trước khi MERGE."),
        "tags": ["pattern:merger", "tool:spark"],
        "prompt": vi(
            """
Một lô CDC có hai dòng cho cùng `customer_id = 88`: đổi email lúc 10:01 và đổi số điện thoại lúc
10:03. Mỗi dòng CDC chứa toàn bộ bản ghi sau thay đổi. `MERGE ... ON customer_id` trên Iceberg báo
lỗi: một dòng đích khớp nhiều dòng nguồn. Cách sửa nào đúng?
"""
        ),
        "hints": [
            vi("Engine không biết dòng nguồn nào nên thắng. Ai biết?"),
            vi("Mỗi dòng CDC chứa cả bản ghi hay chỉ cột thay đổi?"),
            vi("Thông tin nào trong dòng CDC cho biết thứ tự ở nguồn?"),
        ],
        "options": [
            opt(
                "Trước khi merge, giữ dòng mới nhất của mỗi `customer_id` theo phiên bản ở nguồn.",
                "Đúng. Nguồn của MERGE phải duy nhất theo khóa. Vì mỗi dòng CDC chứa cả bản ghi sau thay đổi, dòng 10:03 đã có cả email lẫn số điện thoại mới.",
            ),
            opt(
                "Tắt kiểm tra một-khớp-nhiều của engine để MERGE chạy qua.",
                "Kết quả trở thành không xác định: dòng nào thắng tùy cách engine phân chia dữ liệu.",
            ),
            opt(
                "Chạy MERGE hai lần, mỗi lần chỉ một trong hai dòng.",
                "Phải tự đảm bảo thứ tự giữa hai lần chạy, và vẫn vỡ khi một lô có ba dòng cùng khóa.",
            ),
            opt(
                "Đổi sang append, rồi để người đọc tự lấy bản mới nhất.",
                "Tránh được lỗi nhưng mất bảng \"trạng thái hiện tại\", và mọi truy vấn phải tự dedupe.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Iceberg trên Spark và Delta từ chối MERGE khi một dòng đích khớp nhiều dòng nguồn, vì kết quả "
            "sẽ phụ thuộc thứ tự xử lý; Snowflake coi đó là kết quả không xác định. Dedupe theo phiên bản "
            "trong lô là bước bắt buộc."
        ),
        "tradeoff": vi("Dedupe thêm một bước window theo khóa trong lô, tốn thêm khi lô lớn."),
        "changes_when": vi(
            "Nếu dòng CDC chỉ chứa cột thay đổi (không phải cả bản ghi), lấy dòng mới nhất sẽ mất thay "
            "đổi email; khi đó phải gộp các thay đổi theo thứ tự trước khi merge."
        ),
    },
    # ===================================================================== Stateful Merger
    {
        "id": "sys-smerge-out-of-order",
        "title": vi("Đơn 1042 quay về trạng thái đang giao"),
        "kind": "single",
        "node": P("stateful-merger"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Dùng phiên bản do nguồn sinh để thay đổi đến sai thứ tự không làm lùi trạng thái."),
        "tags": ["pattern:stateful-merger", "tool:kafka"],
        "prompt": vi(
            """
Đơn 1042 đổi `status` thành `'shipping'` (LSN 500) rồi `'delivered'` (LSN 520). Producer cũ không bật
idempotence và cho phép 5 request đang bay; một lô retry đã được ghi sau lô kế tiếp, nên event LSN 500
đến **sau**. Pipeline chạy `MERGE ... WHEN MATCHED THEN UPDATE SET status = src.status`, và đơn quay
về `'shipping'`. Sửa thế nào?
"""
        ),
        "hints": [
            vi("Thông tin nào cho biết thay đổi nào xảy ra trước, bất kể nó đến lúc nào?"),
            vi("Bảng đích cần nhớ gì để từ chối một thay đổi cũ?"),
            vi("Nếu chỉ sửa producer, các nguồn sai thứ tự khác (backfill, replay) thì sao?"),
        ],
        "options": [
            opt(
                "Lưu `lsn` trong bảng đích và chỉ cập nhật `WHEN MATCHED AND src.lsn > tgt.lsn`.",
                "Đúng. Thay đổi cũ đến trễ bị bỏ qua, nên thứ tự đến không còn quan trọng, dù nguyên nhân là producer, replay hay backfill.",
            ),
            opt(
                "Sắp xếp các event theo thời điểm consumer nhận trước khi merge.",
                "Event trễ được nhận sau, nên sắp theo thời điểm nhận vẫn cho kết quả sai.",
            ),
            opt(
                "Bật idempotence cho producer và coi như đã giải quyết xong.",
                "Nên làm, nhưng chỉ bỏ được một nguồn đảo thứ tự. Replay, backfill hay một producer khác vẫn có thể đưa thay đổi cũ tới sau.",
            ),
            opt(
                "Bỏ qua event nếu `status` mới \"lùi\" so với giá trị hiện tại.",
                "Mã hóa luật nghiệp vụ vào pipeline; có trạng thái được phép lùi (hoàn hàng), nên sẽ sai ở chỗ khác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phiên bản do nguồn sinh (LSN) cho một thứ tự tin cậy, độc lập với đường đi của event. So "
            "sánh phiên bản làm cho merge chạy lại được và không phụ thuộc thứ tự đến."
        ),
        "tradeoff": vi("Thêm một cột phiên bản; delete phải giữ tombstone kèm phiên bản trong một khoảng an toàn."),
        "follow_up": vi("Đơn bị xóa (LSN 530) rồi event LSN 520 đến trễ. Thiết kế của bạn có hồi sinh đơn không?"),
        "pitfalls": [vi("Dùng `updated_at` của ứng dụng làm phiên bản khi nhiều máy chủ có đồng hồ lệch nhau.")],
    },
    {
        "id": "sys-smerge-version-source",
        "title": vi("Chọn cột để biết thay đổi nào mới hơn"),
        "kind": "single",
        "node": P("stateful-merger"),
        "level": J,
        "skill": "modeling",
        "minutes": 2,
        "objective": vi("Chọn cột phiên bản phản ánh thứ tự thay đổi ở nguồn, không phụ thuộc đường đi của event."),
        "tags": ["pattern:stateful-merger", "tool:kafka", "tool:cdc"],
        "prompt": vi(
            """
Bảng `orders_current` nhận thay đổi CDC từ PostgreSQL qua Kafka. Ba máy chủ ứng dụng cùng cập nhật
bảng `orders` ở nguồn. Bạn muốn MERGE chỉ áp một thay đổi khi nó mới hơn thay đổi đang có trong bảng
đích. So sánh theo cột nào?
"""
        ),
        "hints": [
            vi("Cột nào được sinh ra ở nơi thay đổi thực sự xảy ra, chứ không phải ở nơi nhận?"),
            vi("Ba máy chủ ứng dụng có cùng một đồng hồ không?"),
        ],
        "options": [
            opt(
                "`lsn`: vị trí trong WAL của PostgreSQL mà connector CDC ghi kèm mỗi event.",
                "Đúng. Do database nguồn sinh cho mỗi thay đổi; với cùng một dòng, thay đổi sau luôn có vị trí WAL lớn hơn, bất kể event đi đường nào.",
            ),
            opt(
                "`updated_at`: thời điểm máy chủ ứng dụng ghi vào dòng khi cập nhật đơn.",
                "Ba máy chủ có đồng hồ lệch nhau vài trăm mili giây là chuyện thường; hai cập nhật sát nhau có thể mang thứ tự ngược.",
            ),
            opt(
                "`ingested_at`: thời điểm pipeline nhận được event từ Kafka.",
                "Đây là thứ tự đến, chính là thứ có thể sai; event bị retry hay phát lại sẽ có `ingested_at` mới hơn.",
            ),
            opt(
                "Offset của message trong partition Kafka chứa event đó.",
                "Offset chỉ có thứ tự trong một partition, và một event được gửi lại nằm ở offset mới, lớn hơn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phiên bản dùng để so phải phản ánh thứ tự thay đổi ở nguồn. Mọi giá trị sinh ra trên đường đi "
            "(thời điểm nhận, offset) chỉ phản ánh thứ tự đến, thứ mà Stateful Merger đang cố không phụ thuộc vào."
        ),
        "tradeoff": vi(
            "LSN gắn bảng đích với một nguồn cụ thể: nếu sau này gộp hai database nguồn vào cùng bảng, LSN "
            "của hai bên không so sánh được với nhau."
        ),
        "changes_when": vi(
            "Nếu nguồn không có CDC, một cột `version` do database tăng trong cùng câu `UPDATE` "
            "(`SET version = version + 1`) cũng cho thứ tự tin cậy theo từng dòng."
        ),
    },
    # ===================================================================== Keyed Idempotency
    {
        "id": "sys-keyed-choose-key",
        "title": vi("Email xác nhận bị gửi hai lần cho một đơn"),
        "kind": "single",
        "node": P("keyed-idempotency"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Chọn khóa idempotency định danh sự kiện, ổn định qua mọi lần gửi lại."),
        "tags": ["pattern:keyed-idempotency", "tool:kafka"],
        "prompt": vi(
            "Consumer gửi email xác nhận cho mỗi event `order_paid`. Dịch vụ thanh toán đôi khi gửi lại "
            "event khi nó không nhận được phản hồi kịp. Chọn khóa idempotency nào?"
        ),
        "hints": [
            vi("Khi dịch vụ thanh toán gửi lại, giá trị nào giữ nguyên và giá trị nào đổi?"),
            vi("Khóa cần định danh sự kiện hay định danh lần giao?"),
        ],
        "options": [
            opt(
                "Thời điểm consumer nhận được event.",
                "Mỗi lần giao lại có thời điểm khác: không nhận ra trùng.",
            ),
            opt(
                "Offset của message trong partition Kafka.",
                "Khi dịch vụ phía trước gửi lại, cùng sự kiện được ghi ở một offset mới; offset định danh vị trí, không định danh sự kiện.",
            ),
            opt(
                "`event_id` do dịch vụ thanh toán sinh khi tạo sự kiện.",
                "Đúng. Sinh tại nguồn một lần và giữ nguyên qua mọi lần gửi lại.",
            ),
            opt(
                "Hash của toàn bộ payload của event.",
                "Payload có thể chứa trường đổi giữa các lần gửi (như `sent_at`), và hai sự kiện hợp lệ có thể giống hệt nhau.",
            ),
        ],
        "correct": [2],
        "explain": vi("Khóa idempotency phải định danh **sự kiện**, được sinh tại nơi tạo sự kiện và không đổi khi gửi lại."),
        "tradeoff": vi("Phải giữ danh sách khóa đã xử lý ít nhất bằng khoảng thời gian event có thể bị giao lại."),
        "changes_when": vi(
            "Idempotent producer của Kafka chỉ bỏ trùng những lần retry nội bộ của chính producer trong một "
            "phiên; nó không nhận ra việc ứng dụng gửi lại cùng sự kiện như một message mới."
        ),
    },
    {
        "id": "sys-keyed-atomic",
        "title": vi("Khách bị trừ tiền hai lần sau khi pod khởi động lại"),
        "kind": "single",
        "node": P("keyed-idempotency"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Nhận ra khoảng hở giữa ghi nhận khóa và thực hiện tác động ngoài, và đặt chúng vào cùng một ranh giới nguyên tử."),
        "tags": ["pattern:keyed-idempotency", "tool:kafka"],
        "prompt": vi(
            """
Consumer xử lý event `charge_requested`: (1) gọi API thanh toán để trừ tiền, (2) ghi `event_id` vào
bảng `processed_events`, (3) commit offset. Pod bị kill giữa bước 1 và 2, và sau khi khởi động lại
khách bị trừ tiền hai lần. API thanh toán nhận header `Idempotency-Key`. Cách sửa nào đúng?
"""
        ),
        "hints": [
            vi("Thử đảo thứ tự bước 1 và 2. Pod bị kill ở giữa thì sao?"),
            vi("Hai việc phải cùng thành công hoặc cùng thất bại. Chúng đang nằm ở mấy hệ thống?"),
            vi("Hệ thống nào có thể ghi nhận khóa và thực hiện trừ tiền trong cùng một bước?"),
        ],
        "options": [
            opt(
                "Đảo lại: ghi `event_id` vào `processed_events` trước, rồi mới gọi API.",
                "Pod bị kill sau khi ghi khóa mà trước khi gọi API thì tiền không bao giờ được trừ: đổi lặp thành mất.",
            ),
            opt(
                "Gửi `event_id` làm `Idempotency-Key` khi gọi API, để phía thanh toán bỏ lần trừ lặp.",
                "Đúng. Khóa và tác động nằm ở cùng một hệ thống, nên được ghi nhận cùng nhau ở đó; lần gọi lặp nhận lại kết quả của lần đầu.",
            ),
            opt(
                "Commit offset trước, rồi mới gọi API và ghi `processed_events`.",
                "Thành at-most-once: pod bị kill sau khi commit là mất event, khách không bị trừ tiền.",
            ),
            opt(
                "Tăng thời gian chờ trước khi Kubernetes kill pod lên 5 phút.",
                "Thu hẹp khả năng xảy ra, không loại bỏ khoảng hở; crash vì lý do khác vẫn rơi vào đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Ghi khóa và tác động phải thành công hoặc thất bại cùng nhau. Khi tác động nằm ở hệ thống "
            "ngoài, cách chắc chắn là chuyển khóa sang hệ thống đó để nó tự bỏ trùng."
        ),
        "tradeoff": vi(
            "Phụ thuộc vào thời gian hệ thống đích giữ khóa. Stripe giữ ít nhất 24 giờ; một event bị phát "
            "lại sau khoảng đó sẽ được coi là yêu cầu mới, nên vẫn cần `processed_events` cho replay dài hạn."
        ),
        "changes_when": vi(
            "Nếu tác động là ghi vào database của chính bạn, ghi khóa và ghi dữ liệu trong cùng một "
            "transaction là đủ."
        ),
        "follow_up": vi("API thanh toán không hỗ trợ idempotency key. Bạn làm gì?"),
    },
    # ===================================================================== Transactional Writer
    {
        "id": "sys-tx-not-idempotent",
        "title": vi("Bảng Delta có transaction mà dữ liệu vẫn trùng"),
        "kind": "single",
        "node": P("transactional-writer"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Phân biệt tính nguyên tử của commit với tính idempotent của lần ghi."),
        "tags": ["pattern:transactional-writer", "tool:delta", "tool:airflow"],
        "prompt": vi(
            "Job append kết quả mỗi ngày vào bảng Delta `transactions` trong một commit. Commit thành "
            "công, nhưng task Airflow bị timeout trước khi nhận phản hồi và được retry: dữ liệu bị nhân "
            "đôi. Đồng nghiệp hỏi: \"Delta có transaction mà, sao vẫn trùng?\" Câu trả lời đúng?"
        ),
        "hints": [
            vi("Lần retry có phải là một commit hợp lệ không?"),
            vi("Transaction đảm bảo điều gì cho người đọc? Nó có biết lần ghi này đã xảy ra chưa?"),
            vi("Delta cần thông tin gì để nhận ra hai lần ghi là một?"),
        ],
        "options": [
            opt(
                "Transaction chống đọc dở dang, không chống ghi lặp; cần thêm `txnAppId`/`txnVersion` hoặc đổi cách ghi.",
                "Đúng. Nguyên tử và idempotent là hai tính chất khác nhau. Delta bỏ qua lần ghi có cùng `txnAppId` và `txnVersion` đã thấy; ghi đè hay merge cũng làm lần chạy lại an toàn.",
            ),
            opt(
                "Delta bị lỗi commit trùng; nên chuyển bảng sang Parquet thường.",
                "Parquet thường còn kém hơn: mất luôn tính nguyên tử, mà append vẫn bị lặp.",
            ),
            opt(
                "Tắt retry của task trong Airflow để không có lần ghi thứ hai.",
                "Mất tự phục hồi khi lỗi tạm thời, và người vận hành chạy lại bằng tay vẫn trùng.",
            ),
            opt(
                "Tăng timeout của task để nó luôn kịp nhận phản hồi commit.",
                "Giảm xác suất, không loại bỏ: timeout hay mất kết nối vẫn có thể xảy ra sau commit.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Transactional Writer giải bài toán đọc dở dang. Chống lặp cần một định danh cho lần ghi, "
            "hoặc một cách ghi mà chạy lại cho cùng kết quả."
        ),
        "tradeoff": vi(
            "`txnVersion` phải ổn định giữa các lần retry và tăng dần (ví dụ suy ra từ ngày chạy hoặc batch "
            "id), không phải số ngẫu nhiên mỗi lần. Đổi checkpoint của stream thì phải đổi `txnAppId`."
        ),
    },
    {
        "id": "sys-tx-half-visible",
        "title": vi("Truy vấn thiếu 40% tổng tiền trong lúc job ghi"),
        "kind": "single",
        "node": P("transactional-writer"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Nhận ra lỗi đọc dở dang khi các file của một lần ghi hiện ra lần lượt, và chọn cơ chế commit."),
        "tags": ["pattern:transactional-writer", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
Job Spark ghi kết quả mỗi giờ vào thư mục Parquet của bảng `transactions` trên S3 bằng 200 task, mỗi
task một file. Một truy vấn Trino chạy đúng lúc job đang ghi trả về tổng tiền thấp hơn thực tế khoảng
40%. Chạy lại truy vấn sau khi job xong thì số đúng. Cách sửa nào loại bỏ được lỗi này?
"""
        ),
        "hints": [
            vi("Truy vấn thấy bao nhiêu trong 200 file tại thời điểm nó liệt kê thư mục?"),
            vi("Cần cơ chế nào để 200 file hiện ra cùng một lúc?"),
        ],
        "options": [
            opt(
                "Chuyển bảng sang Iceberg hoặc Delta, để cả 200 file hiện ra trong một commit.",
                "Đúng. File được ghi trước nhưng chỉ được bảng tham chiếu khi commit; truy vấn thấy toàn bộ lần ghi hoặc không thấy gì.",
            ),
            opt(
                "Thêm executor để job ghi xong 200 file trong vài giây thay vì vài phút.",
                "Thu hẹp cửa sổ, không loại bỏ nó; truy vấn rơi vào vài giây đó vẫn thấy một phần.",
            ),
            opt(
                "Ghi file `_SUCCESS` khi xong và nhắc người viết truy vấn kiểm tra file đó trước.",
                "Chỉ có tác dụng với ai tự kiểm tra; Trino liệt kê thư mục và đọc mọi file Parquet nó thấy.",
            ),
            opt(
                "Bật lock của Hive metastore trong lúc ghi để truy vấn phải chờ job xong.",
                "Chỉ chặn được engine tôn trọng lock đó, và biến lần ghi thành thời gian người đọc phải chờ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Trên một thư mục Parquet, mỗi file hiện ra ngay khi task của nó xong, nên người đọc có thể thấy "
            "một lần ghi chưa hoàn tất. Table format như Iceberg hay Delta tách việc ghi file khỏi việc công "
            "bố: chỉ commit mới làm file xuất hiện, và commit là một thao tác duy nhất."
        ),
        "tradeoff": vi(
            "Commit không chống ghi lặp: nếu job bị retry sau khi đã commit, append vẫn thêm dữ liệu hai lần. "
            "Job chết trước commit để lại file mồ côi cần job dọn dẹp."
        ),
        "changes_when": vi(
            "Nếu chưa đổi được table format, có thể ghi ra thư mục mới cho mỗi lần chạy rồi đổi location "
            "của partition (Fast Metadata Cleaner, Proxy)."
        ),
    },
    # ===================================================================== Proxy
    {
        "id": "sys-proxy-swap",
        "title": vi("Dashboard đọc phải bảng trống một nửa lúc nửa đêm"),
        "kind": "single",
        "node": P("proxy"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Dùng dữ liệu bất biến cộng một lớp trỏ để người đọc luôn thấy một bản hoàn chỉnh."),
        "tags": ["pattern:proxy"],
        "prompt": vi(
            "Bảng `leaderboard` được xóa và dựng lại từ đầu mỗi đêm, mất 40 phút. Trong lúc dựng, dashboard "
            "đọc phải bảng trống một nửa. Cách nào để người đọc luôn thấy bản hoàn chỉnh?"
        ),
        "hints": [
            vi("Vấn đề nằm ở 40 phút ghi, hay ở chỗ người đọc đọc đúng bảng đang được ghi?"),
            vi("Có cách nào để việc công bố chỉ mất một bước?"),
        ],
        "options": [
            opt(
                "Dựng vào `leaderboard_20261115`, kiểm tra xong thì đổi view `leaderboard` trỏ sang.",
                "Đúng. Người đọc luôn thấy một bản hoàn chỉnh; lỗi thì trỏ view về bản hôm trước.",
            ),
            opt(
                "Tối ưu job dựng lại để rút thời gian xuống còn 10 phút.",
                "Thu hẹp cửa sổ, không loại bỏ nó; job chết giữa chừng vẫn để lại bảng dở.",
            ),
            opt(
                "Đặt lịch chạy lúc 3 giờ sáng, khi gần như không ai xem dashboard.",
                "Không loại bỏ cửa sổ, và job có thể chạy trễ hoặc lỗi kéo sang giờ làm việc.",
            ),
            opt(
                "Thêm `DISTINCT` vào truy vấn của dashboard đọc `leaderboard`.",
                "Vấn đề là thiếu dữ liệu trong lúc dựng, không phải dữ liệu trùng.",
            ),
        ],
        "correct": [0],
        "explain": vi("Dữ liệu bất biến cộng một lớp trỏ: mỗi lần chạy tạo bản mới, công bố và quay lại chỉ là đổi chỗ trỏ."),
        "tradeoff": vi("Giữ ít nhất hai bản cùng lúc, cần job dọn các bản cũ, và mọi người đọc phải đi qua view."),
    },
    {
        "id": "sys-proxy-cleanup",
        "title": vi("Báo cáo lỗi vì bảng cũ bị xóa giữa chừng"),
        "kind": "single",
        "node": P("proxy"),
        "level": M,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Thiết kế chính sách dọn bản cũ cho Proxy sao cho không phá truy vấn đang chạy và không xóa bản đang được trỏ tới."),
        "tags": ["pattern:proxy"],
        "prompt": vi(
            """
Mỗi đêm job dựng `leaderboard_<ngày>` rồi đổi view `leaderboard` sang bản mới. Job dọn dẹp chạy
ngay sau đó và xóa mọi bản không phải bản mới nhất. Đêm qua, một báo cáo bắt đầu lúc 01:50 đọc bản
`leaderboard_20261114`; lúc 02:05 view được đổi và bản 14/11 bị xóa, báo cáo lỗi vì file đã mất. Một
tuần trước, job dựng lỗi hai đêm liền và view vẫn trỏ vào bản cũ. Chính sách dọn nào đúng?
"""
        ),
        "hints": [
            vi("Báo cáo bắt đầu trước khi view đổi. Nó đang đọc bản nào?"),
            vi("Khi job dựng lỗi nhiều đêm, bản mà view đang trỏ tới bao nhiêu tuổi?"),
            vi("Ngoài truy vấn đang chạy, bạn còn cần bản cũ cho việc gì?"),
        ],
        "options": [
            opt(
                "Xóa bản cũ hơn 1 ngày, tính theo ngày trong tên bảng.",
                "Khi job dựng lỗi hai đêm, view vẫn trỏ vào một bản hơn 1 ngày tuổi: chính sách này xóa luôn bản đang được đọc.",
            ),
            opt(
                "Giữ bản view đang trỏ và K bản trước; chỉ xóa bản đã thôi được trỏ lâu hơn truy vấn dài nhất.",
                "Đúng. Không bao giờ xóa bản đang được trỏ, truy vấn bắt đầu trước khi đổi view có đủ thời gian chạy xong, và K bản trước là đường quay lại khi bản mới sai.",
            ),
            opt(
                "Không xóa bản nào, vì dung lượng lưu trữ rẻ hơn rủi ro mất dữ liệu.",
                "Tránh được lỗi nhưng dung lượng tăng mãi, và danh sách bảng cũ làm người khác đọc nhầm bản trực tiếp.",
            ),
            opt(
                "Giữ nguyên lịch dọn, nhưng cho báo cáo tự retry khi gặp lỗi mất file.",
                "Báo cáo 15 phút tuổi phải chạy lại từ đầu, và không giải quyết việc xóa bản đang được view trỏ tới.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Báo cáo bắt đầu trước khi view đổi vẫn đang đọc bản cũ, như lỗi đêm qua cho thấy. Vì vậy bản cũ "
            "chỉ được xóa khi nó đã thôi được trỏ tới lâu hơn truy vấn dài nhất. Chính sách phải dựa trên "
            "\"view đang trỏ vào đâu\", không dựa trên tuổi của bản, vì job dựng có thể lỗi nhiều ngày."
        ),
        "tradeoff": vi(
            "Giữ K bản trước tốn dung lượng gấp K lần; đổi lại quay về bản cũ chỉ là một lần đổi view. Cần "
            "biết thời gian truy vấn dài nhất, nên phải đo, không đoán."
        ),
        "follow_up": vi("Làm sao để không ai đọc thẳng `leaderboard_20261114` mà bỏ qua view?"),
        "pitfalls": [
            vi("Dọn theo tuổi của bản thay vì theo việc nó còn được trỏ tới hay không."),
        ],
    },
]
