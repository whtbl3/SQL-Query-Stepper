# Self-review: tool:warehouse (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/warehouse/` không được dùng lại.

## Phạm vi

- 13 chủ đề: 3 Basic, 5 Intermediate, 5 Advanced.
- Phủ đủ cột "Link cần phủ": tách storage và compute, clustering và partitioning, pricing model,
  materialized view.

## Đã đối chiếu số liệu với trang gốc (ngày 2026-12-05)

Các con số này có thể đổi theo thời gian.

- Micro-partition 50–500 MB trước nén (trang micropartitions).
- Snowflake tính tiền theo giây, tối thiểu 60 giây mỗi lần bật (trang cost-understanding-compute).
- Auto-suspend bật mặc định (trang warehouses-overview).
- Result cache 24 giờ ở cả Snowflake (persisted results) và BigQuery (cached results, "approximately").
- Time Travel: Snowflake mặc định 1 ngày, Enterprise tối đa 90 ngày; BigQuery mặc định 7 ngày.
- BigQuery on-demand tính theo TiB, 1 TiB đầu mỗi tháng miễn phí (trang pricing).
- BigQuery có "maximum bytes billed" (trang best-practices-costs).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/warehouse/system_content_warehouse.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Hai URL `ui-snowsight-activity` và `ui-query-profile` của Snowflake trả về cùng một trang
   ("Monitor query activity with Query History"). Bài chỉ dùng URL đầu.
2. Không có Redshift hay Databricks SQL, vì spec chỉ nêu Snowflake và BigQuery.
