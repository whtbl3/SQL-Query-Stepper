# Review: Storage family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit da24035), integrated locally for the owner's review. The author's own score is 3.94/5,
below the 4.2 gate, with conceptual accuracy 4 (gate: 5). Nothing here is PASS.

## Integration notes (in the repo, 2026-12-04)

- Content: `scripts/system_content_storage.py`, added to `FAMILY_MODULES`. Built on the first
  run with no edits (64 nodes, 183 questions in total). 9 patterns in 4 subgroups, 29 questions
  (27 single, 1 multi with 5 options, 1 case with 5 steps of 4 options).
- No edits to the content. The case already had no top-level `options` / `correct` (the
  da24035 prompt line worked). Ruff reformatted the quotes only.
- 9 figures built in `readingFigures.tsx` from the spec (B), checked at 1440px in vi and en.
  Simplified from the spec: tables and stage rows instead of drawn panels. Labels shortened so
  table headers fit on one line (for example "Custom reader" / "Iceberg reader", "r7 · 120 files").

## Integrator's notes for the owner (not part of the author's self-review)

- Correct answers sit at A/B/C/D 7/7/7/6 (+ multi [0, 1, 3]). No "Đúng:" / "Sai:" prefixes;
  prompts end with a real question.
- I opened all 22 source URLs (all 200). Checked against the pages: PostgreSQL 16 range bounds
  inclusive lower / exclusive upper, and "too many partitions" means longer planning and more
  memory; `REFRESH MATERIALIZED VIEW` completely replaces the contents, needs the owner,
  CONCURRENTLY needs a UNIQUE index with column names only covering all rows, and only one
  refresh runs at a time per view; Redshift manifest `mandatory` defaults to false and "if a
  file is listed twice, the file is loaded twice"; Iceberg 1.9.0 `write.metadata.metrics.default`
  `truncate(16)` with per-column `write.metadata.metrics.column.<col>`; `rewrite_data_files`
  strategy binpack or sort, default binpack; partition evolution leaves old data written with an
  earlier spec unchanged (split planning); Spark 3.5.6 `spark.sql.parquet.filterPushdown`
  default true. Other claims (Parquet footer and column chunks, Iceberg v2 bucket hash and
  conservative bounds, PostgreSQL join and constraint semantics) match what I know; I did not
  reread those pages.
- Still open, for you to decide:
  - Questions are Vietnamese only; `spoken` on Senior questions and the case only (9).
  - No `pitfalls` on any question again (other families before Security have two each).
  - Custom section headings per reading again, mixed with "Hỏng ra sao"; they render fine.
  - The Manifest reading names Readiness Marker (Ingestion) as a complement; it is not linked.

---

# Storage — Self-review

**Trạng thái: self-review, chờ owner review.**

Đặc tả: Spec 067, file đầu vào `Văn bản đã dán (1)(20261204-031956).txt`. Phạm vi 9 pattern, 10 node, 20 bài đọc VI/EN, 27 câu single, 1 multi, 1 case 5 bước. Case không có `options` / `correct` ở cấp ngoài. Chưa tích hợp vào repository, chưa có file `reviews/fast-metadata-cleaner.md` để đối chiếu trực tiếp. Không có tuyên bố review độc lập hoặc duyệt publish.

## Phạm vi đối chiếu sách

Đã tìm và đọc các đoạn liên quan trong Chapter 8 và Appendix, *Data Engineering Design Patterns*, Bartosz Konieczny, O'Reilly (2025), bản PDF người dùng đã cung cấp trước đó. Chapter 8 phân biệt partitioning, clustering, read performance optimization và data representation; nội dung ở đây dùng 4 subgroup tương ứng. Các ví dụ, số liệu, tình huống, lời giải và câu hỏi do Chalkline xây dựng, không sao chép ví dụ của sách. Vertical Partitioner ở Storage là bố trí thuộc tính để tối ưu truy cập, không phải xử lý yêu cầu xóa dữ liệu cá nhân. Không có URL công khai của từng trang sách đã được mở trong lượt này; đối chiếu tên và phạm vi dùng bản PDF trong Library, không gán cho sách các chi tiết kỹ thuật riêng của bài.

## Accuracy

Verified nghĩa là tài liệu chính thức đã được mở và nội dung liên quan đã được đối chiếu, không phải đã chạy trên engine. Các số liệu kịch bản và chi phí là mô hình giả định; không phải benchmark production. Các quyết định về revision pointer, staging, ledger và coordinator là thiết kế đề xuất có giả định, không được gán là tính năng tự có của hệ thống.

