# TEMPLATES — Gói mẫu để tạo bài mới

`package/` là một gói import **hoàn chỉnh và hợp lệ**. Nó có cùng cấu trúc thư mục với repo, chứa một bài mẫu (Bài 12, `sql-basic-bai-moi`) dùng đủ bốn dạng bài tập:

| File | Nội dung |
| --- | --- |
| `package/README_IMPORT.md` | Mẫu README đi kèm mỗi gói: phạm vi, ánh xạ legacy, cách import, những gì chưa kiểm chứng |
| `package/IMPORT_MANIFEST.json` | Danh sách bài trong gói, legacy được thay, đường dẫn file |
| `package/content/sql/curriculum.chapter-entry.yaml` | Entry cần **merge** vào `content/sql/curriculum.yaml` (chỉ khi mở chương mới) |
| `package/content/sql/basic/04-chuong-moi/chapter.yaml` | Manifest chương mới |
| `package/content/sql/basic/04-chuong-moi/12-bai-moi/lesson.md` | Frontmatter đầy đủ + mọi khối Markdown được phép (`sql runnable`, `dc:schema`, bảng, ghi chú) |
| `.../12-bai-moi/quizzes.json` | 5 câu: single choice, true/false, multiple select, predict output, matching (có hints) |
| `.../12-bai-moi/exercises.json` | Thực hành: chỉ bài SQL coding (câu chọn/ghép thuộc Quiz) |
| `package/private/grading/sql/lessons-12-12.json` | Đáp án private của 5 câu Quiz + 3 bài chọn/ghép |
| `package/private/grading/sql/exercise-reference-12-12.json` | Reference SQL của bài SQL |

Gói mẫu được kiểm tra tự động bằng `backend/tests/test_content_handoff.py`:
- ghép vào bản sao của nội dung thật, rồi chạy qua đúng bộ validator khi build;
- mọi đáp án khớp với dạng câu hỏi;
- mọi câu chấm **đúng** bằng chính đáp án của nó;
- reference SQL chạy đúng trên PostgreSQL.

Gói này cũng được import tạm để chạy test trình duyệt `frontend/e2e/four-types.spec.ts` (bốn dạng: hiển thị, nộp, chấm, thử lại, lưu tiến độ).

## Cách dùng để tạo gói Bài 12+

1. Chép `package/` thành gói mới. Đổi tên thư mục chương và thư mục bài theo nội dung thật (ví dụ `03-sql-co-ban-cot-loi/12-bieu-thuc-so-hoc`, nếu nối vào chương đã có).
2. Thay mọi ID mẫu: `sql-basic-bai-moi`, `sql-basic-12-ex-0N`, `sql-basic-12-quiz-0N`, `sql-chuong-moi`. Đổi `order`, `replaces_legacy_id`, `prerequisites` cho đúng (xem `CURRICULUM.md`).
3. Viết `lesson.md`, `quizzes.json`, `exercises.json`. Mỗi câu Quiz phải có một key trong `lessons-…json`; mỗi bài SQL phải có một reference trong `exercise-reference-…json` (xem `EXERCISE_SCHEMA.md`).
4. Nếu nối vào chương đã có: bỏ `chapter.yaml` và `curriculum.chapter-entry.yaml` khỏi gói, ghi trong `README_IMPORT.md` dòng cần thêm vào `lessons:` của chương đó.
5. Cập nhật `IMPORT_MANIFEST.json` và `README_IMPORT.md`. Giữ `status: draft` cho tới khi đã kiểm chứng trong repo.
6. ZIP thư mục gói, giữ nguyên đường dẫn tương đối (`content/…`, `private/…` ở gốc ZIP).
