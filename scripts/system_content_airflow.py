"""Copied from specs/067-system-interview/incoming/airflow/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): Apache Airflow, a roadmap of topics with links.

Rewritten 2026-12-05 by Claude Opus 5.5: the earlier draft had 7 dead links, a duplicate and a
section on SLAs, which Airflow 3 replaced with Deadline Alerts. Links point to the "stable" docs,
which served Airflow 3.4.0 on 2026-12-05; each page was opened and passed the checker.
"""

from system_content import bilingual, vi

G = "tool:airflow"

A = "https://airflow.apache.org/docs/apache-airflow/stable"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{A}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Apache Airflow"),
        "summary": bilingual(
            "Viết pipeline thành Dag bằng Python; Airflow chạy theo lịch, theo thứ tự, thử lại khi lỗi và cho xem từng lần chạy.",
            "Write pipelines as Dags in Python; Airflow runs them on schedule and in order, retries failures and shows every run.",
        ),
        "reading": bilingual(
            """
Airflow là orchestrator. Nó không tự biến đổi dữ liệu, mà gọi các công cụ khác (SQL, Spark, dbt, API) đúng lúc và đúng thứ tự. Bạn viết pipeline thành một Dag trong file Python: các task và mũi tên phụ thuộc giữa chúng. Scheduler đọc Dag, tạo các lần chạy theo lịch, rồi giao task cho executor. Trên Chalkline, Airflow gần với mảng Orchestration và các pattern Data Flow, Error Management. Link trỏ tới tài liệu bản stable, hiện là Airflow 3.
""",
            """
Airflow is an orchestrator. It does not transform data itself; it calls other tools (SQL, Spark, dbt, APIs) at the right time and in the right order. You write a pipeline as a Dag in a Python file: tasks and the dependencies between them. The scheduler reads Dags, creates runs on schedule and hands tasks to an executor. On Chalkline it sits close to the Orchestration area and the Data Flow and Error Management patterns. Links point to the stable docs, currently Airflow 3.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Architecture",
                "summary": bilingual(
                    "Các thành phần chính: scheduler tạo lần chạy và xếp task vào hàng chờ, executor chạy task, metadata database lưu trạng thái, giao diện web để xem và điều khiển, dag processor đọc file Dag.",
                    "The main parts: the scheduler creates runs and queues tasks, the executor runs them, the metadata database stores state, the web UI shows and controls runs, the dag processor parses Dag files.",
                ),
                "links": [
                    link("Architecture overview", "core-concepts/overview.html"),
                    link("Quick start", "start.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Dags and tasks",
                "summary": bilingual(
                    "Dag là tập các task kèm thứ tự chạy, không được có vòng lặp. Thứ tự viết bằng `>>`, ví dụ `extract >> transform >> load`. Task là một bước. Mỗi lần chạy của task gọi là task instance.",
                    "A Dag is a set of tasks with an order and no cycles; write the order with `>>`, as in `extract >> transform >> load`. A task is one step; one run of it is a task instance.",
                ),
                "links": [
                    link("Dags", "core-concepts/dags.html"),
                    link("Tasks", "core-concepts/tasks.html"),
                    link("Fundamentals tutorial", "tutorial/fundamentals.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Operators and TaskFlow",
                "summary": bilingual(
                    "Operator là khuôn mẫu cho một loại task, ví dụ chạy lệnh bash hay chạy SQL. TaskFlow cho phép viết task bằng hàm Python gắn `@task`, giá trị trả về được tự chuyển sang task sau.",
                    "An operator is a template for a kind of task, such as running bash or SQL. TaskFlow lets you write tasks as Python functions with `@task`, passing return values to the next task.",
                ),
                "links": [
                    link("Operators", "core-concepts/operators.html"),
                    link("TaskFlow", "core-concepts/taskflow.html"),
                    link("TaskFlow tutorial", "tutorial/taskflow.html", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Schedules: cron and timetables",
                "summary": bilingual(
                    "Tham số `schedule` của Dag nhận biểu thức cron (`0 2 * * *` là 2 giờ sáng mỗi ngày), một khoảng thời gian, hoặc một timetable tự viết khi lịch phức tạp hơn.",
                    "A Dag's `schedule` takes a cron expression (`0 2 * * *` is 2 a.m. daily), a time interval, or a custom timetable for anything more complex.",
                ),
                "links": [
                    link("Cron and time intervals", "authoring-and-scheduling/cron.html"),
                    link("Timetables", "authoring-and-scheduling/timetable.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Dag runs and catchup",
                "summary": bilingual(
                    "Mỗi lần chạy Dag là một Dag run, gắn với logical date và khoảng dữ liệu nó xử lý. Từ Airflow 3, catchup tắt mặc định: bật Dag lên thì không tự chạy bù các lần đã lỡ.",
                    "Each run of a Dag is a Dag run tied to a logical date and the data interval it covers. Since Airflow 3 catchup is off by default: turning a Dag on does not run the missed intervals.",
                ),
                "links": [
                    link("Dag runs", "core-concepts/dag-run.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Backfill",
                "summary": bilingual(
                    "Backfill tạo các lần chạy cho ngày trong quá khứ, qua CLI, REST API hoặc giao diện. Có ba chế độ: chỉ chạy ngày còn thiếu, chạy cả ngày bị lỗi, hoặc chạy lại tất cả.",
                    "Backfill creates runs for past dates via the CLI, REST API or UI. You choose whether to run only missing dates, also failed ones, or every date again.",
                ),
                "links": [
                    link("Backfill", "core-concepts/backfill.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Sensors and deferrable operators",
                "summary": bilingual(
                    "Sensor chờ một điều kiện, ví dụ file đã tới. Sensor thường giữ một worker suốt thời gian chờ. Deferrable operator thì nhả worker ra và giao việc chờ cho triggerer, nên chờ lâu không tốn worker.",
                    "A sensor waits for a condition, such as a file arriving. A normal sensor holds a worker while waiting; a deferrable operator hands the wait to the triggerer and frees the worker.",
                ),
                "links": [
                    link("Sensors", "core-concepts/sensors.html"),
                    link("Deferrable operators and triggers", "authoring-and-scheduling/deferring.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "XComs, variables and params",
                "summary": bilingual(
                    "XCom truyền một lượng dữ liệu nhỏ giữa các task, không dùng cho DataFrame lớn. Variable là cấu hình dùng chung. Params là giá trị truyền vào khi kích hoạt một lần chạy.",
                    "XComs pass small values between tasks, not large DataFrames. Variables hold shared configuration. Params are values supplied when a run is triggered.",
                ),
                "links": [
                    link("XComs", "core-concepts/xcoms.html"),
                    link("Variables", "core-concepts/variables.html"),
                    link("Params", "core-concepts/params.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Connections and hooks",
                "summary": bilingual(
                    "Connection lưu thông tin đăng nhập vào hệ thống ngoài, như database hay cloud, ở một chỗ. Hook là lớp Python dùng connection đó để nói chuyện với hệ thống. Nhờ vậy mật khẩu không nằm trong code Dag.",
                    "A connection stores credentials for an external system (database, cloud) in one place; a hook is the Python class that uses it to talk to that system. Passwords stay out of Dag code.",
                ),
                "links": [
                    link("Connections and hooks", "authoring-and-scheduling/connections.html"),
                    link("Managing connections", "howto/connection.html", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Asset-aware scheduling",
                "summary": bilingual(
                    "Thay vì chạy theo giờ, Dag có thể chạy khi một asset được cập nhật, ví dụ bảng `orders` vừa được Dag khác ghi xong. Các Dag nối với nhau theo dữ liệu, không phải theo giờ đoán.",
                    "Instead of a clock, a Dag can run when an asset is updated, such as the `orders` table another Dag just wrote. Dags connect through data, not guessed times.",
                ),
                "links": [
                    link("Asset definitions", "authoring-and-scheduling/assets.html"),
                    link("Asset-aware scheduling", "authoring-and-scheduling/asset-scheduling.html"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Dynamic task mapping",
                "summary": bilingual(
                    "Tạo số task tùy theo dữ liệu lúc chạy bằng `.expand()`, ví dụ mỗi file mới một task. Không cần biết trước số lượng khi viết Dag.",
                    "Create a run-time number of tasks with `.expand()`, such as one task per new file, without knowing the count when you write the Dag.",
                ),
                "links": [
                    link("Dynamic task mapping", "authoring-and-scheduling/dynamic-task-mapping.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Retries and callbacks",
                "summary": bilingual(
                    "Đặt `retries` và `retry_delay` cho task để tự thử lại khi lỗi tạm thời. Dùng callback như `on_failure_callback` để báo lỗi, ví dụ gửi tin nhắn cho người trực.",
                    "Set `retries` and `retry_delay` so tasks retry transient failures; use callbacks such as `on_failure_callback` to alert, for example messaging the on-call engineer.",
                ),
                "links": [
                    link("Callbacks", "administration-and-deployment/logging-monitoring/callbacks.html"),
                    link("Dag-level retry via on_failure_callback", "howto/dag-level-retry-via-callback.html", "tutorial"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Deadline alerts",
                "summary": bilingual(
                    "Airflow 3 bỏ SLA, thay bằng Deadline Alerts: đặt hạn chót cho một Dag run, ví dụ phải xong trước 6 giờ sáng, và gọi callback khi trễ hạn.",
                    "Airflow 3 removed SLAs in favour of Deadline Alerts: set a deadline for a Dag run, such as done by 6 a.m., and run a callback when it is missed.",
                ),
                "links": [
                    link("Deadline alerts", "howto/deadline-alerts.html"),
                    link("Migrating from SLA to deadline alerts", "howto/sla-to-deadlines.html", "tutorial"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Executors, pools and priority",
                "summary": bilingual(
                    "Executor quyết định task chạy ở đâu: tại chỗ, trên Celery worker, hay mỗi task một pod Kubernetes. Pool giới hạn số task chạy cùng lúc vào một hệ thống. Priority weight quyết định task nào được chạy trước.",
                    "The executor decides where tasks run: locally, on Celery workers or one Kubernetes pod each. Pools cap how many tasks hit one system at once; priority weight decides who goes first.",
                ),
                "links": [
                    link("Executor", "core-concepts/executor/index.html"),
                    link("Pools", "administration-and-deployment/pools.html"),
                    link("Priority weights", "administration-and-deployment/priority-weight.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Best practices",
                "summary": bilingual(
                    "Task nên idempotent, chạy lại cho cùng kết quả. Không đặt code nặng ở cấp trên cùng của file Dag, vì file được đọc lại thường xuyên. Không dùng XCom cho dữ liệu lớn. Viết test cho Dag.",
                    "Make tasks idempotent; keep heavy code out of the top level of Dag files, which are parsed often; keep big data out of XCom; test your Dags.",
                ),
                "links": [
                    link("Best practices", "best-practices.html"),
                ],
            },
        ],
    },
]

QUESTIONS = []
