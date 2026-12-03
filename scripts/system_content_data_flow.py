"""System Design content (spec 067): the Data Flow family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:data-flow"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Data Flow"),
        "summary": bilingual(
            "Điều phối thứ tự, điều kiện và số lần chạy của các pipeline.",
            "Coordinate pipeline dependencies, execution conditions, and concurrent runs.",
        ),
        "reading": bilingual(
            """Ngày 15/11/2026, giả sử bộ phận vận hành một sàn bán lẻ phát hiện báo cáo doanh thu mới chỉ có ba trong bốn vùng. Một nhánh xử lý bị lỗi, nhưng task xuất báo cáo vẫn chạy và đánh dấu kết quả là hoàn chỉnh. Cùng buổi sáng, hai lần chạy của pipeline số dư đọc cùng một checkpoint và lần chạy kết thúc sau ghi đè kết quả của lần trước. Cả hai vấn đề đều xuất hiện dù công thức SQL ở từng task không sai. Điều thiếu là một hợp đồng về thứ tự, điều kiện thực thi và phạm vi được phép ghi.

Data Flow giải quyết những quyết định đó ở cấp xử lý hoặc điều phối. Một DAG có thể mô tả quan hệ phụ thuộc, nhưng không tự chứng minh dữ liệu đầy đủ, đúng phiên bản hay không bị ghi lặp. Khi thiết kế luồng, cần phân biệt một lần chạy cụ thể với định nghĩa pipeline; một task thành công với dữ liệu đã được commit; và trạng thái điều phối với trạng thái nghiệp vụ. Các pattern sau được tổ chức thành bốn nhóm.

**Chuỗi phụ thuộc.** Khi các bước thuộc cùng một đơn vị vận hành và đầu ra bước trước là đầu vào bước sau, Local Sequencer giúp xác định thứ tự và ranh giới retry. Khi hai pipeline có lịch chạy hoặc nhóm sở hữu khác nhau, Isolated Sequencer đặt hợp đồng phiên bản tại điểm giao tiếp thay vì ghép lịch cố định.

**Hội tụ nhánh.** Aligned Fan-In đợi mọi nhánh bắt buộc thành công trước khi hợp nhất. Nếu nghiệp vụ chấp nhận công bố phần dữ liệu đã có hoặc cần xử lý lỗi, Unaligned Fan-In cho phép điều kiện ít nghiêm ngặt hơn; kết quả thiếu phải được nhận diện rõ ràng.

**Phân nhánh.** Parallel Split phù hợp khi một đầu vào chung phục vụ nhiều nhánh độc lập. Exclusive Choice dành cho một quyết định chỉ cho phép chọn một trong các đường xử lý, chẳng hạn chọn quy tắc tính theo ngày nghiệp vụ.

**Điều phối lần chạy.** Single Runner giới hạn số lần chạy đồng thời khi kết quả phụ thuộc trạng thái trước. Concurrent Runner cho phép nhiều lần chạy khi phạm vi ghi và nguồn lực được kiểm soát. Hai pattern này không thay thế điều kiện giữa các task trong một lần chạy.

Sau khi chọn cấu trúc luồng, cần thiết kế cách phục hồi cùng Error Management và Idempotency, đồng thời áp dụng Readiness Marker của Ingestion để xác định dữ liệu thực sự sẵn sàng. Một sơ đồ DAG chỉ là khởi đầu; hợp đồng công bố mới quyết định người đọc được phép tin vào kết quả nào.""",
            """Imagine a retailer preparing its November 15, 2026 reporting cycle. Four regional processing jobs feed the morning revenue report, but one fails. The publishing task nevertheless finishes, and the dashboard presents revenue from only three regions as a complete total. Elsewhere, two executions of a balance pipeline read the same checkpoint and the later writer overwrites the earlier result. Neither failure requires a faulty aggregation formula. Both arise from missing contracts about when work may begin, what must finish, and which execution owns a write.

Data Flow patterns address those contracts at the processing and orchestration levels. A dependency graph describes permissible execution relationships; it does not establish that every published dataset is complete, reproducible, or safe to replay. An engineer must separate a pipeline definition from an individual run, an orchestration status from durable output, and a task dependency from a business dependency. Four groups help organize these decisions.

**Sequences.** Use a Local Sequencer when dependent operations belong to the same operational unit. Separate meaningful retry boundaries while preserving the order implied by the data. An Isolated Sequencer fits independently owned or independently scheduled pipelines: make their handoff explicit, including the identity of the version a consumer is allowed to read.

**Fan-in.** An Aligned Fan-In protects results that require every parent to succeed. An Unaligned Fan-In relaxes that requirement when partial publication or failure handling is permitted. The latter must carry evidence of what is absent; a missing region is not a region that sold nothing.

**Fan-out.** A Parallel Split makes independent children eligible after a shared input has been prepared. An Exclusive Choice selects just one route according to a recorded condition. The former is useful for multiple products or destinations; the latter prevents mutually exclusive implementations from both taking effect.

**Run orchestration.** A Single Runner prevents overlapping executions where a shared state depends on its predecessor. A Concurrent Runner allows independent work to proceed together, subject to resource limits and ownership of output scopes. Neither changes the dependency rules inside an individual run.