| Pattern | Khẳng định / phạm vi | Nguồn | Trạng thái |
|---|---|---|---|
| horizontal-partitioner | Range partition lower bound inclusive, upper exclusive; pruning | [pgpart](https://www.postgresql.org/docs/16/ddl-partitioning.html) | Verified |
| horizontal-partitioner | Hidden partition transform derives filters from source column | [icepart](https://iceberg.apache.org/docs/1.9.0/partitioning/); [icedddl](https://iceberg.apache.org/docs/1.9.0/spark-ddl/) | Verified |
| horizontal-partitioner | Partition evolution leaves old files unchanged | [iceevo](https://iceberg.apache.org/docs/1.9.0/evolution/) | Verified |
| horizontal-partitioner | 30 × 40 GB; 85% daily queries; arrival-date bug | Kịch bản / mô hình suy luận riêng | Minh họa |
| vertical-partitioner | Parquet row groups and column chunks allow projection by a capable reader | [parquet](https://parquet.apache.org/docs/file-format/) | Verified |
| vertical-partitioner | Left join preserves unmatched left rows; unique key controls multiplicity | [pgjoin](https://www.postgresql.org/docs/16/queries-table-expressions.html); [pgconstraints](https://www.postgresql.org/docs/16/ddl-constraints.html) | Verified |
| vertical-partitioner | Same database transaction/statement snapshots versus independently published tables | [pgiso](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| vertical-partitioner | 1 GB core, 9.08 GB detail, 95% reads | Kịch bản / mô hình suy luận riêng | Minh họa |
| bucket | Iceberg V2 bucket hash and hidden partition filtering | [icespec](https://iceberg.apache.org/spec/); [icepart](https://iceberg.apache.org/docs/1.9.0/partitioning/); [icedddl](https://iceberg.apache.org/docs/1.9.0/spark-ddl/) | Verified |
| bucket | Evolution does not rewrite old bucket files | [iceevo](https://iceberg.apache.org/docs/1.9.0/evolution/) | Verified |
| bucket | No guaranteed shuffle-free join or uniform bytes from bucket alone | [iceevo](https://iceberg.apache.org/docs/1.9.0/evolution/) | Suy luận, đã nói rõ trong bài |
| bucket | 600 GB / 64 = 9.375 GB ideal average | Kịch bản / mô hình suy luận riêng | Minh họa |
| sorter | Iceberg sort order evolution leaves existing files unchanged | [iceevo](https://iceberg.apache.org/docs/1.9.0/evolution/) | Verified |
| sorter | rewrite_data_files supports sort strategy and sort_order | [iceproc](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified |
| sorter | No SQL result ordering without ORDER BY | [pgselect](https://www.postgresql.org/docs/16/sql-select.html) | Verified |
| sorter | Sorting within fixed file preserves min/max; ideal 24 vs 1 | Kịch bản / mô hình suy luận riêng | Suy luận, đã nói rõ trong bài |
| metadata-enhancer | Iceberg V2 field bounds optional and conservative | [icespec](https://iceberg.apache.org/spec/) | Verified |
| metadata-enhancer | Default metrics truncate(16) and per-column configuration | [iceconf](https://iceberg.apache.org/docs/1.9.0/configuration/) | Verified |
| metadata-enhancer | Parquet footer; Spark Parquet filter pushdown default true | [parquet](https://parquet.apache.org/docs/file-format/); [sparkpq](https://spark.apache.org/docs/3.5.6/sql-data-sources-parquet.html) | Verified |
| metadata-enhancer | F2 and F3 retained; stale custom metadata false exclusion | Kịch bản / mô hình suy luận riêng | Minh họa |
| dataset-materializer | PostgreSQL materialized view persists results; full replacement refresh | [pgmv](https://www.postgresql.org/docs/16/rules-materializedviews.html); [pgrefresh](https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html) | Verified |
| dataset-materializer | CONCURRENTLY requires populated view and qualifying unique index; one refresh at a time | [pgrefresh](https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html) | Verified |
| dataset-materializer | 60×40 versus 6×40; freshness timeline | Kịch bản / mô hình suy luận riêng | Minh họa |
| manifest | Redshift manifest lists explicit full paths; mandatory defaults false; duplicate entries load twice | [redshift](https://docs.aws.amazon.com/redshift/latest/dg/loading-data-files-using-manifest.html) | Verified |
| manifest | Iceberg V2 manifests and manifest lists identify snapshot files | [icespec](https://iceberg.apache.org/spec/) | Verified |
| manifest | Manifest cannot establish immutable bytes or exactly-once append on its own | Kịch bản / mô hình suy luận riêng | Suy luận, đã nói rõ trong bài |
| manifest | 120 × 100 MB; two correction files | Kịch bản / mô hình suy luận riêng | Minh họa |
| normalizer | Primary key uniqueness, foreign key reference integrity | [pgconstraints](https://www.postgresql.org/docs/16/ddl-constraints.html) | Verified |
| normalizer | Join cardinality and one-to-many multiplication | [pgjoin](https://www.postgresql.org/docs/16/queries-table-expressions.html) | Verified |
| normalizer | Functional dependency chosen as business assumption; 12,000 rows vs one | Kịch bản / mô hình suy luận riêng | Minh họa |
| denormalizer | Join multiplication for multiple matches; transaction visibility in PostgreSQL | [pgjoin](https://www.postgresql.org/docs/16/queries-table-expressions.html); [pgiso](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| denormalizer | Join cost is plan/workload dependent; measure | [sparkperf](https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html) | Verified |
| denormalizer | 50,000 historical lines, 30,000 partial; category at sale/current region | Kịch bản / mô hình suy luận riêng | Minh họa |
| manifest | COPY authorization and file load syntax | [redcopy](https://docs.aws.amazon.com/redshift/latest/dg/r_COPY.html); [redauth](https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-authorization.html) | Verified |
| manifest | Duplicate URL loads twice; explicit transaction block commits together (no TRUNCATE/VACUUM); coordinator is assumed, not implemented | [reds3](https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-data-source-s3.html); [redtxn](https://docs.aws.amazon.com/redshift/latest/dg/c_Concurrent_writes.html) | Verified |
| dataset-materializer | Ordinary view is not physically materialized | [pgview](https://www.postgresql.org/docs/16/sql-createview.html) | Verified |
| horizontal-partitioner | File candidate size differs from actual bytes; storage partition differs from execution task | [icepart](https://iceberg.apache.org/docs/1.9.0/partitioning/); [sparkperf](https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html) | Suy luận, đã nói rõ trong bài |
| vertical-partitioner | Separate-table publication uses immutable revision pair, not an assumed multi-table transaction | [pgiso](https://www.postgresql.org/docs/16/transaction-iso.html) | Suy luận, đã nói rõ trong bài |
| vertical-partitioner | 95% read core; raw-byte model excludes compression and overhead | Kịch bản / mô hình suy luận riêng | Minh họa |
| bucket | Hot key maps to one group within a spec; no range-order guarantee from a hash | [icespec](https://iceberg.apache.org/spec/) | Suy luận, đã nói rõ trong bài |
| sorter | Sort order write hint and file rewrite scope; default rewrite strategy binpack | [iceevo](https://iceberg.apache.org/docs/1.9.0/evolution/); [iceproc](https://iceberg.apache.org/docs/1.9.0/spark-procedures/) | Verified |
| sorter | 24 files with broad ranges versus 1 candidate in ideal narrow layout | Kịch bản / mô hình suy luận riêng | Minh họa |
| metadata-enhancer | Unknown bounds retained, range overlap does not prove matching row | [icespec](https://iceberg.apache.org/spec/) | Suy luận, đã nói rõ trong bài |
| dataset-materializer | Concurrent refresh needs qualifying unique index, one refresh per MV at a time | [pgrefresh](https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html) | Verified |
| dataset-materializer | Stale at 08:16 given 08:00 cutoff and 15 minute threshold | Kịch bản / mô hình suy luận riêng | Minh họa |
| manifest | Ledger and output transaction with separately enforced per-batch coordination; not a complete Redshift implementation | [redtxn](https://docs.aws.amazon.com/redshift/latest/dg/c_Concurrent_writes.html) | Suy luận, đã nói rõ trong bài |
| manifest | Redshift manifest path list is not a checksum or permission grant | [redauth](https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-authorization.html); [reds3](https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-data-source-s3.html) | Suy luận, đã nói rõ trong bài |
| normalizer | Functional dependency of current store name vs price-at-sale is a business contract, not an engine guarantee | Kịch bản / mô hình suy luận riêng | Minh họa |
| denormalizer | Star schema need not eliminate fact-dimension joins; flattening can be partial; chapter scope checked against PDF | [pgjoin](https://www.postgresql.org/docs/16/queries-table-expressions.html) | Suy luận, đã nói rõ trong bài |
| denormalizer | 50,000 affected lines; partial 30,000 expose inconsistent region if published prematurely | Kịch bản / mô hình suy luận riêng | Minh họa |
| all | Spark Iceberg SQL procedures / Redshift COPY / PostgreSQL partitioning and materialized-view SQL execution on real engines | [iceproc](https://iceberg.apache.org/docs/1.9.0/spark-procedures/); [icedddl](https://iceberg.apache.org/docs/1.9.0/spark-ddl/); [redcopy](https://docs.aws.amazon.com/redshift/latest/dg/r_COPY.html); [pgpart](https://www.postgresql.org/docs/16/ddl-partitioning.html); [pgrefresh](https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html) | Chưa kiểm chứng |
| all | Real latency, actual bytes, concurrency and retry under production load | Kịch bản / mô hình suy luận riêng | Chưa kiểm chứng |
| all | Actual Chalkline import, schema validator and renderer behavior | Kịch bản / mô hình suy luận riêng | Chưa kiểm chứng |

### Danh mục nguồn đã mở

- **PostgreSQL 16 — Table Partitioning** — https://www.postgresql.org/docs/16/ddl-partitioning.html — Range boundaries, partition pruning, planning and partition count.
- **PostgreSQL 16 — Constraints** — https://www.postgresql.org/docs/16/ddl-constraints.html — Primary key, uniqueness and foreign key enforcement.
- **PostgreSQL 16 — Materialized Views** — https://www.postgresql.org/docs/16/rules-materializedviews.html — Materialized results are persisted and can become stale.
- **PostgreSQL 16 — REFRESH MATERIALIZED VIEW** — https://www.postgresql.org/docs/16/sql-refreshmaterializedview.html — Full replacement, concurrent refresh prerequisites and single refresh per view.
- **Iceberg 1.9.0 — Partitioning** — https://iceberg.apache.org/docs/1.9.0/partitioning/ — Hidden partitioning, filtering on source columns.
- **Iceberg 1.9.0 — Evolution** — https://iceberg.apache.org/docs/1.9.0/evolution/ — Old layouts remain after partition and sort order changes.
- **Iceberg 1.9.0 — Procedures** — https://iceberg.apache.org/docs/1.9.0/spark-procedures/ — rewrite_data_files sort strategy and rewrite scope.
- **Apache Iceberg — Table Specification** — https://iceberg.apache.org/spec/ — V2 bucket hash, manifest entries, field-level metrics and conservative bounds; scope restricted to V2 semantics.
- **Iceberg 1.9.0 — Configuration** — https://iceberg.apache.org/docs/1.9.0/configuration/ — Write metrics mode and defaults.
- **Iceberg 1.9.0 — Spark DDL** — https://iceberg.apache.org/docs/1.9.0/spark-ddl/ — Partition transforms and sort order DDL.
- **Apache Parquet — File Format** — https://parquet.apache.org/docs/file-format/ — Column chunks and file footer metadata.
- **Spark 3.5.6 — Parquet Files** — https://spark.apache.org/docs/3.5.6/sql-data-sources-parquet.html — Partition discovery and Parquet filter pushdown settings.
- **Spark 3.5.6 — Performance Tuning** — https://spark.apache.org/docs/3.5.6/sql-performance-tuning.html — Join strategies and empirical tuning.
- **Amazon Redshift — Using a manifest to specify data files** — https://docs.aws.amazon.com/redshift/latest/dg/loading-data-files-using-manifest.html — Explicit file list and mandatory flag default false.
- **PostgreSQL 16 — Transaction Isolation** — https://www.postgresql.org/docs/16/transaction-iso.html — Read Committed statement snapshot; Repeatable Read transaction snapshot.
- **PostgreSQL 16 — Table Expressions** — https://www.postgresql.org/docs/16/queries-table-expressions.html — Join semantics and row multiplicity.
- **PostgreSQL 16 — SELECT** — https://www.postgresql.org/docs/16/sql-select.html — ORDER BY required for guaranteed output ordering.
- **Amazon Redshift — COPY** — https://docs.aws.amazon.com/redshift/latest/dg/r_COPY.html — COPY command syntax and append behavior.
- **Amazon Redshift — Authorization parameters** — https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-authorization.html — Configured default IAM role for COPY.
- **Amazon Redshift — COPY from Amazon S3** — https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-data-source-s3.html — Repeated manifest entries load repeatedly; required-file semantics.
- **Amazon Redshift — Managing concurrent write operations** — https://docs.aws.amazon.com/redshift/latest/dg/c_Concurrent_writes.html — Transaction block semantics, autocommit, TRUNCATE/VACUUM exceptions.
- **PostgreSQL 16 — CREATE VIEW** — https://www.postgresql.org/docs/16/sql-createview.html — Ordinary view does not persist computed result.

Số URL duy nhất trong `sources`: 22. Tài liệu Iceberg specification không cố định phiên bản thư viện; bài chỉ dùng semantics format v2 đã đối chiếu, còn DDL và cấu hình được khóa theo 1.9.0.

## Competency objectives và distractor

| ID | Level | Skill | Objective | Distractor gần đúng cần kiểm tra |
|---|---|---|---|---|
| `sys-st-hp-layout` | J | cost | Chọn partition key từ predicate và cardinality. | Chia theo tháng giảm số nhóm nhưng không loại ngày ở cấp partition. |
| `sys-st-hp-boundary` | M | reliability | Áp dụng khoảng nửa mở và đúng ngày nghiệp vụ. | Giữ event time nhưng kết thúc tại 23:59:59 mất phần giây lẻ. |
| `sys-st-hp-evolution` | S | tradeoff | Phân biệt evolution metadata và rewrite file. | Rewrite toàn lịch sử tạo layout đồng nhất nhưng vượt ngân sách. |
| `sys-st-vp-split` | J | cost | Nhận ra tách vật lý phù hợp workload đọc lệch. | Tách theo device_id sai grain; cùng một thiết bị có nhiều mẫu. |
| `sys-st-vp-publish` | M | reliability | Thiết kế công bố cặp revision đồng bộ. | Chờ cả hai writer báo thành công rồi đọc latest độc lập vẫn có race ở revision tiếp theo. |
| `sys-st-vp-columnar` | S | tradeoff | So sánh tách bảng với column projection theo workload. | Tách hai bảng có cặp revision là thiết kế hợp lý nếu vòng đời khác nhau, nhưng vượt ngân sách công bố hiện tại. |
| `sys-st-bk-equality` | J | cost | Phân biệt hash grouping với partition theo từng key. | Sort theo khách hàng trong layout ngày không cho suy ra một nhóm từ equality không kèm ngày. |
| `sys-st-bk-old-spec` | M | reliability | Đọc đúng dữ liệu tồn tại dưới nhiều partition spec. | Rewrite toàn bộ đúng layout nhưng trái giới hạn thời gian. |
| `sys-st-bk-skew` | S | tradeoff | Nhận ra hash không chia nhỏ hot key. | Tăng N không tách một hot key và không khai thác predicate ngày. |
| `sys-st-so-range` | J | cost | Chọn cách tổ chức file có khoảng thời gian hẹp. | Sort trong từng file giữ nguyên min/max file. |
| `sys-st-so-metadata` | M | diagnosis | Phân biệt sort order metadata với layout thực tế. | Bin-pack hợp lệ để sửa file size nhưng không chứng minh clustering thời gian. |
| `sys-st-so-leading` | S | tradeoff | Chọn sort key dựa trên predicate, không dựa số cột. | Hai bản vật lý đáp ứng cả workload nhưng vượt ngân sách. |
| `sys-st-me-candidates` | J | diagnosis | Loại tối đa file không thể khớp bằng bounds bảo thủ. | Đọc tất cả an toàn nhưng trái mục tiêu loại tối đa file chắc chắn không khớp. |
| `sys-st-me-stale` | M | reliability | Ngăn false exclusion bằng version-bound metrics. | Ghi file mới bất biến nhưng dùng bounds revision trước vẫn sai ranh giới. |
| `sys-st-me-budget` | S | cost | Cân bằng metrics mode, layout và hiệu quả pruning. | Full metrics trên miền rộng không tự làm tăng pruning. |
| `sys-st-dm-work` | J | cost | Chọn lưu kết quả có refresh thay cho phép tính lặp. | View thường có cùng API nhưng không persist kết quả. |
| `sys-st-dm-concurrent` | M | operations | Xác định điều kiện dùng concurrent refresh. | Index theo grain hợp lệ nhưng refresh mặc định có thể chặn SELECT. |
| `sys-st-dm-stale` | S | reliability | Thiết kế freshness contract theo mốc nguồn đã công bố. | Mốc lịch chạy không phải mốc nguồn. |
| `sys-st-mf-replay` | J | reliability | Cố định input membership cho retry. | Manifest r7 cộng correction r8 không giữ đúng tập đã duyệt. |
| `sys-st-mf-required` | M | operations | Phân biệt mandatory flag, completeness và duplicate paths. | Mandatory true với file hiện có nhưng false cho file thiếu vi phạm completeness. |
| `sys-st-mf-commit` | S | reliability | Tách identity đầu vào và idempotent write. | Ledger transaction riêng để lại khoảng trống mất phản hồi. |
| `sys-st-no-entity` | J | modeling | Đặt thuộc tính ở thực thể xác định nó. | Tách stores và products nhưng tra giá hiện tại làm sai lịch sử. |
| `sys-st-no-keys` | M | reliability | Bảo vệ cardinality và tham chiếu khi chuẩn hóa. | Khóa ghép store_id và store_name vẫn cho phép nhiều match. |
| `sys-st-no-history` | S | modeling | Phân biệt current entity với lịch sử thuộc tính. | Lưu lịch sử nhưng không join theo thời điểm gây ambiguity. |
| `sys-st-de-grain` | J | modeling | Sao chép thuộc tính có chủ đích mà giữ grain. | Cùng grain nhưng dùng cả hai thuộc tính latest hoặc cả hai at-sale sai đúng một contract. |
| `sys-st-de-partial` | M | reliability | Công bố đủ phạm vi correction trước khi thay revision. | Dừng dashboard giữ consistency nhưng vi phạm yêu cầu tiếp tục phục vụ. |
| `sys-st-de-alternative` | S | tradeoff | Chọn materialization ở grain nhỏ hơn khi không cần chi tiết. | Aggregate đúng hình thức nhưng dùng category hiện tại sai semantics. |
| `sys-st-mixed` | M | diagnosis | Phân biệt cơ chế chọn file, identity đầu vào và freshness. | Bỏ F3 vì thiếu metrics hoặc đưa correction r8 vào r7. |
| `sys-st-case` | S | tradeoff | Thiết kế layout, reproducibility và mô hình đọc dưới ràng buộc chi phí và tính nhất quán. | Năm bước có distractor gần đúng: rewrite lịch sử, đọc tất cả dù được prune, ledger tách transaction, giá catalog hiện tại, refresh mặc định. |

### Case — tiêu chí chấm

| Criterion | Điểm | Năng lực |
|---|---:|---|
| Chọn layout | 20 | Chọn partition key theo query và tiến hóa layout không rewrite ngay. |
| Chọn ứng viên | 20 | Lập tập ứng viên bảo thủ khi thiếu thống kê. |
| Giữ input và commit | 20 | Tách reproducible inputs khỏi tác động ghi idempotent. |
| Chọn mô hình đọc | 20 | Chọn grain aggregate và giữ nghĩa giá giao dịch. |
| Đảm bảo khả dụng và độ mới | 20 | Duy trì concurrent read và mốc freshness thực. |

## Validation đã thực hiện

Đếm từ theo `str.split()` (tiếng Việt là đơn vị tách bởi khoảng trắng, không phải số từ ngôn ngữ học). Bao gồm heading, bảng, code trong reading.

| Node | VI | EN |
|---|---:|---:|
| pattern:storage | 419 | 357 |
| pattern:storage/horizontal-partitioner | 692 | 595 |
| pattern:storage/vertical-partitioner | 690 | 628 |
| pattern:storage/bucket | 671 | 581 |
| pattern:storage/sorter | 675 | 585 |
| pattern:storage/metadata-enhancer | 632 | 566 |
| pattern:storage/dataset-materializer | 677 | 584 |
| pattern:storage/manifest | 740 | 606 |
| pattern:storage/normalizer | 666 | 585 |
| pattern:storage/denormalizer | 718 | 590 |

| ID | Prompt | Explain | Độ dài options (từ) |
|---|---:|---:|---|
| `sys-st-hp-layout` | 72 | 77 | 17/15/14/14 |
| `sys-st-hp-boundary` | 74 | 73 | 19/15/19/16 |
| `sys-st-hp-evolution` | 74 | 77 | 23/18/20/19 |
| `sys-st-vp-split` | 70 | 79 | 17/18/19/19 |
| `sys-st-vp-publish` | 71 | 75 | 21/19/16/21 |
| `sys-st-vp-columnar` | 71 | 80 | 18/20/18/20 |
| `sys-st-bk-equality` | 74 | 74 | 12/12/15/18 |
| `sys-st-bk-old-spec` | 72 | 76 | 16/18/18/17 |
| `sys-st-bk-skew` | 74 | 75 | 20/19/20/20 |
| `sys-st-so-range` | 71 | 73 | 18/17/15/19 |
| `sys-st-so-metadata` | 74 | 79 | 19/18/18/19 |
| `sys-st-so-leading` | 71 | 79 | 20/15/16/15 |
| `sys-st-me-candidates` | 80 | 76 | 17/18/15/18 |
| `sys-st-me-stale` | 71 | 74 | 19/21/19/21 |
| `sys-st-me-budget` | 76 | 82 | 18/18/20/20 |
| `sys-st-dm-work` | 76 | 75 | 17/17/16/18 |
| `sys-st-dm-concurrent` | 74 | 74 | 19/18/13/19 |
| `sys-st-dm-stale` | 70 | 73 | 18/18/18/20 |
| `sys-st-mf-replay` | 75 | 77 | 19/18/17/18 |
| `sys-st-mf-required` | 73 | 77 | 19/17/19/19 |
| `sys-st-mf-commit` | 75 | 78 | 19/18/18/19 |
| `sys-st-no-entity` | 73 | 76 | 19/19/17/15 |
| `sys-st-no-keys` | 70 | 75 | 14/20/18/18 |
| `sys-st-no-history` | 78 | 79 | 20/22/21/21 |
| `sys-st-de-grain` | 75 | 80 | 17/16/16/15 |
| `sys-st-de-partial` | 74 | 77 | 17/18/19/19 |
| `sys-st-de-alternative` | 76 | 84 | 19/19/20/19 |
| `sys-st-mixed` | 75 | 76 | 14/14/17/10/14 |
| `sys-st-case` | 83 | 83 | Theo từng step |

| Case criterion | Prompt | Option lengths |
|---|---:|---|
| Chọn layout | 74 | 20/22/18/19 |
| Chọn ứng viên | 70 | 18/19/19/17 |
| Giữ input và commit | 72 | 18/19/18/18 |
| Chọn mô hình đọc | 73 | 20/20/19/19 |
| Đảm bảo khả dụng và độ mới | 70 | 20/16/20/17 |

- Python `compile()` và `exec()` với module `system_content` giả lập: đã thực hiện, 10 nodes / 29 questions; không lỗi.
- Kiểm tra chính xác các khóa node và step, subgroup membership, unique ID, node reference, số hints, đáp án list zero-based, why không có tiền tố Đúng:/Sai:, độ dài, câu kết thúc dấu hỏi: đã thực hiện. Case không có options/correct ở ngoài, năm bước 4 options, tổng 100.
- Kiểm tra 18 marker `::fig` khớp 9 ID, không trùng; kiểm tra các bản EN không có ký tự dấu tiếng Việt bằng regex: không phát hiện. Bản VI giữ thuật ngữ kỹ thuật tiếng Anh và identifier theo yêu cầu; đã đọc lại văn xuôi, không dùng bộ phân loại ngôn ngữ độc lập nên không chứng minh tuyệt đối không có câu EN ngoài code.
- 27/27 câu single và 5/5 bước case: đáp án đúng không phải phương án dài nhất duy nhất theo số đơn vị tách khoảng trắng. Vị trí correct single A/B/C/D = 7/7/7/6, xáo bằng seed cố định. Kiểm tra không thay cho đánh giá chất lượng distractor.
- Phép kiểm tra logic độc lập bằng Python: tổng dung lượng, trung bình bucket, kích thước khóa bổ sung, thời gian compute mô hình, tập ứng viên bounds, số file/byte manifest, số dòng correction còn thiếu. SQLite: tạo primary key/foreign key, join đổi tên giữ nguyên tổng giá, xác minh không chèn được khóa trùng. SQLite chỉ kiểm chứng ví dụ quan hệ, không xác nhận MV, Iceberg, Redshift, PostgreSQL locks hay engine plan.
- Chưa có môi trường PostgreSQL/Spark/Redshift hoặc repo để chạy SQL đặc thù, import build thực tế hay component rendering. Không báo engine test hoặc review độc lập đã thực hiện.

## Rubric 1–5

Điểm tự đánh giá bảo thủ, mỗi nhóm lấy trung bình các tiêu chí bên trong; không nâng điểm chỉ vì có kiểm tra cơ học.

| Nhóm | Tiêu chí | Điểm | Bằng chứng / hạn chế |
|---|---|---:|---|
| Academic (35%) | Độ chính xác khái niệm | 4 | Phân biệt partition/bucket/sort/metrics, MV/manifest, grain. Chưa có reviewer hoặc engine test; chưa đủ căn cứ 5. |
| Academic (35%) | Độ sâu | 4 | Có ranh giới, version, cardinality và thời gian; chưa có execution plan đo thật. |
| Academic (35%) | Lập luận cơ chế | 4 | Timeline và candidate-file reasoning xuyên suốt. |
| Academic (35%) | Tính chặt chẽ kỹ thuật | 4 | Đã kiểm tra cấu hình cụ thể và giả định; coordinator Redshift chưa có implementation. |
| Academic (35%) | Tính thực tế production | 4 | SLA, chi phí, lỗi refresh, replay; số liệu là giả định. |
| Academic (35%) | Trade-off | 4 | Mỗi bài có thay thế và giới hạn; chưa benchmark. |
| Academic (35%) | Khả năng chuyển giao | 4 | Các engine minh họa PostgreSQL, Iceberg, Parquet, Redshift; phạm vi không bao quát tất cả. |
| Academic (35%) | Bằng chứng | 4 | Nguồn chính thức đã mở, accuracy matrix; thiếu runtime validation. |
| Editorial (30%) | Mạch văn | 4 | 9 kịch bản, các heading và timeline; một số đoạn còn dày thuật ngữ. |
| Editorial (30%) | Song ngữ | 4 | 20 bản đọc độc lập, kiểm tra dấu VI trong EN; chưa có biên tập viên song ngữ. |
| Editorial (30%) | Cấu trúc | 4 | 4 subgroup, schema mới, marker khớp; chưa build repo. |
| Editorial (30%) | Độ rõ | 4 | Nêu rõ số liệu giả định; một vài bảng cần owner xác nhận thuật ngữ. |
| Assessment (25%) | Competency coverage | 4 | 27 single theo J/M/S, multi, case 100 điểm. |
| Assessment (25%) | Distractor | 3 | Có phương án gần đúng, nhưng một số Junior và step về stale/manifest vẫn dễ loại; chưa pilot ứng viên. |
| Assessment (25%) | Hints và explain | 4 | Đúng số hint, explain 60–100 đơn vị; chưa kiểm tra tác dụng gợi ý với người học. |
| Assessment (25%) | Rubric và độ phân biệt | 4 | 5 bước, 100 điểm, 4 option/bước; chưa có dữ liệu psychometric. |
| Learning (10%) | Scaffolding | 4 | Mỗi pattern J→M→S; có 9 spoken Senior. |
| Learning (10%) | Transfer và hình | 4 | 9 spec hình tái dùng số liệu, 1 case liên pattern; chưa dựng UI. |

| Nhóm | Trung bình | Trọng số | Điểm đóng góp |
|---|---:|---:|---:|
| Academic (35%) | 4.000 | 35% | 1.4000 |
| Editorial (30%) | 4.000 | 30% | 1.2000 |
| Assessment (25%) | 3.750 | 25% | 0.9375 |
| Learning (10%) | 4.000 | 10% | 0.4000 |
| **Tổng** | | 100% | **3.9375/5 (làm tròn 3.94)** |

Ngưỡng owner: 4.2, độ chính xác khái niệm 5, không tiêu chí dưới 3. Điểm thấp nhất 3 (distractor). **Chưa đạt** vì tổng điểm dưới 4.2 và độ chính xác khái niệm tự chấm 4/5. Không có review độc lập; không duyệt publish.

## Câu hỏi mở cho owner

1. Xác minh `system_content_storage.py` trong build thực tế, đặc biệt hai node trùng slug `vertical-partitioner` giữa family security/storage: node ID đã namespaced, tags theo yêu cầu vẫn có slug trùng. Renderer và filter phải phân biệt family khi cần.
2. Dataset Materializer dùng materialized view vật lý PostgreSQL trong bài; sách cũng nhắc đến cách biểu diễn query/view. Owner có muốn mở rộng biến thể view logic không? Không đánh đồng view thường với persisted results.
3. Thử Iceberg 1.9.0 / Spark 3.5.6 trên catalog tương thích: `days` / `bucket`, evolution cũ-mới, rewrite sort và metrics (bao gồm missing bounds). Đo candidate files, read bytes, shuffle và overhead, không dùng 24→1 hay 600/64 như benchmark.
4. Thử PostgreSQL 16 range boundary, `REFRESH MATERIALIZED VIEW CONCURRENTLY` khi có/không có qualifying index, và kiểm tra lock cùng freshness metadata. Xác định cơ chế publish cutoff cùng revision trong kiến trúc Chalkline, không chỉ timestamp finish.
5. Redshift: kiểm thử COPY manifest với URL lặp/missing mandatory, transaction rollback, lost acknowledgement và hai attempt đồng thời. Chọn coordinator và isolation/locking thật sự phù hợp, không dựa vào unique constraint giả định của Redshift. Ledger protocol trong câu hỏi là một thiết kế với giả định nêu rõ, không phải đoạn code đã triển khai.
6. Review độc lập các distractor gần đúng, đặc biệt câu me-candidates (đọc hết an toàn nhưng không đạt mục tiêu I/O), dm-stale và mf-required. Thử với ứng viên để xác định mức độ phân biệt thay vì chỉ kiểm tra độ dài.
7. Dựng 9 component từ `storage-figures.md` và xác minh bảng timeline VI, code fence và figure marker trên renderer. Tài liệu mẫu FMC chưa được cung cấp trực tiếp trong repo; báo cáo này bám rubric Spec 067, không tuyên bố trùng layout file mẫu.

---

# Storage — Figure specifications

Spec 067. All examples are illustrative and reuse the reading data. No component is implemented here. Each diagram is referenced once per language. English labels are specified below; explanatory sentences are for the developer.

## horizontal-partitioner

**storage-horizontal-pruning** — Before/after. `All Days` (30 × 40 GB), `Date Predicate` (2026-11-15), `Selected Day` (40 GB), `Excluded Days` (29). Make clear that this is candidate-file volume, not measured network I/O.

## vertical-partitioner

**storage-vertical-columns** — Before/after. `Wide Record` (100 B core, 900 B diagnostics), `Core Table` (10M × 100 B), `Detail Table` (10M × 908 B), `Join Key` (`sample_id`), `Revision Pair` (4/4 vs 5/4).

## bucket

**storage-bucket-routing** — Flow. `Customer Key`, `Hash Transform`, `32 Buckets`, `64 Buckets`, `Old Spec`, `New Spec`. Show both specs planned, no direct hash values invented. Ideal average 9.375 GB is labelled `Balanced Estimate`.

## sorter

**storage-sort-ranges** — Before/after. `Mixed Files` (24, broad 00:00–24:00), `Hour Filter` (10:00–11:00), `Sorted Files` (24 ideal hour groups), `Candidate Files` (24 vs 1). Label `Ideal Layout`; show metadata-only change leaves old ranges.

## metadata-enhancer

**storage-metadata-bounds** — State table. `File`, `Lower Bound`, `Upper Bound`, `Candidate`. F1 100/2000 excluded; F2 5000/9000 retained; F3 unknown/unknown retained. `Filter` = 6000. Show `Row Filter` after retained files.

## dataset-materializer

**storage-materialized-refresh** — Timeline/flow. `Source Sales`, `Refresh` (every 10 min, 40 s), `Materialized Result`, `60 Reads/hour`, `Source Cutoff`. 08:00 result, 08:10 failed, 08:16 stale, 08:20 successful refresh. No claim of incremental refresh.

## manifest

**storage-manifest-replay** — Timeline/flow. `Revision 7` (120 files), `Revision 8` (2 correction files), `Prefix Listing` (122), `Frozen Manifest` (120), `Retry`. Show the manifest defines input membership only.

## normalizer

**storage-normalized-entities** — Before/after. `Repeated Store` (12,000 lines), `Store Entity` (store_id 17, one row), `Order Lines`, `Foreign Key`, `Transaction Price`. Rename changes store entity only; price stays with line.

## denormalizer

**storage-denormalized-revisions** — State/timeline. `Source Tables`, `Serving Lines`, `Store 17` (50,000), `Region Change` North→Central, `Partial Update` (30,000), `Published Revision` (50,000). `Category At Sale` remains unchanged.

