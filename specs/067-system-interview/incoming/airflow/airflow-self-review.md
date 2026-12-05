# Self-review: tool:airflow (self-review, chờ owner review)

Viết lại 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Vì sao viết lại

- Script tìm ra 7 link 404 và 1 link trùng. Nhiều trang đã đổi chỗ khi lên Airflow 3, ví dụ
  `core-concepts/dag-runs.html` → `dag-run.html`.
- Bản cũ có chủ đề "SLA", nhưng Airflow 3 đã bỏ SLA và thay bằng Deadline Alerts (có trang
  `howto/sla-to-deadlines.html`).
- Bản cũ có một link blog substack không rõ tác giả. Bỏ.

## Bản mới

- 15 chủ đề: 4 Basic, 7 Intermediate, 4 Advanced. Mọi link thuộc airflow.apache.org bản stable,
  ngày 2026-12-05 trang này hiện "Airflow 3.4.0". Danh sách trang lấy từ mục lục của từng phần tài
  liệu (core-concepts, authoring-and-scheduling, administration-and-deployment, howto).
- Đã đối chiếu với trang gốc: catchup tắt mặc định (`scheduler.catchup_by_default=False`,
  trang dag-run); backfill có ba chế độ chạy lại (trang backfill); XCom chỉ dùng cho dữ liệu nhỏ
  (trang xcoms).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/airflow/system_content_airflow.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Link "stable" sẽ đổi theo phiên bản Airflow. Nếu muốn cố định, thay `stable` bằng `3.4.0`.
2. Chữ "Dag" viết theo cách tài liệu Airflow 3 đang dùng, thay cho "DAG".
