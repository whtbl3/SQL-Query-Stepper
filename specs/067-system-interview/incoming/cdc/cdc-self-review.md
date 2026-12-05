# Self-review: tool:cdc (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/cdc/` không được dùng lại.

## Phạm vi

- 13 chủ đề: 3 Basic, 6 Intermediate, 4 Advanced.
- Phủ đủ cột "Link cần phủ": log-based CDC, snapshot ban đầu, thứ tự và key, schema change, outbox
  pattern.

## Nguồn

- Link thuộc debezium.io bản stable. Ngày 2026-12-05, bản này là 3.7.
- Đã kiểm tra 11 anchor của trang PostgreSQL connector đều có trong id của trang.
- Thêm một bài blog chính thức của Debezium (2019) về outbox.

## Đã đối chiếu với trang gốc

- Độ trễ mức millisecond với MySQL/PostgreSQL (trang features).
- Đổi khóa chính thì phát DELETE + CREATE (trang PostgreSQL, mục primary key updates).
- WAL có thể phình khi slot không được đọc (mục WAL disk space consumption).
- Debezium Server có sink Redis Stream (trang debezium-server).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/cdc/system_content_cdc.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. "Mặc định at-least-once" là cách hiểu của người viết, dựa trên việc trang eos mô tả exactly-once
   như một cấu hình phải bật thêm. Câu này không trích nguyên văn.
2. Heartbeat: đã đối chiếu. Mục WAL disk space khuyên đặt `heartbeat.interval.ms` khi database có
   nhiều thay đổi nhưng các bảng đang theo dõi ít thay đổi.
