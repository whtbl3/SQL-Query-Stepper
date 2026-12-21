"""Copied from specs/067-system-interview/incoming/platform/ for local review (2026-12-05)."""

"""System Design content (spec 067): the Platform & Cost area.

Written 2026-12-05 by Claude Opus 5.5 from official docs (dbt, GitHub Actions, Terraform,
Snowflake, BigQuery, Amazon S3, FinOps Foundation). Running example: the home-goods shop's data
team of five, a dbt project of about 300 models on one warehouse, and a data lake on object
storage. Numbers are illustrative.
"""

from system_content import J, M, S, bilingual, opt, vi

G = "area:platform"


def P(slug: str) -> str:
    return f"{G}/{slug}"


def src(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


DBT = "https://docs.getdbt.com"
GH = "https://docs.github.com/en/actions"
TF = "https://developer.hashicorp.com/terraform"
SF = "https://docs.snowflake.com/en/user-guide"
BQ = "https://cloud.google.com/bigquery"
SRC_DBT_STATE = src("Node selection: state method (dbt Docs)", f"{DBT}/reference/node-selection/methods#state", "Select new and modified nodes against a previous manifest.")
SRC_DBT_DEFER = src("Defer (dbt Docs)", f"{DBT}/reference/node-selection/defer", "Run a subset of models without building their parents, pointing at production.")
SRC_DBT_CI = src("Continuous integration in dbt (dbt Docs)", f"{DBT}/docs/deploy/continuous-integration", "Build and test only changed models and their children in a temporary schema per PR.")
SRC_DBT_ENVS = src("About environments (dbt Docs)", f"{DBT}/docs/environments-in-dbt", "Development and production environments.")
SRC_DBT_PROFILES = src("Connection profiles (dbt Docs)", f"{DBT}/docs/core/connect-data-platform/connection-profiles", "Targets in profiles.yml, keeping credentials out of version control.")
SRC_DBT_CLONE = src("dbt clone (dbt Docs)", f"{DBT}/reference/commands/clone", "Zero-copy clones where the platform supports them, otherwise pointer views.")
SRC_GHA = src("Understanding GitHub Actions (GitHub Docs)", f"{GH}/get-started/understand-github-actions", "Workflows as YAML in .github/workflows, triggered by events, by hand or on a schedule.")
SRC_GHA_ENVS = src("Managing environments for deployment (GitHub Docs)", f"{GH}/how-tos/deploy/configure-and-manage-deployments/manage-environments", "Required reviewers, preventing self-review, environment secrets.")
SRC_GHA_SECRETS = src("Using secrets in GitHub Actions (GitHub Docs)", f"{GH}/how-tos/write-workflows/choose-what-workflows-do/use-secrets", "How secrets reach workflows, and when they do not.")
SRC_GHA_OIDC = src("OpenID Connect (GitHub Docs)", f"{GH}/concepts/security/openid-connect", "Short-lived cloud tokens instead of long-lived secrets.")
SRC_TF_INTRO = src("What is Terraform? (HashiCorp)", f"{TF}/intro", "Infrastructure as code in versioned, human-readable files.")
SRC_TF_STATE = src("State (Terraform)", f"{TF}/language/state", "State maps real resources to configuration.")
SRC_TF_PLAN = src("terraform plan (Terraform)", f"{TF}/cli/commands/plan", "Preview changes before applying them.")
SRC_TF_REMOTE = src("Remote state (Terraform)", f"{TF}/language/state/remote", "Shared state for teams instead of a local file.")
SRC_TF_LOCK = src("State locking (Terraform)", f"{TF}/language/state/locking", "Automatic locking on operations that write state.")
SRC_TF_SENSITIVE = src("Manage sensitive data in your configuration (Terraform)", f"{TF}/language/state/sensitive-data", "Secrets in configuration end up in state and plan files.")
SRC_SF_WH = src("Overview of warehouses (Snowflake)", f"{SF}/warehouses-overview", "Per-second billing with a 60-second minimum; auto-suspend and auto-resume.")
SRC_SF_WH_CONS = src("Warehouse considerations (Snowflake)", f"{SF}/warehouses-considerations", "Larger is not necessarily faster for small queries.")
SRC_SF_RM = src("Working with resource monitors (Snowflake)", f"{SF}/resource-monitors", "Track credit usage and suspend warehouses at a limit.")
SRC_SF_TT = src("Understanding & using Time Travel (Snowflake)", f"{SF}/data-time-travel", "Retention of changed and deleted data: 1 day by default, up to 90 on Enterprise.")
SRC_BQ_PRICING = src("BigQuery pricing", f"{BQ}/pricing", "On-demand per TiB processed with the first TiB free each month; capacity per slot-hour.")
SRC_BQ_COST = src("Control costs in BigQuery", f"{BQ}/docs/best-practices-costs", "Maximum bytes billed; LIMIT does not cut cost on non-clustered tables.")
SRC_BQ_QUOTA = src("Create custom query quotas (BigQuery)", f"{BQ}/docs/custom-quotas", "Daily usage limits per project and per user.")
SRC_S3_CLASSES = src("Amazon S3 storage classes", "https://aws.amazon.com/s3/storage-classes/", "From Standard to Glacier Deep Archive, with retrieval in hours for the cheapest.")
SRC_S3_LIFECYCLE = src("Managing the lifecycle of objects (Amazon S3)", "https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html", "Transition and expiration actions.")
SRC_ICE_MAINT = src("Maintenance: expire snapshots (Apache Iceberg)", "https://iceberg.apache.org/docs/latest/maintenance/", "Snapshots accumulate until expired.")
SRC_FINOPS = src("What is FinOps? (FinOps Foundation)", "https://www.finops.org/introduction/what-is-finops/", "Shared financial accountability between engineering, finance and business.")


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Platform & Cost"),
        "summary": bilingual(
            "Những thứ quanh pipeline giúp nó thay đổi an toàn và không đốt tiền: CI/CD, hạ tầng bằng code, các môi trường tách biệt, và chi phí tính toán lẫn lưu trữ.",
            "What surrounds a pipeline so it can change safely without burning money: CI/CD, infrastructure as code, separate environments, and compute and storage cost.",
        ),
        "reading": bilingual(
            """
## Vì sao cần học phần này

Team data của cửa hàng có 5 người và một project dbt khoảng 300 model. Một chiều thứ Sáu, một bạn sửa model `fct_orders` trên máy, chạy thử thấy ổn, rồi chạy thẳng lên production. Model đổi grain mà không ai xem. Tối đó, 40 model phía sau build lại trên dữ liệu sai, và dashboard doanh thu cuối tuần sai. Cuối tháng, hóa đơn kho phân tích cao gấp ba tháng trước. Một warehouse thử nghiệm ai đó tạo bằng tay đã chạy suốt 3 tuần.

Không có lỗi nào là lỗi SQL khó. Chúng là lỗi nền tảng: không có bước kiểm tra trước khi lên production, không biết hạ tầng nào đang chạy, và không ai nhìn chi phí.

## Các chủ đề

1. **CI/CD cho data**: chạy test cho mọi pull request, chỉ build phần bị đổi, và deploy có người duyệt.
2. **Infrastructure as code**: khai báo warehouse, bucket, quyền bằng Terraform để biết chính xác cái gì đang tồn tại.
3. **Môi trường dev, staging, prod**: mỗi người thử trên dữ liệu thật mà không chạm vào production.
4. **Chi phí tính toán**: kho tính tiền theo thời gian chạy hay theo dữ liệu quét, và cách đặt giới hạn.
5. **Chi phí lưu trữ**: lớp lưu trữ, vòng đời dữ liệu, và những bản sao lịch sử ít ai để ý.

## Nên học theo thứ tự nào

Bắt đầu với môi trường, vì CI/CD cần một chỗ để chạy thử không phải production. Tiếp theo là CI/CD, nơi chặn lỗi trước khi nó lên production. Infrastructure as code đi sau, khi số warehouse, bucket và quyền đủ nhiều để không còn quản lý bằng tay được. Hai bài chi phí đi cuối. FinOps Foundation mô tả FinOps là một framework và văn hóa: kỹ thuật, tài chính và kinh doanh cùng chịu trách nhiệm về chi phí, thay vì chỉ một bên. Case cuối mảng ghép cả năm phần.

Mọi bài dùng chung team data 5 người ở trên. Các con số là minh họa.

Liên quan: mảng Nền tảng nói về Git workflow và Docker. Trang công cụ dbt và Warehouse có link chi tiết.
""",
            """
## Why this matters

The shop's data team has 5 people and a dbt project of about 300 models. One Friday afternoon someone edits `fct_orders` locally, sees it work, and runs it straight against production. The model changes grain and nobody reviews it. That evening 40 downstream models rebuild on wrong data and the weekend revenue dashboard is wrong. At month end the warehouse bill is three times last month's: a test warehouse someone created by hand has been running for 3 weeks.

None of these are hard SQL problems. They are platform problems: no check before production, no record of what infrastructure exists, and nobody watching cost.

## The topics

1. **CI/CD for data**: test every pull request, build only what changed, deploy with approval.
2. **Infrastructure as code**: declare warehouses, buckets and permissions in Terraform so you know exactly what exists.
3. **Dev, staging and prod environments**: everyone tests on real data without touching production.
4. **Compute cost**: warehouses bill by run time or by data scanned, and how to set limits.
5. **Storage cost**: storage classes, data lifecycle, and the historical copies few people notice.

## Suggested order

Start with environments, because CI/CD needs a place to test that is not production. Then CI/CD, which stops mistakes before production. Infrastructure as code follows, once there are too many warehouses, buckets and permissions to manage by hand. The two cost topics come last. The FinOps Foundation describes FinOps as a framework and cultural practice in which engineering, finance and business share accountability for cost instead of leaving it to one side. The case at the end puts all five together.

Every topic uses the five-person team above, so the fixes build on each other. Numbers are illustrative.

Related: the Foundations area covers Git workflow and Docker. The dbt and Warehouse tool pages have detailed links.
""",
        ),
        "subgroups": [
            {"label": bilingual("Thay đổi an toàn", "Safe change"), "items": ["environments", "ci-cd-data", "infrastructure-as-code"]},
            {"label": bilingual("Chi phí", "Cost"), "items": ["compute-cost", "storage-cost"]},
        ],
        "sources": [SRC_DBT_CI, SRC_TF_INTRO, SRC_DBT_ENVS, SRC_SF_WH, SRC_FINOPS],
    },
    {
        "id": P("environments"),
        "kind": "pattern",
        "group": G,
        "title": vi("Môi trường dev, staging, prod"),
        "summary": bilingual(
            "Mỗi người làm việc trong một chỗ riêng, thử trên dữ liệu gần giống thật, và chỉ một quy trình có kiểm soát được ghi vào production.",
            "Everyone works in their own space, tests on data close to real, and only a controlled process writes to production.",
        ),
        "reading": bilingual(
            """
## Vấn đề: ai cũng chạy thẳng lên production

Cả 5 người trong team dùng chung một tài khoản kho, ghi vào cùng schema `analytics`. Muốn thử một model, họ chạy `dbt run` và model production bị ghi đè. Hai người sửa cùng một model trong cùng một giờ thì người chạy sau thắng. Dashboard đôi lúc hiện số của một bản đang thử dở.

## Hai, ba môi trường

Tài liệu dbt chia môi trường thành hai loại. **Production** là nơi người dùng cuối đọc. **Development** là nơi kỹ sư làm việc, thử đi thử lại mà không ảnh hưởng ai. Nhiều team thêm **staging**: một bản gần giống production để chạy thử cả pipeline trước khi phát hành.

Với dbt Core, môi trường được chọn qua **target** trong `profiles.yml`. Mỗi target trỏ tới một schema hoặc database khác, với thông tin đăng nhập khác. File profile nằm ngoài repo, để mật khẩu không bị commit.

```yaml
shop:
  target: dev
  outputs:
    dev:
      schema: dbt_lan        # mỗi người một schema
    prod:
      schema: analytics      # chỉ job deploy dùng
```

Nguyên tắc quan trọng nhất: **thông tin đăng nhập production chỉ có ở nơi chạy job production**, không có trên laptop của ai.

## Thử trên dữ liệu thật mà không tốn kém

Mỗi người một schema dev thì phải có dữ liệu trong đó. Build lại cả 300 model cho mỗi người thì tốn tiền và mất cả giờ. Có hai cách:

- **Defer.** Tài liệu dbt mô tả defer là chạy một phần model trong sandbox mà không phải build các model phía trên. Model được sửa đọc thẳng từ bảng production cho những phần cha không đổi. Sửa 2 model thì chỉ build 2 model.
- **Zero-copy clone.** Lệnh `dbt clone` tạo bản sao các bảng từ một môi trường khác. Nếu nền tảng hỗ trợ zero-copy clone (Snowflake, Databricks, BigQuery), bản sao gần như không tốn thêm chỗ lúc tạo. Nếu không, dbt tạo view trỏ về bảng gốc. Staging có thể là một bản clone của production, làm mới mỗi đêm.

::fig pl-environments

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Thứ Hai | Mọi người chạy dbt vào cùng schema `analytics` | Dashboard có lúc hiện số đang thử |
| Thứ Ba | Tách target `dev` theo người, `prod` chỉ cho job deploy | Không ai ghi đè production nữa |
| Thứ Tư | Mỗi người build lại cả 300 model trong schema dev | Chi phí kho tăng, mỗi lần chờ 40 phút |
| Thứ Năm | Dùng defer tới production, chỉ build model đã sửa | Thử trong vài phút |

## Trade-off và khi nào chọn cách khác

Defer và clone đọc dữ liệu production, nên người làm dev thấy dữ liệu thật, kể cả dữ liệu cá nhân. Nếu dữ liệu nhạy cảm, môi trường dev cần dữ liệu đã che hoặc đã giảm bớt. Thêm staging nghĩa là thêm một chỗ phải giữ cho giống production. Team nhỏ có thể chỉ cần dev và prod, với CI chạy trong schema tạm.

## Phỏng vấn hay hỏi gì

- *"Bạn tách môi trường cho project dbt thế nào?"* Mỗi người một schema dev qua target riêng. Production chỉ được ghi bởi job deploy, và chỉ nơi đó có thông tin đăng nhập production.
- *"Làm sao thử một model mà không build lại cả project?"* Defer tới production, hoặc clone các bảng cần thiết.
- *"Staging để làm gì?"* Chạy thử cả pipeline trên bản gần giống production trước khi phát hành.
""",
            """
## The problem: everyone runs straight against production

All 5 people share one warehouse account and write to the same `analytics` schema. To try a model they run `dbt run`, overwriting the production model. Two people editing the same model in the same hour means the last one wins. Dashboards sometimes show numbers from a half-finished experiment.

## Two or three environments

The dbt docs split environments into two kinds. **Production** is what end users read. **Development** is where engineers work and iterate without affecting anyone. Many teams add **staging**: a near copy of production for testing the whole pipeline before release.

In dbt Core, the environment is chosen through a **target** in `profiles.yml`. Each target points to a different schema or database with different credentials. The profile lives outside the repo so passwords are never committed.

```yaml
shop:
  target: dev
  outputs:
    dev:
      schema: dbt_lan        # one schema per person
    prod:
      schema: analytics      # used only by the deploy job
```

The most important rule: **production credentials exist only where production jobs run**, never on anyone's laptop.

## Testing on real data without the cost

One dev schema per person needs data in it. Rebuilding all 300 models for each person costs money and takes an hour. Two options:

- **Defer.** The dbt docs describe defer as running a subset of models in a sandbox without first building their upstream parents. Edited models read unchanged parents straight from production tables. Edit 2 models, build 2 models.
- **Zero-copy clone.** `dbt clone` copies tables from another environment. If the platform supports zero-copy cloning (Snowflake, Databricks, BigQuery), the copy takes almost no extra storage when created; otherwise dbt creates views pointing at the source. Staging can be a clone of production refreshed nightly.

::fig pl-environments

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Monday | Everyone runs dbt into the shared `analytics` schema | Dashboards sometimes show experiments |
| Tuesday | Per-person `dev` targets, `prod` only for the deploy job | Nobody overwrites production |
| Wednesday | Each person rebuilds all 300 models in dev | Warehouse cost up, 40-minute waits |
| Thursday | Defer to production, build only edited models | Tests take minutes |

## Trade-offs and alternatives

Defer and clone read production data, so developers see real data, personal data included. If the data is sensitive, dev needs masked or reduced data. Adding staging means one more place to keep in line with production. A small team may need only dev and prod, with CI running in temporary schemas.

## What interviews ask

- *"How do you separate environments for a dbt project?"* One dev schema per person through its own target. Only the deploy job writes to production, and only it has production credentials.
- *"How do you test one model without rebuilding the project?"* Defer to production, or clone the tables you need.
- *"What is staging for?"* Testing the whole pipeline on a near copy of production before release.
""",
        ),
        "sources": [SRC_DBT_ENVS, SRC_DBT_PROFILES, SRC_DBT_DEFER, SRC_DBT_CLONE],
    },
    {
        "id": P("ci-cd-data"),
        "kind": "pattern",
        "group": G,
        "title": vi("CI/CD cho data"),
        "summary": bilingual(
            "Mỗi pull request tự build và test phần bị đổi trong một schema tạm; chỉ gộp khi qua; deploy production có người duyệt và không dùng mật khẩu dài hạn.",
            "Every pull request builds and tests what changed in a temporary schema; merge only when it passes; production deploys need approval and no long-lived passwords.",
        ),
        "reading": bilingual(
            """
## Vấn đề: lỗi đổi grain chỉ bị phát hiện ở dashboard

Bạn sửa `fct_orders` thêm một join với `payments`, vô tình làm mỗi đơn trả hai lần thành hai dòng. Trên máy, model chạy không lỗi. Không có bước nào chạy test `unique` trên `order_id` trước khi gộp. Lỗi lên production và chỉ bị phát hiện khi kế toán hỏi vì sao doanh thu tăng 4%.

## CI: kiểm tra mọi pull request

**CI** (continuous integration) là chạy build và test tự động mỗi khi có pull request. Với project dbt 300 model, build lại toàn bộ cho mỗi pull request vừa chậm vừa tốn. dbt có cách chỉ build phần cần:

- **`state:modified`** chọn các node mới hoặc bị đổi, bằng cách so với **manifest** (file mô tả project) của lần chạy production gần nhất. Thêm dấu `+` để lấy cả các model phía sau.
- **Defer** cho các model cha không đổi được đọc thẳng từ production, không phải build lại.

Tài liệu dbt mô tả job CI đúng như vậy: khi có pull request, dbt build và test các model bị ảnh hưởng trong một **schema tạm riêng cho pull request đó**. Kết quả được gửi về pull request, và có thể đặt luật chỉ cho gộp khi CI qua. Cách làm này thường được gọi là "Slim CI".

Với dbt Core, cùng ý tưởng chạy trên GitHub Actions. **Workflow** là file YAML trong `.github/workflows`, chạy khi có sự kiện như mở pull request, chạy tay, hoặc theo lịch. Một workflow CI tải manifest production, chạy `dbt build --select state:modified+ --defer --state prod-artifacts/` vào một schema tạm, rồi xóa schema đó.

::fig pl-slim-ci

## CD: đưa lên production có kiểm soát

**CD** (continuous delivery) là deploy tự động sau khi gộp. Hai điểm quan trọng:

- **Người duyệt.** GitHub Actions có **environment** với luật bảo vệ: tối đa 6 người hoặc nhóm được chỉ định duyệt, chỉ cần một người đồng ý, và có thể chặn người tự duyệt lần chạy do chính mình kích hoạt. Job deploy production gắn với environment `production`, nên phải có người duyệt mới chạy.
- **Không lưu mật khẩu dài hạn.** Tài liệu GitHub về OIDC: thay vì chép credential của cloud thành secret dài hạn, cấu hình tin cậy OIDC ở nhà cung cấp cloud, và workflow xin một token ngắn hạn mỗi lần chạy. Secret cũng không được truyền cho workflow chạy từ fork, nên pull request từ người ngoài không đọc được chúng.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Thứ Sáu | Gộp thay đổi `fct_orders` không qua CI | Không ai thấy |
| Thứ Bảy | Job production build lại 40 model trên dữ liệu trùng | Doanh thu cuối tuần cao 4% |
| Tuần sau | CI chạy `state:modified+` với defer, test `unique` trên `order_id` | Pull request tương tự bị chặn trước khi gộp |
| Tuần sau | Deploy production cần một người duyệt, dùng OIDC | Không còn mật khẩu kho trong secret của repo |

## Trade-off và khi nào chọn cách khác

CI chỉ bắt được lỗi mà test có thể bắt. Không có test `unique` thì CI vẫn xanh. `state:modified` đôi khi bỏ sót thay đổi gián tiếp, như đổi một macro hay biến môi trường, nên định kỳ vẫn nên build cả project. Người duyệt làm deploy chậm hơn. Với thay đổi nhỏ và có test tốt, nhiều team chỉ cần CI xanh là gộp và deploy tự động.

## Phỏng vấn hay hỏi gì

- *"Slim CI là gì?"* Chỉ build và test model bị đổi và các model phía sau, so với manifest production, đọc model cha từ production bằng defer, trong schema tạm.
- *"Làm sao workflow CI kết nối kho mà không lưu mật khẩu trong repo?"* Dùng secret của GitHub, tốt hơn là OIDC để xin token ngắn hạn.
- *"Ai được deploy production?"* Job deploy gắn với environment có người duyệt, không phải từ laptop.
""",
            """
## The problem: a grain change found only on the dashboard

You edit `fct_orders` to add a join with `payments`, accidentally turning each order paid twice into two rows. Locally the model runs without error. No step runs the `unique` test on `order_id` before merging. The bug reaches production and is only noticed when accounting asks why revenue is up 4%.

## CI: check every pull request

**CI** (continuous integration) runs builds and tests automatically on every pull request. For a 300-model dbt project, rebuilding everything per pull request is slow and costly. dbt can build only what is needed:

- **`state:modified`** selects new or changed nodes by comparing against the **manifest** (a file describing the project) from the last production run. Add `+` to include downstream models.
- **Defer** lets unchanged parent models be read straight from production instead of rebuilt.

The dbt docs describe a CI job exactly this way: when a pull request opens, dbt builds and tests the affected models in a **temporary schema unique to that pull request**. Results are posted back to the pull request, and you can require CI to pass before merging. This is often called "Slim CI".

With dbt Core, the same idea runs on GitHub Actions. A **workflow** is a YAML file in `.github/workflows` that runs on events such as opening a pull request, by hand, or on a schedule. A CI workflow downloads the production manifest, runs `dbt build --select state:modified+ --defer --state prod-artifacts/` into a temporary schema, then drops it.

::fig pl-slim-ci

## CD: controlled releases to production

**CD** (continuous delivery) deploys automatically after merging. Two points matter:

- **Approval.** GitHub Actions **environments** have protection rules: up to 6 named people or teams as reviewers, only one needs to approve, and you can prevent people approving runs they triggered. The production deploy job uses the `production` environment, so it waits for approval.
- **No long-lived passwords.** GitHub's OIDC docs: instead of copying cloud credentials into long-lived secrets, configure OIDC trust at the cloud provider and have the workflow request a short-lived token each run. Secrets are also not passed to workflows triggered from forks, so outside pull requests cannot read them.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Friday | `fct_orders` change merged without CI | Nobody notices |
| Saturday | Production job rebuilds 40 models on duplicated data | Weekend revenue 4% high |
| Next week | CI runs `state:modified+` with defer and a `unique` test on `order_id` | A similar pull request is blocked before merge |
| Next week | Production deploy needs one approval and uses OIDC | No warehouse password in repo secrets |

## Trade-offs and alternatives

CI only catches what tests can catch; without a `unique` test it stays green. `state:modified` can miss indirect changes, such as a macro or an environment variable, so build the whole project periodically too. Approval slows deploys. For small, well-tested changes many teams merge and deploy automatically once CI is green.

## What interviews ask

- *"What is Slim CI?"* Build and test only changed models and their children, compared with the production manifest, reading parents from production with defer, in a temporary schema.
- *"How does the CI workflow reach the warehouse without a password in the repo?"* GitHub secrets, or better, OIDC for short-lived tokens.
- *"Who can deploy to production?"* A deploy job tied to an environment with reviewers, not a laptop.
""",
        ),
        "sources": [SRC_DBT_CI, SRC_DBT_STATE, SRC_DBT_DEFER, SRC_GHA, SRC_GHA_ENVS, SRC_GHA_OIDC, SRC_GHA_SECRETS],
    },
    {
        "id": P("infrastructure-as-code"),
        "kind": "pattern",
        "group": G,
        "title": vi("Infrastructure as code"),
        "summary": bilingual(
            "Khai báo warehouse, bucket, role và quyền trong file Terraform có version, xem trước thay đổi bằng plan, và giữ state ở nơi dùng chung có khóa.",
            "Declare warehouses, buckets, roles and grants in versioned Terraform files, preview changes with plan, and keep state in a shared, locked place.",
        ),
        "reading": bilingual(
            """
## Vấn đề: không ai biết hạ tầng nào đang chạy

Sau hai năm, tài khoản kho có 11 warehouse, 30 role, và hàng trăm quyền được cấp bằng tay qua giao diện web. Không ai biết warehouse `TEST_BIG` của ai, có dùng không. Một bạn tạo nó để thử một job nặng rồi quên. Nó chạy suốt 3 tuần. Khi cần dựng lại môi trường staging giống production, team mất hai ngày dò từng cài đặt.

## Infrastructure as code

**Infrastructure as code** (IaC) là khai báo hạ tầng bằng file cấu hình thay vì bấm tay. Tài liệu Terraform mô tả nó là công cụ cho phép định nghĩa tài nguyên cloud và on-prem trong file đọc được, có version, dùng lại và chia sẻ được, rồi quản lý chúng bằng một quy trình nhất quán. Với Data Engineer, các tài nguyên thường gặp là warehouse, database, schema, role, quyền, bucket lưu trữ và service account.

```hcl
resource "snowflake_warehouse" "transform" {
  name           = "TRANSFORM_WH"
  warehouse_size = "SMALL"
  auto_suspend   = 60
}
```

File nằm trong Git, nên mỗi thay đổi hạ tầng đi qua pull request và review như code.

## Plan, apply và state

- **`terraform plan`** tạo kế hoạch thực thi để xem trước thay đổi: đọc trạng thái hiện tại của tài nguyên thật, so với cấu hình, và đề xuất những thay đổi cần làm. Người review đọc plan trước khi ai đó chạy `apply`.
- **State** là nơi Terraform lưu mối liên hệ giữa tài nguyên thật và cấu hình. Terraform dùng state để quyết định cần thay đổi gì, và refresh state với hạ tầng thật trước mỗi thao tác.
- Mặc định state nằm trong file `terraform.tfstate` trên máy. Tài liệu Terraform nói làm việc theo team với file local rất phức tạp: mỗi người phải chắc có state mới nhất và không ai chạy cùng lúc. **Remote state** lưu state ở nơi dùng chung.
- **Locking**: nếu backend hỗ trợ, Terraform tự khóa state cho mọi thao tác có thể ghi state, để không ai làm hỏng nó. Khóa thất bại thì Terraform dừng. Có thể tắt bằng `-lock=false`, nhưng tài liệu khuyên không nên.

::fig pl-terraform-flow

## Secret và state

Nếu bạn ghi secret thẳng vào cấu hình, Terraform sẽ lưu secret đó trong state và plan file. Vì vậy state phải được bảo vệ như một secret: đặt ở backend có mã hóa và phân quyền chặt, không commit vào Git.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | Warehouse `TEST_BIG` tạo bằng tay, không auto-suspend | Không ai biết |
| Tháng 1 | Chạy liên tục 3 tuần | Hóa đơn gấp ba |
| Tháng 2 | Khai báo warehouse, role, quyền bằng Terraform, state ở remote backend có khóa | Mọi thay đổi đi qua pull request |
| Tháng 3 | Ai đó lại tạo warehouse bằng tay | `terraform plan` không thấy nó. Cần kiểm tra định kỳ tài nguyên không do Terraform quản lý |

## Trade-off và khi nào chọn cách khác

IaC tốn công lúc đầu, nhất là khi phải đưa hạ tầng đã có vào Terraform. Khi một số người vẫn sửa tay qua giao diện, cấu hình và thực tế lệch nhau. Plan lần sau có thể đề xuất xóa hay ghi đè thay đổi tay đó. Team rất nhỏ với vài tài nguyên có thể quản lý bằng tay, nhưng nên ghi lại.

## Phỏng vấn hay hỏi gì

- *"Vì sao quản lý warehouse và quyền bằng Terraform?"* Biết chính xác cái gì tồn tại, thay đổi được review, dựng lại môi trường giống hệt.
- *"Terraform state là gì, để ở đâu?"* Liên kết giữa tài nguyên thật và cấu hình. Để ở remote backend có khóa và mã hóa, không để local hay trong Git.
- *"Hai người chạy apply cùng lúc thì sao?"* Locking của backend chặn người thứ hai.
""",
            """
## The problem: nobody knows what infrastructure is running

After two years the warehouse account has 11 warehouses, 30 roles and hundreds of grants made by hand in the web console. Nobody knows who owns `TEST_BIG` or whether it is used. Someone created it to try a heavy job and forgot it; it ran for 3 weeks. When the team needs staging rebuilt to match production, it takes two days to trace every setting.

## Infrastructure as code

**Infrastructure as code** (IaC) declares infrastructure in configuration files instead of clicking. The Terraform docs describe it as a tool to define cloud and on-prem resources in human-readable files you can version, reuse and share, then manage them with a consistent workflow. For data engineers the usual resources are warehouses, databases, schemas, roles, grants, storage buckets and service accounts.

```hcl
resource "snowflake_warehouse" "transform" {
  name           = "TRANSFORM_WH"
  warehouse_size = "SMALL"
  auto_suspend   = 60
}
```

The files live in Git, so every infrastructure change goes through a pull request and review like code.

## Plan, apply and state

- **`terraform plan`** creates an execution plan to preview changes: it reads the current state of real resources, compares it with the configuration and proposes the changes needed. Reviewers read the plan before anyone runs `apply`.
- **State** is where Terraform stores the bindings between real resources and the configuration. Terraform uses it to decide what to change and refreshes it against real infrastructure before every operation.
- By default state lives in a local `terraform.tfstate` file. The Terraform docs say a local file makes team use complicated: everyone must have the latest state and nobody may run at the same time. **Remote state** keeps it in a shared store.
- **Locking**: if the backend supports it, Terraform locks state for every operation that could write it, so nobody corrupts it. If locking fails, Terraform stops. `-lock=false` disables it, but the docs advise against that.

::fig pl-terraform-flow

## Secrets and state

If you put secrets directly in configuration, Terraform stores them in state and plan files. So state must be protected like a secret: kept in an encrypted, tightly permissioned backend, never committed to Git.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | `TEST_BIG` created by hand, no auto-suspend | Nobody knows |
| January | Runs nonstop for 3 weeks | Bill triples |
| February | Warehouses, roles and grants in Terraform, remote state with locking | Every change goes through a pull request |
| March | Someone creates a warehouse by hand again | `terraform plan` does not see it; periodically check for unmanaged resources |

## Trade-offs and alternatives

IaC costs effort up front, especially importing existing infrastructure. When some people still change things in the console, configuration and reality drift, and the next plan may propose deleting or overwriting the manual change. A very small team with a few resources can manage by hand, but should write it down.

## What interviews ask

- *"Why manage warehouses and grants with Terraform?"* You know exactly what exists, changes are reviewed, and environments can be rebuilt identically.
- *"What is Terraform state and where does it live?"* The binding between real resources and configuration; in a locked, encrypted remote backend, never local or in Git.
- *"Two people run apply at once?"* Backend locking blocks the second.
""",
        ),
        "sources": [SRC_TF_INTRO, SRC_TF_PLAN, SRC_TF_STATE, SRC_TF_REMOTE, SRC_TF_LOCK, SRC_TF_SENSITIVE],
    },
    {
        "id": P("compute-cost"),
        "kind": "pattern",
        "group": G,
        "title": vi("Chi phí tính toán của kho"),
        "summary": bilingual(
            "Kho tính tiền theo thời gian warehouse chạy hoặc theo dữ liệu mỗi query quét. Biết mình trả theo cách nào thì mới biết tắt cái gì, giới hạn cái gì.",
            "Warehouses bill by how long compute runs or by how much data each query scans. Knowing which you pay for tells you what to switch off and what to cap.",
        ),
        "reading": bilingual(
            """
## Vấn đề: hóa đơn tăng gấp ba mà không ai chạy thêm job

Hóa đơn tháng 1 của kho cao gấp ba tháng 12. Không có pipeline mới. Khi đào sâu, team thấy ba nguyên nhân: một warehouse thử nghiệm không bao giờ tự tắt; một dashboard refresh mỗi 5 phút suốt đêm dù không ai xem; và một analyst chạy `SELECT *` trên bảng sự kiện 2 năm, kèm `LIMIT 100`, nghĩ là chỉ đọc 100 dòng.

## Hai cách tính tiền

**Theo thời gian chạy (Snowflake).** Warehouse tốn credit khi đang chạy. Tài liệu Snowflake: tính theo giây, tối thiểu 60 giây mỗi lần warehouse khởi động. Warehouse lớn hơn tốn nhiều credit hơn mỗi giờ. Hai cài đặt quan trọng nhất:

- **Auto-suspend**: tắt warehouse khi không có query trong một khoảng thời gian, để không đốt credit khi rảnh. **Auto-resume** bật lại khi có query mới.
- **Kích thước**: tài liệu nói warehouse lớn hơn không nhất thiết nhanh hơn với query nhỏ, đơn giản. Hãy chọn kích thước theo khối lượng thật.

**Resource monitor** theo dõi credit của warehouse, và có thể suspend warehouse khi chạm hạn mức.

**Theo dữ liệu quét (BigQuery on-demand).** Tiền tính theo số byte mỗi query xử lý, 1 TiB đầu mỗi tháng miễn phí. Lưu ý từ tài liệu BigQuery: với bảng không có clustering, **`LIMIT` không làm giảm chi phí**, vì query vẫn quét cả các cột được chọn. Cách kiểm soát:

- Chỉ chọn cột cần, lọc theo cột partition để bỏ qua dữ liệu không cần.
- **Maximum bytes billed**: BigQuery ước lượng số byte trước khi chạy. Vượt giới hạn thì query thất bại mà không tốn tiền.
- **Custom quota**: giới hạn lượng dữ liệu xử lý mỗi ngày cho cả project, hoặc cho mỗi người dùng.

BigQuery còn có cách tính theo **capacity** (slot-hour), giống trả theo thời gian chạy, hợp khi khối lượng lớn và đều.

::fig pl-billing-models

## Biết tiền đi đâu

Không đo thì không giảm được. Gắn tag hay tách warehouse theo nhóm việc (ELT, BI, ad-hoc), để biết nhóm nào tiêu bao nhiêu. Theo FinOps Foundation, chi phí là trách nhiệm chung giữa kỹ thuật, tài chính và kinh doanh. Mỗi nhóm cần thấy phần tiền của mình.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | Warehouse thử nghiệm không auto-suspend | Chạy 24/7 |
| Tháng 1 | Dashboard refresh mỗi 5 phút cả đêm | Warehouse BI không bao giờ được tắt |
| Tháng 1 | `SELECT * ... LIMIT 100` trên bảng 2 năm ở BigQuery | Một query quét vài TB |
| Tháng 2 | Auto-suspend 60 giây, resource monitor, maximum bytes billed, refresh theo giờ làm việc | Hóa đơn về mức cũ |

## Trade-off và khi nào chọn cách khác

Auto-suspend quá ngắn thì warehouse bật tắt liên tục, mỗi lần bật tốn tối thiểu 60 giây, và cache cục bộ của warehouse bị mất. Giới hạn byte chặt quá thì query hợp lệ của analyst bị chặn. On-demand hợp khi khối lượng thất thường. Khi dùng nhiều và đều, trả theo capacity thường dễ dự đoán hơn.

## Phỏng vấn hay hỏi gì

- *"Kho tính tiền thế nào, và bạn giảm chi phí ra sao?"* Nói rõ mô hình: theo thời gian chạy thì tắt khi rảnh và chọn đúng cỡ; theo byte quét thì chọn ít cột, lọc partition, đặt giới hạn byte.
- *"`LIMIT 10` có làm query BigQuery rẻ hơn không?"* Với bảng không có clustering thì không, vì vẫn quét các cột được chọn.
- *"Làm sao để một query sai không đốt cả tháng ngân sách?"* Maximum bytes billed, custom quota, resource monitor.
""",
            """
## The problem: the bill triples though nobody added jobs

January's warehouse bill is three times December's. No new pipelines. Digging in, the team finds three causes: a test warehouse that never suspends; a dashboard refreshing every 5 minutes all night with nobody watching; and an analyst running `SELECT *` on a 2-year events table with `LIMIT 100`, thinking it reads only 100 rows.

## Two billing models

**By run time (Snowflake).** A warehouse consumes credits while it runs. The Snowflake docs: per-second billing with a 60-second minimum each time the warehouse starts. Bigger warehouses use more credits per hour. Two settings matter most:

- **Auto-suspend** turns the warehouse off after a period with no queries, so it does not burn credits while idle. **Auto-resume** starts it again when a query arrives.
- **Size**: the docs say a bigger warehouse is not necessarily faster for small, simple queries. Size to the real workload.

A **resource monitor** tracks warehouse credits and can suspend the warehouse when it reaches a limit.

**By data scanned (BigQuery on-demand).** You pay for the bytes each query processes, with the first TiB each month free. Note from the BigQuery docs: on non-clustered tables **`LIMIT` does not reduce cost**, because the query still scans the selected columns. Controls:

- Select only the columns you need and filter on the partition column to skip unneeded data.
- **Maximum bytes billed**: BigQuery estimates bytes before running; over the limit, the query fails without a charge.
- **Custom quotas**: daily limits on data processed for a whole project or per user.

BigQuery also offers **capacity** pricing (slot-hours), similar to paying for run time, which suits large, steady workloads.

::fig pl-billing-models

## Knowing where the money goes

You cannot reduce what you do not measure. Tag or split warehouses by workload (ELT, BI, ad hoc) to see who spends what. Per the FinOps Foundation, cost is a shared responsibility between engineering, finance and business, and each group needs to see its own share.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | Test warehouse without auto-suspend | Runs 24/7 |
| January | Dashboard refreshes every 5 minutes overnight | BI warehouse never suspends |
| January | `SELECT * ... LIMIT 100` on a 2-year BigQuery table | One query scans several TB |
| February | 60-second auto-suspend, resource monitor, maximum bytes billed, refresh only in working hours | Bill back to normal |

## Trade-offs and alternatives

Too short an auto-suspend makes the warehouse start and stop constantly, each start billed for at least 60 seconds, and its local cache is lost. Byte limits set too tight block legitimate analyst queries. On-demand suits irregular workloads; for heavy, steady use, capacity pricing is usually more predictable.

## What interviews ask

- *"How is your warehouse billed and how do you cut cost?"* Name the model: for run time, suspend when idle and size correctly; for bytes scanned, fewer columns, partition filters, byte limits.
- *"Does `LIMIT 10` make a BigQuery query cheaper?"* Not on non-clustered tables; the selected columns are still scanned.
- *"How do you stop one bad query burning the monthly budget?"* Maximum bytes billed, custom quotas, resource monitors.
""",
        ),
        "sources": [SRC_SF_WH, SRC_SF_WH_CONS, SRC_SF_RM, SRC_BQ_PRICING, SRC_BQ_COST, SRC_BQ_QUOTA, SRC_FINOPS],
    },
    {
        "id": P("storage-cost"),
        "kind": "pattern",
        "group": G,
        "title": vi("Chi phí lưu trữ"),
        "summary": bilingual(
            "Lưu trữ rẻ từng GB nhưng cộng dồn theo năm. Chọn lớp lưu trữ theo tần suất đọc, đặt vòng đời để chuyển hay xóa dữ liệu cũ, và nhớ các bản lịch sử mà kho tự giữ.",
            "Storage is cheap per GB but adds up over years. Pick storage classes by read frequency, set lifecycles to move or delete old data, and remember the history copies warehouses keep.",
        ),
        "reading": bilingual(
            """
## Vấn đề: data lake chỉ có lớn lên

Data lake của cửa hàng giữ sự kiện web thô dạng JSON từ ngày đầu, cộng bản Parquet đã làm sạch, cộng file tạm của các job Spark. Không có gì bị xóa. Sau 3 năm, hơn 70% dung lượng là dữ liệu thô không ai đọc lại kể từ khi được chuyển sang Parquet, cùng hàng nghìn thư mục `_tmp` của job đã hỏng. Tất cả nằm ở lớp lưu trữ đắt nhất.

## Lớp lưu trữ

Object storage có nhiều **lớp lưu trữ**, đổi giá lưu lấy giá và tốc độ đọc. Amazon S3 có S3 Standard cho dữ liệu đọc thường xuyên, S3 Standard-IA cho dữ liệu ít đọc, và các lớp Glacier để lưu trữ dài hạn. Rẻ nhất là S3 Glacier Deep Archive, lấy lại mất hàng giờ. **S3 Intelligent-Tiering** tự chuyển dữ liệu giữa các tầng khi không biết trước tần suất đọc. Google Cloud Storage và Azure Blob có các lớp tương tự.

Câu hỏi để chọn: **dữ liệu này được đọc bao lâu một lần, và khi cần thì chờ được bao lâu?**

## Vòng đời dữ liệu

**Lifecycle rule** tự động hóa việc đó. Tài liệu S3 mô tả hai loại hành động:

- **Transition**: chuyển object sang lớp khác sau một thời gian, ví dụ sang Standard-IA sau 30 ngày, sang Glacier sau một năm.
- **Expiration**: xóa object khi hết hạn, ví dụ file tạm sau 7 ngày, hay dữ liệu thô sau thời hạn lưu theo quy định.

Một chính sách hợp lý cho data lake của cửa hàng:

| Dữ liệu | Quy tắc |
|---|---|
| `_tmp/` của job | Xóa sau 7 ngày |
| JSON thô | Standard 30 ngày, rồi lớp lưu trữ dài hạn; xóa sau thời hạn mà pháp chế và kinh doanh thống nhất |
| Parquet đã làm sạch | Giữ ở Standard; phân vùng cũ hơn 1 năm chuyển sang Standard-IA |

::fig pl-storage-lifecycle

## Bản lịch sử trong kho

Kho phân tích cũng giữ bản lịch sử bạn không thấy. Snowflake **Time Travel** giữ dữ liệu đã đổi hoặc đã xóa trong một khoảng thời gian, để query lại, clone hay khôi phục. Mặc định là 1 ngày. Bản Enterprise cho đặt tới 90 ngày với bảng thường. Bảng được ghi đè toàn bộ mỗi đêm mà đặt 90 ngày thì kho giữ tới 90 bản cũ. Bảng tạm hay bảng staging dựng lại được thì không cần giữ lâu như vậy. Bảng Iceberg cũng vậy: mỗi lần ghi tạo một snapshot, và snapshot tích tụ cho tới khi được expire.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Năm 1–3 | Không có lifecycle rule nào | Dung lượng tăng đều mỗi tháng |
| Năm 3 | 70% là JSON thô và file tạm ở lớp Standard | Chi phí lưu trữ vượt chi phí tính toán |
| Sửa | Lifecycle: xóa `_tmp` sau 7 ngày, chuyển JSON thô sang lớp lưu trữ dài hạn | Chi phí lưu trữ giảm mạnh |
| Tháng sau | Cần đọc lại JSON thô 2 năm trước để sửa lỗi | Phải chờ khôi phục hàng giờ. Đã biết trước và chấp nhận |

## Trade-off và khi nào chọn cách khác

Lớp lưu trữ rẻ thường có phí lấy dữ liệu ra, thời gian chờ, và thời gian lưu tối thiểu. Chuyển dữ liệu còn hay đọc vào đó có thể tốn hơn giữ nguyên. Xóa dữ liệu thô làm mất khả năng xử lý lại từ đầu khi logic đổi, nên phải quyết định cùng người dùng và pháp chế. Luật dữ liệu cá nhân có thể còn yêu cầu xóa sau một thời hạn.

## Phỏng vấn hay hỏi gì

- *"Chi phí lưu trữ của data lake tăng mãi, bạn làm gì?"* Phân loại theo tần suất đọc, lifecycle rule để chuyển lớp và xóa file tạm, thống nhất thời hạn giữ dữ liệu thô.
- *"Time Travel ảnh hưởng chi phí thế nào?"* Dữ liệu đã đổi hay đã xóa được giữ trong thời gian retention. Đặt dài cho bảng ghi đè mỗi đêm là giữ nhiều bản cũ.
- *"Khi nào không nên chuyển sang lớp lưu trữ rẻ nhất?"* Khi dữ liệu còn được đọc thường xuyên hay cần lấy ngay.
""",
            """
## The problem: a data lake that only grows

The shop's data lake keeps raw web events as JSON from day one, plus cleaned Parquet copies, plus temporary files from Spark jobs. Nothing is ever deleted. After 3 years over 70% of the space is raw data nobody has read since it was converted to Parquet, plus thousands of `_tmp` folders from failed jobs, all in the most expensive storage class.

## Storage classes

Object storage has several **storage classes** that trade storage price for retrieval price and speed. Amazon S3 has S3 Standard for frequently read data, S3 Standard-IA for infrequently read data, and Glacier classes for long-term archive; the cheapest, S3 Glacier Deep Archive, takes hours to retrieve. **S3 Intelligent-Tiering** moves data between tiers automatically when access patterns are unknown. Google Cloud Storage and Azure Blob have similar classes.

The question to ask: **how often is this data read, and how long can you wait when you need it?**

## Data lifecycle

**Lifecycle rules** automate this. The S3 docs describe two kinds of action:

- **Transition**: move objects to another class after a time, such as Standard-IA after 30 days, Glacier after a year.
- **Expiration**: delete objects when they expire, such as temporary files after 7 days or raw data after its required retention period.

A sensible policy for the shop's lake:

| Data | Rule |
|---|---|
| Job `_tmp/` | Delete after 7 days |
| Raw JSON | Standard for 30 days, then a long-term archive class; delete after the period legal and business agree on |
| Cleaned Parquet | Keep in Standard; partitions older than 1 year move to Standard-IA |

::fig pl-storage-lifecycle

## History copies inside the warehouse

Warehouses keep history you don't see. Snowflake **Time Travel** keeps changed or deleted data for a period so you can query, clone or restore it. The default is 1 day; Enterprise allows up to 90 days for permanent tables. A table overwritten every night with 90 days set keeps up to 90 old versions. Temporary or rebuildable staging tables don't need that. Iceberg tables are similar: every write creates a snapshot, and snapshots accumulate until they are expired.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Years 1–3 | No lifecycle rules | Storage grows every month |
| Year 3 | 70% is raw JSON and temp files in Standard | Storage cost exceeds compute cost |
| Fix | Lifecycle: delete `_tmp` after 7 days, move raw JSON to a long-term class | Storage cost drops sharply |
| Next month | Need to reread 2-year-old raw JSON to fix a bug | Hours of waiting for retrieval; known and accepted in advance |

## Trade-offs and alternatives

Cheap classes usually carry retrieval fees, waiting time and minimum storage durations; moving still-read data there can cost more than leaving it. Deleting raw data removes the ability to reprocess from scratch when logic changes, so decide with users and legal. Personal data law may also require deletion after a period.

## What interviews ask

- *"Data lake storage keeps growing. What do you do?"* Classify by read frequency, lifecycle rules to change class and delete temp files, agree a retention period for raw data.
- *"How does Time Travel affect cost?"* Changed or deleted data is kept for the retention period; a long period on a nightly overwritten table keeps many old versions.
- *"When should you not move data to the cheapest class?"* When it is still read often or needed immediately.
""",
        ),
        "sources": [SRC_S3_CLASSES, SRC_S3_LIFECYCLE, SRC_SF_TT, SRC_ICE_MAINT],
    },
]


