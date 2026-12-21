"""System Design content (spec 067): the Security family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:security"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Security"),
        "summary": bilingual(
            "Thiết kế vòng đời dữ liệu, quyền truy cập, bảo vệ bản chia sẻ và danh tính kết nối.",
            "Design data lifecycles, access boundaries, protected releases, and connection identities.",
        ),
        "reading": bilingual(
            """## Khi dữ liệu đúng vẫn gây sự cố

Ngày 15/11/2026, giả sử một nền tảng bán lẻ nhận yêu cầu xóa thông tin liên hệ của khách hàng. Đội vận hành xóa một dòng hồ sơ nhưng ba bản xuất vẫn chứa email cũ. Cùng ngày, báo cáo của một chi nhánh hiện đơn của chi nhánh khác vì tài khoản truy vấn có quyền rộng hơn giao diện. Hai lỗi không liên quan đến phép tính doanh thu. Chúng xuất hiện vì thiết kế chưa xác định dữ liệu nào được giữ, ai được đọc, và thông tin nào có thể đi qua từng ranh giới.

## Chọn theo mục tiêu bảo vệ

Với yêu cầu xóa, Vertical Partitioner tách các thuộc tính nhận dạng khỏi dữ liệu nghiệp vụ ngay khi ghi. Nếu dữ liệu cũ đã nằm trong nhiều partition và chưa thể đổi schema, In-Place Overwriter sửa hoặc loại bỏ bản ghi tại vị trí hiện tại. Cả hai cần kiểm tra bản sao, lịch sử và khả năng dữ liệu xuất hiện lại khi replay. Một truy vấn không còn thấy dữ liệu không đồng nghĩa mọi bản sao đã bị hủy.

Khi dữ liệu vẫn phải tồn tại nhưng mỗi người chỉ được đọc một phần, Fine-Grained Accessor đưa điều kiện truy cập xuống nơi thực thi quyền: dòng, cột hoặc tài nguyên. Nếu nguy cơ nằm ở dữ liệu bị lấy từ thiết bị lưu trữ hay đường truyền, Encryptor bảo vệ bằng mã hóa. Quyền giải mã vẫn là một quyền cần quản lý.

Khi giao dữ liệu cho đối tác, hãy bắt đầu từ nhu cầu phân tích. Nếu chỉ cần xu hướng theo nhóm, Anonymizer giảm thông tin có thể liên hệ với cá nhân và đánh giá rủi ro còn lại. Nếu cần nối các sự kiện của cùng khách hàng, Pseudo-Anonymizer giữ một mã thay thế ổn định trong phạm vi đã định. Không gọi tập dữ liệu còn liên kết được là vô danh tuyệt đối.

Cuối cùng, nếu hệ thống đích bắt buộc dùng mật khẩu hoặc API key, Secrets Pointer tham chiếu secret và lấy giá trị lúc chạy. Nếu đích hỗ trợ danh tính của ứng dụng, Secretless Connector tránh quản lý credential dài hạn trong mã nguồn. Hai lựa chọn đều cần quyền tối thiểu và quan sát lỗi xác thực.

Security nối với Storage ở vòng đời file và với Observability ở bằng chứng thực thi. Error Management và Idempotency giúp tránh đưa dữ liệu đã xóa trở lại khi phục hồi.""",
            """## Correct results can still be unsafe

Imagine a retail platform on November 15, 2026. A customer asks for their contact details to be removed. Operations deletes the profile, yet three exported datasets still contain the old email address. On the same day, a branch dashboard reveals another branch's orders because its database account has broader access than the interface suggests. Neither incident is an arithmetic error. Both expose a missing boundary in the architecture: what may be retained, who may retrieve it, and what may cross into another environment.

## Choose by the protection objective

Start with removal. Vertical Partitioner separates identifying attributes from business facts before writing them, reducing the amount that must be changed later. In-Place Overwriter is useful when a legacy layout cannot be redesigned and existing records must be repaired or removed. Both require a lifecycle for copies and historical versions, plus a way to prevent replay from restoring erased attributes. Query invisibility and physical destruction are different milestones.

When the information must remain available but users should see different subsets, Fine-Grained Accessor enforces the boundary at the resource that serves the data. For relational data, this can be a row or a column; for cloud storage, it can be an object or a namespace. Encryptor addresses a different exposure path: obtaining stored bytes or intercepting transmission. Decryption authority remains an access-control decision.

For external sharing, first establish what the recipient actually needs to compute. Anonymizer reduces identifying information and assesses the residual disclosure risk. A release of group statistics may be preferable to individual records. If longitudinal analysis requires a stable link between a customer's events, Pseudo-Anonymizer preserves that link through a replacement identifier. Linkability is useful, but it prevents a blanket claim that the dataset is anonymous.

Finally, consider how a job authenticates. Secrets Pointer is appropriate when a destination still requires a password or API key. The code refers to the secret rather than storing its value. Secretless Connector uses an application identity where the destination supports it, avoiding application-managed long-lived credentials. Neither removes the need for least privilege and authentication monitoring.

