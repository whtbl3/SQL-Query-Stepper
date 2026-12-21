# Self-review: tool:lakehouse (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/lakehouse/` không được dùng lại.

## Phạm vi

- 13 chủ đề: 3 Basic, 5 Intermediate, 5 Advanced.
- Phủ đủ cột "Link cần phủ": table format là gì, snapshot và time travel, ACID trên object storage,
  partition evolution, compaction và vacuum.
- Mỗi chủ đề có link cho cả Iceberg lẫn Delta khi có trang tương ứng. Branching chỉ có link Iceberg.

## Nguồn

- iceberg.apache.org/docs/latest, cùng các trang spec, rest-catalog-spec, multi-engine-support.
- docs.delta.io: site đã đổi sang dạng `/<trang>/`, link `.html` cũ trả 404.

## Đã đối chiếu với trang gốc

- Delta VACUUM mặc định giữ 7 ngày (trang delta-utility).
- Delta dùng optimistic concurrency (trang concurrency-control).
- Iceberg có hidden partitioning (trang partitioning).
- Delta đổi tên cột cần bật column mapping (trang delta-column-mapping).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/lakehouse/system_content_lakehouse.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Không có mục riêng cho Apache Hudi. Spec chỉ nêu Iceberg và Delta.
2. Câu "chọn format theo engine và catalog hơn là theo tính năng" là nhận định của người viết, không
   trích từ nguồn.
