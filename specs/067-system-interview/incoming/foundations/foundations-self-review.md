# Self-review: area:foundations (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.

## Phạm vi

- 5 chủ đề, giữ đúng gợi ý trong spec: sql-for-de, python-for-de, git-workflow, docker-basics,
  linux-bash. 2 subgroup: "Ngôn ngữ" (SQL, Python) và "Công cụ làm việc" (Git, Docker, Bash).
- Bài nhóm khoảng 400 từ (vi) / 330 từ (en); bài chủ đề 570–800 từ mỗi ngôn ngữ.
- Kịch bản xuyên suốt: job nạp đơn hàng hằng đêm của cửa hàng đồ gia dụng (cùng cửa hàng với
  Modeling). Mọi con số là minh họa.
- 15 câu single (mỗi chủ đề J/M/S), 1 multi, 1 case Senior 6 bước (20/20/15/15/15/15).
  Đáp án single A/B/C/D = 4/4/4/3.

## Nguồn

Bảng khẳng định → URL ở `notes.md`. Các điểm dễ sai đã đối chiếu từng câu với trang gốc:
- Frame mặc định khi có ORDER BY là `RANGE UNBOUNDED PRECEDING` (tới peer cuối) — PostgreSQL
  sql-expressions.
- `.gitignore` không ảnh hưởng file đã track; `git rm --cached` — git-scm gitignore.
- Secret bị lộ: thu hồi/đổi trước, thường không cần viết lại lịch sử — GitHub Docs.
- "Once a layer changes, all downstream layers need to be rebuilt" — Docker build cache.
- pipefail tắt mặc định; ngoại lệ của `set -e` — man page bash(1).
- cron chỉ đặt SHELL=/bin/sh, HOME, LOGNAME — crontab(5). Man page này **không** nói PATH của
  cron là gì, nên bài không nêu giá trị PATH cụ thể.
- `flock -n` thoát thay vì chờ — flock(1).

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/foundations/system_content_foundations.py`
(không `--offline`) → dòng cuối: `ok`. `ruff check` sạch. Không có cụm từ cấm.

## Chỗ owner nên xem

1. Link Bash ban đầu là GNU manual (gnu.org). Lúc chạy check, gnu.org không truy cập được từ
   máy này (curl cũng hết giờ, các site khác bình thường), nên đã đổi sang man7.org bash(1), có
   cùng nội dung về `set -e` và `pipefail`.
2. Câu `sys-fd-sql-3` (Senior) dùng ví dụ số dư +500/−700/+300 cùng ngày: frame mặc định cho cả
   ba dòng cùng 100. Đã kiểm theo định nghĩa frame, chưa chạy trên PostgreSQL thật.
3. Python dùng `pandas` làm ví dụ chính; Polars/DuckDB chỉ được nhắc là hướng thay thế.
4. 5 hình (`fd-*`) chưa có component; spec ở `foundations-figures.md`.
