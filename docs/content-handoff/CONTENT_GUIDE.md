# CONTENT_GUIDE — Viết, đóng gói và import bài học Chalkline

Hướng dẫn này khớp với code hiện tại:
- loader và validator: `backend/sqlstepper/content_system.py`
- contract: `backend/sqlstepper/content_contract.py`
- trang học: `frontend/src/learn/UnitPage.tsx`, `frontend/src/content/LessonRenderer.tsx`

Mọi thứ dưới đây đều được kiểm tra tự động khi build. Nội dung sai sẽ bị **từ chối**, không bị bỏ qua lặng lẽ.

Tài liệu đi kèm:
- `EXERCISE_SCHEMA.md`: JSON của Quiz, Exercises và đáp án.
- `DATASET.md`: dữ liệu Chalkline Store và SQL được phép dùng.
- `CURRICULUM.md`: Bài 01–11 và lộ trình.
- `TEMPLATES/`: gói mẫu đầy đủ.

## 1. Một bài học gồm những gì

Một bài học là một thư mục, gồm đúng ba file:

```
content/sql/<level>/<chương>/<thư-mục-bài>/
├── lesson.md        # YAML frontmatter + Markdown lời giảng
├── exercises.json   # bài Thực hành, chỉ SQL; [] nếu không có
└── quizzes.json     # câu hỏi Quiz; [] nếu không có
```

Phần đáp án nằm ngoài `content/`, chỉ server đọc:

```
private/grading/sql/
├── lessons-<từ>-<đến>.json              # đáp án Quiz + bài chọn/ghép
└── exercise-reference-<từ>-<đến>.json   # reference SQL của bài SQL
```

Học viên đi qua bài theo ba bước. Thanh chuyển bước được thay bằng nút ở cuối mỗi bước và nút quay lại ở đầu trang.

1. **Bài học:** đọc lời giảng, chạy các ví dụ `sql runnable`. Cuối trang có nút “Đã đọc bài học, sang quiz”.
2. **Quiz:** lần lượt từng câu trong `quizzes.json`. Mỗi câu có Gợi ý, Trả lời, Thử lại. Có thể “Bỏ qua quiz”.
3. **Thực hành:** chỉ mở khi quiz đã xong hoặc đã bỏ qua. Làm lần lượt từng bài trong `exercises.json`, đúng mới mở bài sau. Làm xong có màn hình hoàn thành kèm “Bài tiếp theo”, “Xem lại bài học”, “Làm lại quiz”.

## 2. `lesson.md`

### 2.1 Frontmatter (YAML, mọi trường đều được kiểm tra)

```yaml
---
schema_version: 1
id: sql-basic-bai-moi                 # ổn định, duy nhất toàn khóa; không dùng basic-NN
title: Tên bài
description: 'Bài 12: …'              # hiện dưới tiêu đề
order: 1                              # thứ tự trong chương (không trùng trong chương)
estimated_minutes: 30
time_breakdown:                       # không bắt buộc; nếu có thì phải cộng đúng estimated_minutes
  reading: 18
  practice: 8
  quiz: 4
dataset_id: sales_orders_v1
tables_used: [products]               # bảng bài nhắc tới; Schema block chỉ được dùng các bảng này
columns_used:                         # không bắt buộc; mỗi cột phải có thật trong dataset
  products: [product_id, unit_price]
replaces_legacy_id: basic-05          # bài legacy được thay (xem mục 5), hoặc null
supersedes_pilot_ids: []              # để []
prerequisites: [sql-basic-group-by-having]   # ID bài phải học trước; bài published không phụ thuộc bài draft
status: draft                         # draft → published khi đã kiểm chứng
---
```

YAML không được dùng anchor/alias (`&`, `*`). JSON và YAML không được có key trùng.

### 2.2 Markdown được phép

- Được dùng: tiêu đề (`#`, `##`, `###`), đoạn văn, **đậm**, *nghiêng*, ~~gạch~~, `code`, danh sách, bảng, trích dẫn `>` (hiển thị thành khung ghi chú), đường kẻ `---`, link (`https://`, `http://`, `mailto:`), ảnh (chỉ đường dẫn tuyệt đối `/…` hoặc `https://`).
- Không được dùng: HTML tự do, trừ ba marker dưới đây.
- Khối code:
  - ` ```sql `: SQL chỉ để đọc.
  - ` ```sql runnable `: có nút “Chạy SQL”, chạy thật trên PostgreSQL; kết quả hiện 5 dòng đầu kèm nút “Xem thêm”.
  - Ngôn ngữ khác hoặc mode khác đều bị từ chối.
