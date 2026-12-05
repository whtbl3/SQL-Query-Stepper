# Self-review: tool:quality (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/quality/` không được dùng lại.

## Phạm vi

- 14 chủ đề: 3 Basic, 5 Intermediate, 6 Advanced.
- Phủ đủ cột "Link cần phủ": dbt tests, Great Expectations, data contract, freshness và volume check.
- Bài nhóm nhắc tới nhóm pattern Data Quality đã có (Audit-Write-Audit-Publish), không giải thích
  lại pattern đó.

## Nguồn

- docs.getdbt.com, docs.greatexpectations.io (GX Core 1.25), docs.soda.io, ODCS (bitol-io),
  iceberg.apache.org.
- Không dùng trang `reference/learn/terms/expectation`, vì đó là tài liệu GX 0.18 đã ngừng duy trì.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/quality/system_content_quality.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Ba mục dùng link Soda, một sản phẩm thương mại có bản Soda Core mã nguồn mở. Nếu owner không
   muốn nhắc tên sản phẩm, có thể thay bằng tài liệu GX.
2. Có hai link GitHub: repo dbt-expectations và repo ODCS. Spec cho phép tài liệu của chính đội phát
   triển, nên hai link này được giữ.