These patterns are complementary rather than competing alternatives. Use Ingestion's Readiness Marker for durable handoffs, Error Management for failures, and Idempotency to ensure retries do not introduce additional effects. The useful design artifact is more than a diagram: it is a specification of what downstream readers may rely on, even after delay, retry, or overlapping requests.""",
        ),
        "subgroups": [
            {
                "label": bilingual("Chuỗi phụ thuộc", "Sequences"),
                "items": ["local-sequencer", "isolated-sequencer"],
            },
            {
                "label": bilingual("Hội tụ nhánh", "Fan-in"),
                "items": ["aligned-fan-in", "unaligned-fan-in"],
            },
            {
                "label": bilingual("Phân nhánh", "Fan-out"),
                "items": ["parallel-split", "exclusive-choice"],
            },
            {
                "label": bilingual("Điều phối lần chạy", "Run orchestration"),
                "items": ["single-runner", "concurrent-runner"],
            },
        ],
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "Data interval, logical date, separate runs and leaf-based DAG run status.",
            },
            {
                "title": "Airflow 2.10.5 — Configuration Reference",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html",
                "note": "core.max_active_runs_per_dag defaults to 16; override with max_active_runs; max_active_tasks_per_dag is a "
                "separate task limit.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
        ],
    },
    {
        "id": P("local-sequencer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Local Sequencer"),
        "summary": bilingual(
            "Tách các bước phụ thuộc trong cùng pipeline với ranh giới retry và công bố rõ ràng.",
            "Sequence dependent work within one pipeline, with deliberate retry and publication boundaries.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử pipeline `daily_orders` nhận một phiên bản cố định của 2 triệu đơn hàng. Ba bước lần lượt là nạp vào `orders_stage` trong 18 phút, kiểm tra trong 4 phút và công bố `daily_orders` trong 3 phút. Hạn công bố là 06:35, tính từ lúc bắt đầu 06:00. Hiện cả ba nằm trong một task. Lúc 06:23, kết nối tới PostgreSQL mất trước khi transaction công bố commit. Nếu retry toàn task ngay, phải nạp lại và kiểm tra lại, tốn thêm 25 phút trong điều kiện thời gian tương tự. Đích vẫn giữ phiên bản hôm trước nhưng báo cáo mới trễ. Việc sửa lỗi kết nối không làm cho dữ liệu của hai bước đầu mất giá trị.

## Cơ chế

Local Sequencer diễn tả quan hệ phụ thuộc giữa các bước trong một pipeline hoặc job. Ranh giới hữu ích trong ví dụ là `load_stage` → `validate_stage` → `publish_orders`. Bước nạp ghi phiên bản staging bất biến `r15`; bước kiểm tra gắn kết quả với chính `r15`; bước cuối chỉ được ghi nếu kết quả kiểm tra còn hiệu lực. Như vậy retry công bố dùng lại staging đã xác nhận, thay vì đọc lại nguồn. Nếu kết nối trở lại 06:25, phần công bố có thể kết thúc khoảng 06:28, với giả định không có thời gian chờ khác. Sự cải thiện đến từ khả năng tái sử dụng công việc đã hoàn thành, không phải vì SQL chạy nhanh hơn.

::fig local-sequence-retry

Trong Airflow 2.10.5, các task cùng DAG được nối bằng quan hệ upstream/downstream. Quy tắc kích hoạt mặc định là `all_success`. Ví dụ sau mô tả cấu trúc, chưa bao gồm hàm xử lý dữ liệu hay cấu hình lịch; các biến task phải là những task đã khai báo trong DAG.

```python
load_stage >> validate_stage >> publish_orders
```

## Điều kiện

Staging phải tồn tại ngoài bộ nhớ của worker để task khác đọc được. Mỗi lần chạy mang ngày nghiệp vụ và revision; không được kiểm tra `r15` rồi công bố một bảng staging dùng chung đã bị thay bằng `r16`. Nếu công bố gồm xóa các dòng cũ và thêm dòng mới, hai thao tác cần nằm trong một transaction PostgreSQL. Trạng thái `success` của task không tự mở rộng transaction ra cả ba task. Trường hợp commit đã xảy ra nhưng worker chưa báo thành công cần có khóa công bố theo revision hoặc thao tác thay thế có tính idempotent.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:18 | Nạp xong `r15` | Phiên bản cũ |
| 06:22 | `r15` đã kiểm tra | Phiên bản cũ |
| 06:23 | Mất kết nối trước commit | Phiên bản cũ |
| 06:25 | Retry cả task, đọc lại nguồn | Chưa có báo cáo mới |
| 06:50 | Nạp, kiểm tra và công bố lại xong | Phiên bản mới đến muộn |

Nếu dùng chung tên staging và chạy chồng, ngay cả khi task cuối đúng thứ tự, nó vẫn có thể lấy nhầm dữ liệu. Vì vậy cần kiểm tra định danh artifact ở điểm đọc, không chỉ nhìn màu xanh trên DAG.

## Trade-off

Tách quá nhỏ sẽ tăng số lần lập lịch, ghi trung gian, chi phí lưu trữ và số điểm cần dọn dẹp. Các phép biến đổi liên tiếp trong cùng một query không nhất thiết phải tách thành task riêng. PostgreSQL có thể thực hiện chuỗi thao tác trong cùng transaction khi cần tính nguyên tử; đó là lựa chọn phù hợp nếu các bước không có đầu ra cần tái sử dụng và đủ ngắn. Khi phần công bố thuộc một nhóm vận hành độc lập, Isolated Sequencer là điểm xuất phát hợp lý hơn. Khi các lần chạy tranh nhau cùng staging, còn phải xem xét Single Runner.""",
            """## The problem

Consider a November 15, 2026 run of `daily_orders`. It receives a fixed version of two million orders and needs eighteen minutes to load `orders_stage`, four minutes to validate the loaded data, and three minutes to publish the public table. Work starts at 06:00 and the reporting deadline is 06:35. Today a single orchestration task owns all three operations. At 06:23 a PostgreSQL connection disappears before the publishing transaction commits. The previously published version remains available, but restarting the entire task repeats the loading and validation work. Even if the connection recovers at 06:25, a full retry takes another twenty-five minutes under the same timing assumptions. The expensive part of recovery is not the failed operation itself.

## Mechanism

A Local Sequencer gives dependent operations an explicit order inside one pipeline or processing job. Here, the natural boundaries are loading, validation, and publication. The loading step writes an immutable staging revision named `r15`. Validation produces a decision about that particular revision, not about whatever happens to occupy a shared table later. Publication consumes the artifact and its validation decision together. The dependency therefore reflects the actual flow of data, rather than a convenient ordering of unrelated function calls.

::fig local-sequence-retry

In Airflow 2.10.5, relationships between tasks express the sequence. The default trigger rule requires successful direct parents. The following fragment assumes the three task objects already exist in one DAG; it defines scheduling relationships, not the implementation of the data operations.

```python
load_stage >> validate_stage >> publish_orders
```

If the connection returns at 06:25, retrying the three-minute publication alone can finish around 06:28, assuming immediate scheduling and the same runtime. No computation became intrinsically faster. The design merely preserved the result of work that did not need repeating.

## Preconditions

A successful earlier task is useful only if its output survives the worker that produced it. Persist the staging artifact, give it a stable revision identifier, and retain it through the retry horizon. A validation result must travel with the artifact it describes. A consumer that resolves a mutable staging name at execution time may validate one revision and publish another.

A sequencing edge is not a database transaction. If publication replaces existing rows using separate deletion and insertion statements, PostgreSQL can make those changes atomic by enclosing them in a single transaction. The preceding loading and validation tasks are outside that transaction. The failure after commit but before task acknowledgement must also be considered: on retry, a stable revision or equivalent idempotent replacement operation needs to prevent an additional business effect. A task status is evidence of orchestration progress, not a substitute for that contract.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 06:18 | `r15` loaded | Previous revision |
| 06:22 | `r15` validated | Previous revision |
| 06:23 | Connection lost before commit | Previous revision |
| 06:25 | Whole task retries | No new report |
| 06:50 | Repeated work finally publishes | Late new revision |

The alternative still needs protection against staging collisions. Merely breaking the original function into three tasks without isolating intermediate results does not establish correct reuse.

## Trade-offs

Every additional boundary introduces scheduling overhead and possibly durable intermediate storage. Splitting every inexpensive transformation into its own task is rarely necessary. A short series of SQL changes that must be atomic may be better kept in one PostgreSQL transaction. Choose boundaries around independently recoverable work, meaningful validation, and expensive effects. If the consumer belongs to a separate operational team, move the handoff to an Isolated Sequencer instead. If several executions can collide on the same staging or target scope, a separate run concurrency policy is needed.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
            {
                "title": "PostgreSQL 16 — Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Transaction atomicity and visibility of committed changes within one database.",
            },
        ],
    },
    {
        "id": P("isolated-sequencer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Isolated Sequencer"),
        "summary": bilingual(
            "Điều phối pipeline độc lập qua hợp đồng phiên bản và phụ thuộc dữ liệu.",
            "Coordinate independent pipelines through explicit versioned handoffs.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, đội nền tảng phụ trách DAG `customer_curated`, xử lý 4 triệu hồ sơ để tạo `customers_clean`. Đội phân tích quản lý DAG `customer_segments`, dự kiến đọc dữ liệu này lúc 07:00 và công bố phân khúc trước 07:30; phần tính mất 12 phút. Hai nhóm triển khai độc lập và không thể gộp DAG. Hôm đó nguồn đến chậm, phiên bản `r15` chỉ commit lúc 07:12. Lúc 07:00, bảng vẫn trỏ tới `r14` của ngày trước. Một consumer chạy theo lịch và đọc bảng mới nhất có thể hoàn thành đúng hạn nhưng công bố phân khúc sai ngày. Hệ thống cần giữ quyền sở hữu riêng mà vẫn đảm bảo thứ tự giữa hai pipeline.

## Cơ chế

Isolated Sequencer đặt quan hệ phụ thuộc tại điểm bàn giao. Pipeline cung cấp hoàn tất commit `r15`, ghi thông tin `business_date=2026-11-15`, `revision=r15`, `row_count=4000000` và vị trí artifact bất biến. Pipeline sử dụng đợi đúng ngày và revision được chấp thuận, rồi tính phân khúc từ artifact đó. Nếu có nhiều revision của cùng ngày, việc chạy lại cần xác định rõ revision nào phải tái tạo hoặc revision nào thay thế kết quả đã công bố. Điều này tránh cho hai nhóm phải đồng bộ mã nguồn hoặc đặt lịch bằng một khoảng trễ ước lượng.

::fig isolated-version-handoff

Với Airflow 2.10.5, có thể dùng `ExternalTaskSensor` khi hai DAG chia sẻ hệ thống điều phối và có quan hệ logical date xác định. Logical date biểu diễn điểm bắt đầu data interval đối với lịch thông thường; nó không phải giờ máy bắt đầu chạy. Nếu hai lịch lệch nhau, cần ánh xạ đúng ngày chạy, chẳng hạn bằng `execution_delta` khi độ lệch cố định. Đặt `allowed_states` và `failed_states` rõ ràng. Sensor chỉ quan sát trạng thái task bên kia, do đó task được theo dõi phải chịu trách nhiệm hoàn thành bàn giao.

## Điều kiện

Một sự kiện thông báo không đồng nghĩa với dữ liệu đủ. Airflow có lịch dựa trên Dataset; task có outlet chỉ tạo cập nhật khi thành công. Tuy vậy, khi consumer chờ nhiều dataset, nhiều cập nhật của một dataset trước lúc đủ điều kiện có thể dẫn đến một lần chạy, và URI dataset không tự chỉ định phiên bản chính xác. Nếu phải xử lý mọi revision, dùng bảng bàn giao bền vững và tiến độ riêng của consumer, để thông báo chỉ là tín hiệu thức dậy. Với dữ liệu có ngày nghiệp vụ, không lấy phiên bản mới nhất toàn bảng. Nếu phải tái tạo lịch sử, lưu cả định danh phiên bản nguồn lẫn phiên bản kết quả.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:50 | `r14` vẫn hiện hành | Phân khúc ngày 14/11 |
| 07:00 | Consumer đọc `r14` theo lịch | Chưa có bản ngày 15/11 |
| 07:12 | Producer commit `r15` | Consumer vẫn tính từ `r14` |
| 07:12 | Consumer công bố kết quả cũ với ngày mới | Phân khúc bị gắn sai ngày |

Nếu dùng hợp đồng bàn giao, consumer bắt đầu khi `r15` đã sẵn sàng, hoàn tất khoảng 07:24 trong ví dụ. Thời gian chờ trở nên quan sát được và có thể cảnh báo thay vì che giấu bằng một kết quả cũ.

## Trade-off

Việc tách pipeline giúp triển khai và retry độc lập nhưng thêm bảng control, quy tắc giữ revision và trách nhiệm xử lý timeout. Sensor dựa trên logical date phù hợp với lịch có thể ánh xạ chính xác; lịch dựa trên sự kiện hữu ích khi dữ liệu đến thất thường nhưng vẫn phải kiểm tra artifact. Nếu chỉ một nhóm sở hữu toàn bộ chuỗi và cùng vòng đời vận hành, Local Sequencer có thể đơn giản hơn. Nếu nhiều producer phải hoàn thành trước một consumer, cần bổ sung Aligned Fan-In thay vì ngầm coi tín hiệu từ một producer là đủ.""",
            """## The problem

On November 15, 2026, imagine two teams maintaining separate DAGs. The platform team prepares four million customer records in `customer_curated` and publishes `customers_clean`. The analytics team owns `customer_segments`, scheduled for 07:00 with a 07:30 deadline and a twelve-minute computation. They cannot merge their deployment lifecycles into a shared DAG. The upstream source is late, and revision `r15` does not commit until 07:12. At the scheduled start, the public pointer still resolves to yesterday's revision `r14`. A consumer that simply reads the latest available table can succeed while labeling yesterday's customer segments as today's. The schedule expresses an expectation, not a dependency.

## Mechanism

An Isolated Sequencer establishes a handoff between independently executed pipelines. The producer first commits its immutable output revision. It then registers the business date, revision, row count, and artifact location: `business_date=2026-11-15`, `revision=r15`, `row_count=4000000`. The consumer proceeds only after it identifies the approved artifact for its requested business date. Replaying a historical run requires choosing whether to reproduce the recorded revision or deliberately incorporate a newer correction. That decision belongs in the contract, not in an accidental read of the current table pointer.

::fig isolated-version-handoff

Airflow 2.10.5 provides `ExternalTaskSensor` for dependencies between DAGs. When the schedules have a known relationship, the sensor can wait for a task associated with the required logical date; `execution_delta` can express a fixed offset between schedules. The logical date for a conventional data interval refers to its start, not the wall-clock time at which a worker happened to execute the task. Configure acceptable and failed states explicitly. The observed producer task must finish the handoff before reporting success. A sensor cannot infer which records a successful task actually wrote.

## Preconditions

The producer and consumer need shared rules for artifact identity, retention, and replacement. A consumer that runs late must not silently pick the newest global revision. It must resolve the version for the business interval it owns. The identity of the actual source revision should remain attached to the published segments for reconciliation and reproducibility.

Airflow's dataset scheduling is another way to connect separate DAGs. A successful task with a dataset outlet can generate an update event. For a consumer waiting on multiple datasets, repeated updates of one dataset before the others update need not correspond to separate consumer runs. If each revision must be processed, maintain a durable handoff ledger and track consumption independently; treat notification as a wake-up signal. The event metadata may identify a revision, but the receiver still has to verify that the referenced artifact is usable and complete.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 06:50 | `r14` remains current | November 14 segments |
| 07:00 | Consumer reads `r14` on schedule | No November 15 result |
| 07:12 | Producer commits `r15` | Consumer still computes from `r14` |
| 07:12 | Consumer labels old input as today | Incorrect business date |

The versioned handoff instead allows the consumer to start at 07:12 and finish near 07:24 in this simplified scenario. An unresolved dependency can now be observed and escalated instead of being hidden behind a successful but stale report.

## Trade-offs

Independent deployment and recovery come with coordination costs: shared metadata, retention agreements, timeout policies, and clear ownership of corrections. A date-based sensor is appropriate when schedules map predictably. An event-driven handoff is attractive when arrivals are irregular, but it does not remove version validation. A Local Sequencer is simpler if all work belongs to one operational unit. Multiple required producers need an additional fan-in contract, since one successful handoff cannot prove that the rest of a report is ready.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — Cross-DAG Dependencies",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/howto/operator/external_task_sensor.html",
                "note": "ExternalTaskSensor, execution date, execution_delta, allowed_states/failed_states, recursive clear via "
                "ExternalTaskMarker.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "Data interval, logical date, separate runs and leaf-based DAG run status.",
            },
            {
                "title": "Airflow 2.10.5 — Data-aware scheduling",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html",
                "note": "Outlet update on task success, event metadata, repeated updates can be coalesced before consumer run.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
        ],
    },
    {
        "id": P("aligned-fan-in"),
        "kind": "pattern",
        "group": G,
        "title": vi("Aligned Fan-In"),
        "summary": bilingual(
            "Chỉ hợp nhất khi mọi nhánh bắt buộc hoàn thành đúng phiên bản.",
            "Merge only after every required parent succeeds for the intended version.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử báo cáo `daily_revenue` phải phản ánh đầy đủ bốn vùng North, South, East và West. Mỗi nhánh tạo một dòng tổng doanh thu theo vùng, lần lượt 120, 80, 50 và 50 triệu đồng. Tổng đúng của ngày là 300 triệu. North, South và East hoàn tất lúc 06:08; West bị lỗi và chỉ hoàn thành sau retry lúc 06:24. Báo cáo tài chính phải có trước 06:30, nhưng không được công bố tổng thiếu dưới nhãn chính thức. Nếu task hợp nhất chỉ kiểm tra có dữ liệu trong bảng trung gian và bắt đầu lúc 06:10, nó có thể xuất 250 triệu. Một vấn đề khác là hàng West của ngày trước vẫn nằm trong bảng, khiến kiểm tra số dòng bằng bốn cũng có thể thành công sai.

## Cơ chế

Aligned Fan-In đặt điều kiện mọi nhánh bắt buộc của lần chạy đều hoàn thành thành công trước bước hợp nhất. Trong ví dụ, mỗi nhánh ghi một artifact gắn `business_date`, `revision` và `region`. Task `merge_revenue` được mở sau khi cả bốn nhánh thành công; nó đối chiếu danh sách vùng mong đợi với danh sách artifact hợp lệ, kiểm tra ngày và revision rồi tính tổng. Tổng 300 triệu được công bố một lần, không cần để người đọc nhìn thấy trạng thái 250 triệu. Nếu hợp nhất mất 2 phút, kết quả dự kiến xuất hiện 06:26 sau khi West hoàn thành.

::fig aligned-region-barrier

Trong Airflow 2.10.5, quy tắc `all_success` mặc định áp dụng cho các task cha trực tiếp. Các biến bên dưới đại diện cho những task đã khai báo trong cùng DAG.

```python
[north, south, east, west] >> merge_revenue
```

Một cạnh phụ thuộc bị thiếu sẽ làm cho điều kiện không bao phủ đúng tập vùng cần chờ. Quy tắc chỉ kiểm tra trạng thái task, nên một task tự đánh dấu thành công dù artifact thiếu vẫn vi phạm hợp đồng. Kiểm tra manifest tại bước hợp nhất là hàng rào thứ hai, độc lập với trạng thái điều phối.

## Điều kiện

Tập cha cần chờ phải được xác định từ hợp đồng dữ liệu trước khi chạy. Mỗi vùng phải cung cấp chính xác một kết quả cho revision được yêu cầu, kể cả khi doanh thu thực sự bằng 0. Không được suy ra đầy đủ từ số file hay số dòng nếu có khả năng trùng vùng. Trong ví dụ chỉ số là tổng cộng được; nếu thay bằng số khách hàng duy nhất toàn quốc, không thể cộng số khách duy nhất từng vùng trừ khi tập khách không giao nhau. Đó là bài toán Distributed Aggregator, không phải điều kiện kích hoạt.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:08 | Ba vùng hoàn tất | Phiên bản cũ |
| 06:10 | West chưa có kết quả; bước gộp chạy sớm | 250 triệu bị coi là chính thức |
| 06:24 | West hoàn thành retry | Báo cáo thiếu 50 triệu |
| 06:26 | Nếu hợp nhất lại đúng revision | 300 triệu |

## Theo từng hệ thống

| Hệ thống | Điều phối | Giới hạn |
|---|---|---|
| Airflow 2.10.5 | `all_success` của task cha | Không xác thực artifact |
| AWS Step Functions | `Parallel` chờ các nhánh kết thúc thành công trước bước tiếp theo; lỗi không xử lý làm state thất bại | Nhánh cần tự xác nhận output |

## Trade-off

Nhánh chậm nhất nằm trên đường găng; số vùng tăng có thể gây thêm chi phí lập lịch và chờ tài nguyên. Tuy nhiên, với báo cáo tài chính, sự chậm trễ được báo rõ tốt hơn một tổng thiếu không được gắn nhãn. Không nên giảm điều kiện chờ chỉ để đạt SLA thời gian. Nếu nghiệp vụ cho phép kết quả tạm thời có thông tin vùng thiếu và sửa lại sau, chuyển sang Unaligned Fan-In với hợp đồng công bố khác. Khi một nhánh được bỏ qua có chủ đích do chọn phiên bản xử lý, Exclusive Choice và quy tắc hợp nhất sau nhánh mới là vấn đề cần giải quyết.""",
            """## The problem

A hypothetical finance pipeline produces `daily_revenue` for November 15, 2026 from four independently processed regions: North, South, East, and West. Their correct contributions are 120, 80, 50, and 50 million VND, respectively. North, South, and East are finished at 06:08. West fails and recovers through a retry at 06:24. The finance report is due at 06:30, but its owners prohibit publication of incomplete figures as official results. A merge that starts at 06:10 because some staging data is already available would produce 250 million rather than 300 million. A simple row-count check is insufficient if yesterday's West artifact remains in a shared staging table.

## Mechanism

An Aligned Fan-In makes the merge conditional on the success of every required parent in the relevant execution. Each regional branch in this example commits an artifact identified by business date, revision, and region. The merge is eligible only after all four branches have succeeded. It then checks their artifact identities against the expected regional set before adding their values. If the merge takes two minutes, the official result can appear at 06:26, after the slow branch recovers. Readers never have to interpret a premature 250-million report as today's complete total.

::fig aligned-region-barrier

Airflow 2.10.5 provides the default `all_success` rule for direct upstream tasks. With four already-declared regional task objects and a merge task, the dependencies can be expressed as follows.

```python
[north, south, east, west] >> merge_revenue
```

The graph must contain every relevant edge. The task state is not proof that its underlying artifact has the expected contents: the writer might have returned early or recorded the wrong revision. A separate manifest check at the merge boundary is therefore part of the proposed design, not an additional guarantee supplied by Airflow.

## Preconditions

Determine the expected parent set from a business contract before the run. Each region must contribute exactly one result at the requested revision, including an explicit zero for a genuinely empty region. An absent contribution is not equivalent to a zero-valued one. Counting four artifacts cannot establish completeness if one is duplicated or belongs to yesterday.

The merge also needs a mathematically valid operation. Regional revenue totals can be added when the underlying orders are assigned to exactly one region. Distinct customer counts across overlapping regions cannot in general be added. That is an aggregation design question, independent of the orchestration gate. A successful barrier does not repair an invalid aggregation formula.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 06:08 | Three regions finished | Previous report |
| 06:10 | West absent; merge runs early | 250 million labeled official |
| 06:24 | West retry succeeds | Report missing 50 million |
| 06:26 | Correct revision merged again | 300 million |

## System behavior

| System | Scheduling behavior | Separate obligation |
|---|---|---|
| Airflow 2.10.5 | `all_success` evaluates direct parents | Verify artifact identity |
| AWS Step Functions | A `Parallel` state waits for its branches; an unhandled branch failure fails the state | Verify branch output |

## Trade-offs

The slowest required branch contributes to the critical path. More branches may introduce scheduling overhead and contention for limited resources. Nevertheless, a visible delay is preferable to an understated official financial total. Loosening the barrier just to meet a timing SLA changes the meaning of the data product. If the business accepts a clearly marked provisional result and a later correction, use an Unaligned Fan-In with an explicit partial-publication contract. A deliberately skipped branch after a mutually exclusive choice is a different dependency problem: the merge should reflect which branch was selected, not require every possible branch to execute.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "AWS Step Functions — Parallel workflow state",
                "url": "https://docs.aws.amazon.com/step-functions/latest/dg/state-parallel.html",
                "note": "Parallel branch execution and completion barrier; unhandled branch failure fails state.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
        ],
    },
    {
        "id": P("unaligned-fan-in"),
        "kind": "pattern",
        "group": G,
        "title": vi("Unaligned Fan-In"),
        "summary": bilingual(
            "Cho phép hội tụ khi một số nhánh không thành công, theo hợp đồng kết quả thiếu.",
            "Allow convergence after selected failures under an explicit partial-result contract.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, bảng `delivery_kpi` theo dõi 8 hub giao hàng. Mỗi hub dự kiến gửi báo cáo 1.000 đơn, tổng cộng 8.000 đơn theo manifest nguồn. Sáu hub thành công trước 09:05, một hub lỗi và một hub vẫn chạy. Hạn cập nhật bảng điều phối là 09:10. Nghiệp vụ chấp nhận công bố tạm nếu ít nhất sáu hub hợp lệ, với danh sách hub thiếu; số liệu chính thức chỉ xuất khi đủ tám. Trong tình huống này, đợi tất cả thành công khiến bộ phận vận hành không có thông tin của phần lớn mạng lưới. Ngược lại, cộng mọi dòng đang tồn tại trong staging và gọi đó là số liệu chính thức che giấu cả lỗi lẫn độ thiếu. Hub thứ bảy bị lỗi và hub thứ tám bị timeout tại 09:08 theo chính sách vận hành đã đặt trước.

## Cơ chế

Unaligned Fan-In thay điều kiện thành công toàn bộ bằng điều kiện phù hợp với mục đích của bước sau. Với `delivery_kpi`, task đánh giá đợi tất cả cha đi đến trạng thái kết thúc sau giới hạn retry và timeout. Nó kiểm tra artifact đã commit của từng hub theo `business_date` và revision, đếm sáu hub hợp lệ, công bố revision `p1` có 6.000 đơn và ghi `status=PROVISIONAL`, `missing_hubs=H7,H8`. Tỷ lệ 75% ở đây là độ phủ hub; vì ví dụ mỗi hub dự kiến đúng 1.000 đơn, độ phủ đơn theo manifest cũng bằng 75%. Không được coi hai tỷ lệ luôn bằng nhau. Nếu chỉ năm hub hợp lệ, bước đánh giá ghi lỗi và giữ bản công bố trước.

::fig unaligned-coverage

Đến 09:18, giả sử hai hub còn lại đã phục hồi. Một lần hợp nhất từ tập artifact đầy đủ công bố `p2` có 8.000 đơn, `status=FINAL`. Việc thay thế phải theo ngày và revision, không cộng nguyên 8.000 vào 6.000 đã có. Người đọc có thể phân biệt phiên bản tạm thời với kết quả đã đối soát.

## Điều kiện

Trong Airflow 2.10.5, `all_done` cho phép task chạy khi mọi cha trực tiếp đã kết thúc, bất kể thành công, thất bại hay bị bỏ qua. Đây không phải quy tắc ít nhất sáu cha thành công; phải kiểm tra ngưỡng và manifest trong task. `one_success` không chờ mọi cha kết thúc, do đó không phù hợp với quyết định một lần tại mốc chốt của ví dụ. Timeout cần có ở cả mức công việc thực tế và điều phối; nếu task bị treo, `all_done` không tự tạo hạn 09:08. Artifact của attempt lỗi không được tự động tính vào độ phủ. Một leaf thành công dùng `all_done` có thể khiến DAG run được đánh dấu thành công dù có lỗi ở giữa; cần cảnh báo trạng thái nghiệp vụ riêng.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 09:05 | Sáu hub thành công | Phiên bản trước |
| 09:08 | H7 lỗi, H8 timeout | Chưa có bản đầy đủ |
| 09:10 | Gộp 6.000 đơn, không ghi độ phủ | Số thiếu bị hiểu là chính thức |
| 09:18 | Hai hub phục hồi | Nếu append lại cả 8.000 sẽ thành 14.000 |

## Trade-off

Kết quả tạm thời có giá trị khi người đọc biết phạm vi và chấp nhận sửa đổi. Đổi lại, API và dashboard phải thể hiện revision, độ phủ và tình trạng công bố nhất quán; nếu thiếu 25% hub không thể suy ra KPI thiếu đúng 25%. Nên dùng Aligned Fan-In khi đầu ra phục vụ thanh toán hoặc đối soát cần toàn bộ nguồn. Khi mục tiêu chỉ là dọn tài nguyên sau thất bại, nhánh `all_done` có thể phù hợp nhưng không cần công bố dữ liệu tạm thời. Error Management và Idempotency bổ sung quy tắc sửa revision sau khi nguồn phục hồi.""",
            """## The problem

Imagine an operations dashboard, `delivery_kpi`, for eight delivery hubs on November 15, 2026. The source manifest expects one thousand orders per hub, eight thousand in total. Six hubs finish before 09:05. One has failed and another is still running. The dispatcher needs a dashboard update by 09:10 and accepts a provisional result if at least six hubs have valid data, provided that missing hubs are named. Official results require all eight. At 09:08, the existing recovery policy has exhausted the seventh hub's retries and timed out the eighth. A mandatory all-success barrier would withhold useful information. An unconditional merge would be just as problematic if it made the available records look complete.

## Mechanism

An Unaligned Fan-In relaxes the dependence on successful parent outcomes. The downstream task may combine successful outputs, evaluate whether partial publication is permitted, or take a failure-handling path. The important point is to separate eligibility to run from eligibility to publish.

For this dashboard, the evaluation task waits until the parents have reached terminal states under the agreed deadline policy. It checks committed artifacts for the requested date and revision, finds six valid hubs, and publishes revision `p1` containing six thousand orders. The publication includes `status=PROVISIONAL` and `missing_hubs=H7,H8`. Hub coverage is 75 percent. Order coverage against the source manifest is also 75 percent in this example only because each hub is expected to contribute the same number of orders. With unequal volumes, the two measures diverge. Fewer than six valid hubs would instead retain the existing publication and raise an incident.

::fig unaligned-coverage

Suppose the remaining hubs recover at 09:18. Reconciliation can publish revision `p2` for all eight thousand orders with `status=FINAL`. The correction replaces the previous result for that day; it does not add a second full aggregate to the provisional aggregate. Consumers can identify exactly which revision they have received.

## Preconditions

In Airflow 2.10.5, `all_done` makes a task eligible after all direct parents have finished, including unsuccessful and skipped parents. It does not impose a six-success quorum. The application must evaluate the valid-artifact threshold itself. The `one_success` rule can release a child before all its parents finish and is not appropriate for this particular single decision at a cutoff. Configure and enforce the deadline separately: a task that never reaches a terminal state cannot be made terminal by a fan-in rule alone.

A successful `all_done` leaf can cause a DAG run to be recorded as successful despite an earlier failure. The business status and missing-source alarms must therefore be explicit. A failed attempt's partial output must not qualify merely because a path exists. Establish a verifiable commit or readiness marker.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 09:05 | Six hubs finished | Prior revision |
| 09:08 | H7 failed, H8 timed out | No complete result |
| 09:10 | Six thousand orders merged without coverage | Partial treated as official |
| 09:18 | Both hubs recover | Appending another 8,000 would give 14,000 |

## Trade-offs

Partial publication improves freshness but increases the burden on consumers: revisions, missing-source identities, coverage denominators, and provisional status must remain visible together. Coverage does not predict how much bias is present in a rate or percentile. An official reconciliation product should keep an Aligned Fan-In if every source is required. A cleanup or incident handler can use relaxed execution dependencies without publishing any partial data at all. Combine this pattern with Error Management for recovery and Idempotency for repeatable corrections.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "Data interval, logical date, separate runs and leaf-based DAG run status.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
        ],
    },
    {
        "id": P("parallel-split"),
        "kind": "pattern",
        "group": G,
        "title": vi("Parallel Split"),
        "summary": bilingual(
            "Chia đầu vào chung thành các nhánh độc lập có thể thực thi song song.",
            "Expose one prepared input to independent branches that may execute concurrently.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử pipeline `orders_curated` chuẩn bị 5 triệu đơn hàng từ snapshot `s15`. Bước chuẩn bị mất 20 phút và đọc nguồn 200 GB. Hai sản phẩm dùng cùng dữ liệu chuẩn hóa: `sales_dashboard` mất 12 phút và `fraud_features` mất 18 phút. Cả hai phải sẵn sàng trước 06:45, tính từ 06:00. Cách hiện tại nối tất cả theo một chuỗi, dù tính đặc trưng gian lận không cần báo cáo doanh thu. Tổng thời gian tối thiểu theo số liệu giả định là 50 phút. Một phương án khác cho hai nhóm chạy riêng từ nguồn thô có thể đọc 400 GB và tính ra kết quả từ hai phiên bản khác nhau nếu nguồn thay đổi. Bài toán là giữ phần chuẩn bị chung mà không tạo phụ thuộc giả giữa hai sản phẩm.

## Cơ chế

Parallel Split có một điểm cha và nhiều nhánh con độc lập. `prepare_orders` tạo artifact bất biến `s15`, ghi manifest xác nhận đủ 5 triệu dòng, rồi mở hai nhánh `build_sales` và `build_fraud`. Hai nhánh đọc cùng artifact nhưng ghi vào phạm vi khác nhau. Không có cạnh từ `build_sales` tới `build_fraud`, vì đầu ra của nhánh này không phải đầu vào của nhánh kia. Với hai worker đủ tài nguyên và không có chi phí chờ, đường găng là 20 + max(12,18) = 38 phút. Báo cáo bán hàng có thể xong 06:32, đặc trưng gian lận xong 06:38. Đó là ước tính dựa trên giả định tài nguyên, không phải cam kết của bộ lập lịch.

::fig parallel-shared-input

Trong Airflow 2.10.5, quan hệ phụ thuộc có thể được khai báo từ một task cha đến danh sách task con. Các task bên dưới đã được khai báo trong DAG.

```python
prepare_orders >> [build_sales, build_fraud]
```

Điều này khiến hai nhánh đủ điều kiện chạy độc lập sau cha thành công. Pool, executor và tài nguyên đích vẫn có thể khiến một nhánh phải chờ. Cùng một ảnh chụp nguồn không đồng nghĩa hai đích được commit trong một transaction. Nếu nhánh gian lận lỗi sau khi nhánh bán hàng thành công, cần quy định người dùng có được tiếp tục đọc báo cáo bán hàng hay không.

## Điều kiện

Hai nhánh không được ghi đè chung bảng hoặc dựa vào trạng thái có thể thay đổi của nhau. Việc retry một nhánh phải tái sử dụng đúng `s15`, còn artifact phải giữ tới khi các consumer hoàn tất. Trong ví dụ, chính sách công bố cho phép báo cáo bán hàng tồn tại độc lập với đặc trưng gian lận. Nếu hai sản phẩm phải cùng xuất hiện, thêm bước hội tụ và cơ chế công bố chung; fan-out không tự cung cấp điều đó. Cũng cần phân biệt tính toán chung một lần với việc nhiều task đọc lại artifact: vẫn có chi phí I/O ở các nhánh, nhưng tránh lặp bước chuẩn bị 200 GB nguồn thô.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:20 | Chuẩn bị `s15` xong | Hai sản phẩm cũ |
| 06:32 | Bán hàng xong trong chuỗi tuần tự | Bán hàng mới, gian lận cũ |
| 06:45 | Hết hạn, nhánh gian lận còn chạy | Một sản phẩm trễ |
| 06:50 | Gian lận xong | Cả hai có dữ liệu mới, nhưng trễ SLA |

## Theo từng hệ thống

| Hệ thống | Cơ chế | Điều cần kiểm tra |
|---|---|---|
| Airflow 2.10.5 | Nhiều task con, giới hạn pool | Số slot và tài nguyên thực tế |
| Spark 3.5.6 (RDD) | Các action trên RDD chưa persist có thể tính lại lineage | Không coi biến dùng chung là artifact bền vững |

## Trade-off

Artifact trung gian và hai consumer tăng I/O lưu trữ, nhưng đổi lại là khả năng chạy và phục hồi độc lập. Nếu hai nhánh thực sự có phụ thuộc, Local Sequencer mới đúng. Nếu chỉ được phép chọn một sản phẩm hay một cách tính theo hợp đồng, dùng Exclusive Choice. Nếu tài nguyên không đủ để chạy đồng thời, tăng số nhánh chỉ làm hàng đợi dài hơn; phải đo cả đường găng lẫn mức sử dụng tài nguyên.""",
            """## The problem

Suppose a November 15, 2026 pipeline, `orders_curated`, processes five million orders from snapshot `s15`. Its common preparation stage reads 200 GB of raw data and takes twenty minutes. Two products use the resulting records: `sales_dashboard`, which takes twelve minutes to build, and `fraud_features`, which takes eighteen. Both are due by 06:45 after a 06:00 start. The current pipeline runs every stage in sequence even though the fraud calculation does not consume the sales report. Under the assumed durations, the critical path is fifty minutes. Giving each product its own raw ingestion pipeline would remove that artificial dependency, but could read 400 GB and create inconsistent source versions if the source changes. The challenge is to share preparation without coupling independent products.

## Mechanism

A Parallel Split exposes the output of one parent to multiple independent children. In this design, `prepare_orders` publishes immutable artifact `s15` with a manifest covering the five million records. The two children, `build_sales` and `build_fraud`, consume that version and write to different output scopes. Neither needs the other's result, so there is no dependency edge between them.

::fig parallel-shared-input

If two workers and their sinks have sufficient capacity, with no scheduling delay, the critical path is twenty minutes plus the greater of twelve and eighteen minutes: thirty-eight minutes. Sales can complete at 06:32 and fraud features at 06:38. These are scenario estimates, not guarantees made by an orchestrator. In Airflow 2.10.5, already-declared task objects can express the dependency as follows.

```python
prepare_orders >> [build_sales, build_fraud]
```

Both children become eligible when their common parent succeeds. Eligibility is not a reservation of compute resources; executor capacity, pool slots, and sink limits can still serialize the work. Equally, two independent writes are not automatically one atomic publication. In this scenario, sales remains useful even when the fraud branch fails, so that successful product can remain available while its sibling is recovered.

## Preconditions

The shared artifact must remain valid for the full lifetime of both consumers, including retries. Each consumer records its input revision and owns its destination. They cannot modify a common intermediate object or rely on an undocumented side effect of their sibling. A failure in one branch should not require unnecessary recomputation of the other. If the business instead requires both outputs to become visible together, add a join and a separate coordinated publication contract; the split alone does not establish it.

Also distinguish common computation from common storage access. Both children may read the prepared artifact independently, incurring additional I/O, while still avoiding duplicate raw preparation. A shared program variable is not itself proof of materialization. Spark 3.5.6 RDDs, for instance, can recompute uncached lineage for separate actions, so the execution plan and persistence policy must match the intended sharing.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 06:20 | `s15` prepared | Previous products |
| 06:32 | Sales finishes in the serial design | New sales, old fraud features |
| 06:45 | Deadline; fraud still running | One overdue product |
| 06:50 | Fraud finishes | Both new, but SLA missed |

## System behavior

| System | Mechanism | What to verify |
|---|---|---|
| Airflow 2.10.5 | Multiple downstream tasks; pool capacity limits execution | Slots and external resources |
| Spark 3.5.6 (RDD) | Separate actions may recompute unpersisted lineage | Materialization and recovery policy |

## Trade-offs

Durable intermediate data consumes storage and two readers incur I/O, but their recovery and scheduling can be independent. Keep a Local Sequencer if a real data dependency exists between the operations. Use Exclusive Choice if only one implementation or product is permitted for a run. More branches do not improve throughput when all compete for the same constrained resource; evaluate both the critical path and the resource budget before increasing parallelism.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — Pools",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html",
                "note": "Pool capacity, pool_slots, queueing when slots are occupied.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
            {
                "title": "Spark 3.5.6 — RDD Programming Guide",
                "url": "https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html",
                "note": "Lazy transformations, actions and persistence/recomputation in Spark.",
            },
        ],
    },
    {
        "id": P("exclusive-choice"),
        "kind": "pattern",
        "group": G,
        "title": vi("Exclusive Choice"),
        "summary": bilingual(
            "Chọn đúng một nhánh theo điều kiện nghiệp vụ có thể tái tạo khi retry.",
            "Select exactly one branch using a reproducible business condition.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử pipeline `billing_daily` có hai bộ quy tắc tính phí. Phiên bản `v1` áp dụng cho ngày nghiệp vụ trước 15/11; `v2` áp dụng từ 15/11 trở đi. Cùng ngày triển khai, đội vận hành yêu cầu backfill ngày 14/11 chứa 100.000 hóa đơn. Lần chạy thường ngày 15/11 cũng có 100.000 hóa đơn. Mỗi nhánh tính mất 10 phút, hạn cho mỗi lần chạy là 20 phút kể từ khi bắt đầu. Nếu chọn theo ngày hệ thống, cả backfill lẫn ngày hiện tại chạy `v2`, làm thay đổi hóa đơn lịch sử. Nếu chạy cả hai và ghi cùng khóa `(business_date, invoice_id)`, kết quả cuối phụ thuộc nhánh nào commit sau. Hợp đồng yêu cầu một bộ quy tắc duy nhất cho mỗi ngày, kể cả khi retry vào ngày khác.

## Cơ chế

Exclusive Choice tạo điểm quyết định trước các nhánh. Trong ví dụ, `choose_rules` đọc `business_date` từ tham số lần chạy và quy tắc chuyển đổi đã được lưu, chọn `calc_v1` cho 14/11 và `calc_v2` cho 15/11. Quyết định và phiên bản quy tắc được ghi cùng revision của dữ liệu đầu ra. Không dùng đồng hồ hệ thống để thay thế ngày nghiệp vụ; hai khái niệm này có thể khác nhau trong backfill. Các nhánh có cùng hợp đồng đầu ra nhưng chỉ nhánh đã chọn được phép thực hiện tác động ghi. Nhánh không được chọn không đại diện cho một lỗi thiếu dữ liệu.

::fig exclusive-date-route

Airflow 2.10.5 hỗ trợ `@task.branch` hoặc branch operator để trả về định danh task được chọn. Một branch có thể chọn nhiều đường nếu lập trình như vậy, nên tính độc quyền là yêu cầu của ứng dụng, không phải bảo đảm mặc định của API. Sau hai nhánh, task `publish_billing` cần chỉ chạy khi nhánh đã chọn thành công, nhánh kia bị bỏ qua. Quy tắc mặc định `all_success` không phù hợp vì trạng thái `skipped` có thể lan tới task hội tụ. Trong cấu trúc có hai cha trực tiếp, `none_failed_min_one_success` là lựa chọn phù hợp với điều kiện này.

## Điều kiện

Phải cố định cả ngày nghiệp vụ lẫn phiên bản của chính sách định tuyến; nếu quy tắc hồi tố thay đổi, cần quyết định tạo revision mới thay vì để retry tự chọn nhánh khác. Ngày không hợp lệ hoặc thiếu quy tắc phải dẫn đến từ chối công bố, không mặc định chọn `v2` mà không ghi nhận. Nhánh công bố cần xác minh chỉ một output hợp lệ và đúng khóa ngày; trigger rule không tự xác minh số nhánh được chọn. Nếu branch đã chọn thất bại, không coi nhánh bị bỏ qua là phương án dự phòng tự động.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 08:00 | Backfill ngày 14/11 bắt đầu vào 15/11 | Hóa đơn `v1` trước đó |
| 08:01 | Định tuyến theo ngày máy, chọn `v2` | Chưa thay đổi |
| 08:11 | `v2` commit ngày 14/11 | Hóa đơn lịch sử tính sai quy tắc |
| 08:12 | Lần chạy ngày 15/11 chọn `v2` đúng | Hai ngày cùng dùng `v2` sai hợp đồng |

## Theo từng hệ thống

| Hệ thống | Chọn nhánh | Sau lựa chọn |
|---|---|---|
| Airflow 2.10.5 | Branch trả task ID; nhánh khác `skipped` | Cần trigger rule phù hợp tại hội tụ |
| AWS Step Functions | `Choice` chuyển tới state theo điều kiện; có thể khai báo `Default` | Không có lựa chọn phù hợp và không có `Default` thì lỗi |

## Trade-off

Định tuyến giúp chạy lại đúng quy tắc và giảm công việc thừa, nhưng quá nhiều nhánh nghiệp vụ làm DAG khó kiểm tra. Nếu chỉ khác một biểu thức tính và cùng yêu cầu tài nguyên, có thể đặt điều kiện trong code của một task. Nếu cần so sánh hai bộ quy tắc trước khi chuyển đổi, Parallel Split cho phép chạy cả hai vào hai đích riêng; không dùng kiểu chạy song song đó để công bố cả hai vào cùng đích chính thức.""",
            """## The problem

A fictional `billing_daily` pipeline introduces a new charging policy on November 15, 2026. Policy `v1` governs business dates before the fifteenth; `v2` applies from that date onward. On deployment day the team requests a backfill for November 14, containing 100,000 invoices. The normal November 15 run contains another 100,000. Each implementation needs ten minutes and each run has a twenty-minute deadline from its start. Routing by the current calendar date would send both runs to `v2`, silently changing historical charges. Running both implementations and writing the same `(business_date, invoice_id)` keys would make the result depend on which branch commits last. The business contract permits one policy per date, regardless of when processing actually happens.

## Mechanism

An Exclusive Choice evaluates a condition before making downstream work eligible. Here `choose_rules` consumes the business date supplied with the run and the recorded routing policy. It selects `calc_v1` for November 14 and `calc_v2` for November 15. Persist the decision and policy version alongside the output revision so retries can reproduce it. The current wall-clock date is irrelevant to that selection. Backfills and scheduled executions follow the same deterministic rule, even when they run on the same machine at the same time.

::fig exclusive-date-route

Airflow 2.10.5 supports conditional task selection using branch operators or `@task.branch`. Such a callable may select multiple tasks, so choosing exactly one is an application invariant rather than an intrinsic constraint of the API. The unselected route is skipped. A downstream `publish_billing` with the two branch tasks as direct parents needs a rule that allows one successful selected branch and the other skipped branch. The default `all_success` can propagate the skip to the merge. In this graph, `none_failed_min_one_success` expresses the required success condition.

## Preconditions

The selection must use stable inputs. Pin the business date and routing policy version, and treat retroactive rule changes as deliberate new output revisions rather than accidental differences between attempts. An invalid business date or missing policy should stop publication instead of quietly falling through to the newest implementation. The final task must verify that exactly one valid output exists for the requested date and policy; a trigger rule evaluates statuses, not the uniqueness of the selected data.

A skipped branch is intentional and does not represent missing input in this scenario. A failed selected branch, however, cannot be replaced by an unselected implementation unless a separate business policy explicitly authorizes that behavior. Otherwise a fallback would produce charges under the wrong rules.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 08:00 | November 14 backfill starts on the fifteenth | Previous `v1` invoices |
| 08:01 | Wall-clock routing selects `v2` | No change yet |
| 08:11 | `v2` commits for November 14 | Historically incorrect charges |
| 08:12 | November 15 run correctly selects `v2` | Both days use `v2`, violating policy |

## System behavior

| System | Selection | Downstream consideration |
|---|---|---|
| Airflow 2.10.5 | Branch returns task IDs; alternatives are skipped | Configure the convergence trigger rule |
| AWS Step Functions | `Choice` selects a transition using conditions; `Default` is optional | No match without a default is an error |

## Trade-offs

Explicit branches make policy transitions and replay easier to inspect, but many combinations can produce an unwieldy graph. If the only difference is a small expression within otherwise identical work, a conditional inside one task may be more maintainable. A Parallel Split is appropriate during shadow testing, where both policies run into separate destinations for comparison. It is not a substitute for exclusive publication to the official billing table.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "Data interval, logical date, separate runs and leaf-based DAG run status.",
            },
            {
                "title": "AWS Step Functions — Choice workflow state",
                "url": "https://docs.aws.amazon.com/step-functions/latest/dg/state-choice.html",
                "note": "Conditional transition; Default if no rule matches, otherwise failure.",
            },
            {
                "title": "Airflow 2.10.5 — Best Practices",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html",
                "note": "Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.",
            },
        ],
    },
    {
        "id": P("single-runner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Single Runner"),
        "summary": bilingual(
            "Giới hạn lần chạy chồng lấn khi có trạng thái phụ thuộc lần chạy trước.",
            "Prevent overlapping runs when each transition depends on shared predecessor state.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử `account_balance_hourly` duy trì một số dư tổng hợp trong PostgreSQL. Checkpoint ban đầu là `last_hour=08`, số dư 100 triệu đồng. Lô 09 bổ sung 20 triệu, lô 10 trừ 5 triệu. Kết quả đúng sau hai lô là 115 triệu và `last_hour=10`. Một lô mất 18 phút, SLA của mỗi lô là 30 phút kể từ khi dữ liệu đủ điều kiện xử lý, kể cả thời gian chờ slot. Hôm đó do lô 09 đến chậm, hai lần chạy cùng được kích hoạt lúc 10:00. Thiết kế cũ đọc số dư và checkpoint ra bộ nhớ, tính rồi ghi giá trị tuyệt đối. Cả hai đọc 100 triệu. Lô 09 ghi 120 triệu, lô 10 ghi 95 triệu. Mỗi lần ghi có thể nằm trong transaction riêng, nhưng chuỗi chuyển trạng thái vẫn sai vì lô 10 không đọc kết quả của lô 09.

## Cơ chế

Single Runner giới hạn tối đa một lần chạy của pipeline hoạt động tại một thời điểm. Với Airflow 2.10.5, đặt `max_active_runs=1` ở DAG `account_balance_hourly`; mặc định của cấu hình `[core] max_active_runs_per_dag` trong phiên bản này là 16 nếu không bị thay đổi. Đây là giới hạn số DAG run đang hoạt động, khác `max_active_tasks`, vốn giới hạn task chạy đồng thời trong các lần chạy của một DAG. Một lần chạy vẫn có thể chứa các task song song không tranh chấp trạng thái.

::fig single-run-state

Chỉ giới hạn đồng thời chưa đủ để thiết lập thứ tự lô. Tại PostgreSQL, mọi writer của số dư cần kiểm tra `last_hour` ngay trước khi áp dụng thay đổi. Ví dụ giả định bảng `account_balance` có đúng một dòng cho `account_id=1`, các lô là bất biến, phép tính delta đã được xác nhận, giá trị `amount_million` lưu số triệu đồng. Đặt cập nhật số dư và checkpoint trong cùng một transaction. Điều kiện của lô 09 là checkpoint đúng 08; lô 10 đòi 09. Nếu cập nhật trả về không dòng, tiến độ chưa hợp lệ hoặc lô đã được áp dụng, phải đọc lại trạng thái và xử lý phù hợp.

```sql
BEGIN;
UPDATE account_balance
SET amount_million = amount_million + 20, last_hour = 9
WHERE account_id = 1 AND last_hour = 8;
COMMIT;
```

PostgreSQL 16 mặc định dùng Read Committed. Với hai cập nhật cạnh tranh trên cùng dòng, lệnh đến sau có thể chờ lệnh trước và đánh giá lại điều kiện `WHERE` trên phiên bản cập nhật. Điều kiện trên giúp ngăn áp dụng lô 09 hai lần trong giả định dữ liệu bất biến; ứng dụng vẫn cần phân biệt lô trùng với checkpoint thiếu hoặc sai.

## Điều kiện

Mọi lần chạy, kể cả backfill và manual run ngoài lịch, phải tuân thủ cùng giao thức chuyển trạng thái. Giới hạn một DAG không khóa một chương trình khác ghi cùng bảng. `depends_on_past=True` có thể yêu cầu task của lần chạy trước thành công, nhưng không thay kiểm tra checkpoint nghiệp vụ. Không được đưa checkpoint sang 10 khi chưa có delta 09. Một lần chạy bị lỗi không nên tự động chặn vô hạn mà thiếu cảnh báo, retry hoặc quyết định phục hồi.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 10:00 | Hai lô đọc checkpoint 08, số dư 100 | 100 triệu |
| 10:18 | Lô 09 ghi 120 và checkpoint 09 | 120 triệu |
| 10:19 | Lô 10 ghi 95 và checkpoint 10 | 95 triệu, thiếu 20 triệu |
| Sau đó | Chạy tuần tự và kiểm tra checkpoint | 115 triệu nếu phục hồi đúng từ lô 08 |

## Trade-off

Tuần tự hóa làm backlog tăng nếu lô đến nhanh hơn khả năng xử lý. Trong ví dụ hai lô cần ít nhất 36 phút chạy nối tiếp, nên hạn tính từ lúc đến của lô 10 có thể bị vi phạm; không được che giấu bằng cách đổi cách đo SLA. Khi cần throughput cao hơn, tách trạng thái theo khóa độc lập hoặc thiết kế lại phép cập nhật để cho phép Concurrent Runner. Nếu vẫn có một số dư và checkpoint toàn cục, việc tăng số lần chạy không giải quyết phụ thuộc nghiệp vụ.""",
            """## The problem

Imagine that `account_balance_hourly` maintains one aggregate balance in PostgreSQL on November 15, 2026. Its starting checkpoint is `last_hour=08`, with a balance of 100 million VND. Batch 09 contributes another twenty million; batch 10 subtracts five million. The correct final state is 115 million with checkpoint 10. Each batch takes eighteen minutes and has a thirty-minute SLA measured from data readiness, including any queueing delay. Because batch 09 arrived late, both run requests become eligible at 10:00. In the existing implementation, each job reads the balance into memory, computes an absolute new balance, then writes it. Both read 100 million. Batch 09 writes 120 million and batch 10 subsequently writes 95 million. Each individual write can be atomic without making the sequence of state transitions correct.

## Mechanism

A Single Runner prevents more than one active execution of a pipeline at a time. In Airflow 2.10.5, set `max_active_runs=1` for `account_balance_hourly`. The documented default for `[core] max_active_runs_per_dag` in this version is 16 unless the deployment overrides it. That run limit differs from `max_active_tasks`, which controls concurrent task instances within a DAG across its runs. A single run may still contain parallel tasks that do not contend for the shared state.

::fig single-run-state

Serialization alone does not guarantee the required business order. Every writer must also check the predecessor checkpoint at the actual state transition. Assume one row with `account_id=1`, immutable input batches, a validated delta, and amounts expressed in millions. The following transaction applies batch 09 only when its predecessor is present.

```sql
BEGIN;
UPDATE account_balance
SET amount_million = amount_million + 20, last_hour = 9
WHERE account_id = 1 AND last_hour = 8;
COMMIT;
```

The application must inspect the affected row count and distinguish an already applied batch from an unexpected checkpoint. Batch 10 requires checkpoint 09. PostgreSQL 16 defaults to Read Committed isolation. A concurrent update to the same row can wait for its predecessor and re-evaluate the search condition against the updated row. Under the stated immutable-batch assumptions, this conditional update prevents a repeated application of batch 09; it is not a general-purpose replay protocol for mutable corrections.

## Preconditions

Scheduled runs, manual runs, backfills, and independent writers must obey the same transition rules. A per-DAG active-run cap is not a database-wide lock. Airflow's `depends_on_past=True` expresses a task dependency on its previous run, but does not verify the business checkpoint. Do not advance checkpoint 10 before processing delta 09. Preserve enough information to diagnose blocked transitions and decide when to retry or repair them rather than silently proceeding from invalid state.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 10:00 | Both batches read checkpoint 08 and balance 100 | 100 million |
| 10:18 | Batch 09 writes 120, checkpoint 09 | 120 million |
| 10:19 | Batch 10 writes 95, checkpoint 10 | 95 million, missing twenty million |
| Later | Ordered recovery from checkpoint 08 | 115 million when correctly repaired |

## Trade-offs

Run serialization bounds overlapping work at the cost of queueing. Here the two eighteen-minute batches require at least thirty-six minutes in sequence, so the second batch may miss its arrival-based deadline. Report that backlog rather than changing the SLA measurement. If throughput must grow, look for truly independent state keys or redesign the transition model so Concurrent Runner is safe. Adding active runs does not solve a dependency on a single global balance and checkpoint.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — Configuration Reference",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html",
                "note": "core.max_active_runs_per_dag defaults to 16; override with max_active_runs; max_active_tasks_per_dag is a "
                "separate task limit.",
            },
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "Airflow 2.10.5 — DAG Runs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html",
                "note": "Data interval, logical date, separate runs and leaf-based DAG run status.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "Read Committed default; row update waits and rechecks WHERE; Serializable may require retry.",
            },
            {
                "title": "PostgreSQL 16 — Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Transaction atomicity and visibility of committed changes within one database.",
            },
            {
                "title": "PostgreSQL 16 — Explicit Locking",
                "url": "https://www.postgresql.org/docs/16/explicit-locking.html",
                "note": "Transaction-scoped row and advisory locks; advisory locks require cooperating applications.",
            },
        ],
    },
    {
        "id": P("concurrent-runner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Concurrent Runner"),
        "summary": bilingual(
            "Chạy nhiều instance độc lập với giới hạn tài nguyên và quyền ghi theo phạm vi.",
            "Execute independent runs concurrently with bounded resources and write ownership.",
        ),
        "reading": bilingual(
            """## Bài toán

Ngày 15/11/2026, giả sử đội dữ liệu cần backfill bảng `daily_inventory` cho 12 ngày từ 01/11 đến 12/11. Mỗi ngày đọc snapshot bất biến riêng và tính mất 20 phút, ghi thay thế đúng ngày đó. Các ngày không dùng checkpoint hay số dư của nhau. Hạn hoàn tất là 120 phút kể từ 06:00. Nguồn lực được dành riêng cho backfill chỉ đủ ba tác vụ xử lý đồng thời; pipeline hàng ngày không được phép bị ảnh hưởng. Một lần chạy tuần tự mất 240 phút nếu không có thời gian chờ khác. Ngược lại, cho 12 lần chạy đồng thời có thể vượt giới hạn tài nguyên. Đề bài không yêu cầu hoàn tất các ngày theo thứ tự, nhưng không cho phép hai attempt cùng sửa đích công khai của một ngày hoặc một attempt cũ ghi đè revision mới đã được chấp thuận.

## Cơ chế

Concurrent Runner cho phép nhiều lần chạy cùng hoạt động khi phạm vi tác động độc lập. Với 12 ngày, giới hạn ba job xử lý đồng thời tạo bốn lượt, thời gian lý tưởng 4 × 20 = 80 phút. Đây là ước tính nếu tất cả job có thời gian như nhau, được cấp slot ngay và không có retry. Tại Airflow 2.10.5, đặt `max_active_runs=3` cho DAG backfill và dành một pool riêng có ba slot cho task tốn tài nguyên; mỗi task dùng một slot. Giới hạn số lần chạy và pool là hai lớp kiểm soát khác nhau. Nếu một DAG run chứa nhiều task nặng, chỉ cấu hình ba lần chạy không đủ giới hạn tổng số task nặng. Pool điều tiết task, không tự phân chia CPU tại hệ thống xử lý bên ngoài; tác vụ phải giữ quyền sử dụng slot cho tới khi công việc thực tế hoàn tất.

::fig concurrent-day-lanes

Mỗi lần chạy ghi staging riêng theo ngày, revision và attempt. Ví dụ, attempt ngày 03/11 đọc revision 7, nhưng revision 8 được phê duyệt và công bố trước khi attempt cũ ghi đích. Lúc đó phải từ chối revision 7. Khi công bố, PostgreSQL dùng transaction ngắn, khóa dòng control ứng với ngày và kiểm tra revision trước khi thay thế partition logic của ngày đó. Tất cả writer phải tuân thủ giao thức này. Với một dòng control tồn tại cho từng ngày, `SELECT ... FOR UPDATE` khóa dòng đó đến cuối transaction. Không giữ khóa trong suốt 20 phút đọc nguồn nếu có thể tính trước rồi kiểm tra phiên bản tại lúc công bố. Có thể cho nhiều attempt tính song song nhưng chỉ một attempt hợp lệ được quyền công bố mỗi thời điểm; nếu hợp đồng cấm cả việc sửa staging chung, dùng đường dẫn staging riêng và không cho attempt khác ghi vào đó.

## Điều kiện

Phải kiểm tra phạm vi đọc, ghi và trạng thái chung. Các job theo ngày độc lập về dữ liệu chưa chắc độc lập về bảng control, dung lượng I/O hay connection pool. Nếu mọi job cùng cập nhật một con trỏ `last_processed_date` bằng ngày của mình, việc chạy ngày 12 trước ngày 11 có thể đánh dấu sai các ngày chưa xử lý; lưu tiến độ riêng từng ngày. Kiểm tra revision ở cùng transaction thay thế đích để attempt cũ không vượt qua kiểm tra rồi commit sau attempt mới. Nếu không thể thực hiện điều đó ở cùng kho đích, cần một giao thức công bố khác có bảo đảm tương đương, không suy từ trạng thái Airflow.

## Hỏng ra sao

| Thời điểm | Trạng thái | Người đọc thấy gì |
|---|---|---|
| 06:00 | 12 job bắt đầu, không có giới hạn | Phiên bản cũ |
| 06:20 | Tài nguyên vượt mức, nhiều job chờ hoặc lỗi | Chỉ vài ngày mới |
| 06:40 | Hai attempt ngày 03/11 ghi chung đích không khóa | Revision có thể bị ghi đè |
| 08:00 | Hết hạn | Không có bằng chứng đủ 12 ngày |

## Trade-off

Chạy đồng thời giảm thời gian hoàn thành cả đợt nhưng tăng yêu cầu về quyền sở hữu, kiểm tra xung đột và theo dõi backlog. Chọn ba slot từ ngân sách thực tế, không từ số ngày. Đường găng 80 phút không dự báo được skew và lỗi hạ tầng; cần theo dõi thời gian chạy từng ngày. Nếu kết quả ngày sau phụ thuộc ngày trước, như Incremental Sessionizer hoặc số dư liên tục, chọn Single Runner hoặc tách thành các chuỗi độc lập theo khóa thay vì giả định mọi ngày có thể chạy song song.""",
            """## The problem

On November 15, 2026, suppose the data team must backfill `daily_inventory` for twelve dates, November 1 through November 12. Each date has its own immutable input snapshot and needs twenty minutes to compute a replacement for that date alone. There is no shared predecessor checkpoint or dependency between dates. The backfill starts at 06:00 and is due within 120 minutes. Dedicated resources can support only three heavy processing tasks simultaneously; the normal daily pipeline must remain unaffected. A serial execution would take 240 minutes without overhead. Launching all twelve jobs together would exceed the resource allocation. The dates need not finish in chronological order, but two attempts cannot concurrently modify the same published destination scope, and an older attempt must not replace a newly approved revision.

## Mechanism

A Concurrent Runner permits multiple independent executions. Three equal-duration jobs at a time require four waves for twelve dates, giving an ideal eighty-minute makespan. This assumes immediate access to capacity, the stated runtime for every date, and no retry. For Airflow 2.10.5, configure `max_active_runs=3` for the backfill DAG and assign the heavy processing tasks to a dedicated three-slot pool, using one slot per task. A run limit and a task pool address different dimensions of concurrency. If a run contains several heavy tasks, three active runs alone do not limit the total number of heavy operations to three. A pool controls task eligibility, not the CPU allocation of a remote system: each task must retain its slot for the relevant lifetime of the actual work.

::fig concurrent-day-lanes

Give each attempt an isolated staging location identified by date, revision, and attempt. For example, a November 3 attempt reads revision 7, but revision 8 is approved and published before it reaches the destination. Reject revision 7 at that point. At publication time, a short PostgreSQL transaction acquires the control row for that date, verifies the intended revision, and replaces only that date's output. Assuming a pre-existing control row per date, `SELECT ... FOR UPDATE` holds the row lock through the transaction. Every publishing writer must participate in this protocol. Computing before acquiring the publication lock avoids unnecessarily holding it for the full twenty-minute scan, provided that the transaction rechecks the version before committing.

## Preconditions

Independence must cover reads, writes, and coordination state, not just filenames. Jobs for separate dates may still compete for database connections, I/O bandwidth, and other shared resources. A global `last_processed_date` is unsafe if it interprets completion of November 12 as proof that earlier dates finished. Track progress per date instead. Place the revision check and the replacement in the same publication transaction; otherwise an old attempt may pass a check and commit after its successor. A separate storage system would require its own equivalent publication protocol. Airflow task states cannot provide such cross-system atomicity.

## Failure timeline

| Time | State | Reader sees |
|---|---|---|
| 06:00 | All twelve jobs launch without a limit | Previous revisions |
| 06:20 | Resource allocation exceeded; jobs queue or fail | Only some dates updated |
| 06:40 | Two November 3 attempts publish without coordination | Possible revision regression |
| 08:00 | Deadline | No evidence all twelve dates completed |

## Trade-offs

Bounded concurrency improves the overall completion time but introduces ownership, conflict handling, and resource-monitoring obligations. Set the pool size from actual capacity, not merely the count of available partitions. The ideal eighty-minute calculation is not a prediction of skew, retry, or infrastructure delays. If the next date depends on the previous day's state, as in some Incremental Sessionizer designs or running balances, retain a Single Runner or partition the workload into truly independent sequences rather than declaring every date parallel.""",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — Configuration Reference",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html",
                "note": "core.max_active_runs_per_dag defaults to 16; override with max_active_runs; max_active_tasks_per_dag is a "
                "separate task limit.",
            },
            {
                "title": "Airflow 2.10.5 — Pools",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html",
                "note": "Pool capacity, pool_slots, queueing when slots are occupied.",
            },
            {
                "title": "Airflow 2.10.5 — DAGs",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html",
                "note": "Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.",
            },
            {
                "title": "PostgreSQL 16 — Explicit Locking",
                "url": "https://www.postgresql.org/docs/16/explicit-locking.html",
                "note": "Transaction-scoped row and advisory locks; advisory locks require cooperating applications.",
            },
            {
                "title": "PostgreSQL 16 — Transactions",
                "url": "https://www.postgresql.org/docs/16/tutorial-transactions.html",
                "note": "Transaction atomicity and visibility of committed changes within one database.",
            },
            {
                "title": "PostgreSQL 16 — Transaction Isolation",
                "url": "https://www.postgresql.org/docs/16/transaction-iso.html",
                "note": "Read Committed default; row update waits and rechecks WHERE; Serializable may require retry.",
            },
        ],
    },
]


