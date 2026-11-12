# EXERCISE_SCHEMA — Cấu trúc JSON của Quiz, Exercises và đáp án private

Nguồn chuẩn (authority) là code, tài liệu này mô tả đúng code hiện tại:

| Phần | File trong repo |
| --- | --- |
| Contract công khai (validate khi build) | `backend/sqlstepper/content_contract.py` → JSON Schema sinh ra ở `content/schemas/quizzes.schema.json`, `content/schemas/exercises.schema.json` |
| Đáp án Quiz + bài tập chọn/ghép (private) | `backend/sqlstepper/quiz_grading.py` (`PrivateAnswer`, `PrivateKeys`) |
| Đáp án bài tập SQL (private) | `backend/sqlstepper/exercise_grading.py` (`Reference`, `ReferenceFile`) |

Mọi object đều **strict**: không có trường lạ, đúng kiểu (`schema_version` là số nguyên `1`, không phải chuỗi). Mọi `id` khớp regex `^[a-z][a-z0-9_-]*$` và **duy nhất toàn bộ khóa học** (lesson, exercise, quiz dùng chung một không gian ID). Không dùng ID dạng `basic-NN` (dành cho bài legacy).

## 1. Bốn dạng bài tập

| Dạng | Ở đâu | `type` | Cách làm của học viên | Đáp án private |
| --- | --- | --- | --- | --- |
| Single Choice | chỉ `quizzes.json` | `multiple_choice` (quiz còn có `true_false`, `predict_sql_output`, `find_sql_error`) | chọn 1 (radio) | `correct_option_id` |
| Multiple Select | chỉ `quizzes.json` | `multiple_select` | chọn nhiều (checkbox) | `correct_option_ids` |
| Matching | chỉ `quizzes.json` | `matching` | cột trái cố định, kéo/sắp cột phải cho khớp | `correct_matches` |
| SQL Coding | chỉ `exercises.json` | `sql_read_only` | viết SQL, Chạy SQL / Nộp bài | `reference_sql` (file reference) |

Một bài học kết hợp được nhiều dạng:
- **Quiz** (`quizzes.json`) trộn được single choice, true/false, predict output, find error, multiple select và matching.
- **Thực hành** (`exercises.json`) chỉ gồm bài SQL, làm theo đúng thứ tự trong mảng.

**Quy tắc: Thực hành chỉ gồm bài SQL.** Câu chọn một, chọn nhiều và ghép cặp chỉ đặt trong Quiz. Không chép câu Quiz sang Thực hành. Test trong repo từ chối `exercises.json` có bài không phải SQL.

Mọi dạng đều có: Gợi ý (`hints`, mở từng cái), Nộp bài, phản hồi đúng/sai từ server, Thử lại, và giải thích khi đúng.

## 2. `quizzes.json`

```json
{
  "schema_version": 1,
  "quizzes": [ Quiz, ... ]
}
```

Quiz:

| Trường | Bắt buộc | Kiểu | Ghi chú |
| --- | --- | --- | --- |
| `id` | có | Id | ví dụ `sql-basic-12-quiz-01` |
| `type` | có | `multiple_choice` \| `multiple_select` \| `true_false` \| `predict_sql_output` \| `find_sql_error` \| `matching` | |
| `prompt` | có | chuỗi không rỗng | câu hỏi |
| `sql` | với `predict_sql_output`, `find_sql_error` | chuỗi \| null | hiển thị như khối code |
| `options` | mọi dạng trừ matching | mảng `{id, text}`, ≥ 2, id không trùng | matching phải để `[]` hoặc bỏ trường |
| `left`, `right` | chỉ matching | mảng `{id, text}` | `left` ≥ 2 mục; `right` có ít nhất bằng `left` (thừa = mục gây nhiễu, hiển thị “Không dùng”); không trùng id giữa hai cột |
| `hints` | không | mảng chuỗi | mặc định `[]`; không được chứa đáp án |
| `feedback` | có | `{"mode": "server", "pending_message": "…"}` | |