- Marker (đứng riêng một dòng, ở cấp ngoài cùng):
  - `<!-- dc:schema tables="products,orders" -->`: bảng mô tả cột của các bảng (phải thuộc `tables_used`).
  - `<!-- dc:exercise id="…" -->`, `<!-- dc:quiz id="…" -->`: đánh dấu thứ tự nếu muốn. Không bắt buộc, vì Thực hành và Quiz luôn lấy theo thứ tự trong `exercises.json` và `quizzes.json`.
- Luật vị trí:
  - Nếu có marker quiz thì nó phải đứng **sau toàn bộ** lý thuyết.
  - Một tiêu đề bắt đầu bằng “Kiểm tra…” đặt ngay trước marker quiz sẽ là chỗ cắt: phần từ đó trở đi không hiện ở bước Bài học.

Nên viết theo khung của Bài 03–11:
1. Mở đầu nối với bài trước.
2. Các mục `## 1. …`, `## 2. …`, mỗi mục có ví dụ `sql runnable` và một đoạn đọc kết quả.
3. `## Kết luận` với vài gạch đầu dòng.
4. `## Nguồn tham khảo` nếu cần.

Ví dụ phải chạy được trên dữ liệu thật (xem `DATASET.md`) và chỉ dùng SQL đã học.

## 3. Chương và curriculum

`content/sql/<level>/<chương>/chapter.yaml`:

```yaml
schema_version: 1
id: sql-chuong-moi          # ổn định, duy nhất
title: Tên chương
description: Mô tả ngắn
order: 4                    # phải bằng order của chương này trong curriculum.yaml
lessons:                    # tên thư mục bài; thứ tự hiển thị lấy từ `order` của từng bài
  - 12-bai-moi
prerequisites: []
```

`content/sql/curriculum.yaml` liệt kê chương của mỗi level:

```yaml
- path: basic/04-chuong-moi
  order: 4
```

Luật:
- Mỗi `lesson.md` phải được một `chapter.yaml` liệt kê.
- Mỗi `chapter.yaml` phải được `curriculum.yaml` liệt kê.
- Không trùng `order` trong cùng cấp.
- Tên thư mục chỉ gồm `a-z 0-9 -`.
- Chương không có bài published nào thì tự ẩn.

Hiện có ba chương Basic:
- `01-du-lieu-database` (Bài 01–03)
- `02-select-where` (hai bài pilot `sql-pilot-select`, `sql-pilot-where`; đừng đụng tới)
- `03-sql-co-ban-cot-loi` (Bài 04–11)

Bài 12+ có thể nối tiếp vào chương 03 (với `order: 9, 10, …`) hoặc mở chương mới `04-…`.

## 4. ID và tiến độ học viên

Tiến độ không được mất. Vì vậy:
- **Không bao giờ đổi** `id` của lesson, exercise, quiz, chapter đã published. Sửa tiêu đề, nội dung, thứ tự hiển thị thì được.
- Bài thay legacy dùng khóa tiến độ của bài legacy: `basic-05/learn`, `basic-05/quiz`, `basic-05/practice`, và một khóa cho mỗi bài tập theo **ID** của nó, ví dụ `basic-05/practice-sql-basic-12-ex-01`. Thêm, bớt hay đổi thứ tự bài tập không làm lệch tiến độ.
  - Với bài đã phát hành, chỉ được thêm bài tập vào **cuối** mảng.
- Quy ước ID đang dùng:
  - `sql-basic-<slug>` cho lesson
  - `sql-basic-<NN>-ex-<MM>` cho bài tập
  - `sql-basic-<NN>-quiz-<MM>` cho quiz
  - `sql-<slug>` cho chương

## 5. Thay thế bài legacy

Khóa Basic cũ có 50 đơn vị `basic-01` … `basic-50` (bài, quiz chương, thực hành chương). Một bài file-based có `replaces_legacy_id: basic-XX` sẽ thay đúng vị trí đó trong mục lục và kế thừa tiến độ của nó.

