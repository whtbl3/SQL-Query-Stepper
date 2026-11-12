# Chalkline File-Based Content System v1

Runtime Phase 4: lessons dùng PostgreSQL read-only runner sau `make runner-init`.
[Runner setup, API và security limits](../datasets/sales_orders_v1/runner/README.md).
Content Contract và stable IDs không đổi.

Pilot kiến trúc cho **SQL → Basic → SELECT & WHERE**, không phải nội dung khóa hoàn chỉnh.
Không thay đổi branding, homepage, Hybrid V8, navigation Learning / Practice / Sandbox,
Data Modeling hoặc Interviews.

## Kiến trúc đã kiểm tra

- Frontend: React 18, TypeScript strict, Vite 5; không phải Next.js. Routing ở
  `frontend/src/learn/router.ts`: `/#/course/basic`, `/#/lesson/<stable-id>/learn`.
- `Shell.tsx` giữ layout/navigation/auth. `CoursePage.tsx` vẽ outline/knowledge map;
  `UnitPage.tsx` quản lý bước học, tiến độ, Stepper và hoạt động legacy.
- Curriculum cũ: array `OUTLINE` trong `frontend/src/learn/curriculum.ts` (ba level được
  gọi là `Course` trong interface cũ). Nội dung cũ: `learn/lessons/*.json`, glob trong
  `learn/lesson.ts`; công cụ Markdown cũ: `backend/sqlstepper/lesson_md.py`, bản thảo
  `docs/lessons/`. Không di chuyển toàn bộ nội dung cũ trong phase này.
- Có sẵn `SqlEditor` (CodeMirror), `SqlCode`/`sqlSpans`, `LessonBlocks`, `Quiz`,
  `Practice`, `LearnContents`, `StepBar`, progress localStorage và auth/session.
  V1 tái sử dụng editor, highlighting, CSS, CoursePage, UnitPage, route và progress.
  Bước Quiz dùng chung component `Quiz`; bài file-based lấy câu hỏi từ `quizzes.json`
  và gửi lựa chọn tới backend để chấm bằng đáp án private.
- Backend: FastAPI, DuckDB, sqlglot; các API `/api/tables`, `/api/steps`, `/api/check`,
  `/api/session`. `/api/check` cũ nhận reference SQL từ client; **không** dùng để chấm
  private exercise v1. Không đồng nhất DuckDB với PostgreSQL.
- Build plugin chạy Python loader, validate và chỉ đưa public AST/index vào Vite virtual
  module `virtual:chalkline-content`. Browser không đọc filesystem. Dev watcher revalidate
  và reload khi thay đổi content; lỗi published hiện overlay, không âm thầm bỏ qua.
- Chương file-based được nối sau outline legacy của từng level, theo `order` manifest,
  để giữ nguyên 50 ID/thứ tự cũ. Pilot là Basic unit 51–52. Đây là chính sách migration
  v1, không ghi đè chương SELECT & WHERE cũ. Chương mới không có lesson published sẽ ẩn.

## Lệnh chạy (từ thư mục `app`)

```bash
make install
make content-validate
make content-test
make content-schemas
# Sau khi build frontend: make content-audit
make check
(cd frontend && npm run build)
# Regression browser (cần Chromium đã cài cho Playwright)
(cd frontend && npm run build -- --mode e2e)
(cd frontend && npx playwright test content-system.spec.ts learn.spec.ts practice.spec.ts workspace.spec.ts)
```

`make content-validate` gọi `uv run python -m sqlstepper.content_system`.
Vite dev/build cũng luôn chạy validation, không cần đăng ký lesson trong React.
Backend `.venv` phải được cài trước build frontend. Có thể đặt `CONTENT_PYTHON` đến Python
khác đã cài dependencies backend. `npm run build` lỗi nếu Python/validation lỗi.
`--include-drafts` là tùy chọn CLI để kiểm tra index preview; frontend production/dev
mặc định chỉ lấy published. Không có UI preview draft trong v1.

## Thêm lesson: chỉ thư mục và chapter manifest

