"""Copied from specs/067-system-interview/incoming/dbt/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): dbt, a roadmap of topics with links.

Rewritten 2026-12-05 by Claude Opus 5.5: the earlier draft had 9 dead links. Every link below is
listed in https://docs.getdbt.com/sitemap.xml (read 2026-12-05) and passed the checker.
"""

from system_content import bilingual, vi

G = "tool:dbt"

D = "https://docs.getdbt.com"


def link(title: str, path: str, kind: str = "docs") -> dict:
    return {"title": title, "url": f"{D}/{path}", "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("dbt"),
        "summary": bilingual(
            "Viết phép biến đổi dữ liệu bằng SQL; dbt sắp thứ tự chạy, chạy trong warehouse và kiểm tra kết quả.",
            "Write data transformations in SQL; dbt orders them, runs them in the warehouse and tests the results.",
        ),
        "reading": bilingual(
            """
dbt (data build tool) lo phần biến đổi dữ liệu sau khi dữ liệu đã nằm trong warehouse. Mỗi bảng hoặc view bạn muốn có được viết thành một file SQL `SELECT`, gọi là model. Model này dùng `ref()` để trỏ tới model khác. Từ đó dbt biết thứ tự chạy, tự tạo bảng, chạy test và sinh tài liệu. dbt không nạp dữ liệu từ nguồn và không phải công cụ lên lịch. Trên Chalkline, nó gần với mảng Modeling và các pattern Data Quality, Idempotency.
""",
            """
dbt (data build tool) handles transformation once data is already in the warehouse. Each table or view you want is a SQL `SELECT` file called a model, and models point to each other with `ref()`. From that dbt knows the run order, creates the tables, runs tests and builds documentation. dbt does not load data and is not a scheduler. On Chalkline it sits close to the Modeling area and the Data Quality and Idempotency patterns.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "What dbt does",
                "summary": bilingual(
                    "dbt chỉ làm chữ T trong ELT: dữ liệu đã vào warehouse, dbt biến nó thành bảng sạch bằng SQL. Có hai cách dùng: dbt Core chạy bằng dòng lệnh, và nền tảng dbt có giao diện web.",
                    "dbt is the T in ELT: once data is in the warehouse, dbt turns it into clean tables with SQL. Use dbt Core from the command line, or the hosted dbt platform.",
                ),
                "links": [
                    link("What is dbt?", "docs/introduction"),
                    link("Install dbt Core", "guides/manual-install", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Models and ref()",
                "summary": bilingual(
                    "Mỗi file `.sql` trong thư mục `models/` là một câu `SELECT`, dbt dựng nó thành bảng hoặc view. Dùng `ref('ten_model')` thay cho tên bảng, dbt sẽ tự biết model nào phải chạy trước.",
                    "Each `.sql` file in `models/` is a `SELECT` that dbt builds into a table or view. Write `ref('model_name')` instead of a table name and dbt works out what must run first.",
                ),
                "links": [
                    link("About dbt models", "docs/build/models"),
                    link("SQL models", "docs/build/sql-models"),
                    link("ref function", "reference/dbt-jinja-functions/ref"),
                ],
            },
            {
                "level": "Basic",
                "name": "Sources",
                "summary": bilingual(
                    "Khai báo bảng thô do công cụ khác nạp vào trong file YAML, rồi gọi bằng `source()`. dbt vẽ được đường đi từ dữ liệu thô tới bảng cuối, và kiểm tra được dữ liệu nguồn có bị cũ không.",
                    "Declare the raw tables other tools load in YAML and select from them with `source()`. dbt can then trace lineage from raw data and check whether sources are stale.",
                ),
                "links": [
                    link("Add sources to your DAG", "docs/build/sources"),
                ],
            },
            {
                "level": "Basic",
                "name": "Materializations",
                "summary": bilingual(
                    "Materialization quyết định model được tạo thành gì: `view` (không lưu dữ liệu), `table` (dựng lại cả bảng mỗi lần), `incremental` (chỉ thêm phần mới) hay `ephemeral` (chèn vào model khác).",
                    "A materialization decides what a model becomes: `view` (stores nothing), `table` (rebuilt each run), `incremental` (adds only new data) or `ephemeral` (inlined into other models).",
                ),
                "links": [
                    link("Materializations", "docs/build/materializations"),
                    link("Available materializations (best practices)", "best-practices/materializations/2-available-materializations", "tutorial"),
                ],
            },
            {
                "level": "Basic",
                "name": "Project structure",
                "summary": bilingual(
                    "File `dbt_project.yml` cấu hình cả project. dbt Labs gợi ý chia model thành ba tầng: staging (làm sạch từng nguồn), intermediate (ghép), marts (bảng cho người dùng).",
                    "`dbt_project.yml` configures the project. dbt Labs suggests three layers of models: staging (clean each source), intermediate (combine), marts (tables for users).",
                ),
                "links": [
                    link("About dbt projects", "docs/build/projects"),
                    link("How we structure our dbt projects", "best-practices/how-we-structure/1-guide-overview", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Data tests",
                "summary": bilingual(
                    "Data test là một câu query tìm dòng sai; có dòng trả về là test hỏng. Có sẵn bốn test: `unique`, `not_null`, `accepted_values`, `relationships`, và bạn tự viết thêm được.",
                    "A data test is a query that looks for bad rows; any row returned fails it. Four come built in (`unique`, `not_null`, `accepted_values`, `relationships`) and you can write your own.",
                ),
                "links": [
                    link("Add data tests to your DAG", "docs/build/data-tests"),
                    link("data_tests property", "reference/resource-properties/data-tests"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Documentation",
                "summary": bilingual(
                    "Viết mô tả cho model và cột trong YAML. `dbt docs generate` sinh ra một trang web có mô tả và sơ đồ phụ thuộc giữa các model.",
                    "Describe models and columns in YAML; `dbt docs generate` builds a site with the descriptions and the dependency graph.",
                ),
                "links": [
                    link("About documentation", "docs/build/documentation"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Incremental models",
                "summary": bilingual(
                    "Với bảng lớn, chỉ xử lý dòng mới hoặc dòng đã đổi thay vì dựng lại cả bảng. Lọc dòng mới trong khối `is_incremental()`, rồi chọn cách ghi: append, merge, delete+insert, hoặc microbatch.",
                    "For big tables, process only new or changed rows instead of rebuilding. Filter inside `is_incremental()` and pick a strategy such as append, merge, delete+insert or microbatch.",
                ),
                "links": [
                    link("About incremental models", "docs/build/incremental-models-overview"),
                    link("Configure incremental models", "docs/build/incremental-models"),
                    link("Incremental strategies", "docs/build/incremental-strategy"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Snapshots",
                "summary": bilingual(
                    "Snapshot giữ lại các phiên bản cũ của một dòng khi nguồn ghi đè nó, tức là SCD type 2. dbt thêm hai cột `dbt_valid_from` và `dbt_valid_to`. Phát hiện thay đổi bằng `timestamp` hoặc `check`.",
                    "Snapshots keep old versions of a row when the source overwrites it (SCD type 2). dbt adds `dbt_valid_from` and `dbt_valid_to`; detect change with `timestamp` or `check`.",
                ),
                "links": [
                    link("Add snapshots to your DAG", "docs/build/snapshots"),
                    link("Snapshot configurations", "reference/snapshot-configs"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Jinja, macros and variables",
                "summary": bilingual(
                    "Jinja cho SQL có vòng lặp, câu điều kiện và biến. Đoạn SQL dùng ở nhiều chỗ thì gói thành macro. Dùng `var()` để đổi giá trị khi chạy mà không phải sửa code.",
                    "Jinja adds loops, conditions and variables to SQL. Wrap repeated SQL in macros, and use `var()` to change values at run time without editing code.",
                ),
                "links": [
                    link("Jinja and macros", "docs/build/jinja-macros"),
                    link("Use Jinja to improve your SQL code", "guides/using-jinja", "tutorial"),
                    link("Project variables", "docs/build/project-variables"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Packages",
                "summary": bilingual(
                    "Cài macro, test và model người khác đã viết, ví dụ `dbt_utils`, bằng file `packages.yml` và lệnh `dbt deps`. Tìm package trên dbt Hub.",
                    "Install other people's macros, tests and models (for example `dbt_utils`) via `packages.yml` and `dbt deps`. Browse them on dbt Hub.",
                ),
                "links": [
                    link("Packages", "docs/build/packages"),
                    {"title": "dbt Hub", "url": "https://hub.getdbt.com/", "type": "docs"},
                ],
            },
            {
                "level": "Advanced",
                "name": "Node selection and dbt build",
                "summary": bilingual(
                    "`dbt build` chạy model, test, snapshot và seed theo đúng thứ tự phụ thuộc. `--select` chọn một phần, ví dụ `orders+` là model `orders` và mọi model phía sau nó.",
                    "`dbt build` runs models, tests, snapshots and seeds in dependency order. `--select` picks a subset, e.g. `orders+` for `orders` and everything downstream.",
                ),
                "links": [
                    link("dbt build command", "reference/commands/build"),
                    link("Node selection syntax", "reference/node-selection/syntax"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Unit tests",
                "summary": bilingual(
                    "Unit test kiểm tra logic SQL của một model với vài dòng đầu vào tự viết và kết quả mong đợi, trước khi chạy trên dữ liệu thật. Có từ dbt 1.8.",
                    "Unit tests check a model's SQL logic against hand-written input rows and expected output before it runs on real data. Available since dbt 1.8.",
                ),
                "links": [
                    link("Unit tests", "docs/build/unit-tests"),
                ],
            },
            {
                "level": "Advanced",
                "name": "State and CI",
                "summary": bilingual(
                    "So sánh với file `manifest.json` của lần chạy production, rồi chỉ build model đã đổi bằng `state:modified+`. Model không đổi thì dùng luôn bảng production nhờ `--defer`. CI nhờ vậy chạy nhanh và rẻ.",
                    "Compare against production's `manifest.json` and build only what changed with `state:modified+`, using `--defer` to reuse production for the rest. CI stays fast and cheap.",
                ),
                "links": [
                    link("State selection", "reference/node-selection/state-selection"),
                    link("Continuous integration in dbt", "docs/deploy/continuous-integration"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Deploying and scheduling",
                "summary": bilingual(
                    "Production cần chạy dbt theo lịch. Có thể dùng deploy job của nền tảng dbt, hoặc gọi `dbt build` từ một orchestrator như Airflow.",
                    "Production needs dbt on a schedule: deploy jobs on the dbt platform, or `dbt build` called from an orchestrator such as Airflow.",
                ),
                "links": [
                    link("Deploy jobs", "docs/deploy/deploy-jobs"),
                    link("dbt platform features", "docs/platform/about-platform/dbt-platform-features"),
                    link("Airflow and the dbt platform", "guides/airflow-and-dbt-cloud", "tutorial"),
                ],
            },
        ],
    },
]

QUESTIONS = []
