# Self-review: tool:spark (self-review, chờ owner review)

Viết lại 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Vì sao viết lại

- Script tìm ra 2 link trùng.
- Câu "nhanh hơn 100x so với serial" không có nguồn.
- Bài nhóm chỉ khoảng 30 từ, dưới mức 50–100 từ của spec.
- Tóm tắt quá cụt ("Transformation lazy. Action execute DAG.").

## Bản mới

- 14 chủ đề: 4 Basic, 5 Intermediate, 5 Advanced.
- Mọi link thuộc spark.apache.org bản latest. Ngày 2026-12-05, trang này hiện Spark 4.3.0.
- Đã kiểm tra năm anchor (`#shuffle-operations`, `#rdd-persistence`, `#adaptive-query-execution`,
  `#memory-management-overview`, `#dynamic-resource-allocation`, `#caching-data`) có thật trong
  trang.
- Đã đối chiếu với trang gốc: AQE bật mặc định từ Spark 3.2.0; ngưỡng mặc định của
  `spark.sql.autoBroadcastJoinThreshold` là 10 MB (trang sql-performance-tuning).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/spark/system_content_spark.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Ba link cùng trỏ vào `rdd-programming-guide.html`, nhưng mỗi link tới một anchor khác nhau, nên
   script không tính là trùng. Owner có thể muốn chỉ giữ một.
2. Link "latest" sẽ đổi theo phiên bản Spark.
