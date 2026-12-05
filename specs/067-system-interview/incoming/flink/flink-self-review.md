# Self-review: tool:flink (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/flink/` không được dùng lại.

- 13 chủ đề: 3 Basic, 5 Intermediate, 5 Advanced. Phủ đủ cột "Link cần phủ": event time và
  watermark, window, state và checkpoint, exactly-once sink.
- Link dùng tài liệu release-2.3. Ngày 2026-12-05, flink-docs-stable trỏ tới bản này. Đường dẫn trang
  lấy từ menu của chính site. Một link blog chính thức trên flink.apache.org (2018) giải thích
  two-phase commit. Bài viết cho phiên bản cũ, nhưng khái niệm vẫn đúng. Owner có thể bỏ nếu chỉ
  muốn giữ tài liệu của phiên bản hiện tại.
- Đã đối chiếu với trang gốc:
  - Kafka sink `EXACTLY_ONCE` ghi trong transaction và commit theo checkpoint; consumer phải đọc
    `read_committed` (trang Kafka connector);
  - ForSt / disaggregated state (trang disaggregated_state);
  - Adaptive Scheduler đổi parallelism lúc chạy (trang elastic_scaling).
- Anchor `#fault-tolerance` có thật trong trang Kafka connector.

Kiểm tra máy: `python3 scripts/check_system_unit.py specs/067-system-interview/incoming/flink/system_content_flink.py`
(không `--offline`) → dòng cuối: `ok`.