Security therefore continues into Storage, which determines the lifetime of physical copies, and Observability, which supplies evidence of enforcement. Error Management and Idempotency become essential when recovering jobs without bringing removed information back.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Xóa dữ liệu", "Data Removal"),
                "items": ["vertical-partitioner", "in-place-overwriter"],
            },
            {
                "label": bilingual("Quyền truy cập", "Access Control"),
                "items": ["fine-grained-accessor"],
            },
            {
                "label": bilingual("Bảo vệ và chia sẻ", "Data Protection"),
                "items": ["encryptor", "anonymizer", "pseudo-anonymizer"],
            },
            {
                "label": bilingual("Xác thực kết nối", "Connectivity"),
                "items": ["secrets-pointer", "secretless-connector"],
            },
        ],
        "sources": [
            {
                "title": "PostgreSQL 16 — DELETE",
                "url": "https://www.postgresql.org/docs/16/sql-delete.html",
                "note": "DELETE theo điều kiện WHERE; không phải chứng nhận xóa vật lý.",
            },
            {
                "title": "Iceberg 1.9.0 — Maintenance",
                "url": "https://iceberg.apache.org/docs/1.9.0/maintenance/",
                "note": "Snapshot, time travel, expire snapshots và file không còn được tham chiếu.",
            },
            {
                "title": "PostgreSQL 16 — Row Security Policies",
                "url": "https://www.postgresql.org/docs/16/ddl-rowsecurity.html",
                "note": "RLS mặc định chưa bật, default deny khi bật mà không có policy; owner/superuser/BYPASSRLS.",
            },
            {
                "title": "Amazon S3 — Using server-side encryption with AWS KMS keys",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html",
                "note": "SSE-S3 mặc định cho upload mới; PutObject cần GenerateDataKey, download cần Decrypt khi dùng "
                "SSE-KMS.",
            },
            {
                "title": "NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance",
                "url": "https://csrc.nist.gov/pubs/sp/800/188/final",
                "note": "Đánh giá rủi ro tái nhận dạng, quasi-identifiers, mô hình chia sẻ và giới hạn masking.",
            },
            {
                "title": "AWS Secrets Manager — GetSecretValue",
                "url": "https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html",
                "note": "Trả về secret value; AWSCURRENT mặc định; quyền GetSecretValue và Decrypt cho customer-managed "
                "key.",
            },
            {
                "title": "AWS IAM — Use an IAM role for applications on EC2",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html",
                "note": "IAM role cung cấp credentials tạm thời thay vì cấp access key dài hạn.",
            },
        ],
    },
    {
        "id": P("vertical-partitioner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Vertical Partitioner"),
        "summary": bilingual(
            "Tách dữ liệu nhận dạng để thu hẹp phạm vi xóa.",
            "Separate identifying attributes to reduce the scope of removal.",
        ),
        "reading": bilingual(
            """## Một yêu cầu xóa chạm vào cả lịch sử

Giả sử ngày 15/11/2026, bảng `order_history` trong PostgreSQL 16 có 20 triệu đơn của một triệu khách hàng. Mỗi dòng lưu `order_id`, `customer_key`, `amount`, `email`, `phone`. Khách `c17` có 240 đơn. Chính sách nội bộ cho phép giữ số tiền và mã đơn để đối soát nhưng yêu cầu loại bỏ email và số điện thoại trong 24 giờ. Nhóm vẫn cần giữ nguyên 240 dòng nghiệp vụ. Nếu hai thuộc tính liên hệ được chép vào từng đơn, mỗi yêu cầu phải tìm và sửa tất cả vị trí đã lưu chúng. Chi phí không chỉ là cập nhật 240 dòng; đội còn phải tìm nơi các dòng đó đã được sao chép.

## Chuyển ranh giới xóa về hồ sơ

Trong thiết kế mới, `order_fact` chỉ giữ thông tin đơn và `customer_key` ngẫu nhiên, còn `customer_private` giữ khóa, email và số điện thoại, một dòng trên mỗi khách. Lớp đọc có quyền phù hợp nối hai bảng bằng khóa. Báo cáo doanh thu không cần phép nối. Khi có yêu cầu của `c17`, tác vụ xóa hồ sơ và giữ nguyên fact. Từ 240 lần xuất hiện của mỗi thuộc tính trực tiếp ở bảng nghiệp vụ, phạm vi dữ liệu hiện hành cần sửa thu về một dòng hồ sơ. Đây là số vị trí logic, không phải cam kết chỉ một trang đĩa bị thay đổi.

::fig security-vertical-split

Trong cùng database, có thể ghi dấu yêu cầu và xóa hồ sơ trong một transaction. Giả sử `erasure_registry` đã có khóa chính `customer_key`; tất cả writer phải tuân thủ một giao thức đồng bộ theo khách để không ghi lại hồ sơ sau khi xóa. Đoạn sau minh họa phần công bố của giao thức, không tự triển khai khóa giữa các writer.

```sql
BEGIN;
INSERT INTO erasure_registry(customer_key) VALUES ('c17')
ON CONFLICT (customer_key) DO NOTHING;
DELETE FROM customer_private WHERE customer_key = 'c17';
COMMIT;
```

## Điều kiện để giữ fact

Khóa nối không được là email, số điện thoại hay giá trị dễ suy ra trực tiếp từ chúng. Cũng cần đánh giá các thuộc tính còn lại như địa chỉ giao, thời điểm giao dịch và khả năng nối với hệ thống khác. Trong ví dụ, chính sách cho phép giữ fact đã đánh giá riêng; không suy ra rằng khóa thay thế làm cho fact trở thành dữ liệu vô danh. Nếu phải giữ lịch sử thay đổi email, một dòng trên mỗi khách không còn là grain phù hợp. Cần xóa mọi phiên bản hồ sơ theo cùng phạm vi.

Transaction PostgreSQL không kéo theo việc xóa trên lake, cache hoặc file xuất. Raw chưa tách cũng cần kế hoạch riêng. Đánh dấu hoàn tất phải dựa vào danh mục bản sao, trạng thái phục hồi và thời hạn lưu backup, không chỉ số dòng trả về từ câu DELETE. PostgreSQL giữ phiên bản tuple cũ cho MVCC và VACUUM thu hồi không gian; không xem VACUUM là bằng chứng hủy mọi byte trên thiết bị.

## Hỏng ra sao khi replay

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 09:00 | Xóa hồ sơ `c17` và commit | Không còn email trong lần đọc mới |
| 09:10 | Job nạp lại bản raw cũ, không kiểm tra sổ xóa | Hồ sơ cũ xuất hiện lại |
| 09:20 | Kiểm tra khóa đã xóa trước khi nạp theo giao thức | Fact vẫn đủ 240 đơn, hồ sơ không tái xuất hiện |

## Chi phí và lựa chọn khác

Việc tách bảng khiến nghiệp vụ cần thông tin liên hệ phải nối thêm và đòi hỏi kiểm soát quyền trên cả hai phía. Với hệ thống cũ chưa thể thay schema, In-Place Overwriter có thể là bước trước mắt. Nếu mục tiêu thực sự là ngăn đọc chứ chưa được phép xóa, Fine-Grained Accessor phù hợp hơn. Xóa hồ sơ là quyết định về vòng đời, không phải chỉ tối ưu độ rộng của bảng.""",
            """## One removal request reaches the entire history

Suppose that on November 15, 2026, a retailer keeps twenty million orders for one million customers in a PostgreSQL 16 table named `order_history`. Every record contains `order_id`, `customer_key`, `amount`, `email`, and `phone`. Customer `c17` has 240 orders. An internal retention policy permits the company to retain amounts and order identifiers for reconciliation, but requires contact details to be removed within twenty-four hours. All 240 business records must remain. In the original layout, contact details have been copied into each order. Removal therefore touches many logical occurrences of the same information, and the investigation must also cover copies outside the table.

## Make the profile the removal boundary

The revised model stores order information and a randomly assigned `customer_key` in `order_fact`. A separate `customer_private` table contains one record per customer, holding the key, email, and phone number. Authorized applications may join the tables when they need contact information. Revenue calculations have no reason to do so. Removing the current profile for `c17` now affects one logical record rather than 240 repetitions of each contact attribute. This is a reduction in the logical removal scope, not a promise that only one physical database page changes.

::fig security-vertical-split

If both the profile and the removal register are in the same database, their publication can be grouped into a transaction. Assume that `erasure_registry.customer_key` is unique and that every writer follows a per-customer coordination protocol. The following statement group represents the publication stage; it does not implement that coordination mechanism by itself.

```sql
BEGIN;
INSERT INTO erasure_registry(customer_key) VALUES ('c17')
ON CONFLICT (customer_key) DO NOTHING;
DELETE FROM customer_private WHERE customer_key = 'c17';
COMMIT;
```

A replay must honor the register, including when an old source record arrives concurrently with removal. Otherwise a successful deletion can be undone by a later write.

## Establish what may remain

The join key must not simply be an email address, a telephone number, or another directly recoverable identifier. The remaining order attributes must also be assessed in context: transaction times, delivery information, and other datasets might allow a customer to be identified. The example assumes a separate retention decision permitting the remaining facts; replacing an identifier does not prove anonymity. If historical contact versions are required before removal, the private table will contain more than one row per customer, and the removal scope must include every applicable version.

The transaction has a database boundary. It cannot remove exported objects, independent caches, or unsplit raw records elsewhere. Completion evidence must account for these destinations and the backup and restore policy. PostgreSQL also retains obsolete tuple versions for MVCC purposes; vacuuming reclaims space but should not be treated as proof of physical media sanitization.

## Failure during a replay

| Time | State | Reader observes |
|---|---|---|
| 09:00 | Profile deletion commits | New reads have no contact details |
| 09:10 | Old raw input is replayed without checking the register | The old profile returns |
| 09:20 | Coordinated ingestion honors the register | All 240 orders remain, without the restored profile |

## Costs and alternatives

The narrower removal boundary comes with a join for workloads that legitimately require contact attributes, and an additional access boundary to operate. A legacy table that cannot be redesigned is a candidate for In-Place Overwriter. If retention is mandatory and the immediate goal is restricting reads, Fine-Grained Accessor addresses that objective instead. Unlike a storage-oriented vertical split, the primary success metric here is the removal lifecycle, including what happens when previously captured input is processed again.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — DELETE",
                "url": "https://www.postgresql.org/docs/16/sql-delete.html",
                "note": "DELETE theo điều kiện WHERE; không phải chứng nhận xóa vật lý.",
            },
            {
                "title": "PostgreSQL 16 — Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Transaction gộp thay đổi trong một database; không bao phủ kho độc lập.",
            },
            {
                "title": "PostgreSQL 16 — Routine Vacuuming",
                "url": "https://www.postgresql.org/docs/16/routine-vacuuming.html",
                "note": "Phiên bản tuple cũ và thu hồi không gian bằng VACUUM.",
            },
            {
                "title": "PostgreSQL 16 — INSERT",
                "url": "https://www.postgresql.org/docs/16/sql-insert.html",
                "note": "ON CONFLICT DO NOTHING and conflict target.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Unique constraints and primary keys; use NOT NULL for identifiers.",
            },
        ],
    },
    {
        "id": P("in-place-overwriter"),
        "kind": "pattern",
        "group": G,
        "title": vi("In-Place Overwriter"),
        "summary": bilingual(
            "Loại bỏ dữ liệu ngay trên cấu trúc hiện có và xử lý lịch sử lưu trữ.",
            "Remove data in its existing layout and account for retained history.",
        ),
        "reading": bilingual(
            """## Xóa 18 dòng trong kho cũ

Ngày 15/11/2026, giả sử `support_events` là bảng Iceberg 1.9.0 trên S3, đọc bằng Spark 3.5. Bảng có 90 partition theo ngày, mỗi ngày khoảng 5 GB. Khách `c42` xuất hiện trong 18 dòng trải trên sáu ngày; mỗi dòng có `event_id`, `customer_id`, `event_date`, `message`. Chính sách nội bộ yêu cầu loại bỏ cả 18 sự kiện, giữ nguyên những sự kiện khác. Không thể đổi schema trong tháng này. Một câu lệnh xóa cả sáu ngày sẽ làm mất dữ liệu của người khác. Còn việc tạo một bảng mới rồi chuyển mọi ứng dụng sang bảng đó vượt quá thời gian triển khai cho phép.

## Sửa đúng tập bản ghi

In-Place Overwriter giữ nguyên giao diện bảng và thay đổi phạm vi dữ liệu được tham chiếu bởi phiên bản hiện hành. Với Spark đã cấu hình Iceberg catalog và extensions, có thể thực hiện xóa theo predicate. Không cần giả định rằng mỗi dòng nằm trong một file riêng. Một file có thể chứa nhiều khách; cách sửa vật lý phụ thuộc chế độ ghi. Trong ví dụ, nhóm dùng `write.delete.mode=copy-on-write` (mặc định của Iceberg 1.9.0; merge-on-read chỉ có với format v2) cho thao tác xóa; chỉ các file chứa dữ liệu cần sửa mới là ứng viên rewrite nếu không thể loại bỏ bằng metadata.

```sql
DELETE FROM lake.ops.support_events
WHERE customer_id = 'c42';
```

::fig security-overwrite-history

Snapshot S10 trước khi xóa còn 18 dòng. Sau commit, snapshot S11 không còn chúng. Các dòng của khách khác vẫn phải xuất hiện; nếu đếm trước xóa là N, sau xóa phải là N − 18 trong kịch bản không có ghi đồng thời. Với writer đang hoạt động, phép so sánh phải dùng snapshot và tập thay đổi được xác định rõ. Nếu dữ liệu nằm ngoài sáu ngày đã phát hiện, không được giới hạn predicate vào sáu ngày chỉ dựa trên một phép tìm kiếm chưa đầy đủ.

## Hai mốc hoàn tất khác nhau

S11 không còn dòng của `c42` không có nghĩa file chứa chúng đã biến mất. S10 còn hợp lệ có thể phục vụ time travel; snapshot giữ lại có thể tiếp tục tham chiếu file cũ. Nhóm phải xác định khi nào được bỏ lịch sử, kiểm tra mọi tham chiếu cần giữ và chạy bảo trì phù hợp. Sau đó phải xác minh kết quả trên kho vật lý. Nếu bucket bật S3 Versioning, xóa object không chỉ định version có thể tạo delete marker trong khi phiên bản cũ còn tồn tại. Backup, file xuất và các bảng dẫn xuất là những phạm vi khác của quy trình.

Trong giả định chính sách cho phép giữ lịch sử bảy ngày ở vùng hạn chế, có thể ghi trạng thái `logical_removed` ngay và trạng thái `purged` chỉ sau khi xác minh đủ phạm vi. Nếu chính sách đòi hủy mọi bản sao trong 24 giờ thì thời hạn bảy ngày không đáp ứng được; cần đổi chính sách lưu hoặc thiết kế khác trước khi hứa SLA.

## Hỏng ra sao khi kết luận quá sớm

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | S10 đang được dùng | 18 dòng của `c42` |
| 08:05 | S11 commit, S10 còn giữ | Truy vấn mới không thấy, đọc S10 vẫn thấy |
| 08:10 | Báo đã hủy mọi bản sao | Người được quyền đọc lịch sử vẫn có thể thấy |

## Giới hạn và đánh đổi

Iceberg có thể xóa ở lớp metadata nếu predicate khớp toàn bộ partition; điều này không đồng nghĩa hủy file ngay. Không lấy số byte đã xóa suy từ 18 dòng, vì lượng I/O phụ thuộc file và chế độ ghi. Với yêu cầu xóa thường xuyên, Vertical Partitioner giảm lặp thông tin ngay từ lúc nạp. Trong cả hai trường hợp, replay nguồn cũ cần kiểm tra yêu cầu xóa để không hồi sinh dữ liệu.""",
            """## Eighteen records in a legacy table

Consider an Iceberg 1.9.0 table called `support_events`, queried through Spark 3.5 on November 15, 2026. It contains ninety daily partitions of approximately five gigabytes each on S3. Customer `c42` appears in eighteen records across six days. Each row contains `event_id`, `customer_id`, `event_date`, and `message`. The internal removal policy requires those eighteen events to disappear while preserving every other customer's events. A schema redesign cannot be deployed this month. Dropping all six affected daily partitions would destroy unrelated records; migrating all readers to a replacement table is outside the delivery window.

## Change the existing table, not its public identity

In-Place Overwriter preserves the table interface while changing the data represented by the current version. Assume that Spark has a configured Iceberg catalog and the Iceberg extensions required for row-level SQL operations. The job can issue a predicate-based deletion. A physical file may contain records belonging to many customers, so the size of the modification is not simply the size of eighteen records. For this example the table uses `write.delete.mode=copy-on-write` (the Iceberg 1.9.0 default; merge-on-read is limited to format v2): files containing matching rows are candidates for rewrite unless the removal can be represented entirely in metadata.

```sql
DELETE FROM lake.ops.support_events
WHERE customer_id = 'c42';
```

::fig security-overwrite-history

Snapshot S10 still contains the eighteen events. After publication, the current snapshot S11 no longer contains them. All unrelated events remain visible. With no other writes, a total of N records before deletion becomes N minus eighteen afterward. If writers are active, reconciliation must instead compare a defined pair of snapshots and account for legitimate intervening changes. The discovered six dates should not be used as an exclusive filter unless the discovery process covers the complete intended input.

## Distinguish two completion milestones

A successful current-version deletion is not evidence of destruction of old files. Snapshot S10 can still support time travel while retained, and other valid snapshots may reference the same files. The removal process must establish which historical references can be retired and perform appropriate maintenance. Physical verification is a separate stage. In a versioned S3 bucket, deleting an object without a version identifier may leave a delete marker while previous versions remain. Exports, backups, and downstream tables are additional retention domains that need their own evidence.

Assume that the example's policy permits seven days of restricted historical retention. Operations can mark `logical_removed` as soon as the current table is corrected, and only mark `purged` after all applicable copies have been checked. If the policy instead requires all copies to be destroyed within twenty-four hours, seven-day retention does not meet that requirement. The architecture and retention policy must be reconciled before promising that deadline.

## How a premature completion report fails

| Time | State | Reader observes |
|---|---|---|
| 08:00 | S10 is current | Eighteen events for c42 |
| 08:05 | S11 commits; S10 is retained | New query is clean; S10 still contains the events |
| 08:10 | Job reports every copy destroyed | Authorized historical access may still expose the events |

## Costs and when to redesign

Iceberg may perform a metadata-only removal when the predicate covers complete partitions. This is not equivalent to immediate physical file destruction. The actual I/O depends on file layout and configured write mode, so eighteen deleted rows do not establish a byte-level cost. For frequent contact-information removal, Vertical Partitioner may reduce repetition at ingestion time. Either approach also needs replay controls: a later ingestion of old input must not recreate data that was removed.""",
        ),
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Spark Writes",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-writes/",
                "note": "DELETE theo predicate, metadata-only cho partition khớp đầy đủ; row-level cần extensions.",
            },
            {
                "title": "Iceberg 1.9.0 — Maintenance",
                "url": "https://iceberg.apache.org/docs/1.9.0/maintenance/",
                "note": "Snapshot, time travel, expire snapshots và file không còn được tham chiếu.",
            },
            {
                "title": "Amazon S3 — S3 Versioning",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html",
                "note": "Delete marker và phiên bản object cũ trong bucket versioned.",
            },
            {
                "title": "Iceberg 1.9.0 — Configuration",
                "url": "https://iceberg.apache.org/docs/1.9.0/configuration/",
                "note": "write.delete.mode defaults to copy-on-write; merge-on-read supported for v2 only.",
            },
            {
                "title": "Amazon S3 — Deleting object versions",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html",
                "note": "Delete without version ID in versioned bucket adds a delete marker; noncurrent version expiration "
                "is separate.",
            },
        ],
    },
    {
        "id": P("fine-grained-accessor"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fine-Grained Accessor"),
        "summary": bilingual(
            "Áp quyền theo dòng, cột và tài nguyên tại ranh giới đọc.",
            "Enforce scoped permissions at the data access boundary.",
        ),
        "reading": bilingual(
            """## Dashboard lọc đúng nhưng tài khoản đọc sai

Giả sử ngày 15/11/2026, PostgreSQL 16 phục vụ bảng `branch_orders` có 600.000 dòng, chia đều ba chi nhánh `north`, `central`, `south`. Analyst miền Bắc được xem 200.000 dòng của mình và các cột `order_id`, `branch_id`, `amount`, nhưng không được xem `email`. Dashboard thêm điều kiện `branch_id = 'north'` vào câu truy vấn. Một công cụ xuất báo cáo khác dùng cùng tài khoản database, bỏ điều kiện và trả dữ liệu ngoài chi nhánh. Lỗi ở đây là ranh giới quyền nằm trong một giao diện có thể bị bỏ qua.

## Đưa quy tắc đến nơi thực thi

Fine-Grained Accessor xác định quyền theo đối tượng được truy cập thay vì chỉ cấp quyền vào cả hệ thống. Với PostgreSQL, có thể phối hợp column privilege và row-level security (RLS). Ví dụ dưới giả sử `analyst_north` là role không sở hữu bảng, không phải superuser, không có BYPASSRLS, không thừa hưởng quyền đọc rộng từ role khác hay PUBLIC. Bảng đã được tạo và quản trị viên đang áp chính sách. Quyền kết nối và sử dụng schema đã được cấp riêng.

```sql
ALTER TABLE branch_orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY north_read ON branch_orders
FOR SELECT TO analyst_north
USING (branch_id = 'north');
GRANT SELECT (order_id, branch_id, amount)
ON branch_orders TO analyst_north;
```

::fig security-access-boundary

RLS quyết định dòng nào thỏa policy, còn column grant quyết định cột nào được phép yêu cầu. Một truy vấn các cột hợp lệ chỉ thấy dòng miền Bắc; yêu cầu đọc `email` không được chấp nhận. RLS không mặc định bật. Khi bật mà không có policy áp dụng, truy cập dòng thông thường bị từ chối theo mặc định. Cần kiểm tra cả đường truy vấn trực tiếp thay vì chỉ chụp ảnh dashboard.

## Điều kiện về danh tính và quyền kế thừa

Role sở hữu bảng thường không bị RLS giới hạn, trừ khi ép owner chịu RLS bằng FORCE; superuser và role BYPASSRLS vẫn vượt qua. Nếu cấp SELECT cả bảng rồi revoke SELECT ở cột email, quyền cấp cả bảng vẫn cho phép đọc email. Vì vậy cần rà tổng quyền thực tế, kể cả membership và các đường truy cập khác như tài khoản service dùng chung. Policy theo chi nhánh phải dựa trên danh tính đã xác thực, không chỉ tham số `branch_id` do client tự cung cấp.

Với tài nguyên S3, có thể giới hạn object đọc được bằng phạm vi ARN và giới hạn liệt kê bằng điều kiện `s3:prefix`. Giới hạn prefix của ListBucket không tự giới hạn GetObject; phải thiết kế quyền riêng. Explicit deny có thể thắng allow. Đây là biến thể quyền theo tài nguyên, không lọc từng dòng bên trong một file Parquet đã được phép tải.

## Hỏng ra sao khi thêm grant rộng

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 09:00 | Role có quyền ba cột và policy miền Bắc | 200.000 dòng, không có email |
| 09:10 | Role nhận thêm SELECT cả bảng | Email của các dòng miền Bắc có thể đọc |
| 09:20 | Đội bỏ grant rộng và kiểm thử role thực | Trở lại phạm vi ba cột |

## Đánh đổi và lựa chọn khác

Policy tập trung giảm phụ thuộc vào ứng dụng nhưng tăng trách nhiệm kiểm thử, quản lý role và theo dõi thay đổi quyền. Nếu file chứa nhiều chi nhánh và người nhận được quyền tải trực tiếp, cần tách file theo phạm vi hoặc cung cấp giao diện truy vấn có thực thi quyền. Encryptor hỗ trợ chống đọc dữ liệu mã hóa trái phép nhưng không thay thế lọc dòng và cột khi người dùng đã được giải mã.""",
            """## A filtered dashboard is not an access boundary

Suppose that on November 15, 2026, a PostgreSQL 16 database serves `branch_orders`, a table containing six hundred thousand records evenly distributed across `north`, `central`, and `south`. Northern analysts may read their two hundred thousand orders and the fields `order_id`, `branch_id`, and `amount`. They may not retrieve `email`. The dashboard adds a northern branch filter to its query. A separate reporting tool uses the same database account without that filter and returns records outside the intended branch. The incident occurs because the authorization rule exists only in an optional client interface.

## Enforce the rule where the data is served

Fine-Grained Accessor scopes permissions to the information or resources that a principal should actually reach. PostgreSQL can combine column privileges with row-level security (RLS). In this example `analyst_north` is not the table owner, is neither a superuser nor a role with BYPASSRLS, and has no broader privileges inherited through other roles or PUBLIC. The table already exists, the administrator applies the policy, and schema and connection access have been granted separately.

```sql
ALTER TABLE branch_orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY north_read ON branch_orders
FOR SELECT TO analyst_north
USING (branch_id = 'north');
GRANT SELECT (order_id, branch_id, amount)
ON branch_orders TO analyst_north;
```

::fig security-access-boundary

The row policy restricts which records are eligible, while the column grant restricts which attributes the caller may request. An authorized three-column query returns northern records; a request for `email` is not authorized. RLS is not enabled by default. Once enabled, ordinary row access is denied when no applicable policy permits it. Test the actual role with direct queries rather than treating a correctly filtered dashboard as evidence of enforcement.

## Verify effective identity and privileges

Table owners generally bypass RLS unless forced to obey it; superusers and roles with BYPASSRLS bypass it regardless. A table-level SELECT grant also authorizes individual columns, so revoking access to a single column does not negate the broader grant. Review role membership and all alternative access paths, including shared service accounts. A branch restriction must be tied to authenticated authority, not merely a branch value that a client can choose freely.

The resource-oriented version of this pattern applies to object storage as well. S3 permits object permissions scoped by resource ARN, and listing restrictions using the `s3:prefix` condition. A listing restriction does not itself restrict object retrieval. Explicit denies can override allows under IAM policy evaluation. These controls operate on resources; they cannot redact selected rows inside a downloaded Parquet object. The boundary has to be chosen at the granularity the storage service actually enforces.

## Failure after a broad grant

| Time | State | Reader observes |
|---|---|---|
| 09:00 | Three columns and the northern row policy | 200,000 records without email |
| 09:10 | Role receives table-level SELECT | Email becomes readable for northern records |
| 09:20 | Broad grant removed and effective role tested | Access returns to the three columns |

## Costs and alternatives

Central enforcement reduces reliance on voluntary application filtering, but creates policy testing and role-management responsibilities. If analysts are permitted to download files containing multiple branches, use appropriately scoped objects or a controlled query interface instead. Encryptor can protect stored bytes or traffic from unauthorized decryption; it does not automatically implement row or column restrictions for principals who can already decrypt the data.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Row Security Policies",
                "url": "https://www.postgresql.org/docs/16/ddl-rowsecurity.html",
                "note": "RLS mặc định chưa bật, default deny khi bật mà không có policy; owner/superuser/BYPASSRLS.",
            },
            {
                "title": "PostgreSQL 16 — GRANT",
                "url": "https://www.postgresql.org/docs/16/sql-grant.html",
                "note": "Quyền cấp theo bảng hoặc cột; grant cấp bảng không bị phủ định bởi revoke một cột.",
            },
            {
                "title": "Amazon S3 — Bucket policy examples using condition keys",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html",
                "note": "Điều kiện s3:prefix khi list và phạm vi object ARN.",
            },
            {
                "title": "AWS IAM — Policy evaluation logic",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html",
                "note": "Explicit deny thắng allow trong quá trình đánh giá quyền.",
            },
        ],
    },
    {
        "id": P("encryptor"),
        "kind": "pattern",
        "group": G,
        "title": vi("Encryptor"),
        "summary": bilingual(
            "Bảo vệ dữ liệu bằng mã hóa và tách quyền giải mã.",
            "Protect data with encryption and separate decryption authority.",
        ),
        "reading": bilingual(
            """## File đã mã hóa nhưng đối tượng đọc vẫn quá rộng

Ngày 15/11/2026, giả sử job thanh toán xuất `payout_exports` gồm 400 file, mỗi file 25 MB, vào một bucket S3. Các file chứa thông tin tài khoản nhận tiền. Đội tài chính cần tải file để đối soát, còn đội kiểm kê chỉ cần liệt kê tên object và kích thước. Sau một lần cấp quyền quá rộng, tài khoản kiểm kê có thể tải file. Nhóm phát hiện object đã dùng SSE-S3, nhưng mã hóa khi lưu không ngăn dịch vụ trả dữ liệu đã giải mã cho một principal được phép đọc. Chính sách mới yêu cầu một ranh giới quyền giải mã riêng mà nhóm bảo mật có thể quản lý.

## Tách quyền lấy object khỏi quyền sử dụng key

Trong thiết kế minh họa, file mới dùng SSE-KMS với customer-managed KMS key `finance-key`. Job ghi được quyền ghi object và quyền KMS cần thiết; đội tài chính được quyền đọc object và giải mã qua key đó. Đội kiểm kê chỉ được quyền liệt kê trong phạm vi yêu cầu. Ngay cả nếu một grant đọc S3 bị thêm nhầm cho đội kiểm kê, giả sử họ không có quyền `kms:Decrypt` qua bất kỳ policy hoặc role nào, họ không thể tải plaintext của các object SSE-KMS đó theo đường API thông thường.

::fig security-encryption-gates

Với thao tác PutObject không dùng multipart, SSE-KMS cần `kms:GenerateDataKey`; thao tác multipart cần thêm `kms:Decrypt`. Khi download, quyền `kms:Decrypt` là cần thiết. Đây là yêu cầu bổ sung bên cạnh quyền S3 và các điều kiện policy liên quan. Không xem việc sở hữu ARN của key là quyền sử dụng key. Client vẫn phải dùng TLS để bảo vệ dữ liệu trên đường truyền; mã hóa phía server bảo vệ dữ liệu lưu chứ không thay TLS.

## Kiểm soát cả dữ liệu có trước khi đổi cấu hình

S3 đã áp dụng SSE-S3 mặc định cho upload mới từ 05/01/2023. Trong ví dụ, 300/400 file đã tồn tại với SSE-S3 trước khi bật yêu cầu SSE-KMS; 100 file còn lại được ghi theo cấu hình mới. Cần lập danh sách những object cũ và chuyển chúng sang cơ chế đã chọn, đồng thời xác minh thuộc tính mã hóa theo phiên bản object. Không suy từ cấu hình của upload mới rằng mọi object lịch sử đã đổi key. Để duy trì khả năng đối soát, nhóm cần kiểm tra quyền của role tài chính với dữ liệu mới và cũ trước khi thu hồi đường đọc cũ.

Một ứng dụng có quyền hợp lệ vẫn nhận được dữ liệu có thể đọc được. Nếu ứng dụng ghi plaintext ra log hoặc cache không bảo vệ, mã hóa S3 không còn bao phủ bản sao đó. Chính sách khóa cần đi cùng quyền truy cập, kiểm thử truy xuất, và quản lý vòng đời key để không làm mất khả năng đọc dữ liệu cần giữ. Không dùng mã hóa để tuyên bố rằng dữ liệu không còn là thông tin cá nhân.

## Hỏng ra sao khi chỉ đổi cấu hình mới

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | 300 file dùng SSE-S3 | Role có quyền đọc object có thể tải chúng |
| 08:30 | 100 file mới dùng `finance-key` | Role thiếu quyền giải mã không tải được nhóm mới |
| 09:00 | Chưa chuyển 300 file cũ | Quyền đọc rộng vẫn có thể làm lộ nhóm cũ |

## Đánh đổi và lựa chọn khác

SSE-KMS thêm bước quản lý quyền và sự phụ thuộc vào khả năng sử dụng key. Nếu cần kiểm soát plaintext ngay cả đối với dịch vụ lưu trữ, có thể xem xét mã hóa phía client; khi đó ứng dụng phải quản lý giải mã và các truy vấn trên dữ liệu. Nếu yêu cầu là chỉ được xem một số dòng hoặc cột sau khi đọc, Fine-Grained Accessor mới là ranh giới trực tiếp. Mỗi lớp giải quyết một đường lộ dữ liệu khác nhau.""",
            """## Encryption can coexist with excessive read authority

Imagine a payment job on November 15, 2026, publishing `payout_exports` to S3. Four hundred objects of twenty-five megabytes each contain bank account details used for settlement. Finance must download the files, whereas an inventory team only needs to list object names and sizes. After an overly broad permission change, inventory can download a file. Its stored bytes were already protected by SSE-S3, but server-side encryption did not prevent the service from returning readable content to a principal authorized to retrieve that object. The new requirement is a separately administered decryption boundary.

## Separate object access from key usage

In the proposed design, newly written objects use SSE-KMS with a customer-managed key named `finance-key`. The producer has the necessary S3 write and KMS permissions. Finance has object read permission and authority to decrypt using the key. Inventory has listing permissions only. Even if inventory mistakenly receives an additional S3 read grant, assume that no applicable role or policy gives that principal `kms:Decrypt`. Under those assumptions the normal download API cannot return plaintext from the objects protected by that KMS key.

::fig security-encryption-gates

For a simple PutObject request, SSE-KMS requires `kms:GenerateDataKey`. Multipart uploads additionally require `kms:Decrypt`. A download requires `kms:Decrypt`; these requirements are separate from the corresponding S3 permission checks. Knowing a key identifier does not confer authority to use it. The client also needs an appropriate TLS connection, since transport protection and encryption at the storage destination address different exposure paths.

## Include objects written before the change

S3 has automatically applied SSE-S3 as the baseline for new uploads since January 5, 2023. In this scenario, three hundred of the four hundred files existed under SSE-S3 before the new SSE-KMS requirement was introduced; the remaining hundred were uploaded under the new configuration. Operations needs an inventory of older objects, a migration to the chosen encryption mode, and verification at the relevant object-version level. A setting for future uploads is not evidence that historical objects have been re-encrypted. Finance must also be able to retrieve data required for settlement throughout the transition, so the intended reader's permissions need to be exercised before old access paths are retired.

Encryption does not eliminate plaintext inside an authorized application. If that application writes an unprotected local copy or prints a sensitive field into a log, the original object's encryption boundary no longer applies to the copy. Key management therefore includes reader authorization, retrieval testing, and retention decisions for keys needed to access retained data. It is not a substitute for deciding whether the information may be retained or disclosed.

## Failure when only future writes change

| Time | State | Reader observes |
|---|---|---|
| 08:00 | Three hundred files use SSE-S3 | A role with object read access can retrieve them |
| 08:30 | One hundred new files use finance-key | A role without decryption authority cannot retrieve the new group |
| 09:00 | Older files are not migrated | An overly broad object grant can still expose the old group |

## Costs and alternatives

SSE-KMS introduces additional policy management and a dependency on key availability and authorization. Client-side encryption may be appropriate when plaintext must be controlled before it reaches the storage service, but applications then take on decryption and data-processing responsibilities. If the objective is to show only authorized rows or columns after retrieval, Fine-Grained Accessor is the more direct mechanism. The relevant protection boundary depends on the threat being addressed, not just on whether the architecture diagram contains an encryption symbol.""",
        ),
        "sources": [
            {
                "title": "Amazon S3 — Using server-side encryption with AWS KMS keys",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html",
                "note": "SSE-S3 mặc định cho upload mới; PutObject cần GenerateDataKey, download cần Decrypt khi dùng "
                "SSE-KMS.",
            },
            {
                "title": "Amazon S3 — Protecting data with encryption",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html",
                "note": "At-rest/in-transit protection and default encryption changes not retroactive to existing "
                "objects.",
            },
            {
                "title": "AWS IAM — Policy evaluation logic",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html",
                "note": "Explicit deny thắng allow trong quá trình đánh giá quyền.",
            },
            {
                "title": "Amazon S3 — Setting default server-side encryption behavior",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-encryption.html",
                "note": "SSE-S3 baseline and choosing SSE-KMS as default.",
            },
        ],
    },
    {
        "id": P("anonymizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Anonymizer"),
        "summary": bilingual(
            "Giảm khả năng nhận dạng trong dữ liệu chia sẻ và đánh giá rủi ro còn lại.",
            "Reduce identifying information and assess residual disclosure risk.",
        ),
        "reading": bilingual(
            """## Xóa tên chưa đủ để chia sẻ dữ liệu

Giả sử ngày 15/11/2026, một chuỗi bán lẻ chuẩn bị chia sẻ `store_visits` có 80.000 lượt ghé cửa hàng với đơn vị nghiên cứu. Mỗi lượt gồm `customer_id`, `store_id`, `visit_time`, `age`, `district`, `basket_amount`. Đối tác chỉ cần số khách khác nhau và tổng chi tiêu theo cửa hàng, tuần và nhóm tuổi. Trong bản thử nghiệm, nhóm bỏ `customer_id` rồi giao dữ liệu từng lượt. Một nhóm tuổi hiếm ở một cửa hàng nhỏ chỉ có một khách; thời điểm và khu vực chi tiết vẫn có thể giúp liên hệ với người đã biết lịch ghé. Việc bỏ mã khách làm giảm một đường nhận dạng nhưng chưa giải quyết thông tin kết hợp.

## Thiết kế theo mục đích chia sẻ

Anonymizer thay đổi dữ liệu sao cho giảm khả năng gắn kết thông tin với một người cụ thể, đồng thời giữ giá trị phân tích được yêu cầu. Trong ví dụ, không cần giao bản ghi từng lượt. Job nội bộ tính số khách riêng biệt và tổng tiền theo `store_id`, `week_start`, `age_band`, không đưa ID, thời điểm từng lượt hoặc khu vực chi tiết vào bản xuất. Chỉ xuất nhóm có ít nhất 20 khách khác nhau theo quy tắc minh họa. Một nhóm có 19 khách bị loại hoặc được gộp theo chính sách phê duyệt; nhóm có 20 khách được chuyển sang bước đánh giá rủi ro, không tự động coi là an toàn tuyệt đối.

::fig security-anon-release

Ví dụ PostgreSQL với `age_band` đã được tính theo danh mục tuổi cố định và `week_start` đã chuẩn hóa theo múi giờ nghiệp vụ. Giả sử mã khách không NULL và đại diện ổn định cho một người. Đoạn SQL chỉ thực thi ngưỡng minh họa; không thực hiện toàn bộ đánh giá công bố.

```sql
SELECT store_id, week_start, age_band,
       COUNT(DISTINCT customer_id) AS customer_count,
       SUM(basket_amount) AS total_amount
FROM store_visits
GROUP BY store_id, week_start, age_band
HAVING COUNT(DISTINCT customer_id) >= 20;
```

## Điều kiện để giảm rủi ro thực sự

COUNT(DISTINCT customer_id) bỏ qua NULL; nếu không xác định được khách, phải xử lý chất lượng dữ liệu trước khi dùng ngưỡng. Ngưỡng phải đếm người, không đếm lượt: một khách ghé 25 lần vẫn là một người. Không chọn ngưỡng 20 rồi tuyên bố đã chứng minh vô danh. Đối tác có thể có nguồn bên ngoài; các nhóm chồng lấn, nhiều lần công bố hoặc nhóm có một người chi tiêu vượt trội có thể tạo nguy cơ suy ra thông tin. Nhóm duyệt cần kiểm tra những đường liên kết hợp lý, khả năng lấy hiệu giữa các bản xuất và sự tập trung đóng góp. NIST SP 800-188 nhấn mạnh đánh giá rủi ro và mô hình chia sẻ, thay vì xem masking là đủ.

Tập chi tiết vẫn nằm trong vùng nội bộ được bảo vệ và có vòng đời riêng. Bản xuất cần danh sách cột được phép, quy tắc nhóm, phiên bản chính sách và bằng chứng đánh giá. Nếu không đáp ứng yêu cầu công bố, có thể gộp nhóm rộng hơn hoặc chuyển sang môi trường truy vấn hạn chế thay vì cố cung cấp mọi cột. Các tổng của bản công bố có thể thấp hơn tổng nội bộ do nhóm bị loại, nên phải mô tả giới hạn này cho người sử dụng.

## Hỏng ra sao khi dùng số lượt thay số người

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 10:00 | Nhóm A có 25 lượt từ một khách | Dữ liệu nội bộ đúng |
| 10:10 | Job dùng COUNT(*) và ngưỡng 20 | Nhóm A được xuất dù chỉ một người |
| 10:20 | Đếm khách riêng biệt và đánh giá bản xuất | Nhóm A bị giữ lại để xử lý |

## Đánh đổi và lựa chọn khác

Việc tổng hợp và gộp nhóm làm mất khả năng phân tích theo cá nhân hoặc những phân nhóm nhỏ. Khi đối tác thật sự cần theo dõi cùng một khách qua nhiều tuần, Pseudo-Anonymizer cung cấp khả năng liên kết có kiểm soát, nhưng kết quả vẫn cần bảo vệ như dữ liệu có thể liên hệ với cá nhân. Fine-Grained Accessor phù hợp khi dữ liệu chi tiết chỉ được truy vấn bởi nhóm có quyền và không được tải tự do.""",
            """## Removing names is not enough for release

On November 15, 2026, suppose a retailer prepares to share eighty thousand `store_visits` with a research partner. Each visit includes `customer_id`, `store_id`, `visit_time`, `age`, `district`, and `basket_amount`. The partner needs only distinct customer counts and total spending by store, week, and age band. An early export drops `customer_id` but otherwise retains visit-level records. A rare age group at a small store contains just one customer, and detailed timestamps and location information can still be associated with someone whose movements are already known. Dropping a direct identifier reduced one disclosure path without resolving the combined identifying information.

## Design the release around the analytical purpose

Anonymizer changes the released information to reduce the ability to associate it with an individual while preserving the intended analytical value. Here there is no need to export individual visits. An internal job calculates distinct customers and spending by `store_id`, `week_start`, and `age_band`, withholding identifiers, visit timestamps, and detailed districts. An illustrative release rule requires at least twenty distinct customers per group. A group of nineteen is withheld or merged under an approved policy. A group of twenty proceeds to disclosure assessment; it is not automatically certified as anonymous.

::fig security-anon-release

The following SQL assumes that `age_band` has been assigned using a fixed classification and that `week_start` follows the business timezone. Customer identifiers are assumed to be non-null and stable per person. It implements the example's threshold, not a complete disclosure-control system.

```sql
SELECT store_id, week_start, age_band,
       COUNT(DISTINCT customer_id) AS customer_count,
       SUM(basket_amount) AS total_amount
FROM store_visits
GROUP BY store_id, week_start, age_band
HAVING COUNT(DISTINCT customer_id) >= 20;
```

## Conditions for meaningful risk reduction

COUNT(DISTINCT customer_id) ignores nulls; unidentified visits need a data-quality decision before this release rule can be applied. The threshold counts people, not observations: one customer making twenty-five visits still represents one person. A group-size threshold is not a proof of anonymity. The recipient might have auxiliary datasets, overlapping releases can enable differencing, and a group with one dominant spender can still reveal sensitive information. Review plausible linkage paths, the effect of successive releases, and the concentration of individual contributions. NIST SP 800-188 provides guidance on evaluating disclosure risk and selecting a sharing model rather than relying on masking alone.

The detailed source remains in a protected internal environment with its own retention obligations. The release needs an explicit permitted schema, group definitions, policy version, and evidence of review. Where release criteria are not satisfied, wider groups or a protected query environment may be preferable to distributing more attributes. Withheld groups may also cause published totals to differ from internal totals; that difference must be documented so the recipient does not mistake an intentionally restricted view for complete coverage.

## Failure when visits are counted as people

| Time | State | Reader observes |
|---|---|---|
| 10:00 | Group A has 25 visits from one customer | Internal detail is accurate |
| 10:10 | Job applies COUNT(*) with a threshold of 20 | Group A is released despite representing one person |
| 10:20 | Distinct customers are counted and disclosure reviewed | Group A is withheld for remediation |

## Utility and alternatives

Aggregation and generalization reduce the ability to analyze individual journeys and small groups. If a partner genuinely needs a stable link across weeks for each customer, Pseudo-Anonymizer can preserve that property, but the resulting records remain subject to protections appropriate for linkable information. Fine-Grained Accessor offers another option when detailed data must remain accessible to a controlled set of researchers without unrestricted downloads. The correct choice starts with a defined disclosure model, not with a transformation claimed to make every dataset safe.""",
        ),
        "sources": [
            {
                "title": "NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance",
                "url": "https://csrc.nist.gov/pubs/sp/800/188/final",
                "note": "Đánh giá rủi ro tái nhận dạng, quasi-identifiers, mô hình chia sẻ và giới hạn masking.",
            },
            {
                "title": "PostgreSQL 16 — Value Expressions",
                "url": "https://www.postgresql.org/docs/16/sql-expressions.html",
                "note": "COUNT(*) counts rows; COUNT(DISTINCT x) counts distinct non-null values.",
            },
        ],
    },
    {
        "id": P("pseudo-anonymizer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Pseudo-Anonymizer"),
        "summary": bilingual(
            "Thay định danh bằng mã ổn định trong phạm vi liên kết đã định.",
            "Replace identifiers with stable tokens within a defined linkage scope.",
        ),
        "reading": bilingual(
            """## Cần nối sự kiện nhưng không được giao định danh gốc

Ngày 15/11/2026, giả sử `loyalty_events` có 120.000 dòng của 10.000 thành viên. Đối tác A cần đo tần suất quay lại theo cùng người trong bốn tuần; đối tác B chỉ cần phân tích độc lập và hợp đồng không cho phép nối trực tiếp hồ sơ của hai bên. Cả hai không được nhận email hay `customer_id` gốc. Nếu bỏ mọi khóa, không thể tính số lần quay lại theo người. Nếu thay email bằng cùng một giá trị hash không khóa ở cả hai bản xuất, có thể xuất hiện hai vấn đề: đối chiếu với email dự đoán và liên kết dữ liệu giữa A với B.

## Duy trì liên kết trong phạm vi cần thiết

Pseudo-Anonymizer thay định danh bằng giá trị khác nhưng giữ một số quan hệ nghiệp vụ. Ví dụ chọn token ngẫu nhiên được quản lý trong `token_map`: mỗi cặp `(partner_id, customer_id)` ánh xạ một token ổn định. Khách `c17` nhận `a7` ở A và `b9` ở B trong ví dụ rút gọn; hệ thống thật dùng token đủ ngẫu nhiên và ràng buộc uniqueness trong từng phạm vi. Hai tuần của A đều dùng `a7`; B không có khóa chung để nối trực tiếp. Bảng mapping không đi cùng bản xuất và quyền đọc bị hạn chế.

::fig security-token-scope

Khi retry, job tìm lại mapping thay vì sinh token khác cho cùng một cặp. Cần bảo đảm cấp token đồng thời không tạo hai giá trị cho cùng khách trong một đối tác. Với các thành phần khóa không NULL, khóa duy nhất trên cặp nguồn và khóa duy nhất trên cặp đối tác/token, cùng giao thức ghi phù hợp, giúp giữ một ánh xạ nhất quán. Tập xuất chỉ lấy token và các thuộc tính đã duyệt. Không giữ email trong cột khác, trong log hoặc trong tên file.

Một lựa chọn khác là HMAC với khóa riêng theo đối tác và định danh đầu vào ổn định. PostgreSQL `pgcrypto` phân biệt `digest` không khóa với `hmac` cần khóa. HMAC không phải phép mã hóa có thể giải mã trực tiếp; tuy nhiên nếu key bị lộ hoặc người dùng có khả năng thử giá trị đầu vào thì rủi ro suy luận vẫn còn. Không đưa key vào câu SQL được ghi log. Tokenization có thể khôi phục định danh qua mapping nếu được phép; đó là khác biệt vận hành quan trọng với HMAC.

## Điều kiện về thời gian và phạm vi

Trong ví dụ cần ổn định bốn tuần, nhưng không cần giữ liên kết mãi mãi. Mọi thay đổi phiên bản token phải có kế hoạch cho khoảng phân tích; đổi mỗi ngày sẽ làm sai retention theo người. Ngược lại, cùng một token cho A và B vi phạm phạm vi đã thỏa thuận. Token khác không bảo đảm hai đối tác không bao giờ nối được qua thời gian, vị trí hoặc các thuộc tính hiếm. Cần đánh giá rủi ro còn lại và coi dữ liệu có thể liên kết là dữ liệu cần bảo vệ.

## Hỏng ra sao khi retry sinh token mới

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 11:00 | A nhận tuần một, token `a7` | Một khách đã xuất hiện |
| 11:05 | Tuần hai bị retry, sinh token `a8` cho `c17` | Cùng một khách bị đếm thành hai |
| 11:10 | Dùng lại mapping `a7` cho A | Hai tuần nối đúng cùng người |

## Đánh đổi và lựa chọn khác

Mapping là tài sản nhạy cảm cần kiểm soát, sao lưu có bảo vệ và quy trình xử lý yêu cầu xóa. Với HMAC, vòng đời khóa và tính ổn định đầu vào thay cho việc quản lý mapping. Nếu phân tích không cần liên kết người, Anonymizer có thể loại bỏ cả token bằng cách công bố thống kê theo nhóm. Nếu cần khôi phục thông tin gốc theo nghiệp vụ đã duyệt, token vault hoặc mã hóa phù hợp hơn hash không khóa.""",
            """## Preserve a link without sharing the original identifier

Suppose `loyalty_events` holds 120,000 records for ten thousand members on November 15, 2026. Partner A needs to measure repeat activity by the same person over four weeks. Partner B requires independent analysis, and the sharing agreement prohibits direct record linkage across the two partners. Neither recipient may receive the original email address or `customer_id`. Removing every identifier would make person-level return rates impossible to calculate. Publishing the same unkeyed email hash to both recipients introduces two avoidable problems: comparison with guessed emails and a common linkage key across releases.

## Define the scope before generating replacements

Pseudo-Anonymizer replaces identifiers while preserving selected analytical relationships. This design uses randomly assigned tokens in `token_map`, with a stable mapping for each `(partner_id, customer_id)` pair. The illustrative customer `c17` becomes `a7` for A and `b9` for B. Production tokens would be generated with sufficient randomness and checked for uniqueness in the intended scope. Both weeks of A's data use `a7`; B has no shared token with which to join those records directly. The mapping is not included in either release, and access to it is restricted.

::fig security-token-scope

Retries must look up the existing mapping instead of generating a new token each time. Concurrent allocation also needs a protocol that prevents two different tokens from being assigned to the same source pair. With non-null key components, uniqueness constraints on the source pair and on the partner/token pair, combined with an appropriate write protocol, support that invariant. An export selects only the token and approved attributes; original identifiers must not escape through another column, log, or object name.

A keyed HMAC is an alternative when a deterministic replacement is sufficient. PostgreSQL's `pgcrypto` module distinguishes unkeyed `digest` from `hmac`, which uses a key. Separate partner keys can separate linkage domains. HMAC is not encryption with a direct decryption operation, but it does not eliminate inference risks when a key is compromised or an attacker can test candidate inputs. Do not embed the key in logged SQL. Tokenization, in contrast, allows authorized recovery through the mapping; that operational difference affects both security and maintenance.

## Stability and linkage are policy decisions

The example needs four weeks of continuity, not indefinite linkability. Changing token versions requires a migration plan for the analysis interval; issuing a fresh token every day would break repeat-activity calculations. Using a single stable token for both recipients violates the defined boundary. Distinct partner tokens do not guarantee that external parties cannot infer links from rare attributes, timestamps, or locations. The released records still require a disclosure assessment and controls suitable for linkable data.

## Failure when a retry creates a new token

| Time | State | Reader observes |
|---|---|---|
| 11:00 | A receives week one with token a7 | One customer appears |
| 11:05 | Week two retries and assigns c17 token a8 | The same person is counted twice |
| 11:10 | A reuses its existing a7 mapping | The weeks link to the same person |

## Costs and alternatives

The mapping is itself sensitive and needs restricted access, protected backups, and a removal process. HMAC replaces vault management with key lifecycle and stable-input management. When an analysis does not require person-level linkage, Anonymizer can remove tokens altogether and publish group statistics. If an approved business process requires recovery of the original identifier, a controlled token vault or encryption is more suitable than an unkeyed hash. The choice depends on whether stability, reversibility, or the elimination of linkability is the primary requirement.""",
        ),
        "sources": [
            {
                "title": "NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance",
                "url": "https://csrc.nist.gov/pubs/sp/800/188/final",
                "note": "Đánh giá rủi ro tái nhận dạng, quasi-identifiers, mô hình chia sẻ và giới hạn masking.",
            },
            {
                "title": "PostgreSQL 16 — pgcrypto",
                "url": "https://www.postgresql.org/docs/16/pgcrypto.html",
                "note": "digest và HMAC là các hàm khác nhau; HMAC cần khóa.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "Unique constraints and primary keys; use NOT NULL for identifiers.",
            },
        ],
    },
    {
        "id": P("secrets-pointer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Secrets Pointer"),
        "summary": bilingual(
            "Tham chiếu secret thay vì lưu giá trị trong mã nguồn.",
            "Reference secrets instead of embedding their values in application code.",
        ),
        "reading": bilingual(
            """## Mật khẩu đã đổi nhưng job vẫn dùng giá trị cũ

Ngày 15/11/2026, giả sử một job làm giàu bảng `parcel_events` xử lý 60.000 sự kiện mỗi giờ qua API của đối tác. API chỉ hỗ trợ API key. Nhóm có ba môi trường, không được để key trong Git hoặc file cấu hình triển khai, và phải phục hồi trong năm phút sau khi đối tác hoàn thành đổi key. Key hiện tại được đưa vào cấu hình lúc khởi động job; khi đổi key từ K1 sang K2 lúc 10:00, ứng dụng vẫn dùng K1 và nhận lỗi xác thực. Việc chuyển mật khẩu sang một file khác chưa giải quyết vòng đời của credential.

## Tham chiếu một tên và lấy giá trị khi cần

Secrets Pointer đưa giá trị vào dịch vụ quản lý secret, còn cấu hình ứng dụng chỉ lưu tham chiếu như `prod/partner/parcel-api`. Mỗi môi trường có secret riêng; quyền lấy secret cũng tách theo môi trường. Với AWS Secrets Manager, `GetSecretValue` trả về nội dung của phiên bản được chọn; nếu không chỉ định `VersionId` hoặc `VersionStage`, API lấy phiên bản có nhãn `AWSCURRENT`. Job nhận K1 lúc khởi động, lưu trong bộ nhớ với TTL minh họa hai phút, và làm mới khi hết TTL hoặc khi nhận lỗi xác thực phù hợp. Không ghi giá trị vào log.

::fig security-secret-rotation

Ví dụ dưới đây chỉ minh họa thao tác lấy một secret dạng chuỗi, chưa bao gồm cache và xử lý retry. Giả sử boto3 được cấu hình với danh tính workload được phép đọc đúng secret này. Giá trị trả về được chuyển trực tiếp vào client API trong bộ nhớ.

```python
import boto3

client = boto3.client("secretsmanager")
secret = client.get_secret_value(
    SecretId="prod/partner/parcel-api"
)["SecretString"]
```

Nếu dùng customer-managed KMS key cho secret, principal còn cần quyền giải mã phù hợp. Việc cấp `secretsmanager:GetSecretValue` không đồng nghĩa cấp quyền gọi API của đối tác; API đối tác vẫn xác thực key được trình bày. Cần giới hạn quyền truy xuất vào secret cần dùng và quan sát lỗi mà không đưa key vào thông báo.

## Điều kiện khi rotation và cache

Trong tình huống này, đối tác đã xác nhận K2 hoạt động và K1 hết hiệu lực ngay lúc 10:00; secret manager cũng đã chuyển nhãn hiện hành sang K2. Đây là giả định phối hợp, không phải mọi hệ thống tự đồng bộ theo cách đó. Cache chứa K1 có thể tồn tại tối đa hai phút theo cấu hình ứng dụng, không phải TTL mặc định của AWS. Khi gặp lỗi xác thực, ứng dụng xóa cache và thử lấy phiên bản hiện hành; số lần thử bị giới hạn để tránh gọi liên tục khi quyền đọc secret bị thu hồi. Nếu không thể lấy key hoặc K2 không hoạt động, báo sự cố và giữ dữ liệu chờ xử lý thay vì đánh dấu đã làm giàu. Cần kiểm thử cả trường hợp timeout vì không phải lỗi HTTP nào cũng là rotation.

## Hỏng ra sao nếu cache đến hết tiến trình

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 09:58 | Job lấy K1 | Sự kiện được làm giàu |
| 10:00 | K2 hiện hành, K1 bị thu hồi | Các request dùng K1 thất bại |
| 10:05 | Job vẫn giữ K1 vô hạn | Tồn đọng, trễ SLA phục hồi |

## Đánh đổi và lựa chọn khác

Lấy secret mỗi request giảm thời gian cache cũ nhưng tăng chi phí và độ phụ thuộc; cache cần chính sách làm mới rõ. Nếu API hỗ trợ xác thực workload bằng credential ngắn hạn, Secretless Connector có thể giảm việc quản lý key dài hạn. Khi retry bước làm giàu, Error Management và Idempotency giúp bảo vệ sự kiện chưa xử lý và tránh ghi lặp. Secret manager bảo vệ nơi cấp phát giá trị, không tự bảo vệ mọi nơi giá trị được sử dụng.""",
            """## Rotation changes a secret, not every process holding it

Consider a job enriching `parcel_events` on November 15, 2026. It processes sixty thousand events per hour through a partner API that accepts only an API key. The team operates three environments, cannot place keys in Git or deployment configuration files, and must recover within five minutes after a completed rotation. The running process receives a key at startup. When the partner switches from K1 to K2 at 10:00, the process continues using K1 and receives authentication errors. Moving a password to a different configuration file would not address the lifetime of credentials already in use.

## Resolve a reference at runtime

Secrets Pointer keeps the value in a secret-management service while application configuration contains a reference such as `prod/partner/parcel-api`. Each environment has its own secret and access scope. With AWS Secrets Manager, `GetSecretValue` retrieves a selected version; when neither `VersionId` nor `VersionStage` is supplied, it resolves the version labeled `AWSCURRENT`. The job retrieves K1, caches it in process memory for an illustrative two-minute TTL, and refreshes on expiration or an appropriate authentication failure. Secret values are excluded from logs.

::fig security-secret-rotation

This small example retrieves a string secret. It does not implement the cache or the retry policy. Assume Boto3 runs under an application identity authorized for this particular secret. The returned value is passed to the API client in memory.

```python
import boto3

client = boto3.client("secretsmanager")
secret = client.get_secret_value(
    SecretId="prod/partner/parcel-api"
)["SecretString"]
```

When a customer-managed KMS key protects the secret, the caller also needs the applicable decryption permission. Authorization to retrieve a secret does not itself authorize calls to the partner's API; the partner still validates the presented key. Restrict retrieval permissions and retain authentication evidence without including credential values in diagnostic messages.

## Coordinate rotation and cache invalidation

In this scenario, the partner has confirmed that K2 is active and K1 is revoked at 10:00, and the secret manager has already promoted K2 to the current version. This is an explicit coordination assumption, not a general property of rotation. A cached K1 may remain for up to two minutes under the application's chosen policy; this is not an AWS default. On an applicable authentication failure, the process invalidates its cache and retrieves the current version, with bounded retries to avoid hammering a service when authorization has been withdrawn. If retrieval fails or K2 does not work, the job reports an incident and preserves pending input rather than declaring enrichment complete. Network timeouts and authentication failures also need distinct handling; not every failed request signals rotation.

## Failure when the cache never refreshes

| Time | State | Reader observes |
|---|---|---|
| 09:58 | Job retrieves K1 | Events are enriched |
| 10:00 | K2 becomes current; K1 is revoked | Requests using K1 fail |
| 10:05 | Process still caches K1 indefinitely | Backlog grows and recovery misses its deadline |

## Costs and alternatives

Fetching a secret for every request reduces stale-cache exposure at the cost of extra service calls and dependencies. Caching requires explicit refresh behavior and observability. If the destination can authenticate a workload with temporary credentials, Secretless Connector may avoid managing long-lived partner keys. Error Management and Idempotency are relevant to enrichment recovery because unprocessed events must remain recoverable and retries must not duplicate their output. A secret manager controls how a value is obtained; it cannot automatically control every place where the application subsequently uses that value.""",
        ),
        "sources": [
            {
                "title": "AWS Secrets Manager — GetSecretValue",
                "url": "https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html",
                "note": "Trả về secret value; AWSCURRENT mặc định; quyền GetSecretValue và Decrypt cho customer-managed "
                "key.",
            },
            {
                "title": "AWS Secrets Manager — Best practices",
                "url": "https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html",
                "note": "Giới hạn quyền, caching, rotation và monitoring.",
            },
        ],
    },
    {
        "id": P("secretless-connector"),
        "kind": "pattern",
        "group": G,
        "title": vi("Secretless Connector"),
        "summary": bilingual(
            "Dùng danh tính workload và credential ngắn hạn thay cho access key dài hạn.",
            "Use workload identity and temporary credentials instead of long-lived keys.",
        ),
        "reading": bilingual(
            """## 12 worker giữ 12 bản sao access key

Giả sử ngày 15/11/2026, job `warehouse_metrics` có 12 EC2 worker đọc 120 GB mỗi ngày từ prefix `curated/metrics/` trong S3. Mỗi worker từng được cấp cùng một access key IAM user qua biến môi trường. Khi cần thay key, một worker bỏ sót lần triển khai và lỗi xác thực kéo dài. Đội muốn giữ quyền đọc đúng prefix, không phải phân phối credential dài hạn đến từng worker và không đổi thư viện boto3. S3 hỗ trợ xác thực bằng AWS credentials; không thể bỏ xác thực hoặc biến bucket thành public để giải quyết việc quản lý key.

## Cấp danh tính cho nơi ứng dụng chạy

Secretless Connector dùng danh tính workload đã được cấp quyền và cơ chế lấy credential tạm thời của nền tảng. Trong ví dụ, gắn IAM role qua instance profile vào EC2, giới hạn quyền theo bucket và prefix cần dùng. Boto3 có thể tìm credentials của role qua nguồn metadata của EC2 khi không có nguồn phù hợp ưu tiên trước nó. AWS cung cấp credentials tạm thời cho role; ứng dụng vẫn ký request, chỉ không phải tự lưu access key dài hạn. Cần phân biệt trust của role cho EC2 với permission của role trên S3.

::fig security-workload-identity

Ví dụ client không truyền access key trực tiếp. Giả sử môi trường đã có role đúng, không có credential dài hạn ghi đè, và object tồn tại. Quyền đọc object và quyền liệt kê nếu cần được cấp theo phạm vi riêng.

```python
import boto3

s3 = boto3.client("s3")
response = s3.get_object(
    Bucket="analytics-example",
    Key="curated/metrics/2026-11-15.parquet",
)
```

Không hiểu đoạn code là bằng chứng role đã được chọn. Boto3 tìm credential theo thứ tự; biến môi trường có thể đứng trước credential của instance role. Sau migration, cần kiểm tra danh tính thực tế của process, loại bỏ key cũ khỏi môi trường và thu hồi credential cũ theo kế hoạch. Chỉ gắn role mà giữ key tĩnh còn hiệu lực có thể khiến job tiếp tục dùng danh tính cũ.

## Điều kiện về quyền và sự cô lập

Trust policy quyết định ai có thể đảm nhận role; permission policy xác định thao tác được phép, còn các policy khác có thể giới hạn thêm. Không mở rộng quyền đọc toàn bucket để chữa lỗi cho một prefix. Nếu job chỉ cần đọc object, quyền ghi không phải là yêu cầu. Trong ví dụ một worker không cần nhiều danh tính đồng thời; nếu ứng dụng khác dùng chung môi trường thực thi, phải đánh giá ranh giới truy cập credentials của role, thay vì giả định mỗi tiến trình tự có quyền riêng. Credential tạm thời vẫn có thể bị lạm dụng trong thời hạn hiệu lực nếu bị lộ; giảm thời gian sống không thay thế cô lập và giám sát.

## Hỏng ra sao khi còn biến môi trường cũ

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | Worker dùng key IAM user | Job đọc object bình thường |
| 08:10 | Gắn role, key môi trường vẫn hợp lệ | Worker vẫn có thể dùng IAM user |
| 08:20 | Thu hồi key cũ nhưng chưa dọn cấu hình | Một worker gửi request với credential cũ và lỗi |

## Đánh đổi và lựa chọn khác

Danh tính workload giảm công sức rotation thủ công và phân phối bí mật, nhưng vẫn cần cấu hình trust, permission, nền tảng cấp credential và kiểm thử nguồn credential. Nếu dịch vụ đích chỉ hỗ trợ mật khẩu hoặc API key dài hạn, Secrets Pointer là lựa chọn phù hợp. Nếu quyền đọc vẫn quá rộng sau khi chuyển role, Fine-Grained Accessor cần được áp dụng tiếp. Xác thực, cấp quyền và vòng đời credential là ba trách nhiệm liên quan nhưng khác nhau.""",
            """## Twelve workers should not carry twelve copies of a long-lived key

Imagine `warehouse_metrics` on November 15, 2026. Twelve EC2 workers read one hundred and twenty gigabytes per day from an S3 prefix named `curated/metrics/`. Each worker previously received the same IAM user's access key through environment variables. During a key change, one worker misses the deployment and continues failing authentication. The team needs read access limited to the designated prefix, no distribution of long-lived credentials to individual workers, and continued use of Boto3. S3 still requires authentication; making the bucket public would address neither the intended access boundary nor the operational problem safely.

## Assign identity to the runtime

Secretless Connector relies on an authorized workload identity and the platform's mechanism for obtaining temporary credentials. In this example, an IAM role is associated with EC2 through an instance profile, and its permissions are limited to the required bucket and prefix. Boto3 can obtain EC2 role credentials from the instance metadata credential provider when no higher-priority credential source supplies them. AWS issues temporary credentials for the role. Requests still use credentials and are signed; the application is not responsible for distributing a long-lived access key. Distinguish the role's trust relationship with EC2 from its permission to access S3 resources.

::fig security-workload-identity

The following client does not receive explicit access keys. Assume that the intended role is available, that no higher-priority static credentials override it, and that the object exists. Object retrieval permissions and listing permissions, if needed, are granted separately.

```python
import boto3

s3 = boto3.client("s3")
response = s3.get_object(
    Bucket="analytics-example",
    Key="curated/metrics/2026-11-15.parquet",
)
```

This code is not evidence that the expected role was actually selected. Credential resolution follows a provider chain, and environment credentials can take precedence over instance role credentials. Verify the effective process identity, remove old keys from the environment, and revoke those credentials as part of a controlled migration. Attaching a role while leaving valid static credentials in place can preserve the previous identity unexpectedly.

## Conditions on authority and isolation

A trust policy controls who or what may assume the role. Permission policies define authorized actions, and other applicable policies may restrict them further. Do not grant the entire bucket just to fix a failure for one prefix. A read-only workload has no inherent need for write permission. This example assumes the worker does not need multiple independent identities; where workloads share a runtime, assess how access to the role credentials is isolated instead of assuming every process has a separate security boundary. Temporary credentials can still be misused within their validity period if exposed. Their shorter lifetime is not a substitute for isolation and monitoring.

## Failure with obsolete environment credentials

| Time | State | Reader observes |
|---|---|---|
| 08:00 | Worker uses the IAM user key | Object retrieval succeeds |
| 08:10 | Role attached; environment key remains valid | Worker may still use the IAM user |
| 08:20 | Old key revoked; configuration not removed | A worker presents obsolete credentials and fails |

## Costs and alternatives

Workload identity reduces manual rotation and secret distribution, but it still requires trust configuration, permission management, credential infrastructure, and verification of the selected credential source. For a destination accepting only a long-lived password or API key, Secrets Pointer remains appropriate. If a newly assigned role can read more information than necessary, apply Fine-Grained Accessor to narrow the authorization scope. Authentication, authorization, and credential lifecycle are related but independently testable responsibilities.""",
        ),
        "sources": [
            {
                "title": "AWS IAM — Use an IAM role for applications on EC2",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html",
                "note": "IAM role cung cấp credentials tạm thời thay vì cấp access key dài hạn.",
            },
            {
                "title": "AWS SDKs — Standardized credential providers",
                "url": "https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html",
                "note": "Chuỗi tìm credential dừng tại nguồn hợp lệ; khác biệt SDK.",
            },
            {
                "title": "Boto3 — Credentials",
                "url": "https://docs.aws.amazon.com/boto3/latest/guide/credentials.html",
                "note": "Boto3 tìm nguồn credential theo thứ tự; IAM role EC2 khi không có nguồn ưu tiên hơn.",
            },
            {
                "title": "AWS IAM — Policy evaluation logic",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html",
                "note": "Explicit deny thắng allow trong quá trình đánh giá quyền.",
            },
            {
                "title": "Amazon S3 — Bucket policy examples using condition keys",
                "url": "https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html",
                "note": "Điều kiện s3:prefix khi list và phạm vi object ARN.",
            },
            {
                "title": "AWS IAM — IAM roles",
                "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html",
                "note": "Redirects to IAM roles; trust policy and permission policy serve different purposes.",
            },
        ],
    },
]


