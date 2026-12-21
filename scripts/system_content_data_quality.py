"""System Design content (spec 067): the Data Quality family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:data-quality"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Data Quality"),
        "summary": bilingual(
            "Ngăn dữ liệu không đáp ứng hợp đồng được công bố và phát hiện những sai lệch chưa có quy tắc.",
            "Enforce data contracts and discover quality regressions that existing rules miss.",
        ),
        "reading": bilingual(
            """Ngày 15/11/2026, giả sử một nhà bán lẻ nhận báo cáo doanh thu thấp hơn dự kiến vì thiếu dữ liệu của một khu vực. Job kết thúc thành công, các cột đều đúng kiểu, không có lỗi kết nối. Tuy nhiên, chỉ ba trong bốn nguồn đã được nạp. Cùng lúc đó, một producer đổi đơn vị tiền từ đồng sang nghìn đồng nhưng vẫn dùng kiểu số nguyên. Báo cáo không có lỗi schema mà sai ý nghĩa nghiệp vụ. Hai sự cố cho thấy chất lượng không thể được suy ra chỉ từ trạng thái chạy hay kiểu dữ liệu.

## Kiểm soát chất lượng

Khi kết quả phải được kiểm tra trước khi người đọc nhìn thấy, Audit-Write-Audit-Publish tách bản ứng viên khỏi bản đã công bố. Kiểm tra đầu vào xác nhận đủ phạm vi; kiểm tra đầu ra xác nhận phép biến đổi không làm sai kết quả. Nếu quy tắc là bất biến trên từng dòng hoặc quan hệ giữa các thực thể, Constraints Enforcer đặt kiểm soát tại nơi ghi. Hai cách bổ sung nhau: một constraint giá trị không âm không thể chứng minh tất cả nguồn đã đến.

## Nhất quán schema

Schema Compatibility Enforcer xác định phiên bản nào được phép đưa vào hệ thống theo hợp đồng giữa producer và consumer. Khi cần đổi tên hoặc cấu trúc mà consumer chưa thể chuyển đồng thời, Schema Migrator tổ chức giai đoạn chuyển tiếp, kiểm chứng dữ liệu và quyết định thời điểm bỏ biểu diễn cũ. Kiểm tra tương thích cấu trúc không thay thế kiểm tra đơn vị, grain hoặc ý nghĩa trường.

## Quan sát chất lượng

Offline Observer phù hợp khi cần phân tích phân bố, tỷ lệ thiếu và xu hướng trên dữ liệu đã tạo mà không đặt công việc đó vào đường công bố. Online Observer đo ngay trong luồng tạo dữ liệu khi cần phản ứng sớm. Việc đo không mặc nhiên chặn đầu ra; nếu ngưỡng là điều kiện công bố thì cần thêm cơ chế enforcement. Cả hai phải mô tả rõ phạm vi, mẫu số, phiên bản dữ liệu và thời điểm đo.

Sau khi thiết kế các quy tắc, cần theo dõi cả việc chúng có chạy đúng hạn hay không. Family Observability mở rộng sang tình trạng pipeline, lag, SLA và lineage. Error Management bổ sung đường xử lý những bản ghi bị từ chối, retry và khôi phục có kiểm soát.""",
            """Imagine a retailer closing its accounts on November 15, 2026. A daily revenue report is lower than expected because one of four regional inputs never arrived. The job itself completes, every field has the expected type, and the connection to the warehouse is healthy. Meanwhile, another producer switches a monetary amount from whole currency units to thousands while preserving its integer representation. A structural check alone cannot detect that semantic change. Neither job status nor schema validity is sufficient evidence that a dataset is fit for its intended purpose.

## Quality enforcement

Start with the consequences of publishing incorrect data. If consumers must never read an unapproved revision, Audit-Write-Audit-Publish separates candidate writes from publication and evaluates both inputs and outputs. If an invariant can be expressed at the boundary of a write, such as a mandatory value or an entity relationship, Constraints Enforcer can prevent violations there. These approaches address different failure modes. A database constraint on a monetary amount cannot prove that all expected regional feeds contributed to the report.

## Schema consistency

A producer and its consumers need an explicit agreement on how their data representation may evolve. Schema Compatibility Enforcer evaluates proposed schema versions against that agreement. When a necessary change cannot be adopted simultaneously by every client, Schema Migrator provides a transition in which old and new representations coexist, followed by a controlled retirement. A compatibility verdict does not establish that a field still means the same thing to the business.

## Quality observation

Rules cannot cover every unknown future regression. An Offline Observer independently profiles datasets that have already been produced. An Online Observer captures metrics as part of the generation workflow, making observations available sooner but potentially adding processing costs or failure coupling. Neither automatically turns a measured threshold into a publication gate. Define the scope, denominator, data revision and observation time before interpreting either kind of metric.

