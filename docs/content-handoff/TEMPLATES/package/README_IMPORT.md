# Gói import: Bài 12 (mẫu)

> Đây là README mẫu. Gói thật phải ghi đúng bài, ánh xạ và tình trạng kiểm chứng của nó.

## Phạm vi

- 1 bài mới: Bài 12 `sql-basic-bai-moi` (“Tên bài mới”), trong chương mới `sql-chuong-moi` (`basic/04-chuong-moi`, order 4).
- Thay legacy `basic-05` (“Biểu thức và alias trong SELECT”) theo chủ đề, không theo số thứ tự.
- 5 câu Quiz (single choice, true/false, multiple select, predict output, matching), 4 bài Thực hành (1 SQL, 1 single choice, 1 multiple select, 1 matching).
- Không đụng tới Bài 01–11, seed hay tiến độ học viên. Không có credentials.

## Các bước import

1. Đọc `IMPORT_MANIFEST.json`, chạy `git status`. Không ghi đè thay đổi chưa commit.
2. Chép `content/sql/basic/04-chuong-moi/` vào repo.
3. Merge `content/sql/curriculum.chapter-entry.yaml` vào `content/sql/curriculum.yaml` → `levels[basic].chapters`. Không thay cả file.
4. Chép hai file trong `private/grading/sql/` vào `private/grading/sql/` của repo. Server tự đọc `lessons-*.json` và `exercise-reference*.json`.
5. Kiểm tra: `make content-validate`; backend tests; `CHALKLINE_TEST_POSTGRES=1 uv run pytest -q tests/test_exercise_grading.py`; `npm run build`.
6. Xem trước: `make dev` → `http://localhost:5173/#/preview/lesson/sql-basic-bai-moi/learn`, `/quiz`, `/practice`.
7. Khi đã kiểm chứng, đổi `status: published` trong `lesson.md`, build lại, chạy e2e.

## Tình trạng kiểm chứng

Ghi rõ những gì đã chạy (validator, reference SQL trên PostgreSQL, trình duyệt) và những gì chưa. Không ghi “đã kiểm thử” nếu chưa chạy trong repo thật.