Ràng buộc thêm:
- `true_false` phải có đúng hai option id `true` và `false`.
- Không dạng nào khác matching được có `left`/`right`.

Ví dụ hợp lệ cho từng dạng: `TEMPLATES/package/content/sql/basic/04-chuong-moi/12-bai-moi/quizzes.json` (có đủ single choice, true/false, multiple select, predict output, matching).

## 3. `exercises.json`

```json
{
  "schema_version": 1,
  "exercises": [ SqlExercise | ChoiceExercise, ... ]
}
```

Thứ tự trong mảng chính là thứ tự học viên làm. **Tiến độ được lưu theo vị trí** (`<legacy-id>/practice-1`, `practice-2`, …), nên với bài đã phát hành chỉ được **thêm vào cuối**, không chèn hay đổi thứ tự.

### 3.1 SqlExercise (giữ nguyên như Bài 03–11)

| Trường | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | Id | `sql-basic-12-ex-01` |
| `type` | `sql_read_only` | (`sql_workspace` có trong contract nhưng chưa dùng trong bài nào; hãy dùng `sql_read_only`) |
| `title` | chuỗi | |
| `instructions` | chuỗi | dòng `Bối cảnh: …` và `Nhiệm vụ: …` (xuống dòng bằng `\n`) được hiển thị thành nhãn |
| `difficulty` | `easy` \| `medium` \| `hard` | |
| `dataset_id` | `sales_orders_v1` | |
| `allowed_tables` | mảng tên bảng | bảng runner cho chạy; phải nằm trong dataset |
| `starter_code` | chuỗi | chạy được, nhưng **không** phải đáp án |
| `hints` | mảng chuỗi | |
| `validation` | `{"mode": "result"}` | |

### 3.2 ChoiceExercise (không dùng)

Loader vẫn đọc được dạng này, nhưng theo quy tắc ở mục 1 nó **không được dùng** trong nội dung: câu chọn/ghép đặt trong `quizzes.json`.

| Trường | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | Id | |
| `type` | `multiple_choice` \| `multiple_select` \| `matching` | |
| `title` | chuỗi | |
| `prompt` | chuỗi | |
| `difficulty` | `easy` \| `medium` \| `hard` | |
| `sql` | chuỗi \| null | không bắt buộc |
| `options` / `left`, `right` | như Quiz | |
| `hints` | mảng chuỗi | **bắt buộc** (có thể `[]`) |

Không có `feedback`, `dataset_id`, `allowed_tables`, `validation` ở bài chọn/ghép. Đáp án nằm trong file key Quiz của bài (mục 4).

Ví dụ hợp lệ cho Thực hành: `TEMPLATES/package/content/sql/basic/04-chuong-moi/12-bai-moi/exercises.json` (chỉ bài SQL).

## 4. Đáp án private của Quiz và bài chọn/ghép

File: `private/grading/sql/lessons-<từ>-<đến>.json`, ví dụ `lessons-12-15.json`. Server tự đọc mọi file `lessons-*.json` (cùng `chapter-01.json`) trong thư mục đó, không cần sửa code. Một lesson chỉ được xuất hiện trong **một** file.

```json
{
  "schema_version": 1,
  "dataset_id": "sales_orders_v1",
  "dataset_revision": 1,
  "purpose": "Server-side keys …; do not ship in frontend",
  "lessons": {
    "<lesson_id>": {
      "<activity_id>": PrivateAnswer
    }
  }
}
```

`lessons[lesson_id]` phải có **đúng** một key cho mỗi câu Quiz và mỗi bài chọn/ghép trong `exercises.json` của bài đó: không thiếu, không thừa. Bài SQL **không** có key ở đây. Nếu sai, server trả lỗi `GRADING_DATA_INVALID` và không chấm.