1. Copy `sql/basic/02-select-where/02-where/` thành thư mục mới, ví dụ `03-order-filter/`.
2. Sửa metadata trong `lesson.md`: ID ổn định mới, title/description, `order: 3`,
   prerequisites, dataset/tables. ID lesson/exercise/quiz phải độc nhất toàn index.
3. Đổi các ID trong `exercises.json`, `quizzes.json` và marker tương ứng nếu có trong Markdown.
   Dùng array rỗng nếu không có hoạt động; hai file JSON vẫn bắt buộc.
4. Thêm `03-order-filter` vào `chapter.yaml → lessons`. Thứ tự hiển thị lấy từ metadata
   `order`, không lấy từ vị trí array hoặc tên thư mục.
5. Chạy `make content-validate`, test và build. Lesson published tự xuất hiện trong Learning.

Không đổi stable ID khi chỉ sửa title, nội dung hay thứ tự. Lesson thay thế legacy
giữ progress key cũ (`basic-01`, `basic-02`). Bước Learn ghi nhận khi đã đọc; Quiz
chỉ ghi hoàn thành sau khi backend chấm tất cả câu hỏi. Draft preview không ghi progress.
Exercise vẫn chưa có automatic grading.

## Thêm chapter / level

Tạo `sql/<level>/<chapter-slug>/chapter.yaml`, copy cấu trúc pilot, đặt ID mới, khai báo
lesson folders. Thêm `{path: basic/<chapter-slug>, order: N}` vào chapter references của
level trong `curriculum.yaml`. `chapter.order` phải bằng order của reference; không trùng
order giữa chương trong cùng level. Các level v1 là `basic`, `intermediate`, `advanced`,
phù hợp router/catalog hiện có. Không cần viết React. Intermediate/Advanced giữ auth gate cũ.

## Content Contract v1

Typed validators có thẩm quyền: `backend/sqlstepper/content_contract.py` (Pydantic strict,
extra fields bị từ chối). JSON Schemas tương ứng ở `content/schemas/`; sinh lại bằng
`make content-schemas` khi sửa contract. File TypeScript `src/content/contract.ts` mô tả
public projection cho renderer, không phải validator thay thế.

| File | Trường |
| --- | --- |
| `curriculum.yaml` | `schema_version: 1`, `course_id`, `title`, `levels[]` |
| Level | `id`, `title`, `order`, `chapters: [{path, order}]` |
| `chapter.yaml` | `schema_version: 1`, `id`, `title`, `description`, `order`, `lessons: [folder]`, `prerequisites: [stable-id]` (optional, mặc định `[]`) |
| `lesson.md` frontmatter | `schema_version: 1`, `id`, `title`, `description`, `order`, `estimated_minutes`, `time_breakdown`, `dataset_id`, `tables_used`, optional `columns_used`, `prerequisites`, `status` |
| `exercises.json` | `{schema_version: 1, exercises: [...]}` |
| `quizzes.json` | `{schema_version: 1, quizzes: [...]}` |

ID có dạng `^[a-z][a-z0-9_-]*$`. `order` và `estimated_minutes` là số nguyên dương;
`status` chỉ `draft` hoặc `published`. Exercise ID, quiz ID, lesson/chapter ID phải khác
nhau; option IDs chỉ cần unique trong quiz. Slug lesson được tạo từ đường dẫn
`basic/02-select-where/01-select`. Resolver hỗ trợ stable ID hoặc slug; route công khai
vẫn dùng stable ID để đổi tên folder không làm hỏng link.

Dataset registry công khai: `content/datasets.json`, chỉ schema (tables/columns/relations),
không chứa seed private hoặc đáp án. Dataset `sales_orders_v1` đã có đủ 10 bảng/78 cột trong PostgreSQL native; registry chỉ
chứa schema công khai. Runner này độc lập với database DuckDB của Stepper cũ.

### Exercise

Bắt buộc: `id`, `type`, `title`, `instructions`, `difficulty`, `dataset_id`,
`allowed_tables`, `starter_code`, `hints`, `validation: {mode}`.

