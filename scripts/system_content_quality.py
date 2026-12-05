"""Copied from specs/067-system-interview/incoming/quality/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): data quality tooling, a roadmap of topics with links.

Written 2026-12-05 by Claude Opus 5.5. Links point to the official docs of dbt, Great Expectations
(GX Core 1.x), Soda and the Open Data Contract Standard; each was opened on 2026-12-05 and passed
the checker. The Data Quality pattern family on Chalkline explains the patterns themselves.
"""

from system_content import bilingual, vi

G = "tool:quality"

DBT = "https://docs.getdbt.com"
GX = "https://docs.greatexpectations.io" + "/docs/core"
SODA = "https://docs.soda.io/soda-documentation"


def L(title: str, url: str, kind: str = "docs") -> dict:
    return {"title": title, "url": url, "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Data Quality"),
        "summary": bilingual(
            "Công cụ để viết kiểm tra dữ liệu thành code, chạy trong pipeline và chặn dữ liệu sai trước khi tới người dùng.",
            "Tools to write data checks as code, run them in the pipeline and stop bad data before it reaches users.",
        ),
        "reading": bilingual(
            """
Kiểm tra chất lượng dữ liệu giống test của phần mềm, nhưng chạy trên dữ liệu thật mỗi lần pipeline chạy: khóa có trùng không, cột có rỗng không, dữ liệu có về đúng giờ không, số dòng có bất thường không. Mục này gom các công cụ hay dùng: dbt tests, Great Expectations, Soda, và data contract. Trên Chalkline, nhóm pattern Data Quality giải thích các pattern như Audit-Write-Audit-Publish. Ở đây chỉ có link tới công cụ.
""",
            """
Data quality checks are like software tests, but they run on real data every time the pipeline runs: duplicate keys, empty columns, late data, odd row counts. This page gathers the common tools: dbt tests, Great Expectations, Soda and data contracts. On Chalkline the Data Quality pattern family explains patterns such as Audit-Write-Audit-Publish; here you only get links to the tools.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "dbt data tests",
                "summary": bilingual(
                    "Cách dễ nhất nếu đã dùng dbt: khai báo `unique`, `not_null`, `accepted_values`, `relationships` trong YAML. `dbt test` chạy chúng sau khi build.",
                    "The easiest start if you use dbt: declare `unique`, `not_null`, `accepted_values` and `relationships` in YAML and run them with `dbt test` after building.",
                ),
                "links": [
                    L("Add data tests to your DAG", f"{DBT}/docs/build/data-tests"),
                    L("data_tests property", f"{DBT}/reference/resource-properties/data-tests"),
                ],
            },
            {
                "level": "Basic",
                "name": "Source freshness",
                "summary": bilingual(
                    "Kiểm tra dữ liệu nguồn có về đúng giờ không: khai báo `warn_after`, `error_after` theo cột thời gian, rồi chạy `dbt source freshness` trước khi build.",
                    "Check that source data arrived on time: set `warn_after` and `error_after` on a timestamp column and run `dbt source freshness` before building.",
                ),
                "links": [
                    L("Source freshness", f"{DBT}/docs/deploy/source-freshness"),
                    L("freshness property", f"{DBT}/reference/resource-properties/freshness"),
                ],
            },
            {
                "level": "Basic",
                "name": "Great Expectations overview",
                "summary": bilingual(
                    "GX Core là thư viện Python. Bạn viết expectation (điều dữ liệu phải thỏa), gom chúng thành bộ, rồi chạy validation trên pandas, Spark hay SQL.",
                    "GX Core is a Python library: write expectations (what data must satisfy), group them into suites and validate pandas, Spark or SQL data.",
                ),
                "links": [
                    L("GX Core overview", "https://docs.greatexpectations.io/docs/core/introduction/gx_overview/"),
                    L("Try GX Core", f"{GX}/introduction/try_gx/", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Test severity and storing failures",
                "summary": bilingual(
                    "Không phải lỗi nào cũng phải dừng pipeline. Đặt `severity: warn` cho lỗi nhẹ. Bật `store_failures` để lưu các dòng sai vào bảng, ai cũng xem lại được.",
                    "Not every failure should stop the pipeline: set `severity: warn` for minor ones, and `store_failures` to save failing rows to a table people can inspect.",
                ),
                "links": [
                    L("severity", f"{DBT}/reference/resource-configs/severity"),
                    L("store_failures", f"{DBT}/reference/resource-configs/store_failures"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "dbt-expectations",
                "summary": bilingual(
                    "Package dbt mang nhiều kiểm tra kiểu Great Expectations vào dbt: số dòng trong khoảng, giá trị khớp regex, cột tăng dần. Không cần thêm công cụ mới.",
                    "A dbt package that brings Great Expectations-style checks into dbt: row counts in range, regex matches, increasing values, with no extra tool.",
                ),
                "links": [
                    L("dbt_expectations on dbt Hub", "https://hub.getdbt.com/metaplane/dbt_expectations/latest/"),
                    L("dbt-expectations repository", "https://github.com/metaplane/dbt-expectations"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "GX expectations",
                "summary": bilingual(
                    "Mỗi expectation là một điều kiện có tên rõ, ví dụ `ExpectColumnValuesToNotBeNull` hay `ExpectTableRowCountToBeBetween`. Expectation Gallery liệt kê các loại có sẵn.",
                    "Each expectation is a named condition such as `ExpectColumnValuesToNotBeNull` or `ExpectTableRowCountToBeBetween`; the Expectation Gallery lists what exists.",
                ),
                "links": [
                    L("Define Expectations", f"{GX}/define_expectations/"),
                    L("Expectation Gallery", "https://greatexpectations.io/expectations/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "GX validations and checkpoints",
                "summary": bilingual(
                    "Validation definition nối một bộ expectation với một tập dữ liệu. Checkpoint chạy validation rồi làm việc tiếp theo, như gửi thông báo hay cập nhật trang Data Docs.",
                    "A validation definition ties a suite to a batch of data; a checkpoint runs validations and then actions such as alerts or updating Data Docs.",
                ),
                "links": [
                    L("Run Validations", f"{GX}/run_validations/"),
                    L("Create a Checkpoint with Actions", f"{GX}/trigger_actions_based_on_results/create_a_checkpoint_with_actions/", "tutorial"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Volume and anomaly monitoring",
                "summary": bilingual(
                    "Ngoài luật viết tay, còn theo dõi số dòng, tỷ lệ rỗng, phân phối qua thời gian, rồi báo khi lệch khỏi mức thường ngày. Cách này bắt được lỗi không ai nghĩ tới để viết test.",
                    "Beyond hand-written rules, track row counts, null rates and distributions over time and alert when they drift from normal, catching problems nobody wrote a test for.",
                ),
                "links": [
                    L("Data observability (Soda)", f"{SODA}/find/data-observability"),
                    L("Metric monitoring dashboard (Soda)", f"{SODA}/find/data-observability/metric-monitoring-dashboard"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Data contracts",
                "summary": bilingual(
                    "Data contract là thỏa thuận viết thành file giữa bên sinh dữ liệu và bên dùng: schema, ý nghĩa cột, luật chất lượng, độ mới, người chịu trách nhiệm. ODCS là một chuẩn mở cho định dạng này.",
                    "A data contract is a written agreement between producer and consumer: schema, column meaning, quality rules, freshness and owner. ODCS is an open standard for the format.",
                ),
                "links": [
                    L("Open Data Contract Standard (ODCS)", "https://bitol-io.github.io/open-data-contract-standard/latest/"),
                    L("ODCS repository", "https://github.com/bitol-io/open-data-contract-standard"),
                ],
            },
            {
                "level": "Advanced",
                "name": "dbt model contracts",
                "summary": bilingual(
                    "Bật `contract: enforced` thì dbt kiểm tra tên cột, kiểu dữ liệu và constraint của model trước khi build. Đổi schema mà không báo là build hỏng ngay.",
                    "With `contract: enforced`, dbt checks a model's column names, types and constraints before building, so an unannounced schema change fails the build.",
                ),
                "links": [
                    L("Model contracts", f"{DBT}/docs/mesh/govern/model-contracts"),
                    L("contract config", f"{DBT}/reference/resource-configs/contract"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Soda contracts",
                "summary": bilingual(
                    "Soda viết kiểm tra thành contract YAML cho từng dataset: schema, số dòng, giá trị thiếu, giá trị trùng. Chạy bằng Soda Core trong pipeline, hoặc quản lý trên Soda Cloud.",
                    "Soda writes checks as a YAML contract per dataset (schema, row count, missing and duplicate values), run with Soda Core in the pipeline or managed in Soda Cloud.",
                ),
                "links": [
                    L("Contract language reference (Soda)", f"{SODA}/developer-tools/contract-language-reference"),
                    L("Cloud-managed data contracts (Soda)", f"{SODA}/find/data-testing/cloud-managed-data-contracts"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Reconciliation checks",
                "summary": bilingual(
                    "So sánh nguồn với đích sau khi chép dữ liệu: số dòng, tổng tiền, dòng bị thiếu. Đây là cách phát hiện pipeline làm rơi hay nhân đôi dữ liệu.",
                    "Compare source and target after a copy: row counts, totals, missing rows. It is how you catch a pipeline that drops or duplicates data.",
                ),
                "links": [
                    L("Reconciliation checks (Soda)", f"{SODA}/developer-tools/contract-language-reference/reconciliation-checks"),
                    L("Data reconciliation (Soda)", f"{SODA}/find/data-testing/data-reconciliation"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Unit tests for transformation logic",
                "summary": bilingual(
                    "Data test kiểm tra dữ liệu, còn unit test kiểm tra logic. Cho vài dòng đầu vào tự viết và kết quả mong đợi, để bắt lỗi SQL trước khi chạm vào dữ liệu thật.",
                    "Data tests check data; unit tests check logic, using hand-written input rows and expected output to catch SQL bugs before touching real data.",
                ),
                "links": [
                    L("Unit tests (dbt)", f"{DBT}/docs/build/unit-tests"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Write-audit-publish with table branches",
                "summary": bilingual(
                    "Ghi dữ liệu mới vào một branch của bảng Iceberg, chạy kiểm tra trên branch đó, đạt thì mới đưa lên bảng chính. Người dùng không bao giờ thấy dữ liệu chưa qua kiểm tra.",
                    "Write new data to a branch of an Iceberg table, run checks there, and publish to main only if they pass, so users never see unchecked data.",
                ),
                "links": [
                    L("Branching and tagging (Iceberg)", "https://iceberg.apache.org/docs/latest/branching/"),
                ],
            },
        ],
    },
]

QUESTIONS = []
