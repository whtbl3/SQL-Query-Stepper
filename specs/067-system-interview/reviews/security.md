# Review: Security family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit d481630), integrated locally for the owner's review. The author's own score is 3.94/5,
below the 4.2 gate, with conceptual accuracy 4 (gate: 5). Nothing here is PASS.

## Integration notes (in the repo, 2026-12-04)

- Content: `scripts/system_content_security.py`, added to `FAMILY_MODULES`. Built on the first
  run with no conversion (54 nodes, 154 questions in total). 8 patterns, 26 questions
  (24 single, 1 multi with 5 options, 1 case with 5 steps of 4 options).
- Only edit: removed the case's top-level `options` / `correct` (empty; the build ignores them).
- 8 figures built in `readingFigures.tsx` from the spec (B), checked at 1440px in vi and en.
  Simplified from the spec: tables and stage rows instead of drawn panels and lanes;
  `security-encryption-gates` adds a third row (inventory on the 300 SSE-S3 objects: readable)
  to show the gap the caption describes.

## Integrator's notes for the owner (not part of the author's self-review)

- The Data Flow lessons landed: no "Đúng:" / "Sai:" prefix in any `why`, prompts end with a real
  question, Vietnamese failure tables. Correct answers sit at A/B/C/D 8/7/7/7 (+ multi [0, 1, 3]).
