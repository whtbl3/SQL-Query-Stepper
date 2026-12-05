# Self-review: area:serving (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Phạm vi

- 5 chủ đề theo gợi ý spec, đổi tên cho rõ: semantic-layer, metric-definition ("metric định
  nghĩa một lần"), bi-tools, reverse-etl, cache-preaggregation. 2 subgroup: "Định nghĩa" và
  "Lối ra của dữ liệu".
- Bài nhóm khoảng 375 từ (vi) / 310 (en); bài chủ đề 514–740 từ mỗi ngôn ngữ.
- Kịch bản xuyên suốt: kho phân tích của cửa hàng đồ gia dụng (Modeling), khoảng 60 người xem
  dashboard. Mọi con số là minh họa.
- 15 single (J/M/S mỗi chủ đề), 1 multi, 1 case Senior 5 bước (20/20/15/25/20).
  Đáp án single A/B/C/D = 4/4/4/3.

## Nguồn

Bảng khẳng định → URL ở `notes.md`. Điểm dễ sai đã đối chiếu: Power BI Import là mặc định, refresh
lịch 8 lần/ngày (shared) và 48 (Premium); PostgreSQL `REFRESH ... CONCURRENTLY` cần UNIQUE index và
có thể chậm hơn khi nhiều dòng đổi; BigQuery MV incremental luôn trả kết quả mới, non-incremental
chạy lại cả query; Snowflake result cache 24 giờ, tối đa 31 ngày, chỉ khi dữ liệu bảng không đổi;
Hightouch: primary key, mode insert/update/upsert/archive, CDC gửi dòng mới/đổi/bị bỏ.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/serving/system_content_serving.py`
(không `--offline`) → dòng cuối: `ok`. `ruff check` sạch. Không có cụm từ cấm.

## Chỗ owner nên xem

1. Không viết YAML metric của dbt, vì tài liệu ghi cú pháp đổi từ dbt v1.12; bài chỉ nói khái
   niệm `ratio` với `numerator`/`denominator`.
2. Reverse ETL chỉ dẫn Hightouch (tài liệu khái niệm của một vendor). Trang Census mở được nhưng
   bản tải về không có phần định nghĩa rõ, nên không dùng. Owner có thể muốn thêm nguồn trung lập.
3. Đã bỏ câu về HyperLogLog trong metric-definition vì chưa có nguồn đã kiểm; câu hỏi md-2 chỉ
   nói chung "hàm đếm xấp xỉ của kho".
4. Ví dụ hình `sv-ratio-of-sums` dùng số khác bài đọc (3 ngày thay vì 31 ngày) để dễ vẽ.
5. 5 hình (`sv-*`) chưa có component; spec ở `serving-figures.md`.