Quality is only one dimension of operational trust. The Observability family deals with interruptions, lag, service-level objectives and lineage, while Error Management covers isolation, repair and recovery. A complete design combines these responsibilities rather than assuming one successful check proves the entire pipeline correct.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Kiểm soát chất lượng", "Quality Enforcement"),
                "items": ["audit-write-audit-publish", "constraints-enforcer"],
            },
            {
                "label": bilingual("Nhất quán schema", "Schema Consistency"),
                "items": ["schema-compatibility-enforcer", "schema-migrator"],
            },
            {
                "label": bilingual("Quan sát chất lượng", "Quality Observation"),
                "items": ["offline-observer", "online-observer"],
            },
        ],
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Branching and Tagging",
                "url": "https://iceberg.apache.org/docs/1.9.0/branching/",
                "note": "Nhánh audit, kiểm tra rồi công bố qua fast_forward.",
            },
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "CHECK, NOT NULL, UNIQUE, PRIMARY KEY và FOREIGN KEY.",
            },
            {
                "title": "Confluent Platform — Schema Evolution and Compatibility (current)",
                "url": "https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html",
                "note": "BACKWARD mặc định, hướng tương thích, transitive và rollout.",
            },
            {
                "title": "PySpark 3.5.6 — DataFrame.observe",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html",
                "note": "Đo aggregate tại điểm quan sát, theo query hoặc epoch; tên quan sát dạng string hỗ trợ streaming.",
            },
        ],
    },
    {
        "id": P("audit-write-audit-publish"),
        "kind": "pattern",
        "group": G,
        "title": vi("Audit-Write-Audit-Publish"),
        "summary": bilingual(
            "Kiểm tra đầu vào và ứng viên trước khi đổi bản dữ liệu được công bố.",
            "Validate inputs and candidate output before changing the published revision.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, xét báo cáo `daily_revenue` trên Iceberg 1.9.0. Bốn vùng North, South, East và West phải cung cấp lần lượt 30, 25, 20 và 25 nghìn đơn hàng. Hợp đồng yêu cầu đủ 100.000 đơn đã chốt, mỗi `order_id` xuất hiện đúng một lần và tổng `amount` khớp sổ nguồn. Lúc 06:00, West chưa có manifest hoàn tất. Nếu job chỉ đọc những vùng đang có, 75.000 đơn vẫn có thể tạo ra bảng hợp lệ về kiểu dữ liệu. Sau khi West đến lúc 06:10, một phép join với bảng phân loại lại nhân 500 đơn thành hai dòng. Kiểm tra đầu vào lúc này đủ nhưng đầu ra vẫn sai. Người dùng không được nhìn thấy kết quả mới cho đến khi cả hai kiểm tra đạt; trong lúc chờ họ đọc snapshot S0 của lần công bố trước, có nhãn ngày rõ ràng.

## Cơ chế

Kiểm tra đầu vào theo manifest đã xác nhận của từng vùng, cùng ngày nghiệp vụ và revision nguồn. Sau đó ghi kết quả ứng viên vào nhánh riêng `audit_1511` của bảng. Nhánh `main` chưa đổi; chỉ người làm nhiệm vụ kiểm tra có quyền đọc ứng viên qua đường được cấp phép. Đối chiếu số dòng, số khóa phân biệt và tổng tiền của chính snapshot ứng viên S1, không dùng kết quả đếm từ một lần đọc khác. Nếu phép join tạo 100.500 dòng nhưng chỉ có 100.000 khóa, kiểm tra đầu ra từ chối S1. Nhóm sửa phép join, tạo ứng viên S2 và chạy lại kiểm tra. S2 phải có 100.000 dòng, 100.000 khóa và tổng khớp sổ nguồn trước khi được công bố.

::fig dq-awap-gate

Iceberg có nhánh snapshot và thủ tục `fast_forward` để chuyển đầu nhánh này tới đầu nhánh khác khi có thể tiến theo lịch sử. Ví dụ dưới đây chỉ được gọi sau khi coordinator giữ quyền công bố độc quyền, xác nhận `main` vẫn ở S0 và head của `audit_1511` đúng S2 đã kiểm tra; không writer nào được đổi hai head trong khoảng kiểm tra đến công bố.

```sql
CALL lake.system.fast_forward('sales.daily_revenue', 'main', 'audit_1511');
```

## Điều kiện để kiểm tra có giá trị

Quy tắc đầu vào phải biết tập nguồn dự kiến từ hợp đồng bên ngoài dữ liệu, không suy ra từ danh sách file đang có. Một vùng có manifest hoàn tất nhưng khai thiếu đơn cũng cần được đối soát. Quy tắc đầu ra phải kiểm tra đúng grain và tổng tiền theo cùng phiên bản nguồn. Đếm đủ 100.000 dòng riêng lẻ không loại được tình huống mất một khóa và lặp một khóa. Ngay cả số khóa phân biệt đúng cũng có thể che việc thay một khóa bằng khóa ngoài phạm vi; nếu hợp đồng yêu cầu chính xác tập đơn nguồn, phải đối chiếu tập khóa hai chiều. Cơ chế công bố phải gắn kết quả audit với snapshot và phiên bản quy tắc cụ thể; nếu nhánh ứng viên thay đổi sau audit thì kết quả không còn là chứng cứ cho head mới.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:00 | West chưa hoàn tất | S0, không có bản mới |
| 06:10 | Đủ nguồn; S1 có 100.500 dòng | S0 nếu chưa công bố |
| 06:12 | Công bố S1 trước kiểm tra trong cách làm sai | Doanh thu có thể bị nhân |
| 06:20 | S2 được kiểm tra và công bố trong cách đúng | S2, đủ 100.000 khóa |

## Trade-off

Chi phí kiểm tra và giữ ứng viên tăng thời gian xử lý. Audit chỉ bao phủ quy tắc được định nghĩa; tổng tiền đúng không chứng minh từng dòng đúng. Nếu chỉ cần ngăn một giá trị âm khi ghi, Constraints Enforcer có thể đơn giản hơn. Offline Observer phát hiện xu hướng sau công bố, không thay được ranh giới này. Nếu một lần công bố gồm nhiều bảng, thao tác trên một nhánh Iceberg không tự tạo transaction xuyên bảng; cần hợp đồng phiên bản chung hoặc cơ chế điều phối khác.""",
            """## The failure

Consider a retailer closing the `daily_revenue` table on November 15, 2026. Four regional feeds must supply 30,000, 25,000, 20,000 and 25,000 settled orders respectively. The output contract requires 100,000 distinct orders, one output row per order, and a monetary total reconciled with the source ledger. At 06:00 the West feed has not published its completion manifest. Processing the three available regions would produce 75,000 structurally valid rows. West completes at 06:10, but an incorrect classification join duplicates 500 orders. The completed input now passes a coverage check while the transformation still produces an incorrect candidate. Consumers must continue to see the previous published snapshot S0, with its business date explicitly displayed, until an acceptable replacement is available.

## Separate writing from publication

Begin by verifying the input against the expected regional manifest set for the correct business date and source revisions. Write a candidate to an isolated branch of the Iceberg table, called `audit_1511`. The ordinary consumer path continues to reference `main`. Restrict access to the candidate through the surrounding authorization design; a branch by itself is not an access-control policy. Validate the exact candidate snapshot S1 against the pinned input ledger. A row count of 100,500 alongside 100,000 distinct identifiers exposes the join fan-out. Repair the join and produce S2. The output is eligible for publication only after its row count, identifier count and ledger reconciliation satisfy the declared contract.

::fig dq-awap-gate

Iceberg 1.9.0 supports snapshot branches and a `fast_forward` procedure that can advance one branch to another branch's head along compatible history. In this example the publisher has exclusive coordination of both relevant heads. It confirms that main still points at S0 and that the audit branch still points at the approved S2, then invokes the procedure. This is a single-table publication boundary, not a transaction covering every table in an application.

```sql
CALL lake.system.fast_forward('sales.daily_revenue', 'main', 'audit_1511');
```

## Conditions for a meaningful verdict

Completeness requires an independently specified set of expected inputs. Counting whichever files happen to exist cannot distinguish missing data from an intentionally empty region. The manifest also needs evidence that it represents the intended source revision. The output audit must evaluate the same snapshot that will become visible. Store the snapshot identity, source identities, rule version and verdict together. Prevent a concurrent writer from changing the audited branch between evaluation and publication, and treat unexpected main-branch changes as a reason to reevaluate the candidate rather than forcibly replacing newer data.

A count alone is weak evidence: one missing order and one duplicate can cancel each other. Even a matching distinct count does not prove exact membership; compare identifiers in both directions against the expected ledger when exact source coverage is required. A matching total is also insufficient to prove that each monetary value is correct. Use checks whose scope corresponds to the contractual risk.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| 06:00 | West incomplete | Previous S0 |
| 06:10 | S1 contains 100,500 rows | S0 while isolated |
| 06:12 | Incorrect design publishes S1 before checking | Potentially inflated revenue |
| 06:20 | S2 audited and published in corrected design | 100,000 distinct orders |

## Trade-offs

Staging consumes resources and validation extends the critical path. A successful audit provides evidence for declared rules, not universal correctness. Constraints Enforcer is a more direct defense for simple write-time invariants. An Offline Observer can discover emerging trends without blocking a release, but cannot protect consumers from a candidate already published. Where several datasets must change together, introduce a coordinated release contract rather than treating an Iceberg branch update as an automatic multi-table transaction.""",
        ),
        "sources": [
            {
                "title": "Iceberg 1.9.0 — Branching and Tagging",
                "url": "https://iceberg.apache.org/docs/1.9.0/branching/",
                "note": "Nhánh audit, kiểm tra rồi công bố qua fast_forward.",
            },
            {
                "title": "Iceberg 1.9.0 — Spark Procedures",
                "url": "https://iceberg.apache.org/docs/1.9.0/spark-procedures/",
                "note": "fast_forward cập nhật nhánh đích tới head của nhánh nguồn.",
            },
        ],
    },
    {
        "id": P("constraints-enforcer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Constraints Enforcer"),
        "summary": bilingual(
            "Áp dụng bất biến dữ liệu ở ranh giới ghi, phân biệt kiểm tra lịch sử và ghi mới.",
            "Enforce invariants at the write boundary and distinguish existing data from new writes.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, bảng PostgreSQL 16 `payment_events` có 5 triệu dòng, mỗi dòng là một thanh toán với `payment_id`, `order_id`, `amount` và `currency`. Một lần kiểm tra phát hiện 80 dòng lịch sử có `amount` âm hoặc NULL. Hai ứng dụng và một job backfill cùng có quyền ghi. Nhóm đã kiểm tra số tiền trong ứng dụng chính nhưng job backfill bỏ qua kiểm tra này. Từ 08:00 trở đi không được ghi mới số tiền thiếu hoặc âm; 80 dòng cũ cần được điều tra, không tự biến thành số 0. Đội vận hành chỉ chấp nhận cửa sổ khóa DDL ngắn, còn việc quét lịch sử có thể chạy sau.

## Cơ chế

Đặt quy tắc tại nơi dữ liệu được ghi để các đường ghi thông thường cùng chịu một hợp đồng. Với bảng mới, khóa chính bảo vệ identity, `NOT NULL` bảo vệ tính bắt buộc và `CHECK (amount >= 0)` bảo vệ miền giá trị. Với bảng đang hoạt động có dữ liệu vi phạm, PostgreSQL 16 cho phép thêm CHECK ở trạng thái `NOT VALID` để tránh quét toàn bảng lúc thêm, nhưng vẫn kiểm tra INSERT và UPDATE tiếp theo. Biểu thức bên dưới bao gồm điều kiện không NULL; chỉ kiểm tra `amount >= 0` không đủ vì biểu thức có thể cho kết quả NULL. Chọn thời điểm DDL và giới hạn chờ khóa; `NOT VALID` không có nghĩa là không cần khóa.

```sql
ALTER TABLE payment_events
ADD CONSTRAINT amount_valid
CHECK (amount IS NOT NULL AND amount >= 0) NOT VALID;
```

::fig dq-constraints-boundary

Sau khi đối soát và sửa 80 dòng dựa trên nguồn đáng tin, nhóm kiểm tra toàn bảng bằng `VALIDATE CONSTRAINT`. Chỉ khi lệnh đó thành công mới báo rằng constraint đã được xác thực cho lịch sử. Trong thời gian chuyển tiếp, dòng cũ vi phạm vẫn tồn tại và một cập nhật trên chúng có thể bị từ chối nếu giá trị sau cập nhật không đáp ứng điều kiện. Không dùng `NOT VALID` như cơ chế cho phép ghi sai mới.

```sql
ALTER TABLE payment_events VALIDATE CONSTRAINT amount_valid;
```

## Điều kiện

Constraint phải mô tả đúng nghiệp vụ: trong kịch bản này hoàn tiền nằm ở bảng khác nên số âm không hợp lệ. Nếu cùng bảng chứa refund có dấu âm, cần quy tắc khác. Khóa chính cần phản ánh grain thật, không dùng `order_id` nếu một đơn có nhiều lần thanh toán. Để kiểm tra quan hệ giữa bảng, dùng FOREIGN KEY phù hợp; CHECK không phải công cụ kiểm tra tùy ý tổng tiền của nhiều dòng hoặc dữ liệu bảng khác. PostgreSQL kiểm tra CHECK trên dòng được ghi, không tự theo dõi mọi thay đổi bên ngoài biểu thức.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 07:55 | 80 dòng cũ vi phạm | Lịch sử chưa được sửa |
| 08:00 | Chỉ thêm `CHECK (amount >= 0)` trong cách sai | NULL vẫn có thể được chấp nhận |
| 08:05 | Thêm điều kiện đầy đủ ở cách đúng | Ghi mới sai bị từ chối, lịch sử còn 80 dòng |
| 11:00 | Đối soát và xác thực constraint thành công | Lịch sử đáp ứng quy tắc |

## Trade-off

Constraint tạo chi phí lúc ghi và lỗi cần được xử lý có chủ đích; không nên retry vô hạn cùng một giá trị. Quét xác thực lịch sử dùng I/O và khóa phù hợp. Đối với tổng doanh thu hay độ đầy đủ của lô, Audit-Write-Audit-Publish phù hợp hơn. Offline Observer giúp phát hiện miền giá trị mới để xem xét thay đổi quy tắc; việc phát hiện không tự sửa dữ liệu.""",
            """## The failure

On November 15, 2026, a PostgreSQL 16 table named `payment_events` contains five million payment rows. Each payment has a `payment_id`, an `order_id`, an `amount` and a `currency`. A reconciliation identifies 80 historical rows with missing or negative amounts. The primary application validates payments before writing them, but a second application and a backfill job can also write to the table. The backfill bypassed the application validation. The business requires every new or updated row to satisfy the amount rule starting at 08:00. Historical violations must be investigated using source evidence rather than replaced with invented zero values. The operational team can tolerate a short DDL locking window but wants to defer the historical scan.

## Put the invariant at the write boundary

A database constraint applies to ordinary writes through all three paths. On a newly created table, a primary key can establish payment identity, `NOT NULL` can require an amount and a check can constrain its domain. For the existing table, PostgreSQL supports adding a CHECK constraint with `NOT VALID`. This avoids the initial scan of old rows while still enforcing the constraint for subsequent inserts and updates. A check expression that evaluates to unknown because the amount is null is not rejected simply for that reason. Therefore, specify both the required value and the nonnegative domain explicitly.

```sql
ALTER TABLE payment_events
ADD CONSTRAINT amount_valid
CHECK (amount IS NOT NULL AND amount >= 0) NOT VALID;
```

::fig dq-constraints-boundary

Plan the DDL acquisition carefully: omitting the validation scan does not eliminate locking. After the eighty historical violations have been reconciled against trustworthy records, validate the existing constraint. Only a successful validation establishes that the historical data also satisfies this rule. During the transition, a historical invalid row can remain readable, and updating it may fail if the resulting row still violates the constraint.

```sql
ALTER TABLE payment_events VALIDATE CONSTRAINT amount_valid;
```

## Conditions for a correct invariant

The monetary rule is valid because the example represents refunds in a different table. If the table instead contains signed refund events, nonnegativity is no longer an appropriate invariant. A payment identifier, rather than an order identifier, is the relevant uniqueness key when an order can have several payments. Referential integrity may require a foreign key when the referenced entities live in the same database. A row CHECK is not a general assertion about arbitrary other rows or tables. PostgreSQL assumes check conditions remain valid for the same row values; changes to external information do not cause a continuous reevaluation of stored rows.

Avoid describing historical data as clean solely because the constraint exists. The distinction between enforcement of subsequent writes and verification of old records is central to a safe migration.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| 07:55 | 80 historical violations | Uncorrected history |
| 08:00 | Incorrect check tests only nonnegativity | Null values can still be accepted |
| 08:05 | Complete check installed without validation | New invalid writes rejected; old violations remain |
| 11:00 | Historical remediation and validation finish | History satisfies the declared invariant |

## Trade-offs

Enforcement adds write work and introduces explicit rejection paths. A retry without correcting a deterministic constraint violation is unlikely to help. Historical validation scans the table and obtains a lock appropriate to the operation. For cross-source completeness or reconciliation of aggregate results, Audit-Write-Audit-Publish offers a more suitable boundary. An observer can help discover that business assumptions have changed, but observation alone neither enforces a new rule nor repairs existing records.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Constraints",
                "url": "https://www.postgresql.org/docs/16/ddl-constraints.html",
                "note": "CHECK, NOT NULL, UNIQUE, PRIMARY KEY và FOREIGN KEY.",
            },
            {
                "title": "PostgreSQL 16 — ALTER TABLE",
                "url": "https://www.postgresql.org/docs/16/sql-altertable.html",
                "note": "ADD CHECK NOT VALID, VALIDATE CONSTRAINT và khóa DDL.",
            },
        ],
    },
    {
        "id": P("schema-compatibility-enforcer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Schema Compatibility Enforcer"),
        "summary": bilingual(
            "Kiểm tra hướng và phạm vi tương thích trước khi cho phép thay đổi schema.",
            "Check the required compatibility direction and version scope before accepting a schema change.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, topic Kafka `shipment_events` dùng Avro 1.11.4 và Confluent Schema Registry. Có 2 triệu sự kiện mỗi ngày, giữ 30 ngày; trong log còn message viết bằng V1 và V2. V1 của record `Shipment` chỉ có `shipment_id` kiểu string. V2 thêm `zone` kiểu string với default `UNKNOWN`. Một producer muốn đăng ký V3 bỏ default của `zone` để buộc hệ thống cung cấp giá trị thật. Consumer mới phải đọc lại toàn bộ 30 ngày; consumer cũ được nâng cấp trước khi producer đổi, nên không yêu cầu duy trì đọc bằng reader V1. Nếu chỉ kiểm tra phiên bản ngay trước, thay đổi V3 có thể được phép trong khi replay dữ liệu V1 thất bại vì thiếu trường mà reader V3 cần.

## Cơ chế

Phân biệt writer schema dùng lúc mã hóa với reader schema dùng lúc giải mã. Trong Avro, khi reader có trường không xuất hiện trong writer, reader cần default thích hợp để đọc được dữ liệu đó; default không tự biến trường thành tùy chọn ở lúc mã hóa. V2 đọc được V1 vì có `UNKNOWN`; V3 đọc được V2 vì writer V2 có trường `zone`, nhưng không đọc được V1 theo giả định không có alias hay chuyển đổi khác. Tính tương thích giữa hai cặp liên tiếp không suy ra tất cả các cặp đều tương thích.

::fig dq-schema-matrix

Confluent Schema Registry mặc định BACKWARD theo tài liệu hiện hành, nghĩa là kiểm tra reader mới với writer của phiên bản trước. Cấu hình BACKWARD_TRANSITIVE ở subject tương ứng mở phạm vi kiểm tra tới các schema đã đăng ký trước đó. Với hợp đồng replay này, giữ default ở V3 hoặc chuyển sang hợp đồng mới có adapter lịch sử là những lựa chọn có thể cân nhắc. Việc buộc producer ghi `zone` thật có thể thực hiện bằng validation nghiệp vụ, không cần bỏ reader default. Producer sử dụng schema đã được duyệt; đường phát message phải đi qua serialization và chính sách triển khai phù hợp. Registry kiểm tra schema đăng ký, không kiểm tra nội dung của mọi message trong broker chỉ vì nó tồn tại.

## Điều kiện

Xác định đúng subject và schema format. Quy tắc cho Avro không mặc nhiên dùng cho Protobuf hoặc JSON Schema. Phân biệt backward (reader mới đọc writer cũ), forward (reader cũ đọc writer mới), full (cả hai hướng), và phạm vi transitive. Nếu cần cả rolling deployment với reader cũ lẫn replay toàn bộ, phải kiểm tra cả hai hướng trên lịch sử phù hợp, không dựa vào tên chế độ mặc định. Compatibility không đảm bảo ý nghĩa của `zone`: producer có thể thay đổi quy ước từ mã vùng sang tên kho mà vẫn giữ string. Cần test nghiệp vụ và hợp đồng field.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | V1 và V2 còn trong log | Reader V2 đọc cả hai |
| 08:10 | V3 được duyệt chỉ với V2 | Message mới đọc được |
| 08:20 | Reader V3 replay V1 | Lỗi thiếu `zone` |
| 08:30 | Kiểm tra toàn lịch sử và giữ default | Reader mới đọc được V1 và V2 |

## Trade-off

Kiểm tra nhiều phiên bản thu hẹp những thay đổi được phép, nhưng bảo vệ replay dài hạn. Không hạ chế độ tương thích chỉ để qua một lần deploy; nếu cần đổi không tương thích, Schema Migrator giúp tạo thời gian chuyển tiếp hoặc hợp đồng mới. Constraints Enforcer giúp kiểm tra giá trị `zone`, còn registry xử lý cấu trúc.""",
            """## The failure

On November 15, 2026, the Kafka topic `shipment_events` carries two million Avro records per day and retains thirty days of history. It uses Avro 1.11.4 and Confluent Schema Registry. The original `Shipment` record, V1, contains a string `shipment_id`. V2 adds a string `zone` with a reader default of `UNKNOWN`. Both versions remain in the retained log. The producer team proposes V3, which removes the default because it wants all new shipments to have a real zone. Consumers will be upgraded before producers, but the new consumers must still be able to replay the entire thirty-day interval. A check against V2 alone can accept the proposed change even though decoding V1 with a V3 reader would fail.

## Understand the compatibility direction

Avro distinguishes the schema used by the writer from the one used by the reader. A reader may supply its own declared default when a field is absent from the writer schema. A default does not, by itself, make a field optional when encoding a record. In this example V2 can read V1 by supplying `UNKNOWN`. V3 can read V2 because the writer schema includes `zone`, but it cannot read V1, assuming no additional aliases or conversion layer. Checking only adjacent versions is therefore insufficient evidence of full historical readability.

::fig dq-schema-matrix

The current Confluent documentation describes `BACKWARD` as the default compatibility mode. It checks the new schema against its immediate predecessor in the backward direction. For this replay contract, configure `BACKWARD_TRANSITIVE` on the appropriate subject so that the new schema is checked against all previously registered versions. The proposed V3 without a reader default would be rejected by that policy. Preserve the reader default for old records while validating actual zone values on the production write path. A migration to a separate contract with explicit historical adaptation is another option when retaining the old representation is unacceptable.

Schema registration is not a universal broker-side inspection of payload values. The serialization path and deployment permissions must make the approved contract effective; arbitrary publication paths could otherwise evade it.

## Establish the contract first

Backward compatibility protects new readers consuming older data. Forward compatibility protects older readers consuming newer data. Full compatibility requires both directions, and transitive modes extend the comparison across prior registered schemas. Select the scope using the versions the consumers actually need, including replay and rollback requirements. These definitions should not be confused with a particular format's evolution rules: Avro, Protobuf and JSON Schema have different resolution semantics.

Structural compatibility also does not preserve business meaning. A string zone could silently change from a regional code to a warehouse label. A value-level contract and representative integration tests are needed for that separate risk. The default `UNKNOWN` is an explicit marker for missing historical information, not evidence that the zone was actually known.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| 08:00 | V1 and V2 retained | V2 reader can decode both |
| 08:10 | V3 approved against V2 only | New records remain readable |
| 08:20 | V3 reader replays V1 | Missing-field resolution fails |
| 08:30 | Historical check and default retained | New reader decodes both old versions |

## Trade-offs

A stricter comparison scope limits permissible schema changes, but prevents a class of historical replay failures. A genuinely incompatible change calls for Schema Migrator and an explicit transition, not an unexamined relaxation of registry policy. Constraints Enforcer protects actual values, while schema compatibility protects the structural relationship between writers and readers.""",
        ),
        "sources": [
            {
                "title": "Apache Avro 1.11.4 — Specification",
                "url": "https://avro.apache.org/docs/1.11.4/specification/",
                "note": "Schema resolution, reader default, field names và type promotion.",
            },
            {
                "title": "Confluent Platform — Schema Evolution and Compatibility (current)",
                "url": "https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html",
                "note": "BACKWARD mặc định, hướng tương thích, transitive và rollout.",
            },
        ],
    },
    {
        "id": P("schema-migrator"),
        "kind": "pattern",
        "group": G,
        "title": vi("Schema Migrator"),
        "summary": bilingual(
            "Chuyển đổi biểu diễn dữ liệu theo giai đoạn, có điều kiện rút bỏ phiên bản cũ.",
            "Stage a representation change and retire the old contract only when migration evidence permits.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, bảng PostgreSQL 16 `invoices` có 4 triệu hóa đơn. Trường `amount_cents` kiểu bigint lưu số tiền USD theo cent; ứng dụng báo cáo cũ đọc trực tiếp cột này. Nhóm muốn đổi sang `amount_usd` kiểu `numeric(14,2)` để người dùng không phải tự chia 100. Mỗi ngày có 40.000 dòng mới; hóa đơn đã chốt vẫn có thể được hiệu chỉnh theo nghiệp vụ. Hai consumer chưa thể chuyển trước 30/11. Trong giai đoạn chuyển tiếp, cả hai biểu diễn phải chính xác đến cent; không được làm gián đoạn ứng dụng cũ và không được dùng số thực dấu phẩy động làm nguồn tiền. Đổi tên trực tiếp còn không giải quyết được khác biệt đơn vị. Nếu lập tức bỏ cột cũ, những truy vấn đang dùng nó sẽ lỗi.

## Cơ chế

Mở rộng hợp đồng trước khi thu hẹp. Thêm cột mới nullable, giữ cột cũ là nguồn chuẩn trong giai đoạn đầu. Xét các giá trị cũ trong phạm vi kiểu đích đã được kiểm tra trước khi chuyển; giả định mọi giá trị phù hợp và cột cũ không NULL. Triển khai tất cả writer để ghi cả hai cột trong cùng transaction, với biểu diễn USD được dẫn xuất từ giá trị cent. Nếu không thể cập nhật mọi writer, cần một cơ chế database bảo đảm bất biến tương đương trước khi bắt đầu backfill. Không dựa vào hai lệnh gửi tới hai hệ thống không có transaction chung.

```sql
ALTER TABLE invoices ADD COLUMN amount_usd numeric(14,2);
```

Sau khi đường ghi đã đồng nhất, backfill lịch sử theo khoảng khóa nhỏ. Cập nhật trực tiếp từ cột cũ tại lúc ghi, thay vì đọc giá trị trước rồi lưu lại sau một thời gian. Cách dưới đây minh họa một khoảng hóa đơn; coordinator quản lý các khoảng, kiểm tra dòng thiếu và đối soát. Ghi đồng thời và backfill phải duy trì cùng công thức; các writer được phép hiệu chỉnh phải ghi cả hai cột.

```sql
UPDATE invoices
SET amount_usd = amount_cents::numeric / 100
WHERE invoice_id BETWEEN 1 AND 10000
  AND amount_usd IS NULL;
```

::fig dq-schema-transition

Khi đối soát 4 triệu dòng và các thay đổi trong lúc backfill đã đạt, chuyển dần consumer sang cột mới. Sau ngày 30/11 chỉ được thu hẹp khi xác nhận các consumer, tác vụ replay và rollback trong phạm vi đã sẵn sàng; hết lịch không phải là chứng cứ. Có thể duy trì cột cũ trong thời gian quan sát thêm. Sau đó mới bỏ cột cũ qua migration DDL riêng.

## Điều kiện

Phải kiểm tra phạm vi giá trị, precision, quyền sửa và đơn vị. Trong PostgreSQL 16, thêm hoặc bỏ cột bằng ALTER TABLE có yêu cầu khóa; không mô tả thao tác là luôn không downtime. Với log Avro, thêm trường, default, alias và khả năng đọc bản cũ phụ thuộc schema resolution, không đồng nghĩa đổi tên cột SQL. Nếu compatibility policy cấm bước cuối, dùng hợp đồng mới hoặc giữ biểu diễn cũ; không tự tắt kiểm tra.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 15/11 08:00 | Thêm cột mới | Consumer cũ vẫn đọc cent |
| 15/11 09:00 | Writer chỉ sửa cột cũ trong cách sai | Hai biểu diễn lệch nhau |
| 20/11 | Backfill và đối soát sau khi đồng nhất writer | Cột mới đầy đủ theo revision |
| 30/11 | Consumer cũ chưa xác nhận | Phải giữ hợp đồng cũ |

## Trade-off

Hai cột tăng dung lượng và số quy tắc trong thời gian chuyển tiếp. Chi phí này đổi lấy khả năng triển khai độc lập và quay lại an toàn hơn. Nếu tất cả consumer có thể dừng và chuyển cùng lúc, migration trực tiếp có thể ít công việc hơn. Schema Compatibility Enforcer ngăn thay đổi không phù hợp nhưng không tự di chuyển dữ liệu; Constraints Enforcer hỗ trợ bảo vệ quan hệ giữa hai cột trong thời gian chuyển đổi.""",
            """## The failure

On November 15, 2026, a PostgreSQL 16 table called `invoices` holds four million USD invoices. Its `amount_cents` column is a bigint containing integer cents. The reporting team wants a clearer `amount_usd` representation using `numeric(14,2)`, so consumers no longer need to divide cents by one hundred. The table receives 40,000 new rows per day, and even settled invoices can receive legitimate corrections. Two existing consumers cannot upgrade before November 30. During the transition, both representations must remain correct to the cent, and existing applications cannot be interrupted. Floating-point approximations are not acceptable as a monetary source. Renaming the column directly would break queries and would not convert the unit.

## Expand, migrate, contract

Introduce the new column without withdrawing the old contract. The existing cents column remains authoritative during the initial phase. First check that the existing values fit the target precision and scale; this example assumes all values fit and the original column is non-null. Add the new column as nullable so that historical rows can be migrated separately. Change every authorized writer to update both representations in the same database transaction, deriving dollars from cents. If not all writers can be upgraded, establish an equivalent database-side invariant before beginning the historical migration. Separate requests without a shared atomic boundary would leave a consistency gap.

```sql
ALTER TABLE invoices ADD COLUMN amount_usd numeric(14,2);
```

Once the write path is consistent, backfill manageable ranges of invoice identifiers. Derive the new value from the old column during the update itself rather than computing it from an earlier copy and writing it later. The following statement illustrates one range; a coordinator tracks coverage and verifies the result. A concurrent legitimate correction must also update both representations.

```sql
UPDATE invoices
SET amount_usd = amount_cents::numeric / 100
WHERE invoice_id BETWEEN 1 AND 10000
  AND amount_usd IS NULL;
```

::fig dq-schema-transition

After historical reconciliation and verification of continuing changes, consumers can gradually adopt the new field. November 30 is an earliest retirement date, not proof that retirement is safe. Verify application usage, replay behavior and rollback requirements before removing the old representation in a separate change. Maintain the older contract longer if those conditions have not been met.

## Conditions and system boundaries

Check the numeric domain, exact unit conversion, writer ownership and correction behavior. PostgreSQL `ALTER TABLE` operations acquire locks according to the specific operation; a staged schema change does not automatically guarantee zero downtime. For an Avro event contract, field additions, aliases and defaults have format-specific reader/writer resolution behavior, rather than SQL column semantics. If a registry's compatibility mode rejects the intended final representation, retain the previous contract or introduce a deliberately separate versioned contract with a migration path. Do not assume a policy must be disabled for migration to be possible.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| Nov 15 08:00 | New column added | Legacy cents remain available |
| Nov 15 09:00 | Incorrect writer changes cents only | Representations disagree |
| Nov 20 | Consistent writers and reconciliation complete | New column available at validated revision |
| Nov 30 | Legacy consumer has not confirmed migration | Old contract must remain |

## Trade-offs

Temporary duplication increases storage, write work and verification effort. In exchange, deployment and consumer cutover can proceed independently. If every consumer can participate in a coordinated maintenance window, a direct conversion may be less costly. Schema Compatibility Enforcer can reject incompatible changes but cannot perform a backfill. Constraints Enforcer can protect the relationship between representations after the necessary writer and historical-data conditions have been established.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — ALTER TABLE",
                "url": "https://www.postgresql.org/docs/16/sql-altertable.html",
                "note": "ADD CHECK NOT VALID, VALIDATE CONSTRAINT và khóa DDL.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "READ COMMITTED mặc định; REPEATABLE READ dùng snapshot nhất quán trong transaction.",
            },
            {
                "title": "Apache Avro 1.11.4 — Specification",
                "url": "https://avro.apache.org/docs/1.11.4/specification/",
                "note": "Schema resolution, reader default, field names và type promotion.",
            },
            {
                "title": "Confluent Platform — Schema Evolution and Compatibility (current)",
                "url": "https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html",
                "note": "BACKWARD mặc định, hướng tương thích, transitive và rollout.",
            },
        ],
    },
    {
        "id": P("offline-observer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Offline Observer"),
        "summary": bilingual(
            "Quan sát chất lượng độc lập với đường tạo và công bố dataset.",
            "Profile published data independently of its generation and release path.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, bảng `customer_shipments` trên PostgreSQL 16 nhận 200.000 dòng mỗi ngày từ hai kênh web và partner. Cột `delivery_zone` cho phép NULL vì địa chỉ chưa phân vùng vẫn được xử lý. Trong ngày này, 190.000 dòng web có 1.900 NULL; 10.000 dòng partner có 2.000 NULL. Tổng tỷ lệ thiếu là 3.900/200.000 = 1,95%, thấp hơn ngưỡng cảnh báo tổng 3%, nhưng riêng partner đã lên 20%, so với baseline 2% của kênh này. Không được chặn công bố vì chính sách chấp nhận địa chỉ chưa phân vùng. Tuy nhiên, nhóm muốn biết sự thay đổi trước 08:00 hôm sau. Một job phân tích riêng chạy lúc 02:00, không phụ thuộc vào việc job chính có được phép công bố hay không.

## Cơ chế

Observer đọc tập dữ liệu đã công bố, tạo metric theo grain ngày, kênh, revision và phiên bản quy tắc. Job không thay đổi bảng chính. Trong ví dụ, `revision_id` xác định bản bất biến của ngày; nếu nguồn có thể sửa tại chỗ, cần một snapshot hoặc cơ chế đọc nhất quán và định danh bản được đo. Một truy vấn SQL tính cả tử số lẫn mẫu số, để metric có thể được kiểm tra lại.

```sql
SELECT channel, COUNT(*) AS rows_total,
       COUNT(*) - COUNT(delivery_zone) AS null_rows
FROM customer_shipments
WHERE shipment_date = DATE '2026-11-15' AND revision_id = 7
GROUP BY channel;
```

::fig dq-offline-segments

COUNT(*) đếm dòng còn COUNT(delivery_zone) chỉ đếm giá trị không NULL trong PostgreSQL. Tính tỷ lệ từ số đếm, không lấy trung bình đơn giản của hai tỷ lệ kênh. Tỷ lệ tổng 1,95% là đúng nhưng che khuất vấn đề ở partner. Đặt baseline riêng cho kênh, lưu số đếm và cỡ mẫu để tránh hiểu sai một tỷ lệ lớn từ vài dòng. Nếu kênh dự kiến không có dòng, truy vấn GROUP BY không tạo nhóm tương ứng; cần so với danh sách kênh dự kiến và ghi trạng thái không có dữ liệu, không coi tỷ lệ bằng 0. Nếu một correction tạo revision 8, kết quả đo revision 7 vẫn có giá trị lịch sử nhưng không mô tả revision 8.

## Điều kiện

Quy tắc quan sát phải nói rõ mẫu số, trường được kiểm tra, snapshot và thời điểm quan sát. Nếu chạy nhiều SELECT dưới READ COMMITTED mặc định của PostgreSQL, các statement có thể thấy snapshot khác nhau; dùng một truy vấn hoặc một transaction REPEATABLE READ khi cần nhiều phép đọc trên cùng ảnh dữ liệu. Điều đó không tự tạo định danh revision bền vững sau khi transaction kết thúc. Để phân tích lại về sau, giữ bản hoặc bằng chứng phù hợp. Lịch chạy phải cho phép phát hiện trước hạn cam kết, kể cả khi job bị trễ.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 15/11 23:00 | Revision 7 đã công bố | Dữ liệu gồm NULL hợp lệ theo hợp đồng |
| 16/11 02:00 | Chỉ tính tỷ lệ tổng trong cách sai | 1,95%, không cảnh báo |
| 16/11 02:10 | Tách kênh và đối chiếu baseline | Partner 20%, cần điều tra |
| 16/11 08:00 | Nếu job chưa chạy xong | Metric thiếu hoặc cũ, không phải chất lượng tốt |

## Trade-off

Cách này tách tài nguyên và lỗi logic quan sát khỏi đường công bố, nhưng vẫn có thể tranh I/O nếu dùng chung database. Độ trễ phát hiện phụ thuộc lịch và thời gian thực thi; với yêu cầu vài phút, chọn Online Observer. Nếu phải ngăn dữ liệu vi phạm trước khi đọc, dùng Audit-Write-Audit-Publish hoặc constraint phù hợp. Chỉ số quan sát là bằng chứng điều tra, không phải lý do tự động điền dữ liệu thiếu.""",
            """## The failure

On November 15, 2026, the PostgreSQL 16 table `customer_shipments` receives 200,000 shipment rows from two channels. The `delivery_zone` column is allowed to be null because an unclassified address is still a valid shipment. Of 190,000 web records, 1,900 have a null zone. Of 10,000 partner records, 2,000 have a null zone. The combined rate is 3,900 divided by 200,000, or 1.95 percent, below a three-percent overall alert threshold. The partner rate, however, has reached twenty percent against a channel baseline of two percent. The business does not want publication blocked by unclassified addresses but wants this regression detected by 08:00 the next morning. An independent profiling job is scheduled for 02:00.

## Observe the published revision

Read the published dataset and produce metrics keyed by business date, channel, data revision and rule version. The observation job does not modify or authorize the primary publication. Assume that `revision_id` identifies an immutable version of a day's data. If the underlying table is mutable, arrange an appropriate consistent read and a durable identifier for the version being measured. Derive the numerator and denominator in one statement when possible.

```sql
SELECT channel, COUNT(*) AS rows_total,
       COUNT(*) - COUNT(delivery_zone) AS null_rows
FROM customer_shipments
WHERE shipment_date = DATE '2026-11-15' AND revision_id = 7
GROUP BY channel;
```

::fig dq-offline-segments

PostgreSQL counts every input row with `COUNT(*)`, whereas `COUNT(delivery_zone)` excludes null values. Retain both counts rather than only a percentage. The overall rate of 1.95 percent is mathematically correct, but the distribution across channels exposes a regression that the global threshold conceals. Compare the partner rate against its own baseline and retain sample sizes. An expected channel with no rows will not produce a group in this query. Reconcile the result with the expected channel list and report missing coverage separately instead of recording a zero null rate. A correction that creates revision 8 requires a corresponding observation; metrics for revision 7 remain historical evidence.

## Conditions for interpreting metrics

Define the population, denominator, measured field, revision and measurement time. Multiple SELECT statements under PostgreSQL's default READ COMMITTED isolation can see different database snapshots. A single query or an appropriate REPEATABLE READ transaction can provide a consistent view for several related measurements. Transaction isolation alone does not leave a permanent, replayable snapshot identifier after the transaction ends. Keep suitable revisioned data or recorded evidence if later reproduction is required.

The job's schedule must also accommodate execution time, retries and the alert deadline. A missing observation is a separate operational state, not a zero anomaly count. Distinguish the time at which data was produced from the time at which it was inspected.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| Nov 15 23:00 | Revision 7 published | Null values permitted by contract |
| Nov 16 02:00 | Incorrect observer checks aggregate only | 1.95 percent; no alert |
| Nov 16 02:10 | Segmented baseline comparison | Partner at twenty percent |
| Nov 16 08:00 | Observation still incomplete, if delayed | Missing or stale evidence |

## Trade-offs

An independent observation workflow avoids a direct dependency on publication, although it can still compete for shared database resources. Detection latency depends on the schedule and execution time. Online Observer is preferable when insight must arrive within minutes. A contractual requirement to withhold invalid data calls for Audit-Write-Audit-Publish or an appropriate write constraint. A metric is evidence for investigation, not an automatic authorization to replace missing values.""",
        ),
        "sources": [
            {
                "title": "PostgreSQL 16 — Aggregate Functions",
                "url": "https://www.postgresql.org/docs/16/functions-aggregate.html",
                "note": "COUNT(*) và COUNT(expression); aggregate trên tập rỗng.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "READ COMMITTED mặc định; REPEATABLE READ dùng snapshot nhất quán trong transaction.",
            },
        ],
    },
    {
        "id": P("online-observer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Online Observer"),
        "summary": bilingual(
            "Đo chỉ số chất lượng trong luồng tạo dữ liệu, không mặc định biến phép đo thành gate.",
            "Collect quality metrics inside the production flow without implicitly turning them into release gates.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, pipeline Spark 3.5.6 Structured Streaming `parcel_scans` có micro-batch khoảng một phút, thường xử lý 60.000 dòng mỗi batch. Trường `hub_code` có thể NULL và hệ thống chính phải tiếp tục nhận dữ liệu vì các scan vẫn hữu ích. Batch B42 lúc 10:00 có 3.000 dòng thiếu mã hub, tức 5%, cao hơn ngưỡng cảnh báo 2%. Nhóm vận hành cần phát hiện trong hai phút tính từ khi batch xử lý xong; không yêu cầu chặn ghi và không được đọc lại toàn bộ kho sau từng batch. Nếu chỉ chạy báo cáo chất lượng cuối ngày, sự cố sẽ tồn tại nhiều giờ mà không có cảnh báo.

## Cơ chế

Đặt phép đo ngay tại DataFrame đã transform, trước điểm ghi dữ liệu chính. Đếm số dòng và số NULL trên đúng tập bản ghi đi qua điểm quan sát. Spark 3.5.6 hỗ trợ `DataFrame.observe` với tên dạng chuỗi cho streaming, phép đo báo theo mỗi epoch hoàn tất; `Observation` object chỉ dành cho batch; chế độ continuous execution không được hỗ trợ bởi API này trong 3.5.6. Ví dụ giả định `scans` là streaming DataFrame sau transform; output của `observed` tiếp tục được đưa vào writer hiện có. Metric được truy xuất qua tiến độ query bằng listener hoặc cơ chế thu thập progress của hệ thống.

```python
from pyspark.sql import functions as F

observed = scans.observe(
    "hub_quality",
    F.count(F.lit(1)).alias("rows_total"),
    F.count(F.when(F.col("hub_code").isNull(), 1)).alias("null_rows"),
)
```

::fig dq-online-epoch

Khi B42 hoàn tất, tỷ lệ là 3.000/60.000 = 5%. Lưu số đếm, query identity, phạm vi dữ liệu và batch identity; thiết kế hệ thống metric để lần gửi lại cùng identity không cộng đúp. Identity cần có phạm vi checkpoint hoặc thế hệ pipeline phù hợp, vì một query khởi tạo từ checkpoint mới không nhất thiết biểu diễn cùng tập dữ liệu. Không xem callback metric là transaction chung với sink dữ liệu. Trong Spark, tiến độ query cung cấp thông tin theo lần cập nhật; nếu cần delivery guarantee cho metric phải xây dựng hoặc kiểm chứng đường xuất metric riêng.

## Điều kiện

Đặt phép đo theo mục tiêu: trước filter đo chất lượng đầu vào, sau filter đo dữ liệu còn lại; trong kịch bản này đo sau transform và trước sink. Các dòng bị loại trước đó không được đếm trong tỷ lệ này. Nếu batch rỗng hoặc metric không đến, không gán tỷ lệ 0%; đánh dấu trạng thái không đủ mẫu hoặc thiếu quan sát. Nếu dùng sampling thay cho toàn bộ dòng, phải nói rõ phương pháp, cỡ mẫu và giới hạn phát hiện; không so mẫu nhỏ với số đếm toàn bộ như cùng một hợp đồng. Observer có thể làm query chậm hoặc lỗi nếu biểu thức hay đường xuất metric gây tác động, nên cần ngân sách tài nguyên và xử lý sự cố.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 10:00 | B42 có 3.000 NULL trong 60.000 dòng | Batch đang xử lý |
| 10:01 | B42 hoàn tất, metric 5% | Dữ liệu và cảnh báo có thể được phát riêng |
| 10:02 | Metric bị gửi lại trong cách sai | Dashboard đếm lặp nếu cộng thêm |
| 10:03 | Nếu collector chưa nhận B42 | Thiếu quan sát, không phải 0% NULL |

## Trade-off

Đo ngay giúp phát hiện sớm nhưng tăng công việc trong luồng chính. Observer không tự ngăn kết quả xấu; nếu muốn chặn xuất bản phải có gate trước điểm công bố. Với phân tích phân bố nặng hoặc kiểm tra cần nhiều dữ liệu lịch sử, Offline Observer có thể phù hợp hơn. Dùng hai cách bổ sung nhau: metric nhanh để cảnh báo, job độc lập để đối soát sâu.""",
            """## The failure

On November 15, 2026, a Spark 3.5.6 Structured Streaming pipeline named `parcel_scans` processes approximately 60,000 scan records in a one-minute micro-batch. The `hub_code` field may be null because the scans remain operationally useful before hub classification. Batch B42 at 10:00 contains 3,000 null hub codes, or five percent, above the two-percent alert threshold. The operations team needs to detect the regression within two minutes of batch completion. Publication should continue, and repeatedly scanning the entire historical warehouse is outside the cost budget. An independent end-of-day report cannot satisfy the detection requirement.

## Measure at the processing boundary

Attach aggregate measurements to the transformed DataFrame before the existing sink. Count both the number of records and the number with missing hub codes at that precise observation point. Spark 3.5.6 supports named observations with a string identifier in streaming queries. Measurements are reported for completed epochs. The `Observation` object is a batch-oriented API, not the streaming alternative. Continuous execution is not supported by this API in 3.5.6. The example assumes `scans` is an existing transformed streaming DataFrame; the observed DataFrame must actually be used by the downstream query. Metrics can be retrieved through the query's progress reporting and an associated collector.

```python
from pyspark.sql import functions as F

observed = scans.observe(
    "hub_quality",
    F.count(F.lit(1)).alias("rows_total"),
    F.count(F.when(F.col("hub_code").isNull(), 1)).alias("null_rows"),
)
```

::fig dq-online-epoch

When B42 completes, the observed null rate is five percent. Persist the raw counts with query identity, the relevant data scope and a batch identifier. Design metric delivery so that repeated delivery for the same identity does not inflate the result. Scope identities to the checkpoint lineage or a deliberately defined pipeline generation, rather than assuming a batch number identifies the same data after a new checkpoint is created. Progress callbacks and the data sink are not automatically one transaction. If the metric path needs a delivery guarantee, design and verify that boundary separately.

## Conditions for reliable interpretation

Placement determines the measured population. An observation upstream of filtering measures the incoming records, while an observation after filtering measures only surviving records. Here the intended population is the transformed stream entering the sink. Earlier rejected records are outside this denominator and may need a separate metric. Missing progress or an empty batch is not evidence of zero defects. Report an unavailable observation or insufficient population as appropriate.

Sampling can reduce work, but document its method and size, and do not claim the resulting rate is an exact census. Expensive aggregations and failures in the monitoring implementation can interfere with processing. Budget resources, isolate downstream metric handling where possible and monitor the collector itself. Even a fast observer cannot promise an alert by a given deadline unless the whole metric delivery path meets that objective.

## Failure timeline

| Time | State | Consumer view |
|---|---|---|
| 10:00 | B42 contains 3,000 nulls among 60,000 rows | Batch processing |
| 10:01 | B42 completes; observed rate five percent | Data and alert paths operate separately |
| 10:02 | Incorrect collector receives a duplicate metric | Counts inflated if blindly accumulated |
| 10:03 | Collector still missing B42, if delayed | Observation unavailable, not zero defects |

## Trade-offs

Integrated observation improves detection latency at the cost of additional work and potential failure coupling. It does not automatically block invalid output. If quality must be approved before publication, use an explicit gate. An Offline Observer remains useful for expensive profiling and historical reconciliation. Combining the two allows rapid detection and deeper investigation without treating a lightweight metric as proof of complete correctness.""",
        ),
        "sources": [
            {
                "title": "PySpark 3.5.6 — DataFrame.observe",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.observe.html",
                "note": "Đo aggregate tại điểm quan sát, theo query hoặc epoch; tên quan sát dạng string hỗ trợ streaming.",
            },
            {
                "title": "PySpark 3.5.6 — Observation",
                "url": "https://spark.apache.org/docs/3.5.6/api/python/reference/pyspark.sql/api/pyspark.sql.Observation.html",
                "note": "Observation lấy metric từ action đầu tiên; chỉ hỗ trợ batch.",
            },
            {
                "title": "Spark 3.5.6 — Structured Streaming Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/structured-streaming-programming-guide.html",
                "note": "Query progress và foreachBatch; delivery guarantee phụ thuộc sink.",
            },
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-dq-awap-input",
        "title": vi("Thiếu một nguồn trước giờ chốt"),
        "kind": "single",
        "node": P("audit-write-audit-publish"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Nhận diện completeness độc lập với dữ liệu thực tế."),
        "tags": ["pattern:audit-write-audit-publish", "tool:iceberg"],
        "prompt": vi(
            "Đến 06:00 ngày 15/11/2026, `daily_revenue` trên Iceberg nhận đủ manifest của North, South và East, tương ứng 75.000 đơn. West còn thiếu 25.000 đơn. Dashboard chỉ được thay thế bản đang công bố khi toàn bộ bốn vùng đã chốt cùng ngày nghiệp vụ; người đọc có thể tiếp tục dùng bản cũ có nhãn ngày. Nhóm cần giữ lịch xử lý nhưng không được suy ra đủ nguồn chỉ từ những file đang tồn tại. Bạn chọn điều kiện nào trước khi tạo ứng viên?"
        ),
        "hints": [
            vi("Đối chiếu tập vùng dự kiến với tập vùng đã chốt."),
            vi("Bản đang phục vụ có thể giữ nguyên."),
        ],
        "options": [
            opt(
                "Tạo ứng viên từ ba vùng, gắn nhãn tạm thời rồi công bố qua cùng dashboard cho người đọc biết.",
                "Công bố tạm thời trái hợp đồng chỉ phục vụ bản đã đủ nguồn.",
            ),
            opt(
                "Chờ bốn thư mục xuất hiện, xác nhận tổng số dòng đọc được rồi cho chạy với revision mới nhất từng vùng.",
                "Thư mục có mặt không chứng minh manifest hoàn tất và revision đúng.",
            ),
            opt(
                "Chờ đủ manifest của bốn vùng đúng ngày và revision, đối chiếu phạm vi trước khi tạo ứng viên.",
                "Tập dự kiến độc lập giúp phát hiện West chưa đến.",
            ),
            opt(
                "Đọc ba manifest đã có, đối chiếu số đơn theo từng manifest, tạo ứng viên rồi chỉ kiểm tra kiểu dữ liệu.",
                "Các manifest có thể đúng riêng lẻ nhưng thiếu một vùng bắt buộc.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Ba vùng có 75.000 đơn đúng với phạm vi của chúng, nhưng hợp đồng yêu cầu 100.000 đơn từ bốn vùng. Vì thế việc xác định đầy đủ phải xuất phát từ tập nguồn dự kiến, không phải tập file vừa đọc. Khi West chưa hoàn tất, ứng viên chưa đủ điều kiện xử lý theo hợp đồng. Giữ bản công bố cũ tránh thay đổi kết quả bằng một ngày chưa hoàn chỉnh."
        ),
        "tradeoff": vi("Chờ nguồn đầy đủ làm tăng độ trễ nhưng tránh công bố báo cáo thiếu."),
        "changes_when": vi(
            "Nếu dashboard cho phép kết quả tạm thời có nhãn, có thể thiết kế một đường công bố riêng."
        ),
        "follow_up": vi(
            "Bạn phân biệt một vùng thực sự không có đơn với vùng chưa gửi file thế nào?"
        ),
    },
    {
        "id": "sys-dq-awap-output",
        "title": vi("Số dòng tăng sau phép join"),
        "kind": "single",
        "node": P("audit-write-audit-publish"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Đối chiếu grain và ledger trước publication."),
        "tags": ["pattern:audit-write-audit-publish", "tool:iceberg"],
        "prompt": vi(
            "West đã đến lúc 06:10 ngày 15/11/2026. Nhánh ứng viên S1 của `daily_revenue` có 100.500 dòng nhưng chỉ 100.000 `order_id` phân biệt vì bảng phân loại nhân một số đơn. Tất cả manifest nguồn đều khớp và nhóm có thể sửa phép join trước giờ công bố 06:30. Hợp đồng yêu cầu mỗi đơn xuất hiện đúng một lần và tổng tiền khớp sổ nguồn; không được thay đổi ý nghĩa phân loại tùy tiện. Bạn chọn cách xử lý nào với S1?"
        ),
        "hints": [
            vi("Số dòng và số khóa đang khác nhau."),
            vi("Kiểm tra đầu vào không chứng minh phép join đúng."),
            vi("Phân loại cần có quy tắc nghiệp vụ xác định."),
        ],
        "options": [
            opt(
                "Từ chối S1, sửa join theo quy tắc phân loại, tạo S2 rồi kiểm tra grain và tổng tiền.",
                "Sửa nguyên nhân nhân bản và kiểm tra đúng ứng viên mới.",
            ),
            opt(
                "Giữ S1, tổng hợp tiền theo vùng rồi chia các dòng trùng theo số lần xuất hiện để khớp tổng.",
                "Tổng có thể khớp nhưng grain và phân loại vẫn sai.",
            ),
            opt(
                "Từ chối S1, tạo S2 bằng join đã sửa rồi chỉ đối chiếu đủ 100.000 dòng trước khi công bố.",
                "Số dòng đủ có thể che một khóa thiếu và một khóa lặp.",
            ),
            opt(
                "Giữ S1, gom theo order_id lấy giá trị phân loại đầu tiên, rồi công bố nếu tổng tiền khớp nguồn.",
                "Giá trị đầu tiên chưa có căn cứ nghiệp vụ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "S1 không đáp ứng grain của báo cáo dù tất cả nguồn đều có mặt. Phép join đã làm thay đổi số bản ghi, vì vậy cần sửa quan hệ với bảng phân loại theo quy tắc nghiệp vụ rồi tạo snapshot mới. Kiểm tra số dòng, khóa phân biệt và tổng tiền trên S2 trước khi công bố. Không thể tái sử dụng kết quả audit của S1 cho một ứng viên khác."
        ),
        "tradeoff": vi(
            "Kiểm tra lại tốn thời gian nhưng tránh hợp thức hóa kết quả sai bằng phép gộp tùy tiện."
        ),
        "changes_when": vi(
            "Nếu grain đích là từng phân loại thay vì từng đơn, các quy tắc đối soát phải đổi."
        ),
        "follow_up": vi(
            "Bạn sẽ đối chiếu tập order_id của ứng viên với nguồn bằng hai phép anti join như thế nào?"
        ),
    },
    {
        "id": "sys-dq-awap-race",
        "title": vi("Head ứng viên đổi sau audit"),
        "kind": "single",
        "node": P("audit-write-audit-publish"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Bảo vệ ranh giới kiểm tra và công bố."),
        "tags": ["pattern:audit-write-audit-publish", "tool:iceberg"],
        "prompt": vi(
            "Ứng viên S2 của `daily_revenue` ngày 15/11/2026 đã được audit lúc 06:20, còn `main` ở S0. Một writer khác có thể cập nhật nhánh `audit_1511` thành S3 sau lúc kiểm tra. Nhóm dùng thủ tục `fast_forward` của Iceberg 1.9.0 và có coordinator mà mọi writer tuân thủ. Không được công bố head chưa audit hay ghi đè bản mới được phê duyệt bởi một job khác. Đội chỉ có thể khóa ngắn ở giai đoạn công bố. Bạn thiết kế giao thức nào?"
        ),
        "hints": [
            vi("Thủ tục tiến nhánh lấy head của nhánh nguồn."),
            vi("Kết quả audit gắn với S2, không gắn với tên nhánh."),
            vi("Main cũng có thể thay đổi sau lần kiểm tra."),
        ],
        "options": [
            opt(
                "Khóa riêng nhánh audit khi công bố, kiểm tra head S2 rồi cho phép tiến main từ bất cứ revision hiện hành nào.",
                "Không bảo vệ điều kiện main vẫn là base đã kiểm tra.",
            ),
            opt(
                "Kiểm tra đồng thời S0 và S2 khi lấy khóa, nhả khóa trước khi gọi thủ tục để giảm thời gian tranh chấp.",
                "Khoảng trống giữa kiểm tra và thao tác vẫn cho phép race.",
            ),
            opt(
                "Khóa riêng main khi gọi thủ tục, xác minh main vẫn S0, dùng kết quả audit S2 đã lưu trong ledger.",
                "Nhánh ứng viên có thể đổi thành S3 khi không được bảo vệ.",
            ),
            opt(
                "Giữ khóa phối hợp hai head lúc công bố, xác minh S0 và S2, tiến main hoặc yêu cầu kiểm tra lại.",
                "Đồng bộ hóa cả head và base trong phạm vi công bố.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Kết quả audit mô tả S2, còn fast_forward tham chiếu head của nhánh nguồn. Nếu một writer thay đổi head giữa lúc kiểm tra và công bố, bản nhìn thấy có thể khác bản được duyệt. Coordinator phải ngăn cả thay đổi ở nhánh ứng viên lẫn thay đổi base trong khoảng ngắn này. Khi điều kiện không còn đúng, đánh giá lại thay vì cưỡng ép công bố một revision cũ."
        ),
        "tradeoff": vi("Khóa ngắn tăng phối hợp nhưng không buộc khóa suốt thời gian audit."),
        "changes_when": vi(
            "Nếu nhánh ứng viên bất biến và chỉ có một publisher, giao thức có thể đơn giản hơn."
        ),
        "follow_up": vi(
            "Bạn lưu bằng chứng gì để biết thao tác công bố đã thành công khi client mất phản hồi?"
        ),
        "spoken": vi(
            "Tôi gắn audit với snapshot ID. Trước khi công bố, tôi bảo vệ hai head bằng coordinator. Tôi chỉ tiến main khi cả base lẫn ứng viên còn đúng như lúc kiểm tra. Nếu một head thay đổi, tôi sẽ kiểm tra lại thay vì công bố theo tên nhánh."
        ),
    },
    {
        "id": "sys-dq-ce-null",
        "title": vi("Giá trị thiếu vượt qua CHECK"),
        "kind": "single",
        "node": P("constraints-enforcer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Phân biệt CHECK và nullability."),
        "tags": ["pattern:constraints-enforcer", "tool:postgresql"],
        "prompt": vi(
            "Ở bảng `payment_events` ngày 15/11/2026, PostgreSQL 16 hiện có 5 triệu dòng và 80 dòng lịch sử sai số tiền. Từ 08:00, hai ứng dụng và một job backfill đều phải bị từ chối khi ghi `amount` âm hoặc NULL. Hoàn tiền được lưu ở bảng khác. Đội chỉ có cửa sổ ngắn để thêm CHECK mà chưa thể quét toàn bộ lịch sử, đồng thời không muốn thay đổi dữ liệu cũ khi chưa đối soát. Bạn chọn biểu thức và cách thêm constraint nào?"
        ),
        "hints": [
            vi("Biểu thức so sánh với NULL có thể không cho kết quả false."),
            vi("Cần kiểm soát ghi mới ngay cả khi chưa xác thực lịch sử."),
        ],
        "options": [
            opt(
                "Thêm CHECK amount >= 0 NOT VALID, sau đó xác thực khi hoàn tất việc sửa các dòng lịch sử.",
                "Biểu thức không từ chối NULL.",
            ),
            opt(
                "Thêm CHECK amount IS NOT NULL AND amount >= 0 NOT VALID, xác thực sau khi sửa lịch sử.",
                "Biểu thức chặn cả hai loại lỗi và không yêu cầu quét ngay.",
            ),
            opt(
                "Thêm CHECK amount IS NOT NULL AND amount >= 0 và xác thực toàn bảng ngay trong cửa sổ triển khai.",
                "Quét lịch sử ngay trái giới hạn cửa sổ và có dữ liệu vi phạm.",
            ),
            opt(
                "Thêm CHECK amount IS NOT NULL NOT VALID, giữ kiểm tra số âm ở ứng dụng cho đến lần bảo trì sau.",
                "Job backfill vẫn có thể ghi số âm.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "CHECK trong PostgreSQL không chỉ chấp nhận biểu thức true mà còn chấp nhận kết quả NULL. Điều kiện `amount >= 0` vì thế không đủ để bảo vệ tính bắt buộc. Thêm kiểm tra `IS NOT NULL` khiến giá trị thiếu không hợp lệ. Tùy chọn NOT VALID cho phép hoãn quét lịch sử nhưng vẫn kiểm tra các lần ghi tiếp theo; 80 dòng cũ phải được xử lý riêng."
        ),
        "tradeoff": vi(
            "Giữ constraint tại đích tăng chi phí ghi nhưng bảo vệ nhiều đường ghi cùng lúc."
        ),
        "changes_when": vi(
            "Nếu số âm là refund hợp lệ, cần điều kiện phân loại khác thay vì cấm mọi số âm."
        ),
        "follow_up": vi("Bạn sẽ xử lý lỗi constraint ở job backfill như thế nào?"),
    },
    {
        "id": "sys-dq-ce-history",
        "title": vi("Constraint có mặt nhưng lịch sử còn lỗi"),
        "kind": "single",
        "node": P("constraints-enforcer"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt enforcement và validation."),
        "tags": ["pattern:constraints-enforcer", "tool:postgresql"],
        "prompt": vi(
            "Lúc 08:05 ngày 15/11/2026, DBA thêm `amount_valid` bằng CHECK NOT VALID cho `payment_events`. Kiểm thử một INSERT với số tiền âm bị từ chối, nhưng 80 dòng lịch sử đang chờ đối soát với sổ thanh toán. Chủ dữ liệu cần báo trạng thái riêng cho kiểm soát ghi mới và chứng cứ toàn bộ lịch sử đã sạch. Đội được phép chạy quét bảng lúc 11:00, không được tự gán số tiền thiếu thành 0. Bạn sẽ cập nhật hai trạng thái theo trình tự nào?"
        ),
        "hints": [
            vi("Thử ghi mới không kiểm tra mọi dòng đã tồn tại."),
            vi("Constraint chưa được xác thực toàn bảng."),
            vi("Giá trị sửa cần đến từ sổ nguồn."),
        ],
        "options": [
            opt(
                "Xác thực constraint lúc 11:00 trước khi sửa, nếu lệnh thất bại thì báo lịch sử đạt nhưng ghi chú ngoại lệ.",
                "Lệnh thất bại không phải chứng cứ lịch sử đạt.",
            ),
            opt(
                "Đối soát 80 dòng rồi báo lịch sử đạt ngay, giữ constraint NOT VALID để tránh mọi lượt quét toàn bảng sau đó.",
                "Không có bằng chứng xác thực toàn bộ constraint theo yêu cầu.",
            ),
            opt(
                "Báo cả hai trạng thái khi INSERT thử bị từ chối, giữ 80 dòng trong danh sách công việc sửa riêng.",
                "INSERT thử không chứng minh lịch sử đạt.",
            ),
            opt(
                "Báo đã kiểm soát ghi mới, sửa theo nguồn rồi VALIDATE CONSTRAINT; chỉ sau thành công mới báo lịch sử đạt.",
                "Hai trạng thái có bằng chứng khác nhau.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "NOT VALID có nghĩa là bước kiểm tra các dòng đã tồn tại được hoãn, không phải quy tắc ghi mới bị vô hiệu hóa. Vì vậy kết quả INSERT thử chỉ hỗ trợ trạng thái enforcement. Sửa lịch sử dựa trên sổ nguồn rồi chạy VALIDATE CONSTRAINT để kiểm tra các dòng còn lại. Khi lệnh thành công, mới có bằng chứng toàn bảng đáp ứng quy tắc đã khai báo."
        ),
        "tradeoff": vi("Quét xác thực dùng tài nguyên và khóa, cần đặt lịch phù hợp."),
        "changes_when": vi(
            "Nếu lịch sử được chuyển sang bảng ngoại lệ riêng thì phạm vi xác thực bảng chính sẽ khác."
        ),
        "follow_up": vi(
            "Nếu validation thất bại sau khi đã sửa 80 dòng, bạn điều tra những khả năng nào?"
        ),
    },
    {
        "id": "sys-dq-ce-grain",
        "title": vi("Khóa thanh toán và khóa đơn hàng"),
        "kind": "single",
        "node": P("constraints-enforcer"),
        "level": S,
        "skill": "modeling",
        "minutes": 8,
        "objective": vi("Chọn grain và phạm vi constraint."),
        "tags": ["pattern:constraints-enforcer", "tool:postgresql"],
        "prompt": vi(
            "Trong `payment_events` có 5 triệu dòng ngày 15/11/2026, mỗi đơn có thể thanh toán nhiều lần, nhưng `payment_id` không được lặp. Hai ứng dụng và backfill ghi đồng thời. Kế hoạch mới muốn vừa ngăn identity trùng vừa kiểm tra số tiền không âm hoặc thiếu; số dư tổng theo đơn được đối soát trong báo cáo riêng. PostgreSQL 16 là đích duy nhất, bảng orders đã có khóa chính và chỉ các đơn tồn tại mới được thanh toán. Bạn chọn hợp đồng lưu trữ nào?"
        ),
        "hints": [
            vi("Một order có thể có nhiều payment."),
            vi("Các quy tắc identity và miền giá trị có phạm vi khác nhau."),
            vi("Tổng theo đơn không phải điều kiện trên một dòng."),
        ],
        "options": [
            opt(
                "Dùng payment_id làm khóa chính, khóa ngoại order_id bắt buộc, CHECK số tiền đầy đủ; đối soát tổng riêng.",
                "Bảo vệ đúng grain, quan hệ và miền giá trị.",
            ),
            opt(
                "Dùng order_id làm khóa chính, khóa ngoại đến orders, và CHECK đủ điều kiện số tiền cho mỗi lần ghi.",
                "Khóa chính order_id loại bỏ các lần thanh toán hợp lệ khác.",
            ),
            opt(
                "Dùng payment_id làm khóa chính, CHECK số tiền đầy đủ, lưu order_id bắt buộc và kiểm tra đơn ở job đêm.",
                "Không ngăn ghi payment tham chiếu đơn chưa tồn tại theo hợp đồng.",
            ),
            opt(
                "Dùng khóa chính ghép payment_id và order_id, khóa ngoại bắt buộc, kiểm tra số tiền rồi đối soát tổng riêng.",
                "Khóa ghép vẫn cho phép một payment_id xuất hiện với order_id khác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Grain của bảng là một lần thanh toán, không phải một đơn. Khóa chính payment_id vì vậy bảo vệ đúng identity dù một đơn có nhiều lần thanh toán. Khóa ngoại với order_id bắt buộc bảo vệ quan hệ với orders, còn CHECK bảo vệ miền số tiền tại thời điểm ghi. Tổng tiền theo đơn là quy tắc khác, cần đối soát ở phạm vi tập dòng."
        ),
        "tradeoff": vi(
            "Khóa ngoại và index phục vụ uniqueness tăng công việc ghi và cần quản lý vòng đời dữ liệu tham chiếu."
        ),
        "changes_when": vi(
            "Nếu orders nằm ở hệ thống độc lập, phải thiết kế kiểm soát quan hệ và cửa sổ nhất quán khác."
        ),
        "follow_up": vi(
            "Bạn sẽ tránh tình trạng retry lặp payment_id gây mất dấu sự kiện thế nào?"
        ),
        "spoken": vi(
            "Tôi bắt đầu từ grain của bảng. Tôi dùng payment_id để nhận diện từng lần thanh toán. Order_id là khóa ngoại chứ không phải identity của bản ghi. Tôi giữ đối soát tổng ở một bước riêng vì đó là quy tắc trên nhiều dòng."
        ),
    },
    {
        "id": "sys-dq-sce-direction",
        "title": vi("Reader mới đọc log cũ"),
        "kind": "single",
        "node": P("schema-compatibility-enforcer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Nhận diện hướng schema compatibility."),
        "tags": ["pattern:schema-compatibility-enforcer", "tool:schema-registry"],
        "prompt": vi(
            "Topic `shipment_events` ngày 15/11/2026 giữ 30 ngày sự kiện Avro. Reader V2 thêm trường zone có default UNKNOWN và phải đọc lại record V1 chỉ có shipment_id. Nhóm có thể nâng cấp tất cả consumer trước producer nên không cần reader V1 đọc record mới. Quản lý yêu cầu kiểm tra mọi phiên bản schema đã đăng ký vì log còn lịch sử, nhưng không muốn áp đặt hướng tương thích không cần thiết. Bạn chọn chế độ nào của Confluent Schema Registry?"
        ),
        "hints": [
            vi("Xác định ai đọc dữ liệu của ai."),
            vi("Log có nhiều phiên bản chứ không chỉ hai bản gần nhất."),
        ],
        "options": [
            opt(
                "Dùng FORWARD_TRANSITIVE để kiểm tra reader cũ với writer mới trên mọi phiên bản đã đăng ký.",
                "Hướng kiểm tra ngược với yêu cầu đọc lại.",
            ),
            opt(
                "Dùng BACKWARD_TRANSITIVE để kiểm tra reader mới với mọi writer cũ, nâng cấp consumer trước producer.",
                "Đáp ứng đúng hướng và phạm vi yêu cầu.",
            ),
            opt(
                "Dùng FULL_TRANSITIVE để yêu cầu cả hai hướng cho mọi phiên bản và triển khai hai bên độc lập.",
                "Đáp ứng replay nhưng thêm hướng không cần thiết theo đề.",
            ),
            opt(
                "Dùng BACKWARD để kiểm tra reader mới với writer ngay trước, triển khai consumer trước khi đổi producer.",
                "Hướng đúng nhưng phạm vi chưa bao phủ mọi schema.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Yêu cầu chính là reader mới giải mã các record do writer cũ tạo. Đây là chiều backward. Vì dữ liệu còn nhiều phiên bản trong log, kiểm tra với phiên bản liền trước không đủ; cần phạm vi transitive. FULL_TRANSITIVE cũng bảo vệ đọc lại nhưng áp thêm yêu cầu reader cũ đọc writer mới, điều mà kế hoạch triển khai đã loại bỏ."
        ),
        "tradeoff": vi(
            "Chế độ transitive thu hẹp những thay đổi được phép nhưng bảo vệ phạm vi replay."
        ),
        "changes_when": vi(
            "Nếu không thể nâng cấp consumer trước producer, cần xem xét cả chiều forward."
        ),
        "follow_up": vi(
            "Bạn kiểm tra schema subject của topic có trùng hợp đồng triển khai không bằng cách nào?"
        ),
    },
    {
        "id": "sys-dq-sce-default",
        "title": vi("Bỏ default sau một lần thêm trường"),
        "kind": "single",
        "node": P("schema-compatibility-enforcer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phân tích tương thích không có tính bắc cầu."),
        "tags": ["pattern:schema-compatibility-enforcer", "tool:schema-registry"],
        "prompt": vi(
            "Producer của `shipment_events` đề nghị V3 lúc 08:10 ngày 15/11/2026. V1 chỉ có shipment_id; V2 thêm zone string với default UNKNOWN. V3 giữ zone string nhưng bỏ default. Trong log 30 ngày vẫn có record V1, mọi consumer sẽ dùng reader V3 và không có adapter riêng. Registry hiện dùng BACKWARD mặc định; đội cần đảm bảo reader mới đọc cả lịch sử mà không thay đổi định dạng record cũ. Bạn chọn cách đánh giá và xử lý V3 nào?"
        ),
        "hints": [
            vi("Reader default chỉ dùng khi writer thiếu trường."),
            vi("V2 luôn có zone theo writer schema."),
            vi("V1 vẫn nằm trong phạm vi replay."),
        ],
        "options": [
            opt(
                "Đổi sang FORWARD_TRANSITIVE, bỏ default và dùng reader mới cho tất cả record đã ghi trong log.",
                "Chiều forward không đảm bảo reader mới đọc V1.",
            ),
            opt(
                "Đổi BACKWARD_TRANSITIVE, bỏ default và đăng ký V3 sau khi xác nhận mọi producer hiện tại gửi zone.",
                "Producer hiện tại không thay đổi record V1 đã lưu.",
            ),
            opt(
                "Đổi BACKWARD_TRANSITIVE, giữ reader default và kiểm tra giá trị zone thật ở đường ghi mới.",
                "Giữ khả năng đọc V1 và kiểm soát nghiệp vụ độc lập.",
            ),
            opt(
                "Giữ BACKWARD, chấp nhận V3 vì reader đọc được V2, rồi dùng giá trị UNKNOWN ở ứng dụng sau giải mã.",
                "Giải mã V1 có thể lỗi trước khi ứng dụng xử lý.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "V3 có thể đọc V2 vì writer V2 chứa zone. Nhưng V1 không có trường này, và reader V3 không còn default nên không thể giải mã theo quy tắc đã nêu. Kiểm tra transitive sẽ phát hiện cặp V3 với V1. Giữ default để đọc lịch sử và kiểm tra giá trị zone khi tạo sự kiện mới giải quyết hai mục tiêu mà không sửa log cũ."
        ),
        "tradeoff": vi(
            "Giữ default làm consumer phải xử lý trạng thái chưa biết, nhưng không bịa thông tin lịch sử."
        ),
        "changes_when": vi(
            "Nếu toàn bộ V1 hết retention và không còn replay từ kho khác, có thể đánh giá lại phạm vi hợp đồng."
        ),
        "follow_up": vi("Bạn sẽ test writer V1 với reader mới bằng dữ liệu fixture như thế nào?"),
    },
    {
        "id": "sys-dq-sce-semantics",
        "title": vi("Schema đúng nhưng nghĩa trường đổi"),
        "kind": "single",
        "node": P("schema-compatibility-enforcer"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế kiểm soát ngữ nghĩa bên cạnh structural compatibility."),
        "tags": ["pattern:schema-compatibility-enforcer", "tool:schema-registry"],
        "prompt": vi(
            "Ngày 15/11/2026, producer `shipment_events` vẫn đăng ký zone string theo hợp đồng đã duyệt. Một bản triển khai mới dự định ghi tên kho thay vì mã vùng, trong khi consumer dùng zone để tổng hợp theo danh mục mã vùng đã version hóa. Log giữ 30 ngày và registry BACKWARD_TRANSITIVE vẫn phải được duy trì. Đội không được đổi cách đọc record lịch sử hoặc để giá trị không thuộc danh mục đi vào topic chính. Bạn chọn bổ sung kiểm soát nào?"
        ),
        "hints": [
            vi("Schema string không diễn tả đầy đủ nghĩa của zone."),
            vi("Danh mục vùng có version và phải được tham chiếu đúng."),
            vi("Quy tắc replay vẫn độc lập với validation giá trị."),
        ],
        "options": [
            opt(
                "Giữ BACKWARD_TRANSITIVE, thêm hợp đồng mã vùng theo version và validation trước phát, kiểm thử reader trên các bản lịch sử.",
                "Bảo vệ nghĩa trường và khả năng replay.",
            ),
            opt(
                "Giữ BACKWARD_TRANSITIVE, kiểm tra độ dài và kiểu zone trước phát, rồi dùng bảng mã vùng tại consumer để phân nhóm.",
                "Độ dài không chứng minh giá trị thuộc danh mục đã version hóa.",
            ),
            opt(
                "Giữ BACKWARD_TRANSITIVE, phát record rồi chạy job kiểm tra zone mỗi giờ và yêu cầu producer sửa khi thấy lệch.",
                "Không đáp ứng điều kiện ngăn giá trị sai vào topic chính.",
            ),
            opt(
                "Chuyển FULL_TRANSITIVE, giữ zone string và kiểm thử serialization trên mọi phiên bản trước khi phát sự kiện.",
                "Không phát hiện đổi nghĩa trong cùng kiểu string.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Schema Registry kiểm tra quan hệ giữa các schema, nhưng string có thể chứa cả mã vùng và tên kho. Điều đó không bảo vệ nghĩa mà consumer đang dựa vào. Cần hợp đồng giá trị gắn phiên bản danh mục, kiểm tra trước khi phát và kiểm thử ngữ nghĩa trên dữ liệu đại diện. Vẫn giữ kiểm tra transitive cho khả năng replay vì đây là một ràng buộc độc lập."
        ),
        "tradeoff": vi(
            "Validation danh mục tạo thêm phụ thuộc và cần xác định cách xử lý khi danh mục không sẵn sàng."
        ),
        "changes_when": vi(
            "Nếu tên kho là một trường mới được thỏa thuận, có thể thêm trường riêng thay vì thay đổi nghĩa zone."
        ),
        "follow_up": vi(
            "Bạn quản lý lịch sử version danh mục để replay không đổi kết quả thế nào?"
        ),
        "spoken": vi(
            "Tôi không xem schema hợp lệ là dữ liệu đúng nghiệp vụ. Tôi giữ kiểm tra tương thích để bảo vệ replay. Tôi định nghĩa zone là mã thuộc danh mục có phiên bản và kiểm tra trước khi phát. Tôi cũng kiểm thử dữ liệu lịch sử để tránh thay đổi kết quả khi đọc lại."
        ),
    },
    {
        "id": "sys-dq-sm-expand",
        "title": vi("Đổi biểu diễn số tiền"),
        "kind": "single",
        "node": P("schema-migrator"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Chọn chiến lược chuyển tiếp không phá consumer cũ."),
        "tags": ["pattern:schema-migrator", "tool:postgresql"],
        "prompt": vi(
            "Bảng PostgreSQL `invoices` ngày 15/11/2026 chứa 4 triệu hóa đơn với amount_cents kiểu bigint. Hai consumer cũ không thể đổi truy vấn trước 30/11. Mỗi ngày có 40.000 dòng mới, dữ liệu đã chốt vẫn có thể được hiệu chỉnh. Nhóm cần đưa amount_usd kiểu numeric(14,2) vào hệ thống mà vẫn giữ biểu diễn cent chính xác, không được dừng hai consumer hay dùng số thực dấu phẩy động. Các giá trị đều nằm trong phạm vi kiểu đích. Bạn chọn cách triển khai nào?"
        ),
        "hints": [
            vi("Consumer cũ cần đúng tên và đơn vị."),
            vi("Các dòng mới và dòng hiệu chỉnh đều phải được xử lý."),
        ],
        "options": [
            opt(
                "Thêm amount_usd, backfill toàn bộ trước, chỉ đổi writer ghi cả hai sau khi hoàn tất việc chuyển consumer.",
                "Trong lúc backfill, các cập nhật cột cũ có thể khiến hai biểu diễn lệch.",
            ),
            opt(
                "Đổi tên amount_cents thành amount_usd, chuyển kiểu numeric, rồi cập nhật hai consumer theo lịch đã thống nhất.",
                "Phá truy vấn cũ ngay khi đổi tên và chưa nói rõ chuyển đơn vị.",
            ),
            opt(
                "Thêm amount_usd, giữ writer cũ, refresh cột mới mỗi đêm rồi cho consumer mới đọc từ ngày triển khai.",
                "Không giữ hai biểu diễn nhất quán khi có hiệu chỉnh trong ngày.",
            ),
            opt(
                "Thêm amount_usd, đổi mọi writer ghi cả hai theo công thức chính xác, backfill rồi chuyển consumer từng bước.",
                "Giữ hợp đồng cũ và xây dựng hợp đồng mới song song.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Giữ cột cent cho phép consumer cũ tiếp tục hoạt động. Cột mới phải được duy trì từ cùng giá trị nguồn trong một transaction trước khi lịch sử được chuyển, vì các hóa đơn có thể sửa trong lúc backfill. Sau khi đối soát và consumer sẵn sàng, mới chuyển cách đọc. Đổi tên ngay không tạo khoảng chuyển tiếp và có thể phá cả tên lẫn ý nghĩa trường."
        ),
        "tradeoff": vi("Hai biểu diễn tạm thời tăng dung lượng và chi phí duy trì bất biến."),
        "changes_when": vi(
            "Nếu tất cả ứng dụng đồng ý dừng để chuyển đổi đồng bộ, migration trực tiếp có thể hợp lý hơn."
        ),
        "follow_up": vi("Bạn kiểm tra giới hạn numeric(14,2) trước khi chuyển bằng cách nào?"),
    },
    {
        "id": "sys-dq-sm-race",
        "title": vi("Backfill gặp chỉnh sửa hóa đơn"),
        "kind": "single",
        "node": P("schema-migrator"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Tránh ghi đè giá trị mới bằng dữ liệu đã đọc trước."),
        "tags": ["pattern:schema-migrator", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, backfill của invoices đang chuyển 4 triệu dòng từ amount_cents sang amount_usd. Mọi writer đã cập nhật cả hai trong một transaction, kể cả khi chỉnh hóa đơn. Một worker đọc invoice 123 có 12.345 cent rồi đợi ghi; trong khoảng đó writer sửa thành 12.500 cent. Cột mới có thể đã được writer điền. Hệ thống không cho dừng cập nhật trong lúc backfill và chỉ cho dùng transaction ngắn. Bạn chọn cách cập nhật các dòng lịch sử nào?"
        ),
        "hints": [
            vi("Bản đọc cũ của worker có thể không còn đúng."),
            vi("Writer đã bảo vệ cả hai cột trong cùng transaction."),
            vi("Backfill chỉ cần điền những dòng chưa chuyển."),
        ],
        "options": [
            opt(
                "Đọc từng khoảng dưới transaction REPEATABLE READ, giữ số USD trong staging rồi ghi trong transaction khác lúc hết khoảng.",
                "Snapshot đọc không bảo vệ lần ghi sau ở transaction khác.",
            ),
            opt(
                "Đọc từng khoảng vào staging, chuyển sang USD từ snapshot cũ, ghi cột mới theo khóa hóa đơn bất kể trạng thái hiện tại.",
                "Có thể ghi đè biểu diễn USD mới bằng giá trị cũ.",
            ),
            opt(
                "Cập nhật từng khoảng từ amount_cents ngay trong UPDATE, chỉ điền dòng amount_usd còn NULL, rồi đối soát.",
                "Không dùng giá trị cents đọc trước và tránh ghi đè dòng đã chuyển.",
            ),
            opt(
                "Cập nhật amount_usd từ giá trị đã tính sẵn, chỉ ghi nếu bản staging có đúng invoice_id và ngày nghiệp vụ.",
                "Khớp identity không chứng minh giá trị cent chưa bị sửa.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Worker có thể đọc 12.345 cent nhưng writer đã sửa hóa đơn thành 12.500 cent và điền cả hai cột. Ghi kết quả đã tính từ staging sẽ làm hai biểu diễn lệch. UPDATE dẫn xuất trực tiếp từ giá trị trong dòng hiện hành và chỉ xử lý dòng chưa điền giảm nguy cơ này với các writer tuân thủ cùng hợp đồng. Sau đó vẫn cần đối soát."
        ),
        "tradeoff": vi(
            "Cập nhật theo khoảng giảm thời gian giữ khóa nhưng tạo thêm công việc quản lý tiến độ."
        ),
        "changes_when": vi(
            "Nếu cột cũ bất biến trong toàn bộ migration, backfill từ snapshot cố định có thể đơn giản hơn."
        ),
        "follow_up": vi(
            "Bạn xử lý retry một khoảng khi transaction đã commit nhưng worker mất phản hồi ra sao?"
        ),
    },
    {
        "id": "sys-dq-sm-contract",
        "title": vi("Ngày hết hạn không phải bằng chứng"),
        "kind": "single",
        "node": P("schema-migrator"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế điều kiện rút bỏ hợp đồng cũ."),
        "tags": ["pattern:schema-migrator", "tool:postgresql"],
        "prompt": vi(
            "Ngày 30/11/2026, `invoices` đã backfill 4 triệu dòng, mọi writer cập nhật amount_cents và amount_usd cùng transaction. Đối soát không thấy sai lệch. Một consumer đã chuyển sang USD, consumer thứ hai chưa xác nhận; tác vụ replay của nó có thể vẫn đọc cent. Nhóm muốn bỏ amount_cents để giảm chi phí nhưng hợp đồng không cho gián đoạn consumer cũ và không có cửa sổ bảo trì bắt buộc. Bạn chọn điều kiện nào để quyết định bỏ cột?"
        ),
        "hints": [
            vi("Đối soát dữ liệu và xác nhận consumer là hai việc khác nhau."),
            vi("Replay có thể dùng truy vấn cũ dù chạy không thường xuyên."),
            vi("Ngày kế hoạch không thay thế chứng cứ sử dụng."),
        ],
        "options": [
            opt(
                "Bỏ cột ngày 30/11 sau khi đối soát, giữ bản backup để khôi phục nếu consumer cũ báo lỗi.",
                "Khôi phục sau lỗi không đáp ứng yêu cầu không gián đoạn.",
            ),
            opt(
                "Giữ cả hai cho đến khi xác nhận consumer, replay và rollback trong phạm vi, sau đó lập lịch DDL rút bỏ.",
                "Đặt điều kiện retirement theo bằng chứng và phạm vi.",
            ),
            opt(
                "Giữ cột đến khi cả hai ứng dụng trực tuyến xác nhận, rồi bỏ ngay mà không đánh giá tác vụ replay.",
                "Bỏ sót một đường đọc thuộc hợp đồng.",
            ),
            opt(
                "Giữ cột đến khi không có lượt đọc trong bảy ngày, rồi bỏ dù chưa có xác nhận của consumer theo lịch tháng.",
                "Cửa sổ quan sát ngắn có thể bỏ sót tác vụ hiếm.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Backfill và đối soát thành công chỉ chứng minh biểu diễn mới có dữ liệu đúng theo quy tắc đã kiểm tra. Chúng không chứng minh mọi đường đọc đã chuyển. Consumer chưa xác nhận và tác vụ replay có thể thất bại nếu cột cũ biến mất. Vì vậy cần duy trì hợp đồng cũ đến khi kiểm tra các đường đọc, điều kiện rollback và lên lịch DDL phù hợp."
        ),
        "tradeoff": vi(
            "Kéo dài thời gian chuyển tiếp tăng chi phí nhưng hạn chế phá hợp đồng đang sử dụng."
        ),
        "changes_when": vi(
            "Nếu chủ sở hữu chấp thuận kết thúc hỗ trợ phiên bản cũ theo một hợp đồng mới, điều kiện retirement sẽ khác."
        ),
        "follow_up": vi(
            "Bạn dùng lineage, log truy vấn và xác nhận của owner như ba nguồn bằng chứng ra sao?"
        ),
        "spoken": vi(
            "Tôi tách hoàn thành backfill khỏi hoàn thành migration. Ngày 30/11 là mốc kế hoạch. Tôi xác nhận từng consumer và tác vụ replay đã chuyển trước khi bỏ cột. Nếu chưa đủ bằng chứng, tôi giữ hai biểu diễn và điều chỉnh lịch thu hẹp."
        ),
    },
    {
        "id": "sys-dq-off-segment",
        "title": vi("Tỷ lệ tổng thấp nhưng một kênh lỗi"),
        "kind": "single",
        "node": P("offline-observer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Tính và diễn giải metric theo phân đoạn."),
        "tags": ["pattern:offline-observer", "tool:postgresql"],
        "prompt": vi(
            "Bảng `customer_shipments` ngày 15/11/2026 có 190.000 dòng web với 1.900 zone NULL và 10.000 dòng partner với 2.000 zone NULL. Tỷ lệ tổng 1,95% chưa vượt ngưỡng 3%, nhưng baseline partner là 2% và nhóm cần phát hiện sai lệch của từng kênh trước 08:00 hôm sau. NULL được phép theo hợp đồng, job chính không được chặn công bố. Hệ thống có thể chạy profiling độc lập lúc 02:00. Bạn chọn metric và cách cảnh báo nào?"
        ),
        "hints": [
            vi("Hai kênh có mẫu số khác nhau."),
            vi("Một ngưỡng tổng không phản ánh tất cả phân đoạn."),
        ],
        "options": [
            opt(
                "Tách tỷ lệ kênh, chặn công bố khi bất kỳ kênh nào vượt baseline và yêu cầu upstream sửa trước khi đọc.",
                "Trái hợp đồng không chặn dữ liệu có NULL.",
            ),
            opt(
                "Lưu tử số và mẫu số từng kênh, so baseline riêng, cảnh báo partner qua job độc lập ngoài publication.",
                "Phát hiện đúng phân đoạn mà không chặn công bố.",
            ),
            opt(
                "Tính trung bình tỷ lệ hai kênh, dùng ngưỡng tổng 3% rồi cảnh báo chung nếu trung bình vượt ngưỡng.",
                "Trung bình không trọng số không phải tỷ lệ tổng và không chỉ rõ kênh.",
            ),
            opt(
                "Giữ tỷ lệ tổng có trọng số và cảnh báo khi vượt 3%, lưu số dòng từng kênh để phân tích thủ công sau.",
                "Bỏ sót hồi quy partner theo yêu cầu phát hiện tự động.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tỷ lệ web là 1% còn partner là 20%, nhưng tỷ lệ tổng thấp do web chiếm phần lớn số dòng. So sánh theo kênh với baseline phù hợp làm lộ hồi quy partner mà ngưỡng tổng bỏ qua. Lưu tử số và mẫu số giúp kiểm tra lại kết quả. Vì NULL vẫn được phép, cảnh báo không cần biến thành điều kiện chặn công bố."
        ),
        "tradeoff": vi(
            "Tách metric theo kênh tăng số chuỗi cần quản lý nhưng giúp phát hiện hồi quy cục bộ."
        ),
        "changes_when": vi(
            "Nếu quy tắc partner trở thành điều kiện bắt buộc, cần bổ sung gate thay vì chỉ cảnh báo."
        ),
        "follow_up": vi("Bạn cảnh báo thế nào nếu kênh chỉ có hai dòng và một dòng NULL?"),
    },
    {
        "id": "sys-dq-off-snapshot",
        "title": vi("Metric thuộc revision nào"),
        "kind": "single",
        "node": P("offline-observer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Định danh tập dữ liệu và bảo vệ tính nhất quán."),
        "tags": ["pattern:offline-observer", "tool:postgresql"],
        "prompt": vi(
            "Job profiling lúc 02:00 ngày 16/11/2026 đo 200.000 dòng customer_shipments ngày 15/11, revision 7. Lúc 02:05 upstream công bố correction revision 8. Hai revision được giữ bất biến, bảng chứa cả hai và người đọc muốn so sánh metric trước và sau correction. Nhóm hiện chạy hai SELECT tách biệt để lấy tổng dòng và số NULL theo revision mới nhất. Không được trộn hai revision vào cùng tỷ lệ, dù database vẫn đang phục vụ ghi. Bạn chọn cách đọc và lưu metric nào?"
        ),
        "hints": [
            vi("Revision 7 vẫn tồn tại sau khi revision 8 công bố."),
            vi("Hai SELECT dùng latest có thể chọn khác revision."),
            vi("Metric cũ vẫn có ý nghĩa nếu giữ định danh nguồn."),
        ],
        "options": [
            opt(
                "Dùng REPEATABLE READ cho hai số đếm trên latest, lưu metric chỉ theo ngày để dashboard lấy lần đo gần nhất.",
                "Snapshot nhất quán nhưng mất định danh revision theo yêu cầu so sánh.",
            ),
            opt(
                "Dùng hai SELECT với latest trong READ COMMITTED, lưu metric theo ngày và ghi thời gian hoàn tất để phân biệt.",
                "Có thể trộn revision 7 với 8 giữa hai statement.",
            ),
            opt(
                "Chốt revision 7 cho tổng dòng, dùng revision 8 cho số NULL để metric phản ánh correction mới nhất.",
                "Tử số và mẫu số không cùng tập dữ liệu.",
            ),
            opt(
                "Chốt revision 7 cho cả hai số đếm, lưu metric với revision 7; đo revision 8 riêng khi cần so sánh.",
                "Tử và mẫu cùng phạm vi; hai revision được phân biệt.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Một tỷ lệ chỉ có nghĩa khi tử số và mẫu số mô tả cùng tập dòng. Chốt revision 7 cho lần đo loại bỏ sự phụ thuộc vào thời điểm revision 8 được công bố. Lưu identity của bản đo giữ được giá trị lịch sử và cho phép đo revision 8 riêng. Chỉ lưu ngày hoặc thời gian hoàn tất không đủ để chứng minh dữ liệu nào đã được kiểm tra."
        ),
        "tradeoff": vi("Giữ revision và metric lịch sử cần thêm retention và metadata."),
        "changes_when": vi(
            "Nếu bảng chỉ cập nhật tại chỗ, cần cơ chế đọc nhất quán và ghi lại bằng chứng phù hợp."
        ),
        "follow_up": vi("Bạn thiết kế khóa duy nhất cho metric gồm những thuộc tính nào?"),
    },
    {
        "id": "sys-dq-off-missing",
        "title": vi("Kênh vắng và observer trễ"),
        "kind": "single",
        "node": P("offline-observer"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Phân biệt thiếu quan sát với tỷ lệ bằng không."),
        "tags": ["pattern:offline-observer", "tool:postgresql"],
        "prompt": vi(
            "Ngày 16/11/2026, job quan sát customer_shipments revision 7 phải hoàn tất trước 08:00. Dashboard chất lượng nhận một metric web nhưng không có metric partner, trong khi partner là kênh dự kiến và thường có 10.000 dòng. Có thể nguồn thực sự không có dòng, hoặc job chưa hoàn thành; dữ liệu chính vẫn phải được công bố dù NULL hợp lệ. Nhóm muốn người vận hành phân biệt hai trạng thái này và giữ lịch sử correction. Bạn chọn cách biểu diễn và cảnh báo nào?"
        ),
        "hints": [
            vi("Không có nhóm trong kết quả GROUP BY không đồng nghĩa tỷ lệ bằng 0."),
            vi("Trạng thái chạy observer là bằng chứng riêng."),
            vi("Tập kênh dự kiến không phụ thuộc số dòng đo được."),
        ],
        "options": [
            opt(
                "Đối chiếu danh sách kênh dự kiến, ghi no_data hoặc missing_observation theo bằng chứng, cảnh báo trễ và giữ revision.",
                "Tách không có dữ liệu khỏi không có kết quả đo.",
            ),
            opt(
                "Giữ metric partner của ngày trước kèm nhãn thời gian, coi lần đo hiện tại đạt nếu web nằm dưới ngưỡng.",
                "Dùng dữ liệu cũ để kết luận hiện tại dù chưa đo partner.",
            ),
            opt(
                "Chờ partner có dữ liệu mới rồi chạy lại observer; dừng công bố bảng chính đến khi hai metric đầy đủ.",
                "Trái yêu cầu đường công bố độc lập.",
            ),
            opt(
                "Điền 0% cho partner khi thiếu metric, gửi cảnh báo riêng nếu job không thành công trước 08:00.",
                "Gán tỷ lệ 0% cho mẫu số chưa biết hoặc bằng 0.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Kênh không xuất hiện trong kết quả có thể do không có dòng hoặc chưa có phép đo. Hai trạng thái cần bằng chứng khác nhau và đều không cho phép suy ra tỷ lệ NULL bằng 0. Đối chiếu danh sách kênh dự kiến, kết quả đọc và trạng thái chạy để ghi đúng trạng thái. Giữ revision giúp tránh dùng metric cũ để kết luận về bản correction."
        ),
        "tradeoff": vi(
            "Trạng thái rõ ràng làm dashboard phức tạp hơn nhưng giảm cảnh báo sai và sự yên tâm giả."
        ),
        "changes_when": vi(
            "Nếu không có danh sách kênh dự kiến, cần một hợp đồng coverage trước khi phân biệt kênh vắng."
        ),
        "follow_up": vi("Bạn đặt SLO về độ mới của chính metric như thế nào?"),
        "spoken": vi(
            "Tôi không mặc định một metric vắng là bằng không. Tôi đối chiếu danh sách kênh phải có và trạng thái chạy. Nếu mẫu số bằng không, tôi ghi không có dữ liệu; nếu chưa đo, tôi ghi thiếu quan sát. Tôi theo dõi cả revision lẫn hạn hoàn tất của job."
        ),
    },
    {
        "id": "sys-dq-on-place",
        "title": vi("Đo tại đúng vị trí"),
        "kind": "single",
        "node": P("online-observer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Xác định mẫu số tại điểm quan sát streaming."),
        "tags": ["pattern:online-observer", "tool:spark"],
        "prompt": vi(
            "Pipeline Spark 3.5.6 parcel_scans ngày 15/11/2026 tạo batch B42 gồm 60.000 dòng sau transform, có 3.000 hub_code NULL. Một số bản ghi khác đã bị loại trước transform vì không đọc được. Đội vận hành yêu cầu tỷ lệ thiếu mã hub trên tập đi vào sink, cảnh báo trong hai phút sau khi batch hoàn tất và không đọc lại lịch sử. Scan thiếu hub vẫn hợp lệ, không được chặn ghi chỉ vì tỷ lệ vượt 2%. Bạn chọn cách đo nào?"
        ),
        "hints": [
            vi("Mẫu số được định nghĩa là tập sau transform."),
            vi("Chỉ số cần có ngay sau khi batch hoàn tất."),
        ],
        "options": [
            opt(
                "Đặt phép đo trước bước loại bản ghi, đếm NULL trên toàn bộ input rồi cảnh báo theo tỷ lệ đã tính.",
                "Mẫu số không đúng tập đi vào sink.",
            ),
            opt(
                "Gắn aggregate sau transform, kiểm tra ngưỡng 2% và chặn toàn bộ batch nếu tỷ lệ vượt giới hạn.",
                "Biến cảnh báo thành gate trái hợp đồng cho phép NULL.",
            ),
            opt(
                "Gắn aggregate quan sát sau transform, dùng DataFrame đó cho sink và thu metric theo epoch hoàn tất.",
                "Đo đúng phạm vi mà không bắt buộc đọc lại toàn bộ kho.",
            ),
            opt(
                "Đọc lại bảng sink vào cuối ngày, đếm số NULL theo giờ và phát cảnh báo khi vượt ngưỡng.",
                "Không đáp ứng hạn phát hiện hai phút.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "B42 cần được đo trên 60.000 dòng đi vào sink chứ không phải dữ liệu thô trước khi loại lỗi. Đặt observation sau transform tạo đúng mẫu số, còn số NULL là tử số. Spark báo metric ở điểm hoàn tất epoch khi DataFrame quan sát thực sự được sử dụng. Tỷ lệ 5% cần cảnh báo, nhưng không tự biến thành điều kiện chặn ghi."
        ),
        "tradeoff": vi(
            "Đo trực tiếp thêm công việc vào query nhưng đáp ứng thời gian phát hiện tốt hơn job cuối ngày."
        ),
        "changes_when": vi(
            "Nếu chỉ cần phân tích xu hướng theo ngày, có thể tách phép đo sang job độc lập."
        ),
        "follow_up": vi("Bạn đo chất lượng input bị loại bằng metric bổ sung nào?"),
    },
    {
        "id": "sys-dq-on-identity",
        "title": vi("Metric B42 bị gửi lại"),
        "kind": "single",
        "node": P("online-observer"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Thiết kế khóa metric idempotent."),
        "tags": ["pattern:online-observer", "tool:spark"],
        "prompt": vi(
            "Sau khi batch B42 của parcel_scans ngày 15/11/2026 hoàn tất lúc 10:01, collector nhận 60.000 dòng và 3.000 NULL hai lần do retry đường gửi metric. Một pipeline có thể khởi tạo lại từ checkpoint mới trong tương lai, nên batch number có thể được sử dụng lại ở thế hệ khác. Dashboard cần giữ lịch sử từng batch, không cộng trùng, và phân biệt những lần đo có phạm vi khác nhau. Không được suy ra metric đã commit chỉ từ kết quả ghi sink. Bạn chọn identity và thao tác ghi nào?"
        ),
        "hints": [
            vi("Hai lần gửi cùng identity mô tả cùng phép đo."),
            vi("Batch number không tự xác định toàn bộ đời pipeline."),
            vi("Collector là ranh giới ghi riêng."),
        ],
        "options": [
            opt(
                "Dùng query identity, batch number và thời điểm collector nhận làm khóa, lưu từng lần gửi để đối soát.",
                "Thời điểm nhận khác nhau khiến retry thành một bản mới.",
            ),
            opt(
                "Dùng batch number và ngày làm khóa, upsert số đếm khi nhận lại, không cần lưu thế hệ checkpoint.",
                "Có thể gộp hai lần chạy khác thế hệ cùng ngày.",
            ),
            opt(
                "Dùng pipeline generation và batch number làm khóa, cộng số dòng vào tổng của batch mỗi lần nhận metric.",
                "Khóa đúng nhưng thao tác cộng vẫn làm tăng số đếm khi retry.",
            ),
            opt(
                "Dùng generation, query, batch và điểm đo làm khóa, upsert hoặc phát hiện xung đột khi gửi lại.",
                "Phân biệt phạm vi và tránh cộng lặp phép đo.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "B42 được gửi lại là cùng phép đo, nên cộng thêm sẽ làm số dòng và số NULL bị nhân đôi. Batch number đơn lẻ không bảo vệ trường hợp pipeline đổi checkpoint hoặc phạm vi quan sát. Cần identity ổn định theo thế hệ và điểm đo, cùng thao tác ghi idempotent. Nếu số đếm khác cho cùng identity, đó là xung đột cần điều tra chứ không nên cộng."
        ),
        "tradeoff": vi("Khóa và xử lý xung đột làm collector phức tạp hơn nhưng bảo vệ lịch sử."),
        "changes_when": vi(
            "Nếu metric chỉ dùng để cảnh báo tức thời không giữ lịch sử, vẫn cần kiểm soát cảnh báo lặp phù hợp."
        ),
        "follow_up": vi("Bạn xác định khi nào cần cấp generation mới cho pipeline như thế nào?"),
    },
    {
        "id": "sys-dq-on-deadline",
        "title": vi("Sink đã ghi nhưng metric chưa đến"),
        "kind": "single",
        "node": P("online-observer"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Thiết kế đường cảnh báo có hạn phát hiện."),
        "tags": ["pattern:online-observer", "tool:spark"],
        "prompt": vi(
            "Batch B42 của parcel_scans ngày 15/11/2026 hoàn tất lúc 10:01 với tỷ lệ thiếu hub_code 5%. Đến 10:03 collector chưa nhận metric; sink đã báo ghi thành công. Hợp đồng yêu cầu phát hiện trong hai phút sau khi batch xong, không chặn ghi chính vì hub NULL hợp lệ và không đọc toàn bộ kho mỗi phút. Nhóm có thể thu query progress và chạy đối soát có phạm vi batch khi thiếu metric. Bạn chọn cách thiết kế trạng thái và phục hồi nào?"
        ),
        "hints": [
            vi("Sink và collector có ranh giới commit riêng."),
            vi("Thiếu metric cũng là sự cố về hạn phát hiện."),
            vi("Đối soát cần cùng phạm vi quan sát B42."),
        ],
        "options": [
            opt(
                "Giữ đường ghi chính, cảnh báo thiếu B42 khi hết hạn, đối soát đúng phạm vi và lưu lại metric theo identity.",
                "Đáp ứng độc lập publication và nhận diện thiếu bằng chứng.",
            ),
            opt(
                "Đưa xác nhận từ collector thành điều kiện bắt buộc trước ghi sink, retry cả batch nếu metric chưa được xác nhận.",
                "Thêm coupling và chặn ghi chính trái hợp đồng.",
            ),
            opt(
                "Giữ đường ghi chính, suy ra metric đạt khi sink thành công, đối soát B42 nếu dashboard nhận khiếu nại.",
                "Sink không chứng minh chất lượng hoặc metric delivery.",
            ),
            opt(
                "Giữ collector ngoài luồng ghi, đợi job profiling cuối ngày để bù B42 và chỉ cảnh báo khi kết quả thực sự xấu.",
                "Không đáp ứng thời hạn phát hiện sự cố quan sát.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Thành công của sink không chứng minh callback hay collector đã lưu phép đo. Khi B42 không đến trong hạn, phải báo thiếu quan sát thay vì kết luận chất lượng tốt. Đối soát theo phạm vi đúng với điểm đo và ghi theo identity có thể phục hồi bằng chứng nếu dữ liệu còn đủ. Đường chính vẫn hoạt động, còn sự cố metric được theo dõi độc lập."
        ),
        "tradeoff": vi(
            "Đường phục hồi có chi phí nhưng tránh đánh đổi độ mới dữ liệu lấy sự sẵn sàng của collector."
        ),
        "changes_when": vi(
            "Nếu metric là điều kiện bắt buộc trước công bố, cần thiết kế gate và chính sách khi metric thiếu."
        ),
        "follow_up": vi("Bạn lưu thông tin nào để đối soát B42 mà không đọc toàn bộ lịch sử?"),
        "spoken": vi(
            "Tôi tách trạng thái sink khỏi trạng thái quan sát. Nếu hết hai phút chưa có B42, tôi báo thiếu bằng chứng. Tôi giữ identity để đối soát lại đúng phạm vi batch và tránh cộng lặp. Vì hợp đồng cho phép hub NULL, tôi không chặn ghi chỉ vì collector đang lỗi."
        ),
    },
    {
        "id": "sys-dq-mixed-contracts",
        "title": vi("Ba loại bảo đảm chất lượng"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("Phân biệt cấu trúc, enforcement và quan sát."),
        "tags": ["pattern:data-quality", "tool:postgresql"],
        "prompt": vi(
            "Trong đợt rà soát ngày 15/11/2026, đội có ba pipeline: payment_events cần chặn số tiền thiếu, shipment_events phải replay mọi schema còn giữ và customer_shipments chỉ cần phát hiện tỷ lệ zone NULL theo kênh trước 08:00 hôm sau. Các hệ thống tương ứng là PostgreSQL 16, Avro với Confluent Registry và job profiling độc lập. Không được chặn publication của customer_shipments chỉ vì NULL hợp lệ. Những quyết định nào đáp ứng đúng phạm vi bảo đảm của từng pipeline?"
        ),
        "hints": [
            vi("Xác định quy tắc nào phải từ chối lúc ghi."),
            vi("Replay kiểm tra hướng và phạm vi schema."),
            vi("Quan sát không mặc nhiên là gate."),
        ],
        "options": [
            opt(
                "Đặt CHECK có điều kiện không NULL và miền số tiền tại bảng payment_events cho mọi đường ghi thông thường.",
                "Bảo vệ bất biến đúng phạm vi.",
            ),
            opt(
                "Giữ BACKWARD mặc định để bảo đảm reader mới đọc mọi phiên bản còn trong log shipment_events.",
                "Không kiểm tra toàn bộ lịch sử.",
            ),
            opt(
                "Đặt BACKWARD_TRANSITIVE theo subject shipment_events nếu chỉ cần reader mới đọc toàn bộ lịch sử đã đăng ký.",
                "Bảo vệ đúng phạm vi replay đã nêu.",
            ),
            opt(
                "Lưu tỷ lệ NULL theo từng kênh và revision qua job riêng, cảnh báo trước hạn mà không chặn công bố.",
                "Đáp ứng hợp đồng quan sát của bảng.",
            ),
            opt(
                "Chặn công bố customer_shipments nếu tỷ lệ NULL của bất kỳ kênh nào vượt baseline sau khi profiling.",
                "Không phù hợp yêu cầu không chặn publication.",
            ),
        ],
        "correct": [0, 2, 3],
        "explain": vi(
            "Ba pipeline có yêu cầu khác nhau. Payment cần constraint tại ranh giới ghi; shipment cần kiểm tra reader mới trên mọi writer cũ thuộc hợp đồng; customer_shipments cần metric phân đoạn để phát hiện hồi quy mà không chặn dữ liệu hợp lệ. Không thể dùng cùng một trạng thái chất lượng cho cả ba. Chọn cơ chế theo đối tượng kiểm tra, phạm vi dữ liệu và hậu quả khi vi phạm."
        ),
        "tradeoff": vi(
            "Kết hợp nhiều lớp kiểm soát tăng vận hành nhưng tránh kỳ vọng sai về một cơ chế duy nhất."
        ),
        "changes_when": vi(
            "Nếu một metric chuyển thành điều kiện bắt buộc, phải bổ sung enforcement phù hợp."
        ),
        "follow_up": vi(
            "Bạn xây dựng dashboard phân biệt trạng thái enforcement và observation ra sao?"
        ),
    },
    {
        "id": "sys-dq-case",
        "title": vi("Bảo vệ báo cáo và hợp đồng sự kiện"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "reliability",
        "minutes": 25,
        "objective": vi("Thiết kế nhiều lớp chất lượng có phạm vi và ranh giới công bố độc lập."),
        "tags": [
            "pattern:data-quality",
            "pattern:audit-write-audit-publish",
            "pattern:constraints-enforcer",
            "pattern:schema-compatibility-enforcer",
            "pattern:schema-migrator",
            "pattern:online-observer",
            "tool:iceberg",
            "tool:postgresql",
            "tool:spark",
            "tool:schema-registry",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nhóm bán lẻ cần chốt daily_revenue từ bốn vùng với 100.000 đơn, đồng thời bảo vệ payment_events và khả năng replay của shipment_events. Một thay đổi biểu diễn số tiền đang chuyển tiếp trong invoices, còn parcel_scans cần cảnh báo tỷ lệ thiếu hub trong hai phút nhưng không chặn ghi. Các nhóm sở hữu pipeline độc lập; không có transaction chung xuyên hệ thống. Budget chỉ cho phép kiểm tra theo phạm vi cần thiết. Bạn thiết kế các ranh giới kiểm soát và bằng chứng nào?"
        ),
        "hints": [
            vi("Mỗi ràng buộc có một đối tượng kiểm tra riêng."),
            vi("Phân biệt snapshot công bố, ghi mới và dữ liệu lịch sử."),
            vi("Metric chậm không nhất thiết làm dữ liệu sai."),
        ],
        "requirements": [
            [vi("Báo cáo"), vi("Bốn vùng, 100.000 đơn; không công bố ứng viên chưa audit")],
            [vi("Thanh toán"), vi("Chặn NULL và âm; 80 dòng cũ cần đối soát")],
            [vi("Schema"), vi("Reader mới replay V1 và V2")],
            [vi("Migration"), vi("Giữ consumer cent đến khi xác nhận")],
            [vi("Cảnh báo"), vi("Trong hai phút sau batch; không chặn ghi")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Ranh giới công bố"),
                "points": 20,
                "prompt": vi(
                    "West đến lúc 06:10 và ứng viên S1 có 100.500 dòng do join nhân 500 đơn. Main S0 vẫn là bản được phép đọc. Nhóm có coordinator kiểm soát mọi writer của hai nhánh; phải công bố đúng snapshot đã kiểm tra và không được ghi đè main mới hơn. Bản sửa S2 cần đủ 100.000 khóa và khớp tổng nguồn. Kết quả audit phải gắn với revision. Bạn chọn giao thức công bố nào?"
                ),
                "options": [
                    opt(
                        "Sửa join, kiểm tra S2 đủ 100.000 dòng, bảo vệ hai head rồi tiến main khi snapshot khớp.",
                        "Chưa kiểm tra grain và tổng theo yêu cầu.",
                    ),
                    opt(
                        "Sửa join, kiểm tra S2 theo ledger, khóa hai head và xác nhận snapshot trước khi tiến main.",
                        "Kiểm tra ứng viên và ranh giới publication đúng phạm vi.",
                    ),
                    opt(
                        "Sửa join, kiểm tra S2 theo ledger, bảo vệ main và tiến từ head nhánh audit hiện có.",
                        "Nhánh audit có thể đổi sau khi kiểm tra.",
                    ),
                    opt(
                        "Sửa join, kiểm tra S2 theo ledger, xác minh hai head rồi nhả khóa trước khi tiến main.",
                        "Có khoảng trống cho writer thay đổi head.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Kiểm soát ghi"),
                "points": 20,
                "prompt": vi(
                    "Bảng payment_events có 5 triệu dòng, trong đó 80 dòng sai số tiền. Hai ứng dụng và backfill cùng ghi; từ 08:00 phải chặn NULL và số âm. Cửa sổ DDL ngắn, việc quét toàn bảng chỉ được phép lúc 11:00. Lịch sử phải được sửa theo sổ nguồn, không được điền 0 tùy ý. Chủ dữ liệu yêu cầu trạng thái xác thực lịch sử riêng. Bạn chọn kế hoạch enforcement và validation nào?"
                ),
                "options": [
                    opt(
                        "Thêm CHECK không NULL và không âm, quét toàn bộ ngay lúc 08:00, sửa lỗi nếu constraint chưa tạo được.",
                        "Vượt cửa sổ và không kiểm soát ghi ngay nếu DDL thất bại.",
                    ),
                    opt(
                        "Thêm CHECK không âm NOT VALID, xác thực lịch sử sau 11:00, giữ kiểm tra NULL ở ứng dụng chính.",
                        "Các đường ghi khác vẫn có thể đưa NULL vào.",
                    ),
                    opt(
                        "Thêm CHECK đầy đủ NOT VALID, báo lịch sử đạt ngay, điều tra các dòng sai trong job đối soát định kỳ.",
                        "Chưa có bằng chứng toàn bảng đáp ứng constraint.",
                    ),
                    opt(
                        "Thêm CHECK đầy đủ NOT VALID, đối soát dòng lịch sử rồi VALIDATE trong cửa sổ quét đã định.",
                        "Bảo vệ ghi mới và xác thực lịch sử theo giai đoạn.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Khả năng replay"),
                "points": 20,
                "prompt": vi(
                    "Topic shipment_events còn V1 chỉ có shipment_id và V2 thêm zone string với default UNKNOWN. Producer muốn bỏ default trong V3 để yêu cầu mã vùng thật. Các reader sẽ nâng cấp trước producer, nhưng phải đọc mọi phiên bản cũ, không có adapter lịch sử và không muốn áp thêm chiều forward. Nhóm cũng cần chặn zone không thuộc danh mục khi tạo record mới. Bạn chọn chính sách nào?"
                ),
                "options": [
                    opt(
                        "Đặt BACKWARD_TRANSITIVE, giữ reader default và kiểm tra mã vùng thật trước khi phát record mới.",
                        "Bảo vệ lịch sử và ngữ nghĩa theo hai lớp.",
                    ),
                    opt(
                        "Đặt BACKWARD_TRANSITIVE, giữ default và chỉ kiểm thử schema đã đăng ký trước khi cho phép producer phát.",
                        "Không kiểm tra giá trị thuộc danh mục.",
                    ),
                    opt(
                        "Đặt FULL_TRANSITIVE, giữ default và kiểm tra mã vùng lúc ghi, nâng cấp cả hai bên độc lập.",
                        "Áp thêm chiều tương thích không cần thiết.",
                    ),
                    opt(
                        "Giữ BACKWARD, bỏ default và kiểm tra mã vùng lúc ghi, triển khai consumer trước producer theo kế hoạch.",
                        "V3 có thể không đọc V1.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Chuyển đổi biểu diễn"),
                "points": 20,
                "prompt": vi(
                    "Bảng invoices chứa 4 triệu dòng, 40.000 dòng mới mỗi ngày và còn chỉnh sửa hóa đơn. Cột amount_cents đang được hai consumer sử dụng; amount_usd là biểu diễn mới chính xác đến cent. Không thể chuyển tất cả consumer trước 30/11 và replay vẫn có thể dùng cột cũ. Tất cả writer có thể nâng cấp cùng giao thức ghi. Cửa sổ khóa DDL cần được kiểm soát. Bạn chọn tiến trình migration nào?"
                ),
                "options": [
                    opt(
                        "Thêm cột mới, ghi cả hai cùng transaction, backfill và bỏ cột cũ đúng 30/11 theo lịch.",
                        "Không chờ bằng chứng consumer và replay.",
                    ),
                    opt(
                        "Thêm cột mới, ghi cả hai cùng transaction, chuyển consumer trước đối soát rồi giữ cột cũ đến khi xác nhận.",
                        "Cho đọc biểu diễn chưa chứng minh đầy đủ.",
                    ),
                    opt(
                        "Thêm cột mới, đồng nhất writer, backfill và đối soát, chuyển consumer rồi rút bỏ khi xác nhận đủ phạm vi.",
                        "Đủ điều kiện dữ liệu và retirement.",
                    ),
                    opt(
                        "Thêm cột mới, backfill từ snapshot trước khi đổi writer, chuyển consumer rồi bỏ cột sau khi xác nhận.",
                        "Hiệu chỉnh trong backfill có thể làm lệch biểu diễn.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Hạn cảnh báo"),
                "points": 20,
                "prompt": vi(
                    "Batch B42 của parcel_scans hoàn tất lúc 10:01, đo 3.000 NULL trên 60.000 dòng sau transform. Sink thành công nhưng collector chưa nhận metric khi hết hạn lúc 10:03. Không chặn ghi chính vì hub_code có thể NULL, và không thể đọc toàn bộ kho sau mỗi batch. Đội có thể đối soát đúng tập batch nếu cần. Dashboard cần phân biệt thiếu metric với tỷ lệ thấp. Bạn chọn trạng thái và cách khôi phục nào?"
                ),
                "options": [
                    opt(
                        "Cảnh báo khi nhận tỷ lệ vượt ngưỡng, giữ đường chính và chờ job cuối ngày để bù metric thiếu.",
                        "Bỏ qua hạn hai phút.",
                    ),
                    opt(
                        "Cảnh báo thiếu quan sát khi hết hạn, đối soát B42 theo identity và tiếp tục đường công bố chính.",
                        "Tách delivery metric và dữ liệu, giữ hạn phát hiện.",
                    ),
                    opt(
                        "Cảnh báo thiếu quan sát khi hết hạn, đối soát toàn bộ lịch sử sau mỗi batch rồi tiếp tục ghi chính.",
                        "Vượt ngân sách đọc.",
                    ),
                    opt(
                        "Cảnh báo thiếu quan sát khi hết hạn, đối soát đúng B42 nhưng yêu cầu collector xác nhận trước ghi sink.",
                        "Chặn đường chính trái hợp đồng.",
                    ),
                ],
                "correct": [1],
            },
        ],
        "explain": vi(
            "Mỗi bước giải quyết một rủi ro khác nhau: công bố ứng viên chưa duyệt, ghi giá trị sai, mất khả năng replay, phá hợp đồng cũ và thiếu quan sát. Bằng chứng phải gắn với đúng snapshot, phạm vi constraint, schema hoặc identity batch. Không giả định các ranh giới này chia sẻ một transaction. Một thiết kế tốt giữ dữ liệu cũ hoặc báo trạng thái thiếu bằng chứng khi điều kiện chưa được xác lập."
        ),
        "tradeoff": vi(
            "Nhiều lớp kiểm tra tăng chi phí và yêu cầu phối hợp, nhưng mỗi lớp có phạm vi và chính sách lỗi rõ ràng."
        ),
        "changes_when": vi(
            "Nếu hợp đồng yêu cầu publication đồng bộ nhiều bảng, cần bổ sung điều phối release xuyên dataset."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm thử các điểm crash và đường retry tại từng ranh giới như thế nào?"
        ),
        "spoken": vi(
            "Tôi bắt đầu bằng cách xác định hợp đồng của từng pipeline. Tôi bảo vệ snapshot công bố và bất biến lúc ghi bằng hai cơ chế riêng. Tôi kiểm tra khả năng replay và chỉ rút bỏ schema cũ khi consumer đã sẵn sàng. Tôi giữ đường quan sát độc lập về mặt trạng thái để việc thiếu metric không bị hiểu là dữ liệu sạch."
        ),
        "pitfalls": [
            vi("Đồng nhất audit với constraint."),
            vi("Coi tương thích schema là đúng ngữ nghĩa."),
            vi("Coi sink thành công là metric đã lưu."),
        ],
    },
]
