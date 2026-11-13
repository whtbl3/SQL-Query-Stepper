# Plan 052

- Dữ liệu: `scripts/import_leetdata_modeling.py` ghép bản crawl + bản dịch → `frontend/src/learn/modeling/<slug>.json` (bỏ `expectedSchema` vì trùng `referenceSchema`) và mục `modeling` trong `practice-data.json` (thẻ: slug, title, level, topic, tags, summary, points?). Script kiểm tra mọi chuỗi đều được dịch và mọi `` `code` `` / tên bảng giữ nguyên.
- Chi tiết bài tải lười bằng `import.meta.glob`, trang thư viện không phải chờ.
- Router: `{ name: "practice", area, item? }`, `#/practice/modeling/<slug>`.
- `learn/modeling/grade.ts`: hàm thuần chấm schema theo `validationRules` (vitest, gồm vòng lặp 43 bài với schema mẫu).
- `learn/ModelingExercise.tsx`: trang bài + `Markdown` khối nhỏ dùng lại `Inline`; `SchemaBuilder` thay `SchemaPad`.
- CSS trong `practice.css`, theo token hiện có.