PrivateAnswer có đúng **một** trong ba trường đáp án, hợp với `type`:

| `type` | Trường đáp án | Luật |
| --- | --- | --- |
| `multiple_choice`, `true_false`, `predict_sql_output`, `find_sql_error` | `"correct_option_id": "b"` | phải là một option id |
| `multiple_select` | `"correct_option_ids": ["a", "c"]` | ≥ 1, không trùng, đều là option id |
| `matching` | `"correct_matches": {"<left id>": "<right id>", …}` | đủ mọi left id; giá trị là right id |

Trường chung:
- `explanation` (bắt buộc): lời giải thích, hiện khi học viên làm **đúng**.
- `wrong_option_reasons` (không bắt buộc, **chỉ single choice**): `{option_id: lý do}`. Nếu có thì phải đủ **mọi** option sai, không rỗng.

Phản hồi của server (không lộ đáp án trước khi nộp):

| Dạng | Đúng | Sai |
| --- | --- | --- |
| Single choice | `explanation` | lý do của option đã chọn (nếu có) + `explanation` (giữ nguyên hành vi Bài 01–11) |
| Multiple select | `explanation` | “Bạn chọn đúng X/Y đáp án [và có Z lựa chọn không đúng]. Thử chọn lại.” (không kèm `explanation`) |
| Matching | `explanation` | “Đúng X/Y cặp. Xem lại các cặp chưa khớp rồi thử lại.” (không nói cặp nào) |

Điểm Quiz tính theo **lần trả lời đầu** của mỗi câu. “Thử lại” để học, không cộng điểm.

## 5. Đáp án private của bài SQL

File: `private/grading/sql/exercise-reference-<từ>-<đến>.json`. Server đọc mọi file `exercise-reference*.json`. Mỗi exercise id chỉ có trong một file.

```json
{
  "schema_version": 1,
  "dataset_id": "sales_orders_v1",
  "dataset_revision": 1,
  "purpose": "Server-side reference SQL for grading; …",
  "exercises": {
    "<exercise_id>": {
      "lesson_id": "<lesson_id>",
      "reference_sql": "SELECT …;",
      "expected_columns": ["col_a", "col_b"],
      "order_sensitive": false,
      "expected_output": {
        "mode": "execute_reference_sql",
        "dataset_id": "sales_orders_v1",
        "dataset_revision": 1,
        "verify_seed_checksum_before_grading": true,
        "columns": ["col_a", "col_b"],
        "compare_rows": "multiset"
      },
      "note": "…"
    }
  }
}
```

Luật bắt buộc, code kiểm tra:
- `expected_output.columns` == `expected_columns`.
- `compare_rows` là `"ordered"` khi `order_sensitive: true`, ngược lại là `"multiset"`.
- `dataset_id`/`dataset_revision` khớp với đầu file.
- `lesson_id` là bài chứa exercise.

Cách chấm: server chạy `reference_sql` trên PostgreSQL đã seed, rồi so với câu SQL của học viên theo thứ tự này:
1. tên và thứ tự cột
2. số dòng
3. nội dung các dòng (theo multiset, hoặc đúng thứ tự nếu `ordered`)

Không chép tay kết quả mong đợi. Phần “Kết quả mong đợi” mà học viên thấy cũng do server tạo từ `reference_sql`: tối đa 50 dòng đầu, kèm tổng số dòng.

`reference_sql` chỉ được dùng SQL trong allowlist (xem `DATASET.md`) và chỉ các bảng trong `allowed_tables` của bài.

## 6. Không bao giờ

- Đặt `correct_*`, `explanation`, `wrong_option_reasons`, `reference_sql` vào `quizzes.json`/`exercises.json`: contract strict sẽ báo lỗi, và đáp án sẽ lộ ra trình duyệt.
- Viết `hints` chứa nguyên đáp án.
- Đổi `id` của hoạt động đã phát hành: làm mất tiến độ của học viên.