- The readings use their own section headings per pattern ("Một yêu cầu xóa chạm vào cả lịch
  sử", "Chuyển ranh giới xóa về hồ sơ", …) instead of the fixed "Bài toán / Cơ chế / Điều kiện /
  Hỏng ra sao / Trade-off" set the other families use. They render fine and the side table of
  contents follows them; whether to keep them or ask for the fixed set is your call.
- Vertical Partitioner here is the data-removal pattern (split identifying columns so they can
  be deleted), as asked; the reading says so in its last paragraph.
- I opened all 27 source URLs (all load; NIST answers slowly). Checked against the pages:
  Iceberg 1.9.0 `write.delete.mode` default copy-on-write, merge-on-read "v2 only"; S3 SSE-S3
  on all new uploads since January 5, 2023; SSE-KMS download needs `kms:Decrypt`, multipart
  upload needs `kms:GenerateDataKey` and `kms:Decrypt`. Other claims (PostgreSQL RLS off by
  default and default-deny with no policy, owner/superuser/BYPASSRLS bypass, table-level SELECT
  not narrowed by a column revoke, `COUNT(DISTINCT)` ignoring NULL, `GetSecretValue` defaulting
  to `AWSCURRENT`, the boto3 provider chain putting environment variables before the instance
  role, S3 delete markers in versioned buckets) match what I know; I did not reread those pages.
- Still open, for you to decide:
  - Questions are Vietnamese only; `spoken` on Senior questions and the case only (10).
  - No `pitfalls` on any question (other families have two each). The build accepts it.

---

# Security — Self-review (Spec 067)
**self-review, chờ owner review**
Ngày kịch bản: 2026-11-15. Đây là nội dung đào tạo, không phải hướng dẫn chứng nhận tuân thủ luật; thời hạn xóa, retention, ngưỡng 20 và các SLA đều là giả định nghiệp vụ. Không gán số liệu hoặc ví dụ cho tác giả sách.
## 1. Phạm vi và đối chiếu thuật ngữ
Đã đối chiếu Chapter 7, Data Security Design Patterns, trong bản sách Bartosz Konieczny do owner từng cung cấp: Data Removal, Fine-Grained Access, Data Protection, Connectivity. Sách có hai biến thể Fine-Grained Accessor for Tables và Fine-Grained Accessor for Resources; Spec 067 yêu cầu một node chung, nên bài kết hợp PostgreSQL và S3. Vertical Partitioner được hiểu theo mục tiêu xóa thông tin cá nhân; không dùng cùng ID đầy đủ với Storage. Anonymizer minh họa công bố thống kê theo nhóm và đánh giá rủi ro thay vì tuyên bố xóa cột là ẩn danh tuyệt đối. Pseudo-Anonymizer giữ đúng ý tưởng thay thế định danh, không nhận rằng hash tự bảo đảm vô danh. Tên pattern đã đối chiếu bằng bản sách trong Library; không dùng bản sách làm nguồn chứng minh engine. Các bài, ví dụ, timeline và câu hỏi được viết mới.
## 2. Accuracy matrix
Verified = đã mở và đọc nguồn chính thức hỗ trợ hành vi nêu trong hàng, không có nghĩa đã thử hệ thống. Minh họa = dữ liệu/giả định dựng riêng. Suy luận = quyết định thiết kế dựa trên các điều kiện đã ghi; chưa kiểm chứng = còn thiếu runtime/contract.
| Pattern | Khẳng định | Nguồn | Trạng thái |
|---|---|---|---|
| Vertical Partitioner | PostgreSQL DELETE có WHERE chỉ loại dòng khớp; transaction gộp sổ xóa và hồ sơ trong một database. | [PostgreSQL 16 — DELETE](https://www.postgresql.org/docs/16/sql-delete.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| Vertical Partitioner | ON CONFLICT DO NOTHING với khóa duy nhất giữ một sổ xóa khi chạy lại. | [PostgreSQL 16 — INSERT](https://www.postgresql.org/docs/16/sql-insert.html); [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html) | Verified |
| Vertical Partitioner | Tuple cũ có thể còn; VACUUM thu hồi không gian, không chứng nhận hủy thiết bị hay backup. | [PostgreSQL 16 — Routine Vacuuming](https://www.postgresql.org/docs/16/routine-vacuuming.html) | Verified |
| Vertical Partitioner | Phạm vi logic từ 240 lần lặp về 1 hồ sơ; fact 240 dòng giữ nguyên. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Vertical Partitioner | Mọi writer phải cùng đồng bộ theo khóa; check sổ rồi ghi trong phạm vi khóa. Không claim đoạn SQL tự bảo vệ concurrency. | Kịch bản / lập luận / kiểm tra nội bộ | Suy luận, đã nói rõ trong bài |
| Vertical Partitioner | Raw/cache/export/restore và khả năng nhận dạng từ fact còn lại cần đánh giá riêng. | [NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance](https://csrc.nist.gov/pubs/sp/800/188/final) | Suy luận, đã nói rõ trong bài |
| In-Place Overwriter | Iceberg Spark SQL DELETE theo predicate; row-level cần extensions; predicate phủ partition có thể xóa metadata-only. | [Iceberg 1.9.0 — Spark Writes](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | Verified |
| In-Place Overwriter | write.delete.mode mặc định copy-on-write, merge-on-read chỉ v2. | [Iceberg 1.9.0 — Configuration](https://iceberg.apache.org/docs/1.9.0/configuration/) | Verified |
| In-Place Overwriter | Snapshot còn hiệu lực có thể đọc lịch sử; expire snapshots dọn file không còn cần thiết. | [Iceberg 1.9.0 — Maintenance](https://iceberg.apache.org/docs/1.9.0/maintenance/) | Verified |
| In-Place Overwriter | Xóa object không chỉ định version khi S3 versioning bật tạo delete marker; noncurrent version giữ riêng. | [Amazon S3 — S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html); [Amazon S3 — Deleting object versions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html) | Verified |
| In-Place Overwriter | S10→S11, 18 dòng trên sáu ngày, retention 7 ngày và SLA 24 giờ là kịch bản; không có ghi đồng thời khi dùng N−18. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| In-Place Overwriter | Tách logical_removed/purged; xác minh lịch sử, file và export; tránh xóa file còn tham chiếu. | [Iceberg 1.9.0 — Maintenance](https://iceberg.apache.org/docs/1.9.0/maintenance/); [Amazon S3 — Deleting object versions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html) | Suy luận, đã nói rõ trong bài |
| Fine-Grained Accessor | RLS không bật mặc định; bật không có policy áp dụng thì default deny; owner thường bypass, FORCE áp cho owner, superuser/BYPASSRLS vẫn bypass. | [PostgreSQL 16 — Row Security Policies](https://www.postgresql.org/docs/16/ddl-rowsecurity.html) | Verified |
| Fine-Grained Accessor | SELECT cấp cột và SELECT cấp bảng là quyền độc lập; revoke cột không loại grant bảng còn hiệu lực. | [PostgreSQL 16 — GRANT](https://www.postgresql.org/docs/16/sql-grant.html) | Verified |
| Fine-Grained Accessor | S3 ListBucket có thể dùng s3:prefix, GetObject theo ARN object; hai phạm vi cần cấp riêng. | [Amazon S3 — Bucket policy examples using condition keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) | Verified |
| Fine-Grained Accessor | Explicit deny thắng allow theo IAM policy evaluation. | [AWS IAM — Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) | Verified |
| Fine-Grained Accessor | 200.000 dòng mỗi miền, miền Bắc ba cột, email lộ khi grant rộng; object tải trực tiếp cần chứa đúng nội dung. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Encryptor | S3 SSE-S3 là baseline cho upload mới từ 05/01/2023; đổi default SSE-KMS không tự đổi object cũ. | [Amazon S3 — Using server-side encryption with AWS KMS keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html); [Amazon S3 — Protecting data with encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html); [Amazon S3 — Setting default server-side encryption behavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-encryption.html) | Verified |
| Encryptor | SSE-KMS PutObject cần GenerateDataKey; multipart cần thêm Decrypt; download cần Decrypt. | [Amazon S3 — Using server-side encryption with AWS KMS keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) | Verified |
| Encryptor | Mã hóa khi lưu và TLS khi truyền là khác phạm vi; server-side giải mã khi tải hợp lệ. | [Amazon S3 — Protecting data with encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) | Verified |
| Encryptor | 300 file SSE-S3, 100 file SSE-KMS; role kiểm kê thiếu Decrypt; finance đọc theo các policy giả định. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Encryptor | Bản plaintext trong log không còn được policy object gốc bảo vệ; quản lý key và kiểm tra version lịch sử riêng. | [Amazon S3 — Protecting data with encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) | Suy luận, đã nói rõ trong bài |
| Anonymizer | NIST hướng dẫn đánh giá nguy cơ tái nhận dạng, loại identifier, biến đổi quasi-identifier và chọn mô hình chia sẻ; masking đơn thuần không đủ. | [NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance](https://csrc.nist.gov/pubs/sp/800/188/final) | Verified |
| Anonymizer | COUNT(*) đếm dòng; COUNT(DISTINCT x) đếm giá trị khác nhau không NULL. | [PostgreSQL 16 — Value Expressions](https://www.postgresql.org/docs/16/sql-expressions.html) | Verified |
| Anonymizer | 80.000 lượt; nhóm A 25 lượt/1 người, B 19 người, C 20 người; ngưỡng 20 chỉ là policy ví dụ, không chứng minh ẩn danh. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Anonymizer | Đánh giá liên kết, khác biệt giữa lần công bố và đóng góp tập trung; hạn chế schema theo mục đích. Không khẳng định ngưỡng bảo đảm pháp lý. | [NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance](https://csrc.nist.gov/pubs/sp/800/188/final) | Suy luận, đã nói rõ trong bài |
| Pseudo-Anonymizer | pgcrypto phân biệt digest và hmac có key. | [PostgreSQL 16 — pgcrypto](https://www.postgresql.org/docs/16/pgcrypto.html) | Verified |
| Pseudo-Anonymizer | Unique constraints bảo vệ khóa không NULL; giữ mapping đã cấp khi retry cần giao thức ghi. | [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html); [PostgreSQL 16 — INSERT](https://www.postgresql.org/docs/16/sql-insert.html) | Verified |
| Pseudo-Anonymizer | 120.000 sự kiện/10.000 người; c17 có a7 ở A, b9 ở B; token ổn định bốn tuần. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Pseudo-Anonymizer | Mapping cho phép tra ngược có quyền; HMAC không giải mã, key theo đối tác giảm khóa nối trực tiếp nhưng không đảm bảo không tái nhận dạng. | [PostgreSQL 16 — pgcrypto](https://www.postgresql.org/docs/16/pgcrypto.html); [NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance](https://csrc.nist.gov/pubs/sp/800/188/final) | Suy luận, đã nói rõ trong bài |
| Secrets Pointer | GetSecretValue trả secret value; mặc định AWSCURRENT khi không có VersionId/VersionStage; AWSPREVIOUS là nhãn có thể chỉ định. | [AWS Secrets Manager — GetSecretValue](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html) | Verified |
| Secrets Pointer | GetSecretValue cần quyền tương ứng, thêm kms:Decrypt khi secret dùng customer-managed key; tránh giá trị trong log. | [AWS Secrets Manager — GetSecretValue](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html); [AWS Secrets Manager — Best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) | Verified |
| Secrets Pointer | Cache và rotation là trách nhiệm cần thiết kế; TTL 2 phút không phải mặc định dịch vụ. | [AWS Secrets Manager — Best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) | Verified |
| Secrets Pointer | K1→K2 lúc 10:00, đồng bộ với API đối tác, 60.000 sự kiện/giờ, 5 phút và giới hạn latency trong câu hỏi. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Secrets Pointer | Retry giới hạn, không ghi secret vào log, giữ input chưa làm giàu. Không bảo đảm SLA khi dịch vụ không khả dụng. | Kịch bản / lập luận / kiểm tra nội bộ | Suy luận, đã nói rõ trong bài |
| Secretless Connector | EC2 IAM role cung cấp credentials tạm thời qua runtime; không cần cấp access key dài hạn tới máy. | [AWS IAM — Use an IAM role for applications on EC2](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html); [AWS IAM — IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html) | Verified |
| Secretless Connector | Credential provider chain dừng khi tìm nguồn; Boto3 xét env trước EC2 role provider. | [AWS SDKs — Standardized credential providers](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html); [Boto3 — Credentials](https://docs.aws.amazon.com/boto3/latest/guide/credentials.html) | Verified |
| Secretless Connector | Trust policy quy định principal có thể assume role; permission policy quy định thao tác; explicit deny có thể giới hạn thêm. | [AWS IAM — IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html); [AWS IAM — Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) | Verified |
| Secretless Connector | GetObject ARN và ListBucket prefix tách riêng; role chỉ đọc không cần quyền ghi. | [Amazon S3 — Bucket policy examples using condition keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) | Verified |
| Secretless Connector | 12 worker, 120 GB/ngày, key cũ và prefix metrics. | Kịch bản / lập luận / kiểm tra nội bộ | Minh họa |
| Secretless Connector | Dọn nguồn credential cũ, kiểm tra danh tính trước thu hồi; cô lập workload và quan sát lỗi vẫn cần. | [AWS SDKs — Standardized credential providers](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html); [AWS IAM — Use an IAM role for applications on EC2](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html) | Suy luận, đã nói rõ trong bài |
| Tất cả | Runtime PostgreSQL RLS/MVCC/concurrency, Spark Iceberg snapshot maintenance, live IAM/KMS/S3/Secrets Manager, timing và chi phí production. | Kịch bản / lập luận / kiểm tra nội bộ | Chưa kiểm chứng |
| Tất cả | Build/renderer thật, partial scoring của multi và case contract outer fields. | Kịch bản / lập luận / kiểm tra nội bộ | Chưa kiểm chứng |

## 3. Danh mục nguồn đã mở
26 URL chính thức. PostgreSQL cố định phiên bản 16; Iceberg cố định 1.9.0; tài liệu AWS/Boto3 là tài liệu dịch vụ/SDK đã mở trong lượt này, không khẳng định phiên bản runtime của owner. NIST dùng trang công bố chính thức SP 800-188 (2023), không khẳng định đã đọc toàn bộ PDF.
| ID | URL | Phạm vi |
|---|---|---|
| pg-delete | [PostgreSQL 16 — DELETE](https://www.postgresql.org/docs/16/sql-delete.html) | DELETE theo điều kiện WHERE; không phải chứng nhận xóa vật lý. |
| pg-tx | [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Transaction gộp thay đổi trong một database; không bao phủ kho độc lập. |
| pg-vac | [PostgreSQL 16 — Routine Vacuuming](https://www.postgresql.org/docs/16/routine-vacuuming.html) | Phiên bản tuple cũ và thu hồi không gian bằng VACUUM. |
| ice-write | [Iceberg 1.9.0 — Spark Writes](https://iceberg.apache.org/docs/1.9.0/spark-writes/) | DELETE theo predicate, metadata-only cho partition khớp đầy đủ; row-level cần extensions. |
| ice-maint | [Iceberg 1.9.0 — Maintenance](https://iceberg.apache.org/docs/1.9.0/maintenance/) | Snapshot, time travel, expire snapshots và file không còn được tham chiếu. |
| s3-version | [Amazon S3 — S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) | Delete marker và phiên bản object cũ trong bucket versioned. |
| pg-rls | [PostgreSQL 16 — Row Security Policies](https://www.postgresql.org/docs/16/ddl-rowsecurity.html) | RLS mặc định chưa bật, default deny khi bật mà không có policy; owner/superuser/BYPASSRLS. |
| pg-grant | [PostgreSQL 16 — GRANT](https://www.postgresql.org/docs/16/sql-grant.html) | Quyền cấp theo bảng hoặc cột; grant cấp bảng không bị phủ định bởi revoke một cột. |
| iam-policy | [AWS IAM — Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) | Explicit deny thắng allow trong quá trình đánh giá quyền. |
| s3-policy | [Amazon S3 — Bucket policy examples using condition keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) | Điều kiện s3:prefix khi list và phạm vi object ARN. |
| s3-kms | [Amazon S3 — Using server-side encryption with AWS KMS keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) | SSE-S3 mặc định cho upload mới; PutObject cần GenerateDataKey, download cần Decrypt khi dùng SSE-KMS. |
| s3-enc | [Amazon S3 — Protecting data with encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) | At-rest/in-transit protection and default encryption changes not retroactive to existing objects. |
| nist | [NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance](https://csrc.nist.gov/pubs/sp/800/188/final) | Đánh giá rủi ro tái nhận dạng, quasi-identifiers, mô hình chia sẻ và giới hạn masking. |
| pg-crypto | [PostgreSQL 16 — pgcrypto](https://www.postgresql.org/docs/16/pgcrypto.html) | digest và HMAC là các hàm khác nhau; HMAC cần khóa. |
| sm-get | [AWS Secrets Manager — GetSecretValue](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html) | Trả về secret value; AWSCURRENT mặc định; quyền GetSecretValue và Decrypt cho customer-managed key. |
| sm-best | [AWS Secrets Manager — Best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html) | Giới hạn quyền, caching, rotation và monitoring. |
| ec2-role | [AWS IAM — Use an IAM role for applications on EC2](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html) | IAM role cung cấp credentials tạm thời thay vì cấp access key dài hạn. |
| sdk-chain | [AWS SDKs — Standardized credential providers](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html) | Chuỗi tìm credential dừng tại nguồn hợp lệ; khác biệt SDK. |
| boto | [Boto3 — Credentials](https://docs.aws.amazon.com/boto3/latest/guide/credentials.html) | Boto3 tìm nguồn credential theo thứ tự; IAM role EC2 khi không có nguồn ưu tiên hơn. |
| pg-insert | [PostgreSQL 16 — INSERT](https://www.postgresql.org/docs/16/sql-insert.html) | ON CONFLICT DO NOTHING and conflict target. |
| pg-constraints | [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html) | Unique constraints and primary keys; use NOT NULL for identifiers. |
| pg-agg | [PostgreSQL 16 — Value Expressions](https://www.postgresql.org/docs/16/sql-expressions.html) | COUNT(*) counts rows; COUNT(DISTINCT x) counts distinct non-null values. |
| ice-config | [Iceberg 1.9.0 — Configuration](https://iceberg.apache.org/docs/1.9.0/configuration/) | write.delete.mode defaults to copy-on-write; merge-on-read supported for v2 only. |
| s3-del-version | [Amazon S3 — Deleting object versions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html) | Delete without version ID in versioned bucket adds a delete marker; noncurrent version expiration is separate. |
| s3-default | [Amazon S3 — Setting default server-side encryption behavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-encryption.html) | SSE-S3 baseline and choosing SSE-KMS as default. |
| iam-role | [AWS IAM — IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html) | Redirects to IAM roles; trust policy and permission policy serve different purposes. |

## 4. Competency objectives và distractor gần nhất
Các distractor gần đúng bên dưới chỉ ra giả định khác biệt; chưa có thống kê từ ứng viên thật. Vị trí được tính sau khi xoay lựa chọn.
| ID | Level / skill | Objective | Distractor gần đúng và điều kiện bị vi phạm |
|---|---|---|---|
| `sys-sec-vp-layout` | J / modeling | Chọn cách tách định danh khỏi fact khi giữ lịch sử nghiệp vụ. | B: Tách lịch sử theo ngày và bổ sung index theo khách; cập nhật thông tin liên hệ trong mọi partition có đơn. — Định vị nhanh hơn nhưng thuộc tính liên hệ vẫn lặp theo đơn. |
| `sys-sec-vp-replay` | M / reliability | Ngăn replay và writer đồng thời tái tạo hồ sơ đã xóa. | A: Ghi sổ và xóa cùng transaction; writer đọc sổ ở đầu job rồi nạp các hồ sơ còn hợp lệ khi tính xong. — Một yêu cầu xóa mới có thể commit sau lần đọc sổ. |
| `sys-sec-vp-evidence` | S / governance | Thiết kế bằng chứng hoàn tất tách khỏi xóa dòng hiện hành. | A: Đối soát hồ sơ và mọi file phục vụ; giữ backup bảy ngày rồi hoàn tất, coi raw là dữ liệu nguồn không thuộc yêu cầu. — Raw chưa tách là bản sao thuộc phạm vi cần xử lý. |
| `sys-sec-io-scope` | J / diagnosis | Chọn phạm vi predicate thay vì bỏ cả partition. | B: Tạo bảng lọc theo khách và chuyển ứng dụng sang bảng mới; giữ bảng hiện tại để phục vụ rollback. — Ứng dụng chưa thể đổi giao diện và bản hiện hành vẫn chứa dòng. |
| `sys-sec-io-history` | M / reliability | Nhận diện lịch sử vẫn giữ dữ liệu sau commit. | B: Ghi logical_removed sau đối soát S11; khi chạy expire snapshots thành công, ghi purged mà không kiểm tra versioning của bucket. — Phiên bản object cũ có thể còn dù bảo trì bảng hoàn tất. |
| `sys-sec-io-sla` | S / governance | Đánh giá mâu thuẫn SLA purge và lịch sử được giữ. | A: Giữ xóa theo predicate và rút quyền đọc lịch sử ngay; giữ retention bảy ngày, cam kết purge khi quyền truy cập bị thu hồi. — Thu hồi quyền không thỏa yêu cầu hủy mọi bản sao. |
| `sys-sec-fg-columns` | J / governance | Phân biệt quyền lọc dòng và quyền đọc cột. | A: Bật RLS theo branch_id cho role miền Bắc và cấp SELECT cả bảng; ẩn email tại dashboard và công cụ xuất. — Truy vấn trực tiếp vẫn có quyền đọc email. |
| `sys-sec-fg-grant` | M / diagnosis | Chẩn đoán quyền cấp bảng vẫn cho đọc cột. | A: Revoke SELECT trên cột email cho analyst; giữ membership có SELECT cấp bảng và kiểm thử lại các truy vấn miền Bắc. — Revoke cột không phủ định quyền cấp bảng còn hiệu lực. |
| `sys-sec-fg-object` | S / governance | Chọn ranh giới quyền phù hợp khi cho tải Parquet trực tiếp. | B: Tạo file miền Bắc ba cột; giới hạn ListBucket theo prefix Bắc nhưng giữ GetObject trên toàn bucket để client tương thích. — Biết object key khác vẫn có thể dẫn đến đọc ngoài phạm vi. |
| `sys-sec-en-gates` | J / governance | Nhận ra quyền giải mã tách khỏi quyền đọc object. | A: Cả hai tải được plaintext nhóm mới vì GetObject là quyền đọc; KMS chỉ tham gia lúc ghi object vào bucket. — KMS Decrypt vẫn cần khi download object SSE-KMS. |
| `sys-sec-en-migrate` | M / operations | Xác minh cơ chế mã hóa của từng nhóm object lịch sử. | A: Đặt default encryption thành SSE-KMS, kiểm thử finance trên 100 file mới và xác nhận bucket đã có cấu hình mới. — Cấu hình mới không đổi cơ chế bảo vệ của 300 file cũ. |
| `sys-sec-en-boundary` | S / tradeoff | Phân biệt mã hóa với kiểm soát việc sử dụng plaintext. | B: Mã hóa log bằng key riêng và vẫn cấp quyền giải mã log cho inventory để họ tiếp tục kiểm kê và debug. — Inventory vẫn đọc được nội dung bị cấm. |
| `sys-sec-an-grain` | J / modeling | Chọn dữ liệu nhóm phù hợp với mục đích chia sẻ. | B: Xuất từng lượt, bỏ customer_id nhưng giữ tuổi, khu vực, thời điểm để đối tác tự tổng hợp và kiểm tra nhóm. — Giữ chi tiết không cần thiết có thể hỗ trợ liên kết. |
| `sys-sec-an-threshold` | M / diagnosis | Phân biệt số sự kiện và số người trong ngưỡng công bố. | D: Dùng COUNT(DISTINCT customer_id) trong HAVING, xuất ngay các nhóm đủ 20 khách mà không cần đánh giá tiếp. — Đáp ứng ngưỡng nhưng bỏ bước đánh giá bắt buộc. |
| `sys-sec-an-release` | S / governance | Nhận diện rủi ro suy luận dù vượt ngưỡng nhóm. | A: Giữ cả hai bản xuất, áp ngưỡng 20 khách cho từng nhóm và duyệt từng bảng độc lập trước khi gửi. — Đánh giá độc lập bỏ qua khả năng kết hợp các bản phát hành. |
| `sys-sec-pa-scope` | J / modeling | Chọn token ổn định theo đối tác và khách. | A: Cấp một token ngẫu nhiên ổn định theo khách; dùng cùng token cho A và B, giữ mapping trong vùng kiểm soát. — Hai bên có khóa chung để nối trực tiếp. |
| `sys-sec-pa-retry` | M / reliability | Giữ mapping nhất quán trước retry và allocation đồng thời. | C: Ràng buộc duy nhất đối tác/khách; khi xung đột cập nhật token bằng giá trị vừa sinh và xuất giá trị mới nhất. — Ghi đè a7 phá liên kết với tuần một. |
| `sys-sec-pa-hmac` | S / tradeoff | Đánh giá HMAC theo phạm vi key và khả năng liên kết. | A: Dùng HMAC với một key chung cho A và B, giữ key ổn định bốn tuần và không giao key ra ngoài. — Kết quả giống nhau vẫn cho phép nối trực tiếp giữa hai bên. |
| `sys-sec-sp-reference` | J / governance | Chọn tham chiếu secret khi đích chỉ hỗ trợ API key. | A: Lưu key từng môi trường trong Secrets Manager; pipeline triển khai lấy key rồi ghi vào file cấu hình của job. — Giá trị vẫn nằm trong file triển khai bị cấm. |
| `sys-sec-sp-rotation` | M / operations | Phân biệt phiên bản hiện hành với cache ứng dụng. | A: Cache mười phút, chỉ làm mới theo TTL; giữ sự kiện lỗi và retry sau khi phiên bản cache mới được lấy. — TTL có thể kéo dài lỗi vượt năm phút. |
| `sys-sec-sp-failure` | S / reliability | Thiết kế xử lý lỗi retrieval không làm rò key hoặc mất dữ liệu. | B: Giới hạn retry, giữ sự kiện chờ và ghi toàn bộ cấu hình client cùng cache K1 vào log hạn chế để điều tra. — Ghi giá trị secret vào log vẫn bị cấm dù quyền log hạn chế. |
| `sys-sec-sc-role` | J / governance | Chọn IAM role thay cho phân phối access key dài hạn. | C: Lưu access key IAM user trong Secrets Manager, cho cả 12 worker truy xuất và tự làm mới theo lịch rotation. — Vẫn phải duy trì access key dài hạn thay vì dùng danh tính workload. |
| `sys-sec-sc-chain` | M / diagnosis | Chẩn đoán credential provider chain và kiểm thử migration. | A: Giữ biến môi trường, khởi động lại worker và kiểm tra GetObject thành công, sau đó thu hồi key IAM user. — Thành công có thể đến từ key cũ còn hiệu lực. |
| `sys-sec-sc-scope` | S / tradeoff | Tách trust, permission và ranh giới truy cập object. | A: Giữ trust cho EC2 và giới hạn ListBucket theo prefix metrics, giữ GetObject toàn bucket để client đọc object đã biết. — Role vẫn có thể tải object tài chính nếu biết key. |
| `sys-sec-mixed-boundaries` | M / governance | Nhận diện các biện pháp đáp ứng đúng phạm vi khi kết hợp nhiều pattern. | C cấp thêm Decrypt dù kiểm kê chỉ cần list; E dùng token khi không cần linkability. |
| `sys-sec-case` | S / governance | Phối hợp vòng đời dữ liệu, phân quyền, mã hóa, chia sẻ và xác thực theo yêu cầu độc lập. | Năm bước: phạm vi xóa; quyền dòng/cột; migration lịch sử; release review; giao thức xác thực từng đích. |

### Senior case — rubric theo bước
| Criterion | Points | Evidence cần tìm | Distractor gần đúng |
|---|---:|---|---|
| Phạm vi xóa | 20 | Thỏa phạm vi xóa và giữ dữ liệu được phép. | C: Tách hồ sơ theo khóa ngẫu nhiên, giữ fact không chứa liên hệ; xử lý raw và bản xuất nhưng restore không áp sổ xóa. — Vi phạm điều kiện ngoại lệ backup. |
| Phân quyền đọc | 20 | Thực thi cả quyền dòng lẫn cột ở database. | A: Bật RLS miền Bắc và cấp SELECT cả bảng; cấu hình công cụ SQL chỉ hiện ba cột nghiệp vụ theo mặc định. — Grant rộng vẫn cho đọc cột không được phép. |
| Mã hóa lịch sử | 20 | Bao phủ cả hai nhóm và giữ đường đọc được phép. | D: Chuyển mọi object hiện hành sang SSE-KMS, giữ các version SSE-S3 cũ có thể tải để hỗ trợ rollback nhanh. — Phiên bản phục vụ cũ vẫn thiếu ranh giới riêng. |
| Mức chi tiết phát hành | 20 | Phù hợp mục đích và điều kiện công bố. | B: Tổng hợp đúng ba chiều, đếm khách riêng biệt, công bố mọi nhóm vượt ngưỡng mà không đánh giá khả năng suy luận. — Bỏ bước đánh giá bắt buộc. |
| Danh tính workload | 20 | Phù hợp hai giao thức xác thực khác nhau. | B: API dùng tham chiếu secret và chính sách làm mới; S3 dùng IAM user key trong secret manager và tự rotation. — Vẫn duy trì credential IAM dài hạn cho worker. |

## 5. Structural validation
Đã chạy Python source với helper giả lập J/M/S, vi, bilingual, opt. Kiểm tra exact keys, node kind, nhóm slug, ID, references, level/hints, 4 option single, correct list và index, case requirements dạng cặp, step criterion, tổng 100; không có scoring. Các field ngoài case `options=[]` và `correct=[]` giữ theo yêu cầu chung “mỗi câu bắt buộc có”; cần owner xác nhận build thật.
| Reading | VI words | EN words |
|---|---:|---:|
| Family | 431 | 383 |
| Vertical Partitioner | 681 | 594 |
| In-Place Overwriter | 672 | 594 |
| Fine-Grained Accessor | 636 | 563 |
| Encryptor | 693 | 592 |
| Anonymizer | 742 | 612 |
| Pseudo-Anonymizer | 695 | 594 |
| Secrets Pointer | 673 | 577 |
| Secretless Connector | 655 | 579 |

| Question | Prompt words | Explain words | Correct index | Option lengths (words) |
|---|---:|---:|---|---|
| `sys-sec-vp-layout` | 81 | 78 | [0] | [24, 22, 20, 24] |
| `sys-sec-vp-replay` | 81 | 77 | [1] | [23, 22, 21, 21] |
| `sys-sec-vp-evidence` | 91 | 76 | [2] | [26, 24, 26, 25] |
| `sys-sec-io-scope` | 78 | 75 | [3] | [20, 20, 21, 21] |
| `sys-sec-io-history` | 80 | 76 | [0] | [20, 21, 20, 21] |
| `sys-sec-io-sla` | 87 | 76 | [1] | [25, 21, 24, 26] |
| `sys-sec-fg-columns` | 72 | 72 | [2] | [21, 22, 20, 22] |
| `sys-sec-fg-grant` | 78 | 70 | [3] | [22, 21, 21, 19] |
| `sys-sec-fg-object` | 82 | 70 | [0] | [18, 22, 22, 21] |
| `sys-sec-en-gates` | 77 | 71 | [1] | [21, 18, 21, 20] |
| `sys-sec-en-migrate` | 76 | 70 | [2] | [21, 22, 18, 21] |
| `sys-sec-en-boundary` | 82 | 70 | [3] | [24, 23, 24, 20] |
| `sys-sec-an-grain` | 85 | 78 | [0] | [20, 22, 23, 23] |
| `sys-sec-an-threshold` | 85 | 69 | [1] | [19, 19, 17, 18] |
| `sys-sec-an-release` | 88 | 76 | [2] | [21, 20, 24, 26] |
| `sys-sec-pa-scope` | 81 | 76 | [3] | [22, 20, 22, 21] |
| `sys-sec-pa-retry` | 77 | 70 | [0] | [22, 22, 23, 22] |
| `sys-sec-pa-hmac` | 82 | 77 | [1] | [22, 20, 21, 23] |
| `sys-sec-sp-reference` | 83 | 74 | [2] | [21, 22, 23, 24] |
| `sys-sec-sp-rotation` | 96 | 76 | [3] | [22, 24, 22, 21] |
| `sys-sec-sp-failure` | 86 | 73 | [0] | [25, 24, 22, 25] |
| `sys-sec-sc-role` | 74 | 70 | [1] | [20, 22, 21, 22] |
| `sys-sec-sc-chain` | 74 | 69 | [2] | [21, 22, 24, 25] |
| `sys-sec-sc-scope` | 82 | 72 | [3] | [21, 22, 22, 22] |
| `sys-sec-mixed-boundaries` | 93 | 75 | [0, 1, 3] | [22, 20, 19, 21, 20] |
| `sys-sec-case` | 96 | 75 | [] | [] |

| Case step | Prompt words | Correct index | Option lengths |
|---|---:|---|---|
| Phạm vi xóa | 86 | [0] | [25, 23, 25, 22] |
| Phân quyền đọc | 78 | [1] | [23, 21, 23, 22] |
| Mã hóa lịch sử | 79 | [2] | [22, 21, 20, 20] |
| Mức chi tiết phát hành | 81 | [3] | [23, 23, 22, 22] |
| Danh tính workload | 80 | [0] | [19, 21, 23, 22] |

Tất cả 18 bản đọc trong khoảng quy định, 26/26 prompt và explain, 5/5 case-step prompt. 24 câu single có 4 option, 5 bước case có 4 option. Đáp án đúng single A/B/C/D = 6/6/6/6; 24/24 single và 5/5 step không có đáp án đúng dài nhất duy nhất. Đây chỉ là kiểm tra tín hiệu độ dài, không chứng minh distractor khó. 8/8 figure ID khớp cả hai ngôn ngữ; không có why bắt đầu “Đúng:” hay “Sai:”; prompt kết thúc bằng câu hỏi. Đã kiểm tra tự động dấu tiếng Việt trong EN (không phát hiện), đọc lại VI; giữ thuật ngữ kỹ thuật, code và identifier tiếng Anh theo yêu cầu. Không dùng bộ phân loại ngôn ngữ tự động để chứng minh bản VI không có đoạn tiếng Anh; không thấy đoạn văn tiếng Anh ngoài code/thuật ngữ. Đếm từ theo split whitespace, gồm code và bảng. 8 câu Senior có spoken, một Middle và case cũng có spoken; các câu còn lại không có field tùy chọn này.

### Các phép kiểm tra đã thực thi

- SQLite: 240 facts remain, one erasure record, no private profile after repeat
- SQLite: modeled sequential replay guard prevents restoring c17
- SQLite: predicate deletes exactly 18 of 30 example records across six dates
- SQLite: group A (25 visits, one person) and group B (19) withheld; C (20) selected for review
- SQLite: retry preserves a7 for A and b9 for B
- Python: illustrative HMAC stable for same key/input and different for two example keys
- Botocore Stubber: Secrets Pointer snippet uses correct operation and SecretId
- Botocore Stubber: Secretless Connector snippet uses expected bucket/key

SQLite chỉ xác minh invariant quan hệ và số liệu minh họa; không kiểm tra MVCC, RLS, concurrent allocation, transaction giữa nhiều engine hay physical purge. Botocore Stubber xác minh request shape và response giả lập, không gọi AWS, không kiểm tra IAM, role resolution hoặc KMS thực tế. Các block Python đã parse bằng ast. SQL PostgreSQL-specific RLS và Spark DELETE chưa được thực thi trên engine đích.
## 6. Rubric (1–5)
Thang: 1 thiếu cơ bản; 2 còn lỗi trọng yếu; 3 dùng được để review, cần cải thiện; 4 có lập luận và kiểm chứng tài liệu, còn khoảng trống thực thi; 5 yêu cầu bằng chứng đủ và không còn sai sót trọng yếu trong phạm vi. Điểm là self-review, không có reviewer độc lập.
| Nhóm | Tiêu chí | Điểm | Bằng chứng / lý do chưa cao hơn |
|---|---|---:|---|
| Academic (35%) | Độ chính xác khái niệm | 4 | Tách logical/physical, role/key, pseudonym/anonymization; chưa chạy engine/policy thật và chưa có chuyên gia security review. |
| Academic (35%) | Độ sâu | 4 | Mỗi pattern có điều kiện, thất bại, trade-off; chưa có migration runbook chi tiết. |
| Academic (35%) | Lập luận cơ chế | 4 | Timeline và quan hệ nhân quả; chưa mô phỏng concurrency thật. |
| Academic (35%) | Tính chặt chẽ kỹ thuật | 4 | Source version, explicit assumptions, code nhỏ; RLS/Iceberg chưa test runtime. |
| Academic (35%) | Thực tế production | 4 | SLA, 7-day backup, replay, permission, rotation; số liệu minh họa, không có telemetry thật. |
| Academic (35%) | Trade-off | 4 | Từng bài có lựa chọn khác và điều kiện áp dụng; chưa định lượng cost KMS/I/O. |
| Academic (35%) | Khả năng chuyển giao | 4 | Ranh giới copy/reader/key chung; tập trung PostgreSQL, Iceberg, AWS. |
| Academic (35%) | Bằng chứng | 4 | Nguồn chính thức đã mở và 8 test model/stub; chưa xác nhận deploy. |
| Editorial (30%) | Văn phong song ngữ | 4 | Tự viết VI/EN, timeline VI; thuật ngữ role/grant/key còn nhiều, cần owner đọc. |
| Editorial (30%) | Bố cục và nhất quán | 4 | 18 reading, marker, tên bảng, ngày và số liệu; còn cần review theo FMC thật. |
| Editorial (30%) | Độ dài và schema | 4 | Đạt kiểm tra helper giả lập, chưa có build thật. |
| Editorial (30%) | Hình minh họa | 4 | 8 spec có state và nhãn; chưa có renderer để kiểm chứng giao diện. |
| Assessment (25%) | Tính thực tế và phân cấp | 4 | 3 câu mỗi pattern, ràng buộc và câu hỏi riêng; câu Junior vẫn đơn giản. |
| Assessment (25%) | Distractor | 3 | Độ dài cân bằng, gần đúng được chỉ ra; một số phương án sai về IAM/API và threshold dễ loại, chưa có thử nghiệm. |
| Assessment (25%) | Explain, why và hints | 4 | Why trực tiếp, explain 60–100 từ, hints đúng số lượng; vẫn có hint khá trực tiếp ở Junior. |
| Assessment (25%) | Case và scoring | 4 | 5 bước, 4 lựa chọn, tổng 100; multi/case chưa test renderer thật. |
| Learning (10%) | Mục tiêu và chuyển giao | 4 | 26 competency objectives và liên kết giữa family. |
| Learning (10%) | Phản hồi và thực hành | 4 | Why theo phương án, follow_up và một số spoken; chưa thử phỏng vấn với ứng viên. |

| Nhóm | Trọng số | Trung bình | Điểm có trọng số |
|---|---:|---:|---:|
| Academic | 35% | 4.00 | 1.4000 |
| Editorial | 30% | 4.00 | 1.2000 |
| Assessment | 25% | 3.75 | 0.9375 |
| Learning | 10% | 4.00 | 0.4000 |

**Tổng: 3.9375/5 (3.94 khi làm tròn).** Độ chính xác khái niệm 4/5, thấp nhất 3/5. Chưa đạt ngưỡng ≥4.2 và độ chính xác = 5. Không tự nâng điểm.
## 7. Câu hỏi mở cho owner
- Repo: xác nhận schema helper, outer case fields, tag taxonomy (`tool:sql`, `tool:secrets-manager`, `tool:iam`, `tool:boto3`), collision ID khi ghép family, partial scoring multi. Chưa có scripts/system_content.py thực tế và reviews/fast-metadata-cleaner.md nên chỉ theo Spec 067 đã cung cấp.
- Sách: có chấp nhận gộp Fine-Grained Accessor for Tables và for Resources thành một bài như Spec 067 không? Có muốn thêm đối chiếu Trino/Lake Formation sau khi kiểm chứng không?
- Erasure: review retention thực, thời hạn xóa, raw, file xuất, backup và kho versioned; khóa đồng bộ per-customer cần design/test riêng; sổ xóa không tự là cơ chế locking.
- Privacy: đội security cần đánh giá mô hình disclosure và phạm vi token; ngưỡng 20 chỉ là minh họa, không dùng như chứng minh vô danh.
- IAM/KMS: kiểm thử negative access bằng đúng role, permission/key policy, object version, provider chain, rotation outage. Chưa có AWS account test trong môi trường này.
- Assessment: review blind options, mức độ gợi ý, cân bằng độ khó, thử với ít nhất vài ứng viên trước khi thay đổi rubric; cần review senior distractor để đạt điểm 4 trở lên.
- Figures: dev dựng 8 component và kiểm tra cả VI/EN; chưa render.
**Kết luận: self-review, chờ owner review; chưa duyệt publish.**

---

# Security — Figure specifications

All values are illustrative, dated 2026-11-15. Build components in the existing renderer; no implementation is included. The same ID is used in Vietnamese and English.



## `security-vertical-split` — Vertical Partitioner

Type: before/after with a replay inset.
Left panel `Order History`: rows o1/c17, o2/c17, … o240/c17; fields `Amount`, `Email`, `Phone`.
Right panel `Order Facts`: 240 rows; `Private Profile`: c17 → 1 row; `Erasure Register`: c17. Show profile crossed out only; join line `Customer Key`.
Inset `Old Raw` → `Registry Check` → `Blocked Profile`. Show fact count unchanged.
Meaning: the split reduces logical contact occurrences, and replay needs a separate guard.



## `security-overwrite-history` — In-Place Overwriter

Type: snapshot timeline.
`S10` → `S11` with six affected days labeled `6 Days`; show `18 Events` retained only in S10, `Other Events` in both.
Below: `Old Files` linked to S10, `New Files` linked to S11. Separate gates `Logical Removal` and `Verified Purge`; note `Versioned Objects` as separate evidence.
Meaning: current visibility and physical retention are distinct milestones.



## `security-access-boundary` — Fine-Grained Accessor

Type: flow with two checks.
`Analyst North` → `Column Grant` (Order ID, Branch ID, Amount; Email denied) → `Row Policy` (North 200k; Central 200k and South 200k excluded) → `Allowed Result`.
Side panel `Broad Grant` → `Email Visible` while row policy remains.
Meaning: row and column scope are independent authorization checks.



## `security-encryption-gates` — Encryptor

Type: two-gate access matrix.
`Finance Role` → `Object Access` allowed → `KMS Decrypt` allowed → `Plaintext`.
`Inventory Role` → `Object Access` accidentally allowed → `KMS Decrypt` denied → `Blocked`.
Below: `300 SSE-S3` vs `100 SSE-KMS`, separated by `Config Change`.
Meaning: independent decryption authority protects the new group; the old group still needs migration.



## `security-anon-release` — Anonymizer

Type: before/after and threshold table.
`Visit Detail` → `Group Statistics` → `Disclosure Review` → `Release`.
Show `Group A`: 25 visits, 1 customer, `Hold`; `Group B`: 19 customers, `Hold`; `Group C`: 20 customers, `Review`.
Show no individual identifiers in `Group Statistics`.
Meaning: counting distinct subjects and assessing residual disclosure risk are separate checks.



## `security-token-scope` — Pseudo-Anonymizer

Type: two recipient lanes.
`Customer c17` → `Token Map` → `Partner A` token a7 in `Week 1` and `Week 2`; `Partner B` token b9.
Show `Retry` in A resolving to a7. Show `Mapping Vault` restricted, with no export arrow carrying customer_id.
Meaning: stability is required within a recipient, not across recipients.



## `security-secret-rotation` — Secrets Pointer

Type: timeline with cache lanes.
`Secret Store`: K1 → `AWSCURRENT K2` at 10:00; `Partner API`: K1 revoked, K2 active; `Job Cache`: K1 at 09:58, stale at 10:00, refresh to K2.
Add failed branch `No Refresh` → `Backlog` at 10:05.
Meaning: resolving a reference and refreshing a running cache are separate responsibilities.



## `security-workload-identity` — Secretless Connector

Type: flow with credential-provider fork.
`12 Workers` → `Credential Chain` with paths `Environment Key` (old) and `Instance Role` (target). Target path → `Temporary Credentials` → `Scoped S3 Read`.
Show `curated/metrics/` allowed and other prefixes excluded. Mark old source removed during migration.
Meaning: a role supplies temporary credentials, but the application must verify which provider is actually used.