- `type`: `sql_read_only` hoặc `sql_workspace`.
- `difficulty`: `easy`, `medium`, `hard`.
- `validation.mode`: `result`, `structure`, `workspace`.
- `sql_workspace` bắt buộc `workspace`; `sql_read_only` chỉ nhận `result`/`structure`.
- Public definition không có `reference_sql`, expected answers, hidden tests hoặc secret.
  Private grading file được giữ trong `private/grading/sql/`; backend chấm Quiz Bài 01–02
  từ `chapter-01.json`. Exercise vẫn chưa có automatic grading.

### Quiz

Bắt buộc: `id`, `type`, `prompt`, `options: [{id, text}]`,
`feedback: {mode: server, pending_message}`. Các type:
`multiple_choice`, `multiple_select`, `true_false`, `predict_sql_output`, `find_sql_error`.
Hai type cuối bắt buộc `sql`. True/False có đúng hai option IDs `true`, `false`.
Tối thiểu hai options, không trùng ID. Multiple select dùng checkbox, các type còn lại radio.
Không đặt `correct` hoặc feedback tiết lộ đáp án trong public options.
Backend trả `correct`/`incorrect` và lời giải thích cho Quiz có answer key private.
Nếu key thiếu hoặc sai, API báo lỗi; frontend không tự đoán đáp án.

### Markdown an toàn và nhúng hoạt động

Hỗ trợ Markdown chuẩn: heading h1–h6, inline code/emphasis/strong/strike, links,
images, horizontal rule, list/nested list, fenced/indented code, bảng, blockquote.
Callout dùng blockquote `> **Lưu ý:** ...`. SQL được highlight bằng component hiện có.

````markdown
```sql runnable
SELECT customer_id, name FROM customers;
```

<!-- dc:exercise id="sql-ex-select" -->

<!-- dc:schema tables="customers,orders" -->
````

Marker phải đứng riêng ở top level, đúng cú pháp allowlist, không thêm attributes.
Quiz là bước riêng; thứ tự câu hỏi lấy từ array `quizzes.json`. Marker `dc:quiz` cũ
có thể giữ để kiểm tra tham chiếu, nhưng không render câu hỏi trong phần lý thuyết.
Marker trong code fence là literal, không phải hoạt động. `sql runnable` là chế độ runnable
được hỗ trợ; `sql` chỉ hiển thị. Ngôn ngữ khác được hiển thị plain code, không execute.
SchemaViewer chỉ hiển thị bảng khai báo trong bài và marker, quan hệ chỉ hiện khi cả hai
đầu mối đều hiện. Full Database Explorer để phase sau.

Không dùng MDX, raw HTML, JavaScript, eval, dynamic component imports hay `innerHTML`.
Mistune tạo AST ở build time; loader từ chối node/HTML ngoài allowlist, React render text
an toàn. Link URL chỉ nhận http/https/mailto hoặc relative; image dùng http/https hoặc
public path bắt đầu `/`. Ví dụ `![Schema](/images/schema.png)` với asset trong
`frontend/public/images/`; ảnh không chứa dữ liệu private. JS/data URLs bị từ chối.

## Chính sách validation / publication

- Tất cả file (kể cả draft): lỗi format/YAML duplicate keys/JSON duplicate keys, required
  metadata, schema version, extra fields, enum/status, unique ID/order, missing manifest
  reference/file, unsupported block/URL, path traversal/symlink ra ngoài content root,
  và prerequisite cycle làm validation/build thất bại.
- Published: invalid dataset/table, marker activity ID không tồn tại trong cùng lesson,
  schema table ngoài ngữ cảnh, prerequisite thiếu hoặc trỏ đến draft là lỗi fatal.
- Draft: các lỗi reference nói trên được in warning với đường dẫn và ID; bài draft được
  loại khỏi public index. Lỗi cấu trúc vẫn fatal vì không thể diễn giải an toàn.
- Prerequisite chapter có thể trỏ tới chapter/lesson; prerequisite lesson trỏ tới lesson.
  Không unlock theo prerequisites ở v1: metadata được validate để chuẩn bị cho phase sau.
