# Self-review: area:cases (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Phạm vi

- 5 case, mỗi chủ đề một case: order-pipeline, clickstream, cdc-lakehouse, stock-alerts,
  erasure-request. 3 subgroup: "Batch", "Streaming và CDC", "Cắt ngang hệ thống".
- Đổi so với gợi ý spec: giữ ba ví dụ của spec (đơn hàng, clickstream, CDC lên lakehouse), thêm
  "cảnh báo tồn kho bằng streaming" (Flink, exactly-once) và "xóa dữ liệu khách theo yêu cầu"
  (cắt ngang mọi hệ thống), vì đây là hai dạng câu hỏi system design hay gặp mà bốn case kia chưa có.
- Batch đã có case clickstream ban đêm (`sys-bt-case-clickstream`) và Foundations đã có case đơn
  hàng ban đêm. Ở đây clickstream đi theo hướng streaming gần real-time, còn đơn hàng là batch theo
  giờ có merge, gate test và freshness, nên không trùng nội dung.
- Bài nhóm 380 từ (vi) / khoảng 315 (en); bài case 511–725 từ mỗi ngôn ngữ.
- 5 câu `case` Senior, mỗi câu 5 bước (4 single + 1 multi), điểm cộng đủ 100. Đáp án các bước
  single rải đều A/B/C/D = 5/5/5/5. Không có câu `single` hay `multi` riêng: checker và spec cho
  phép `area:cases` chỉ có case.

## Nguồn

Bảng khẳng định → URL ở `notes.md`. Điểm dễ sai đã đối chiếu: Airflow 3 với cron string dùng
CronTriggerTimetable (data_interval_start = end), muốn cửa sổ liền nhau dùng
CronDataIntervalTimetable; Debezium op `c/u/d/r`, đổi primary key thành delete + create, khi lỗi
có thể gửi trùng; Iceberg báo lỗi khi nhiều dòng nguồn cùng cập nhật một dòng đích trong MERGE;
PostgreSQL slot giữ WAL kể cả khi không có kết nối; Flink KafkaSink EXACTLY_ONCE commit theo
checkpoint, cần read_committed, `transaction.timeout.ms` lớn hơn checkpoint + restart; GDPR Điều
17 (ngoại lệ nghĩa vụ pháp lý), Điều 12(3) (một tháng, gia hạn hai tháng), Điều 4(5)
(pseudonymisation); Delta VACUUM 7 ngày; Snowflake Fail-safe 7 ngày.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/cases/system_content_cases.py`
(không `--offline`) → dòng cuối: `ok`. `ruff check` sạch. Không có cụm từ cấm.

## Chỗ owner nên xem

1. Case xóa dữ liệu chỉ dẫn GDPR. Không dẫn Nghị định 13/2023 hay luật dữ liệu cá nhân Việt Nam
   vì chưa kiểm được văn bản nào đang có hiệu lực; bài chỉ khuyên hỏi pháp chế.
2. Hai lý do trong case xóa dữ liệu là thực hành phổ biến, không có link riêng: hash SHA-256 của
   email tra ngược được bằng cách hash email đã biết, và mã hóa bằng một khóa chung không xóa riêng
   được một người.
3. "Mỗi micro-batch vài phút sinh file mới, sau một ngày có hàng nghìn file" là con số minh họa.
4. Ví dụ Java trong stock-alerts viết theo API DataStream của Flink 2.3 (`Duration`); chưa chạy
   thử. `CountUnits` là tên hàm minh họa.
5. Thời hạn trong erasure: case giả định Time Travel 30 ngày (cần bản Enterprise) để 30 + 7 ngày
   Fail-safe vượt một tháng; đó là chủ ý của distractor.
6. 5 hình (`cs-*`) chưa có component; spec ở `cases-figures.md`.
