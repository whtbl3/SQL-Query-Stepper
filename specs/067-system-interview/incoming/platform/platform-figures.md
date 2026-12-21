# Spec hình: area:platform (bản 2, 2026-12-05)

Viết lại theo cách đã duyệt cho Modeling và Foundations: mỗi hình đi theo **thứ tự dẫn dắt của
nguồn uy tín** (thứ tự bước, cấu trúc hình), dùng dữ liệu và lời của Chalkline, không chép chữ hay
ảnh của nguồn. Mỗi mục ghi "Dẫn dắt theo".

Luật chung: nhãn trong hình bằng tiếng Anh; số lấy từ bài đọc (`system_content_platform.py`); số
thêm vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ liệu thật. Mũi tên là đường nối thật.
Desktop only, vùng hình khoảng 712px, các bước xếp dọc. Giá trị trong ô không xuống dòng. Khi tích
hợp: thêm 5 tên vào `FIGURES` trong `scripts/build_system.py`.

## pl-environments

- Chủ đề: environments.
- Dẫn dắt theo: dbt Docs "Defer", mục Example
  (https://docs.getdbt.com/reference/node-selection/defer): một model con `model_b` tham chiếu
  `model_a`; schema dev đang trống; so "standard run" với "deferred run" bằng SQL đã compile: chạy
  thường thì trỏ `dev.model_a` (chưa có, lỗi), chạy với `--defer --state` thì trỏ `prod.model_a`.
- Ý chính: mỗi người làm trong schema riêng; sửa 2 model thì build 2 model, phần cha đọc thẳng từ
  production; chỉ job deploy có quyền ghi production.
- Bố cục: ba khối xếp dọc.
  1. **Targets.** Trái: khối `profiles.yml` như bài đọc (target `dev` → schema `dbt_lan`, target
     `prod` → schema `analytics`). Phải: hai hộp đích nối từ đúng dòng: `dbt_lan` (laptop của Lan)
     và `analytics` (chỉ `deploy job` có khóa, nhãn "prod credentials live only here").
  2. **Standard run.** Một DAG nhỏ `stg_orders → fct_orders`, `fct_orders` tô "edited". Lệnh
     `dbt run --select fct_orders`. Khối SQL đã compile: `… from dbt_lan.stg_orders`, ô
     `dbt_lan.stg_orders` tô cảnh báo, nhãn "not built in dev → relation does not exist".
  3. **Deferred run.** Lệnh `dbt run --select fct_orders --defer --state prod-artifacts/`. Khối SQL
     đã compile: `… from analytics.stg_orders` (tô màu đúng). Đường nét đứt từ `fct_orders` trong
     `dbt_lan` sang `stg_orders` trong `analytics`, nhãn "unchanged parent read from prod". Dòng nhỏ
     dưới: "300 models in the project; edit 2, build 2" và "staging: zero-copy clone of prod,
     nightly" (bài đọc).
- Caption vi: "Chạy thường thì model sửa tìm model cha trong schema dev đang trống; chạy với defer thì đọc model cha từ production, nên sửa 2 model chỉ build 2 model."
- Caption en: "A plain run looks for the parent in the empty dev schema; a deferred run reads it from production, so editing 2 models builds 2."

## pl-slim-ci

- Chủ đề: ci-cd-data.
- Dẫn dắt theo: dbt Docs "Continuous integration in dbt", mục How CI works
  (https://docs.getdbt.com/docs/deploy/continuous-integration): PR mở hoặc có commit mới → CI job
  được xếp hàng → build và test các model bị ảnh hưởng trong schema tạm riêng cho PR → trạng thái
  gửi về PR → có thể bắt CI phải pass mới merge.
- Ý chính: lỗi đổi grain của `fct_orders` bị test `unique` bắt ở PR, không lọt ra dashboard.
- Bố cục: bốn bước đánh số xếp dọc, mỗi bước một dòng tiêu đề và hình nhỏ bên dưới.
  1. **Pull request opened.** Hộp PR "fct_orders: join payments", diff một dòng `join payments`.
  2. **Select what changed: `state:modified+`.** DAG 9 nút. `fct_orders` tô đậm "modified"; 2 nút
     phía sau tô nhạt "built (+)"; 6 nút còn lại xám "read from prod (defer)". Nhãn bên cạnh
     "compared with the production manifest".
  3. **Build and test in a temporary schema.** Hộp schema `pr_123` (số illustrative) chứa 3 model
     vừa build. Test `unique(order_id)` tô cảnh báo: bảng 2 dòng `order_id 1001 · payment 1`,
     `1001 · payment 2` (illustrative), nhãn "order paid twice → two rows".
  4. **Status back on the pull request.** Hộp PR với dấu ✗ "CI failed: unique(order_id)" và nút
     `Merge` mờ, nhãn "required check: merge blocked". Dòng nhỏ dưới cùng: "without CI: found when
     accounting asked why revenue rose 4%" (bài đọc).
- Caption vi: "PR chỉ build model bị sửa và các model phía sau trong schema tạm; test unique bắt lỗi nhân dòng và chặn merge."
- Caption en: "The pull request builds only the edited model and its children in a temporary schema; the unique test catches the doubled rows and blocks the merge."

## pl-terraform-flow

- Chủ đề: infrastructure-as-code.
- Dẫn dắt theo: Terraform "The Core Terraform Workflow"
  (https://developer.hashicorp.com/terraform/intro/core-workflow): ba bước Write → Plan → Apply,
  khi làm theo nhóm thì cấu hình nằm trong Git và plan được xem trong pull request trước khi
  apply; Terraform "State" docs (đã trích trong bài): state ràng buộc tài nguyên thật với cấu hình,
  để remote và có khóa.
- Ý chính: thay đổi hạ tầng đi qua file, plan được review, apply cập nhật tài nguyên và state chung.
- Bố cục: ba cột Write → Plan → Apply nối bằng đường thật, dưới cùng một dải state.
  1. **Write.** Khối HCL `snowflake_warehouse "transform"` của bài đọc, dòng `auto_suspend = 60`
     tô nhấn, nhãn "changed in a pull request".
  2. **Plan.** Khối output: `~ snowflake_warehouse.transform  auto_suspend: 600 → 60` và dòng
     `Plan: 0 to add, 1 to change, 0 to destroy` (600 illustrative). Nhãn "reviewers read this
     before apply". Hai đường mảnh đi vào ô Plan: từ state ("what Terraform manages") và từ tài
     nguyên thật ("refreshed before every operation").
  3. **Apply.** Hộp tài nguyên thật `TRANSFORM_WH` đổi `auto_suspend` thành 60 (tô màu đúng).
  - Dải dưới: `remote state (shared, locked)`, ổ khóa nhỏ, nhãn "one operation at a time; a local
    terraform.tfstate breaks team use". Đường từ Apply ghi xuống state.
  - Góc phải, không có đường nối: `TEST_BIG (created by hand)` tô cảnh báo, nhãn "not in config or
    state: Terraform does not know it exists" (bài đọc: chạy 3 tuần, không ai biết chủ).
- Caption vi: "Viết thay đổi trong Git, plan cho người duyệt xem trước, apply đổi tài nguyên và ghi vào state chung có khóa; thứ tạo tay thì Terraform không biết."
- Caption en: "Write the change in Git, let reviewers read the plan, apply changes the resource and the shared locked state; anything made by hand is invisible to Terraform."

## pl-billing-models

- Chủ đề: compute-cost.
- Dẫn dắt theo: Snowflake "Overview of warehouses", mục bảng thời gian chạy và credit
  (https://docs.snowflake.com/en/user-guide/warehouses-overview): một bảng "running time → billed"
  cho thấy mức tối thiểu 60 giây rồi tính theo giây; Google Cloud "Estimate and control costs"
  (https://cloud.google.com/bigquery/docs/best-practices-costs): dry run ước lượng byte trước khi
  chạy, LIMIT không giảm byte đọc trên bảng không clustering, maximum bytes billed làm query vượt mức
  fail mà không tính tiền.
- Ý chính: kho tính theo thời gian chạy thì kiểm soát bằng auto-suspend; kho tính theo byte quét thì
  kiểm soát bằng chọn cột, lọc partition và giới hạn byte.
- Bố cục: hai khối xếp dọc.
  1. **Billed by run time (Snowflake).** Bảng 3 dòng: ran 20 s → billed 60 s; ran 61 s → billed
     61 s; ran 10 min → billed 600 s (thời lượng chạy illustrative; luật 60 giây theo bài đọc).
     Dưới bảng, hai trục thời gian một đêm 22:00 → 08:00:
     - `TEST_WH, no auto-suspend`: một thanh liền suốt đêm tô cảnh báo, nhãn "idle but billed".
     - `TRANSFORM_WH, auto_suspend = 60`: vài khối ngắn khi có query, nhãn "auto-resume on query".
     Dòng nhỏ: "resource monitor: suspend at the credit limit".
  2. **Billed by bytes scanned (BigQuery on-demand).** Bảng `events` 2 năm vẽ thành lưới cột ×
     partition ngày. Ba dòng query, mỗi dòng có ô "dry run estimate":
     - `SELECT * FROM events LIMIT 100` → tô mọi cột, mọi partition, ước lượng 1.2 TB (illustrative),
       nhãn "LIMIT does not reduce bytes read".
     - `SELECT order_id, amount … WHERE event_date = '2026-01-15'` → tô 2 cột trong 1 partition,
       ước lượng 3 GB (illustrative), tô màu đúng.
     - Query đầu chạy với `maximum bytes billed = 100 GB` → "fails before running, no charge".
  Dòng nhỏ dưới cùng: "January bill ×3: idle test warehouse, dashboard refreshing every 5 min all
  night, SELECT * with LIMIT" (bài đọc).
- Caption vi: "Trả theo thời gian chạy thì tắt khi rảnh; trả theo byte quét thì chọn ít cột, lọc partition và đặt giới hạn byte, vì LIMIT không làm rẻ hơn."
- Caption en: "Paying for run time: suspend when idle. Paying for bytes: select fewer columns, filter partitions, cap bytes billed, because LIMIT does not make it cheaper."

## pl-storage-lifecycle

- Chủ đề: storage-cost.
- Dẫn dắt theo: Amazon S3 "Examples of S3 Lifecycle configurations"
  (https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-configuration-examples.html):
  mỗi rule gồm filter theo prefix và các action Transition (sau N ngày sang lớp nào) và Expiration
  (xóa sau N ngày); ví dụ đọc rule rồi mới nói object nào đi đâu.
- Ý chính: mỗi loại dữ liệu một rule theo prefix: file tạm xóa sau 7 ngày, raw xuống lớp lưu trữ dài
  hạn sau 30 ngày, Parquet cũ hơn 1 năm sang Standard-IA.
- Bố cục: ba khối xếp dọc.
  1. **Three lifecycle rules.** Ba thẻ rule cạnh nhau, cùng cấu trúc Filter / Transition /
     Expiration (theo bảng của bài đọc):
     - `_tmp/`: Transition — · Expiration 7 days.
     - `raw/`: Transition 30 days → Glacier Deep Archive (bài đọc chỉ nói "long-term archive class": tên lớp illustrative) · Expiration "after the agreed retention".
     - `clean/`: Transition 365 days → Standard-IA · Expiration —.
  2. **Where an object sits over time.** Trục chung day 0 → 7 → 30 → 365. Ba làn, mỗi làn nối
     từ đúng thẻ rule ở trên: `_tmp/` ở Standard rồi kết thúc ở ngày 7 (thùng rác); `raw/` ở
     Standard tới ngày 30 rồi sang Deep Archive, nhãn "retrieval takes hours"; `clean/` ở Standard
     tới ngày 365 rồi sang Standard-IA. Nhãn lớp lưu trữ đặt trên từng đoạn.
  3. **Warehouse tables keep old versions too.** Một bảng "overwritten every night" với chồng bản
     mờ phía sau, nhãn "Time Travel 90 days → up to 90 old copies kept; default is 1 day" (bài đọc).
  Dòng nhỏ dưới cùng: "after 3 years: over 70% of the lake was raw data nobody read" (bài đọc).
- Caption vi: "Mỗi prefix một rule: file tạm xóa sau 7 ngày, raw xuống lớp lưu trữ sau 30 ngày, Parquet cũ hơn 1 năm sang Standard-IA."
- Caption en: "One rule per prefix: temp files expire after 7 days, raw moves to archive after 30, Parquet older than a year moves to Standard-IA."
