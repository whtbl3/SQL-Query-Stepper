"""Copied from specs/067-system-interview/incoming/lakehouse/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): lakehouse table formats (Iceberg, Delta), a roadmap of topics.

Written 2026-12-05 by Claude Opus 5.5. Links use iceberg.apache.org/docs/latest and docs.delta.io,
both read on 2026-12-05 from each site's own navigation. Every link passed the checker.
"""

from system_content import bilingual, vi

G = "tool:lakehouse"

I = "https://iceberg.apache.org/docs/latest"
D = "https://docs.delta.io"


def ice(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": f"{title} (Iceberg)", "url": f"{I}/{path}", "type": kind}


def delta(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": f"{title} (Delta Lake)", "url": f"{D}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Lakehouse: Iceberg và Delta"),
        "summary": bilingual(
            "Table format biến một thư mục file Parquet trên object storage thành một bảng có transaction, snapshot, time travel và schema thay đổi được.",
            "A table format turns a folder of Parquet files on object storage into a table with transactions, snapshots, time travel and evolving schemas.",
        ),
        "reading": bilingual(
            """
Data lake rẻ nhưng chỉ là một đống file: ghi dở thì người đọc thấy dữ liệu nửa vời, sửa một dòng phải viết lại cả file, đổi schema thì dễ vỡ. Apache Iceberg và Delta Lake thêm một lớp metadata lên trên các file đó, để Spark, Flink, Trino đọc ghi như một bảng thật. Trên Chalkline, phần này gần với mảng Lakehouse và các pattern Storage, Idempotency. Mỗi mục có link cho cả hai format khi có.
""",
            """
A data lake is cheap but it is just files: readers see half-written data, changing a row means rewriting a file, and schema changes break things. Apache Iceberg and Delta Lake add a metadata layer over those files so Spark, Flink and Trino can treat them as real tables. On Chalkline this sits close to the Lakehouse area and the Storage and Idempotency patterns. Each topic links both formats where possible.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "What a table format is",
                "summary": bilingual(
                    "Table format là quy ước ghi metadata: file nào thuộc bảng, schema là gì, partition ra sao. Engine đọc metadata đó thay vì liệt kê thư mục, nên nhanh hơn và nhất quán hơn.",
                    "A table format is a convention for metadata: which files belong to the table, its schema and partitioning. Engines read that metadata instead of listing folders, which is faster and consistent.",
                ),
                "links": [
                    ice("Introduction", ""),
                    {"title": "Table spec (Iceberg)", "url": "https://iceberg.apache.org/spec/", "type": "docs"},
                    delta("Welcome to Delta Lake", "", "docs"),
                ],
            },
            {
                "level": "Basic",
                "name": "Getting started",
                "summary": bilingual(
                    "Tạo bảng, ghi và đọc bằng Spark trên máy mình. Đây là cách nhanh nhất để thấy snapshot và lịch sử của bảng.",
                    "Create, write and read a table with Spark locally; the quickest way to see snapshots and table history.",
                ),
                "links": [
                    ice("Spark getting started", "spark-getting-started/", "tutorial"),
                    delta("Quickstart", "quick-start/", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Catalogs",
                "summary": bilingual(
                    "Catalog giữ con trỏ tới file metadata mới nhất của mỗi bảng, và đổi con trỏ đó trong một bước duy nhất (nguyên tử) khi commit. Ví dụ: REST catalog, Hive Metastore, AWS Glue, Unity Catalog.",
                    "A catalog holds the pointer to each table's current metadata and swaps it atomically on commit. Examples: REST catalog, Hive Metastore, AWS Glue, Unity Catalog.",
                ),
                "links": [
                    {"title": "REST catalog spec (Iceberg)", "url": "https://iceberg.apache.org/rest-catalog-spec/", "type": "docs"},
                    delta("Catalog-managed tables", "delta-catalog-managed-tables/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "ACID transactions and concurrency",
                "summary": bilingual(
                    "Mỗi lần ghi tạo snapshot mới và commit nguyên tử: người đọc thấy bản cũ hoặc bản mới, không thấy bản dở. Hai lần ghi cùng lúc dùng optimistic concurrency, nên bên commit sau có thể phải thử lại.",
                    "Each write creates a new snapshot and commits atomically: readers see the old or new version, never a partial one. Concurrent writers use optimistic concurrency, so the later commit may need to retry.",
                ),
                "links": [
                    ice("Reliability", "reliability/"),
                    delta("Concurrency control", "concurrency-control/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Snapshots and time travel",
                "summary": bilingual(
                    "Mỗi snapshot là một phiên bản của bảng. Có thể đọc lại bảng ở một thời điểm hoặc phiên bản cũ để soi lỗi, tái tạo báo cáo hay khôi phục. Bản cũ chỉ còn cho tới khi bị dọn.",
                    "Each snapshot is a table version; query an older time or version to debug, reproduce a report or restore. Old versions last until they are cleaned up.",
                ),
                "links": [
                    ice("Time travel queries (Spark)", "spark-queries/"),
                    delta("Table batch reads and writes", "delta-batch/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Schema evolution",
                "summary": bilingual(
                    "Thêm, đổi tên, xóa hay nới kiểu cột mà không viết lại dữ liệu. Iceberg theo dõi cột bằng ID nên đổi tên không làm hỏng file cũ. Delta cần bật column mapping để đổi tên cột.",
                    "Add, rename, drop or widen columns without rewriting data. Iceberg tracks columns by ID, so renames do not break old files; Delta needs column mapping for renames.",
                ),
                "links": [
                    ice("Evolution", "evolution/"),
                    delta("Column mapping", "delta-column-mapping/"),
                    delta("Type widening", "delta-type-widening/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Partitioning and partition evolution",
                "summary": bilingual(
                    "Iceberg có hidden partitioning: bảng tự tính giá trị partition, ví dụ `days(ts)`, nên người query không cần thêm điều kiện lọc partition. Có thể đổi cách chia partition mà không viết lại dữ liệu cũ.",
                    "Iceberg uses hidden partitioning: it derives partition values such as `days(ts)`, so queries need no extra partition filter, and the scheme can change without rewriting old data.",
                ),
                "links": [
                    ice("Partitioning", "partitioning/"),
                    delta("Liquid clustering", "delta-clustering/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "MERGE, UPDATE and DELETE",
                "summary": bilingual(
                    "Hai cách sửa dữ liệu. Copy-on-write viết lại file chứa dòng bị sửa: đọc nhanh, ghi chậm. Merge-on-read ghi thêm file delete hoặc deletion vector: ghi nhanh, đọc phải gộp. Chọn theo tỷ lệ đọc và ghi.",
                    "Two ways to change data: copy-on-write rewrites affected files (fast reads, slow writes); merge-on-read writes delete files or deletion vectors (fast writes, reads must merge). Choose by read/write mix.",
                ),
                "links": [
                    ice("Spark writes", "spark-writes/"),
                    delta("Deletion vectors", "delta-deletion-vectors/"),
                    delta("Table deletes, updates, and merges", "delta-update/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Compaction and small files",
                "summary": bilingual(
                    "Ghi streaming hay MERGE thường xuyên tạo ra rất nhiều file nhỏ, làm đọc chậm. Chạy định kỳ `rewrite_data_files` (Iceberg) hoặc `OPTIMIZE` (Delta) để gộp chúng lại.",
                    "Streaming writes and frequent MERGEs create many small files and slow reads. Run `rewrite_data_files` (Iceberg) or `OPTIMIZE` (Delta) regularly to combine them.",
                ),
                "links": [
                    ice("Maintenance", "maintenance/"),
                    delta("Optimizations", "optimizations-oss/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Expiring snapshots and vacuum",
                "summary": bilingual(
                    "Snapshot cũ giữ lại file cũ và tốn tiền lưu trữ. `expire_snapshots` (Iceberg) và `VACUUM` (Delta, mặc định giữ 7 ngày) xóa file không còn dùng. Xóa rồi thì không time travel về đó được nữa.",
                    "Old snapshots keep old files and cost storage. `expire_snapshots` (Iceberg) and `VACUUM` (Delta, 7-day default retention) delete unused files, after which you cannot time travel there.",
                ),
                "links": [
                    ice("Spark procedures", "spark-procedures/"),
                    delta("Table utility commands", "delta-utility/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Branching and tagging",
                "summary": bilingual(
                    "Iceberg cho tạo branch và tag trên snapshot, như Git. Có thể ghi thử vào branch, kiểm tra chất lượng, rồi mới đưa lên bảng chính (write-audit-publish).",
                    "Iceberg supports branches and tags on snapshots, like Git: write to a branch, check quality, then publish to main (write-audit-publish).",
                ),
                "links": [
                    ice("Branching and tagging", "branching/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Change data feed and streaming",
                "summary": bilingual(
                    "Đọc bảng như một stream: chỉ lấy dòng mới hoặc dòng đã đổi giữa hai phiên bản, để nạp tiếp xuống bảng sau mà không phải quét lại cả bảng.",
                    "Read a table as a stream: only the rows added or changed between versions, so downstream tables load incrementally instead of rescanning.",
                ),
                "links": [
                    delta("Change data feed", "delta-change-data-feed/"),
                    ice("Spark structured streaming", "spark-structured-streaming/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Interoperability",
                "summary": bilingual(
                    "Delta UniForm ghi thêm metadata kiểu Iceberg, để engine chỉ đọc Iceberg vẫn đọc được bảng Delta. Nên chọn format theo engine và catalog team đang dùng, hơn là theo tính năng.",
                    "Delta UniForm also writes Iceberg metadata so Iceberg-only engines can read Delta tables. Choose a format by the engines and catalog you use more than by features.",
                ),
                "links": [
                    delta("Universal format (UniForm)", "delta-uniform/"),
                    {"title": "Multi-engine support (Iceberg)", "url": "https://iceberg.apache.org/multi-engine-support/", "type": "docs"},
                ],
            },
        ],
    },
]

QUESTIONS = []
