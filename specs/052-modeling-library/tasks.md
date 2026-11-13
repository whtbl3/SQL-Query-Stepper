# Tasks 052

- [x] T1: Dịch 43 bài (`_imports/leetdata-modeling/vi/`); `scripts/check_leetdata_vi.py` (key, `code`, tên snake_case, cấu trúc markdown) đạt 43/43; `scripts/import_leetdata_modeling.py` sinh `frontend/src/learn/modeling/*.json` và thẻ trong `practice-data.json`.
- [x] T2: Router `#/practice/modeling/<slug>` + test.
- [x] T3: `modeling/grade.ts` + test: schema mẫu của cả 43 bài đạt mọi tiêu chí tự động; bảng nháp rỗng không đạt gì.
- [x] T4: Trang bài (`ModelingExercise.tsx`), bảng nháp có PK/FK lưu theo bài, báo cáo chấm, gợi ý mở dần, lời giải gập.
- [x] T5: e2e Practice cập nhật; ảnh desktop 1440 và mobile 390 không tràn ngang.

- [x] T6: Thay bảng nháp form bằng sơ đồ ER (React Flow); e2e thêm bảng, thêm cột, PK, kéo nối FK, chấm, tải lại giữ bản nháp.

## Ghi chú

- Bộ chấm chỉ giữ yêu cầu mà chính schema mẫu đáp ứng (dữ liệu gốc có 2 concept trỏ tới cột không có trong schema mẫu: `alerts.alert_rule_id`, `order_items.ordered_at`).
- Khóa chính: chấp nhận PK, hoặc khóa ghép không đánh dấu (2 FK; hoặc 1 FK + cột DATE/TIMESTAMP như satellite).
- Kiểm tra "bảng đứng riêng" chỉ áp dụng khi schema mẫu của bài không có bảng đứng riêng.

## Bằng chứng (2026-11-12)

- `tsc --noEmit`: ok. `vitest run`: 47 file, 331 test đạt. `playwright test e2e/practice.spec.ts`: 3/3 đạt.
- Backend `pytest -q`: 1428 đạt, 717 skip.
- `make check` KHÔNG xanh vì lỗi có sẵn ngoài phạm vi: ruff ở backend (9 lỗi trong file backend đang sửa dở), biome ci ở `dist-e2e/`, `public/datacravio/`, `CoursePage.tsx`, `vite.config.ts`… Các file của spec này qua biome và ruff.

## Bằng chứng (2026-11-12, sơ đồ ER)

- `tsc --noEmit` ok; `vitest run` 331/331; `playwright test e2e/practice.spec.ts` 3/3 (có kéo nối bằng chuột).
- Chunk `ModelingExercise` 70 KB gzip, chỉ tải khi mở bài.

## Làm lại giao diện sơ đồ (2026-11-12, theo góp ý)

- Lỗi "chỉ thêm được 1 cột": ô thêm cột chỉ nhận Enter, gõ xong bấm ra ngoài thì mất im lặng. Giờ có nút "Thêm", ô giữ mở để thêm cột tiếp, bảng mới tự focus ô tên rồi ô cột (focus bằng ref vì React Flow ẩn node đến khi đo xong).
- Kiểu drawSQL/dbdiagram: thẻ trắng có dải màu mảnh bên trái, nhãn chữ PK/FK, kiểu dữ liệu nhạt bên phải, menu "⋯" (Đổi tên, Thêm cột, Xóa bảng), nút chữ trên thanh công cụ với một nút chính "Kiểm tra theo đề", trạng thái rỗng có nút "Thêm bảng đầu tiên", nút "Bỏ nối" trên đường nối đang chọn, kết quả chấm là chip ở góc canvas.
- Bằng chứng: `tsc` ok; `vitest` 331/331; `playwright e2e/practice.spec.ts` 3/3.

## Workspace như bài SQL, dark theme (2026-11-12, theo góp ý)

- Trang bài là một khung như bài SQL: thanh trên (tên bài, độ khó, công cụ sơ đồ), đề bên trái (Bối cảnh, Ràng buộc, Gợi ý 1..n và Lời giải gập), sơ đồ bên phải, dưới là thanh Check và khung Results.
- Kiểu dữ liệu: bộ chọn riêng với icon như Sandbox (# số, A chuỗi, lịch cho date, đồng hồ cho timestamp, 1|0 boolean).
- PK/FK: nhãn như bảng schema ở bài SQL; PK bấm nhãn (hoặc bật khi thêm cột); FK kéo chấm hoặc bấm tên cột → "FK → bảng.cột". Chú thích ở thanh Check.
- Menu bảng chỉ còn Rename, Delete table. Chữ trên công cụ bằng tiếng Anh (Add table, Auto layout, Check, Results…), nội dung bài và thông báo giữ tiếng Việt.
- Màu theo token theme (`--color-surface`, `--color-line`, `--color-accent`…): chạy cả light và dark.
- Bằng chứng: `tsc` ok; `vitest` 331/331; `playwright e2e/practice.spec.ts` 3/3; ảnh light/dark đã xem.

## Rộng như bài SQL, hàng "+", EN/VI (2026-11-12, theo góp ý)

- Trang rộng toàn màn hình (lề 16–48px) với breadcrumb "Thiết kế dữ liệu / <chủ đề>" và tiêu đề, như trang bài SQL.
- Đề dùng đúng kiểu của bài SQL (`exercise-instructions`, `exercise-label`, `exercise-hints`); có công tắc VI/EN (nhớ trong trình duyệt). Importer ghi thêm khối `en` (đề gốc của LeetData) vào mỗi bài; `practice-data.json` không đổi.
- Thẻ bảng: bỏ menu, chỉ còn nút ✕ xóa bảng; bấm tên để đổi tên. Hàng cuối kiểu bảng tính: "+ | tên cột | kiểu | PK | FK", Enter là thêm, không còn nút Add. FK chọn ngay ở hàng "+" (danh sách các cột PK) hoặc kéo chấm.
- Bằng chứng: `tsc` ok; `vitest` 331/331; `playwright e2e/practice.spec.ts` 3/3; ảnh 1920px dark/light và EN đã xem.