QUESTIONS = [
    {
        "id": "sys-ls-retry-scope",
        "title": vi("Phục hồi trước hạn công bố"),
        "kind": "single",
        "node": P("local-sequencer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Nhận diện ranh giới retry giúp tái sử dụng kết quả đã hoàn thành."),
        "tags": ["pattern:local-sequencer", "tool:airflow"],
        "prompt": vi(
            "Pipeline `daily_orders` ngày 15/11/2026 bắt đầu 06:00 với 2 triệu dòng. Nạp staging mất 18 phút, kiểm tra mất 4 phút, công bố mất 3 phút. Lúc 06:23, kết nối tới đích bị ngắt trước commit; tới 06:25 mới phục hồi. Staging `r15` và kết quả kiểm tra vẫn còn, dữ liệu nguồn bất biến. Báo cáo phải xuất trước 06:35, chỉ còn ngân sách cho một lần công bố, không được chạy lại bước kiểm tra. Khi thiết kế lại pipeline, bạn chọn ranh giới thực thi nào?"
        ),
        "hints": [
            vi("Xác định phần công việc đã hoàn thành trước khi lỗi xảy ra."),
            vi("Tính thời gian còn lại nếu kết nối phục hồi lúc 06:25."),
        ],
        "options": [
            opt(
                "Tách nạp, kiểm tra và công bố thành các task phụ thuộc; giữ `r15` để chỉ retry công bố.",
                "Đúng: công bố còn 3 phút, artifact và kết quả kiểm tra đã bền vững.",
            ),
            opt(
                "Tách bước nạp riêng; kết hợp kiểm tra và công bố thành task dùng staging đã nạp.",
                "Giữ được staging nhưng phải lặp kiểm tra, vượt ngân sách chỉ cho một lần công bố.",
            ),
            opt(
                "Tách công bố riêng nhưng luôn chạy lại nạp và kiểm tra trước khi retry để xác nhận nguồn.",
                "Nguồn đã cố định; lặp 22 phút khiến vượt hạn.",
            ),
            opt(
                "Đặt toàn bộ pipeline trong một task có retry và lưu lịch sử attempt để đối soát báo cáo.",
                "Lịch sử attempt không giúp bỏ qua 22 phút chuẩn bị.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phần nạp và kiểm tra đã tạo kết quả hợp lệ trước khi lỗi kết nối xảy ra. Nếu mỗi bước có ranh giới phục hồi độc lập, task công bố có thể dùng đúng `r15` đã kiểm tra và kết thúc khoảng 06:28. Điều này không thay đổi công thức hay điều kiện chất lượng. Tính đúng vẫn phụ thuộc vào việc giữ artifact và kết quả kiểm tra gắn với cùng revision, không chỉ vào trạng thái task."
        ),
        "tradeoff": vi(
            "Tách bước làm tăng lưu trữ trung gian và chi phí lập lịch, đổi lại giảm công việc cần lặp."
        ),
        "changes_when": vi(
            "Nếu không giữ được staging sau lỗi, phải nạp lại hoặc thiết kế cơ chế lưu bền vững."
        ),
        "follow_up": vi("Bạn sẽ lưu kết quả kiểm tra cùng revision bằng cách nào?"),
        "spoken": vi(
            "Tôi giữ lại kết quả nạp và kiểm tra. Tôi tách công bố thành bước có thể retry riêng. Khi lỗi kết nối được xử lý, tôi chỉ dùng lại revision đã xác nhận. Tôi vẫn kiểm tra đích để tránh ghi lặp."
        ),
        "pitfalls": [vi("Nhầm retry task với retry toàn DAG"), vi("Đọc staging mới nhất")],
    },
    {
        "id": "sys-ls-revision",
        "title": vi("Kết quả kiểm tra thuộc phiên bản nào"),
        "kind": "single",
        "node": P("local-sequencer"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Ràng buộc validation và publication với cùng artifact."),
        "tags": ["pattern:local-sequencer", "tool:airflow"],
        "prompt": vi(
            "Lúc 06:22 ngày 15/11/2026, `validate_stage` xác nhận 2 triệu dòng của `r15` cho `daily_orders`. Trong lúc công bố chờ kết nối PostgreSQL đến 06:25, một lần chạy sửa dữ liệu tạo `r16` trong staging. Báo cáo đang phục hồi phải tái tạo đúng `r15`; bản sửa sẽ công bố bằng lần chạy khác. Cả hai revision vẫn được lưu và có định danh riêng, nhưng bảng control hiện chỉ lưu trạng thái kiểm tra theo ngày. Bạn sẽ thay đổi cách nối ba bước và cách chọn dữ liệu công bố thế nào?"
        ),
        "hints": [
            vi("Hai lần chạy cùng ngày nhưng không nhất thiết dùng cùng nội dung."),
            vi("Xem validation đang chứng minh thuộc revision nào."),
            vi("Yêu cầu phục hồi khác với yêu cầu áp dụng bản sửa mới."),
        ],
        "options": [
            opt(
                "Lưu kết quả kiểm tra theo ngày và đọc revision mới nhất; ghi source revision vào kết quả công bố để truy vết.",
                "Truy vết được nhưng có thể công bố r16 chưa kiểm tra và trái yêu cầu tái tạo.",
            ),
            opt(
                "Lưu artifact và kết quả kiểm tra theo ngày, revision; task công bố nhận r15 và chỉ dùng kết quả của r15.",
                "Đúng: danh tính dữ liệu được bảo toàn qua task.",
            ),
            opt(
                "Đặt khóa theo ngày khi công bố, đọc revision mới nhất đã kiểm tra; dùng transaction thay thế dữ liệu đích.",
                "Khóa giải quyết tranh chấp nhưng không cố định r15.",
            ),
            opt(
                "Giữ r15 theo lần chạy, dùng trạng thái kiểm tra gần nhất của ngày; khóa ngày khi công bố để tránh tranh chấp.",
                "Cố định input nhưng validation có thể thuộc r16.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Trạng thái kiểm tra theo ngày không đủ khi ngày đó có nhiều revision. Task nạp và kiểm tra có thể đều thành công nhưng bước công bố vẫn lấy nhầm dữ liệu nếu chỉ dựa vào con trỏ hiện hành. Gắn cả artifact lẫn kết quả kiểm tra với `r15` bảo toàn quan hệ phụ thuộc giữa ba bước. Khóa và transaction ở đích giải quyết vấn đề ghi đồng thời, không thay thế được kiểm tra danh tính đầu vào."
        ),
        "tradeoff": vi(
            "Giữ nhiều revision tốn dung lượng nhưng hỗ trợ tái tạo và truy vết chính xác."
        ),
        "changes_when": vi(
            "Nếu chính sách yêu cầu tự động áp dụng bản sửa mới, phải tạo lần chạy với validation của r16."
        ),
        "follow_up": vi("Bạn sẽ xử lý khi artifact r15 bị dọn trước thời hạn retry ra sao?"),
        "spoken": vi(
            "Tôi không dùng ngày làm định danh duy nhất. Tôi chuyển revision cụ thể qua từng bước. Tôi xác minh kết quả kiểm tra thuộc đúng revision đó. Bản sửa có vòng đời công bố riêng."
        ),
        "pitfalls": [vi("Dùng con trỏ latest"), vi("Khóa ghi không cố định nguồn")],
    },
    {
        "id": "sys-ls-commit-gap",
        "title": vi("Mất xác nhận sau commit"),
        "kind": "single",
        "node": P("local-sequencer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi(
            "Phân biệt transaction đích với trạng thái task và thiết kế retry an toàn."
        ),
        "tags": ["pattern:local-sequencer", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Giả sử lỗi 06:23 của `daily_orders` ngày 15/11/2026 xảy ra sau khi PostgreSQL đã commit, nhưng trước lúc worker báo task thành công. Staging `r15` gồm 2 triệu dòng vẫn hợp lệ; hệ thống chỉ có thể sửa code công bố trong tuần này. Mỗi bản ghi công bố còn tạo một dòng trong `publication_log`, nơi nghiệp vụ yêu cầu đúng một dòng cho mỗi ngày và revision. Cả bảng đích lẫn log nằm cùng database. Người vận hành cần retry trước 06:35. Bạn chọn giao thức nào để không bỏ sót hoặc ghi lặp?"
        ),
        "hints": [
            vi("Lỗi không cho biết chắc transaction đã commit hay chưa."),
            vi("Log là một tác động nghiệp vụ, không chỉ là log kỹ thuật."),
            vi("Hai bảng nằm trong cùng phạm vi transaction."),
        ],
        "options": [
            opt(
                "Dùng transaction thay thế dữ liệu, ghi log với khóa ngày và revision trong transaction khác; khi retry, kiểm tra log trước.",
                "Có khoảng trống commit giữa dữ liệu và log.",
            ),
            opt(
                "Ghi log theo khóa ngày trước khi công bố, thay thế dữ liệu trong transaction riêng; retry bỏ qua nếu đã có log.",
                "Log có thể tồn tại khi công bố chưa xảy ra; khóa ngày không phân biệt revision.",
            ),
            opt(
                "Trong một transaction, bảo vệ revision, thay dữ liệu và ghi log duy nhất; retry đối soát bản đã commit.",
                "Đúng: hai tác động cùng commit và log nhận diện revision.",
            ),
            opt(
                "Dùng một transaction thay thế dữ liệu và append log theo attempt ID; khi retry, đọc số dòng đích để đối soát.",
                "Attempt khác nhau tạo nhiều log cho cùng revision.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Worker báo lỗi không chứng minh PostgreSQL đã rollback. Nếu dữ liệu và log thuộc hai transaction, crash giữa chúng có thể tạo bản công bố không có bằng chứng hoặc log không có dữ liệu. Khi hai bảng cùng database, có thể bảo vệ revision bằng khóa và cập nhật cả hai trong một transaction, kèm ràng buộc duy nhất cho log. Retry kiểm tra revision đã commit thay vì coi trạng thái điều phối là kết quả giao dịch."
        ),
        "tradeoff": vi(
            "Giao thức thêm khóa và index duy nhất, nhưng giảm rủi ro công bố lặp khi kết quả commit không rõ."
        ),
        "changes_when": vi(
            "Nếu log nằm ở dịch vụ khác, cần giao thức bàn giao hoặc outbox thay vì giả định transaction chung."
        ),
        "follow_up": vi("Bạn sẽ kiểm thử crash sau COMMIT nhưng trước xác nhận task thế nào?"),
        "spoken": vi(
            "Tôi coi mất xác nhận là trạng thái chưa biết. Tôi đưa dữ liệu và log vào cùng giao dịch. Tôi dùng ngày và revision làm danh tính công bố. Khi retry, tôi đối soát bản đã commit trước khi ghi tiếp."
        ),
        "pitfalls": [vi("Dùng attempt làm khóa nghiệp vụ"), vi("Ghi log trước commit")],
    },
    {
        "id": "sys-is-handoff",
        "title": vi("Nguồn đến sau lịch consumer"),
        "kind": "single",
        "node": P("isolated-sequencer"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Chọn phụ thuộc theo artifact thay cho lịch cố định."),
        "tags": ["pattern:isolated-sequencer", "tool:airflow"],
        "prompt": vi(
            "DAG `customer_segments` ngày 15/11/2026 được lên lịch lúc 07:00, tính phân khúc trong 12 phút và phải hoàn tất trước 07:30. DAG `customer_curated` do đội nền tảng sở hữu; 4 triệu hồ sơ của `r15` chỉ commit lúc 07:12, trong khi `r14` vẫn đọc được. Hai đội không thể gộp DAG và độ trễ nguồn các ngày khác không cố định. Consumer chỉ được công bố phân khúc đúng ngày nghiệp vụ. Bạn sẽ thiết lập điểm bàn giao giữa hai DAG như thế nào?"
        ),
        "hints": [
            vi("Lịch chạy của consumer không chứng minh phiên bản mới đã xuất hiện."),
            vi("Tính thời điểm hoàn tất nếu bắt đầu ngay khi r15 sẵn sàng."),
        ],
        "options": [
            opt(
                "Dời lịch consumer sang 07:15, kiểm tra số dòng nguồn rồi công bố kết quả từ phiên bản hiện hành.",
                "Đạt trong ngày này nhưng lịch cố định không đảm bảo ở ngày khác.",
            ),
            opt(
                "Giữ lịch 07:00, đọc r14 nếu r15 chưa đến và ghi cảnh báo độ trễ trong log chạy.",
                "Vi phạm hợp đồng đúng ngày, cảnh báo log không thay thế dữ liệu.",
            ),
            opt(
                "Đợi producer hoàn tất bất kỳ lần chạy nào gần nhất, sau đó đọc con trỏ mới nhất và kiểm tra đủ 4 triệu dòng.",
                "Có thể chờ nhầm ngày hoặc revision.",
            ),
            opt(
                "Đợi bàn giao đã commit đúng ngày và revision, sau đó đọc artifact tương ứng và công bố trong 12 phút.",
                "Đúng: phụ thuộc gắn với phiên bản cần dùng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Consumer cần dữ liệu của một ngày cụ thể chứ không chỉ một bảng có thể đọc. Nếu đợi `r15` đã commit, công việc bắt đầu khoảng 07:12 và hoàn tất khoảng 07:24 theo thời lượng đã cho. Hai DAG vẫn triển khai độc lập. Dời lịch cố định hoặc chờ lần chạy gần nhất chỉ phù hợp nếu có giả định mạnh hơn về thời gian và phiên bản nguồn, điều mà đề không đảm bảo."
        ),
        "tradeoff": vi(
            "Phụ thuộc theo dữ liệu giảm rủi ro đọc cũ nhưng cần cơ chế chờ và cảnh báo khi nguồn chậm."
        ),
        "changes_when": vi(
            "Nếu cả hai đội chuyển sang một DAG cùng vòng đời, có thể dùng chuỗi task nội bộ."
        ),
        "follow_up": vi("Khi r15 chưa đến lúc 07:18, bạn sẽ báo nguy cơ trễ SLA như thế nào?"),
        "spoken": vi(
            "Tôi không thay đổi lịch để đoán thời điểm nguồn sẵn sàng. Tôi chờ đúng phiên bản ngày 15. Consumer vẫn thuộc đội phân tích. Nếu nguồn chậm hơn khả năng đáp ứng SLA, tôi cảnh báo rõ thay vì dùng dữ liệu ngày trước."
        ),
        "pitfalls": [vi("Chờ theo giờ cố định"), vi("Đọc latest")],
    },
    {
        "id": "sys-is-logical-date",
        "title": vi("Ánh xạ lần chạy giữa hai DAG"),
        "kind": "single",
        "node": P("isolated-sequencer"),
        "level": M,
        "skill": "operations",
        "minutes": 6,
        "objective": vi("Phân biệt logical date, thời gian thực thi và business_date."),
        "tags": ["pattern:isolated-sequencer", "tool:airflow"],
        "prompt": vi(
            "Đội phân tích của `customers_clean` muốn dùng `ExternalTaskSensor` trên Airflow 2.10.5. Lịch producer và consumer được cấu hình sao cho hai lần chạy cần ghép ngày 15/11/2026 có logical date lần lượt là 06:00 và 07:00 trong cùng múi giờ; manifest của cả hai chỉ định ngày nghiệp vụ 15/11. Producer thực tế hoàn tất `r15` lúc 07:12. Sensor đang dùng logical date của consumer nên chờ nhầm. Hai lịch lệch một giờ cố định, không thể thay đổi; producer còn chạy backfill các ngày khác. Bạn sẽ cấu hình và xác nhận phụ thuộc nào?"
        ),
        "hints": [
            vi("Giờ task kết thúc khác với logical date của DAG run."),
            vi("Sensor cần tìm lần chạy producer cụ thể."),
            vi("Manifest vẫn cần được kiểm tra sau khi sensor thành công."),
        ],
        "options": [
            opt(
                "Đặt execution_delta một giờ để chờ producer 06:00, yêu cầu task bàn giao thành công và đối chiếu manifest ngày 15/11.",
                "Đúng: ánh xạ chính xác khoảng lệch đã biết và kiểm chứng dữ liệu.",
            ),
            opt(
                "Đặt execution_delta 12 phút theo thời gian producer hoàn thành, rồi đối chiếu manifest và revision trước khi tính.",
                "12 phút là thời gian thực tế sau 07:00, không phải độ lệch logical date.",
            ),
            opt(
                "Đổi sensor sang chờ producer thành công gần nhất, rồi kiểm tra số dòng và revision trong manifest trước khi tính.",
                "Nếu lần mới nhất là backfill khác ngày, consumer chưa được giải phóng đúng phụ thuộc cần chờ.",
            ),
            opt(
                "Giữ logical date 07:00, tăng timeout tới 07:18 rồi kiểm tra manifest ngày 15/11 trước khi công bố.",
                "Tăng timeout không sửa định danh lần chạy đang chờ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Với quan hệ lịch cố định trong đề, producer tương ứng có logical date sớm hơn consumer đúng một giờ. `execution_delta` ánh xạ tới lần chạy cần chờ; giờ 07:12 chỉ là lúc producer hoàn thành. Sensor thành công chứng minh task được theo dõi đạt trạng thái cho phép, không chứng minh đủ dữ liệu. Consumer vẫn kiểm tra ngày nghiệp vụ và revision trong manifest trước khi đọc artifact đã commit."
        ),
        "tradeoff": vi(
            "Ánh xạ lịch đơn giản nhưng dễ sai nếu lịch hoặc múi giờ thay đổi; cần kiểm thử các trường hợp biên."
        ),
        "changes_when": vi(
            "Nếu độ lệch không cố định, cần hàm ánh xạ hoặc bàn giao dựa trên artifact."
        ),
        "follow_up": vi("Bạn sẽ làm gì khi producer backfill cùng ngày với logical date khác?"),
        "spoken": vi(
            "Tôi tách logical date khỏi giờ chạy thực tế. Tôi cấu hình độ lệch đúng một giờ. Tôi theo dõi task thực sự hoàn tất bàn giao. Sau sensor, tôi kiểm tra manifest trước khi tính phân khúc."
        ),
        "pitfalls": [
            vi("Dùng giờ hoàn thành làm logical date"),
            vi("Coi sensor là kiểm tra dữ liệu"),
        ],
    },
    {
        "id": "sys-is-revisions",
        "title": vi("Hai revision trước lần chạy consumer"),
        "kind": "single",
        "node": P("isolated-sequencer"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Thiết kế bàn giao bền vững khi thông báo có thể gộp."),
        "tags": ["pattern:isolated-sequencer", "tool:airflow"],
        "prompt": vi(
            "Sau khi `customers_clean` công bố `r15` của ngày 15/11/2026 lúc 07:12, đội nền tảng phát hành thêm một revision sửa lỗi cho cùng 4 triệu hồ sơ. Consumer dùng lịch Dataset của Airflow 2.10.5; trong lúc nó đang đợi một dataset phụ khác, cả hai sự kiện cập nhật đã xuất hiện. Yêu cầu mới là phải lưu kết quả phân khúc của từng revision để phục vụ kiểm toán, không chỉ bản cuối. Artifact đều được giữ và hai đội không đổi lịch triển khai. Bạn chọn cách quản lý tiến độ tiêu thụ nào?"
        ),
        "hints": [
            vi("Số sự kiện nguồn không nhất thiết bằng số consumer run."),
            vi("Yêu cầu kiểm toán cần kết quả của từng revision."),
            vi("Xác định nơi lưu tiến độ sau khi công bố từng kết quả."),
        ],
        "options": [
            opt(
                "Mỗi consumer run đọc revision hiện hành, công bố kết quả theo revision và giữ lịch sử kết quả đã chạy thành công.",
                "Lưu lịch sử nhưng bỏ r15 nếu hai thông báo được gộp.",
            ),
            opt(
                "Ghi ledger bàn giao từng revision; mỗi run lấy các revision chưa xử lý, công bố idempotent rồi xác nhận tiến độ từng bản.",
                "Đúng: thông báo chỉ đánh thức, ledger bảo toàn danh sách việc.",
            ),
            opt(
                "Ghi ledger từng revision, đánh dấu tất cả sự kiện đã tiêu thụ lúc consumer bắt đầu; retry dựa vào trạng thái DAG run.",
                "Xác nhận trước công bố tạo nguy cơ mất một revision khi crash.",
            ),
            opt(
                "Ghi hàng đợi theo business date, ghi đè revision mới hơn khi có sửa đổi và retry công bố theo bản hiện hành.",
                "Hợp lý nếu chỉ cần bản mới nhất, nhưng không giữ từng revision.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Airflow có thể tạo một lần chạy tiêu thụ cho nhiều cập nhật đã tích lũy. Vì yêu cầu là xử lý từng revision, không thể dùng số lần chạy làm số bản đã tiêu thụ. Ledger giữ danh tính của mọi artifact đã bàn giao, còn consumer đối soát tiến độ từng bản sau khi công bố. Nếu crash giữa commit và xác nhận, lần retry phải nhận diện bản đã công bố và không tạo thêm tác động."
        ),
        "tradeoff": vi(
            "Ledger và lưu nhiều kết quả tăng chi phí nhưng cung cấp bằng chứng kiểm toán đầy đủ."
        ),
        "changes_when": vi(
            "Nếu chỉ cần trạng thái mới nhất, có thể hợp nhất các revision chưa tiêu thụ theo ngày."
        ),
        "follow_up": vi("Bạn sẽ phân biệt revision bị lỗi với revision chưa được xử lý ra sao?"),
        "spoken": vi(
            "Tôi dùng sự kiện để kích hoạt công việc. Danh sách revision cần xử lý nằm ở một ledger bền vững. Tôi công bố từng bản theo định danh riêng. Tôi chỉ xác nhận tiến độ sau khi đối soát commit."
        ),
        "pitfalls": [vi("Một event tương ứng một run"), vi("Xác nhận trước công bố")],
    },
    {
        "id": "sys-af-wait",
        "title": vi("Báo cáo chính thức khi một vùng lỗi"),
        "kind": "single",
        "node": P("aligned-fan-in"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Nhận diện khi phải chờ đủ cha bắt buộc."),
        "tags": ["pattern:aligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Bảng `daily_revenue` ngày 15/11/2026 phải tổng hợp bốn vùng. North, South và East hoàn thành lúc 06:08 với doanh thu 120, 80 và 50 triệu đồng. West lỗi, dự kiến phục hồi lúc 06:24 với 50 triệu. Bước tổng hợp cần 2 phút; hạn báo cáo là 06:30 và phải khởi động ngay khi đủ nguồn, không đợi lịch cố định. Đội tài chính cấm công bố số liệu thiếu, kể cả dưới nhãn tạm thời trong bảng này. Mỗi nhánh sẽ tạo một artifact đúng revision sau commit. Bạn chọn điều kiện khởi động bước hợp nhất nào?"
        ),
        "hints": [
            vi("Một vùng chưa đóng góp không có nghĩa doanh thu của vùng bằng không."),
            vi("Tính tổng thời gian nếu chờ West phục hồi."),
        ],
        "options": [
            opt(
                "Chạy khi ba vùng có kết quả, ghi doanh thu 250 triệu và tạo revision đầy đủ sau retry của West.",
                "Trái yêu cầu cấm công bố thiếu.",
            ),
            opt(
                "Chạy sau khi mọi nhánh kết thúc, dùng 0 cho nhánh lỗi và sửa kết quả khi nhận được artifact West.",
                "Kết thúc khác thành công; thiếu dữ liệu bị hiểu thành số 0.",
            ),
            opt(
                "Chờ cả bốn nhánh thành công và đủ artifact đúng revision, sau đó cộng 300 triệu và công bố.",
                "Đúng: đủ bốn vùng và có thể đạt 06:26.",
            ),
            opt(
                "Chạy theo lịch 06:28 nếu đủ bốn artifact hợp lệ, rồi công bố trong 2 phút; bỏ phụ thuộc task cha.",
                "Không bắt đầu ngay khi West hợp lệ, trái ràng buộc không đợi lịch cố định.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Kết quả chính thức phải bao phủ đủ bốn vùng, vì vậy 250 triệu không phải một báo cáo hợp lệ. Khi West hoàn thành 06:24, bước hợp nhất có thể bắt đầu và kết thúc khoảng 06:26 theo giả định. Điều kiện cần là thành công của mọi nhánh bắt buộc kèm kiểm tra artifact đúng revision. Một lịch cố định chỉ đoán thời điểm dữ liệu đủ, trong khi phụ thuộc mở bước gộp ngay khi điều kiện thỏa."
        ),
        "tradeoff": vi(
            "Chờ nhánh chậm nhất làm tăng độ trễ, nhưng giữ ý nghĩa của số liệu tài chính."
        ),
        "changes_when": vi(
            "Nếu nghiệp vụ chấp nhận bản tạm có độ phủ, có thể áp dụng điều kiện hội tụ khác."
        ),
        "follow_up": vi("Nếu West chỉ thành công sau 06:30, bạn sẽ công bố trạng thái nào?"),
        "spoken": vi(
            "Tôi không gán số không cho vùng chưa có dữ liệu. Tôi chờ đủ bốn nhánh. Tôi xác nhận đúng revision trước khi cộng. Nếu nguồn trễ, tôi báo trễ thay vì xuất tổng thiếu."
        ),
        "pitfalls": [vi("Nhầm thiếu với 0"), vi("Dùng lịch thay phụ thuộc")],
    },
    {
        "id": "sys-af-manifest",
        "title": vi("Đủ bốn dòng nhưng thiếu một vùng"),
        "kind": "single",
        "node": P("aligned-fan-in"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Kiểm tra tập artifact theo khóa thay vì đếm số dòng."),
        "tags": ["pattern:aligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Lúc 06:24 ngày 15/11/2026, cả bốn task vùng của `daily_revenue` đều báo thành công trên Airflow. Bảng staging có bốn dòng: North 120, South 80, East 50 và West 50 triệu đồng. Tuy nhiên, manifest cho biết dòng West mang `business_date=2026-11-14`; ba dòng còn lại mang ngày 15/11 và cùng revision yêu cầu. Bước hợp nhất chỉ còn 6 phút trước hạn, không được đọc lại nguồn để đoán West. Bạn sẽ thiết kế kiểm tra nào trước khi cho phép công bố chính thức?"
        ),
        "hints": [
            vi("Số dòng đúng không chứng minh đúng danh sách vùng của ngày."),
            vi("Trạng thái success của task và danh tính artifact là hai thông tin riêng."),
            vi("Hợp đồng không cho phép thay dữ liệu ngày trước."),
        ],
        "options": [
            opt(
                "Kiểm tra đúng bốn dòng và tổng đúng 300 triệu; ghi ngày công bố riêng để tránh lẫn với ngày nguồn.",
                "Tổng tình cờ đúng nhưng artifact West sai ngày.",
            ),
            opt(
                "Kiểm tra đủ bốn vùng và revision từng vùng, chấp nhận West ngày trước nếu số tiền không đổi.",
                "Không thể xác nhận số tiền hiện tại chỉ từ ngày trước.",
            ),
            opt(
                "Kiểm tra ngày và revision của ba dòng mới, cho phép dùng bản West gần nhất rồi mở ticket đối soát.",
                "Hợp lý cho bản tạm nhưng không đúng bảng chính thức.",
            ),
            opt(
                "Đối chiếu tập khóa ngày, revision và vùng; chặn công bố nếu West ngày 15 chưa hợp lệ.",
                "Đúng: xác minh cả danh tính và độ phủ.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Bốn dòng trong staging chỉ chứng minh số lượng bản ghi, không chứng minh rằng bốn đóng góp thuộc cùng ngày nghiệp vụ. Dòng West ngày 14 không thể thay thế West ngày 15, dù giá trị trong ví dụ trùng nhau. Task hội tụ phải so tập khóa thực tế với tập mong đợi và từ chối artifact sai revision. Nếu không có dữ liệu đúng trước hạn, báo cáo cần giữ phiên bản chính thức trước đó và cảnh báo sự cố."
        ),
        "tradeoff": vi(
            "Kiểm tra manifest tạo thêm bước xác thực nhưng ngăn lỗi dữ liệu âm thầm sau khi task báo thành công."
        ),
        "changes_when": vi(
            "Nếu nguồn cung cấp một snapshot bất biến đã xác nhận đủ bốn vùng, kiểm tra tại bước công bố có thể dùng manifest đó."
        ),
        "follow_up": vi("Bạn sẽ biểu diễn một vùng thực sự có doanh thu bằng 0 như thế nào?"),
        "spoken": vi(
            "Tôi kiểm tra khóa của từng vùng. Tôi không chỉ đếm bốn dòng hay cộng ra 300 triệu. West phải đúng ngày và revision. Nếu không, tôi chặn công bố và báo thiếu nguồn."
        ),
        "pitfalls": [vi("Đếm dòng thay tập khóa"), vi("Coi success là đầy đủ")],
    },
    {
        "id": "sys-af-capacity",
        "title": vi("Giảm đường găng mà không nới điều kiện"),
        "kind": "single",
        "node": P("aligned-fan-in"),
        "level": S,
        "skill": "cost",
        "minutes": 8,
        "objective": vi("Thiết kế tài nguyên cho hội tụ đầy đủ dưới SLA."),
        "tags": ["pattern:aligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Trong đợt chạy `daily_revenue` ngày 15/11/2026, West chỉ thành công lúc 06:24 sau retry; ba vùng khác hoàn thành 06:08. Khi phân tích lại, nhóm thấy West phải chờ pool dùng chung với một backfill không khẩn cấp. Đội hạ tầng có thể dành một slot đủ tài nguyên riêng cho retry West, thời gian hợp nhất giữ nguyên 2 phút. Báo cáo phải đủ bốn artifact cùng revision và không được lấy dữ liệu tạm. Hãy chọn phương án cho lần chạy tiếp theo, vẫn giữ ngân sách xử lý hiện tại?"
        ),
        "hints": [
            vi("Thời gian chờ tài nguyên có thể nằm trên đường găng."),
            vi("Hợp đồng số liệu không đổi vì áp lực thời gian."),
            vi("Slot dành riêng là phần ngân sách đã được cho phép."),
        ],
        "options": [
            opt(
                "Dành slot cho retry West bằng cách giới hạn backfill; giữ all_success và kiểm tra đủ bốn artifact trước khi hợp nhất.",
                "Đúng: giải quyết chờ tài nguyên mà giữ điều kiện công bố.",
            ),
            opt(
                "Dành slot cho West, cho phép hợp nhất khi ba vùng thành công; cập nhật số chính thức khi West hoàn tất.",
                "Giải quyết một phần chờ nhưng thay đổi hợp đồng công bố.",
            ),
            opt(
                "Giữ pool dùng chung, tăng số lần retry West và giữ all_success; theo dõi thời gian chờ bằng metrics.",
                "Không loại bỏ nguyên nhân cạnh tranh slot với backfill.",
            ),
            opt(
                "Dành slot cho bước hợp nhất, giữ all_success và xác thực manifest; giữ nguyên pool cho bốn vùng.",
                "Tăng ưu tiên bước sau không xử lý thời gian chờ West.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Điểm nghẽn đã được xác định ở thời gian chờ của nhánh West. Dành một slot trong ngân sách hiện có cho retry của nhánh đó làm giảm nguy cơ chờ backfill, trong khi bước hội tụ vẫn cần đủ bốn artifact đúng revision. Tăng số lần retry hoặc ưu tiên bước gộp không trực tiếp giải quyết cạnh tranh ở West. Không nên giảm điều kiện toàn vẹn chỉ để làm đẹp chỉ số thời gian."
        ),
        "tradeoff": vi(
            "Dành slot làm giảm năng lực backfill trong khung giờ báo cáo; cần điều phối ưu tiên."
        ),
        "changes_when": vi(
            "Nếu West chậm vì nguồn bên ngoài, thêm slot không giúp và cần xử lý SLA bàn giao."
        ),
        "follow_up": vi("Bạn sẽ đo queue time và runtime riêng của West như thế nào?"),
        "spoken": vi(
            "Tôi xác định thời gian chờ của nhánh chậm. Tôi dành tài nguyên cho công việc bắt buộc trong báo cáo. Tôi vẫn giữ điều kiện đủ bốn vùng. Tôi theo dõi ảnh hưởng tới backlog backfill."
        ),
        "pitfalls": [vi("Nới gate vì thiếu tài nguyên"), vi("Chỉ đo runtime")],
    },
    {
        "id": "sys-uf-quorum",
        "title": vi("Cập nhật tạm từ sáu hub"),
        "kind": "single",
        "node": P("unaligned-fan-in"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Chọn điều kiện đánh giá kết quả thiếu theo hợp đồng độ phủ."),
        "tags": ["pattern:unaligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Đến 09:08 ngày 15/11/2026, sáu trong tám hub đã commit báo cáo hợp lệ cho `delivery_kpi`, mỗi hub 1.000 đơn. H7 thất bại sau retry, H8 kết thúc do timeout. Dispatcher yêu cầu một quyết định duy nhất sau khi cả tám nhánh kết thúc, công bố trước 09:10 nếu có ít nhất sáu hub và chỉ gọi dữ liệu chính thức khi đủ tám. Dashboard có thể hiển thị danh sách hub thiếu. Bạn chọn điều kiện kích hoạt và cách công bố nào?"
        ),
        "hints": [
            vi("Mọi nhánh đã kết thúc nhưng không phải mọi nhánh đều thành công."),
            vi("Đọc ngưỡng và trạng thái công bố trong hợp đồng."),
        ],
        "options": [
            opt(
                "Chờ all_success, kiểm tra đủ tám artifact và công bố FINAL; nếu thiếu hub thì giữ phiên bản trước đó.",
                "Đúng cho báo cáo chính thức, bỏ lỡ cập nhật tạm đã được yêu cầu.",
            ),
            opt(
                "Dùng all_done, kiểm tra ít nhất sáu hub hợp lệ; công bố 6.000 đơn PROVISIONAL và danh sách H7,H8.",
                "Đúng: đợi kết thúc và áp dụng ngưỡng nghiệp vụ.",
            ),
            opt(
                "Dùng one_success, kiểm tra đủ sáu hub và xuất PROVISIONAL ngay khi task con bắt đầu; sửa bằng revision sau.",
                "Task chỉ được kích hoạt một lần khi cha đầu tiên thành công, có thể đánh giá quá sớm.",
            ),
            opt(
                "Dùng all_done, kiểm tra ít nhất sáu hub hợp lệ và công bố FINAL với độ phủ 75% kèm danh sách thiếu.",
                "Đủ điều kiện chạy nhưng sai nhãn nghiệp vụ.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Quy tắc `all_done` giúp bước đánh giá được chạy sau khi hai hub lỗi đã kết thúc, nhưng không tự xác nhận ngưỡng sáu hub. Task phải kiểm tra artifact hợp lệ, sau đó công bố 6.000 đơn dưới nhãn tạm thời và chỉ rõ H7, H8. `one_success` có thể chạy trước mốc kết thúc của tất cả cha. Đặt nhãn FINAL lúc này sẽ làm sai hợp đồng với người đọc."
        ),
        "tradeoff": vi(
            "Độ phủ được công bố rõ giúp cập nhật nhanh nhưng consumer phải hỗ trợ revision và trạng thái tạm."
        ),
        "changes_when": vi("Nếu bảng chỉ phục vụ đối soát chính thức, phải chờ đủ tám hub."),
        "follow_up": vi("Bạn sẽ xử lý nếu H8 vẫn chưa kết thúc lúc 09:08?"),
        "spoken": vi(
            "Tôi dùng điều kiện tất cả cha đã kết thúc. Tôi kiểm tra ngưỡng nghiệp vụ trong task hội tụ. Sáu hub đủ cho bản tạm chứ chưa đủ cho bản chính thức. Tôi công bố danh sách thiếu cùng số liệu."
        ),
        "pitfalls": [vi("Nhầm all_done với quorum"), vi("Gắn FINAL cho dữ liệu thiếu")],
    },
    {
        "id": "sys-uf-repair",
        "title": vi("Bổ sung dữ liệu vào bản tạm"),
        "kind": "single",
        "node": P("unaligned-fan-in"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Sửa partial result theo phạm vi revision, không cộng lặp."),
        "tags": ["pattern:unaligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Bản `p1` của `delivery_kpi` ngày 15/11/2026 đã công bố 6.000 đơn lúc 09:10, thiếu H7 và H8. Đến 09:18, cả hai hub phục hồi và có đủ tám artifact, mỗi hub 1.000 đơn. Ngoài tổng đơn, dashboard tính tỷ lệ giao đúng hạn từ số đơn đúng hạn và tổng đơn. Bước sửa phải công bố FINAL và chạy lại an toàn nếu worker chết sau commit; đích có duy nhất một kết quả hiện hành cho mỗi ngày và lịch sử revision được giữ riêng. Bạn chọn cách tính và công bố bản sửa nào?"
        ),
        "hints": [
            vi("Tập artifact đầy đủ bao gồm lại sáu hub của p1."),
            vi("Tỷ lệ cần tử số và mẫu số đúng, không cộng phần trăm."),
            vi("Retry có thể xảy ra sau khi bản sửa đã commit."),
        ],
        "options": [
            opt(
                "Tính đủ tám hub, lấy tổng đơn mới rồi cộng vào tổng p1; lưu revision riêng và đánh dấu FINAL khi commit.",
                "Cộng 8.000 vào 6.000 tạo tổng 14.000.",
            ),
            opt(
                "Cộng hai hub thiếu vào tổng p1 và lấy trung bình tỷ lệ của p1 với hai hub; ghi đè theo ngày, revision.",
                "Trung bình không trọng số sai nếu số mẫu khác nhau.",
            ),
            opt(
                "Tính lại tử số và mẫu số từ tám artifact; công bố p2 thay p1 theo ngày, revision và kiểm tra retry.",
                "Đúng: tổng 8.000, tỷ lệ theo mẫu số thực tế và có định danh bản sửa.",
            ),
            opt(
                "Tính đủ tám hub và ghi đè đúng ngày; giữ trạng thái PROVISIONAL để tránh thay đổi hợp đồng consumer đang đọc.",
                "Tính đúng nhưng trái yêu cầu chính thức khi đủ tám.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Khi đã đủ artifact, việc tính lại cho cùng ngày tạo một kết quả hoàn chỉnh gồm cả sáu hub cũ lẫn hai hub vừa phục hồi. Không cộng toàn bộ kết quả mới vào `p1`, vì các đóng góp cũ sẽ được tính hai lần. Tỷ lệ cần tính từ tổng tử số và mẫu số. Công bố `p2` với trạng thái FINAL và định danh revision cho phép retry đối soát lần commit trước."
        ),
        "tradeoff": vi(
            "Tính lại cả tám hub tốn thêm công việc nhưng đơn giản hóa tính đúng và phục hồi khi retry."
        ),
        "changes_when": vi(
            "Nếu chỉ lưu các thành phần cộng được theo hub với khóa duy nhất, có thể cập nhật riêng phần thiếu rồi tính lại tỷ lệ."
        ),
        "follow_up": vi("Bạn sẽ giữ lịch sử p1 và p2 trong cùng hay khác bảng?"),
        "spoken": vi(
            "Tôi xem p2 là kết quả thay thế p1. Tôi dùng đủ tám artifact để tính lại tử số và mẫu số. Tôi giữ định danh revision trong lịch sử. Retry không được cộng lại số đơn đã ghi."
        ),
        "pitfalls": [vi("Append tổng mới vào tổng cũ"), vi("Cộng phần trăm")],
    },
    {
        "id": "sys-uf-status",
        "title": vi("DAG xanh nhưng dữ liệu thiếu"),
        "kind": "single",
        "node": P("unaligned-fan-in"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Tách trạng thái điều phối khỏi tình trạng nghiệp vụ và bảo vệ cảnh báo."),
        "tags": ["pattern:unaligned-fan-in", "tool:airflow"],
        "prompt": vi(
            "Trên Airflow 2.10.5, lần chạy `delivery_kpi` ngày 15/11/2026 có H7 thất bại và H8 timeout lúc 09:08. Task cuối dùng all_done, xác nhận sáu artifact rồi công bố p1 tạm thời đúng hạn. DAG run hiển thị success, trong khi đội vận hành chỉ nhận cảnh báo khi DAG failed. Họ phải nhận cảnh báo thiếu hub ngay cả khi bản tạm được phép công bố; không được làm p1 biến mất hoặc đánh dấu mọi bản tạm là FINAL. Chỉ được sửa logic cảnh báo và metadata trong tuần này. Bạn chọn thiết kế nào?"
        ),
        "hints": [
            vi("DAG run có thể được đánh giá theo các task lá."),
            vi("Thành công công bố tạm không đồng nghĩa nguồn đầy đủ."),
            vi("Cần lưu đủ bằng chứng để cảnh báo tồn tại qua retry."),
        ],
        "options": [
            opt(
                "Đổi task cuối sang all_success và cảnh báo DAG failed; lưu p1 riêng nếu sáu artifact đã sẵn sàng.",
                "Bước công bố hiện tại sẽ không chạy; vượt phạm vi thay đổi và hợp đồng p1.",
            ),
            opt(
                "Giữ all_done, đổi dashboard đọc DAG state và coi success là đầy đủ; cảnh báo bằng số lỗi task trong log.",
                "Không tách trạng thái nghiệp vụ và có thể bỏ lỡ cảnh báo cần gửi.",
            ),
            opt(
                "Giữ all_done, ghi trạng thái tạm trong bảng; gửi cảnh báo chỉ khi p1 không đạt ngưỡng sáu hub.",
                "Đạt ngưỡng nhưng vẫn thiếu hub, trái yêu cầu cảnh báo.",
            ),
            opt(
                "Giữ all_done và p1, lưu trạng thái cùng danh sách thiếu; cảnh báo theo coverage với khóa chống lặp.",
                "Đúng: trạng thái công bố và cảnh báo độc lập với DAG success.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Airflow có thể đánh dấu DAG run thành công khi các task lá thành công hoặc bị bỏ qua, kể cả khi một lỗi đã xảy ra ở giữa. Vì bước công bố tạm thực sự thành công, không nên dùng việc đổi trigger rule để làm mất p1. Hãy ghi nhận trạng thái và độ phủ tại hợp đồng dữ liệu, phát cảnh báo dựa trên danh sách thiếu, rồi đối soát và đóng cảnh báo khi p2 đầy đủ."
        ),
        "tradeoff": vi(
            "Thêm giám sát nghiệp vụ và khóa cảnh báo tăng chi phí vận hành nhưng tránh bỏ sót lỗi bị che bởi trạng thái DAG."
        ),
        "changes_when": vi(
            "Nếu quy định yêu cầu DAG failed khi có bất kỳ hub lỗi, có thể bổ sung đường đánh giá lỗi riêng mà vẫn giữ artifact tạm."
        ),
        "follow_up": vi("Bạn sẽ liên kết cảnh báo p1 với lần phục hồi p2 thế nào?"),
        "spoken": vi(
            "Tôi giữ trạng thái công bố tạm đúng như nghiệp vụ yêu cầu. Tôi không coi DAG xanh là đủ dữ liệu. Tôi tạo cảnh báo dựa trên danh sách hub thiếu. Khi bản chính thức được công bố, tôi đối soát và đóng cảnh báo."
        ),
        "pitfalls": [vi("Chỉ giám sát DAG failed"), vi("Đánh đồng PROVISIONAL với lỗi công bố")],
    },
    {
        "id": "sys-ps-critical-path",
        "title": vi("Hai sản phẩm từ một snapshot"),
        "kind": "single",
        "node": P("parallel-split"),
        "level": J,
        "skill": "cost",
        "minutes": 4,
        "objective": vi("Tính đường găng và chọn cấu trúc chia nhánh độc lập."),
        "tags": ["pattern:parallel-split", "tool:airflow"],
        "prompt": vi(
            "Pipeline `orders_curated` ngày 15/11/2026 bắt đầu 06:00, chuẩn bị snapshot s15 gồm 5 triệu đơn trong 20 phút và đọc 200 GB nguồn. Báo cáo bán hàng cần thêm 12 phút, đặc trưng gian lận cần 18 phút. Hai nhánh không dùng kết quả của nhau, có hai worker đủ tài nguyên, cùng phải hoàn thành trước 06:45 và chỉ được chuẩn bị nguồn thô một lần. Mỗi nhánh có đích riêng; không cần công bố đồng thời. Bạn chọn đồ thị thực thi nào và thời điểm hoàn thành lý tưởng?"
        ),
        "hints": [
            vi("Hai nhánh có cùng đầu vào nhưng không phụ thuộc nhau."),
            vi("Tính độ dài đường đi lâu nhất thay vì cộng tất cả task."),
        ],
        "options": [
            opt(
                "Chuẩn bị s15 một lần, chạy hai nhánh độc lập sau cha; thời gian lý tưởng là 38 phút, hoàn tất 06:38.",
                "Đúng: 20 + max(12,18).",
            ),
            opt(
                "Chuẩn bị s15 một lần, chạy bán hàng trước gian lận để tận dụng chung artifact; hoàn tất 06:50.",
                "Đúng dữ liệu nhưng vượt hạn vì phụ thuộc giả.",
            ),
            opt(
                "Chạy hai pipeline riêng, mỗi pipeline chuẩn bị s15 rồi tính sản phẩm; thời gian lý tưởng là 38 phút.",
                "Có thể đạt thời gian nhưng chuẩn bị nguồn hai lần.",
            ),
            opt(
                "Chuẩn bị s15 một lần, chỉ chạy nhánh 18 phút rồi chạy nhánh còn lại khi có yêu cầu; hoàn tất trước 06:45.",
                "Không có bảo đảm cả hai sản phẩm đúng hạn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Bước chuẩn bị là phụ thuộc thực sự của cả hai sản phẩm, trong khi hai nhánh không cần kết quả của nhau. Khi đủ hai worker, phần sau bước chuẩn bị có thể chạy đồng thời, nên đường găng dài 20 cộng 18, tức 38 phút. Lịch tuần tự mất 50 phút. Tách thành hai pipeline đọc nguồn riêng có thể đạt thời gian nhưng vi phạm giới hạn chỉ chuẩn bị một lần."
        ),
        "tradeoff": vi(
            "Giữ artifact chung tăng lưu trữ trung gian và I/O đọc, nhưng giảm tính toán lặp và thời gian hoàn tất."
        ),
        "changes_when": vi(
            "Nếu chỉ có một worker đủ sức chạy một nhánh, đường găng lý tưởng không còn là 38 phút."
        ),
        "follow_up": vi("Bạn sẽ đo thời gian chờ pool để kiểm tra giả định này thế nào?"),
        "spoken": vi(
            "Tôi chuẩn bị snapshot một lần. Tôi cho hai sản phẩm đọc cùng artifact. Vì chúng không phụ thuộc nhau, tôi bỏ cạnh tuần tự. Tôi chỉ kỳ vọng 38 phút nếu tài nguyên đủ."
        ),
        "pitfalls": [vi("Cộng thời gian mọi nhánh"), vi("Đọc nguồn riêng mỗi nhánh")],
    },
    {
        "id": "sys-ps-retry-branch",
        "title": vi("Phục hồi một sản phẩm"),
        "kind": "single",
        "node": P("parallel-split"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Giữ cô lập lỗi của từng consumer và phiên bản chung."),
        "tags": ["pattern:parallel-split", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, `sales_dashboard` hoàn tất 06:32 từ s15 của `orders_curated`. Đến 06:38, `fraud_features` mất kết nối trước commit và cần retry khi dịch vụ phục hồi. Snapshot s15 vẫn giữ đủ 5 triệu đơn, còn s16 mới xuất hiện ở nguồn thô. Nghiệp vụ yêu cầu hai sản phẩm dùng s15; báo cáo bán hàng được phép tồn tại độc lập và không được sửa lại trong lần phục hồi. Nhóm có ngân sách cho đúng một lần chạy fraud, không được lặp bước chuẩn bị 200 GB. Bạn chọn phạm vi retry nào?"
        ),
        "hints": [
            vi("Lỗi một nhánh không làm mất giá trị artifact chung."),
            vi("Hai sản phẩm phải giữ cùng source revision."),
            vi("Không có yêu cầu commit đồng thời hai đích."),
        ],
        "options": [
            opt(
                "Retry riêng fraud từ s16 mới nhất, ghi source revision trong đích; giữ sales s15 để tránh ghi lại sản phẩm thành công.",
                "Giữ độc lập nhưng hai sản phẩm dùng nguồn khác revision.",
            ),
            opt(
                "Retry riêng fraud từ artifact s15, giữ sales đã công bố và xác nhận commit của fraud theo revision.",
                "Đúng: giữ input chung và cô lập lỗi.",
            ),
            opt(
                "Retry cả hai nhánh từ artifact s15, ghi đè idempotent hai đích; không chạy lại bước chuẩn bị.",
                "Giữ đúng revision nhưng vi phạm ngân sách và yêu cầu không sửa sales.",
            ),
            opt(
                "Chạy lại chuẩn bị từ nguồn s15 rồi retry fraud; giữ kết quả sales và đối chiếu manifest mới.",
                "Lặp bước chuẩn bị 200 GB trái ngân sách.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Artifact s15 đã được chuẩn bị và không bị mất khi nhánh gian lận thất bại. Do hai sản phẩm có đích riêng, có thể phục hồi đúng nhánh lỗi mà không sửa báo cáo bán hàng đã công bố. Đọc s16 sẽ khiến hai đầu ra của lần chạy không còn dùng cùng phiên bản. Cần giữ artifact đủ lâu và kiểm tra revision tại đích khi retry, nhất là nếu lần commit trước không rõ kết quả."
        ),
        "tradeoff": vi(
            "Lưu s15 qua thời hạn retry tốn dung lượng nhưng tránh đọc lại nguồn và thay đổi đầu vào."
        ),
        "changes_when": vi(
            "Nếu hai sản phẩm phải công bố cùng lúc, cần thêm điểm hội tụ và giao thức công bố chung."
        ),
        "follow_up": vi("Bạn sẽ dọn s15 dựa trên tiến độ của cả hai consumer thế nào?"),
        "spoken": vi(
            "Tôi giữ bản bán hàng đã thành công. Tôi chỉ chạy lại nhánh gian lận. Tôi cố định nguồn ở s15 và kiểm tra đích trước khi ghi. Nếu cần công bố chung, tôi thiết kế một điểm hội tụ riêng."
        ),
        "pitfalls": [vi("Retry toàn DAG"), vi("Đọc snapshot mới khi retry")],
    },
    {
        "id": "sys-ps-pool",
        "title": vi("Đồ thị song song nhưng task vẫn xếp hàng"),
        "kind": "single",
        "node": P("parallel-split"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Phân biệt dependency graph và năng lực thực thi thực tế."),
        "tags": ["pattern:parallel-split", "tool:airflow"],
        "prompt": vi(
            "Ở `orders_curated` ngày 15/11/2026, s15 được chuẩn bị xong 06:20; hai nhánh 12 và 18 phút đều đủ điều kiện chạy. Airflow 2.10.5 có hai worker rảnh, nhưng pool của hai task chỉ có một slot nên chúng chạy lần lượt. Nguồn và hai đích đã được kiểm thử chịu được hai tác vụ đồng thời; đội hạ tầng cho phép tăng đúng một slot dành riêng. Hạn 06:45 và giới hạn chỉ chuẩn bị 200 GB một lần không đổi. Bạn chọn điều chỉnh nào để khôi phục đường găng dự kiến?"
        ),
        "hints": [
            vi("Không có cạnh nối tuần tự giữa hai task con."),
            vi("Worker rảnh chưa đủ nếu pool đã hết slot."),
            vi("Mỗi nhánh đang chiếm một slot trong khi chạy."),
        ],
        "options": [
            opt(
                "Tăng max_active_runs của DAG lên hai, giữ pool một slot và hai task con cùng phụ thuộc prepare_orders.",
                "Giới hạn số run không giải quyết pool thiếu slot.",
            ),
            opt(
                "Tăng số worker lên ba, giữ pool một slot và đánh giá SLA bằng thời gian task chạy thực tế.",
                "Worker thêm không làm task vượt qua giới hạn pool.",
            ),
            opt(
                "Tăng pool dành riêng lên hai slot, giữ một slot mỗi task và graph hiện tại; theo dõi queue time của hai nhánh.",
                "Đúng: giải quyết điểm nghẽn pool dưới ngân sách.",
            ),
            opt(
                "Tạo hai DAG có pool riêng một slot nhưng mỗi DAG tự chuẩn bị dữ liệu s15 trước khi chạy nhánh của mình.",
                "Song song được nhưng lặp chuẩn bị nguồn.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Các cạnh trong DAG chỉ xác định khi nào task đủ điều kiện thực thi. Hai nhánh có thể sẵn sàng cùng lúc mà vẫn phải xếp hàng vì pool chỉ chứa một slot. Trong tình huống tài nguyên đã được kiểm thử, cấp thêm đúng một slot cho pool cho phép hai task chạy đồng thời mà không lặp chuẩn bị nguồn. Cần đo thời gian chờ để xác nhận cải thiện, không chỉ so thời lượng chạy của task."
        ),
        "tradeoff": vi(
            "Đồng thời làm tăng nhu cầu tài nguyên tại đích, nên chỉ tăng slot trong giới hạn đã xác nhận."
        ),
        "changes_when": vi(
            "Nếu đích không chịu hai writer cùng lúc, cần giữ giới hạn và xem lại SLA hoặc cách tách phạm vi."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm tra task có giữ slot tới khi công việc bên ngoài hoàn tất không?"
        ),
        "spoken": vi(
            "Tôi phân biệt task sẵn sàng với task có tài nguyên. Pool đang là giới hạn thực tế. Tôi tăng một slot trong ngân sách đã xác nhận. Tôi đo lại thời gian chờ và thời gian hoàn thành cả hai sản phẩm."
        ),
        "pitfalls": [vi("Nhầm max_active_runs với pool"), vi("Chỉ tăng worker")],
    },
    {
        "id": "sys-ec-cutover",
        "title": vi("Backfill đi qua ngày chuyển quy tắc"),
        "kind": "single",
        "node": P("exclusive-choice"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Chọn nhánh theo business date chứ không theo đồng hồ máy."),
        "tags": ["pattern:exclusive-choice", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, `billing_daily` chuyển từ bộ quy tắc v1 sang v2. V1 áp dụng cho ngày nghiệp vụ trước 15/11, v2 từ 15/11 trở đi. Đội vận hành chạy lại 100.000 hóa đơn của ngày 14/11 và đồng thời tính 100.000 hóa đơn ngày 15/11. Mỗi lần chạy chỉ được ghi một kết quả chính thức, trong 20 phút; mỗi bộ tính mất 10 phút. Cách định tuyến phải dùng được cho cả lần chạy thường và backfill mọi ngày sau này. Bạn chọn phương án định tuyến nào?"
        ),
        "hints": [
            vi("Ngày xử lý thực tế khác ngày mà hóa đơn phát sinh."),
            vi("Mỗi ngày được gắn với đúng một phiên bản quy tắc."),
        ],
        "options": [
            opt(
                "Chọn v2 cho mọi lần chạy từ lúc triển khai, lưu ngày nghiệp vụ và revision trên từng hóa đơn để kiểm toán.",
                "Truy vết được nhưng áp dụng sai quy tắc cho ngày 14.",
            ),
            opt(
                "Chọn v1 cho mọi backfill, v2 cho mọi lần chạy theo lịch, giữ khóa ngày và invoice_id ở đích.",
                "Backfill ngày 15 hoặc muộn hơn sẽ chọn sai; yêu cầu định tuyến ổn định theo ngày.",
            ),
            opt(
                "Chạy cả v1 và v2 vào cùng đích theo khóa invoice; lựa chọn bản kết thúc trước để đáp ứng hạn công bố.",
                "Kết quả phụ thuộc runtime, không phụ thuộc chính sách.",
            ),
            opt(
                "Chọn v1 cho ngày 14 và v2 cho ngày 15 dựa trên business date; lưu phiên bản quy tắc cùng output.",
                "Đúng: phản ánh quy tắc có hiệu lực và có thể tái tạo.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Thời điểm chạy backfill không phải thời điểm có hiệu lực của quy tắc tính phí. Cả hai lần chạy diễn ra ngày 15 nhưng thuộc hai ngày nghiệp vụ khác nhau. Định tuyến theo ngày nghiệp vụ chọn đúng v1 và v2, đồng thời chỉ tạo một kết quả chính thức cho mỗi khóa. Dùng loại run hoặc giờ triển khai thay ngày nghiệp vụ sẽ sai khi chạy lại những ngày khác sau này."
        ),
        "tradeoff": vi("Cần giữ phiên bản chính sách và mã tính cũ trong suốt thời hạn backfill."),
        "changes_when": vi(
            "Nếu nghiệp vụ cho phép tính lại toàn lịch sử theo v2, phải thay hợp đồng và tạo revision rõ ràng."
        ),
        "follow_up": vi("Bạn sẽ xử lý ngày nghiệp vụ không hợp lệ ở điểm định tuyến ra sao?"),
        "spoken": vi(
            "Tôi chọn theo ngày nghiệp vụ. Backfill ngày 14 vẫn dùng v1. Ngày 15 dùng v2 dù chạy lại sau này. Tôi lưu phiên bản chính sách để có thể tái tạo hóa đơn."
        ),
        "pitfalls": [vi("Chọn theo giờ hệ thống"), vi("Chọn theo loại manual run")],
    },
    {
        "id": "sys-ec-join-rule",
        "title": vi("Nhánh bỏ qua làm task công bố bị bỏ qua"),
        "kind": "single",
        "node": P("exclusive-choice"),
        "level": M,
        "skill": "operations",
        "minutes": 6,
        "objective": vi("Chọn trigger rule đúng sau phân nhánh độc quyền."),
        "tags": ["pattern:exclusive-choice", "tool:airflow"],
        "prompt": vi(
            "Trong DAG `billing_daily` ngày 15/11/2026, task quyết định chỉ chọn calc_v2 cho ngày nghiệp vụ 15/11. Calc_v2 thành công sau 10 phút và calc_v1 có trạng thái skipped. Hai task này là cha trực tiếp duy nhất của publish_billing, hiện dùng all_success nên công bố bị bỏ qua. Đích cần đúng một artifact hợp lệ; phải chờ trạng thái kết thúc của cả hai cha và không được công bố nếu có cha failed hoặc cả hai skipped. Không thay đổi đồ thị hoặc cách chọn nhánh, chỉ sửa trigger rule và kiểm tra artifact. Bạn chọn cấu hình nào?"
        ),
        "hints": [
            vi("Skipped là trạng thái có chủ đích của nhánh không được chọn."),
            vi("Phân biệt nhánh skipped với nhánh đã chạy nhưng failed."),
            vi("Cần ít nhất một nhánh thực sự thành công."),
        ],
        "options": [
            opt(
                "Dùng none_failed_min_one_success, kiểm tra đúng một artifact của nhánh được chọn trước khi công bố ngày 15/11.",
                "Đúng: chấp nhận skipped nhưng không chấp nhận failed hoặc cả hai skipped.",
            ),
            opt(
                "Dùng all_done, kiểm tra đúng ngày và revision của artifact; nếu đã tồn tại ở staging thì công bố.",
                "Không đảm bảo nhánh được chọn thành công; artifact có thể từ attempt lỗi.",
            ),
            opt(
                "Dùng none_failed, kiểm tra ngày và revision; cho phép giữ output cũ nếu cả hai nhánh skipped.",
                "Cho phép không có nhánh thành công, trái hợp đồng.",
            ),
            opt(
                "Dùng one_success, kiểm tra artifact hợp lệ; cho phép công bố ngay cả khi cha còn lại chưa kết thúc.",
                "Không bảo đảm không có cha thất bại hoặc công bố sau khi cả hai kết thúc.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Trong nhánh độc quyền, một task bị skipped là kết quả dự kiến chứ không phải lỗi nguồn. Quy tắc all_success vẫn yêu cầu mọi cha thành công nên task công bố bị bỏ qua. Với hai cha trực tiếp, none_failed_min_one_success cho phép một cha thành công và cha còn lại skipped, đồng thời không chấp nhận failed. Task vẫn phải xác minh đúng một artifact thuộc chính nhánh được chọn, vì trigger rule không kiểm tra dữ liệu."
        ),
        "tradeoff": vi(
            "Quy tắc hội tụ phù hợp làm graph rõ hơn nhưng vẫn cần kiểm tra tính độc quyền của đầu ra."
        ),
        "changes_when": vi(
            "Nếu cần chạy cả hai nhánh để so sánh, phải thay hợp đồng và điều kiện hội tụ."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm thử trường hợp cả hai nhánh skipped do lỗi định tuyến thế nào?"
        ),
        "spoken": vi(
            "Tôi phân biệt skipped có chủ đích và failed. Tôi chọn quy tắc yêu cầu ít nhất một thành công và không có lỗi. Tôi xác minh đúng một artifact. Tôi không công bố nếu nhánh được chọn không thành công."
        ),
        "pitfalls": [vi("Giữ all_success sau branch"), vi("Dùng all_done như bảo đảm success")],
    },
    {
        "id": "sys-ec-policy-replay",
        "title": vi("Retry sau khi chính sách đổi"),
        "kind": "single",
        "node": P("exclusive-choice"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Giữ định danh chính sách để phân biệt replay và correction."),
        "tags": ["pattern:exclusive-choice", "tool:airflow"],
        "prompt": vi(
            "Backfill 100.000 hóa đơn ngày 14/11/2026 của `billing_daily` chọn v1 theo quy tắc chuyển đổi ngày 15/11. Sau attempt đầu, đội nghiệp vụ phê duyệt một chính sách mới có hiệu lực hồi tố, nhưng yêu cầu retry của revision đang chạy phải tái tạo đúng v1. Chính sách hồi tố chỉ được áp dụng bằng một revision sửa riêng có phê duyệt. Cả hai bộ mã còn khả dụng và đích hỗ trợ lưu lịch sử. Không tăng số nhánh cho mỗi lần chạy. Bạn sẽ lưu và dùng quyết định định tuyến thế nào?"
        ),
        "hints": [
            vi("Retry cùng revision khác với yêu cầu sửa lịch sử."),
            vi("Business date cố định chưa đủ nếu bảng chính sách có thể đổi."),
            vi("Cả hai phiên bản mã còn được lưu."),
        ],
        "options": [
            opt(
                "Giữ business date và luôn tra bảng chính sách hiện tại, lưu version thực tế mỗi attempt để có thể kiểm toán.",
                "Ghi nhận được thay đổi nhưng không tái tạo quyết định v1.",
            ),
            opt(
                "Giữ business date cùng phiên bản chính sách đã chọn theo revision; retry dùng v1, sửa hồi tố bằng revision mới.",
                "Đúng: tái tạo và thay đổi được tách rõ.",
            ),
            opt(
                "Giữ business date và pin chính sách ở cấp ngày vĩnh viễn; mọi lần chạy ngày 14 kể cả correction đều dùng v1.",
                "Replay đúng nhưng không cho phép correction đã phê duyệt.",
            ),
            opt(
                "Chạy cả hai phiên bản vào staging, chọn kết quả giống attempt trước cho retry và chọn bản mới cho correction.",
                "Có thể đối soát nhưng vi phạm giới hạn một nhánh mỗi run.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Ngày nghiệp vụ chỉ đủ để định tuyến khi chính sách không thay đổi. Nếu một chính sách hồi tố được cập nhật trong lúc phục hồi, cùng ngày có thể trỏ sang bộ quy tắc khác. Pin phiên bản chính sách theo revision giúp retry tái tạo v1. Khi nghiệp vụ muốn tính lại lịch sử, tạo revision sửa riêng và lưu quyết định mới. Nhờ đó, lịch sử không bị thay đổi ngầm qua một lần retry."
        ),
        "tradeoff": vi(
            "Lưu mã và chính sách cũ làm tăng chi phí bảo trì nhưng cho phép giải thích và tái tạo hóa đơn."
        ),
        "changes_when": vi(
            "Nếu không cần tái tạo lịch sử mà chỉ cần bản mới nhất, có thể định tuyến theo chính sách hiện hành có ghi revision."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra artifact công bố có đúng policy_version đã pin thế nào?"),
        "spoken": vi(
            "Tôi lưu chính sách đã chọn cùng revision. Retry không được tự tra quy tắc mới. Tôi giữ v1 để tái tạo kết quả. Khi có phê duyệt hồi tố, tôi tạo revision mới thay vì thay đổi attempt cũ."
        ),
        "pitfalls": [vi("Pin ngày nhưng không pin policy"), vi("Nhầm replay với correction")],
    },
    {
        "id": "sys-sr-overlap",
        "title": vi("Hai lô đọc cùng số dư"),
        "kind": "single",
        "node": P("single-runner"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 4,
        "objective": vi("Nhận diện mất cập nhật khi các lần chạy chia sẻ trạng thái trước."),
        "tags": ["pattern:single-runner", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, `account_balance_hourly` có số dư 100 triệu và checkpoint 08. Lô 09 cộng 20 triệu, lô 10 trừ 5 triệu; cả hai yêu cầu chạy đến lúc 10:00. Hai run đọc cùng checkpoint rồi ghi số dư tuyệt đối, khiến đích cuối là 95 triệu thay vì 115. Chưa thể đổi mô hình tính delta trong tuần này, nhưng có thể chỉnh DAG và kiểm tra checkpoint trước khi ghi. Mỗi lô mất 18 phút; nghiệp vụ ưu tiên đúng thứ tự hơn SLA. Bạn chọn cấu hình nào?"
        ),
        "hints": [
            vi("Lô 10 cần số dư sau khi lô 09 hoàn tất."),
            vi("Đếm số DAG run có thể hoạt động cùng lúc, không chỉ số task trong một run."),
        ],
        "options": [
            opt(
                "Giữ hai run đồng thời, thêm transaction cho từng lần ghi số dư tuyệt đối và lưu checkpoint cùng số dư.",
                "Transaction từng lần ghi không bảo đảm phép tính đọc đúng trạng thái.",
            ),
            opt(
                "Đặt max_active_runs=1, cho run nào được chọn trước cập nhật checkpoint và số dư; retry khi ghi lỗi.",
                "Không bảo đảm thứ tự nghiệp vụ nếu lô 10 được chọn trước.",
            ),
            opt(
                "Đặt max_active_runs=1, kiểm tra checkpoint tiền nhiệm và chỉ cho phép lô 09 rồi lô 10 chuyển trạng thái.",
                "Đúng: hạn chế chồng lấn và kiểm tra thứ tự nghiệp vụ.",
            ),
            opt(
                "Giữ hai run đồng thời, đặt depends_on_past cho task công bố nhưng cho hai run đọc số dư ngay lúc bắt đầu.",
                "Task công bố có thể tuần tự nhưng giá trị tuyệt đối vẫn được tính từ trạng thái cũ.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Hai lần chạy đọc cùng 100 triệu trước khi một lô cập nhật trạng thái, nên phép ghi cuối làm mất đóng góp của lô 09. Giới hạn một DAG run hoạt động giúp tránh chồng lấn trong DAG, nhưng thứ tự vẫn cần kiểm tra checkpoint 08 rồi 09. Với các lô tuần tự, trạng thái đi từ 100 đến 120 rồi 115 triệu. Tính nguyên tử của mỗi lần ghi riêng lẻ không thay thế thứ tự này."
        ),
        "tradeoff": vi(
            "Giới hạn một run có thể khiến lô thứ hai phải chờ và trễ SLA tính từ lúc dữ liệu đủ điều kiện."
        ),
        "changes_when": vi(
            "Nếu chuyển sang cập nhật độc lập theo khóa không phụ thuộc trạng thái trước, có thể cân nhắc nhiều run."
        ),
        "follow_up": vi("Bạn sẽ báo backlog nếu hai lô đều sẵn sàng tại 10:00 ra sao?"),
        "spoken": vi(
            "Tôi xác định checkpoint là trạng thái dùng chung. Tôi giới hạn một run và kiểm tra thứ tự lô. Tôi chỉ cho lô 10 chạy khi lô 09 đã được áp dụng. Tôi báo thời gian chờ thay vì bỏ qua lô."
        ),
        "pitfalls": [
            vi("Nhầm transaction với tuần tự toàn pipeline"),
            vi("Coi cap là thứ tự ngày"),
        ],
    },
    {
        "id": "sys-sr-checkpoint",
        "title": vi("Replay sau khi số dư đã commit"),
        "kind": "single",
        "node": P("single-runner"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Thiết kế chuyển trạng thái có điều kiện và xử lý zero rows."),
        "tags": ["pattern:single-runner", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Lô 09 của `account_balance_hourly` ngày 15/11/2026 đã cộng 20 triệu vào số dư ban đầu 100 triệu và ghi checkpoint 09, nhưng worker chết trước xác nhận task. Airflow chỉ cho một run hoạt động; sau retry lô 10 vẫn phải trừ 5 triệu. Hai cột số dư và checkpoint nằm cùng một dòng PostgreSQL 16, các lô bất biến. Không được bỏ qua lô chưa áp dụng, không được cộng delta hai lần, cũng không thể thêm dịch vụ điều phối. Bạn chọn cách cập nhật và xử lý retry nào?"
        ),
        "hints": [
            vi("Sau crash, trạng thái database mới là bằng chứng đã áp dụng."),
            vi("Điều kiện checkpoint 08 chỉ đúng trước khi lô 09 được áp dụng."),
            vi("Zero rows có thể biểu thị lô đã chạy hoặc trạng thái sai."),
        ],
        "options": [
            opt(
                "Ghi checkpoint 09 trước, sau đó cộng delta trong transaction khác; retry dựa trên checkpoint để bỏ lô đã xử lý.",
                "Có thể ghi checkpoint mà chưa cộng delta.",
            ),
            opt(
                "Cộng delta nếu task chưa success, giữ checkpoint và số dư trong cùng transaction; đánh dấu task success sau commit.",
                "Trạng thái task có thể chưa success dù delta đã commit.",
            ),
            opt(
                "Cộng delta với WHERE last_hour=8 trong transaction, nhưng nếu không cập nhật dòng nào thì luôn báo thành công và chuyển lô 10.",
                "Điều kiện ghi đúng, nhưng zero rows có thể do checkpoint bất hợp lệ hoặc thiếu account.",
            ),
            opt(
                "Cộng delta và đặt checkpoint 09 cùng transaction nếu last_hour=8; khi zero rows, đối soát lô đã áp dụng hoặc lỗi thứ tự.",
                "Đúng: kiểm tra điều kiện trước ghi và xác nhận lại trạng thái sau retry.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Checkpoint và số dư phải phản ánh cùng một lần chuyển trạng thái. Nếu transaction đã commit, retry với điều kiện checkpoint 08 sẽ không cộng thêm 20 triệu. PostgreSQL đánh giá lại điều kiện cập nhật khi có tranh chấp trên cùng dòng theo Read Committed. Không cập nhật dòng nào chưa chắc là thành công: cần phân biệt checkpoint 09 hợp lệ với thiếu account hoặc sai thứ tự, rồi mới cho phép lô tiếp theo."
        ),
        "tradeoff": vi(
            "Cập nhật có điều kiện đơn giản khi mỗi lô bất biến và trạng thái nằm cùng database; correction phức tạp cần thêm lịch sử."
        ),
        "changes_when": vi(
            "Nếu lô 09 có nhiều revision khác nhau, phải mở rộng danh tính và giao thức sửa dữ liệu."
        ),
        "follow_up": vi(
            "Bạn sẽ chứng minh lô 09 đã áp dụng nếu checkpoint đã tiến tới 10 bằng dữ liệu nào?"
        ),
        "spoken": vi(
            "Tôi gộp delta và checkpoint vào cùng giao dịch. Tôi kiểm tra checkpoint tiền nhiệm ở điều kiện UPDATE. Nếu không có dòng nào đổi, tôi không tự báo thành công. Tôi đối soát trạng thái rồi quyết định retry hoặc bỏ qua lô đã áp dụng."
        ),
        "pitfalls": [vi("Xác nhận checkpoint trước ghi"), vi("Coi zero rows luôn thành công")],
    },
    {
        "id": "sys-sr-external-writer",
        "title": vi("Writer ngoài DAG và khóa nghiệp vụ"),
        "kind": "single",
        "node": P("single-runner"),
        "level": S,
        "skill": "reliability",
        "minutes": 8,
        "objective": vi("Phân biệt giới hạn scheduler với bảo vệ trạng thái tại sink."),
        "tags": ["pattern:single-runner", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Đội dữ liệu đã đặt max_active_runs=1 cho `account_balance_hourly` ngày 15/11/2026, nhưng đội đối soát có script PostgreSQL riêng để sửa lô 09 và lô 10. Cả hai đều có quyền ghi dòng số dư ban đầu 100 triệu. Lô 09 cộng 20, lô 10 trừ 5; các lô bất biến trong tình huống này. Không thể thu hồi quyền ghi của script trong tháng này, nhưng hai đội có thể thống nhất một giao thức chung. Cần chống ghi lặp và không nhảy checkpoint, kể cả khi run bị retry. Bạn chọn ranh giới phối hợp nào?"
        ),
        "hints": [
            vi("Giới hạn của một DAG không điều phối script bên ngoài."),
            vi("Các writer có chung một dòng control tại đích."),
            vi("Số dư và checkpoint phải chuyển cùng nhau theo đúng lô."),
        ],
        "options": [
            opt(
                "Giữ cap một run, yêu cầu mọi writer dùng cập nhật có điều kiện theo checkpoint trong cùng transaction và đối soát lô.",
                "Đúng: bảo vệ trạng thái chung ngay tại đích, không chỉ scheduler.",
            ),
            opt(
                "Giữ cap một run, thêm advisory lock chỉ trong task Airflow; script vẫn dùng transaction cập nhật số dư tuyệt đối.",
                "Advisory lock không bảo vệ writer không tham gia giao thức.",
            ),
            opt(
                "Cho mọi writer dùng cùng khóa transaction nhưng cho phép ghi checkpoint bất kỳ sau khi đã lấy khóa, dựa vào thứ tự đến.",
                "Có tuần tự hóa nhưng vẫn có thể áp dụng lô 10 trước lô 09.",
            ),
            opt(
                "Dùng chung bảng ghi nhận attempt, cho các writer tính số dư riêng rồi ghi trong transaction khi attempt chưa tồn tại.",
                "Attempt ID không nhận diện lô nghiệp vụ và giá trị đã tính có thể cũ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Giới hạn active run áp dụng ở phạm vi DAG, không bao phủ script độc lập. Các writer phải cùng bảo vệ trạng thái tại PostgreSQL bằng một chuyển đổi có điều kiện: checkpoint tiền nhiệm hợp lệ, số dư và checkpoint cập nhật cùng transaction. Khóa đơn thuần chỉ sắp xếp truy cập, không chứng minh đúng thứ tự nghiệp vụ. Khi retry, đối soát danh tính lô và trạng thái đã commit trước khi thực hiện thêm thay đổi."
        ),
        "tradeoff": vi(
            "Thống nhất giao thức giữa các đội tăng chi phí phối hợp nhưng bảo vệ dữ liệu khỏi writer ngoài scheduler."
        ),
        "changes_when": vi(
            "Nếu một writer không thể sửa và vẫn ghi trực tiếp, cần cô lập quyền ghi hoặc thiết kế một dịch vụ ghi chung."
        ),
        "follow_up": vi(
            "Bạn sẽ phát hiện writer không tuân thủ điều kiện checkpoint bằng cách nào?"
        ),
        "spoken": vi(
            "Tôi không coi max_active_runs là khóa database. Tôi đưa điều kiện chuyển trạng thái vào giao thức chung. Tôi yêu cầu mọi writer tuân thủ nó. Nếu một writer không tuân thủ, tôi không thể cam kết số dư đúng."
        ),
        "pitfalls": [vi("Khóa chỉ một phía"), vi("Thứ tự khóa thay thứ tự nghiệp vụ")],
    },
    {
        "id": "sys-cr-budget",
        "title": vi("Backfill mười hai ngày"),
        "kind": "single",
        "node": P("concurrent-runner"),
        "level": J,
        "skill": "cost",
        "minutes": 4,
        "objective": vi("Tính makespan dưới giới hạn năng lực và chọn số run."),
        "tags": ["pattern:concurrent-runner", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, `daily_inventory` cần backfill 12 ngày từ 01/11 đến 12/11. Mỗi job dùng một snapshot riêng, mất 20 phút, ghi thay thế đúng một ngày và không phụ thuộc kết quả ngày khác. Bắt đầu 06:00, hạn 08:00; tài nguyên dành riêng chỉ chịu ba job đồng thời, mỗi job dùng một slot trong suốt thời gian thực thi. Giả sử không có retry hay thời gian chờ khác, phải tận dụng hết ngân sách đồng thời để kết thúc sớm nhất. Bạn chọn lịch và giới hạn nào?"
        ),
        "hints": [
            vi("Tính số lượt cần thiết với số slot được cấp."),
            vi("Các ngày độc lập, nhưng mức đồng thời không được vượt ba."),
        ],
        "options": [
            opt(
                "Chạy một job tại một thời điểm, giữ phạm vi ngày riêng; mất 12 lượt, hoàn tất khoảng 10:00.",
                "Đúng phạm vi nhưng mất 240 phút, vượt hạn.",
            ),
            opt(
                "Chạy tối đa ba job độc lập, mỗi job một slot; bốn lượt 20 phút, hoàn tất khoảng 07:20.",
                "Đúng: 12/3=4 lượt, tổng 80 phút.",
            ),
            opt(
                "Chạy tối đa hai job độc lập, mỗi job một slot; sáu lượt 20 phút, hoàn tất khoảng 08:00.",
                "Đạt hạn lý tưởng nhưng không tận dụng ba slot để hoàn tất sớm nhất.",
            ),
            opt(
                "Chạy tối đa bốn job độc lập, mỗi job một slot; ba lượt 20 phút, hoàn tất khoảng 07:00.",
                "Vượt ngân sách tối đa ba job đồng thời.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Vì mỗi ngày có phạm vi ghi độc lập, không cần xử lý theo thứ tự. Ba slot cho phép chạy ba job cùng lúc, nên mười hai ngày được chia thành bốn lượt và tổng thời gian lý tưởng là 80 phút. Hai slot mất 120 phút, còn bốn slot vi phạm giới hạn tài nguyên. Đây là phép tính theo giả định runtime bằng nhau và không có overhead, không phải cam kết hoàn tất thực tế."
        ),
        "tradeoff": vi(
            "Tăng đồng thời giảm makespan nhưng phải dành đủ tài nguyên tại cả compute lẫn đích."
        ),
        "changes_when": vi(
            "Nếu các ngày có thời lượng khác nhau, cần ước tính lịch theo thời gian từng job thay vì bốn lượt bằng nhau."
        ),
        "follow_up": vi(
            "Nếu một ngày mất 60 phút, bạn sẽ tính lại thời điểm hoàn tất như thế nào?"
        ),
        "spoken": vi(
            "Tôi xác nhận các ngày độc lập. Tôi dùng tối đa ba slot đã được cấp. Theo giả định mỗi job 20 phút, tôi cần bốn lượt. Tôi theo dõi thời gian thực tế vì retry hoặc skew có thể kéo dài đợt backfill."
        ),
        "pitfalls": [vi("Tăng đồng thời vượt ngân sách"), vi("Coi ước tính là SLA chắc chắn")],
    },
    {
        "id": "sys-cr-revision-race",
        "title": vi("Attempt cũ ghi đè revision mới"),
        "kind": "single",
        "node": P("concurrent-runner"),
        "level": M,
        "skill": "reliability",
        "minutes": 6,
        "objective": vi("Bảo vệ phạm vi công bố cùng transaction với kiểm tra revision."),
        "tags": ["pattern:concurrent-runner", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Trong backfill `daily_inventory` ngày 15/11/2026, hai attempt của ngày 03/11 tính từ hai revision khác nhau. Attempt cũ đọc revision 7 và kiểm tra bảng control trước khi tính 20 phút; trong lúc đó revision 8 được phê duyệt và attempt mới đã công bố. PostgreSQL 16 chứa cả bảng đích lẫn một dòng control cho ngày 03/11. Hai attempt có staging riêng, các ngày khác vẫn cần chạy song song. Không được để revision 7 ghi đè bản 8 hoặc khóa toàn bộ 12 ngày. Bạn chọn giao thức công bố nào?"
        ),
        "hints": [
            vi("Kiểm tra trước tính toán có thể trở nên cũ trước commit."),
            vi("Đích và dòng control nằm cùng database."),
            vi("Phạm vi tranh chấp là một ngày, không phải cả bảng."),
        ],
        "options": [
            opt(
                "Khóa dòng control ngày 03/11, kiểm tra revision rồi nhả khóa; sau khi tính, thay thế đúng ngày trong transaction riêng.",
                "Kiểm tra và ghi cách nhau nên vẫn có khoảng trống race.",
            ),
            opt(
                "Khóa toàn bảng đích trong suốt thời gian tính, kiểm tra revision rồi ghi theo ngày; giữ ba run hoạt động.",
                "Bảo vệ ghi nhưng khóa cả 12 ngày, trái yêu cầu độc lập.",
            ),
            opt(
                "Tính từ staging riêng, khóa control của ngày khi công bố, kiểm tra revision hiện hành và thay thế ngày trong cùng transaction.",
                "Đúng: kiểm tra và công bố trong một vùng khóa theo ngày.",
            ),
            opt(
                "Dùng khóa theo ngày tại công bố và thay thế theo thứ tự attempt lấy khóa; ghi revision vào log để xử lý sau.",
                "Khóa sắp thứ tự commit nhưng không ngăn revision cũ ghi đè mới.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Điều kiện revision đã kiểm tra trước lúc tính có thể không còn đúng sau 20 phút. Khi hai bảng cùng PostgreSQL, một transaction công bố có thể khóa dòng control của ngày, xác nhận revision được phép rồi thay thế dữ liệu và cập nhật control trước commit. Nếu revision 7 đã lỗi thời, attempt phải dừng công bố. Khóa theo ngày tránh chặn những ngày khác, miễn mọi writer cùng tuân thủ giao thức."
        ),
        "tradeoff": vi(
            "Khóa ngắn theo ngày hạn chế tranh chấp, nhưng cần dòng control đáng tin cậy và kiểm tra revision chính xác."
        ),
        "changes_when": vi(
            "Nếu bảng đích và control ở hai hệ thống, cần cơ chế công bố khác có điều kiện phiên bản tương đương."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm thử attempt 7 đã qua kiểm tra nhưng bị giữ lại tới sau commit 8 thế nào?"
        ),
        "spoken": vi(
            "Tôi tính vào staging riêng. Tôi khóa đúng ngày ở bước công bố. Tôi kiểm tra revision bên trong transaction thay thế. Nếu bản mới hơn đã được chấp thuận, tôi từ chối attempt cũ."
        ),
        "pitfalls": [vi("Check rồi ghi ngoài khóa"), vi("Khóa không kiểm tra version")],
    },
    {
        "id": "sys-cr-progress",
        "title": vi("Ngày cuối hoàn thành trước ngày đầu"),
        "kind": "single",
        "node": P("concurrent-runner"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Quản lý tiến độ theo phạm vi độc lập và bảo vệ ngân sách tài nguyên."),
        "tags": ["pattern:concurrent-runner", "tool:airflow"],
        "prompt": vi(
            "Đợt backfill `daily_inventory` ngày 15/11/2026 có 12 ngày, mỗi ngày dự kiến 20 phút và tối đa ba job đồng thời. Thực tế ngày 12/11 thành công trước một ngày cũ đang retry. Đội vận hành dùng một con trỏ last_processed_date để bỏ qua mọi ngày nhỏ hơn hoặc bằng nó; khi con trỏ lên 12/11, lần phục hồi có nguy cơ bỏ mất ngày cũ. Hạn 08:00, không được tuần tự hóa cả đợt hoặc làm ảnh hưởng pipeline hàng ngày. Đích hỗ trợ thay thế theo ngày và lưu revision; ngân sách cấm tính lại ngày đã commit đúng revision. Bạn chọn cơ chế nào?"
        ),
        "hints": [
            vi("Thứ tự hoàn thành có thể khác thứ tự ngày nghiệp vụ."),
            vi("Một giá trị lớn nhất không mô tả các khoảng trống đã hoàn tất."),
            vi("Giới hạn tài nguyên vẫn phải áp dụng trong retry."),
        ],
        "options": [
            opt(
                "Giữ con trỏ lớn nhất, tạo danh sách retry từ các task failed rồi bỏ qua mọi ngày đã nhỏ hơn con trỏ khi chạy lại.",
                "Con trỏ tiếp tục loại ngày thiếu dù retry được lập lịch.",
            ),
            opt(
                "Giữ con trỏ là ngày nhỏ nhất chưa hoàn tất, chạy lại mọi ngày từ đó trong ba slot dù bản đã commit còn hợp lệ.",
                "Không bỏ sót nhưng vi phạm giới hạn chỉ tính lại phần chưa hoàn tất.",
            ),
            opt(
                "Ghi trạng thái theo ngày và revision, nhưng tăng max_active_runs lên 12 và bỏ pool để ưu tiên ngày đang retry.",
                "Tiến độ đúng nhưng vượt giới hạn đồng thời và ảnh hưởng ngân sách.",
            ),
            opt(
                "Lưu trạng thái commit theo ngày, revision; chỉ retry ngày thiếu hoặc lỗi thời, giữ pool ba slot và đối chiếu đủ 12 ngày.",
                "Đúng: theo dõi khoảng trống độc lập và giữ tài nguyên.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Ngày 12 hoàn tất không chứng minh những ngày trước đã có kết quả. Con trỏ tối đa làm mất thông tin về các khoảng trống khi thứ tự hoàn thành thay đổi. Ledger theo ngày và revision cho phép chọn đúng phạm vi cần phục hồi, giữ nguyên bản đã commit và đối soát tập đủ mười hai ngày. Pool vẫn giới hạn ba job trong cả đợt, kể cả các attempt retry."
        ),
        "tradeoff": vi(
            "Ledger chi tiết tăng metadata và logic đối soát nhưng tránh backfill lặp hoặc bỏ sót ngày."
        ),
        "changes_when": vi(
            "Nếu có phụ thuộc trạng thái giữa các ngày, cần quản lý một tiền tố liên tục đã hoàn tất hoặc dùng Single Runner."
        ),
        "follow_up": vi(
            "Bạn sẽ đo thời gian còn lại tới hạn dựa trên ngày pending và thời lượng retry ra sao?"
        ),
        "spoken": vi(
            "Tôi không dùng ngày lớn nhất làm bằng chứng hoàn thành. Tôi lưu trạng thái theo từng ngày và revision. Tôi retry đúng phần còn thiếu trong pool đã cấp. Tôi chỉ đánh dấu toàn đợt hoàn tất khi đủ tập ngày mong đợi."
        ),
        "pitfalls": [vi("High-water mark không biểu diễn khoảng trống"), vi("Bỏ pool khi retry")],
    },
    {
        "id": "sys-df-mixed",
        "title": vi("Hai ranh giới khác nhau trong cùng hệ thống"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Phân biệt hội tụ nhánh, trạng thái công bố và giới hạn run."),
        "tags": ["pattern:data-flow", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, đội bán lẻ dùng Airflow 2.10.5 để điều phối hai sản phẩm. `daily_revenue` phải đủ bốn vùng mới được công bố chính thức. `delivery_kpi` có thể công bố tạm khi ít nhất sáu trong tám hub hợp lệ, sau khi mọi nhánh kết thúc. Một DAG backfill độc lập tính lại 12 ngày `daily_inventory`, được phép dùng ba slot. Các sản phẩm có revision riêng và giữ artifact bền vững. Đội muốn tránh nhầm trạng thái điều phối với dữ liệu đã commit. Bạn chọn những quyết định nào phù hợp với các hợp đồng trên (chọn tất cả phương án đúng)?"
        ),
        "hints": [
            vi("Mỗi sản phẩm có điều kiện đầy đủ khác nhau."),
            vi("Trạng thái kết thúc của task không phải dữ liệu đã commit."),
            vi("Độc lập theo ngày không đồng nghĩa tài nguyên không giới hạn."),
        ],
        "options": [
            opt(
                "Báo cáo tài chính chờ cả bốn nhánh thành công và kiểm tra manifest đúng revision trước khi công bố.",
                "Đúng: dữ liệu chính thức yêu cầu đủ vùng.",
            ),
            opt(
                "Dashboard điều phối dùng all_done rồi kiểm tra ngưỡng sáu hub và công bố danh sách hub thiếu.",
                "Đúng: trạng thái task và quorum nghiệp vụ được tách.",
            ),
            opt(
                "Backfill ngày độc lập dùng ba slot, nhưng đánh dấu mọi ngày trước ngày lớn nhất đã commit là hoàn tất.",
                "Sai: tiến độ theo ngày có thể có khoảng trống.",
            ),
            opt(
                "Dùng DAG run success làm bằng chứng đủ nguồn cho cả hai sản phẩm và chỉ phát cảnh báo nếu DAG failed.",
                "Sai: run có thể success dù nguồn thiếu.",
            ),
        ],
        "correct": [0, 1],
        "explain": vi(
            "Điều kiện hội tụ phải phản ánh hợp đồng riêng của từng sản phẩm. Báo cáo tài chính cần đủ bốn vùng, trong khi dashboard có thể dùng sáu hub nếu có nhãn tạm và danh sách thiếu. Cả hai đều cần kiểm tra artifact thay vì chỉ đọc trạng thái task. Tiến độ backfill độc lập theo ngày phải giữ các khoảng trống, không suy ra đầy đủ từ ngày lớn nhất hay trạng thái DAG."
        ),
        "tradeoff": vi(
            "Tách hợp đồng theo sản phẩm tăng metadata nhưng tránh áp đặt một trigger rule chung lên các yêu cầu khác nhau."
        ),
        "changes_when": vi(
            "Nếu dashboard cũng chuyển sang báo cáo tài chính, điều kiện hội tụ cần đổi theo hợp đồng đầy đủ."
        ),
        "follow_up": vi(
            "Bạn sẽ mô tả ba trạng thái orchestration, publication và completeness trên bảng giám sát ra sao?"
        ),
        "spoken": vi(
            "Tôi xác định hợp đồng của từng đầu ra. Tôi chỉ công bố báo cáo tài chính khi đủ vùng. Tôi cho dashboard cập nhật tạm có thông tin thiếu. Tôi theo dõi backfill theo từng ngày, không theo ngày lớn nhất."
        ),
        "pitfalls": [
            vi("Dùng cùng trigger rule cho mọi sản phẩm"),
            vi("Đồng nhất DAG success và completeness"),
        ],
    },
    {
        "id": "sys-df-case",
        "title": vi("Thiết kế chu kỳ báo cáo và phục hồi"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "reliability",
        "minutes": 25,
        "objective": vi(
            "Phối hợp thứ tự, điều kiện hội tụ, phân nhánh và quyền ghi trong cùng thiết kế."
        ),
        "tags": ["pattern:data-flow", "tool:airflow", "tool:postgresql"],
        "prompt": vi(
            "Ngày 15/11/2026, một sàn bán lẻ cần chuẩn bị báo cáo tài chính đủ bốn vùng trước 06:30, đồng thời cung cấp dashboard giao hàng lúc 09:10 khi ít nhất sáu trong tám hub có dữ liệu. Hai đội sở hữu DAG độc lập. Dữ liệu đơn hàng chuẩn hóa từ s15 phục vụ hai sản phẩm không phụ thuộc nhau. Pipeline số dư có checkpoint theo giờ; backfill tồn kho 12 ngày lại độc lập. Tài nguyên backfill chỉ có ba slot, không được làm chậm pipeline chính. Mọi đầu ra có revision. Bạn sẽ chọn những quyết định nào để phối hợp toàn bộ chu kỳ?"
        ),
        "hints": [
            vi("Phân biệt quan hệ giữa các DAG với quan hệ giữa task trong một run."),
            vi("Định nghĩa riêng điều kiện công bố chính thức và công bố tạm."),
            vi("Xác định phạm vi trạng thái chia sẻ trước khi chọn số run."),
        ],
        "explain": vi(
            "Các quyết định phải được phối hợp ở đúng phạm vi: bàn giao liên pipeline theo revision, chia nhánh cho các sản phẩm độc lập, chờ đủ nguồn cho báo cáo chính thức và kiểm tra quorum cho dashboard. Runner của số dư cần giữ thứ tự checkpoint, còn backfill tồn kho có thể chạy song song dưới giới hạn tài nguyên. Không có trigger rule hay transaction đơn lẻ nào tự đảm bảo toàn bộ các hợp đồng này."
        ),
        "tradeoff": vi(
            "Thiết kế thêm metadata, ranh giới retry và cơ chế phối hợp, đổi lại có thể phục hồi từng phần mà vẫn giữ hợp đồng dữ liệu."
        ),
        "changes_when": vi(
            "Nếu hai sản phẩm phải xuất hiện cùng lúc hoặc toàn bộ ngày backfill có phụ thuộc, phải đổi cả đồ thị và giao thức công bố."
        ),
        "follow_up": vi(
            "Bạn sẽ lập fault matrix cho crash sau commit, thiếu nguồn và attempt lỗi thời như thế nào?"
        ),
        "spoken": vi(
            "Tôi xác định phiên bản nguồn và người sở hữu từng đầu ra. Tôi tách các nhánh độc lập, nhưng báo cáo chính thức phải đủ nguồn. Dashboard tạm có độ phủ và revision riêng. Tôi giữ thứ tự cho số dư và giới hạn ba slot cho backfill. Tôi kiểm tra commit tại đích khi phục hồi."
        ),
        "pitfalls": [vi("Dùng một quy tắc cho tất cả"), vi("Coi scheduler thay thế transaction")],
        "requirements": [
            [vi("Báo cáo tài chính"), vi("Đủ bốn vùng, 06:30")],
            [vi("Dashboard"), vi("Ít nhất 6/8 hub; 09:10; tạm nếu thiếu")],
            [vi("Bàn giao"), vi("Hai đội, đúng source revision")],
            [vi("Số dư"), vi("Checkpoint theo thứ tự giờ")],
            [vi("Backfill"), vi("12 ngày × 20 phút; tối đa 3 slot; 08:00")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Bàn giao liên DAG"),
                "points": 20,
                "prompt": vi(
                    "DAG đội nền tảng có thể công bố nhiều revision của cùng ngày trước khi consumer chạy. Đội phân tích cần lưu kết quả của từng revision để kiểm toán, không chỉ bản hiện hành. Hai đội dùng Airflow 2.10.5, vẫn triển khai độc lập, mọi artifact được giữ và dữ liệu đã commit trước khi phát thông báo. Consumer phải phục hồi được khi crash giữa commit kết quả và xác nhận tiến độ. Không được dùng lịch cố định để suy ra dữ liệu sẵn sàng. Bạn chọn giao thức bàn giao nào?"
                ),
                "options": [
                    opt(
                        "Lưu ledger từng revision, dùng event đánh thức consumer; công bố theo khóa revision và xác nhận sau khi đối soát commit.",
                        "Đúng: bảo toàn từng revision và tiến độ.",
                    ),
                    opt(
                        "Lưu ledger từng ngày, thay thế revision cũ bằng bản mới; dùng event đánh thức consumer và đối soát commit.",
                        "Không giữ mọi revision.",
                    ),
                    opt(
                        "Lưu từng revision và dùng event đánh thức consumer; xác nhận tất cả revision ngay lúc run bắt đầu rồi retry task lỗi.",
                        "Xác nhận quá sớm.",
                    ),
                    opt(
                        "Lưu từng revision, mỗi event tạo đúng một consumer run dựa vào số lần chạy; công bố idempotent và lưu log.",
                        "Dataset scheduling không bảo đảm ánh xạ một event một run.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Hội tụ báo cáo chính thức"),
                "points": 20,
                "prompt": vi(
                    "North, South và East hoàn tất 06:08 với tổng 250 triệu. West có 50 triệu nhưng chỉ hoàn tất 06:24. Bước hợp nhất của `daily_revenue` mất 2 phút, hạn 06:30. Hợp đồng tài chính yêu cầu mọi nhánh bắt buộc thành công và không chấp nhận bản thiếu; staging có thể còn dữ liệu của ngày trước. Không được chờ lịch cố định nếu toàn bộ vùng đã sẵn sàng, và task thành công chỉ là một tín hiệu điều phối. Bạn chọn cách xác định khi nào được công bố?"
                ),
                "options": [
                    opt(
                        "Dùng all_done của bốn cha, đối chiếu ngày, revision và tập vùng; cho phép artifact từ attempt không thành công.",
                        "Thiếu điều kiện mọi nhánh phải thành công; artifact attempt lỗi không được chấp nhận.",
                    ),
                    opt(
                        "Dùng all_success của bốn cha, đối chiếu ngày, revision và tập vùng; công bố một bản chính thức khi hợp lệ.",
                        "Đúng: trạng thái và artifact cùng được kiểm tra.",
                    ),
                    opt(
                        "Dùng all_success của bốn cha, kiểm tra số lượng đúng bốn artifact và tổng giá trị trước khi công bố.",
                        "Bốn dòng có thể chứa West cũ.",
                    ),
                    opt(
                        "Dùng all_success của ba vùng nhanh, ghi bản 250 triệu vào bảng chính thức rồi thay thế khi West thành công.",
                        "Vi phạm không công bố thiếu.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Hội tụ dashboard tạm"),
                "points": 20,
                "prompt": vi(
                    "Tại 09:08, sáu hub đã commit đúng revision, H7 thất bại và H8 timeout. Dashboard `delivery_kpi` được phép công bố 6.000 đơn trước 09:10 nhưng phải ghi danh sách hub thiếu và cảnh báo. Nghiệp vụ yêu cầu đúng một quyết định tại thời điểm mọi nhánh kết thúc; khi hai hub phục hồi thì công bố 8.000 đơn chính thức, không cộng lặp. Không thay đổi chính sách retry nguồn. Bạn chọn cấu hình điều phối và giao thức công bố nào?"
                ),
                "options": [
                    opt(
                        "Dùng one_success, đánh giá một lần khi task con bắt đầu và xuất p1 nếu đạt ngưỡng; sửa p2 theo revision.",
                        "Có thể đánh giá trước khi đủ sáu hub.",
                    ),
                    opt(
                        "Dùng all_done, xác thực sáu hub rồi công bố p1 tạm; khi đủ tám, append tổng mới vào tổng p1.",
                        "Tạo 14.000 đơn do cộng lặp.",
                    ),
                    opt(
                        "Dùng all_done, kiểm tra quorum và công bố p1 có độ phủ; cảnh báo thiếu, rồi thay thế bằng p2 đầy đủ.",
                        "Đúng: đúng mốc đánh giá, độ phủ và sửa revision.",
                    ),
                    opt(
                        "Dùng all_done, kiểm tra quorum và công bố p1 có nhãn tạm; chỉ gửi cảnh báo khi trạng thái DAG là failed.",
                        "Có thể bỏ cảnh báo khi leaf thành công.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Chia nhánh dùng chung dữ liệu"),
                "points": 20,
                "prompt": vi(
                    "`orders_curated` chuẩn bị s15 gồm 5 triệu đơn, đọc nguồn 200 GB và mất 20 phút. Hai sản phẩm sales và fraud cần thêm 12 và 18 phút, không phụ thuộc nhau, có hai slot đủ tài nguyên. Cả hai phải xong trước 06:45 nếu bắt đầu 06:00. Chỉ được chuẩn bị nguồn một lần; nếu fraud lỗi, sales đã công bố không được sửa, và retry vẫn dùng s15. Bạn chọn đồ thị và ranh giới phục hồi nào?"
                ),
                "options": [
                    opt(
                        "Chuẩn bị s15, chạy hai nhánh theo chuỗi; giữ staging và retry riêng nhánh lỗi khi kết nối phục hồi.",
                        "Đường găng 50 phút, trễ hạn.",
                    ),
                    opt(
                        "Chạy hai DAG độc lập, mỗi DAG chuẩn bị cùng snapshot s15 và công bố riêng; retry nhánh lỗi khi cần.",
                        "Chuẩn bị nguồn hai lần.",
                    ),
                    opt(
                        "Chuẩn bị s15, chạy hai nhánh độc lập; nếu một nhánh lỗi, retry cả hai từ s15 với ghi đè idempotent.",
                        "Vi phạm không sửa sales đã công bố.",
                    ),
                    opt(
                        "Chuẩn bị s15 một lần, chia hai nhánh đủ slot và ghi đích riêng; giữ artifact để retry đúng nhánh lỗi.",
                        "Đúng: đường găng 38 phút và cô lập retry.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Điều phối lần chạy"),
                "points": 20,
                "prompt": vi(
                    "`account_balance_hourly` cần áp dụng lô 09 rồi lô 10 trên một checkpoint, từ số dư 100 triệu thành 115 triệu. `daily_inventory` backfill 12 ngày không có phụ thuộc lẫn nhau, mỗi ngày 20 phút và chỉ có ba slot. Cả hai lưu đích PostgreSQL, phải chống retry ghi lặp hoặc attempt lỗi thời. Đội có thể thêm kiểm tra trạng thái tại đích và tách pool. Không được tuần tự hóa cả backfill hoặc cho nhiều run số dư đọc cùng checkpoint. Bạn chọn chính sách thực thi nào?"
                ),
                "options": [
                    opt(
                        "Giới hạn số dư một run và kiểm tra checkpoint; backfill ba slot, theo dõi commit theo ngày và khóa revision lúc công bố.",
                        "Đúng: hai phạm vi trạng thái khác nhau được điều phối khác nhau.",
                    ),
                    opt(
                        "Giới hạn số dư một run, áp dụng lô theo thứ tự; backfill một run và khóa revision theo ngày ở đích.",
                        "Backfill 240 phút, trái yêu cầu.",
                    ),
                    opt(
                        "Cho cả hai DAG ba run và ba slot riêng; số dư dùng transaction ghi giá trị tuyệt đối, backfill khóa revision theo ngày.",
                        "Không bảo vệ việc đọc cùng checkpoint.",
                    ),
                    opt(
                        "Giới hạn số dư một run và kiểm tra checkpoint; backfill ba slot, dùng ngày lớn nhất hoàn tất làm tiến độ toàn đợt.",
                        "Có thể bỏ sót ngày chưa xử lý.",
                    ),
                ],
                "correct": [0],
            },
        ],
    },
]
