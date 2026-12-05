# Self-review: area:modeling (self-review, chờ owner review)

Viết lại 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của chính người viết, không phải review
độc lập. Không chấm điểm.

## Phạm vi

- 6 chủ đề: normalization, oltp-olap, star-schema, fact-dimension, grain, scd.
- 20 câu: 18 single (mỗi chủ đề có đủ J/M/S), 1 multi, 1 case (6 bước, tổng 100 điểm).
- Đáp án single: A/B/C/D = 4/4/5/5.
- Bài đọc vi: 681–896 từ mỗi chủ đề. Bản en ngắn hơn khoảng 15% (tiếng Anh ít âm tiết rời hơn).
- Cả bài dùng một ví dụ: cửa hàng đồ gia dụng, PostgreSQL, 2026. Số liệu là minh họa, có ghi rõ.

## Đã sửa so với bản cũ (Haiku)

- Bảng fact không chứa `customer_name`/`city`: fact giữ khóa + số đo, mô tả ở dimension (bài
  fact-dimension mở đầu bằng chính lỗi này).
- SCD type 1 chỉ sửa một dòng dimension, bảng fact không bị sửa (ghi rõ ở bài scd và câu multi).
- Bỏ "join 10 bảng". Ví dụ star-schema dùng 7 bảng, đếm được từ chính lược đồ minh họa.
- Grain đủ J/M/S. Đáp án rải đều. Không còn cụm từ cấm (đã quét bằng script).
- Nguồn chỉ còn Kimball Group, Microsoft Learn, AWS, IBM, dbt docs, Wikipedia (định nghĩa 2NF/3NF).
  Bỏ ba link databricks/snowflake/datacamp trả 403.
- Có `modeling-figures.md` cho 5 hình.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/modeling/system_content_modeling.py`
(không `--offline`, có kiểm link) → dòng cuối: `ok`.

## Chỗ owner nên xem kỹ

1. Giọng văn: đã viết câu ngắn, có ví dụ số. Owner đọc thử một bài (gợi ý: scd) xem đã đủ dễ chưa.
2. Câu sys-mo-norm-3 và sys-mo-olap-3 khá gần nhau (cùng ý "tách hệ thống phân tích"). Có thể
   đổi một câu sang góc khác nếu owner thấy lặp.
3. Bảng "AWS tóm tắt" trong bài oltp-olap: "GB" và "TB/PB" lấy đúng từ trang AWS; đó là mức điển
   hình AWS nêu, không phải quy luật.
4. Wikipedia dùng cho định nghĩa 2NF/3NF vì Microsoft giải thích 2NF hơi khác chuẩn (nói về "set of
   values that apply to multiple records"). Owner có thể muốn thay bằng sách giáo khoa nếu không
   chấp nhận Wikipedia.
5. Câu multi và case gắn vào node nhóm `area:modeling`, không vào một chủ đề.
6. Năm hình chưa có component. `::fig` sẽ báo lỗi "unknown figure" khi build thật cho tới lúc thêm
   vào `FIGURES` (việc tích hợp, ngoài thư mục incoming).
7. Bài nhóm 375 từ vi (spec không nêu giới hạn cho bài nhóm của area).