- Không migration ngầm: version khác 1 bị từ chối. Khi thêm v2, viết migration explicit,
  giữ stable IDs, chạy migration trên bản copy và validate trước khi publish. V1 chưa cần
  migration implementation cho version chưa tồn tại.

## Private grading và ranh giới backend

`private/grading/sql/pilot.json` nằm ngoài frontend, public assets và đường mount static
FastAPI (`frontend/dist`). Không import/glob từ private. Vite chặn import private,
chặn đường filesystem private trong dev và scan artifact/public assets tìm grading fields
và canary. Test kiểm tra public index, injection đáp án bị schema từ chối, bundle thật
và HTTP access. Git version control không có nghĩa là bí mật với người có quyền repo;
repo private cần ACL thích hợp. Không đưa credentials vào grading files.

Bảo đảm mới áp dụng cho Content System v1. Lesson JSON legacy **đã có** public answer/
reference fields từ thiết kế cũ; phase này giữ chức năng cũ như yêu cầu, không tuyên bố
đã chuyển private toàn bộ legacy. Migration tiếp theo cần chuyển grading legacy sang
server, thay API nhận reference SQL bằng stable activity ID.

`frontend/src/content/adapters.ts` định nghĩa `SqlRunner`, `GradingEngine`, `QueryRequest`,
columns/rows/errors/truncation, workspace ID/reset và execution status. UI có idle/running/
success/error, thông báo lỗi và feedback. postgresRunner mặc định gửi SQL và stable content IDs tới `/api/sql/execute`; server
tự xác định quyền đọc theo lesson/exercise. Mock chỉ dùng khi được inject rõ trong tests.
Grading vẫn unavailable; workspace/reset chưa hỗ trợ.

Runner Phase 4 đã thêm ACL/read-only/time/resource limits; xem tài liệu runner. Khi triển khai grading thật: server resolve activity ID sang grading private; không
nhận reference SQL từ client. Xác thực dataset/table/mode/workspace ở server; PostgreSQL
role tối thiểu, read-only transaction khi phù hợp, statement timeout, resource/result-row
limits và worker cancellation. DDL/DML cần workspace cô lập theo learner, reset được,
không dùng chung database. Không dùng regex SQL làm ranh giới bảo mật. Schema metadata và
allowed_tables phía frontend chỉ là context, không phải authorization.

## Chưa triển khai

Grading endpoint/private grading execution, hidden test
sandbox, workspace lifecycle/DDL/DML, server progress sync, full Database Explorer,
authoring CMS/draft preview UI, prerequisite unlock, migration tool v2, và chuyển toàn bộ
legacy content. Không tạo thêm nội dung Basic/Intermediate/Advanced ngoài hai bài pilot.

Danh sách file và giới hạn xác minh tại [IMPLEMENTATION.md](IMPLEMENTATION.md).


## Quy chuẩn ngôn ngữ và database

Nội dung giảng dạy, hướng dẫn, câu hỏi và giải thích viết bằng tiếng Việt. Tên bảng,
tên cột, SQL và dữ liệu minh họa/thực hành dùng tiếng Anh; không dùng tên người, sản phẩm
hay dữ liệu tiếng Việt trong ví dụ SQL. Description của bảng và cột viết bằng tiếng Việt,
quản lý tập trung tại `content/datasets.json` và được SchemaViewer dùng lại.

Dataset có ID kỹ thuật `sales_orders_v1`, tên hiển thị cho người học là **Chalkline Store**.
Không đổi ID trong frontmatter. SQL phải dùng đúng bảng/cột trong registry và schema
PostgreSQL; nội dung có thể khai báo `tables_used: [customers, orders]` và tùy chọn
`columns_used: {customers: [customer_id, name], orders: [order_id]}`. Validator kiểm tra
ID dataset, bảng và cột trong metadata. Cột phải thuộc bảng đã khai báo trong `tables_used`.
Validator không suy đoán ngôn ngữ văn xuôi.

