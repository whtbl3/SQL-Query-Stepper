# Self-review: area:platform (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Phạm vi

- 5 chủ đề: environments, ci-cd-data, infrastructure-as-code, compute-cost, storage-cost
  (FinOps tách thành hai bài chi phí; định nghĩa FinOps nằm ở bài nhóm và compute-cost).
  2 subgroup: "Thay đổi an toàn" và "Chi phí".
- Bài nhóm 371 từ (vi) / khoảng 310 (en); bài chủ đề 504–742 từ mỗi ngôn ngữ.
- Kịch bản xuyên suốt: team data 5 người của cửa hàng đồ gia dụng, project dbt khoảng 300 model
  trên Snowflake, data lake trên S3. Mọi con số là minh họa.
- 15 single (J/M/S mỗi chủ đề), 1 multi, 1 case Senior 5 bước (20/20/15/20/25).
  Đáp án single A/B/C/D = 3/4/5/3 (không chữ nào quá 40%; lệch nhẹ so với 4/4/4/3 các mảng khác).

## Nguồn

Bảng khẳng định → URL ở `notes.md`, cộng trang Iceberg maintenance (snapshot tích tụ tới khi
expire) và mục cache trong Snowflake warehouse considerations (cache mất khi suspend). Điểm dễ sai
đã đối chiếu: Snowflake tính theo giây, tối thiểu 60 giây mỗi lần khởi động; Time Travel mặc định
1 ngày, Enterprise tới 90; BigQuery on-demand 1 TiB đầu mỗi tháng miễn phí, LIMIT không giảm chi
phí trên bảng không cluster, maximum bytes billed thất bại không tốn tiền; GitHub environment tối
đa 6 reviewer, chặn tự duyệt; Terraform khuyên không dùng `-lock=false`.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/platform/system_content_platform.py`
(không `--offline`) → dòng cuối: `ok`. `ruff check` sạch. Không có cụm từ cấm.

## Chỗ owner nên xem

1. Câu "bảng transient chỉ 0 hoặc 1 ngày" (sc-3) dựa trên trang Time Travel của Snowflake; owner
   nên xem lại nếu Snowflake đổi giới hạn.
2. "`state:modified` có thể bỏ sót thay đổi gián tiếp (macro, biến môi trường)" là lời khuyên
   thực hành, viết thận trọng ("có thể"), không trích nguyên văn tài liệu dbt.
3. Lifecycle ví dụ (Standard 30 ngày → Deep Archive, xóa sau 5 năm) là minh họa; phí lấy ra và
   thời gian lưu tối thiểu chỉ nói chung, không ghi số.
4. Câu masking policy theo role (env-3, case bước 1) không có link riêng trong unit này; khái niệm
   có ở mảng Governance.
5. 5 hình (`pl-*`) chưa có component; spec ở `platform-figures.md`.