QUESTIONS = [
    {
        "id": "sys-sec-vp-layout",
        "title": vi("Thu hẹp phạm vi xóa"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn cách tách định danh khỏi fact khi giữ lịch sử nghiệp vụ."),
        "tags": ["pattern:vertical-partitioner", "tool:postgresql"],
        "prompt": vi(
            "Bảng `order_history` ngày 15/11/2026 có 20 triệu đơn của một triệu khách. Email và số điện thoại của `c17` lặp lại trên 240 đơn. Công ty được phép giữ mã đơn và số tiền, nhưng phải xóa thuộc tính liên hệ trong 24 giờ. Nhóm được đổi schema và muốn giảm số vị trí lưu thông tin liên hệ trong dữ liệu hiện hành. Báo cáo doanh thu không cần các thuộc tính này. Bạn chọn cách tổ chức bảng nào?"
        ),
        "hints": [
            vi("Báo cáo doanh thu chỉ cần thông tin nghiệp vụ."),
            vi("Thuộc tính liên hệ đang lặp theo mỗi đơn."),
        ],
        "options": [
            opt(
                "Tách hồ sơ theo khóa khách ngẫu nhiên; fact chỉ giữ mã nối và dữ liệu đơn, xóa hồ sơ khi có yêu cầu.",
                "Một dòng hồ sơ thay thế 240 lần lặp mà vẫn giữ nguyên fact.",
            ),
            opt(
                "Tách lịch sử theo ngày và bổ sung index theo khách; cập nhật thông tin liên hệ trong mọi partition có đơn.",
                "Định vị nhanh hơn nhưng thuộc tính liên hệ vẫn lặp theo đơn.",
            ),
            opt(
                "Tách hồ sơ riêng theo email; fact dùng email làm khóa nối để không phải sao chép số điện thoại.",
                "Email trực tiếp vẫn xuất hiện trên 240 dòng fact.",
            ),
            opt(
                "Tạo bảng hồ sơ và giữ bản sao email trong fact để báo cáo không phải nối; cập nhật cả hai bảng khi xóa.",
                "Vẫn phải sửa mọi bản sao email, trái mục tiêu thu hẹp phạm vi.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Yêu cầu là giữ 240 đơn chứ không giữ 240 bản sao của mỗi thuộc tính liên hệ. Nếu hồ sơ chỉ có một dòng trên mỗi khách, việc loại bỏ liên hệ khỏi dữ liệu hiện hành có thể thực hiện trên bảng riêng. Khóa ngẫu nhiên cho phép truy vấn nối khi có quyền mà không cần đưa email vào fact. Phạm vi backup, raw và các bản xuất vẫn phải được xử lý độc lập."
        ),
        "tradeoff": vi("Đổi schema và bổ sung phép nối cho nghiệp vụ cần liên hệ."),
        "changes_when": vi(
            "Nếu không thể thay schema, có thể phải sửa trực tiếp các dòng hiện có."
        ),
        "follow_up": vi("Bạn sẽ xử lý hồ sơ có nhiều phiên bản lịch sử như thế nào?"),
    },
    {
        "id": "sys-sec-vp-replay",
        "title": vi("Hồ sơ xuất hiện lại sau xóa"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Ngăn replay và writer đồng thời tái tạo hồ sơ đã xóa."),
        "tags": ["pattern:vertical-partitioner", "tool:postgresql"],
        "prompt": vi(
            "Lúc 09:00 ngày 15/11/2026, job xóa dòng `customer_private` của `c17` và giữ 240 dòng trong `order_fact`. Lúc 09:10, một job phục hồi đọc raw trước thời điểm xóa. Có hai writer hoạt động đồng thời, đều ghi PostgreSQL 16. Không được xóa fact; mọi writer có thể được sửa trong tuần này. Một phép kiểm tra sổ xóa ở đầu job có thể cách lúc ghi nhiều phút. Bạn chọn giao thức ghi nào để ngăn hồ sơ tái xuất hiện?"
        ),
        "hints": [
            vi("Raw cũ vẫn còn thuộc tính liên hệ."),
            vi("Kiểm tra và ghi có thể cách nhau nhiều phút."),
            vi("Hai writer có thể cùng chạm một khóa khách."),
        ],
        "options": [
            opt(
                "Ghi sổ và xóa cùng transaction; writer đọc sổ ở đầu job rồi nạp các hồ sơ còn hợp lệ khi tính xong.",
                "Một yêu cầu xóa mới có thể commit sau lần đọc sổ.",
            ),
            opt(
                "Đồng bộ theo khách; ghi sổ và xóa cùng transaction, writer kiểm tra sổ trước khi ghi trong cùng phạm vi khóa.",
                "Cùng giao thức loại bỏ khoảng trống giữa kiểm tra và ghi.",
            ),
            opt(
                "Đồng bộ theo khóa khách khi xóa; writer giữ cache sổ một giờ và ghi theo danh sách chưa bị xóa.",
                "Cache có thể cũ dù thao tác xóa đã được đồng bộ.",
            ),
            opt(
                "Ghi sổ xóa và cho phép replay bình thường; chạy một job sửa hồ sơ theo sổ sau mỗi lần nạp.",
                "Tạo khoảng thời gian dữ liệu đã xóa lại có thể đọc được.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Sổ xóa lưu quyết định nghiệp vụ nhưng không tự bảo vệ writer chạy đồng thời. Writer có thể đọc trạng thái chưa xóa, sau đó ghi hồ sơ khi transaction xóa đã commit. Vì vậy mọi đường ghi phải phối hợp theo cùng khóa khách, kiểm tra quyết định trong phạm vi được đồng bộ và từ chối bản raw cũ. Việc gộp sổ xóa với thao tác xóa trong database hỗ trợ tính nhất quán."
        ),
        "tradeoff": vi("Đồng bộ theo khóa tăng chi phí phối hợp khi nhiều writer chạm cùng khách."),
        "changes_when": vi(
            "Nếu không thể sửa tất cả writer, cần chặn đường ghi không tuân thủ trước khi công bố hoàn tất."
        ),
        "follow_up": vi("Bạn sẽ thiết kế một phép thử crash giữa việc đọc sổ và ghi hồ sơ ra sao?"),
        "spoken": vi(
            "Tôi sẽ giữ một sổ quyết định xóa. Các writer phải cùng tuân thủ cơ chế đồng bộ theo khóa khách. Tôi kiểm tra sổ ngay trong phạm vi được bảo vệ, không chỉ lúc bắt đầu job. Fact được giữ nguyên nếu chính sách cho phép. Sau đó tôi thử lại bằng raw cũ để chứng minh hồ sơ không xuất hiện lại."
        ),
    },
    {
        "id": "sys-sec-vp-evidence",
        "title": vi("Phạm vi chứng minh yêu cầu xóa"),
        "kind": "single",
        "node": P("vertical-partitioner"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế bằng chứng hoàn tất tách khỏi xóa dòng hiện hành."),
        "tags": ["pattern:vertical-partitioner", "tool:postgresql"],
        "prompt": vi(
            "Đội đã chuyển 20 triệu dòng `order_history` sang `order_fact` và `customer_private`. Yêu cầu của `c17` ngày 15/11/2026 cho phép giữ 240 đơn nhưng buộc loại bỏ email và điện thoại trong 24 giờ, kể cả file xuất đang phục vụ. Backup hạn chế được phép giữ bảy ngày nếu quá trình restore áp dụng lại sổ xóa. Raw chưa tách vẫn còn trong vùng nạp. Nhóm có thể sửa quy trình phát hành và phục hồi nhưng chưa thể đổi công cụ backup. Bạn xác định điều kiện hoàn tất nào?"
        ),
        "hints": [
            vi("Phạm vi file đang phục vụ khác với backup hạn chế."),
            vi("Raw chưa tách vẫn chứa thông tin liên hệ."),
            vi("Chính sách cho phép giữ fact đã được đánh giá riêng."),
        ],
        "options": [
            opt(
                "Đối soát hồ sơ và mọi file phục vụ; giữ backup bảy ngày rồi hoàn tất, coi raw là dữ liệu nguồn không thuộc yêu cầu.",
                "Raw chưa tách là bản sao thuộc phạm vi cần xử lý.",
            ),
            opt(
                "Đối soát hồ sơ, raw và file phục vụ; giữ backup bảy ngày nhưng cho phép restore nguyên trạng trước khi xử lý lại.",
                "Restore có thể làm thuộc tính liên hệ tái xuất hiện.",
            ),
            opt(
                "Đối soát hồ sơ, raw và file phục vụ; xác minh sổ xóa khi restore; theo dõi thời hạn backup riêng với trạng thái hoàn tất.",
                "Phân biệt các phạm vi và điều kiện giữ backup được phê duyệt.",
            ),
            opt(
                "Đối soát toàn bộ bản sao và xóa luôn 240 dòng fact; không giữ backup có chứa hồ sơ để đơn giản hóa quy trình.",
                "Vi phạm yêu cầu giữ fact và bỏ qua ngoại lệ backup đã được phê duyệt.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Xóa dòng hồ sơ chỉ là bằng chứng của một kho. Phạm vi yêu cầu còn gồm raw và các file đang phục vụ; chúng cần kết quả đối soát trong hạn 24 giờ. Backup được phép giữ theo một điều kiện cụ thể, vì vậy cần ghi riêng thời hạn và kiểm thử restore áp dụng sổ xóa. Các fact đã được phép giữ không phải bị xóa chỉ để đơn giản hóa kiểm toán."
        ),
        "tradeoff": vi(
            "Quản lý bằng chứng nhiều kho làm tăng chi phí vận hành nhưng tránh báo hoàn tất sai."
        ),
        "changes_when": vi(
            "Nếu chính sách không cho giữ bất kỳ bản sao nào sau 24 giờ, phải đổi vòng đời backup."
        ),
        "follow_up": vi(
            "Bạn phân biệt bằng chứng truy vấn không thấy và bằng chứng hủy file như thế nào?"
        ),
        "spoken": vi(
            "Tôi bắt đầu bằng phạm vi dữ liệu phải loại bỏ. Tôi đối soát hồ sơ, raw và bản xuất đang phục vụ. Backup có ngoại lệ nên tôi quản lý thời hạn riêng và kiểm tra quy trình restore. Tôi không xóa fact được phép giữ. Chỉ khi các điều kiện tương ứng có bằng chứng thì mới công bố trạng thái hoàn tất."
        ),
    },
    {
        "id": "sys-sec-io-scope",
        "title": vi("Giữ các sự kiện không thuộc yêu cầu"),
        "kind": "single",
        "node": P("in-place-overwriter"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Chọn phạm vi predicate thay vì bỏ cả partition."),
        "tags": ["pattern:in-place-overwriter", "tool:iceberg"],
        "prompt": vi(
            "Trong bảng `support_events` ngày 15/11/2026, 18 sự kiện của `c42` nằm trên sáu partition ngày. Mỗi ngày chứa khoảng 5 GB và còn nhiều khách khác. Bảng Iceberg 1.9.0 đang phục vụ các ứng dụng qua Spark 3.5; extensions đã bật và nhóm chưa thể đổi schema trong tháng. Yêu cầu hiện tại chỉ là loại bỏ 18 sự kiện khỏi phiên bản hiện hành, không mất dòng khác. Bạn chọn thao tác nào cho bước sửa bảng?"
        ),
        "hints": [
            vi("Partition ngày còn sự kiện của khách khác."),
            vi("Không được thay đổi giao diện bảng hiện hành."),
        ],
        "options": [
            opt(
                "Xóa sáu partition theo ngày rồi đưa lại dữ liệu tổng hợp của các khách khác từ bảng báo cáo.",
                "Dữ liệu tổng hợp không tái tạo các sự kiện gốc.",
            ),
            opt(
                "Tạo bảng lọc theo khách và chuyển ứng dụng sang bảng mới; giữ bảng hiện tại để phục vụ rollback.",
                "Ứng dụng chưa thể đổi giao diện và bản hiện hành vẫn chứa dòng.",
            ),
            opt(
                "Giữ nguyên bảng và áp một view lọc `c42`; tiếp tục cho các ứng dụng đọc trực tiếp bảng nếu cần.",
                "View không sửa phiên bản hiện hành theo yêu cầu.",
            ),
            opt(
                "Thực hiện DELETE theo `customer_id` trên bảng hiện có, đối soát kết quả theo snapshot và giữ các dòng không khớp.",
                "Predicate nhắm đúng các sự kiện thuộc khách.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Predicate theo khách xác định đúng tập cần loại bỏ, còn partition ngày chỉ là một cách tổ chức lưu trữ. Vì trong sáu ngày có nhiều người, xóa cả partition làm mất các sự kiện ngoài phạm vi. Iceberg có thể thực hiện thao tác xóa theo điều kiện khi Spark được cấu hình phù hợp. Snapshot mới cần được đối soát để xác nhận rằng chỉ các bản ghi mục tiêu biến mất."
        ),
        "tradeoff": vi("Rewrite file có thể đọc và ghi nhiều hơn kích thước của 18 dòng."),
        "changes_when": vi(
            "Nếu predicate bao phủ toàn bộ partition cần xóa, thay đổi metadata có thể đủ cho phiên bản hiện hành."
        ),
        "follow_up": vi("Bạn sẽ chọn snapshot nào để làm mốc đối soát?"),
    },
    {
        "id": "sys-sec-io-history",
        "title": vi("Hai phiên bản cùng tồn tại"),
        "kind": "single",
        "node": P("in-place-overwriter"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Nhận diện lịch sử vẫn giữ dữ liệu sau commit."),
        "tags": ["pattern:in-place-overwriter", "tool:iceberg"],
        "prompt": vi(
            "Sau lệnh xóa 18 dòng của `c42` lúc 08:05 ngày 15/11/2026, `support_events` có snapshot S11 không còn các dòng này. S10 vẫn được giữ bảy ngày theo chính sách hạn chế lịch sử. Bucket S3 có versioning. Chủ hệ thống yêu cầu báo hai trạng thái riêng: đã sửa dữ liệu hiện hành và đã hủy bản sao trong phạm vi. Nhóm không được xóa file đang có tham chiếu hợp lệ. Bạn chọn cách cập nhật trạng thái nào?"
        ),
        "hints": [
            vi("S10 vẫn là snapshot hợp lệ."),
            vi("Delete marker không nhất thiết hủy phiên bản cũ của object."),
            vi("Hai trạng thái có tiêu chí khác nhau."),
        ],
        "options": [
            opt(
                "Ghi logical_removed sau đối soát S11; ghi purged khi hết tham chiếu, bảo trì xong và xác minh object version.",
                "Không đánh đồng commit với hủy các bản sao.",
            ),
            opt(
                "Ghi logical_removed sau đối soát S11; khi chạy expire snapshots thành công, ghi purged mà không kiểm tra versioning của bucket.",
                "Phiên bản object cũ có thể còn dù bảo trì bảng hoàn tất.",
            ),
            opt(
                "Ghi logical_removed và purged khi S11 commit; giữ S10 bảy ngày trong vùng hạn chế cho nhu cầu phục hồi.",
                "S10 còn giữ dữ liệu nên chưa thể ghi purged.",
            ),
            opt(
                "Ghi logical_removed sau S11; xóa trực tiếp các object cũ ngay và ghi purged trước khi kiểm tra snapshot giữ lại.",
                "Có thể phá hỏng snapshot hợp lệ vẫn tham chiếu file.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Snapshot mới xác định những gì truy vấn hiện hành nhìn thấy, không chứng minh dữ liệu cũ đã bị hủy. S10 còn hợp lệ nên các file được tham chiếu có thể vẫn cần giữ. Khi hết thời hạn, bảo trì Iceberg và kiểm tra các tham chiếu là bước cần thiết. Nếu S3 lưu phiên bản object, việc xác minh phải bao gồm cả các phiên bản cũ trước khi ghi trạng thái hủy."
        ),
        "tradeoff": vi("Giữ lịch sử giúp phục hồi nhưng kéo dài thời gian còn bản sao."),
        "changes_when": vi(
            "Nếu không có ngoại lệ lưu lịch sử, cần thiết kế thời hạn ngắn hơn trước khi nhận SLA xóa."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra danh sách snapshot và object version theo thứ tự nào?"),
    },
    {
        "id": "sys-sec-io-sla",
        "title": vi("Cam kết thời hạn hủy dữ liệu"),
        "kind": "single",
        "node": P("in-place-overwriter"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Đánh giá mâu thuẫn SLA purge và lịch sử được giữ."),
        "tags": ["pattern:in-place-overwriter", "tool:iceberg"],
        "prompt": vi(
            "Bảng `support_events` ngày 15/11/2026 có 90 partition, mỗi partition khoảng 5 GB. Sau khi xóa 18 dòng của `c42`, S10 vẫn giữ dữ liệu trước sửa. Chính sách mới yêu cầu hủy mọi bản sao thuộc phạm vi trong 24 giờ, không còn ngoại lệ bảy ngày. Vận hành hiện giữ snapshot và S3 object version bảy ngày, chưa có quy trình hủy file xuất. Chủ hệ thống muốn cam kết SLA ngay mà không sửa vòng đời lưu trữ. Bạn phản hồi bằng thiết kế nào?"
        ),
        "hints": [
            vi("SLA mới bao gồm bản sao và lịch sử."),
            vi("Retention hiện tại dài hơn thời hạn được yêu cầu."),
            vi("Không được xóa file còn cần cho snapshot hợp lệ."),
        ],
        "options": [
            opt(
                "Giữ xóa theo predicate và rút quyền đọc lịch sử ngay; giữ retention bảy ngày, cam kết purge khi quyền truy cập bị thu hồi.",
                "Thu hồi quyền không thỏa yêu cầu hủy mọi bản sao.",
            ),
            opt(
                "Xóa theo predicate; sửa vòng đời lịch sử, object version và file xuất, kiểm chứng hạn 24 giờ trước cam kết.",
                "Giải quyết cả phạm vi hiện hành và thời gian lưu vật lý.",
            ),
            opt(
                "Giữ xóa theo predicate và expire mọi snapshot cũ trong 24 giờ; tiếp tục giữ object version và file xuất theo lịch bảy ngày.",
                "Các bản sao ngoài snapshot vẫn tồn tại quá SLA.",
            ),
            opt(
                "Xóa 18 dòng và chuyển bảng sang key mới; giữ key cũ và mọi phiên bản để phục hồi, cam kết purge khi mã hóa lại.",
                "Giữ key và bản sao cũ không đáp ứng yêu cầu hủy.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Một thiết kế không thể đồng thời bảo đảm hủy mọi bản sao trong 24 giờ và chủ động giữ chúng bảy ngày. Xóa predicate vẫn hữu ích cho việc sửa dữ liệu hiện hành, nhưng điều kiện cam kết phải bao gồm lịch sử bảng, phiên bản object và file xuất. Cần xác định cơ chế bảo trì, phạm vi được phép hủy và bằng chứng trong thời hạn mới trước khi công bố SLA."
        ),
        "tradeoff": vi("Rút ngắn retention giảm khả năng time travel và phục hồi."),
        "changes_when": vi(
            "Nếu có ngoại lệ hợp lệ cho lịch sử hạn chế, hai trạng thái có thể có thời hạn khác nhau."
        ),
        "follow_up": vi(
            "Bạn sẽ báo cáo trường hợp một bản sao không thể hủy đúng hạn như thế nào?"
        ),
        "spoken": vi(
            "Tôi chưa cam kết thời hạn hủy trong khi retention còn bảy ngày. Tôi vẫn sửa bản hiện hành theo predicate. Sau đó tôi rà từng phạm vi bản sao và thay chính sách lưu tương ứng. Tôi kiểm thử khả năng hủy và đối soát trước khi nhận SLA. Khả năng phục hồi cần được đánh giá lại cùng thay đổi đó."
        ),
    },
    {
        "id": "sys-sec-fg-columns",
        "title": vi("Một role đọc ba cột"),
        "kind": "single",
        "node": P("fine-grained-accessor"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Phân biệt quyền lọc dòng và quyền đọc cột."),
        "tags": ["pattern:fine-grained-accessor", "tool:postgresql"],
        "prompt": vi(
            "Dashboard dùng `branch_orders` ngày 15/11/2026 với 600.000 dòng của ba chi nhánh. Analyst miền Bắc chỉ được xem 200.000 dòng miền Bắc và ba cột `order_id`, `branch_id`, `amount`. Công cụ xuất báo cáo có thể gửi SQL trực tiếp bằng role của analyst, nên không thể dựa vào bộ lọc giao diện. Role không phải owner, superuser hay BYPASSRLS, và không có quyền rộng khác. Bạn chọn cách thực thi quyền nào?"
        ),
        "hints": [
            vi("Hai giới hạn độc lập là chi nhánh và cột."),
            vi("Công cụ có thể gửi SQL trực tiếp."),
        ],
        "options": [
            opt(
                "Bật RLS theo branch_id cho role miền Bắc và cấp SELECT cả bảng; ẩn email tại dashboard và công cụ xuất.",
                "Truy vấn trực tiếp vẫn có quyền đọc email.",
            ),
            opt(
                "Cấp SELECT ba cột cần thiết; áp bộ lọc branch_id ở mọi dashboard và yêu cầu công cụ xuất dùng cùng filter.",
                "Role vẫn có thể truy vấn trực tiếp tất cả chi nhánh.",
            ),
            opt(
                "Bật RLS theo branch_id cho role miền Bắc và cấp SELECT ba cột cần thiết, không cấp SELECT cấp bảng.",
                "Policy và column grant thực thi cả hai phạm vi.",
            ),
            opt(
                "Cấp SELECT cả bảng và tạo view miền Bắc không có email; cho phép analyst dùng view hoặc bảng tùy truy vấn.",
                "Đường đọc bảng trực tiếp bỏ qua ranh giới view.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Giới hạn chi nhánh và giới hạn cột là hai điều kiện riêng. RLS trên bảng có thể áp phạm vi dòng cho role, trong khi grant theo cột giới hạn các thuộc tính được yêu cầu. Nếu chỉ thực thi một điều kiện, điều kiện kia vẫn phụ thuộc ứng dụng. Vì analyst có quyền gửi SQL trực tiếp, thiết kế phải bảo vệ cả truy vấn không đi qua dashboard."
        ),
        "tradeoff": vi(
            "Quyền chi tiết cần kiểm thử bằng role thật và duy trì khi schema thay đổi."
        ),
        "changes_when": vi(
            "Nếu người dùng không có quyền đọc bảng trực tiếp, một giao diện truy vấn hạn chế có thể đủ."
        ),
        "follow_up": vi("Bạn sẽ kiểm thử `SELECT email` và truy vấn chi nhánh khác như thế nào?"),
    },
    {
        "id": "sys-sec-fg-grant",
        "title": vi("Grant mới làm lộ cột"),
        "kind": "single",
        "node": P("fine-grained-accessor"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Chẩn đoán quyền cấp bảng vẫn cho đọc cột."),
        "tags": ["pattern:fine-grained-accessor", "tool:postgresql"],
        "prompt": vi(
            "Lúc 09:00 ngày 15/11/2026, `analyst_north` truy vấn `branch_orders` và chỉ thấy ba cột được phép. Lúc 09:10, role nhận thêm SELECT cấp bảng qua membership để phục vụ một công cụ mới. RLS miền Bắc vẫn áp dụng, nhưng analyst đọc được email của 200.000 dòng. Quản trị viên có thể thay membership và grant, song không được sửa dữ liệu hay vô hiệu hóa công cụ xuất. Bạn chọn cách khôi phục đúng phạm vi quyền nào?"
        ),
        "hints": [
            vi("Policy theo dòng vẫn hoạt động."),
            vi("Grant cấp bảng bao phủ cả email."),
            vi("Cần rà quyền từ membership, không chỉ grant trực tiếp."),
        ],
        "options": [
            opt(
                "Revoke SELECT trên cột email cho analyst; giữ membership có SELECT cấp bảng và kiểm thử lại các truy vấn miền Bắc.",
                "Revoke cột không phủ định quyền cấp bảng còn hiệu lực.",
            ),
            opt(
                "Ép FORCE ROW LEVEL SECURITY cho bảng; giữ grant cấp bảng qua membership và kiểm thử truy vấn email miền Bắc.",
                "RLS không thay đổi phạm vi cột được cấp quyền.",
            ),
            opt(
                "Tạo view không có email cho công cụ xuất; giữ membership cấp bảng để các dashboard cũ hoạt động bình thường.",
                "Analyst vẫn có đường truy vấn bảng trực tiếp.",
            ),
            opt(
                "Bỏ quyền SELECT cấp bảng qua membership; giữ RLS, cấp ba cột và thử lại bằng role thực tế.",
                "Xóa đường cấp quyền rộng và giữ cả hai điều kiện.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Việc role nhìn thấy email trong phạm vi miền Bắc cho thấy policy dòng vẫn thực thi nhưng quyền cột đã rộng hơn. PostgreSQL coi quyền SELECT cấp bảng là quyền đọc các cột của bảng, nên thu hồi một grant riêng ở cột không giải quyết được membership rộng. Cần loại bỏ đường cấp quyền đó, giữ grant giới hạn và kiểm thử bằng danh tính thực của analyst."
        ),
        "tradeoff": vi(
            "Sửa membership có thể ảnh hưởng ứng dụng khác dùng chung role; cần kiểm kê trước."
        ),
        "changes_when": vi(
            "Nếu công cụ mới thật sự cần email, nên dùng role riêng với phạm vi được phê duyệt."
        ),
        "follow_up": vi("Bạn sẽ phát hiện quyền gián tiếp qua role nào khi audit?"),
    },
    {
        "id": "sys-sec-fg-object",
        "title": vi("File xuất ngoài ranh giới truy vấn"),
        "kind": "single",
        "node": P("fine-grained-accessor"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Chọn ranh giới quyền phù hợp khi cho tải Parquet trực tiếp."),
        "tags": ["pattern:fine-grained-accessor", "tool:s3"],
        "prompt": vi(
            "Đội muốn xuất `branch_orders` ngày 15/11/2026 sang S3 cho analyst tải trực tiếp. Bản hiện tại là một file Parquet chứa 600.000 dòng và email của cả ba chi nhánh. Role miền Bắc chỉ được xem 200.000 dòng cùng ba cột nghiệp vụ, không được dùng giao diện truy vấn từ xa. Nhóm có thể tạo file riêng nhưng không thể đổi client tải file. Quyền ListBucket và GetObject có thể cấu hình độc lập. Bạn chọn thiết kế phân quyền nào?"
        ),
        "hints": [
            vi("Một file được tải có thể chứa cả dữ liệu ngoài phạm vi."),
            vi("Giới hạn list không tự giới hạn get."),
            vi("Không thể yêu cầu analyst dùng query gateway."),
        ],
        "options": [
            opt(
                "Tạo file miền Bắc ba cột; giới hạn GetObject theo ARN Bắc, giới hạn ListBucket riêng nếu cần.",
                "File và quyền tải cùng khớp phạm vi dữ liệu được phép.",
            ),
            opt(
                "Tạo file miền Bắc ba cột; giới hạn ListBucket theo prefix Bắc nhưng giữ GetObject trên toàn bucket để client tương thích.",
                "Biết object key khác vẫn có thể dẫn đến đọc ngoài phạm vi.",
            ),
            opt(
                "Tạo file miền Bắc chứa đủ cột; cấp GetObject đúng ARN và yêu cầu client bỏ email khi hiển thị báo cáo.",
                "File tải về vẫn chứa email, trái ràng buộc cột.",
            ),
            opt(
                "Tạo file ba cột chứa cả ba miền; cấp GetObject đúng ARN, dùng metadata miền Bắc để client lọc các dòng.",
                "Client được nhận cả 600.000 dòng trước khi lọc.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Quyền lấy object không áp một policy dòng bên trong file đã tải. Vì không thể chuyển sang giao diện truy vấn, phải chuẩn bị object có nội dung phù hợp trước khi trao quyền đọc. Phạm vi ARN của GetObject và điều kiện liệt kê cần thiết kế riêng. Chỉ hạn chế tên hiện trong danh sách không ngăn việc đọc một object khác nếu quyền GetObject vẫn rộng."
        ),
        "tradeoff": vi("Tạo nhiều bản xuất làm tăng lưu trữ và cần theo dõi vòng đời của chúng."),
        "changes_when": vi(
            "Nếu người dùng có thể dùng query gateway được kiểm soát, không nhất thiết phải nhân bản file theo chi nhánh."
        ),
        "follow_up": vi(
            "Bạn kiểm tra quyền đọc khi analyst biết chính xác key của object miền Nam ra sao?"
        ),
        "spoken": vi(
            "Tôi coi file tải trực tiếp là ranh giới dữ liệu. Tôi tạo bản xuất miền Bắc chỉ gồm các cột được duyệt. Tôi giới hạn quyền GetObject theo phạm vi của bản xuất. Quyền liệt kê được kiểm soát riêng. Tôi sẽ thử cả trường hợp đọc một key ngoài phạm vi đã biết trước."
        ),
    },
    {
        "id": "sys-sec-en-gates",
        "title": vi("Hai ranh giới khi tải object"),
        "kind": "single",
        "node": P("encryptor"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Nhận ra quyền giải mã tách khỏi quyền đọc object."),
        "tags": ["pattern:encryptor", "tool:s3"],
        "prompt": vi(
            "Ngày 15/11/2026, `payout_exports` có 400 file trên S3, trong đó 100 file mới dùng SSE-KMS với customer-managed key `finance-key`. Role kiểm kê chỉ cần liệt kê tên và kích thước, nhưng vừa nhận nhầm GetObject trên nhóm file mới. Role này không có `kms:Decrypt` qua bất kỳ policy nào. Đội tài chính có quyền đọc và giải mã, kết nối TLS đã được thiết lập. Bạn mô tả khả năng truy xuất của hai role thế nào?"
        ),
        "hints": [
            vi("File mới dùng SSE-KMS chứ không phải SSE-S3."),
            vi("Quyền S3 và quyền KMS là hai phạm vi khác nhau."),
        ],
        "options": [
            opt(
                "Cả hai tải được plaintext nhóm mới vì GetObject là quyền đọc; KMS chỉ tham gia lúc ghi object vào bucket.",
                "KMS Decrypt vẫn cần khi download object SSE-KMS.",
            ),
            opt(
                "Finance tải được nhóm mới; kiểm kê có quyền S3 nhưng thiếu Decrypt nên không tải được plaintext.",
                "Download SSE-KMS cần quyền Decrypt bên cạnh quyền S3.",
            ),
            opt(
                "Cả hai bị chặn đọc nhóm mới cho đến khi được cấp GenerateDataKey; Decrypt chỉ áp dụng cho thao tác upload.",
                "GenerateDataKey không phải quyền KMS được yêu cầu để download thông thường.",
            ),
            opt(
                "Tài chính tải được file, kiểm kê tải ciphertext và tự giải mã nếu biết ARN của key đã dùng.",
                "ARN không cấp quyền giải mã; API download thông thường không trả ciphertext theo cách đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "SSE-KMS thêm một điều kiện về quyền sử dụng key khi đọc dữ liệu. Role kiểm kê được cấp nhầm quyền S3 nhưng không có quyền giải mã, nên yêu cầu tải nhóm object mới không đáp ứng điều kiện đó. Role tài chính được cấp cả hai quyền cần thiết. TLS bảo vệ kết nối khi truyền và không thay thế điều kiện cấp quyền giải mã khi lấy object."
        ),
        "tradeoff": vi("Quản lý key riêng tăng công sức cấu hình và kiểm thử quyền đọc ghi."),
        "changes_when": vi(
            "Nếu object dùng SSE-S3, ranh giới customer-managed KMS key của ví dụ không áp dụng."
        ),
        "follow_up": vi(
            "Bạn kiểm thử quyền của role kiểm kê mà không đọc dữ liệu thật như thế nào?"
        ),
    },
    {
        "id": "sys-sec-en-migrate",
        "title": vi("Dữ liệu tồn tại trước cấu hình mới"),
        "kind": "single",
        "node": P("encryptor"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Xác minh cơ chế mã hóa của từng nhóm object lịch sử."),
        "tags": ["pattern:encryptor", "tool:s3"],
        "prompt": vi(
            "Lúc 08:30 ngày 15/11/2026, job `payout_exports` chuyển upload mới sang SSE-KMS với `finance-key`. Trong 400 file có 300 file cũ dùng SSE-S3 và 100 file mới dùng key này. Cả nhóm file đều phải được bảo vệ bằng ranh giới quyền giải mã riêng; lịch đối soát không cho phép ngừng đọc toàn bộ kho. Nhóm có thể tạo phiên bản thay thế theo kế hoạch và kiểm tra metadata. Bạn chọn cách thực hiện nào?"
        ),
        "hints": [
            vi("Cấu hình upload mới không chứng minh trạng thái object cũ."),
            vi("Finance cần đọc được dữ liệu trong thời gian chuyển đổi."),
            vi("Cần xác minh theo nhóm và phiên bản object."),
        ],
        "options": [
            opt(
                "Đặt default encryption thành SSE-KMS, kiểm thử finance trên 100 file mới và xác nhận bucket đã có cấu hình mới.",
                "Cấu hình mới không đổi cơ chế bảo vệ của 300 file cũ.",
            ),
            opt(
                "Chuyển 300 file cũ sang SSE-KMS, giữ quyền đọc các phiên bản SSE-S3 trước đó cho inventory để hỗ trợ đối soát.",
                "Các phiên bản cũ vẫn không có ranh giới giải mã bắt buộc.",
            ),
            opt(
                "Kiểm kê và chuyển 300 file cũ; kiểm tra version, thử quyền finance rồi bỏ đường đọc cũ.",
                "Bao phủ nhóm cũ và kiểm soát chuyển đổi không gián đoạn.",
            ),
            opt(
                "Chuyển 300 file cũ sang SSE-KMS và thu hồi toàn bộ quyền đọc của finance đến khi kiểm kê kết thúc.",
                "Bảo vệ phạm vi cũ nhưng vi phạm yêu cầu không ngừng đọc.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Cơ chế mã hóa của object được ghi từ trước không thể suy ra từ cấu hình upload hiện tại. Nhóm cần xử lý 300 file SSE-S3 và mọi phiên bản thuộc phạm vi, đồng thời kiểm thử role tài chính có quyền với key mới. Chỉ sau khi kiểm tra rằng các đường đọc còn được phép phù hợp với chính sách mới thì mới thu hồi đường cũ."
        ),
        "tradeoff": vi("Chuyển object lịch sử tốn I/O và có thể ảnh hưởng thời gian đối soát."),
        "changes_when": vi(
            "Nếu chỉ yêu cầu áp dụng cho upload tương lai, nhóm cũ có thể có chính sách riêng."
        ),
        "follow_up": vi("Bạn theo dõi một object còn phiên bản SSE-S3 bằng bằng chứng nào?"),
    },
    {
        "id": "sys-sec-en-boundary",
        "title": vi("Quyền đọc sau khi giải mã"),
        "kind": "single",
        "node": P("encryptor"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Phân biệt mã hóa với kiểm soát việc sử dụng plaintext."),
        "tags": ["pattern:encryptor", "tool:s3"],
        "prompt": vi(
            "Đội tài chính đọc `payout_exports` ngày 15/11/2026 qua `finance-key`, gồm 400 file cần giữ để đối soát. Nhóm phát hiện ứng dụng được cấp quyền hợp lệ ghi số tài khoản vào log mà đội kiểm kê có quyền đọc. Không thể bỏ quyền tải file của finance, và chính sách cấm kiểm kê đọc thông tin nhận tiền ở bất kỳ bản sao đang phục vụ nào. Nhóm được sửa ứng dụng và quyền log. Bạn chọn cách xử lý nào?"
        ),
        "hints": [
            vi("Ứng dụng finance đã được phép nhận plaintext."),
            vi("Log là một ranh giới dữ liệu khác."),
            vi("Không được bỏ quyền đối soát hợp lệ."),
        ],
        "options": [
            opt(
                "Đổi key KMS cho mọi file, giữ quyền finance và inventory trên log; tiếp tục ghi thông tin tài khoản để hỗ trợ debug.",
                "Đổi key object không bảo vệ plaintext trong log.",
            ),
            opt(
                "Mã hóa log bằng key riêng và vẫn cấp quyền giải mã log cho inventory để họ tiếp tục kiểm kê và debug.",
                "Inventory vẫn đọc được nội dung bị cấm.",
            ),
            opt(
                "Thu hồi quyền giải mã của finance và giữ log để truy vết; chỉ cấp quyền tải file khi có yêu cầu thủ công.",
                "Vi phạm quyền truy cập liên tục cần cho đối soát.",
            ),
            opt(
                "Giữ SSE-KMS và quyền finance; bỏ dữ liệu nhạy cảm khỏi log, thu hẹp quyền log, xử lý log cũ.",
                "Chặn đường lộ plaintext mà không làm mất khả năng đối soát.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Mã hóa ở kho lưu trữ giới hạn một đường truy xuất, nhưng ứng dụng finance được cấp quyền hợp lệ vẫn nhận nội dung rõ. Khi nội dung đi vào log, chính sách của object gốc không còn quyết định ai đọc được bản sao. Cần sửa nguồn phát sinh log, thu hẹp quyền đọc và xử lý log cũ, trong khi vẫn giữ đường đối soát được phép."
        ),
        "tradeoff": vi(
            "Giảm dữ liệu log có thể làm chẩn đoán khó hơn; nên giữ mã tham chiếu không nhạy cảm."
        ),
        "changes_when": vi(
            "Nếu finance không cần plaintext, có thể thiết kế xử lý trong vùng hạn chế hơn."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra cache và file tạm của ứng dụng ra sao?"),
        "spoken": vi(
            "Tôi sẽ không đổi key chỉ để chữa lỗi log. Finance cần quyền giải mã hợp lệ để đối soát. Tôi xử lý đường sinh log và phạm vi quyền đọc log riêng. Bản log đã phát sinh cũng cần được kiểm kê. Sau đó tôi kiểm tra các bản sao khác như cache và file tạm."
        ),
    },
    {
        "id": "sys-sec-an-grain",
        "title": vi("Chọn mức chi tiết bản xuất"),
        "kind": "single",
        "node": P("anonymizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn dữ liệu nhóm phù hợp với mục đích chia sẻ."),
        "tags": ["pattern:anonymizer", "tool:sql"],
        "prompt": vi(
            "Bản `store_visits` ngày 15/11/2026 có 80.000 lượt ghé và chứa tuổi, khu vực, thời điểm cùng mã khách. Đối tác chỉ cần số khách khác nhau và tổng chi tiêu theo cửa hàng, tuần, nhóm tuổi; không cần phân tích từng lượt. Một nhóm nhỏ có thông tin thời điểm rất dễ liên hệ với người đã biết lịch ghé. Nhóm có thể tạo bảng tổng hợp nội bộ và phải đánh giá rủi ro trước khi xuất. Bạn chọn phạm vi dữ liệu nào?"
        ),
        "hints": [
            vi("Đối tác không cần hành trình từng người."),
            vi("Thông tin kết hợp có thể vẫn giúp nhận dạng."),
        ],
        "options": [
            opt(
                "Xuất thống kê theo cửa hàng, tuần, nhóm tuổi; bỏ định danh, chi tiết từng lượt và duyệt nhóm nhỏ.",
                "Cung cấp đúng grain phân tích và giảm thông tin nhận dạng.",
            ),
            opt(
                "Xuất từng lượt, bỏ customer_id nhưng giữ tuổi, khu vực, thời điểm để đối tác tự tổng hợp và kiểm tra nhóm.",
                "Giữ chi tiết không cần thiết có thể hỗ trợ liên kết.",
            ),
            opt(
                "Xuất từng lượt với token ổn định và giờ chính xác; cho đối tác tự đếm distinct theo nhóm tuổi và cửa hàng.",
                "Giữ khả năng liên kết người dù mục đích không yêu cầu.",
            ),
            opt(
                "Xuất tổng chi tiêu theo cửa hàng và tuần, bỏ toàn bộ nhóm tuổi và số khách để giảm thông tin công bố.",
                "Không đáp ứng hai chiều và chỉ số phân tích cần thiết.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Mục đích phân tích xác định mức chi tiết cần cung cấp. Nếu đối tác chỉ cần thống kê theo nhóm, công bố từng lượt sẽ đưa thêm thông tin ngoài nhu cầu. Tính số khách riêng biệt và tổng tiền bên trong vùng bảo vệ cho phép bỏ định danh và thời điểm từng lượt khỏi bản xuất. Kết quả tổng hợp vẫn cần đánh giá nguy cơ từ nhóm nhỏ và các bản công bố khác."
        ),
        "tradeoff": vi("Bản tổng hợp hạn chế khả năng phân tích mới ngoài mục đích ban đầu."),
        "changes_when": vi(
            "Nếu đối tác thực sự cần nối hành trình từng khách, cần đánh giá mô hình chia sẻ khác."
        ),
        "follow_up": vi("Bạn ghi chú nhóm bị loại để người dùng hiểu tổng số như thế nào?"),
    },
    {
        "id": "sys-sec-an-threshold",
        "title": vi("25 lượt không phải 25 người"),
        "kind": "single",
        "node": P("anonymizer"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Phân biệt số sự kiện và số người trong ngưỡng công bố."),
        "tags": ["pattern:anonymizer", "tool:sql"],
        "prompt": vi(
            "Trong `store_visits` ngày 15/11/2026, nhóm A của một cửa hàng, tuần và nhóm tuổi có 25 lượt ghé nhưng tất cả thuộc một khách. Chính sách minh họa yêu cầu ít nhất 20 người khác nhau để đưa nhóm sang bước đánh giá rủi ro. Job đang dùng `HAVING COUNT(*) >= 20`, nên nhóm A xuất hiện trong bản dự thảo. Chưa được gửi dữ liệu, và chỉ có thể sửa SQL cùng kiểm tra đầu ra trong hôm nay. Bạn chọn điều chỉnh nào?"
        ),
        "hints": [
            vi("Ngưỡng đếm chủ thể, không phải số dòng."),
            vi("Số lượt có thể lớn hơn số khách."),
            vi("Vượt ngưỡng chỉ là điều kiện chuyển sang đánh giá."),
        ],
        "options": [
            opt(
                "Dùng COUNT(DISTINCT visit_time) trong HAVING, giữ tổng tiền như cũ và đánh giá các nhóm đủ số thời điểm.",
                "Số thời điểm khác nhau vẫn không phải số người.",
            ),
            opt(
                "Dùng COUNT(DISTINCT customer_id) trong HAVING, tính tổng tiền như cũ và đưa nhóm đủ ngưỡng sang bước đánh giá.",
                "Đếm đúng chủ thể và giữ chỉ số tổng chi tiêu.",
            ),
            opt(
                "Giữ COUNT(*) trong HAVING, thêm COUNT(DISTINCT customer_id) vào bản xuất để đối tác tự bỏ nhóm nhỏ.",
                "Nhóm A vẫn đi ra ngoài trước khi được loại.",
            ),
            opt(
                "Dùng COUNT(DISTINCT customer_id) trong HAVING, xuất ngay các nhóm đủ 20 khách mà không cần đánh giá tiếp.",
                "Đáp ứng ngưỡng nhưng bỏ bước đánh giá bắt buộc.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Trong grain của `store_visits`, một dòng biểu diễn một lượt, không phải một người. Ngưỡng 20 áp vào số chủ thể nên phải dùng số mã khách riêng biệt trong nhóm. Tổng tiền vẫn tính trên các lượt phù hợp. Nhóm A không vượt ngưỡng và không được công bố; các nhóm đủ số khách mới được chuyển tới đánh giá rủi ro, không tự động được phát hành."
        ),
        "tradeoff": vi("Đếm distinct có thể tốn thêm tài nguyên so với đếm dòng."),
        "changes_when": vi(
            "Nếu nguồn đã có đúng một dòng mỗi khách trong mỗi nhóm, đếm dòng có thể tương đương."
        ),
        "follow_up": vi("Bạn kiểm tra nhóm có customer_id bị NULL như thế nào?"),
    },
    {
        "id": "sys-sec-an-release",
        "title": vi("Nguy cơ giữa các bản công bố"),
        "kind": "single",
        "node": P("anonymizer"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Nhận diện rủi ro suy luận dù vượt ngưỡng nhóm."),
        "tags": ["pattern:anonymizer", "tool:sql"],
        "prompt": vi(
            "Đối tác nhận thống kê `store_visits` ngày 15/11/2026 theo cửa hàng, tuần và nhóm tuổi. Mỗi nhóm dự thảo có ít nhất 20 khách, nhưng một báo cáo bổ sung chia lại cùng tập người theo khu vực và được gửi mỗi ngày. Nhóm bảo mật lo ngại đối tác có thể so sánh các tổng chồng lấn để suy ra đóng góp riêng. Hợp đồng chỉ đòi báo cáo tuần, không yêu cầu khu vực hoặc bản cập nhật ngày. Bạn chọn quy tắc công bố nào?"
        ),
        "hints": [
            vi("Các bản công bố có thể chứa tập người chồng lấn."),
            vi("Báo cáo theo khu vực không nằm trong nhu cầu."),
            vi("Ngưỡng tối thiểu không tự kiểm soát mọi đường suy luận."),
        ],
        "options": [
            opt(
                "Giữ cả hai bản xuất, áp ngưỡng 20 khách cho từng nhóm và duyệt từng bảng độc lập trước khi gửi.",
                "Đánh giá độc lập bỏ qua khả năng kết hợp các bản phát hành.",
            ),
            opt(
                "Giữ báo cáo tuần và bản khu vực, tăng ngưỡng lên 30 khách rồi công bố mọi nhóm đạt ngưỡng.",
                "Ngưỡng lớn hơn không tự chứng minh không thể suy luận từ chồng lấn.",
            ),
            opt(
                "Giữ bản tuần theo schema đã duyệt, bỏ bản khu vực hàng ngày và đánh giá rủi ro chồng lấn cùng mức đóng góp.",
                "Đáp ứng hợp đồng và giảm đường suy luận không cần thiết.",
            ),
            opt(
                "Chuyển sang dữ liệu từng người với token riêng cho đối tác, hạn chế tên cột và yêu cầu họ không đối chiếu ngoài hợp đồng.",
                "Tăng chi tiết và liên kết dù mục đích chỉ cần thống kê.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Nhóm đủ 20 khách vẫn có thể gây lộ thông tin khi kết hợp với những báo cáo chồng lấn hoặc nhiều lần cập nhật. Vì hợp đồng không cần bản khu vực theo ngày, nên không có lý do cung cấp thêm một đường suy luận. Nhóm cần xem xét các bản công bố trong cùng phạm vi, đánh giá mức đóng góp và chọn tập thống kê tối thiểu vẫn đáp ứng mục đích."
        ),
        "tradeoff": vi("Giới hạn bản phát hành có thể giảm tính linh hoạt của đối tác."),
        "changes_when": vi(
            "Nếu báo cáo khu vực thực sự bắt buộc, cần duyệt mô hình phát hành và cơ chế bảo vệ bổ sung."
        ),
        "follow_up": vi("Bạn sẽ lưu lịch sử bản công bố để hỗ trợ đánh giá differencing ra sao?"),
        "spoken": vi(
            "Tôi không xem ngưỡng 20 là chứng nhận vô danh. Tôi xem cả những báo cáo có thể được kết hợp với nhau. Nhu cầu hiện chỉ là báo cáo tuần nên tôi giữ phạm vi đó. Tôi đánh giá nhóm nhỏ và mức đóng góp trước khi gửi. Nếu cần thêm chiều phân tích thì phải đánh giá lại rủi ro."
        ),
    },
    {
        "id": "sys-sec-pa-scope",
        "title": vi("Một khách, hai đối tác"),
        "kind": "single",
        "node": P("pseudo-anonymizer"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn token ổn định theo đối tác và khách."),
        "tags": ["pattern:pseudo-anonymizer", "tool:postgresql"],
        "prompt": vi(
            "Trong `loyalty_events` ngày 15/11/2026 có 120.000 sự kiện của 10.000 thành viên. Đối tác A cần nối cùng khách trong bốn tuần để tính tần suất quay lại. Đối tác B phân tích độc lập và không được nhận khóa cho phép nối trực tiếp với A. Cả hai không được nhận email, mã khách gốc hoặc mapping. Nhóm có thể quản lý bảng token nội bộ và giữ token ổn định trong bốn tuần. Bạn chọn cách cấp token nào?"
        ),
        "hints": [
            vi("Cần liên kết trong một đối tác nhưng không cần liên kết giữa hai đối tác."),
            vi("Bảng mapping không được đưa ra ngoài."),
        ],
        "options": [
            opt(
                "Cấp một token ngẫu nhiên ổn định theo khách; dùng cùng token cho A và B, giữ mapping trong vùng kiểm soát.",
                "Hai bên có khóa chung để nối trực tiếp.",
            ),
            opt(
                "Cấp token ngẫu nhiên mới theo đối tác và tuần; giữ mọi mapping riêng để tránh gửi định danh gốc.",
                "Token thay đổi theo tuần nên A không nối được cùng khách.",
            ),
            opt(
                "Bỏ toàn bộ token và chỉ xuất tổng lượt theo tuần, giữ mapping riêng để đội nội bộ kiểm tra khi cần.",
                "A không thể tính tần suất quay lại theo từng người.",
            ),
            opt(
                "Cấp token ngẫu nhiên ổn định theo cặp đối tác và khách; giữ bảng mapping riêng trong vùng được kiểm soát.",
                "Đáp ứng ổn định trong A và tách khóa nối giữa A với B.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Token phải giữ được quan hệ mà đối tác cần, đồng thời không tạo quan hệ bị cấm. Mapping theo cặp đối tác và khách cho phép cùng người nhận cùng mã trong phạm vi bốn tuần của A, còn B nhận mã khác. Bảng mapping ở nội bộ giúp cấp lại token đúng khi retry. Các thuộc tính còn lại vẫn cần kiểm soát vì token riêng không loại bỏ mọi khả năng liên kết."
        ),
        "tradeoff": vi("Bảng mapping thêm trách nhiệm quản lý và xử lý yêu cầu xóa."),
        "changes_when": vi(
            "Nếu phân tích không cần nối theo người, có thể công bố thống kê nhóm thay token."
        ),
        "follow_up": vi("Bạn xác định phạm vi uniqueness của token như thế nào?"),
    },
    {
        "id": "sys-sec-pa-retry",
        "title": vi("Token thay đổi trong lần chạy lại"),
        "kind": "single",
        "node": P("pseudo-anonymizer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Giữ mapping nhất quán trước retry và allocation đồng thời."),
        "tags": ["pattern:pseudo-anonymizer", "tool:postgresql"],
        "prompt": vi(
            "Đối tác A nhận `loyalty_events` tuần một với token `a7` cho `c17`. Lúc 11:05 ngày 15/11/2026, hai worker cùng phục hồi bản xuất tuần hai và có thể cùng cấp token cho một khách. A cần nối đủ bốn tuần; B vẫn có token `b9` riêng. PostgreSQL chứa bảng `token_map`, nhóm được thêm ràng buộc uniqueness và sửa thao tác ghi, nhưng không được đổi token đã công bố. Bạn chọn cơ chế cấp lại token nào?"
        ),
        "hints": [
            vi("Token a7 đã được công bố nên cần được giữ."),
            vi("Hai worker có thể xử lý cùng cặp đối tác và khách."),
            vi("Uniqueness của token khác với uniqueness của cặp nguồn."),
        ],
        "options": [
            opt(
                "Ràng buộc duy nhất cặp đối tác/khách và đối tác/token; tạo mapping nếu thiếu, đọc lại mapping thắng khi có tranh chấp.",
                "Dùng giá trị hiện có hoặc mapping duy nhất được cấp thành công.",
            ),
            opt(
                "Ràng buộc duy nhất đối tác/token; mỗi worker cấp token mới nếu retry, dùng token mới nhất cho bản xuất tuần hai.",
                "Cặp nguồn vẫn có thể nhận nhiều token.",
            ),
            opt(
                "Ràng buộc duy nhất đối tác/khách; khi xung đột cập nhật token bằng giá trị vừa sinh và xuất giá trị mới nhất.",
                "Ghi đè a7 phá liên kết với tuần một.",
            ),
            opt(
                "Ràng buộc duy nhất customer_id trên toàn bảng; mọi worker dùng chung token khách cho các đối tác để tránh tranh chấp.",
                "Giải quyết trùng mapping bằng cách vi phạm phạm vi liên kết giữa đối tác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Độ ổn định cần gắn với cặp nguồn đã được cấp token. Nếu worker tạo token mới rồi cập nhật mapping khi retry, dữ liệu công bố trước đó không tự đổi theo. Ràng buộc cặp nguồn ngăn nhiều mapping, còn ràng buộc token theo đối tác ngăn hai khách dùng cùng mã. Giao thức cấp phát phải giữ mapping đã thắng thay vì ghi đè khi gặp xung đột."
        ),
        "tradeoff": vi("Cấp token đồng thời cần xử lý tranh chấp và đọc lại mapping sau lỗi."),
        "changes_when": vi(
            "Nếu dùng HMAC xác định với key ổn định, có thể tránh cấp mapping nhưng phải quản lý key."
        ),
        "follow_up": vi(
            "Bạn kiểm thử retry sau khi mapping commit nhưng trước khi file xuất commit ra sao?"
        ),
    },
    {
        "id": "sys-sec-pa-hmac",
        "title": vi("Chọn cơ chế không cần vault"),
        "kind": "single",
        "node": P("pseudo-anonymizer"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Đánh giá HMAC theo phạm vi key và khả năng liên kết."),
        "tags": ["pattern:pseudo-anonymizer", "tool:postgresql"],
        "prompt": vi(
            "Nhóm `loyalty_events` ngày 15/11/2026 cần bỏ token vault vì vận hành không đủ nhân lực. A vẫn cần nối cùng người trong bốn tuần, B không được có khóa nối trực tiếp với A. Định danh đầu vào đã ổn định, không cần phục hồi từ token và nhóm có thể quản lý key riêng được bảo vệ. Không được đưa key vào SQL log hay bản xuất. Bạn chọn phương án thay thế nào để giữ các ràng buộc phân tích?"
        ),
        "hints": [
            vi("Không cần đảo ngược token."),
            vi("Cần ổn định trong bốn tuần."),
            vi("Phạm vi khóa nối phải khác giữa A và B."),
        ],
        "options": [
            opt(
                "Dùng HMAC với một key chung cho A và B, giữ key ổn định bốn tuần và không giao key ra ngoài.",
                "Kết quả giống nhau vẫn cho phép nối trực tiếp giữa hai bên.",
            ),
            opt(
                "Dùng HMAC với key riêng mỗi đối tác và đầu vào ổn định; giữ key bốn tuần, bảo vệ key.",
                "Cho phép liên kết nội bộ từng đối tác mà không trao cùng mã.",
            ),
            opt(
                "Dùng HMAC với key riêng mỗi đối tác, thay key mỗi ngày và không cung cấp mapping giữa các phiên bản.",
                "A không nối được cùng người qua nhiều ngày.",
            ),
            opt(
                "Dùng hash không khóa trên email đã chuẩn hóa, giữ đầu vào ổn định và gửi cùng mã cho cả hai đối tác.",
                "Vừa có khóa nối chung, vừa tăng khả năng thử email dự đoán.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "HMAC là phép tạo mã có khóa, không phải cơ chế giải mã để phục hồi định danh. Key riêng theo đối tác tạo hai miền mã khác nhau; giữ key và đầu vào ổn định trong khoảng phân tích giúp A nối các sự kiện. Nếu thay key giữa kỳ mà không có kế hoạch, liên kết bị đứt. Kết quả vẫn có thể bị suy luận qua thuộc tính khác và cần được bảo vệ."
        ),
        "tradeoff": vi(
            "Không cần vault nhưng vẫn phải quản lý key, phiên bản và xử lý sự cố lộ key."
        ),
        "changes_when": vi(
            "Nếu cần phục hồi định danh theo quy trình hợp lệ, token vault hoặc mã hóa có thể phù hợp hơn."
        ),
        "follow_up": vi("Bạn sẽ lập kế hoạch chuyển key giữa hai kỳ phân tích thế nào?"),
        "spoken": vi(
            "Tôi chọn HMAC vì không cần giải ngược token. Tôi dùng key riêng theo từng đối tác để tránh khóa nối chung. Key được giữ ổn định trong khoảng bốn tuần đã cam kết. Tôi bảo vệ nơi xử lý key và kiểm soát các cột khác. Khi đổi key, tôi sẽ đánh giá lại liên kết cần giữ."
        ),
    },
    {
        "id": "sys-sec-sp-reference",
        "title": vi("Đưa key ra khỏi cấu hình"),
        "kind": "single",
        "node": P("secrets-pointer"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Chọn tham chiếu secret khi đích chỉ hỗ trợ API key."),
        "tags": ["pattern:secrets-pointer", "tool:secrets-manager"],
        "prompt": vi(
            "Job `parcel_events` ngày 15/11/2026 gọi API đối tác để làm giàu 60.000 sự kiện mỗi giờ. API chỉ chấp nhận API key, không hỗ trợ danh tính workload. Nhóm có ba môi trường và không được đặt giá trị key trong Git hay file cấu hình triển khai. AWS Secrets Manager đã được cấp cho đội và job có thể lấy secret bằng danh tính của mình. Cần đổi key mà không xây dựng lại chương trình. Bạn chọn cách cấu hình nào?"
        ),
        "hints": [
            vi("API đích vẫn yêu cầu một key thật."),
            vi("Ba môi trường cần phạm vi giá trị riêng."),
        ],
        "options": [
            opt(
                "Lưu key từng môi trường trong Secrets Manager; pipeline triển khai lấy key rồi ghi vào file cấu hình của job.",
                "Giá trị vẫn nằm trong file triển khai bị cấm.",
            ),
            opt(
                "Mã hóa key trong Git và để job dùng key giải mã lúc khởi động; thay ciphertext khi đối tác đổi key.",
                "Vẫn lưu biểu diễn secret trong Git và phải sửa nội dung cấu hình khi đổi.",
            ),
            opt(
                "Lưu key từng môi trường trong Secrets Manager; cấu hình chỉ giữ tham chiếu, job lấy giá trị lúc chạy bằng quyền riêng.",
                "Đáp ứng API hiện có mà không nhúng key vào cấu hình.",
            ),
            opt(
                "Gắn IAM role cho job và gửi credentials tạm thời trực tiếp tới API đối tác, bỏ toàn bộ key do đối tác cấp.",
                "API không hỗ trợ cơ chế xác thực đó.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Ở đây không thể bỏ API key vì giao thức của đối tác không hỗ trợ danh tính workload. Thay vì lưu giá trị vào mã hoặc file triển khai, ứng dụng giữ một tham chiếu và lấy secret bằng quyền được giới hạn cho môi trường. Việc thay giá trị ở nơi quản lý secret không đòi hỏi xây dựng lại chương trình. Job vẫn phải xử lý làm mới key đang giữ."
        ),
        "tradeoff": vi("Truy xuất secret tạo thêm một phụ thuộc vào dịch vụ quản lý."),
        "changes_when": vi(
            "Nếu API chuyển sang xác thực workload, có thể bỏ việc quản lý key dài hạn."
        ),
        "follow_up": vi(
            "Bạn giới hạn quyền để job staging không đọc được secret production như thế nào?"
        ),
    },
    {
        "id": "sys-sec-sp-rotation",
        "title": vi("Phục hồi sau rotation"),
        "kind": "single",
        "node": P("secrets-pointer"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt phiên bản hiện hành với cache ứng dụng."),
        "tags": ["pattern:secrets-pointer", "tool:secrets-manager"],
        "prompt": vi(
            "Lúc 10:00 ngày 15/11/2026, API đối tác của `parcel_events` thu hồi K1 và xác nhận K2 hoạt động. Secrets Manager đã chuyển AWSCURRENT sang K2; job xử lý 60.000 sự kiện mỗi giờ vẫn giữ K1 từ 09:58. SLA yêu cầu phục hồi trong năm phút, không được bỏ sự kiện chưa làm giàu. Hai dịch vụ đang hoạt động, thời gian refresh và retry dưới một phút. Nhóm có thể sửa client, không thể yêu cầu đối tác duy trì hai key song song. Bạn chọn chiến lược làm mới và xử lý lỗi nào?"
        ),
        "hints": [
            vi("AWSCURRENT đã đổi nhưng tiến trình vẫn giữ K1."),
            vi("Đối tác không hỗ trợ khoảng chồng lấn hai key."),
            vi("Sự kiện thất bại cần giữ để xử lý lại."),
        ],
        "options": [
            opt(
                "Cache mười phút, chỉ làm mới theo TTL; giữ sự kiện lỗi và retry sau khi phiên bản cache mới được lấy.",
                "TTL có thể kéo dài lỗi vượt năm phút.",
            ),
            opt(
                "Làm mới ngay khi lỗi xác thực, nhưng lấy AWSPREVIOUS để tương thích lần triển khai; retry có giới hạn và giữ sự kiện.",
                "AWSPREVIOUS có thể là K1 đã thu hồi trong kịch bản.",
            ),
            opt(
                "Lấy AWSCURRENT định kỳ hai phút, đánh dấu sự kiện hoàn tất ngay khi API trả lỗi để không làm tăng backlog.",
                "Mất cơ hội làm giàu các sự kiện thất bại.",
            ),
            opt(
                "Cache hai phút, làm mới khi lỗi xác thực phù hợp; lấy AWSCURRENT, giới hạn retry và giữ sự kiện lỗi.",
                "Đáp ứng thời hạn với giả định dịch vụ hoạt động và không bỏ dữ liệu lỗi.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Rotation đã hoàn thành ở cả hai dịch vụ nhưng cache của tiến trình vẫn giữ giá trị cũ. Khi nhận lỗi xác thực phù hợp, làm mới từ phiên bản hiện hành có thể rút ngắn thời gian lỗi so với chờ TTL. Retry cần có giới hạn và sự kiện chưa thành công phải còn khả năng xử lý. Cam kết thời hạn vẫn phụ thuộc khả năng truy cập dịch vụ và API."
        ),
        "tradeoff": vi(
            "Cache ngắn tăng số lần gọi dịch vụ secret nhưng giảm thời gian giữ key cũ."
        ),
        "changes_when": vi(
            "Nếu đối tác hỗ trợ hai key đồng thời, có thể thiết kế chuyển đổi ít gián đoạn hơn."
        ),
        "follow_up": vi(
            "Bạn phân biệt lỗi xác thực do key hết hạn với lỗi quyền đọc secret như thế nào?"
        ),
    },
    {
        "id": "sys-sec-sp-failure",
        "title": vi("Quyền lấy secret bị thu hồi"),
        "kind": "single",
        "node": P("secrets-pointer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế xử lý lỗi retrieval không làm rò key hoặc mất dữ liệu."),
        "tags": ["pattern:secrets-pointer", "tool:secrets-manager"],
        "prompt": vi(
            "Job `parcel_events` ngày 15/11/2026 đang xử lý 60.000 sự kiện mỗi giờ thì cache K1 hết hạn sau rotation. Secrets Manager trả lỗi quyền truy cập khi job lấy K2; đối tác không chấp nhận K1 nữa. Đội vận hành cần chẩn đoán trong năm phút, nhưng chính sách cấm đưa secret vào log và cấm dùng secret của staging để thay thế. Nguồn có thể phát lại và không được xác nhận đã làm giàu khi API chưa thành công. Bạn chọn phản ứng nào?"
        ),
        "hints": [
            vi("Key cũ không còn hiệu lực."),
            vi("Lỗi nằm ở quyền truy xuất secret, không phải chỉ TTL."),
            vi("Nguồn vẫn có khả năng phát lại."),
        ],
        "options": [
            opt(
                "Giới hạn retry, báo lỗi retrieval bằng mã tham chiếu không nhạy cảm, giữ sự kiện chờ và phục hồi sau khi quyền được sửa.",
                "Không lộ giá trị hay báo thành công khi chưa gọi API.",
            ),
            opt(
                "Giới hạn retry, giữ sự kiện chờ và ghi toàn bộ cấu hình client cùng cache K1 vào log hạn chế để điều tra.",
                "Ghi giá trị secret vào log vẫn bị cấm dù quyền log hạn chế.",
            ),
            opt(
                "Chuyển sang secret staging trong thời gian khôi phục, giữ sự kiện chờ và chuyển lại K2 khi quyền production được sửa.",
                "Dùng credential ngoài phạm vi môi trường bị cấm.",
            ),
            opt(
                "Giới hạn retry, cảnh báo bằng mã tham chiếu và lưu sự kiện lỗi, nhưng đánh dấu đầu ra đã làm giàu để giữ SLA.",
                "Báo trạng thái hoàn tất sai so với kết quả API.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Lỗi lấy secret ngăn ứng dụng tiếp tục xác thực với API, và K1 không còn là phương án dự phòng. Việc tăng retry vô hạn không sửa được thiếu quyền. Cần giữ sự kiện ở trạng thái chờ có thể phục hồi, báo rõ lỗi bằng thông tin không nhạy cảm và khôi phục sau khi quyền được sửa. Không biến một lần ghi lỗi thành bằng chứng làm giàu thành công."
        ),
        "tradeoff": vi(
            "Bảo toàn sự kiện có thể làm tăng backlog và trễ SLA nhưng tránh mất dữ liệu."
        ),
        "changes_when": vi(
            "Nếu có key dự phòng production đã được phê duyệt và còn hiệu lực, có thể dùng giao thức failover riêng."
        ),
        "follow_up": vi(
            "Bạn sẽ phân biệt lỗi KMS Decrypt với lỗi GetSecretValue trong cảnh báo như thế nào?"
        ),
        "spoken": vi(
            "Tôi xác định đây là lỗi truy xuất secret. Tôi giới hạn retry và gửi cảnh báo không chứa giá trị key. Tôi giữ các sự kiện chưa làm giàu để có thể phát lại. Tôi không dùng secret staging làm dự phòng. Sau khi quyền được phục hồi, tôi lấy phiên bản hiện hành rồi xử lý phần tồn."
        ),
    },
    {
        "id": "sys-sec-sc-role",
        "title": vi("Danh tính cho 12 worker"),
        "kind": "single",
        "node": P("secretless-connector"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Chọn IAM role thay cho phân phối access key dài hạn."),
        "tags": ["pattern:secretless-connector", "tool:iam"],
        "prompt": vi(
            "Ngày 15/11/2026, `warehouse_metrics` có 12 EC2 worker đọc 120 GB mỗi ngày từ S3 ở prefix `curated/metrics/`. Một worker từng bỏ sót đợt đổi access key IAM user. Đội cần quyền chỉ đọc đúng prefix, không phân phối credential dài hạn đến từng máy và vẫn dùng boto3. Hệ thống có thể gắn IAM role qua instance profile; ứng dụng khác không dùng chung các worker này. Bạn chọn cấu hình xác thực nào?"
        ),
        "hints": [
            vi("EC2 có cơ chế cung cấp credentials tạm thời."),
            vi("Job chỉ cần đọc đúng phạm vi object."),
        ],
        "options": [
            opt(
                "Gắn IAM role có quyền đọc toàn bucket, bỏ access key tĩnh và dùng bộ lọc prefix trong code boto3.",
                "Bộ lọc code không giới hạn quyền đọc thực tế.",
            ),
            opt(
                "Gắn IAM role qua instance profile với quyền đọc đúng prefix, bỏ access key tĩnh và để boto3 lấy credential của role.",
                "Đáp ứng phạm vi quyền và tránh phân phối key dài hạn.",
            ),
            opt(
                "Lưu access key IAM user trong Secrets Manager, cho cả 12 worker truy xuất và tự làm mới theo lịch rotation.",
                "Vẫn phải duy trì access key dài hạn thay vì dùng danh tính workload.",
            ),
            opt(
                "Tạo một IAM user riêng mỗi worker, cấp quyền đúng prefix và phân phối key theo lịch tự động hóa triển khai.",
                "Vẫn phân phối credential dài hạn trên từng máy.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "S3 yêu cầu request có credentials, nhưng EC2 có thể cung cấp credentials tạm thời cho role đã gắn. Nếu bỏ nguồn key tĩnh và dùng chuỗi lấy credential của boto3, ứng dụng không phải quản lý access key dài hạn từng worker. Quyền của role cần giới hạn theo prefix và thao tác đọc. Chỉ thay cơ chế xác thực mà giữ quyền rộng vẫn chưa đạt mục tiêu."
        ),
        "tradeoff": vi(
            "Role giảm việc phân phối key nhưng cần kiểm tra trust và permission policy."
        ),
        "changes_when": vi(
            "Nếu đích không hỗ trợ xác thực bằng workload identity, tham chiếu secret có thể cần thiết."
        ),
        "follow_up": vi("Bạn sẽ xác minh worker đang sử dụng role nào trước khi thu hồi key cũ?"),
    },
    {
        "id": "sys-sec-sc-chain",
        "title": vi("Role đã gắn nhưng vẫn dùng key cũ"),
        "kind": "single",
        "node": P("secretless-connector"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Chẩn đoán credential provider chain và kiểm thử migration."),
        "tags": ["pattern:secretless-connector", "tool:boto3"],
        "prompt": vi(
            "Lúc 08:10 ngày 15/11/2026, cả 12 EC2 worker của `warehouse_metrics` đã được gắn role đọc prefix `curated/metrics/`. Một worker vẫn có biến môi trường chứa access key IAM user cũ và boto3 tiếp tục dùng danh tính đó. Key cũ còn hợp lệ trước 08:20; nhóm có thể dọn cấu hình và khởi động lại worker, nhưng không được mở rộng quyền role để xử lý lỗi. Bạn chọn trình tự chuyển đổi nào?"
        ),
        "hints": [
            vi("Boto3 có thứ tự ưu tiên nguồn credential."),
            vi("Role tồn tại không chứng minh process đã dùng role."),
            vi("Cần thử quyền đọc đúng prefix trước khi thu hồi key."),
        ],
        "options": [
            opt(
                "Giữ biến môi trường, khởi động lại worker và kiểm tra GetObject thành công, sau đó thu hồi key IAM user.",
                "Thành công có thể đến từ key cũ còn hiệu lực.",
            ),
            opt(
                "Dọn biến môi trường cũ và thu hồi key ngay, mở rộng quyền role toàn bucket nếu worker không đọc được prefix.",
                "Mở rộng quyền trái ràng buộc và không kiểm tra đúng nguyên nhân.",
            ),
            opt(
                "Dọn biến môi trường cũ, tái tạo tiến trình, kiểm tra danh tính và quyền đọc prefix, sau đó thu hồi key IAM user.",
                "Buộc process tìm nguồn role rồi kiểm thử trước khi bỏ đường cũ.",
            ),
            opt(
                "Giữ biến môi trường cũ và bổ sung key tạm thời của role vào file cấu hình, tự tải lại file mỗi lần job chạy.",
                "Vẫn ưu tiên nguồn cũ và phát sinh cơ chế quản lý credential thủ công.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Chuỗi tìm credential dừng khi đã chọn được một nguồn phù hợp; biến môi trường có thể đứng trước role EC2. Vì thế gắn role không tự động đổi danh tính của một process đang dùng key tĩnh. Cần loại bỏ nguồn cũ, khởi tạo lại tiến trình theo cấu hình đúng và xác minh danh tính cùng quyền truy cập thực tế trước khi thu hồi key cũ."
        ),
        "tradeoff": vi(
            "Khởi động lại theo từng worker giúp giảm gián đoạn nhưng cần theo dõi tiến độ migration."
        ),
        "changes_when": vi(
            "Nếu mọi worker đã dùng role và không có nguồn ghi đè, có thể bỏ bước dọn key tĩnh."
        ),
        "follow_up": vi(
            "Bạn sẽ thử một thao tác đọc ngoài prefix để xác nhận giới hạn quyền như thế nào?"
        ),
    },
    {
        "id": "sys-sec-sc-scope",
        "title": vi("Quyền role bị cấp rộng"),
        "kind": "single",
        "node": P("secretless-connector"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Tách trust, permission và ranh giới truy cập object."),
        "tags": ["pattern:secretless-connector", "tool:iam"],
        "prompt": vi(
            "Sau khi `warehouse_metrics` chuyển 12 worker sang IAM role ngày 15/11/2026, mọi worker đọc được prefix `curated/metrics/`, nhưng audit phát hiện role cũng có quyền GetObject ở prefix tài chính. Job chỉ cần đọc dữ liệu metrics và liệt kê prefix đó để lập danh sách file, không cần ghi. Nhóm không được sửa bộ lọc của client như một biện pháp bảo mật duy nhất; có thể sửa policy và kiểm thử bằng danh tính thật. Bạn chọn phương án nào?"
        ),
        "hints": [
            vi("Quyền liệt kê khác với quyền lấy object."),
            vi("Trust của EC2 không tự giới hạn dữ liệu được đọc."),
            vi("Job không cần quyền ghi."),
        ],
        "options": [
            opt(
                "Giữ trust cho EC2 và giới hạn ListBucket theo prefix metrics, giữ GetObject toàn bucket để client đọc object đã biết.",
                "Role vẫn có thể tải object tài chính nếu biết key.",
            ),
            opt(
                "Thay trust policy để chỉ EC2 được đảm nhận role, giữ quyền GetObject toàn bucket và thêm bộ lọc prefix trong client.",
                "Trust kiểm soát ai nhận role chứ không giới hạn tài nguyên role đọc.",
            ),
            opt(
                "Giới hạn GetObject đúng prefix metrics, nhưng giữ quyền ghi toàn bucket để hỗ trợ mở rộng tính năng trong tương lai.",
                "Cấp quyền ghi không thuộc mục đích và vi phạm phạm vi chỉ đọc.",
            ),
            opt(
                "Giữ trust cho EC2, giới hạn GetObject theo ARN metrics và ListBucket theo prefix, loại đường cấp quyền rộng rồi kiểm thử.",
                "Thu hẹp quyền tài nguyên trong khi giữ đúng cơ chế xác thực.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Role giải quyết danh tính và cách nhận credential nhưng không tự bảo đảm quyền tối thiểu. Nếu GetObject rộng, client có thể lấy object ngoài prefix dù ListBucket chỉ hiển thị metrics. Cần kiểm tra quyền hiệu lực trên cả thao tác đọc và liệt kê, giữ trust phù hợp, bỏ quyền ghi không cần thiết. Kiểm thử bằng danh tính thực giúp phát hiện quyền rộng đến từ policy khác."
        ),
        "tradeoff": vi(
            "Quyền chi tiết đòi hỏi cập nhật policy khi phạm vi dữ liệu hợp lệ thay đổi."
        ),
        "changes_when": vi(
            "Nếu workload mới cần đọc tài chính, nên đánh giá cấp role riêng thay vì mở rộng mọi worker."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm tra explicit deny và các policy tài nguyên khác trong audit như thế nào?"
        ),
        "spoken": vi(
            "Tôi tách việc cấp danh tính khỏi việc cấp quyền. Tôi giữ trust cần cho EC2 và sửa permission của role. Quyền đọc object chỉ bao phủ metrics, còn quyền liệt kê được giới hạn riêng. Tôi bỏ quyền ghi không dùng đến. Sau đó tôi thử cả truy vấn hợp lệ và truy cập ngoài phạm vi bằng role thật."
        ),
    },
    {
        "id": "sys-sec-mixed-boundaries",
        "title": vi("Bốn ranh giới trong một lần phát hành"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Nhận diện các biện pháp đáp ứng đúng phạm vi khi kết hợp nhiều pattern."),
        "tags": [
            "pattern:vertical-partitioner",
            "pattern:encryptor",
            "pattern:anonymizer",
            "pattern:secretless-connector",
            "tool:postgresql",
            "tool:s3",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nhóm chuẩn bị phát hành thống kê theo tuần từ nền tảng bán lẻ. Fact được phép giữ sau yêu cầu xóa thông tin liên hệ, nhưng raw và file xuất phải được kiểm tra. Đối tác chỉ cần thống kê nhóm, không cần token khách. Kiểm kê chỉ cần liệt kê, kho thanh toán dùng SSE-KMS và các worker EC2 phải đọc đúng prefix mà không giữ key dài hạn. Không có thời gian thay toàn bộ kho. Bạn chọn những biện pháp nào đáp ứng các ràng buộc này?"
        ),
        "hints": [
            vi("Xóa hồ sơ không thay thế xử lý raw và bản sao."),
            vi("Đối tác không cần liên kết người."),
            vi("Quyền đọc object và giải mã không đồng nhất."),
        ],
        "options": [
            opt(
                "Tách hồ sơ liên hệ, giữ fact đã được phê duyệt và dùng sổ xóa cho replay cùng kiểm tra bản sao.",
                "Phù hợp phạm vi xóa và giữ fact.",
            ),
            opt(
                "Xuất thống kê nhóm đã duyệt, đếm khách riêng biệt và đánh giá rủi ro giữa các lần công bố.",
                "Đáp ứng nhu cầu mà không giữ token không cần thiết.",
            ),
            opt(
                "Cấp quyền GetObject cho nhóm kiểm kê trên kho SSE-KMS và cấp luôn Decrypt để tránh lỗi khi tải.",
                "Nhóm kiểm kê không có nhu cầu đọc plaintext.",
            ),
            opt(
                "Dùng IAM role EC2 có phạm vi prefix phù hợp, kiểm tra nguồn credential và loại bỏ key tĩnh khỏi worker.",
                "Tránh phân phối key dài hạn và giới hạn quyền.",
            ),
            opt(
                "Thay customer_id bằng một token ổn định trong bản xuất nhóm, không cần đánh giá lại khả năng liên kết.",
                "Token không cần cho báo cáo và không loại bỏ rủi ro tái nhận dạng.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Bốn yêu cầu đặt ở những ranh giới khác nhau: vòng đời của hồ sơ, mức chi tiết được chia sẻ, quyền giải mã và cơ chế xác thực workload. Giải pháp đúng phải giữ fact đã được phép, giảm thông tin ra ngoài theo mục đích và cấp danh tính với quyền tối thiểu. Cấp Decrypt cho kiểm kê hoặc giữ token không cần thiết sẽ mở thêm đường truy cập hoặc liên kết."
        ),
        "tradeoff": vi(
            "Kết hợp nhiều lớp tăng công sức vận hành nhưng cho phép xác minh từng ranh giới riêng."
        ),
        "changes_when": vi(
            "Nếu đối tác cần phân tích theo người, có thể đánh giá token theo phạm vi thay vì chỉ thống kê nhóm."
        ),
        "follow_up": vi("Bạn sẽ ghi evidence của từng ranh giới vào báo cáo audit như thế nào?"),
    },
    {
        "id": "sys-sec-case",
        "title": vi("Thiết kế vùng dữ liệu bán lẻ có kiểm soát"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "governance",
        "minutes": 20,
        "objective": vi(
            "Phối hợp vòng đời dữ liệu, phân quyền, mã hóa, chia sẻ và xác thực theo yêu cầu độc lập."
        ),
        "tags": [
            "pattern:vertical-partitioner",
            "pattern:fine-grained-accessor",
            "pattern:encryptor",
            "pattern:anonymizer",
            "pattern:secrets-pointer",
            "pattern:secretless-connector",
            "tool:postgresql",
            "tool:s3",
            "tool:iam",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nền tảng bán lẻ chuẩn bị thay đổi kiến trúc sau khi phát hiện hồ sơ liên hệ còn trong bản xuất và quyền đọc kho quá rộng. Nhóm cần giữ lịch sử đơn được phép, giới hạn dữ liệu theo chi nhánh, bảo vệ file thanh toán, chia sẻ thống kê với đối tác và giảm quản lý key dài hạn. Chưa thể chuyển toàn bộ nền tảng sang một công cụ mới. Mỗi quyết định bên dưới có một yêu cầu cụ thể. Bạn chọn các phương án nào cho thiết kế?"
        ),
        "hints": [
            vi("Giữ tách biệt phạm vi xóa logic và vòng đời bản sao."),
            vi("Quyền dòng, quyền cột và quyền giải mã không thay thế nhau."),
            vi("Mỗi đích có giao thức xác thực khác nhau."),
        ],
        "requirements": [
            [vi("Xóa liên hệ"), vi("24 giờ; backup hạn chế 7 ngày, restore phải áp sổ xóa")],
            [vi("Dữ liệu chi nhánh"), vi("200.000 dòng miền Bắc, 3 cột")],
            [vi("Kho thanh toán"), vi("400 object, finance đọc liên tục")],
            [vi("Bản xuất"), vi("Thống kê tuần, ngưỡng 20 người và đánh giá rủi ro")],
            [vi("Xác thực"), vi("API key đối tác; role EC2 cho S3")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Phạm vi xóa"),
                "points": 20,
                "prompt": vi(
                    "Nền tảng có 20 triệu đơn, khách c17 có 240 đơn và email lặp trong từng dòng. Chính sách cho phép giữ dữ liệu nghiệp vụ sau khi đánh giá, yêu cầu bỏ liên hệ trong 24 giờ. Schema mới được triển khai; raw và file xuất vẫn thuộc phạm vi, còn backup hạn chế giữ bảy ngày với điều kiện restore áp dụng sổ xóa. Nhóm muốn giảm phạm vi sửa dữ liệu hiện hành mà không làm mất đơn. Bạn chọn thiết kế nào?"
                ),
                "options": [
                    opt(
                        "Tách hồ sơ theo khóa ngẫu nhiên, giữ fact không chứa liên hệ; dùng sổ xóa, xử lý raw và bản xuất, kiểm tra restore.",
                        "Thỏa phạm vi xóa và giữ dữ liệu được phép.",
                    ),
                    opt(
                        "Tách hồ sơ theo khóa email, giữ fact chứa khóa nối; dùng sổ xóa, xử lý raw và bản xuất, kiểm tra restore.",
                        "Email vẫn tồn tại trong fact.",
                    ),
                    opt(
                        "Tách hồ sơ theo khóa ngẫu nhiên, giữ fact không chứa liên hệ; xử lý raw và bản xuất nhưng restore không áp sổ xóa.",
                        "Vi phạm điều kiện ngoại lệ backup.",
                    ),
                    opt(
                        "Giữ hồ sơ lặp theo từng đơn; cập nhật 240 đơn và xử lý raw, bản xuất, restore theo cùng sổ xóa.",
                        "Có thể đáp ứng xóa nhưng không giảm phạm vi sửa hiện hành như yêu cầu.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Phân quyền đọc"),
                "points": 20,
                "prompt": vi(
                    "Bảng báo cáo chứa 600.000 dòng của ba chi nhánh, analyst miền Bắc được đọc 200.000 dòng và ba cột nghiệp vụ. Hệ thống PostgreSQL 16 hỗ trợ truy vấn trực tiếp, role không phải owner hay superuser. Đội quản trị có thể tạo policy và kiểm soát membership, nhưng phải giữ quyền chạy công cụ SQL hiện tại của analyst. Không được dựa vào bộ lọc tự nguyện trong công cụ. Bạn chọn cách bảo vệ nào?"
                ),
                "options": [
                    opt(
                        "Bật RLS miền Bắc và cấp SELECT cả bảng; cấu hình công cụ SQL chỉ hiện ba cột nghiệp vụ theo mặc định.",
                        "Grant rộng vẫn cho đọc cột không được phép.",
                    ),
                    opt(
                        "Bật RLS miền Bắc và cấp SELECT ba cột; loại grant rộng hiệu lực qua membership, kiểm thử danh tính analyst.",
                        "Thực thi cả quyền dòng lẫn cột ở database.",
                    ),
                    opt(
                        "Cấp SELECT ba cột và đặt điều kiện miền Bắc trong mẫu truy vấn; giữ quyền chạy SQL trực tiếp để linh hoạt.",
                        "Người dùng có thể bỏ điều kiện lọc dòng.",
                    ),
                    opt(
                        "Tạo view miền Bắc ba cột, cấp quyền view và giữ SELECT cả bảng cho analyst để tương thích công cụ SQL.",
                        "Đường đọc bảng trực tiếp vẫn còn.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Mã hóa lịch sử"),
                "points": 20,
                "prompt": vi(
                    "Kho `payout_exports` có 400 object cần đối soát; 300 object cũ dùng SSE-S3, 100 object mới dùng SSE-KMS. Tài chính cần đọc liên tục, kiểm kê chỉ cần liệt kê, mọi phiên bản phục vụ phải có ranh giới giải mã riêng. Nhóm được chuyển object lịch sử và kiểm thử quyền nhưng không được ngừng toàn bộ quyền tài chính. Một số grant S3 có thể thay đổi trong quá trình triển khai. Bạn chọn kế hoạch nào?"
                ),
                "options": [
                    opt(
                        "Bật SSE-KMS mặc định, kiểm thử quyền finance và inventory trên 100 object mới, giữ 300 object cũ phục vụ bình thường.",
                        "Không bao phủ cơ chế mã hóa lịch sử.",
                    ),
                    opt(
                        "Chuyển mọi object sang SSE-KMS, kiểm thử quyền finance và inventory sau khi khóa toàn bộ quyền đọc trong lúc chuyển.",
                        "Vi phạm yêu cầu duy trì đối soát.",
                    ),
                    opt(
                        "Chuyển object lịch sử, kiểm tra version; thử quyền finance rồi loại đường đọc cũ không đáp ứng chính sách.",
                        "Bao phủ cả hai nhóm và giữ đường đọc được phép.",
                    ),
                    opt(
                        "Chuyển mọi object hiện hành sang SSE-KMS, giữ các version SSE-S3 cũ có thể tải để hỗ trợ rollback nhanh.",
                        "Phiên bản phục vụ cũ vẫn thiếu ranh giới riêng.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Mức chi tiết phát hành"),
                "points": 20,
                "prompt": vi(
                    "Đối tác nghiên cứu chỉ cần số khách riêng biệt và tổng chi tiêu từ 80.000 lượt ghé theo cửa hàng, tuần và nhóm tuổi. Quy tắc nội bộ yêu cầu ít nhất 20 khách riêng biệt trước khi đánh giá rủi ro. Bản xuất phụ theo khu vực và ngày không thuộc hợp đồng. Một nhóm có 25 lượt từ một người, nên đếm lượt có thể làm kết quả sai. Bạn chọn cách chuẩn bị bản phát hành nào?"
                ),
                "options": [
                    opt(
                        "Tổng hợp đúng ba chiều, dùng COUNT(*) làm ngưỡng 20, đánh giá rủi ro chồng lấn trước khi phát hành báo cáo tuần.",
                        "Ngưỡng đếm lượt không phải chủ thể.",
                    ),
                    opt(
                        "Tổng hợp đúng ba chiều, đếm khách riêng biệt, công bố mọi nhóm vượt ngưỡng mà không đánh giá khả năng suy luận.",
                        "Bỏ bước đánh giá bắt buộc.",
                    ),
                    opt(
                        "Tổng hợp đúng ba chiều, đếm khách riêng biệt, đánh giá từng bảng riêng nhưng vẫn gửi bản khu vực theo ngày.",
                        "Bỏ qua liên kết giữa các bản công bố và thêm dữ liệu ngoài nhu cầu.",
                    ),
                    opt(
                        "Tổng hợp ba chiều, đếm khách riêng biệt, đánh giá nhóm và các lần phát hành; bỏ báo cáo ngoài hợp đồng.",
                        "Phù hợp mục đích và điều kiện công bố.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Danh tính workload"),
                "points": 20,
                "prompt": vi(
                    "Job làm giàu gọi API đối tác chỉ chấp nhận API key, trong khi 12 EC2 worker đọc S3 bằng boto3. Đối tác có thể thay key và job phải phục hồi trong năm phút sau rotation; S3 hỗ trợ danh tính workload. Không được đặt credential dài hạn trong Git hoặc file triển khai, cũng không muốn duy trì IAM user key cho worker. Cả hai đường kết nối cần phạm vi quyền riêng. Bạn chọn cơ chế nào?"
                ),
                "options": [
                    opt(
                        "API tham chiếu secret và làm mới; S3 dùng role đúng prefix, bỏ key tĩnh, kiểm tra danh tính.",
                        "Phù hợp hai giao thức xác thực khác nhau.",
                    ),
                    opt(
                        "API dùng tham chiếu secret và chính sách làm mới; S3 dùng IAM user key trong secret manager và tự rotation.",
                        "Vẫn duy trì credential IAM dài hạn cho worker.",
                    ),
                    opt(
                        "API dùng IAM role EC2 trực tiếp thay key; S3 dùng IAM role đúng prefix, loại key tĩnh và kiểm tra danh tính.",
                        "API đối tác không hỗ trợ xác thực IAM.",
                    ),
                    opt(
                        "API dùng tham chiếu secret, giữ cache vô hạn tới khi restart; S3 dùng IAM role đúng prefix và loại key tĩnh.",
                        "Không bảo đảm chiến lược phục hồi trong năm phút sau rotation.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Mỗi quyết định giải quyết một ranh giới khác nhau. Xóa hồ sơ và xử lý replay bảo vệ vòng đời; RLS cùng grant cột giới hạn truy vấn; quyền giải mã và migration bao phủ file thanh toán. Bản công bố chỉ giữ thống kê cần thiết và phải đánh giá nguy cơ. Cuối cùng, cơ chế xác thực phải tương thích từng đích mà không phân phối key dài hạn không cần thiết."
        ),
        "tradeoff": vi(
            "Các lớp bảo vệ tạo thêm trách nhiệm về audit, quản lý quyền, lưu trữ và phục hồi."
        ),
        "changes_when": vi(
            "Nếu chính sách yêu cầu hủy cả backup trong 24 giờ, cần thiết kế lại retention trước khi cam kết."
        ),
        "follow_up": vi(
            "Bạn chọn những phép thử âm tính và phép thử phục hồi nào cho từng ranh giới?"
        ),
        "spoken": vi(
            "Tôi bắt đầu từ phạm vi dữ liệu được phép giữ. Tôi thực thi quyền tại database và kho object, không chỉ trong giao diện. Tôi tách quyền giải mã khỏi quyền đọc và kiểm tra file lịch sử. Tôi chỉ phát hành thống kê cần thiết. Với kết nối, tôi dùng secret tham chiếu cho API và role cho S3."
        ),
    },
]
