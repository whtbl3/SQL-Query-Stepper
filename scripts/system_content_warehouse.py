"""Copied from specs/067-system-interview/incoming/warehouse/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): cloud warehouses (Snowflake, BigQuery), a roadmap of topics.

Written 2026-12-05 by Claude Opus 5.5. Links point to docs.snowflake.com and
cloud.google.com/bigquery; each was opened on 2026-12-05 and passed the checker. Numbers in the
summaries were checked against the linked pages that day and can change.
"""

from system_content import bilingual, vi

G = "tool:warehouse"

SF = "https://docs.snowflake.com/en/user-guide"
BQ = "https://cloud.google.com/bigquery/docs"


def sf(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": f"{title} (Snowflake)", "url": f"{SF}/{path}", "type": kind}


def bq(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": f"{title} (BigQuery)", "url": f"{BQ}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Warehouse: Snowflake và BigQuery"),
        "summary": bilingual(
            "Kho phân tích trên cloud: lưu dữ liệu dạng cột, tách nơi lưu khỏi máy tính toán, tính tiền theo lượng compute hoặc dữ liệu quét.",
            "Cloud analytics warehouses: columnar storage, storage separated from compute, billed by compute used or data scanned.",
        ),
        "reading": bilingual(
            """
Warehouse là nơi các bảng star schema và báo cáo chạy. Snowflake và BigQuery đều tách storage khỏi compute: dữ liệu nằm một chỗ, còn compute được bật, tắt hay mở rộng riêng. Cái khó khi dùng thường không nằm ở SQL, mà ở việc thiết kế bảng cho query quét ít dữ liệu và giữ hóa đơn trong tầm kiểm soát. Trên Chalkline, phần này gần với mảng Modeling, Serving và Platform & Cost.
""",
            """
The warehouse is where star schemas and reports run. Snowflake and BigQuery both separate storage from compute: data lives in one place while compute starts, stops and scales on its own. The hard part is rarely SQL; it is designing tables so queries scan little and keeping the bill under control. On Chalkline this sits close to the Modeling, Serving and Platform & Cost areas.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Architecture: storage and compute",
                "summary": bilingual(
                    "Snowflake có ba lớp: storage, virtual warehouse (compute), và cloud services. BigQuery chạy query trên slot do Google cấp phát. Ở cả hai, nhiều nhóm compute đọc cùng một bản dữ liệu mà không tranh nhau.",
                    "Snowflake has three layers: storage, virtual warehouses (compute) and cloud services. BigQuery runs queries on slots Google allocates. In both, many compute groups read the same data without contention.",
                ),
                "links": [
                    sf("Key concepts and architecture", "intro-key-concepts"),
                    bq("BigQuery overview", "introduction"),
                ],
            },
            {
                "level": "Basic",
                "name": "Virtual warehouses and slots",
                "summary": bilingual(
                    "Snowflake: chọn cỡ warehouse (XS, S, M…), tự tạm dừng khi rảnh. Tiền tính theo giây, mỗi lần bật tính tối thiểu 60 giây. BigQuery: slot là đơn vị CPU, query dùng nhiều slot cùng lúc.",
                    "Snowflake: pick a warehouse size (XS, S, M…) that auto-suspends when idle, billed per second with a 60-second minimum per start. BigQuery: a slot is a unit of CPU and a query uses many at once.",
                ),
                "links": [
                    sf("Overview of warehouses", "warehouses-overview"),
                    bq("Understand slots", "slots"),
                ],
            },
            {
                "level": "Basic",
                "name": "Columnar storage",
                "summary": bilingual(
                    "Dữ liệu được lưu theo cột và nén, nên query chỉ đọc những cột nó cần. `SELECT *` trên bảng rộng là cách nhanh nhất để tốn tiền và chạy chậm.",
                    "Data is stored by column and compressed, so a query reads only the columns it needs. `SELECT *` on a wide table is the quickest way to pay more and wait longer.",
                ),
                "links": [
                    bq("Overview of BigQuery storage", "storage_overview"),
                    sf("Micro-partitions and data clustering", "tables-clustering-micropartitions"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Partitioning and pruning",
                "summary": bilingual(
                    "Snowflake tự chia bảng thành micro-partition (50–500 MB trước nén) và ghi lại min/max mỗi cột, để bỏ qua phần không khớp điều kiện lọc. BigQuery thì cho bạn chọn partition theo ngày hoặc theo số nguyên.",
                    "Snowflake splits tables into micro-partitions (50–500 MB uncompressed) and keeps per-column min/max to skip what a filter excludes. BigQuery lets you partition by date or integer range.",
                ),
                "links": [
                    bq("Introduction to partitioned tables", "partitioned-tables"),
                    sf("Micro-partitions and data clustering", "tables-clustering-micropartitions#what-is-data-clustering"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Clustering",
                "summary": bilingual(
                    "Clustering xếp các dòng có giá trị gần nhau vào cùng khối, để lọc theo cột đó quét ít hơn. Snowflake dùng clustering key cho bảng rất lớn, BigQuery có clustered tables. Duy trì clustering cũng tốn compute.",
                    "Clustering stores rows with similar values together so filters on those columns scan less: clustering keys for very large Snowflake tables, clustered tables in BigQuery. Keeping it clustered costs compute.",
                ),
                "links": [
                    sf("Clustering keys and clustered tables", "tables-clustering-keys"),
                    bq("Introduction to clustered tables", "clustered-tables"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Pricing models",
                "summary": bilingual(
                    "BigQuery on-demand tính theo TiB dữ liệu query quét, 1 TiB đầu mỗi tháng miễn phí. Capacity pricing thì tính theo slot-hour. Snowflake tính credit theo thời gian warehouse chạy, cộng tiền lưu trữ.",
                    "BigQuery on-demand bills per TiB scanned, with the first 1 TiB a month free; capacity pricing bills per slot-hour. Snowflake bills credits for warehouse run time plus storage.",
                ),
                "links": [
                    {"title": "BigQuery pricing", "url": "https://cloud.google.com/bigquery/pricing", "type": "docs"},
                    sf("Understanding overall cost", "cost-understanding-overall"),
                    sf("Understanding compute cost", "cost-understanding-compute"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Result cache",
                "summary": bilingual(
                    "Chạy lại đúng câu query khi dữ liệu chưa đổi thì nhận kết quả từ cache, không tốn compute. Cả Snowflake và BigQuery giữ cache khoảng 24 giờ. Dashboard mở nhiều lần nhờ vậy rẻ hơn.",
                    "Rerunning the same query on unchanged data returns cached results without compute; both Snowflake and BigQuery keep them about 24 hours. Dashboards opened many times get cheaper.",
                ),
                "links": [
                    sf("Using persisted query results", "querying-persisted-results"),
                    bq("Using cached query results", "cached-results"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Materialized views and dynamic tables",
                "summary": bilingual(
                    "Materialized view lưu sẵn kết quả của một query và tự cập nhật khi bảng gốc đổi, đổi lại là tốn tiền lưu trữ và tiền cập nhật. Snowflake còn có dynamic table: khai báo câu SELECT cùng độ trễ cho phép, hệ thống tự làm mới.",
                    "A materialized view stores a query's result and refreshes it as the base table changes, at a storage and refresh cost. Snowflake also has dynamic tables: declare a SELECT and a target lag and it keeps it fresh.",
                ),
                "links": [
                    sf("Working with materialized views", "views-materialized"),
                    bq("Introduction to materialized views", "materialized-views-intro"),
                    sf("Dynamic tables", "dynamic-tables-about"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Time travel",
                "summary": bilingual(
                    "Đọc hoặc khôi phục bảng ở thời điểm trước đó. Snowflake mặc định giữ 1 ngày, bản Enterprise giữ tối đa 90 ngày. BigQuery mặc định giữ 7 ngày. Dữ liệu giữ lại để time travel cũng tính tiền lưu trữ.",
                    "Query or restore a table as of an earlier time: Snowflake keeps 1 day by default (up to 90 on Enterprise), BigQuery 7 days by default. Retained data adds storage cost.",
                ),
                "links": [
                    sf("Understanding and using Time Travel", "data-time-travel"),
                    bq("Data retention with time travel and fail-safe", "time-travel"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Reading query plans",
                "summary": bilingual(
                    "Query profile của Snowflake và execution graph của BigQuery cho biết bước nào chậm, quét bao nhiêu byte, có spill ra đĩa hay không. Join nổ số dòng và lọc không cắt được partition là hai lỗi hay gặp nhất.",
                    "Snowflake's query profile and BigQuery's execution graph show slow steps, bytes scanned and spills to disk. Exploding joins and filters that do not prune are the usual culprits.",
                ),
                "links": [
                    bq("Query plan and timeline", "query-plan-explanation"),
                    sf("Monitor query activity with Query History", "ui-snowsight-activity"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Concurrency and workload isolation",
                "summary": bilingual(
                    "Tách ELT, dashboard và analyst ra các warehouse hoặc reservation riêng, để một job nặng không làm chậm người khác. Snowflake có multi-cluster warehouse tự thêm cluster khi nhiều người query cùng lúc.",
                    "Give ELT, dashboards and analysts separate warehouses or reservations so one heavy job does not slow everyone. Snowflake multi-cluster warehouses add clusters under concurrency.",
                ),
                "links": [
                    sf("Multi-cluster warehouses", "warehouses-multicluster"),
                    bq("Introduction to workload management", "reservations-intro"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Cost control",
                "summary": bilingual(
                    "Đặt giới hạn trước khi hóa đơn tăng vọt. Snowflake có resource monitor (cảnh báo hoặc dừng khi hết số credit cho phép). BigQuery cho giới hạn số byte tối đa mỗi query và hạn mức theo project.",
                    "Set limits before the bill surprises you: Snowflake resource monitors (alert or suspend at a credit quota), BigQuery maximum bytes billed per query and project quotas.",
                ),
                "links": [
                    sf("Working with resource monitors", "resource-monitors"),
                    bq("Estimate and control costs", "best-practices-costs"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Performance best practices",
                "summary": bilingual(
                    "Lọc sớm, chỉ chọn cột cần, tránh join nhiều-nhiều, gộp sẵn bảng hay dùng. Kiểm tra số byte quét trước khi chạy một query lớn.",
                    "Filter early, select only needed columns, avoid many-to-many joins, pre-aggregate hot tables, and check bytes scanned before running a big query.",
                ),
                "links": [
                    bq("Introduction to optimizing query performance", "best-practices-performance-overview"),
                    {"title": "Optimizing performance in Snowflake", "url": "https://docs.snowflake.com/en/guides-overview-performance", "type": "docs"},
                ],
            },
        ],
    },
]

QUESTIONS = []