QUESTIONS = [
    {
        "id": "sys-pl-env-1",
        "title": vi("Ai cũng ghi vào schema production"),
        "kind": "single",
        "node": P("environments"),
        "level": J,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Tách môi trường dev và prod cho project dbt."),
        "tags": ["tool:dbt", "topic:environments"],
        "prompt": vi(
            "Cả 5 người trong team chạy `dbt run` vào cùng schema `analytics` mà dashboard đọc. Có lúc dashboard hiện số của một model đang thử dở. Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Mỗi người nên ghi vào đâu khi thử?"),
            vi("Ai nên có quyền ghi vào schema production?"),
        ],
        "options": [
            opt(
                "Quy định không ai chạy dbt trong giờ làm việc.",
                "Vẫn ghi đè production, chỉ đổi giờ. Người làm ngoài giờ vẫn gây lỗi.",
            ),
            opt(
                "Mỗi người chạy `dbt run --select` chỉ model mình sửa.",
                "Ít model bị ghi đè hơn, nhưng vẫn ghi đè production bằng bản đang thử.",
            ),
            opt(
                "Đổi tên schema production mỗi tuần.",
                "Dashboard phải đổi theo mỗi tuần, và vấn đề vẫn còn.",
            ),
            opt(
                "Mỗi người một target `dev` ghi vào schema riêng như `dbt_lan`; target `prod` chỉ job deploy dùng, và chỉ nơi chạy job đó có thông tin đăng nhập production.",
                "Thử trên schema riêng không ảnh hưởng ai. Production chỉ được ghi bởi một quy trình có kiểm soát.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu dbt chia môi trường thành development, nơi kỹ sư làm việc, và production, nơi người dùng đọc. dbt Core chọn môi trường qua target trong `profiles.yml`. "
            "Giữ thông tin đăng nhập production ngoài laptop là cách chắc nhất để không ai lỡ tay ghi đè."
        ),
        "tradeoff": vi("Mỗi schema dev cần có dữ liệu để thử, nếu build lại toàn bộ thì tốn tiền."),
        "changes_when": vi("Nếu dùng dbt Cloud, môi trường dev và deploy được cấu hình trong giao diện thay cho profile."),
        "follow_up": vi("Làm sao mỗi người thử model của mình mà không phải build lại cả 300 model trong schema dev?"),
        "spoken": vi(
            "Em tách target dev cho mỗi người, ghi vào schema riêng, còn target prod chỉ job deploy dùng. "
            "Chỉ nơi chạy job production có thông tin đăng nhập production, nên không ai lỡ tay ghi đè."
        ),
    },
    {
        "id": "sys-pl-env-2",
        "title": vi("Thử 2 model mà phải build 300"),
        "kind": "single",
        "node": P("environments"),
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Dùng defer để thử model trên dữ liệu production mà không build lại phía trên."),
        "tags": ["tool:dbt", "topic:environments", "topic:defer"],
        "prompt": vi(
            "Mỗi người có schema dev riêng. Để thử 2 model cuối pipeline, họ phải build lại 300 model trong schema của mình, mất 40 phút và tốn credit. Production đã có đủ bảng mới nhất. "
            "Bạn đề xuất gì?"
        ),
        "hints": [
            vi("Các model cha của 2 model đó có bị sửa không?"),
            vi("Có cách nào để model đang sửa đọc bảng cha từ production không?"),
        ],
        "options": [
            opt(
                "Cho mọi người dùng chung một schema dev.",
                "Quay lại vấn đề ghi đè lẫn nhau.",
            ),
            opt(
                "Build lại 300 model mỗi đêm trong mọi schema dev.",
                "Tốn gấp 5 lần chi phí build production, dù đa số model không ai sửa.",
            ),
            opt(
                "Dùng defer với manifest của production: chỉ build 2 model đang sửa, các model cha không đổi được đọc thẳng từ bảng production.",
                "Theo tài liệu dbt, defer chạy một phần model mà không phải build model phía trên, trỏ tới model production. Sửa 2 thì build 2.",
            ),
            opt(
                "Viết SQL tạm trỏ thẳng tới bảng production thay cho `ref()`.",
                "Phải sửa code để thử rồi sửa lại trước khi gộp, dễ quên và đưa đường dẫn production vào code.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Defer cần một manifest từ lần chạy trước, thường là production. Model nào không được build trong lần chạy này sẽ được tham chiếu tới bảng ở môi trường được defer tới. "
            "Như vậy người làm dev chỉ trả tiền cho đúng phần họ sửa."
        ),
        "tradeoff": vi("Model dev đọc dữ liệu production, nên người làm dev thấy dữ liệu thật, kể cả dữ liệu cá nhân."),
        "changes_when": vi("Nếu dữ liệu production nhạy cảm, môi trường dev cần dữ liệu đã che thay cho defer thẳng tới production."),
        "follow_up": vi("Nếu bạn sửa cả một model cha ở giữa, defer xử lý các model giữa nó và model cuối thế nào?"),
        "spoken": vi(
            "Em dùng defer với manifest production. Chỉ 2 model đang sửa được build, còn các model cha không đổi được đọc thẳng từ production. "
            "Không phải build 300 model cho mỗi người."
        ),
    },
    {
        "id": "sys-pl-env-3",
        "title": vi("Staging giống production mà không tốn gấp đôi"),
        "kind": "single",
        "node": P("environments"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Dựng môi trường staging gần giống production với chi phí thấp và an toàn dữ liệu."),
        "tags": ["tool:dbt", "tool:snowflake", "topic:environments"],
        "prompt": vi(
            "Trước mỗi lần phát hành lớn, team muốn chạy cả pipeline trên một bản gần giống production. Database production 4 TB trên Snowflake. Copy toàn bộ mỗi đêm tốn chỗ và thời gian. Một số bảng có số điện thoại và địa chỉ khách, và hai thực tập sinh sẽ dùng staging. "
            "Bạn dựng staging thế nào?"
        ),
        "hints": [
            vi("Có cách nào tạo bản sao mà gần như không tốn thêm chỗ lúc tạo?"),
            vi("Ai dùng staging, và họ có cần thấy số điện thoại thật không?"),
            vi("Staging làm mới bao lâu một lần?"),
        ],
        "options": [
            opt(
                "Mỗi đêm zero-copy clone production thành staging (ví dụ bằng `dbt clone`), rồi che các cột cá nhân bằng masking policy theo role; thực tập sinh chỉ có role thấy dữ liệu đã che.",
                "Clone gần như không tốn thêm chỗ lúc tạo nên làm mới mỗi đêm được. Masking theo role giữ dữ liệu cá nhân khỏi người không cần thấy.",
            ),
            opt(
                "Copy toàn bộ 4 TB bằng `CREATE TABLE AS SELECT` mỗi đêm.",
                "Gấp đôi dung lượng lưu trữ và tốn credit tính toán cho việc copy mỗi đêm.",
            ),
            opt(
                "Cho staging dùng chung database production, chỉ khác tên schema đầu ra.",
                "Staging đọc trực tiếp production nhưng ghi đâu là chuyện khác. Thực tập sinh vẫn thấy dữ liệu cá nhân thật.",
            ),
            opt(
                "Không có staging, phát hành thẳng sau CI.",
                "CI chỉ build phần đổi trong schema tạm. Thay đổi lớn cần chạy cả pipeline trước khi phát hành.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu dbt: `dbt clone` dùng zero-copy clone nếu nền tảng hỗ trợ, như Snowflake, nên có bản sao production mà gần như không tốn thêm chỗ lúc tạo. "
            "Staging dùng dữ liệu thật thì phải che dữ liệu cá nhân cho những người không cần thấy."
        ),
        "tradeoff": vi("Clone tốn thêm chỗ khi dữ liệu trong staging bị sửa nhiều. Masking cần được khai báo và kiểm tra cho mọi cột nhạy cảm."),
        "changes_when": vi("Nếu nền tảng không hỗ trợ zero-copy clone, dbt tạo view trỏ về bảng gốc, hoặc dùng một tập dữ liệu mẫu nhỏ hơn."),
        "follow_up": vi("Làm sao bạn biết chắc mọi cột cá nhân trong staging đều đã được che?"),
        "spoken": vi(
            "Em zero-copy clone production thành staging mỗi đêm, gần như không tốn thêm chỗ lúc tạo. "
            "Cột cá nhân được che bằng masking policy theo role, thực tập sinh chỉ thấy bản đã che."
        ),
    },
    {
        "id": "sys-pl-ci-1",
        "title": vi("Lỗi trùng dòng lọt lên production"),
        "kind": "single",
        "node": P("ci-cd-data"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Hiểu CI cho project dbt chặn lỗi trước khi gộp."),
        "tags": ["tool:dbt", "topic:ci"],
        "prompt": vi(
            "Một thay đổi trong `fct_orders` làm mỗi đơn trả hai lần thành hai dòng. Project đã có test `unique` trên `order_id`, nhưng test chỉ chạy trong job production lúc 2 giờ sáng, sau khi đã gộp. Bạn làm gì để lỗi kiểu này bị chặn sớm hơn?"
        ),
        "hints": [
            vi("Test nên chạy trước hay sau khi gộp?"),
            vi("Chạy test ở đâu để không đụng vào production?"),
        ],
        "options": [
            opt(
                "Chạy job production sớm hơn, lúc 22 giờ, để phát hiện lỗi trước khi người dùng thức dậy.",
                "Lỗi vẫn lên production trước, chỉ được phát hiện sớm hơn vài giờ.",
            ),
            opt(
                "Thêm CI: mỗi pull request tự build và test các model bị đổi trong một schema tạm, và chỉ cho gộp khi CI qua.",
                "Test `unique` chạy trên đúng thay đổi trước khi gộp, trong schema tạm không ảnh hưởng production.",
            ),
            opt(
                "Bắt mọi người chạy `dbt test` trên máy trước khi mở pull request.",
                "Dựa vào trí nhớ của từng người. Không có gì bảo đảm test đã chạy.",
            ),
            opt(
                "Xóa test `unique` vì nó không bắt được lỗi kịp.",
                "Test đúng, chỉ chạy sai thời điểm.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu dbt: job CI build và test các model bị ảnh hưởng trong một schema tạm riêng cho pull request, gửi kết quả về pull request, và có thể đặt luật chỉ cho gộp khi CI qua. "
            "Test có sẵn, chỉ cần chạy trước khi gộp."
        ),
        "tradeoff": vi("Mỗi pull request tốn thêm thời gian và credit để build. Chỉ build phần bị đổi giúp giảm chi phí đó."),
        "changes_when": vi("Nếu project rất nhỏ, build cả project trong CI cũng chấp nhận được."),
        "follow_up": vi("Project có 300 model. Làm sao CI không phải build cả 300 cho mỗi pull request?"),
        "spoken": vi(
            "Em thêm CI: mỗi pull request tự build và test các model bị đổi trong một schema tạm. "
            "Chỉ cho gộp khi CI qua, nên test unique bắt lỗi trước khi lên production."
        ),
    },
    {
        "id": "sys-pl-ci-2",
        "title": vi("CI build 300 model mỗi lần"),
        "kind": "single",
        "node": P("ci-cd-data"),
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Dùng state:modified và defer để CI chỉ build phần cần."),
        "tags": ["tool:dbt", "topic:ci", "tool:github-actions"],
        "prompt": vi(
            "Workflow GitHub Actions chạy `dbt build` toàn bộ 300 model cho mỗi pull request, mất 45 phút. Phần lớn pull request chỉ sửa 1–3 model. Job production lưu manifest của mỗi lần chạy. "
            "Bạn đổi lệnh CI thế nào?"
        ),
        "hints": [
            vi("Làm sao dbt biết model nào bị đổi?"),
            vi("Model phía sau model bị đổi có cần test không?"),
            vi("Model cha không đổi lấy dữ liệu từ đâu?"),
        ],
        "options": [
            opt(
                "Chỉ chạy `dbt compile` trong CI để kiểm tra cú pháp.",
                "Không chạy SQL, không chạy test, nên không bắt được lỗi trùng dòng hay lỗi dữ liệu.",
            ),
            opt(
                "Chạy `dbt build --select` theo danh sách model người mở pull request tự ghi.",
                "Dễ quên model phía sau, và phụ thuộc vào trí nhớ.",
            ),
            opt(
                "Chạy CI mỗi đêm một lần cho mọi pull request.",
                "Người mở pull request chờ tới sáng mới biết kết quả, và vẫn build cả 300 model.",
            ),
            opt(
                "Tải manifest production, chạy `dbt build --select state:modified+ --defer --state <thư mục manifest>` vào schema tạm của pull request.",
                "Chỉ build model bị đổi và các model phía sau. Model cha không đổi được đọc từ production nhờ defer.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu dbt: `state:modified` chọn node mới và node bị đổi so với manifest được truyền vào. Dấu `+` lấy thêm model phía sau. "
            "Defer cho model cha không được build tham chiếu tới bảng production. Đây là cách làm thường gọi là Slim CI."
        ),
        "tradeoff": vi("`state:modified` có thể bỏ sót thay đổi gián tiếp như đổi macro hay biến môi trường, nên vẫn nên build cả project định kỳ."),
        "changes_when": vi("Nếu chưa có manifest production, lần đầu phải build cả project để có manifest so sánh."),
        "follow_up": vi("Một pull request chỉ sửa một macro dùng ở 50 model. `state:modified` có chọn đủ không?"),
        "spoken": vi(
            "Em tải manifest production và chạy dbt build select state:modified cộng, kèm defer, vào schema tạm của pull request. "
            "Chỉ model bị đổi và phía sau được build, model cha đọc từ production."
        ),
    },
    {
        "id": "sys-pl-ci-3",
        "title": vi("Deploy production bằng mật khẩu trong secret"),
        "kind": "single",
        "node": P("ci-cd-data"),
        "level": S,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Thiết kế bước deploy production có người duyệt và không dùng credential dài hạn."),
        "tags": ["tool:github-actions", "topic:cd", "topic:secrets"],
        "prompt": vi(
            "Sau khi gộp, workflow tự chạy `dbt build` lên production bằng mật khẩu của một service account lưu trong repository secret. Mật khẩu này chưa đổi trong 2 năm. Bất kỳ ai có quyền ghi vào repo đều có thể sửa workflow để chạy lệnh tùy ý với mật khẩu đó. "
            "Ban lãnh đạo yêu cầu deploy production phải có người duyệt và giảm rủi ro lộ credential. Bạn làm gì?"
        ),
        "hints": [
            vi("GitHub có cách nào bắt một job chờ người duyệt không?"),
            vi("Có cách nào không phải lưu mật khẩu dài hạn trong GitHub không?"),
            vi("Ai không nên được tự duyệt lần chạy của mình?"),
        ],
        "options": [
            opt(
                "Đổi mật khẩu mỗi tháng, giữ nguyên workflow.",
                "Giảm thời gian một mật khẩu bị lộ có thể dùng, nhưng vẫn không có người duyệt, và ai có quyền ghi vẫn dùng được nó.",
            ),
            opt(
                "Bỏ deploy tự động, để một người chạy dbt từ laptop lên production.",
                "Đưa credential production về laptop, không còn dấu vết deploy, và phụ thuộc một người.",
            ),
            opt(
                "Gắn job deploy với environment `production` có required reviewers và chặn tự duyệt; dùng OIDC để workflow xin token ngắn hạn từ cloud thay cho mật khẩu lưu trong secret.",
                "Job chờ một người được chỉ định duyệt, người kích hoạt không tự duyệt được. OIDC bỏ hẳn credential dài hạn khỏi GitHub.",
            ),
            opt(
                "Chuyển mật khẩu từ repository secret sang biến môi trường trong file workflow.",
                "Mật khẩu nằm thẳng trong repo, ai đọc được repo là thấy. Tệ hơn trước.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu GitHub: environment có luật bảo vệ với tối đa 6 người hoặc nhóm duyệt, và có thể chặn người tự duyệt lần chạy của mình. "
            "OIDC cho workflow xin token ngắn hạn từ nhà cung cấp cloud, nên không phải lưu credential dài hạn thành secret."
        ),
        "tradeoff": vi("Deploy chờ người duyệt nên chậm hơn. Cấu hình OIDC cần quyền quản trị ở phía cloud hoặc kho."),
        "changes_when": vi("Nếu kho không hỗ trợ đăng nhập qua OIDC, dùng environment secret chỉ dành cho environment `production`, kết hợp đổi định kỳ."),
        "follow_up": vi("Làm sao giới hạn token OIDC chỉ được cấp cho workflow chạy từ nhánh `main`?"),
        "spoken": vi(
            "Em gắn job deploy với environment production có required reviewers và chặn tự duyệt. "
            "Em dùng OIDC để workflow xin token ngắn hạn từ cloud, bỏ mật khẩu dài hạn trong secret."
        ),
    },
    {
        "id": "sys-pl-iac-1",
        "title": vi("Warehouse không ai nhận"),
        "kind": "single",
        "node": P("infrastructure-as-code"),
        "level": J,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Hiểu infrastructure as code giải quyết vấn đề gì."),
        "tags": ["tool:terraform", "topic:iac"],
        "prompt": vi(
            "Tài khoản kho có 11 warehouse và hàng trăm quyền, tất cả được tạo bằng tay qua giao diện web. Không ai biết warehouse nào còn dùng, ai cấp quyền nào. Dựng lại một môi trường giống hệt mất hai ngày. Cách nào giải quyết gốc vấn đề?"
        ),
        "hints": [
            vi("Làm sao biết chính xác cái gì đang tồn tại và vì sao?"),
            vi("Thay đổi hạ tầng có được review như code không?"),
        ],
        "options": [
            opt(
                "Viết một trang wiki liệt kê mọi warehouse và quyền.",
                "Wiki lệch khỏi thực tế ngay khi có người sửa tay.",
            ),
            opt(
                "Chỉ cho một người quản trị được tạo warehouse.",
                "Ít người sửa hơn, nhưng vẫn không có ghi chép, review hay cách dựng lại.",
            ),
            opt(
                "Khai báo warehouse, role và quyền bằng Terraform trong Git; thay đổi qua pull request, xem trước bằng `terraform plan`.",
                "Cấu hình là nguồn sự thật, có version và review. Dựng lại môi trường bằng cùng cấu hình.",
            ),
            opt(
                "Xóa hết rồi tạo lại bằng tay cho gọn.",
                "Gọn được một lúc, rồi lại trôi về tình trạng cũ, và có thể làm hỏng job đang chạy.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu Terraform: định nghĩa tài nguyên trong file đọc được, có version, dùng lại và chia sẻ được, quản lý bằng một quy trình nhất quán. "
            "`terraform plan` cho xem trước thay đổi, để người review đọc trước khi áp dụng."
        ),
        "tradeoff": vi("Đưa hạ tầng đã có vào Terraform tốn công, và mọi người phải ngừng sửa tay."),
        "changes_when": vi("Nếu chỉ có vài tài nguyên ít khi đổi, ghi chép cẩn thận có thể đủ trong giai đoạn đầu."),
        "follow_up": vi("Terraform lưu thông tin gì để biết warehouse nào là của nó, và lưu ở đâu?"),
        "spoken": vi(
            "Em khai báo warehouse, role và quyền bằng Terraform trong Git. "
            "Mọi thay đổi qua pull request, xem trước bằng terraform plan, và dựng lại môi trường bằng cùng cấu hình."
        ),
    },
    {
        "id": "sys-pl-iac-2",
        "title": vi("Hai người cùng chạy apply"),
        "kind": "single",
        "node": P("infrastructure-as-code"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Quản lý Terraform state cho team: remote, có khóa, được bảo vệ."),
        "tags": ["tool:terraform", "topic:iac", "topic:state"],
        "prompt": vi(
            "Team để file `terraform.tfstate` trong repo Git. Hôm qua hai người chạy `terraform apply` gần như cùng lúc từ hai máy, state bị lệch, và lần plan sau Terraform đề xuất tạo lại một warehouse đang chạy. File state còn chứa mật khẩu của một service account. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("State nên nằm ở đâu để cả team dùng chung bản mới nhất?"),
            vi("Cái gì ngăn hai người ghi state cùng lúc?"),
            vi("State chứa secret thì nên bảo vệ thế nào?"),
        ],
        "options": [
            opt(
                "Chuyển state sang remote backend hỗ trợ locking, có mã hóa và phân quyền chặt; xóa state khỏi Git và đổi mật khẩu đã nằm trong đó.",
                "Mọi người dùng chung một state mới nhất, locking chặn hai lần apply cùng lúc. State chứa secret nên phải được bảo vệ như secret.",
            ),
            opt(
                "Quy định trong nhóm chat: báo trước khi chạy apply.",
                "Dựa vào con người. Một lần quên là state lại lệch.",
            ),
            opt(
                "Chạy apply với `-lock=false` để không bị kẹt khóa.",
                "Tắt chính cơ chế ngăn hai người ghi cùng lúc. Tài liệu Terraform khuyên không nên.",
            ),
            opt(
                "Mỗi người giữ một bản state riêng trên máy.",
                "Mỗi bản một khác, Terraform sẽ đề xuất tạo trùng hoặc xóa nhầm tài nguyên.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu Terraform: làm việc theo team với state local rất phức tạp; remote state cho cả team dùng chung. Backend hỗ trợ locking sẽ tự khóa state cho mọi thao tác có thể ghi. "
            "Secret ghi trong cấu hình bị lưu vào state, nên state phải ở nơi có mã hóa và phân quyền."
        ),
        "tradeoff": vi("Cần dựng và bảo vệ backend. Khi một lần chạy hỏng giữa chừng, có thể phải gỡ khóa bằng tay."),
        "changes_when": vi("Nếu chỉ một người dùng Terraform cho một project nhỏ, state local có thể tạm đủ, nhưng không được commit vào Git."),
        "follow_up": vi("Làm sao không phải ghi mật khẩu service account vào cấu hình Terraform ngay từ đầu?"),
        "spoken": vi(
            "Em chuyển state sang remote backend có locking, mã hóa và phân quyền, xóa state khỏi Git. "
            "Locking chặn hai lần apply cùng lúc. Mật khẩu đã nằm trong state cũ nên em đổi luôn."
        ),
    },
    {
        "id": "sys-pl-iac-3",
        "title": vi("Plan đề xuất xóa thay đổi tay"),
        "kind": "single",
        "node": P("infrastructure-as-code"),
        "level": S,
        "skill": "operations",
        "minutes": 7,
        "objective": vi("Xử lý khi hạ tầng thật lệch khỏi cấu hình Terraform."),
        "tags": ["tool:terraform", "topic:iac", "topic:drift"],
        "prompt": vi(
            "Đêm qua job nặng chạy chậm, người trực tăng `TRANSFORM_WH` từ SMALL lên LARGE qua giao diện web. Sáng nay một pull request Terraform không liên quan được mở, và `terraform plan` đề xuất đổi warehouse về SMALL. Nếu apply, job đêm nay sẽ lại chậm. "
            "Bạn xử lý thế nào, cả lần này lẫn về sau?"
        ),
        "hints": [
            vi("Cấu hình hay thực tế đang đúng ý team?"),
            vi("Thay đổi khẩn cấp nên được ghi lại ở đâu?"),
            vi("Làm sao phát hiện lệch sớm thay vì tình cờ qua một pull request khác?"),
        ],
        "options": [
            opt(
                "Apply theo plan vì Terraform luôn đúng.",
                "Đưa warehouse về SMALL mà không ai quyết định điều đó. Job đêm nay chậm lại.",
            ),
            opt(
                "Mở pull request đổi cấu hình thành LARGE (hoặc cỡ team quyết định) để khớp với thực tế, gộp trước; về sau, thay đổi khẩn cấp qua giao diện phải được đưa vào code trong ngày, và chạy `terraform plan` định kỳ để báo lệch.",
                "Cấu hình lại là nguồn sự thật, ghi nhận đúng quyết định. Plan định kỳ phát hiện lệch sớm, thay vì chờ một pull request khác vô tình lộ ra.",
            ),
            opt(
                "Xóa warehouse khỏi Terraform để nó không bị quản lý nữa.",
                "Warehouse quan trọng nhất trôi ra ngoài quản lý. Lần sau không ai biết cấu hình của nó.",
            ),
            opt(
                "Cấm mọi thay đổi qua giao diện, kể cả khẩn cấp.",
                "Lúc 2 giờ sáng job chậm mà phải chờ review pull request. Cần có đường khẩn cấp, chỉ cần đưa về code ngay sau đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Terraform refresh state với hạ tầng thật rồi so với cấu hình, nên thay đổi tay sẽ hiện thành đề xuất đưa về như cấu hình. "
            "Khi thay đổi tay là đúng, sửa cấu hình cho khớp. Chạy plan định kỳ giúp phát hiện lệch như một cảnh báo."
        ),
        "tradeoff": vi("Đường khẩn cấp là một lỗ hổng có chủ đích. Cần quy trình rõ để nó không thành thói quen."),
        "changes_when": vi("Nếu kích thước warehouse được tự động điều chỉnh bởi một công cụ khác, có thể cho Terraform bỏ qua thuộc tính đó."),
        "follow_up": vi("Bạn tự động báo lệch giữa Terraform và thực tế thế nào, gửi cho ai?"),
        "spoken": vi(
            "Thay đổi tay đêm qua là đúng, nên em mở pull request đổi cấu hình cho khớp rồi mới gộp pull request kia. "
            "Về sau, thay đổi khẩn cấp phải đưa vào code trong ngày, và em chạy terraform plan định kỳ để báo lệch."
        ),
    },
    {
        "id": "sys-pl-wc-1",
        "title": vi("Warehouse thử nghiệm chạy 3 tuần"),
        "kind": "single",
        "node": P("compute-cost"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Dùng auto-suspend và resource monitor để không trả tiền cho warehouse rảnh."),
        "tags": ["tool:snowflake", "topic:cost"],
        "prompt": vi(
            "Một warehouse Snowflake tạo để thử nghiệm không có auto-suspend và đã chạy liên tục 3 tuần dù chỉ được dùng vài giờ. Bạn đặt gì để chuyện này không lặp lại?"
        ),
        "hints": [
            vi("Snowflake tính tiền khi warehouse làm gì?"),
            vi("Có cài đặt nào tự tắt warehouse khi rảnh không?"),
        ],
        "options": [
            opt(
                "Bật auto-suspend (ví dụ 60 giây) và auto-resume cho mọi warehouse, và đặt resource monitor để suspend khi chạm hạn mức credit.",
                "Warehouse rảnh tự tắt nên không đốt credit. Resource monitor là lớp bảo vệ thứ hai khi có gì đó vẫn chạy quá mức.",
            ),
            opt(
                "Giảm warehouse thử nghiệm xuống X-Small.",
                "Rẻ hơn mỗi giờ, nhưng vẫn chạy 24/7 nếu không tự tắt.",
            ),
            opt(
                "Nhắc mọi người tắt warehouse sau khi dùng.",
                "Dựa vào trí nhớ, và chính việc quên là nguyên nhân lần này.",
            ),
            opt(
                "Xóa warehouse thử nghiệm sau mỗi lần dùng.",
                "Tốn công tạo lại, và không áp dụng được cho warehouse dùng thường xuyên.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu Snowflake: warehouse tốn credit khi chạy; auto-suspend bảo đảm không để warehouse chạy khi không có query, auto-resume bật lại khi cần. "
            "Resource monitor theo dõi credit và có thể suspend warehouse khi chạm hạn mức."
        ),
        "tradeoff": vi("Mỗi lần bật lại tính tối thiểu 60 giây, và cache của warehouse bị mất khi tắt, nên query đầu tiên sau khi bật có thể chậm hơn."),
        "changes_when": vi("Warehouse phục vụ dashboard nhiều người mở liên tục có thể đặt auto-suspend dài hơn để giữ cache."),
        "follow_up": vi("Làm sao bảo đảm mọi warehouse tạo sau này đều có auto-suspend?"),
        "spoken": vi(
            "Em bật auto-suspend 60 giây và auto-resume cho mọi warehouse, để rảnh là tự tắt. "
            "Em đặt thêm resource monitor suspend warehouse khi chạm hạn mức credit."
        ),
    },
    {
        "id": "sys-pl-wc-2",
        "title": vi("LIMIT 100 mà quét vài TB"),
        "kind": "single",
        "node": P("compute-cost"),
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Hiểu cách BigQuery on-demand tính tiền và đặt giới hạn."),
        "tags": ["tool:bigquery", "topic:cost"],
        "prompt": vi(
            "Analyst chạy `SELECT * FROM events LIMIT 100` trên bảng sự kiện 2 năm, không có clustering, ở BigQuery on-demand, để xem thử vài dòng. Hóa đơn cho thấy query này xử lý vài TB. Họ không hiểu vì sao chỉ lấy 100 dòng mà tốn vậy. "
            "Bạn giải thích và đặt gì để hạn chế?"
        ),
        "hints": [
            vi("BigQuery on-demand tính tiền theo gì?"),
            vi("`LIMIT` có làm giảm lượng dữ liệu được quét trên bảng không có clustering không?"),
        ],
        "options": [
            opt(
                "BigQuery tính theo số dòng trả về; đây là lỗi tính tiền, cần báo Google.",
                "On-demand tính theo byte được xử lý, không theo số dòng trả về.",
            ),
            opt(
                "On-demand tính theo byte xử lý; `LIMIT` không giảm chi phí trên bảng không có clustering và `SELECT *` quét mọi cột. Hướng dẫn chọn cột và lọc theo partition, và đặt maximum bytes billed để query vượt giới hạn thất bại mà không tốn tiền.",
                "Đúng cơ chế tính tiền, và maximum bytes billed chặn query vượt ngưỡng trước khi chạy.",
            ),
            opt(
                "Chuyển cả công ty sang capacity pricing để không lo nữa.",
                "Có thể hợp về sau, nhưng không giải thích được vấn đề, và query lãng phí vẫn chiếm slot của người khác.",
            ),
            opt(
                "Cấm analyst dùng BigQuery.",
                "Chặn người dùng thay vì cho họ công cụ dùng đúng.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu BigQuery: on-demand tính theo byte mỗi query xử lý. Với bảng không có clustering, LIMIT không giảm chi phí. "
            "Maximum bytes billed ước lượng byte trước khi chạy, và query vượt giới hạn sẽ thất bại mà không bị tính tiền."
        ),
        "tradeoff": vi("Giới hạn byte chặt quá sẽ chặn cả query hợp lệ, nên đặt theo nhóm người dùng và có cách xin nâng."),
        "changes_when": vi("Nếu chỉ cần xem vài dòng, dùng chức năng xem trước bảng thay vì chạy query."),
        "follow_up": vi("Làm sao giới hạn tổng lượng dữ liệu một người có thể quét mỗi ngày?"),
        "spoken": vi(
            "BigQuery on-demand tính theo byte xử lý. LIMIT không giảm chi phí trên bảng không có clustering, và SELECT sao quét mọi cột. "
            "Em hướng dẫn chọn cột, lọc partition, và đặt maximum bytes billed để query vượt ngưỡng thất bại mà không tốn tiền."
        ),
    },
    {
        "id": "sys-pl-wc-3",
        "title": vi("Một warehouse cho mọi việc"),
        "kind": "single",
        "node": P("compute-cost"),
        "level": S,
        "skill": "cost",
        "minutes": 7,
        "objective": vi("Tách warehouse theo nhóm việc để đo, cỡ đúng và giới hạn chi phí."),
        "tags": ["tool:snowflake", "topic:cost", "topic:finops"],
        "prompt": vi(
            "Cả công ty dùng một warehouse X-Large cho mọi việc: job dbt ban đêm, dashboard cả ngày, và analyst chạy query tùy ý. Warehouse gần như không bao giờ tắt. Tài chính hỏi mỗi nhóm tiêu bao nhiêu, nhưng không ai trả lời được. Dashboard đôi khi chậm khi analyst chạy query nặng. "
            "Bạn đề xuất gì?"
        ),
        "hints": [
            vi("Mỗi nhóm việc có cần cùng một cỡ warehouse không?"),
            vi("Làm sao biết nhóm nào tiêu bao nhiêu?"),
            vi("Ai nên thấy và chịu trách nhiệm về phần chi phí của mình?"),
        ],
        "options": [
            opt(
                "Tăng lên 2X-Large để dashboard không còn chậm.",
                "Đắt gấp đôi mỗi giờ, warehouse vẫn chạy cả ngày, và vẫn không biết ai tiêu bao nhiêu.",
            ),
            opt(
                "Giảm xuống Small cho rẻ.",
                "Job dbt ban đêm có thể không kịp xong, và dashboard còn chậm hơn.",
            ),
            opt(
                "Tách ba warehouse: ELT, BI, ad-hoc. Mỗi cái cỡ theo khối lượng thật, có auto-suspend và resource monitor riêng; báo cáo chi phí theo warehouse gửi cho từng nhóm.",
                "Mỗi nhóm việc không giành tài nguyên của nhau, cỡ đúng, tắt khi rảnh. Chi phí đo được theo nhóm, nên kỹ thuật và tài chính cùng nhìn một con số.",
            ),
            opt(
                "Giữ một warehouse, yêu cầu analyst chỉ chạy query sau 18 giờ.",
                "Chặn người dùng thay vì sửa thiết kế, và vẫn không đo được chi phí theo nhóm.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu Snowflake: warehouse lớn hơn không nhất thiết nhanh hơn cho query nhỏ, nên chọn cỡ theo khối lượng. Tách warehouse theo nhóm việc cho phép cỡ, auto-suspend và resource monitor riêng. "
            "FinOps Foundation mô tả chi phí là trách nhiệm chung giữa kỹ thuật, tài chính và kinh doanh, nên mỗi nhóm cần thấy phần của mình."
        ),
        "tradeoff": vi("Nhiều warehouse thì nhiều thứ phải cấu hình và theo dõi, và mỗi cái có chi phí khởi động riêng."),
        "changes_when": vi("Nếu dùng kho tính tiền theo byte quét như BigQuery on-demand, tách theo project hay gắn label cho job thay cho tách warehouse."),
        "follow_up": vi("Warehouse BI có nhiều người mở dashboard cùng lúc. Bạn xử lý lúc cao điểm thế nào mà không để nó lớn cả ngày?"),
        "spoken": vi(
            "Em tách ba warehouse cho ELT, BI và ad-hoc, mỗi cái cỡ theo khối lượng thật, có auto-suspend và resource monitor riêng. "
            "Analyst không làm chậm dashboard nữa, và chi phí đo được theo nhóm để gửi cho từng nhóm."
        ),
    },
    {
        "id": "sys-pl-sc-1",
        "title": vi("Thư mục _tmp chiếm hàng TB"),
        "kind": "single",
        "node": P("storage-cost"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Dùng lifecycle rule để tự xóa dữ liệu tạm."),
        "tags": ["tool:s3", "topic:cost", "topic:lifecycle"],
        "prompt": vi(
            "Data lake có hàng nghìn thư mục `_tmp/` do các job Spark hỏng để lại suốt 3 năm, chiếm vài TB ở lớp S3 Standard. Không ai đọc lại chúng. Cách nào hợp nhất để xử lý và không để chúng tích tụ lại?"
        ),
        "hints": [
            vi("Có cách nào để S3 tự xóa object sau một thời gian không?"),
            vi("Xóa tay một lần có ngăn được lần sau không?"),
        ],
        "options": [
            opt(
                "Chuyển các thư mục `_tmp/` sang Glacier Deep Archive.",
                "Rẻ hơn, nhưng vẫn trả tiền lưu dữ liệu không ai cần, và chúng vẫn tích tụ.",
            ),
            opt(
                "Xóa tay một lần cho sạch.",
                "Sạch hôm nay. Job hỏng tuần sau lại để lại file tạm mới.",
            ),
            opt(
                "Đặt lifecycle rule với expiration cho tiền tố `_tmp/`: tự xóa object sau 7 ngày.",
                "S3 tự xóa file tạm sau 7 ngày, kể cả của các job hỏng trong tương lai.",
            ),
            opt(
                "Tăng ngân sách lưu trữ.",
                "Trả tiền cho thứ không ai dùng.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu S3: lifecycle rule có hành động expiration, định nghĩa khi nào object hết hạn, và S3 tự xóa object hết hạn. "
            "Gắn rule với tiền tố `_tmp/` xử lý cả file đang có lẫn file sinh ra sau này."
        ),
        "tradeoff": vi("Job chạy lâu hơn 7 ngày mà còn cần file tạm sẽ bị mất dữ liệu. Chọn thời hạn dài hơn job lâu nhất."),
        "changes_when": vi("Nếu file tạm cần giữ lại để điều tra lỗi, chuyển chúng sang một tiền tố khác trước khi rule xóa."),
        "follow_up": vi("Ngoài file tạm, dữ liệu JSON thô 3 năm nên xử lý thế nào?"),
        "spoken": vi(
            "Em đặt lifecycle rule với expiration cho tiền tố _tmp, tự xóa sau 7 ngày. "
            "Xóa tay chỉ sạch một lần, còn rule xử lý cả file tạm của các job hỏng sau này."
        ),
    },
    {
        "id": "sys-pl-sc-2",
        "title": vi("JSON thô không ai đọc nhưng không được xóa"),
        "kind": "single",
        "node": P("storage-cost"),
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("Chọn lớp lưu trữ và vòng đời theo tần suất đọc và thời gian chờ chấp nhận được."),
        "tags": ["tool:s3", "topic:cost", "topic:lifecycle"],
        "prompt": vi(
            "Dữ liệu sự kiện JSON thô được chuyển sang Parquet trong vòng 1 ngày. Sau 30 ngày, gần như không ai đọc JSON thô nữa, trừ vài lần mỗi năm khi cần xử lý lại từ đầu, và lúc đó chờ vài giờ cũng được. Pháp chế yêu cầu giữ 5 năm. Hiện tất cả nằm ở S3 Standard. "
            "Bạn đặt chính sách gì?"
        ),
        "hints": [
            vi("Dữ liệu được đọc bao lâu một lần sau 30 ngày?"),
            vi("Khi cần thì chờ được bao lâu?"),
            vi("Sau 5 năm thì sao?"),
        ],
        "options": [
            opt(
                "Giữ ở S3 Standard cho an toàn.",
                "Trả giá đắt nhất cho dữ liệu gần như không ai đọc suốt 5 năm.",
            ),
            opt(
                "Xóa JSON thô sau khi đã có Parquet.",
                "Trái yêu cầu giữ 5 năm, và mất khả năng xử lý lại từ dữ liệu gốc.",
            ),
            opt(
                "Chuyển ngay ngày đầu sang Glacier Deep Archive.",
                "Trong 30 ngày đầu vẫn còn đọc lại để sửa lỗi chuyển đổi. Mỗi lần đọc phải chờ hàng giờ và tốn phí lấy ra.",
            ),
            opt(
                "Lifecycle rule: giữ Standard 30 ngày, rồi transition sang một lớp lưu trữ dài hạn rẻ như Glacier Deep Archive, và expiration sau 5 năm.",
                "30 ngày đầu còn đọc thì để lớp đọc nhanh. Sau đó gần như không đọc và chờ vài giờ được, nên lớp lưu trữ dài hạn rẻ nhất là hợp. Tự xóa khi hết thời hạn lưu.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu S3: lifecycle có transition để chuyển lớp sau một thời gian và expiration để xóa khi hết hạn. "
            "Glacier Deep Archive là lớp rẻ nhất, dành cho lưu trữ dài hạn, lấy lại mất hàng giờ, hợp với dữ liệu chỉ đọc vài lần mỗi năm và chờ được."
        ),
        "tradeoff": vi("Lớp lưu trữ dài hạn có phí lấy dữ liệu ra và thời gian lưu tối thiểu. Xử lý lại cả năm dữ liệu từ đó sẽ tốn và lâu."),
        "changes_when": vi("Nếu việc xử lý lại cần làm gấp trong vài phút, chọn lớp truy cập không thường xuyên nhưng lấy ngay, như Standard-IA hay Glacier Instant Retrieval."),
        "follow_up": vi("Khi phải xử lý lại dữ liệu của 2 năm trước, bạn lên kế hoạch thế nào với thời gian chờ khôi phục?"),
        "spoken": vi(
            "Em đặt lifecycle: giữ Standard 30 ngày vì còn đọc lại, sau đó chuyển sang lớp lưu trữ dài hạn rẻ như Glacier Deep Archive vì gần như không đọc và chờ vài giờ được. "
            "Expiration sau 5 năm theo yêu cầu pháp chế."
        ),
    },
    {
        "id": "sys-pl-sc-3",
        "title": vi("Time Travel 90 ngày cho bảng ghi đè mỗi đêm"),
        "kind": "single",
        "node": P("storage-cost"),
        "level": S,
        "skill": "cost",
        "minutes": 7,
        "objective": vi("Đặt thời gian giữ lịch sử theo giá trị của từng loại bảng."),
        "tags": ["tool:snowflake", "topic:cost", "topic:time-travel"],
        "prompt": vi(
            "Tài khoản Snowflake Enterprise đặt Time Travel 90 ngày cho cả database, để \"an toàn\". Có 120 bảng staging được dbt dựng lại toàn bộ mỗi đêm từ dữ liệu nguồn, mỗi bảng vài chục GB. Chi phí lưu trữ cao hơn nhiều so với dung lượng thật của dữ liệu hiện tại. Các bảng fact và dimension chính thì được cập nhật dần. "
            "Bạn đổi gì?"
        ),
        "hints": [
            vi("Bảng ghi đè mỗi đêm với 90 ngày Time Travel thì giữ bao nhiêu bản cũ?"),
            vi("Bảng staging dựng lại được từ nguồn thì có cần Time Travel dài không?"),
            vi("Bảng nào thật sự cần khôi phục được?"),
        ],
        "options": [
            opt(
                "Đặt Time Travel 0 cho toàn bộ database.",
                "Mất khả năng khôi phục cả các bảng fact và dimension quan trọng khi có người xóa nhầm.",
            ),
            opt(
                "Đặt retention ngắn (0 hoặc 1 ngày) cho các bảng staging dựng lại được, ví dụ dùng bảng transient; giữ retention dài hơn cho fact và dimension chính mà team thật sự cần khôi phục.",
                "Bảng dựng lại được từ nguồn không cần giữ 90 bản cũ. Bảng quan trọng vẫn khôi phục được. Chi phí đi đúng chỗ cần.",
            ),
            opt(
                "Giữ 90 ngày, chuyển sang bản Standard để giới hạn còn 1 ngày cho mọi bảng.",
                "Mất mọi tính năng khác của Enterprise, và bảng quan trọng chỉ còn 1 ngày.",
            ),
            opt(
                "Xóa các bảng staging sau khi dbt chạy xong.",
                "Có thể hợp với vài bảng, nhưng phá các model và kiểm tra đang đọc bảng staging, và không xử lý gốc là retention đặt chung cho mọi thứ.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu Snowflake: Time Travel giữ dữ liệu đã đổi hoặc đã xóa trong thời gian retention, mặc định 1 ngày, Enterprise cho tới 90 ngày với bảng thường; bảng transient chỉ 0 hoặc 1 ngày. "
            "Bảng ghi đè mỗi đêm với retention dài thì giữ rất nhiều bản cũ. Đặt retention theo giá trị khôi phục của từng loại bảng."
        ),
        "tradeoff": vi("Retention ngắn nghĩa là xóa nhầm bảng staging thì phải dựng lại từ nguồn thay vì khôi phục ngay."),
        "changes_when": vi("Nếu bảng staging chứa dữ liệu nguồn không lấy lại được, như nguồn chỉ giữ 7 ngày, nó cần retention dài hơn hoặc một bản lưu riêng."),
        "follow_up": vi("Làm sao đo được bao nhiêu dung lượng đang dùng cho dữ liệu Time Travel của từng bảng?"),
        "spoken": vi(
            "Bảng staging dựng lại mỗi đêm mà giữ 90 ngày Time Travel thì giữ rất nhiều bản cũ không cần. "
            "Em đặt retention ngắn cho staging, ví dụ bảng transient, và giữ retention dài cho fact và dimension chính cần khôi phục."
        ),
    },
    {
        "id": "sys-pl-multi-bill",
        "title": vi("Vì sao hóa đơn tăng"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Nhận ra các nguyên nhân phổ biến làm chi phí nền tảng dữ liệu tăng."),
        "tags": ["topic:cost", "topic:finops"],
        "prompt": vi(
            "Hóa đơn tháng này của nền tảng dữ liệu cao gấp đôi tháng trước, không có pipeline mới. Những quan sát nào dưới đây **có thể giải thích** phần tăng? Chọn tất cả đáp án đúng."
        ),
        "hints": [
            vi("Với mỗi quan sát, hỏi: nó làm tốn thêm tính toán hay lưu trữ không?"),
            vi("Có quan sát là cách làm giúp giảm chi phí."),
        ],
        "options": [
            opt(
                "Một warehouse tạo bằng tay không có auto-suspend.",
                "Đúng: chạy cả khi không có query.",
            ),
            opt(
                "CI build cả 300 model cho mỗi pull request.",
                "Đúng: tốn tính toán cho các model không đổi.",
            ),
            opt(
                "Job dbt production dùng defer trong CI.",
                "Không: defer giúp không phải build lại model cha.",
            ),
            opt(
                "Bảng staging ghi đè mỗi đêm với Time Travel 90 ngày.",
                "Đúng: giữ nhiều bản cũ không cần.",
            ),
            opt(
                "Lifecycle rule xóa file `_tmp/` sau 7 ngày.",
                "Không: giúp giảm chi phí lưu trữ.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Ba nguồn tốn phổ biến: tính toán chạy khi rảnh, build lại phần không đổi, và bản lịch sử giữ quá lâu. "
            "Defer và lifecycle rule là những cách giảm chi phí, không phải nguyên nhân làm tăng."
        ),
        "tradeoff": vi("Mỗi biện pháp tiết kiệm có cái giá riêng: tắt nhanh mất cache, CI rút gọn có thể bỏ sót, retention ngắn khó khôi phục."),
        "pitfalls": [
            vi("Cắt giảm mà không đo trước. Không biết tiền đi đâu thì dễ cắt nhầm thứ đang cần."),
        ],
    },
    {
        "id": "sys-pl-case-platform",
        "title": vi("Dựng nền tảng cho team data 5 người"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi(
            "Thiết kế môi trường, CI/CD, hạ tầng bằng code và kiểm soát chi phí cho một team data nhỏ đang lớn nhanh."
        ),
        "tags": ["tool:dbt", "tool:github-actions", "tool:terraform", "tool:snowflake", "topic:cost"],
        "prompt": vi(
            """
**Dựng nền tảng cho team data của cửa hàng.** Team 5 người, project dbt khoảng 300 model trên Snowflake, data lake trên S3.
Hiện mọi người chạy dbt thẳng lên production, hạ tầng được tạo bằng tay, và hóa đơn tháng trước gấp ba.
Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Đi theo thứ tự: môi trường, CI/CD, hạ tầng, chi phí."),
            vi("Đọc kỹ yêu cầu về dữ liệu cá nhân và người duyệt."),
        ],
        "requirements": [
            [vi("Team"), vi("5 người, có 2 thực tập sinh")],
            [vi("Project"), vi("dbt khoảng 300 model; đa số pull request sửa 1–3 model")],
            [vi("Dữ liệu"), vi("Bảng khách có số điện thoại, địa chỉ")],
            [vi("Phát hành"), vi("Deploy production cần một người duyệt")],
            [vi("Hạ tầng"), vi("11 warehouse, 30 role, tạo bằng tay")],
            [vi("Chi phí"), vi("Hóa đơn phải về gần mức cũ, và tài chính muốn biết chi phí theo nhóm việc")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Môi trường"),
                "points": 20,
                "prompt": vi("Bạn tách môi trường thế nào?"),
                "options": [
                    opt(
                        "Một schema chung cho mọi người, đặt tên model có tiền tố người viết.",
                        "Vẫn chung một nơi, vẫn có thể ghi đè bảng production.",
                    ),
                    opt(
                        "Mỗi người một schema dev qua target riêng, dùng defer tới production; production chỉ job deploy ghi; thực tập sinh dùng role chỉ thấy cột cá nhân đã che.",
                        "Không ai ghi đè production, thử nhanh nhờ defer, và dữ liệu cá nhân được che cho người không cần thấy.",
                    ),
                    opt(
                        "Mỗi người một bản copy đầy đủ của production.",
                        "Tốn gấp nhiều lần lưu trữ và tính toán.",
                    ),
                    opt(
                        "Cho mọi người dùng production nhưng chỉ đọc.",
                        "Không có chỗ nào để thử thay đổi.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("CI"),
                "points": 20,
                "prompt": vi("Workflow CI cho mỗi pull request làm gì?"),
                "options": [
                    opt(
                        "Build cả 300 model.",
                        "Chậm và tốn cho mỗi pull request sửa 1–3 model.",
                    ),
                    opt(
                        "Chỉ `dbt compile`.",
                        "Không chạy test nên không bắt được lỗi dữ liệu.",
                    ),
                    opt(
                        "Không có CI, người review tự đọc code.",
                        "Người đọc không thấy được lỗi trùng dòng mà test bắt được.",
                    ),
                    opt(
                        "`dbt build --select state:modified+ --defer` với manifest production, trong schema tạm; chỉ cho gộp khi CI qua.",
                        "Chỉ build phần đổi và phía sau, test chạy trước khi gộp.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Deploy production"),
                "points": 15,
                "prompt": vi("Deploy production chạy thế nào?"),
                "options": [
                    opt(
                        "Job gắn environment `production` có required reviewers, chặn tự duyệt, xin token ngắn hạn qua OIDC.",
                        "Có người duyệt, không có mật khẩu dài hạn trong GitHub.",
                    ),
                    opt(
                        "Tự động sau khi gộp, dùng mật khẩu trong repository secret.",
                        "Không có người duyệt như yêu cầu, và mật khẩu dài hạn dễ lộ.",
                    ),
                    opt(
                        "Trưởng nhóm chạy từ laptop.",
                        "Credential production trên laptop, không có dấu vết.",
                    ),
                    opt(
                        "Ai gộp thì người đó tự duyệt.",
                        "Không phải người duyệt độc lập.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Hạ tầng"),
                "points": 20,
                "prompt": vi("11 warehouse và 30 role tạo bằng tay. Bạn làm gì?"),
                "options": [
                    opt(
                        "Ghi danh sách vào wiki.",
                        "Lệch khỏi thực tế ngay khi có ai sửa tay.",
                    ),
                    opt(
                        "Xóa hết, tạo lại bằng tay cho gọn.",
                        "Gọn một lúc rồi lại trôi.",
                    ),
                    opt(
                        "Đưa warehouse, role, quyền vào Terraform; state ở remote backend có khóa và mã hóa; mọi thay đổi qua pull request với `terraform plan`; plan định kỳ để báo lệch.",
                        "Biết chính xác cái gì tồn tại, thay đổi được review, phát hiện thay đổi tay.",
                    ),
                    opt(
                        "Chỉ cho một người quản trị tạo tài nguyên.",
                        "Ít người sửa hơn nhưng vẫn không có ghi chép hay review.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Chi phí"),
                "points": 25,
                "prompt": vi("Những biện pháp nào đúng để đưa hóa đơn về và đo theo nhóm việc? Chọn tất cả."),
                "options": [
                    opt("Tách warehouse ELT, BI, ad-hoc, mỗi cái cỡ riêng và auto-suspend.", "Đo được theo nhóm, không giành tài nguyên, tắt khi rảnh."),
                    opt("Resource monitor cho từng warehouse.", "Chặn khi chạm hạn mức credit."),
                    opt("Tăng mọi warehouse lên một cỡ để chạy nhanh rồi tắt sớm.", "Query nhỏ không nhanh hơn trên warehouse lớn, chỉ tốn hơn."),
                    opt("Retention ngắn cho bảng staging dựng lại mỗi đêm.", "Không giữ nhiều bản cũ không cần."),
                    opt("Lifecycle rule xóa `_tmp/` và chuyển JSON thô cũ sang lớp lưu trữ dài hạn.", "Giảm chi phí lưu trữ data lake."),
                ],
                "correct": [0, 1, 3, 4],
            },
        ],
        "explain": vi(
            "Môi trường tách theo người, production chỉ job deploy ghi, dữ liệu cá nhân được che. CI chỉ build phần đổi, deploy có người duyệt và dùng OIDC. "
            "Hạ tầng vào Terraform với state an toàn. Chi phí được đo theo nhóm việc, warehouse tự tắt và có hạn mức, lưu trữ có vòng đời."
        ),
        "tradeoff": vi(
            "Mỗi lớp kiểm soát làm thay đổi chậm hơn một chút và có thêm thứ phải vận hành. Với team 5 người, nên làm theo thứ tự: môi trường và CI trước, rồi Terraform và chi phí."
        ),
        "pitfalls": [
            vi("Có CI nhưng không có test quan trọng như `unique`: CI vẫn xanh khi dữ liệu sai."),
            vi("Đưa Terraform vào nhưng vẫn để mọi người sửa tay: cấu hình và thực tế lệch nhau."),
        ],
    },
]