Luật (code kiểm tra):
- Mỗi `basic-XX` chỉ được một bài thay.
- Phải cùng level.
- Giá trị phải nằm trong `basic-01` … `basic-50`.

Ánh xạ **theo chủ đề**, không theo số thứ tự: Bài 05 thay `basic-06`, Bài 11 thay `basic-41`. Bảng đầy đủ và các ID legacy còn trống nằm trong `CURRICULUM.md`.

Bài không có `replaces_legacy_id` (để `null`) sẽ được nối vào sau mục lục legacy của level.

## 6. Đóng gói để import

Gói import là một ZIP có cấu trúc **giống hệt repo** (xem `TEMPLATES/package/`):

```
README_IMPORT.md                    # bài nào, thay legacy nào, còn gì chưa kiểm chứng
IMPORT_MANIFEST.json                # danh sách bài, ánh xạ legacy, file
content/sql/basic/<chương>/chapter.yaml              # chương mới hoặc chương cần thêm bài
content/sql/basic/<chương>/<bài>/lesson.md
content/sql/basic/<chương>/<bài>/exercises.json
content/sql/basic/<chương>/<bài>/quizzes.json
content/sql/curriculum.chapter-entry.yaml            # chỉ entry cần merge, không phải cả file
private/grading/sql/lessons-<từ>-<đến>.json
private/grading/sql/exercise-reference-<từ>-<đến>.json
```

Không đưa vào gói:
- credentials, file `.env`, dữ liệu học viên
- bất kỳ file nào của Bài 01–11
- bản sao của `curriculum.yaml` hay `chapter.yaml` đang có, khi chỉ cần thêm một dòng

## 7. Các bước import (người hoặc coding agent làm trong repo)

1. Đọc `README_IMPORT.md` và `IMPORT_MANIFEST.json`. Chạy `git status`. Không ghi đè thay đổi chưa commit.
2. Chép các thư mục bài vào `content/sql/basic/...`. Với chương đã có, chỉ **thêm** tên thư mục bài vào `lessons:` của `chapter.yaml`. Với chương mới, chép `chapter.yaml` rồi **merge** entry từ `curriculum.chapter-entry.yaml` vào `content/sql/curriculum.yaml`. Không thay cả file.
3. Chép `lessons-*.json` và `exercise-reference-*.json` vào `private/grading/sql/`. Server tự nhận, không cần sửa code.
4. Giữ `status: draft`, rồi kiểm tra (từ thư mục `app/`):
   ```bash
   make content-validate                           # contract, ID, legacy, prerequisites, Markdown
   cd backend && uv run pytest -q tests/test_content_system.py tests/test_quiz_grading.py tests/test_quiz_types.py
   CHALKLINE_TEST_POSTGRES=1 uv run pytest -q tests/test_exercise_grading.py   # reference SQL chạy thật
   cd ../frontend && npm run build
   ```
5. Xem trước bản nháp: `make dev`, mở `http://localhost:5173/#/preview/lesson/<lesson-id>/learn` (rồi `/quiz`, `/practice`). Bản xem trước chấm bằng đáp án private nhưng **không lưu tiến độ**.
6. Khi mọi câu đều chấm đúng bằng chính đáp án của nó, đổi `status: published`, build lại rồi chạy test e2e:
   ```bash
   npm run build -- --mode e2e && npx playwright test
   ```

Server từ chối chấm, với `GRADING_DATA_INVALID`, nếu:
- key thiếu hoặc thừa so với các hoạt động trong bài
- dạng đáp án không khớp `type` (ví dụ `multiple_select` mà dùng `correct_option_id`)
- `correct_matches` thiếu một mục cột trái

## 8. Thay nội dung một bài đã có

- **Chỉ sửa lời giảng hoặc câu chữ:** sửa `lesson.md`, `exercises.json`, `quizzes.json`, giữ nguyên mọi `id`, `order`, `replaces_legacy_id` và các file đáp án.
- **Đổi đáp án:** sửa trong `private/grading/sql/…` tương ứng. Không bao giờ đưa đáp án vào file public.
- **Thêm bài tập vào bài đã published:** thêm vào **cuối** `exercises.json`, rồi thêm reference SQL của nó.