Mỗi lesson mới khai báo `estimated_minutes` là số nguyên dương. Khai báo thêm
`time_breakdown: {reading: N, practice: N, quiz: N}`; tổng ba mục phải bằng
`estimated_minutes`. `time_breakdown` là tùy chọn với lesson cũ; nếu có thì phải đủ ba mục, mỗi mục là
số nguyên không âm và tổng phải khớp `estimated_minutes`. `estimated_minutes` vẫn
là bắt buộc đối với lesson thuộc Content System v1. Legacy JSON cũ nằm ngoài contract này.

### Tổng thời gian và thay thế bài legacy

UI cộng `estimated_minutes` của các lesson published trong từng chapter rồi cộng các
chapter của course. Nếu một lesson chưa có estimated learning time, chapter và course
liên quan hiện “Chưa đủ dữ liệu thời lượng”; không gán phút giả cho JSON legacy.
Lesson file-based hiển thị “phút học”; số phút đọc cũ trong JSON legacy vẫn là thời gian
đọc riêng, không được đưa vào tổng thời gian học. Draft không xuất hiện trong tổng.

Khi bài mới thực sự sẵn sàng thay thế một lesson legacy, đặt stable ID mới trong
`lesson.md` và khai báo `replaces_legacy_id: basic-04` (ví dụ). Validator yêu cầu ID
legacy cùng level và không cho hai bài cùng thay một vị trí. Learning dùng vị trí,
route và progress key `basic-04` cũ, còn Content System vẫn giữ stable ID mới để tra cứu.
Chỉ lesson published mới được nối vào outline; draft không thay đổi Learning.

Nếu bài thay thế cũng thay một pilot về cùng chủ đề, khai báo
`supersedes_pilot_ids: [sql-pilot-select]`. Pilot được loại khỏi outline khi bài thay
thế published, tránh có hai bài cùng nội dung; file pilot và stable ID vẫn tồn tại để
kiểm tra/migration. Khi cần giữ progress từ pilot, lập mapping progress riêng trước khi
gỡ pilot khỏi outline; v1 chỉ tự giữ progress của lesson legacy qua ID cũ. Không khai
báo các trường migration này trong hai pilot hiện tại, nên chưa thay thế bài nào.

### Mở Chapter 1 trong Learning

Chạy `make start` tại `app/`, rồi mở một trong hai đường dẫn sau. Backend cần chạy
để chấm Quiz và thực thi SQL read-only.

- `http://127.0.0.1:5173/#/lesson/basic-01/learn`
- `http://127.0.0.1:5173/#/lesson/basic-02/learn`

Hai bài đã published và thay thế đúng vị trí legacy, giữ key progress cũ. Route preview
cho các bài draft khác chỉ có trong Vite development. Endpoint nội bộ lấy content index đã
validate với `--include-drafts` và chỉ trả lesson có `status: draft` theo stable ID.
Build production tiếp tục chỉ đóng gói lesson published. Preview hiển thị nội dung và
activity tại đúng vị trí, nhưng SQL runner trên preview là mock UI; PostgreSQL Runner
chỉ nhận lesson published. Preview không ghi progress, không thay title/route legacy
trong Learning và không publish. `make content-validate` vẫn kiểm tra cả draft; các lỗi
tham chiếu trong draft được báo warning theo chính sách Content System v1.

### Thứ tự lý thuyết, Quiz và điều hướng

Viết toàn bộ lý thuyết, bảng minh họa, Schema Viewer, kết luận và tài liệu tham khảo
trước bước Quiz. Không cần marker Quiz trong `lesson.md`; nếu giữ marker cũ, đặt chúng
ở cuối file sau lý thuyết. Content loader kiểm tra thứ tự đó. Trang Learning dùng
cùng component Quiz cho legacy và file-based; progress đã lưu của bài cũ không bị xóa.
Sau Quiz, điều hướng do router tạo từ lesson ID/outline,
không viết URL hay dòng “Bài tiếp theo” tĩnh vào Markdown. Preview development chỉ liên
kết tới draft khác qua route preview; lesson published dùng route Learning có sẵn.
`make dev` và `make lesson-dev` bật chấm Quiz draft trên backend local; môi trường khác
chỉ chấm lesson published trừ khi đặt `CHALKLINE_ENABLE_DRAFT_GRADING=1`.
