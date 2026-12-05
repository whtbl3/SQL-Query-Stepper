# Self-review: tool:dbt (self-review, chờ owner review)

Viết lại 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Vì sao viết lại

Bản trước ghi "All URLs tested and accessible", nhưng script tìm ra 9 link 404 (ví dụ `docs/cloud`,
`docs/build/variables`, `reference/resource-configs/tests`). Bản trước còn có hai link
docs.snowflake.com cho chủ đề dbt, cụm từ cấm "linh hoạt", và câu "CI từ giờ xuống phút" không có
nguồn. Phần tóm tắt tiếng Việt trộn nhiều tiếng Anh ("host dbt project trong cloud, lên schedule job").

## Bản mới

- 15 chủ đề: 5 Basic, 6 Intermediate, 4 Advanced. Thêm Sources, Documentation, Unit tests,
  Node selection/dbt build. Gộp Macros với Variables. Bỏ "Performance optimization", vì không có
  trang dbt chính thức tương ứng.
- Mọi link docs.getdbt.com đều có trong https://docs.getdbt.com/sitemap.xml (đọc ngày 2026-12-05).
  Thêm hub.getdbt.com.
- Tóm tắt vi viết câu ngắn. Giữ nguyên thuật ngữ (model, materialization, snapshot) và tên lệnh.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/dbt/system_content_dbt.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. "Unit tests có từ dbt 1.8": đây là kiến thức của người viết, trang unit-tests không được trích
   trong notes. Owner có thể bỏ vế này.
2. Danh sách incremental strategy (append, merge, delete+insert, microbatch) tùy adapter. Tóm tắt
   ghi "ví dụ" nên không khẳng định adapter nào cũng có đủ.
3. 15 chủ đề là mức trần của spec.
