# Where Chalkline stands

Read this first. Keep it current: when a piece of work lands or a plan changes, rewrite the
part it touches (date it). Specs (`specs/NNN-*`) hold the detail; this page says where we are.

_Last updated: 2026-12-26. Previous stable tag: `stable-2026-12-02`._

## Live
- Site: https://chalklinedata.vercel.app (Vercel serves the static build, `/api/*` goes to the
  Oracle VM `chalkline`, ap-tokyo-1, 2 OCPU / 12 GB, 1 uvicorn worker).
- Deploy: `deploy/push.sh chalkline` from `app/` (builds, rsyncs, runs `interviews-init`,
  `backup.sh`, `df-sandbox.sh`, restarts, updates Vercel). Last deploy: 2026-12-22 (4-group interview sidebar, End-to-End Scenarios, Troubleshooting, Compare & Trade-offs, 3-tier Tools hub, unified progress). Oracle and Vercel are active; the production site and SQL API both returned HTTP 200. Premium OFF (owner: everything free for now).
- Server `.env` (never in git): Google sign-in, `CHALKLINE_PREMIUM=off` (2026-11-28: all free;
  set `on` and restart to bring the gate back),
  `CHALKLINE_OWNER_EMAILS` (the owner's two Google emails; always Premium).

## Done recently
- 2026-12-26 **Data Modeling trên ER Canvas cũ.** Khung bên trái có 9 bước, yêu cầu và bảng nguồn. Bên phải là sơ đồ phía trên và lựa chọn phía dưới. Chọn nghiệp vụ để xem các bảng liên quan. Ở bước Grain, bấm Add table rồi chọn ý nghĩa của một dòng. Chọn cột trên sơ đồ để xem nguồn, vai trò và ví dụ. Các bước sau cho phép tính số đo, tách fact khác grain, thêm dimension từ master, chọn khóa, nối bảng, xử lý lịch sử và khóa thiếu. Có ERD nguồn, SQL DDL và bảng ánh xạ khi phóng to.
- 2026-12-26 **ShopFlow.** Bổ sung `oltp_order_items.line_no` và `master_products.product_sku` vào dữ liệu mẫu. Đơn 1001 có hai dòng. Có thể dùng khóa ghép `order_id + line_no` hoặc khóa đơn `order_item_id`. SKU tra qua `product_id` và có thể giữ trên fact để đối chiếu. SKU có thể lặp trong đơn. Chặng SQL vẫn chạy trên các bảng tham chiếu của bài tập.
- 2026-12-26 **System Design → Data Modeling.** ShopFlow, PulseWeb và VeloRide có sơ đồ kiến trúc gồm 5 quyết định. Người học có thể áp dụng cách lưu lịch sử vào các dimension liên quan, thử đổi ngày giao dịch để tra phiên bản SCD2 và đi từ báo cáo kiểm tra đến bước cần sửa.
- 2026-12-26 **Bản nháp dùng chung.** `ecommerce-star`, `event-tracking` và `ride-sharing` mở cùng Canvas với scenario tương ứng. Hai đường dẫn dùng chung bước, lựa chọn kiến trúc, bản nháp mô hình trong cùng trình duyệt và trạng thái hoàn thành. Nút Tự thiết kế / Free design giữ sơ đồ tự do, bộ chấm cũ và bản nháp riêng. Khi nạp mẫu hoặc đặt lại có thể khôi phục bản nháp ngay trong phiên làm việc.
- 2026-12-26: **Giải thích song ngữ cho 251 bài SQL.** Phần giải thích nằm dưới bảng Expected output, đổi theo nút VI/EN và hiển thị các đoạn trong backtick dưới dạng code.
- 2026-12-25: **Cài 7 bộ design skills, Redesign giao diện desktop & tối ưu hiệu năng** (deployed to Oracle and Vercel). Cài đặt đủ 7 repo kỹ năng thiết kế (`emilkowalski/skills`, `garden-skills`, `ai-design-skills`, `MengTo/Skills`, `jakubkrehel/skills`, `tastemaker`, `designer-skills` — 473 skills vào `C:\Users\LENOVO\.agents\skills`); tinh chỉnh lại toàn bộ bề mặt tối Midnight (`#070D19` → `#0D1526` → `#142038`), độ rộng desktop đồng nhất `1320px`, viền mảnh crisp, bỏ glow nặng, thêm vạch chỉ thị active ở sidebar `244px`, phím tắt `/` tìm nhanh bài tập và `overscroll-behavior: contain`. Tối ưu hiệu năng: thêm Skeleton Loading (`LibrarySkeleton`/`WorkspaceSkeleton`/`CatalogSkeleton`), cache & khử trùng API GET (`apiCache.ts`), debounce ô tìm kiếm (`useDebouncedValue.ts`), code-splitting theo từng trang bằng `React.lazy` (tách riêng `PricingPage`, `xyflow`, `sqlFormatter`), gỡ weight font thừa, `React.memo` cho `ProblemRow` + `useMemo` danh sách lọc, giới hạn render ban đầu ở `ProblemPicker`, `decoding="async"` cho ảnh bài học, `Cache-Control: immutable` cho `/images/*`, `GZipMiddleware` + `Server-Timing` ở backend và 2 SQLite index mới (`sessions_user_expires`, `reward_events_user_at`), kèm bộ đo Web Vitals nhẹ (`perf.ts`).
- 2026-12-22: **Nối kín luồng Full-Loop & Phản biện nhanh (Self-Check)** (deployed to Oracle and Vercel). Thêm thanh điều hướng ngữ cảnh `ScenarioRibbon` ở đầu bài con (Design Case, Data Modeling, SQL/PySpark) để quay lại Scenario hoặc đi thẳng sang chặng kế tiếp không bị cụt luồng; bổ sung nút chuyển chặng ở chân mỗi bước, nâng Chặng 4 thành **Phản biện nhanh (Self-Check)** có ẩn đáp án + checklist tiêu chí tự chấm, và thêm **Bảng tổng kết vòng phỏng vấn (Scorecard)** dẫn sang Scenario kế tiếp / Troubleshooting / Compare.
- 2026-12-22: **End-to-End Scenarios thống nhất 1 đề bài / 1 bộ bảng / 1 tập dữ liệu mẫu** (deployed to Oracle and Vercel). Nâng cấp 3 bài toán trọn gói (*ShopFlow E-Commerce*, *PulseWeb Clickstream*, *VeloRide Ride-Hailing*) với khung Requirement + SLA + Sample Data dùng chung xuyên suốt 4 chặng: System Design (3 quyết định kiến trúc bám đúng bài toán), Data Modeling (`ecommerce-star`, `event-tracking`, `ride-sharing`), 6 bài SQL/PySpark mới viết riêng trên đúng bộ bảng mẫu (`sc-ecom-*`, `sc-click-*`, `sc-ride-*`), và 9 câu DE Q&A bảo vệ trực tiếp chặng 1–3.
- 2026-12-22: **Tái cấu trúc Sidebar 4 nhóm & Full-Loop Hub** (deployed to Oracle and Vercel). Sắp xếp sidebar thành 4 nhóm gọn trong 10 mục cấp 1 không lặp tên: **Full-Loop** (*End-to-End Scenarios* gắn badge Featured, đi qua 4 chặng System Design → Data Modeling → SQL/PySpark → DE Q&A đồng bộ tiến độ chung qua `unifiedProgress.ts`), **Practice** (*SQL & Python / Spark*, *Data Modeling*, *Troubleshooting*, *Sandbox*), **System Design** (*Roadmap*, *Patterns & Principles* gom trọn *Data Quality* & *Governance* kèm chuyển hướng link cũ, *Tools* chia 3 tầng Storage / Streaming / Compute & Orchestration), **Interview Hub** (*Interview Q&A* có đánh dấu đã nắm, *Compare & Trade-offs* 8 bảng so sánh kèm câu chốt phỏng vấn).
- 2026-12-21: **Khôi phục thanh tải nội tuyến khi chạy bài** (deployed to Oracle and Vercel). Giữ màn hình tải Chalkline dùng chung cho trạng thái tải trang/tuyến, nhưng gỡ khỏi thao tác Run/Submit/Show answer/View steps trong SQL/Python Interview, bài tập bài học và Sandbox; khôi phục `RunProgress` (thanh chạy ngang kèm bộ đếm giây) ngay trong vùng kết quả `.exercise-console` và trạng thái nút đang chạy.
- 2026-12-21: **Màn hình tải dùng chung** (deployed to Oracle and Vercel). Mọi trạng thái đợi nội dung dùng wordmark Chalkline và một thanh tải mảnh. Deploy cập nhật/thêm file nhưng không xóa file remote; database tài khoản ở Oracle và bản sao nằm trong Object Storage, không tải database về máy local.
- 2026-12-13: **Thông báo đề mới theo tài khoản** (deployed). Ẩn chuông khi chưa đăng nhập; sau khi đăng nhập, số đếm chỉ gồm đề chưa đọc và được lưu riêng theo tài khoản. Nút đánh dấu tất cả đã đọc có nhãn song ngữ, gọn trong tiêu đề; sau khi bấm, hộp vẫn mở và xác nhận trạng thái. Nhãn New công khai trong thư viện vẫn giữ nguyên. Danh sách được neo cạnh chuông và cuộn bên trong.
- 2026-12-13: **Đi tiếp trong cùng chủ đề** (deployed). Khi mở bài từ bộ lọc chủ đề, chủ đề được giữ trong URL và Next problem chuyển đến bài kế tiếp cùng chủ đề. Quay lại thư viện cũng khôi phục bộ lọc đó; áp dụng cho SQL và Python Interviews.
- 2026-12-13: **Trạng thái tải thư viện SQL** (deployed to Oracle and Vercel). Dùng lại thanh chạy ngang lúc Submit, đặt sát đầu vùng nội dung; chỉ hiện thanh, không có dòng chữ hay đồng hồ. Thanh có nhãn cho trình đọc màn hình. Trạng thái lỗi và nút thử lại giữ nguyên.
- 2026-12-10: **Bố cục lời giải phỏng vấn** (deployed). Phần trả lời mở ra theo dạng hai cột với nhãn và thao tác luyện riêng bên trái, nội dung dễ đọc bên phải; tab Interview của công cụ dùng hết bề ngang thay vì bị giới hạn nửa trang. Trên điện thoại các cột xếp dọc, có khoảng đệm riêng. Đã xem ảnh Chromium ở kích thước desktop và điện thoại.
- 2026-12-10: **Thanh thưởng ở bài phỏng vấn** (deployed). Ẩn thông báo thưởng nổi trên workspace SQL/Python Interview vì điểm chalk và XP đã nằm cạnh kết quả chấm, tránh thêm một capsule che hoặc làm dày vùng kết quả.
- 2026-12-10: **Câu hỏi phỏng vấn theo công cụ và bài luyện code** (deployed). Các câu hỏi gắn với Spark, Lakehouse, Warehouse, S3, Oracle, Data Quality, CDC, Airflow, Kafka và Flink có tab Interview ngay trên trang công cụ; mỗi câu dùng chung lời giải với thư viện tổng hợp. Câu hỏi SQL/Python có bài chấm tương ứng, câu UDF mở sẵn engine PySpark. Bổ sung 11 bài SQL (gồm một lời giải PySpark) và 5 bài Python theo pipeline chấm hiện có. Đã kiểm tra chuyển trang trên desktop và điện thoại, chấm các lời giải mẫu qua PostgreSQL, Python, pandas và PySpark, đồng thời xác nhận production API trả đủ 11 bài SQL và 5 bài Python. Gói dịch chứa 35 câu hỏi/lời giải, 11 bài SQL và 5 bài Python; bỏ test ẩn và mã đáp án. Local runner cần `bubblewrap` để chạy sandbox Python/PySpark.
- 2026-12-07: The interview Q&A library at `#/practice/interview-reports` contains 35 Vietnamese questions and worked answers across eight companies and four topics. The page uses the Interviews catalog, topic tabs, company filter and expandable answers. Deployed 2026-12-13; all 35 answers were verified in Chromium and the Vietnamese translation ZIP was checked against the page content. The SQL interview results console now fits the active test case and shows earned chalk and XP once in the verdict toolbar. Verified the collapsed sample input has 12px of bottom padding and expands on demand.
- 2026-12-07: **Tạo đề** (local) có một mục trong menu tài khoản và hai tab SQL, Python trong Studio. Tab Python mở trực tiếp được tại `#/author/python`. Đổi tab giữ nội dung đang soạn của từng loại đề. Hai tab dùng chung thanh thao tác và ba bước Soạn đề, Kiểm tra, Xuất bản. Cả SQL và Python mở tệp .yaml/.yml từ khung YAML hoặc bằng kéo thả, còn SQL đặt nút thử lời giải ngay tại khung kiểm thử. Tác giả soạn YAML, kiểm tra hàm mẫu bằng bộ chạy Python hiện có rồi xuất bản bằng cùng quyền ghi local của SQL Studio. File nguồn, đáp án và dữ liệu chấm được lưu vào thư mục riêng `private/grading/python-interviews-authored/`, danh mục chỉ đọc phần công khai. Đề mới có ngày xuất bản, chủ đề, nhãn New và thông báo trong thư viện Python. Đã xuất bản qua Chromium vào thư mục tạm, mở đúng đề và thấy chuông. Backend Python 5 bài đạt, Chromium hồi quy 3 bài đạt.
- 2026-12-07: **Thông báo đề SQL mới** (local). Đề ghi thời điểm xuất bản, xuất hiện đầu thư viện với nhãn New trong 7 ngày. Chuông cạnh cụm tài khoản của thư viện mở đề hoặc lọc theo chủ đề YAML. Studio dẫn thẳng tới đề sau khi xuất bản. Thư viện Python dùng cùng chuông và nhãn New khi đề có mốc `published_at` trong nguồn Python. 105 kiểm thử backend và 9 kiểm thử Studio trên Chromium đạt.
- 2026-12-07: **Lời giải SQL Interview theo engine** (local). YAML có khóa tùy chọn `solutions` cho PostgreSQL, SQLite, pandas và PySpark. Studio kiểm tra mỗi bản trên dữ liệu mẫu và test ẩn bằng engine tương ứng. Bản `solution` trên DuckDB vẫn sinh kết quả chung. **Show answer** mở bản tương ứng và quyền mở áp dụng cho cả đề. Đề mẫu đạt trên cả bốn engine, dùng PostgreSQL tạm với kết nối chỉ đọc. 105 bài kiểm thử backend liên quan đạt.
- 2026-12-07: **SQL Authoring Studio workbench** (local). Compact IDE-style toolbar and YAML file tab, with inline draft and publish feedback beside the controls. SQL and Python Interviews, Modeling exercises, Sandbox, System Design details and Studio share a borderless navigation tab flush with the left edge of the screen and one collapse icon in the drawer with a localized accessible name. Roadmap and the top-level libraries keep the desktop sidebar. The Studio uses the Practice theme and full-width shell, with preview on the left, and the YAML editor on the right. The Studio fits the viewport and scrolls inside its editor, preview, test and diagnostics panels. Publish errors show the server diagnostics and preserve the editor contents for retry. TypeScript, Biome, the frontend build, and all six Studio Playwright tests passed. The publish retry browser test simulates the write API. The SQL Interview desktop and mobile menu checks passed. The wider Practice suite still has a fixed `To do 56` assertion that fails with the current catalog.
- 2026-12-06: **SQL Authoring Studio** at `#/author/sql` (local). The Vietnamese preview shares the Practice brief, schema, sample, expected output and hints. CodeMirror edits the source YAML. The SQL pane can repair a broken reference even before the first successful preview. Local drafts are saved explicitly in the browser. Author-only sample runs and trial submissions use the existing DuckDB runner and Practice grader. Publishing takes a cross-process lock, runs `interviews-init` with the pending case, checks its reference outputs, then makes the source, brief and catalog entry available. The write switch remains `CHALKLINE_AUTHORING_WRITE=1`. Verified by publishing through Chromium into a separate local catalog and PostgreSQL cluster, finding the new entry in Practice, and opening its learner workspace. Screenshot: `docs/media/sql-authoring-studio-1440.png`. Verification: backend 1495 passed / 528 skipped, Vitest 608 passed, Playwright 135 passed / 2 skipped. The desktop workspace drawer button and SQL table completion after FROM/JOIN were corrected during regression testing.
- 2026-12-05: **SQL authoring YAML redesigned** (local, not deployed). `TEMPLATE.yaml` is now a commented, working problem in 5 groups; `hints` and `explanation` are required (a case without them broke the interview page and solution view); new optional keys `reference`, `tests` (hidden tests, expected computed from the solution) and `forbid`. Details in spec 068 Decisions. `tests/test_authoring.py` 23 passed. The author page's right pane does not yet preview hints or tests. Trap: comments under a `|` block become part of the SQL; put them above the key.
- 2026-12-05: **SQL problem authoring, spec 068** (local, committed, not deployed). Authors (the shared `admin` account or an owner email from `CHALKLINE_OWNER_EMAILS`) open `#/author/sql`. **Kiểm tra** runs the solution on the sample data and checks the brief's columns and order; **Lưu** appends one entry to `datasets/interview_cases/catalog.json` and `briefs.json`, and only when `CHALKLINE_AUTHORING_WRITE=1` (the local machine, never the server, which answers 403). After saving, run `datasets/sales_orders_v1/manage.sh interviews-init` to compute `expected`, then commit. Backend: `backend/sqlstepper/authoring.py` (rules, is_author, writing), `authoring_api.py` (`/api/authoring/sql/{tables,check,save}`), 11 tests in `tests/test_authoring.py`. Frontend: `learn/author/AuthorSql.tsx` and `.css`, route `author` in `learn/router.ts`. The id check reads the files saving writes to as well as the served catalog. Full backend suite 1479 passed, 528 skipped; vitest 608/608; tsc and biome clean on the new files. Not yet clicked through in a browser. Python and modeling authoring come after this. Problems are one YAML file each in `datasets/interview_cases/authoring/sql/` (template `TEMPLATE.yaml`). On the author page, the YAML is the problem: edit it on the left, see the learner's view on the right, Chạy thử runs a learner query on the sample data, Kiểm tra lời giải checks the solution, Lưu (local only) writes the YAML and the two JSON entries, then runs `interviews-init` itself. The form is gone. A problem can carry its own sample input in a `data:` key (columns [name, type] and rows); without it the tables come from the data sets. Only the SQL solution is written: learners may answer in pandas or PySpark too, graded against the same expected rows. `scripts/author_sql.py` does the same from a terminal. Traps: the test for save is isolated (YAML folder and interviews-init are stubbed; never run the real init from a test); the real save path has not been run end to end yet. Trap: `INTERVIEWS_ONLY` in `router.ts` sends unknown routes to Interviews, so any new top-level route must be listed in its passthrough.
- 2026-12-05: **pandas/PySpark suggestions checked** (local). Column names already come after `orders.`, `orders["`, and inside any quoted argument (`groupBy('`, `F.col('`, `on='`). A bare word gets the tables and `pd`/`F`, not columns, because a bare column name is not a Python name. Added two regression tests in `dfCompletions.test.ts` and fixed a comment that claimed bare columns. No behaviour change. vitest 608/608.
- 2026-12-05: **SQL editor suggests columns without a table prefix** (local, not deployed). `SELECT cu` now offers `customer_id`. Lang-sql lists a table's columns only after `table.`, so `schemaColumns()` (`src/sqlSchema.ts`) passes every column as a top-level `tables` completion in `sqlSupport()`. Test: `src/sqlSchema.test.ts` (4 tests; the source must get `PostgreSQL.language` in its state or the syntax tree is empty). vitest 606/606, tsc clean, `npm run build` passed with the Premium scan at 0. Biome has one pre-existing error in `learn/system/PatternsOverview.tsx:313`, not from this change. Deploy when the owner asks.
- 2026-12-05: **Spec 067 area and tool units loaded** (committed 4027ea1 and deployed 2026-12-05 at the owner's request; content still waiting for owner review). Known failing e2e, also failing at the previous HEAD: `learn.spec.ts` "the sandbox links back to the courses" (no Menu button at 1440 px). The 16 units in `specs/067-system-interview/incoming/` (6 areas, 10 tools; all self-review, waiting for the owner) are copied to `scripts/system_content_<id>.py` without the `::fig` lines that have no component yet (about 30 figures, specs in `incoming/<id>/<id>-figures.md`), and listed in `UNIT_MODULES` in `build_system.py` (125 nodes, 316 questions). Frontend: areas open at `#/system/roadmap/<id>` (`AREA_ITEMS`, `prefixOf`, `sectionOf` in `sections.ts`), `#/system/cases` shows `area:cases`, Roadmap rows with an area unit link to it, tool pages list `topics` with their links. Trap: `check_system_unit.py` now reports "id already used" for an incoming file that is already copied into `scripts/`; check the incoming file before copying, or remove the copy first. Fixed the same day: GroupView picks its eyebrow and first tab by node kind (Area/Topics, Tool/Overview, Pattern group/Patterns), hides question and case tabs with no items and the progress card when there are no questions; an area topic page says "Topic"; tool topic summaries are padded (`.sx-topic-summary`). Figures (same day): owner rejected the first self-designed Modeling figures; figure specs are now rewritten to follow a named source's teaching flow ("Dẫn dắt theo" line in each `<id>-figures.md`). Modeling (mo-*, owner approved) and Foundations (fd-*, owner approved) are drawn by Codex in `readingFigures.tsx` (CSS `rf-mo-*`, `rf-fd-*`), their names are added to `FIGURES` in `build_system.py`, and both readings are copied again with their `::fig` lines. Batch (bt-*) and Serving (sv-*) drawn by Codex and self-checked (waiting for owner review). Platform (pl-*) and Cases (cs-*) drawn by Claude in `readingFiguresPlCs.tsx` (spread into `FIGURES`; CSS kit `rf-k-*` in `overview.css`), readings copied back with `::fig`. All 30 area figures are now built; Modeling and Foundations owner approved, the other 20 wait for owner review.
- 2026-12-04: **Question and case workspaces redesigned** (local; owner picked from rendered mock-ups and sent a case concept, then asked questions to match the cases and the SQL/Python practice). Both use one card (`.sys-cw`) that fits the screen with panes scrolling on their own. Questions (`.sys-qw` in `Question.tsx`): title on top; brief left, with the explanation joining it after Check; options right (A–D/1–4 pick, Enter checks then goes on); footer with Hint / Check, then verdict + right letters + Try again + Next (`ResultLine`). A right option left out of a "pick all" answer is dashed with "Bạn bỏ sót". Cases (`CaseQuestion.tsx`): title + headline number, a systems row, a stepper of named decisions (points after grading, click to review), context + requirements left (the graded explanation joins it), the decision right, footer Hint / Back / Continue. Systems, number and step names in `caseLayout.ts` (all 10 cases) until the content scripts settle. The bottom prev/next nav is gone (arrows beside the count, Next in the footer). Leftover: the editorial `.sys-focus` CSS block in `system.css` is now unused; delete it.
- 2026-12-04: **System Design lists and blank pages** (local). Question and case lists showed one row per page: `LibraryTable` fit-to-screen mode measured a flowing container; `.sx-qlist` now sets `--iv-fit-page: 0` (15 per page). The owner saw blank, frozen pages after "Câu tiếp" (e.g. `sys-idem-partition-retry`); cause: `Workspace` had `useEffect(() => window.scrollTo(...))`; current Chrome returns a Promise from `scrollTo`, React called it as the cleanup on the next question ("n is not a function") and unmounted the app. Playwright's Chromium returns undefined, so it never showed there (test by patching `scrollTo` to return a Promise). Fixed with a statement body. Also added `AppError` around the whole app (`main.tsx`): an error outside a screen shows its message, and Back/Forward reload. Trap: never write an effect as `() => expr` unless expr is a cleanup or undefined.
- 2026-12-03: **Idempotency group** (local). The group, subgroup headings, and pattern summaries follow the selected language. The Concepts tab uses the Airflow revenue example to explain overwrite, updates by key, and duplicate side effects.
- 2026-12-03: **Patterns overview copy** (local). Labels follow the selected language and the Spark overwrite note has a gear icon. The six-part analysis has a general heading, and the interview section applies four general steps to an Airflow retry before linking to Data Overwrite practice.
- 2026-12-03: **Compact App Shell** (local): the wordmark and navigation share a full-height 232px sidebar. Page title rows and the Sandbox toolbar host the language and account controls. On narrow screens, the same navigation opens in a drawer. The production visibility flag for Learning and Data Engineer is preserved.
- 2026-12-03: **Interview library layout** (local): SQL and Python share one table with topic, difficulty, time and status. The progress bar shows the mix of statuses, and the counts beneath it filter the table. The table shows as many rows as fit, up to 15, with pagination visible at the bottom. Changing a filter starts at page 1. The topic menu stays within the viewport and scrolls independently. On phones the topic moves below the problem name. Technique keywords remain searchable.
- 2026-12-02: **Night blue ground** (deployed, replaces the Tailwind greys below): ground `#070D19`, cards `#111C30`, raised `#1A273E`, lines `#243149`, panel edge `#26344D` (top `#33445F`), editor `#050A14`, muted `#9BA9BF`; the progress bar track is `#2A3A57` so it reads on the card. Tried and dropped: `#061A40` (too bright), card `#10203A`.
- 2026-12-02: **Ground after tailwindcss.com** (deployed): the purple-navy greys became Tailwind's neutral ones: ground `#030712` (gray-950), panels `#10131E` / `#1C202A` (white 5% / 10%), lines `#2A2F3A`, panel edge `#262B36` (top `#343A46`), editor `#0A0D17`, muted `#99A1AF`. Accent and green unchanged. Tab titles start with "Chalkline |"; the tab icon is a letter "c" (`public/favicon.svg`), never the chart mark. A blank saved dataframe draft brings the starter function back.
- 2026-12-02: **Dark only, Midnight palette** (local, not deployed yet): `learn/midnight.css` (loaded last) sets the ink ground `#020013` with a top light (after jsmastery.com; panels `#090B1D` / `#171A34`), a neon-blue accent `#3BC8FF` with a soft glow (replaced emerald, user's choice), the editor ground `#080F20` and the syntax colours; it re-points the chalk names, so boards and the code surface follow. `readTheme()` always returns `"dark"`, and the theme toggle has been removed from `LearnBar`. The light-theme CSS is still in the files but unused: clean it up later. **Hallmark redesign of the Practice head** (`PracticeHero`, used by `/`, Interviews, Data modeling, DE, Python interviews): a banner, the chalk line and ruling gone, the three steps as cards in a row, the library on the first screen; library group heads sentence case. Trap: e2e serves `frontend/dist-e2e`, built with `vite build --mode e2e` (`make e2e` does it; `npm run build -- --mode e2e` did not, it passed the flag to `check:premium`). **Interviews library is the page (option B)**: no hero, tags down the left, search/level/SQL-Python on top, a solved/in-progress card, a status per row (Not started / In progress = a non-empty draft / Solved; Python has no drafts) with a status filter, and one list that scrolls in its own box with sticky topic heads that fold (`interviews/LibraryIndex.tsx`; paging was tried and dropped). The library chrome follows VI/EN (`LIBRARY_WORDS`); the workspace stays English. Logo mark removed from the bar (wordmark only) and the tab icon removed (`<link rel="icon" href="data:,">`). Data modeling still has the banner hero.
- 2026-12-02: **Stable tag `stable-2026-12-02`**: full suite green (backend 1447 passed, vitest 602, Playwright 132 passed / 2 skipped, biome clean). Fixed on the way: a phone-width lesson left the text 48px wide (`lesson-layout.css` two-column rule outranked the one-column one; now a `max-width: 800px` override); e2e expectations after the Advanced cut and the basic-01 rewrite; spec 048's "being rewritten" e2e test removed (no unit left in that state).
- 2026-12-02: **PySpark on LakeSail's Sail** (deployed): `df_harness.py` starts Sail on the sandbox loopback (bwrap keeps `lo`, no outside network), one Spark Connect session per data set; pins `pysail==0.7.3`, `pyspark-client==4.2.0`. Needs, in the sandbox: `SAIL_EXECUTION__DEFAULT_PARALLELISM=1`, `SAIL_RUNTIME__STACK_SIZE=1MiB`, `MALLOC_ARENA_MAX=2`, `threads=96` (new `Limits.threads`), pandas/pyarrow imported before Sail starts, and `/etc/localtime` → UTC (Sail ignores `TZ`). PySpark answers get a Query plan (Sail `explain()` parsed to nodes). Known gap: Spark analysis errors are lazy, so they carry no line number.
- 2026-12-02: Interview workbench: no console until the first run (editor fills down to the Run/Submit bar, `data-idle` on `.exercise-work`); test-case tables back to full width (the narrow-table version looked broken), rows slightly tighter; the console sizes to its content (splitter share = max height); "Your result" removed (the case shows your output), its place is "View steps"; case pills sit in the "Test cases" head row. **Query plan** button (beside View steps): `POST /api/interviews/{id}/plan` → each SQL engine's `explain()` (PG `EXPLAIN ANALYZE` JSON with est./actual rows, SQLite `EXPLAIN QUERY PLAN`, DuckDB `EXPLAIN`) as one node tree; `QueryPlan.tsx`. Deployed. Local note: 3 PySpark sandbox tests fail with DuckDB OOM on HEAD too (pre-existing). Note: e2e serves `frontend/dist-e2e`, so rebuild with `vite build --outDir dist-e2e` before screenshots.
- **Advanced supplement removed (2026-12-02, committed and deployed; their 38 Markdown drafts in `docs/lessons/3-advanced/` removed too, in git history)** — the "Bài học và hoạt động
  bổ sung" section is gone for good: SQL Advanced shows only its 18 core lessons (12 legacy
  `advanced-NN` IDs: 02, 08, 10, 12, 19, 23, 29, 32, 43, 44, 45, 46, plus six `sql-advanced-*`).
  Removed the 26 supplementary lessons and 19 chapter quiz/practice activities: their unit IDs
  no longer resolve, and their 38 legacy lesson JSON files left `src/learn/lessons/` (copies in
  the session scratchpad, `removed-advanced-supplement/`, not in git). Also removed the
  `Course.supplement` type and its branches in CoursePage/UnitPage, and the chapter-activity XP
  case (SQL now has no non-lesson units). The interview "Your output" / "Expected" tables are
  smaller (11px, tighter padding, 11rem scroll). Checks: `tsc --noEmit`, biome, `vitest run`
  602/602, `npm run build` with the Premium scan (0 found). Playwright e2e specs were updated
  (the chapter review/lab test deleted) but not run here.
- **SQL core lesson review (2026-12-01, in progress)** — all 18 Basic lessons passed
  independent VI/EN review and PostgreSQL 16.15 checks, including 284 calls through
  the Chalkline runner and 170 expected result tables. Static rendering and 104
  application tests passed. Intermediate JOIN and query patterns are underway. The
  accepted Index and EXPLAIN lessons carry forward. [Lesson-by-lesson progress](../content-authoring/PROGRESS.md)
- **SQL multi-agent pilot (2026-11-30, local)** — Index and EXPLAIN passed independent
  VI/EN review after one and two correction rounds, respectively. Index follows the
  same order IDs through lookup and filtering stages. EXPLAIN verifies plan readings
  and includes setup that works from PostgreSQL's default search path. PostgreSQL
  16.15, the Chalkline runner and static rendering passed. The workspace archive
  `sql-multi-agent-pilot.zip` includes both editions, diagrams, measured plans, contracts
  and review findings. [Authoring progress](../content-authoring/PROGRESS.md)
- **SQL textbook refinement (2026-11-30, local)** — revised 15 lesson readings
  in both languages and the default-window-frame quiz. Subquery and EXPLAIN share
  a five-product worked example with measured plans from PostgreSQL 16.15.
  The workspace `sql-textbook-quality-review.zip` contains the reading copies,
  source lessons, figures and validation. See the [checkpoint](content-handoff/SQL_TEXTBOOK_PROGRESS.md).
- **Window Functions chapter rewrite (2026-11-30, local)** — rewrote the four
  Intermediate lessons in VI and EN around the same nine orders. Lesson IDs and
  graded activity files are preserved. The workspace `sql-window-functions-rewrite.zip`
  contains the reading copies, lesson sources, figures and sample SQL.
- **SQL visual quality finalization (2026-11-30, local)** — aligned the lesson diagram
  surfaces and the static SVG palettes. The JOIN explorer retains shading in all four
  Venn diagrams and copies the full sample query. The window explorer names its ordering and
  frame separately. SQL Visual Pedagogy is closed with browser verification deferred
  to the [manual checklist](content-handoff/SQL_VISUAL_QUALITY.md).
- **SQL visual pedagogy (2026-11-30, local)** — reviewed the 54 required SQL lessons and
  edited 21 in both languages. JOIN now links full-size Venn regions to matching rows,
  projected NULLs and SQL results. The window explorer uses one example with two
  partitions and same-date peers. The workspace `sql-visual-pedagogy-review.zip`
  contains the assessment, changed lessons and diagrams. PostgreSQL comparisons and
  renderer tests passed. Browser screenshots remain pending because Chromium could not start.
- **SQL curriculum final polish (2026-11-30, local)** — aligned the VI and EN titles
  of six combined Advanced lessons with their topics. Course completion uses the 18
  required lessons. Reused the optional order-import capstone for a monthly revenue
  report and classified three existing Practice cases as specialized in the learning
  map. See [the changelog and validation](content-handoff/SQL_FINAL_POLISH.md).
- **SQL curriculum scope optimization (2026-11-30, local)** — SQL Basic and Intermediate
  keep their 18 lessons each. SQL Advanced has 18 core lessons across data manipulation,
  query patterns, time series and business analytics. The existing outline contains a
  collapsed supplement with 26 lessons and 19 chapter activities at their original
  addresses. Index, EXPLAIN and advanced grouping build on Intermediate. Expanded the
  calendar and Top N examples in both languages and verified the new scripts on
  PostgreSQL 16. The workspace `sql-curriculum-optimized-review.zip` includes all three
  reading copies, a lesson crosswalk and a mapping for 233 existing Practice cases.
- **SQL curriculum refinement (2026-11-30, local)** — reviewed the live SQL outline
  of 18 Basic, 18 Intermediate and 44 Advanced lessons, with the 19 Advanced review and
  lab units preserved. Refined 31 lessons or their public activities. PostgreSQL 16
  checks covered all 411 runnable blocks across VI/EN, 11 lab scripts and focused
  cohort, RFM, calendar-grid and index cases. The workspace `sql-curriculum-refinement/`
  contains three course ZIPs, a combined review ZIP, offline reading copies and reports.
  The reports record the remaining Practice coverage gaps and the Chromium startup block.
- **SQL Basic pilot diagram (2026-11-29, local)** — the Database lesson shows the
  storefront, PostgreSQL responsibilities, and the Chalkline Store tables in separate
  layers. The diagram is rendered in the lesson, inherits its theme tokens and uses
  localized labels. The order 8 walkthrough remains in the runnable queries below it.
  Browser coverage targets both themes and phone widths. The SQL diagram guidelines
  are in [Chalkline design](design/chalkline.md#sql-lesson-diagrams).
- **SQL Basic chapter pilot V2 (2026-11-29, local)** — revised the same first three
  VI/EN lessons with a two-request database diagram, worked key and normalization
  examples, and deeper data type and NULL explanations. PostgreSQL 16 matched the
  expected results for all 10 runnable examples in both locales. The workspace export
  `exports/sql-basic-pedagogy-pilot-v2.zip` includes all three versions and the change
  report. Independent Quality Review is pending.
- **SQL Basic chapter pilot (2026-11-29, local)** — refined the first chapter,
  Data & Databases, as one VI/EN sequence on orders 1, 7, 8 and 9. Checked examples
  on PostgreSQL 16 and rendered both languages through the existing content system.
  Full before/after sources and the 18-lesson Basic audit are in workspace archive
  `sql-basic-pedagogy-pilot.zip`. Review approval is the gate for further refinement.
- **Lesson pedagogy review (2026-11-29, local)** — audited the 143 teaching lessons and
  19 Advanced review/lab units. The six bilingual pilots stage the data, show the
  intermediate results and explain the decision that leads to the next section.
  Applied the same approach to selected neighboring Python lessons and projects.
  See the workspace report `curriculum-pedagogy/00-pedagogy-audit.md` for the
  before/after examples, chapter backlog and validation. Curriculum Improvement V1
  remains paused. Its exercise-count and practice-format regressions are recorded there.
- **SQL depth review across all three levels (2026-11-29, local)**: reviewed the
  SQL path and revised 13 bilingual units. Schema design follows two checkout
  orders from requirements through ERD, 1NF–3NF, and a star schema with order-line
  grain. Subquery traces two different category averages, wrong alias binding,
  and NOT IN with a null guest customer. Index uses the same 20,000-row workload
  before and after an index, then checks residual filters, expression and partial
  indexes. Also revised NULL, UTC reporting dates, join fanout, set duplicates,
  CTE intermediate results, window scope and ties, EXPLAIN loop counts, the
  Advanced index workload and observed cohort cells. Verified the new SQL results
  and plans on PostgreSQL 16 and rendered the four new diagrams in both palettes.
- **Worked examples across the SQL path (2026-11-29, local)**: reviewed Basic,
  Intermediate and Advanced for sections that made a claim without showing the
  data. Expanded those sections in VI and EN and combined repeated explanations.
  CREATE TABLE AS compares the result of the same insert against the source
  and its snapshot. The foreign-key lesson compares NO ACTION and ON UPDATE
  CASCADE on the same customer and orders. UPDATE FROM introduces the two input
  tables, previews matches, rejects ambiguous source rows and reads back the
  target. Its shared illustration labels each field and connects only matching
  keys. Advanced labs include expected result tables next to their queries.
- **SQL curriculum audit and Advanced walkthroughs (2026-11-29, local)**:
  audited 86 syllabus units, two superseded pilots, and 233 SQL interview briefs.
  Expanded 42 Advanced lessons and labs, added pivot/unpivot to the Intermediate
  conditional aggregation lesson, and published 13 bilingual Advanced lessons.
  The 55 new diagrams share one visual across both languages. New activities
  include 13 prediction quizzes with localized feedback and four SQL exercises.
  The 105 graded SQL exercises have four progressively disclosed hints. The
  [SQL curriculum audit](content-handoff/SQL_CURRICULUM_AUDIT.md) maps individual
  activities and interview cases to their lessons and prerequisites. PostgreSQL 16
  checks covered 19 new code blocks, all 11 guided labs and 105 graded references.
  All 55 SVGs rendered in both palettes and label bounds passed at 360 and 640 px.
  The production build passed. Frontend tests: 592 passed. Backend content and
  grading tests: 83 passed, eight skipped. The Chromium process could not start
  in the restricted environment.
- **All 50 SQL Advanced units (2026-11-29, local)**: the 31 theory lessons are
  joined by eight bilingual chapter reviews and 11 bilingual guided labs,
  including the import and reporting capstone. Chapter activities keep their
  original URLs and progress keys. Reviews use server-side grading. Labs use
  scratch PostgreSQL scripts and give expected results to check. Verified
  the 11 scripts and their example outputs on PostgreSQL 16, the content index,
  quiz keys, and the production build. The Playwright server readiness check timed out.
- **Advanced bilingual lessons and targeted practice (2026-11-28, local)**: all 31
  Advanced lessons now have an English edition and one short VI/EN checkpoint.
  Seven lessons have graded read-only exercises and runnable examples. The other
  Advanced lessons show their examples and checkpoints without a Practice tab.
  The lock lesson follows two sessions through waiting, commit, rollback, and
  snapshot visibility. The ranking lesson uses one score set through its SQL,
  table, and diagram, then changes the scores to test a tie at the cutoff.
- **Worked SQL Intermediate and Advanced lessons (2026-11-28, local)**:
  examples in all 18 Intermediate lessons now explain the incoming rows, the
  clause or calculation that acts on them, and the result in both VI and EN.
  The 31 Vietnamese Advanced lessons teach through their examples, including
  new temporary-table demonstrations of dependency checks, transactional
  `TRUNCATE`, `DELETE ... USING`, and rollback to a savepoint.
- **SQL diagram themes (2026-11-28, local)**: the 22 shared diagrams sit on the
  lesson background. Their fills, labels and connectors follow the selected light
  or dark theme through the embedded SVG color scheme.
- **SQL lesson walkthroughs and shared diagrams (2026-11-28, local)**: 65 Vietnamese
  lessons gained example-led openings and topic-first sections. The two previously
  revised lessons complete the 67-lesson SQL path. There are 22 language-neutral
  SQL figures, used in 28 Vietnamese lessons and in all 18 corresponding English
  editions. Advanced still has Vietnamese source lessons only. Checked 334 runnable
  SQL examples on PostgreSQL 16, all 589 frontend tests, the production build, and
  a browser test for shared assets, localized alt text and reduced motion.
- **Vietnamese grouping lesson and JOIN comparison (2026-11-28, local)**: SQL Basic
  `GROUP BY` and `HAVING` now walks through the same five Chalkline Store orders from
  row filtering to the final report. A short animation traces orders into their groups
  and shows which group passes `HAVING`. SQL Intermediate follows the same
  unmatched order and customer through INNER, LEFT, RIGHT and FULL OUTER JOIN,
  then applies the same reasoning to finding categories without products.
- **Lesson illustrations (2026-11-28, local; not deployed)**: 23 Vietnamese SVG diagrams
  added to 36 lessons across SQL/Python Basic, Intermediate and Advanced. They show row-level
  JOIN matching, fanout, grouping, window frames, transaction outcomes, index key ranges,
  recursion, references/copying, call flow, instance/class attributes, parsing/validation,
  iterator consumption, interfaces and async/cancellation. Each placement includes an alt
  description and prose explaining the diagram; the detailed lesson text remains.
  Source: `scripts/build_lesson_diagrams.py`; output: `frontend/public/images/lessons/`.
  All 23 were rendered with librsvg and text bounds checked. Browser automation could not
  launch in this sandbox, so the raster review is not a browser/mobile screenshot check.
  Content validation, all 589 frontend tests, production build, Premium artifact scan and
  generator lint passed. All 36 image references resolve to valid SVG files. Local frontend
  and backend respond on 5173/8000; the backend source watcher was triggered to clear cached
  lesson content. Select VI to read the illustrated version.
- **Vietnamese lesson expansion (2026-11-28, local; not deployed)**: 18 SQL Basic,
  18 SQL Intermediate and all 63 Python lessons now include an observable learning goal
  and a topic-specific worked scenario, decisions and boundary cases. The existing theory
  remains where useful; this is an expansion, not a replacement of every paragraph.
  SQL Advanced has 31 new file lessons in eight chapters, replacing its theory under the
  same `advanced-NN` progress keys. They are reading-only for now: no new graded activities;
  the existing chapter quiz/practice units remain in their original positions. Advanced
  examples use self-contained values or temporary `demo_` tables, never shared-dataset write
  buttons. Existing quizzes/exercises/answer keys and English lessons are unchanged.
  Checked locally: content validation, lint/type checking, production build and Premium
  artifact check; 70 relevant backend tests passed (one sandbox-dependent skip; the unchanged
  HTTP endpoint test was excluded after hanging in this environment), all 589 frontend
  tests passed. Executed 100 new example blocks on CPython 3.12/PostgreSQL 16 and all 176 SQL
  runnable examples. SQL execution used a disposable PostgreSQL single-user database because
  this sandbox cannot bind server sockets; browser end-to-end checks were not run.
  Authoring guidance: `docs/content-handoff/CONTENT_GUIDE.md`.
- **Data Engineer track, phase 1 (spec 066, live 2026-11-28)**: `#/practice/data-engineer`,
  Junior / Middle / Senior; 65 questions (45 multiple choice, 10 matching, 10 ordering) in
  Vietnamese and English, from the owner's crawl (`.local/imports/crawl/de_track_ideas.jsonl`,
  200 ideas). Source `scripts/de_track_questions.py` → `python3 -I scripts/build_de_track.py`
  → `datasets/de_track/catalog.json` (no answers) + `private/grading/de-track/answers.json`.
  Checked on the server; a first right answer earns XP and 1 chalk; the answer costs 2 chalk.
  Phase 2 (live 2026-11-28): 35 streaming problems (`scripts/de_track_streams.py`): a Python
  function gets the micro-batches in order and returns the output table after each; the build
  runs each reference through the server's driver, checks it against the crawl's example,
  and keeps 3 shown + hidden cases. Graded in the Python sandbox (`/api/de-track/<id>/run`,
  `/grade`); first pass 2/3/5 chalk by level; answer 5 chalk. Build with `python3.12 -I`.
  Spec 066 is to be removed (owner 2026-12-02: "cái cũ tệ"), replaced by spec 067.
- **System Design (spec 067, started 2026-12-03)**: left-rail group (Roadmap, Patterns ▸ 9
  groups, Công cụ ▸ 10 tools, Case tổng hợp, Mock), `#/system/<section>[/<id>]`. Vietnamese
  first; English later. Content `scripts/system_content.py` → `python3 -I
  scripts/build_system.py` (refuses an item missing a required answer field) →
  `datasets/system/catalog.json` + `private/grading/system/answers.json`. `/api/system`,
  `/api/system/<id>/check`: graded on the server, every submit returns the full explanation,
  a first right answer earns XP 10/20/30 + 1 chalk (`sys-quiz`). After the owner's review
  (2026-12-03): Idempotency is a group with 4 subgroups and 7 pattern pages
  (`#/system/pattern/idempotency/<pattern>`), questions by Junior / Middle / Senior; 18
  questions incl. 2 Senior design cases (`kind: "case"`, rubric of 100 points hidden until
  submit, pass at 80). Deployed 2026-12-03 with the UI pass below. 066 not removed yet.
  Editorial standard (owner, 2026-12-03): every question has an `objective`; optional graduated
  `hints`; tags and objective return only with the verdict; nodes carry `sources`. Fast Metadata
  Cleaner rewritten as the benchmark, self-review in `specs/067-system-interview/reviews/`
  (not independently reviewed yet). The other 6 patterns, the mixed questions and the CDC
  case still need the same pass; do not add pattern families before they meet the gate.
  Same day: all 6 patterns, mixed questions and the CDC case rewritten (narrative readings,
  sources, hints, accuracy fixes); identifiers in examples are English (owner). Self-review in
  `reviews/idempotency-rest.md`: Stateful Merger, Transactional Writer, Proxy and the overview are
  REVISE (too few questions; book naming to check). The owner does the independent review.
  Error Management (2026-12-03, **local only, not deployed**): written outside the repo from
  `specs/067-system-interview/authoring-prompt.md`, revision 2 integrated as
  `scripts/system_content_error_management.py` (build loads families from `FAMILY_MODULES`),
  7 pattern pages, 23 questions incl. 1 case, 7 new figures. Self-score 3.83 < 4.2 gate: waits for
  the owner's review in `reviews/error-management.md` before deploy.
  Ingestion (2026-12-03, **local only, not deployed**): same route, written to the build schema
  (no conversion), `scripts/system_content_ingestion.py`, 8 patterns, 26 questions incl. 1 case,
  8 new figures. Self-score 4.01 < 4.2: waits for the owner's review in `reviews/ingestion.md`.
  Data Value (2026-12-03, **local only, not deployed**): `scripts/system_content_data_value.py`,
  10 patterns, 32 questions incl. 1 case, 10 new figures. Self-score 3.97 < 4.2: waits for the
  owner's review in `reviews/data-value.md`.
  Data Flow (2026-12-03, **local only, not deployed**): `scripts/system_content_data_flow.py`,
  8 patterns, 26 questions incl. 1 case, 8 new figures. Self-score 3.94 < 4.2: waits for the
  owner's review in `reviews/data-flow.md`.
  Security (2026-12-04, **local only, not deployed**): `scripts/system_content_security.py`,
  8 patterns, 26 questions incl. 1 case, 8 new figures. Self-score 3.94 < 4.2: waits for the
  owner's review in `reviews/security.md`.
  Storage (2026-12-04, **local only, not deployed**): `scripts/system_content_storage.py`,
  9 patterns, 29 questions incl. 1 case, 9 new figures. Self-score 3.94 < 4.2: waits for the
  owner's review in `reviews/storage.md`.
  Data Quality (2026-12-04, **local only, not deployed**):
  `scripts/system_content_data_quality.py`, 6 patterns, 20 questions incl. 1 case, 6 new
  figures. Self-score 3.89 < 4.2: waits for the owner's review in `reviews/data-quality.md`.
  Observability (2026-12-04, **local only, not deployed**):
  `scripts/system_content_observability.py`, 6 patterns, 20 questions incl. 1 case, 6 new
  figures. Self-score 3.84 < 4.2: waits for the owner's review in `reviews/observability.md`.
  All 9 pattern families now have content locally; 8 of them wait for the owner's review.
  UI pass (2026-12-03, Linear-style brief; owner approved): `#/system/pattern` has two views,
  Overview (an article "Introducing Data Engineering Design Patterns", vi + en, with figures;
  `PatternsOverview.tsx`) and Pattern Library (`#/system/pattern/library`, the 9 families as
  rows; only Idempotency has content). Questions have a `title` (required by the build) and are
  listed with filters (`QuestionList.tsx`); each opens at its own address
  `#/system/pattern/<group>[/<pattern>]/<tab>/<id>`. Cases have a decision map for revisiting
  decisions before submit. Pattern readings use `## ` headings and one `::fig <name>` figure
  each (`readingFigures.tsx`; the build rejects unknown names). Rules from the owner: figure
  labels and code are English in both languages, figures stay terse, and navigation links are
  plain text with hover (no arrow glyphs, no outlined buttons). The book's Chapter 1 traits and
  Chalkline's six-part analysis framework are separate sections; the framework is Chalkline's.
- **Dashboard and chalk (spec 065, live 2026-11-28)**: Home shows streak/XP-level/chalk/solved
  tiles, a year-of-days heatmap and the chalk panel. Chalk is earned on the server (first
  correct interview submit 2/3/5, lesson exercise 1, 5 to start) and opens an interview's
  hidden tests (3) or answer (5); solving opens both. Interview answers are no longer free to
  everyone: sign in and spend chalk, or solve. Tables `reward_events`, `reward_unlocks`.
  Signed in, the bar shows an avatar menu; `#/profile` holds the Skills chart (six areas
  0–99 and an Overall, like a player's attributes: SQL, Python, pandas, PySpark, Data
  modeling, Consistency), the tiles, the year of days and chalk. Modeling answers cost chalk
  too: after changing a modeling exercise run `npx vite-node scripts/modeling-fair.ts` in
  `frontend/` (then Biome format). VI | EN now sits in the top bar for the whole site; level
  tags share one colour scheme (Easy mint, Medium lavender, Hard orange).
- **Interview problems (233)**: every problem has a structured brief (task, each returned
  column, rules) in `datasets/interview_cases/briefs.json`; check with
  `python3 scripts/check_interview_briefs.py`.
- **Any engine** (`backend/sqlstepper/interview_engines.py`): the menu offers PostgreSQL,
  SQLite, pandas and PySpark (since 2026-12-02 the real PySpark client over Spark Connect, served by LakeSail's Sail inside the sandbox; sqlframe before); DuckDB is internal (expected
  rows of the 16 committed problems, query steps). Expected rows are computed once by each
  reference answer (`manage.sh interviews-init` → `.local/interview-pg/expected.json`) and
  apply only while their fingerprint matches. pandas/PySpark answers are LeetCode-shaped:
  `def <problem_name>(<tables>) -> DataFrame`, run in the bwrap sandbox (`df_harness.py`).
- **Premium (spec 063, live 2026-11-27)**: `content/access.yaml` says what is Premium;
  the server answers 402; Premium text is out of the build (`npm run build` fails if any is
  in `dist/`); gift codes (`python -m sqlstepper.premium …`), `#/pricing`, the gate with
  Redeem. Payment is not built yet.
- **Python interviews are functions (2026-11-27, LeetCode-shaped)**: the 35 `pyi-*`
  problems show a typed `def` to fill and three examples; Run (`/api/python-interviews/run`)
  checks the shown cases, Submit (`/grade`) every case, both on the server. The source
  programs in `scripts/python_interviews_source.py` still read stdin and print; the build
  splits each into the function and a hidden driver (`backend/sqlstepper/python_driver.py`)
  and records each case's arguments and result (`private/.../calls.json`). Rebuild with
  `python3.12 -I scripts/build_python_interviews.py`. The Python course keeps stdin.
- Reset sits in the editor's top bar in every workspace (SQL, Python course, interviews).
- **Run vs Submit (2026-11-27, as LeetCode/HackerRank)**: Run checks the example case only
  (server returns `sample_passed`); Submit runs every case. Both show the same case view
  (Case tabs, a one-line reason, your output beside expected, input folded). Hidden tests
  send only `{name, passed, error}` (SQL) / `{case, shown, passed, error}` (Python): their
  data never reaches the browser; the name ("empty table") is the hint (owner agreed).
  The brief's Expected output table never shows run marks.
- **pandas/PySpark suggestions** (`dfCompletions.ts`): signature popup, keyword arguments,
  argument values (`how='left'`), and what a dot is on (variables, groupBy, Series, F, Window).
- **Backups**: Litestream replicates `~/chalkline/.local/accounts.sqlite3` to the private
  Oracle bucket `chalkline-backups` (30 days; `deploy/backup.sh restore` checks a restore);
  deploys do not export a local copy of the accounts database.

- **Original problems from the owner's idea crawl (2026-11-27, live)**: the JSONL of 140 ideas
  (`.local/imports/crawl/`, local only) became 41 SQL, 43 Python and 23 modeling problems, all
  written for Chalkline; 33 ideas were dropped as near-duplicates of the library. Totals: SQL
  233, Python 78, modeling 66.
  - SQL: `scripts/sql_originals_source.py` → `scripts/build_sql_originals.py` →
    `datasets/interview_cases/originals.json` (committed, always loaded, ids `cl-*`) and their
    briefs. The build runs each answer on PostgreSQL (expected rows) and DuckDB/SQLite (must
    agree; 7 answers use PostgreSQL-only INTERVAL/EPOCH and are noted, not failed).
  - Python: `scripts/python_originals_source.py` (reference function, optional brute-force
    `check`, JSON argument cases; a hidden driver is generated), loaded by
    `python_interviews_source.py`; a problem may state its `signature`.
  - Modeling: `scripts/modeling_originals_source.py` (vi/en pairs) →
    `scripts/build_modeling_originals.py` → `frontend/src/learn/modeling/*.json` + cards; the
    vitest grade suite proves each reference passes its own rules.

## Next (in this order)
0. (Done 2026-11-27) More problems from the idea crawl; to add more, extend the three source
   files above and re-run their builds (then `interviews-init` for SQL).
1. Rewrite the 54 problems copied from DataLemur (`dl-*`, `.local/interview-sources/cases.json`)
   as original problems: own wording, tables and data, same patterns. They are never Premium
   until then. Re-run `interviews-init` and the brief check after.
2. Spec 064: payment. VietQR with automatic confirmation (payOS if the owner has a business
   registration, else SePay), orders table, webhook with signature and idempotency, the
   early-supporter offer (390,000đ / 12 months, first 100; the API's `offer.left`).
3. Everything up to `31923fa` is pushed (branch `feat/hosting-oracle`, 2026-11-27).

## Open questions and loose ends
- Done 2026-11-27: the 43 updated modeling files were kept and committed (owner: "Modeling giữ").
- Advanced SQL's chapter quizzes and practices are still legacy/being rewritten. Its 31
  theory replacements are ready locally; the deployed site still has the previous content.

## Gotchas
- Local Postgres needs `CHALKLINE_PG_BIN=/usr/lib/postgresql/16/bin` for `manage.sh`.
- No bubblewrap locally: run the dev server with `CHALKLINE_PYTHON_SANDBOX=rlimit` to try
  pandas/PySpark; the server uses bwrap.
- A new Oracle Customer Secret Key is rejected (403) for ~5 minutes while it propagates;
  Litestream 0.5's restore needs `AWS_REGION` (backup.sh sets it).
- The session cookie is `stepwise_session`. Tests that grade Premium content sign in as the
  shared account (`auth.open_session("admin")`), which always has Premium.
- After changing interview case files or `content/access.yaml`, rebuild: the build split and
  the expected rows both depend on them.
