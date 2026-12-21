# Self-review: tool:kafka (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/kafka/` không được dùng lại.

- 14 chủ đề: 4 Basic, 5 Intermediate, 5 Advanced. Phủ đủ cột "Link cần phủ": topic, partition,
  offset, consumer group, delivery semantics, retention và compaction, schema registry.
- Link Apache Kafka dùng tài liệu bản 4.4 (`/44/`), vì ngày 2026-12-05
  kafka.apache.org/documentation/ chuyển hướng tới đó. Danh sách trang lấy từ
  kafka.apache.org/sitemap.xml. Anchor trong trang design đã đối chiếu với id thật của heading.
- Đã đối chiếu với trang gốc:
  - idempotence bật mặc định nếu không có cấu hình xung đột (trang producer-configs);
  - `cleanup.policy` mặc định là delete, còn compact giữ giá trị mới nhất mỗi key (trang topic-configs);
  - KIP-848 GA từ 4.0 (trang consumer-rebalance-protocol);
  - muốn lên KRaft phải đi qua bản cầu nối 3.9 (trang kraft).
- Schema Registry không thuộc Apache Kafka, nên trỏ sang docs.confluent.io (đội phát triển gốc
  của Kafka). Owner có thể muốn thêm Apicurio Registry làm lựa chọn mã nguồn mở.

Kiểm tra máy: `python3 scripts/check_system_unit.py specs/067-system-interview/incoming/kafka/system_content_kafka.py`
(không `--offline`) → dòng cuối: `ok`.
