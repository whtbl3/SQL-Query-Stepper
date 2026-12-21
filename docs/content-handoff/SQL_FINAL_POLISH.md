# SQL Curriculum Final Polish

## Changelog

- Đổi tiêu đề VI/EN của sáu bài Advanced để thấy ngay các chủ đề được gộp. Ví dụ gồm `INSERT và UPDATE`, `Top N theo nhóm và Pivot`, `Calendar Spine và chỉ số chuỗi thời gian`. Giữ 54 bài bắt buộc và bốn chương Advanced.
- Chuyển `sp-rfm-04` (ngưỡng Pareto cho cả nhóm đồng hạng), `sp-rfm-06` (khớp regex và chọn luật theo ưu tiên) và `sp-subquery-08` (Top 2 mỗi khách với `LEFT JOIN LATERAL`) sang Specialized Practice trong bảng Learning-to-Practice. `sp-pivot-03` vẫn ở Advanced vì Intermediate có ví dụ unpivot với `LATERAL VALUES`.
- Hoàn thành SQL Advanced dựa trên 18 bài bắt buộc và dùng các khóa tiến độ hiện có. Bài bổ sung có trạng thái hoàn thành riêng.
- Thêm bài tự đối chiếu doanh thu theo tháng vào đồ án `advanced-50`. Người học ghép đơn và số tiền, tổng hợp theo khách–tháng, điền tháng trống rồi dùng `LAG` để so sánh. Đồ án vẫn là hoạt động tự chọn và dùng luồng lab hiện có. [Nội dung đồ án](../../content/sql/advanced/08-analysis/50-chapter-lab/lesson.md)

## Validation

- Đối chiếu 99 ID, slug và route. Bảng Practice khớp 233 ID trong catalog, gồm 87 Core, 116 Advanced và 30 Specialized.
- Chạy 64 test frontend và 68 test backend liên quan. Xác nhận tiêu đề VI/EN, route đồ án và các trường hợp hoàn thành 0, 17 và 18 bài bắt buộc. Bản build thành công.
- PostgreSQL 16.15 trả đủ sáu dòng theo kỳ vọng ở cả VI và EN. Nhập lại tệp trả rỗng. Đổi đơn 103 sang hoàn tất chỉ thay dòng tháng 2 của khách 2.
- Chromium bị chặn lúc khởi động. Phần giao diện được kiểm tra qua render của React. Tương tác trong trình duyệt chưa được xác minh.
