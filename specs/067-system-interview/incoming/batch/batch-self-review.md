# Self-review: area:batch (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Phạm vi

- 5 chủ đề theo gợi ý spec: batch-vs-streaming, mapreduce-to-spark, shuffle-partition,
  file-formats, trino-duckdb. 2 subgroup: "Mô hình xử lý" và "Hiệu năng".
- Bài nhóm 362 từ (vi) / 305 (en); bài chủ đề 545–773 từ mỗi ngôn ngữ.
- Kịch bản xuyên suốt: clickstream của cửa hàng đồ gia dụng, khoảng 40 GB/ngày, Parquet trong data
  lake. Mọi con số (25 phút, 4 tiếng, 30% khách vãng lai, 18 phút → dưới 1 phút…) là minh họa.
- 15 single (J/M/S mỗi chủ đề), 1 multi, 1 case Senior 6 bước (15/15/15/20/15/20).
  Đáp án single A/B/C/D = 4/4/4/3.

## Nguồn

Bảng khẳng định → URL ở `notes.md`. Các con số mặc định đối chiếu với trang Spark 4.3
"Performance Tuning": `spark.sql.shuffle.partitions` = 200, `maxPartitionBytes` = 128 MB,
`autoBroadcastJoinThreshold` = 10 MB (-1 tắt), AQE bật mặc định từ 3.2.0, skew join bật mặc định.
Trino: mặc định node hỏng làm query thất bại (trang fault-tolerant execution) — đã sửa câu ban đầu
viết "thường không chịu lỗi tốt như Spark" cho đúng với tài liệu.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/batch/system_content_batch.py`
(không `--offline`) → dòng cuối: `ok`. `ruff check` sạch. Không có cụm từ cấm.

## Chỗ owner nên xem

1. Bài "Questioning the Lambda Architecture" (oreilly.com) trả 403 nên không dùng; bài
   batch-vs-streaming chỉ nói về việc chạy hai đường, không gọi tên Lambda/Kappa.
2. DuckDB "stable" chuyển hướng tới bản 2.0. Link để dạng `/docs/stable/...` để không cũ khi có
   bản mới; nội dung đã đọc ở bản 2.0.
3. Không tìm được câu trong tài liệu Trino nói rõ "join nhiều catalog trong một query", nên bài
   chỉ nói Trino có connector/catalog cho Iceberg và PostgreSQL, không khẳng định join chéo.
4. Câu `sys-bt-mr-2`: "mỗi action có thể tính lại cả chuỗi" dựa trên RDD Programming Guide;
   với DataFrame, Spark có thể dùng lại shuffle file trong vài trường hợp, nên đáp án viết
   "chạy lại chuỗi từ đầu" là cách nói đơn giản hóa.
5. 5 hình (`bt-*`) chưa có component; spec ở `batch-figures.md`.
