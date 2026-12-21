# Ghi chú nguồn: area:foundations

Viết 2026-12-05 bởi Claude Opus 5.5. Mọi URL đã mở được ngày 2026-12-05. gnu.org trả 403 với
User-Agent "Mozilla/5.0" (checker ghi thành note), nhưng mở bình thường với UA khác.

| Khẳng định | Nguồn |
|---|---|
| Window function tính trên tập dòng liên quan, không gộp dòng như GROUP BY | https://www.postgresql.org/docs/current/tutorial-window.html |
| row_number đếm từ 1; rank có khoảng trống; dense_rank không có khoảng trống; lag/lead mặc định offset 1, default NULL | https://www.postgresql.org/docs/current/functions-window.html |
| Frame mặc định RANGE UNBOUNDED PRECEDING → tới peer cuối của dòng hiện tại (có ORDER BY) | https://www.postgresql.org/docs/current/sql-expressions.html |
| CTE (WITH) như bảng tạm cho một câu; MATERIALIZED / NOT MATERIALIZED; CTE được "fold" vào câu cha | https://www.postgresql.org/docs/current/queries-with.html |
| LEFT JOIN giữ mọi dòng bên trái, thêm NULL | https://www.postgresql.org/docs/current/queries-table-expressions.html |
| venv tách package khỏi Python gốc | https://docs.python.org/3/library/venv.html |
| logging.getLogger(__name__); print cho output thường, logging cho sự kiện | https://docs.python.org/3/howto/logging.html |
| Generator trả iterator, sinh từng giá trị | https://docs.python.org/3/howto/functional.html |
| pandas: chunksize, load less data, efficient dtypes, chunking | https://pandas.pydata.org/docs/user_guide/io.html , https://pandas.pydata.org/docs/user_guide/scale.html |
| Topic branch ngắn hạn; long-running branch | https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows |
| GitHub flow: branch → commit → PR → review → merge → xóa branch | https://docs.github.com/en/get-started/using-github/github-flow |
| Pull request | https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests |
| .gitignore không ảnh hưởng file đã được track | https://git-scm.com/docs/gitignore |
| Container đóng gói app với mọi thứ nó cần | https://docs.docker.com/get-started/docker-overview/ |
| Multi-stage build; pin base image; build cache | https://docs.docker.com/build/building/best-practices/ |
| Layer đổi thì mọi layer sau phải build lại | https://docs.docker.com/build/cache/ |
| Volume là nơi lưu bền do Docker quản lý | https://docs.docker.com/engine/storage/volumes/ |
| Compose | https://docs.docker.com/compose/ |
| set -e thoát khi pipeline lỗi (có ngoại lệ: if, &&, ||); pipefail tắt mặc định | https://man7.org/linux/man-pages/man1/bash.1.html (gnu.org không truy cập được lúc chạy check) |
| crontab: phút, giờ, ngày, tháng, thứ | https://man7.org/linux/man-pages/man5/crontab.5.html |
| flock chạy lệnh trong khóa file | https://man7.org/linux/man-pages/man1/flock.1.html |

Ví dụ xuyên suốt (minh họa): team data của cửa hàng đồ gia dụng ở bài Modeling, có job nạp đơn
hàng hằng đêm từ PostgreSQL vào kho phân tích.
