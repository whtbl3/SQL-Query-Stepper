# SQL Visual Quality

## Changelog

- Database Architecture, JOIN Explorer và Window Frame Explorer dùng chung token nền, đường viền và lớp trung tính của trang bài học. 17 SVG dùng cùng bảng màu sáng và tối với các hình SQL hiện có. Theme do người học chọn vẫn điều khiển `color-scheme` của ảnh SVG trong bài.
- Bốn ô Venn giữ cùng độ tô vùng khi chuyển lựa chọn. Viền ô cho biết kiểu JOIN đang dùng. Nút **Sao chép SQL** sao chép cả hai tập dữ liệu `WITH` và truy vấn đang hiển thị.
- Window Frame Explorer hiện riêng thứ tự trong `OVER` và phạm vi frame. Hai chế độ ROWS của ví dụ dùng thêm mã đơn để phá hòa. RANGE và frame mặc định dùng riêng ngày, nên các đơn cùng ngày là peer.
- Giữ nguyên 54 bài bắt buộc, syllabus, nội dung giảng dạy và dữ liệu mẫu của hai mô phỏng.

## Kết quả kiểm tra

- 605 test frontend đạt. Bản build và kiểm tra các tệp công khai hoàn tất.
- Chạy trực tiếp bốn câu SQL do JOIN Explorer sinh trên PostgreSQL 16. Kết quả khớp từng hàng trong bảng đầu ra. Đối chiếu thêm 35 kết quả SUM từ bảy dòng và năm chế độ window.
- Chromium bị chặn lúc khởi động với lỗi `shutdown: Operation not permitted`. Giao diện, thao tác sao chép và chuyển theme chưa được xác minh trong trình duyệt ở môi trường này. Chưa có ảnh chụp thực tế.

## Kiểm tra trên trình duyệt của bạn

Mở các bài dưới đây, đăng nhập nếu Chalkline yêu cầu. Thử ở chiều rộng desktop khoảng 1440 px và mobile khoảng 360 px. Ở mỗi kích thước, dùng nút theme của chính website để đổi sáng và tối. Giữ nguyên theme hệ điều hành trong lúc thử. Kiểm tra nhãn, số liệu, độ tương phản, khoảng cách và mép phải của hình. Với đoạn SQL dài, kiểm tra phần mã có thể cuộn trong khung của nó.

| Bài | Kết quả cần thấy |
| --- | --- |
| [INNER JOIN](http://127.0.0.1:5173/#/lesson/sql-intermediate-inner-join/learn) | Cả bốn Venn đều đọc được vùng tô. Đổi INNER, LEFT, RIGHT, FULL theo thứ tự sẽ có 3, 4, 4, 5 dòng. Sao chép FULL rồi dán vào PostgreSQL, kiểm tra đủ hai CTE mẫu và năm dòng kết quả. |
| [LEFT JOIN](http://127.0.0.1:5173/#/lesson/sql-intermediate-left-join/learn) | Mở ở LEFT với 4 dòng. Alex có hai đơn, Maya có `order_id = NULL`. |
| [GROUP BY và HAVING](http://127.0.0.1:5173/#/lesson/basic-41/learn) | Theo được ba đơn vào hai nhóm, rồi một nhóm qua `HAVING`. Màu ảnh đổi cùng theme website. |
| [Aggregate Window Functions](http://127.0.0.1:5173/#/lesson/sql-intermediate-aggregate-window/learn) | Ô thứ tự và ô frame đổi cùng câu SQL. Đơn 102 là 300 ở ROWS lũy kế, 450 ở RANGE và mặc định. Đơn 104 là 650 ở ROWS ba dòng. Đơn 201 là 40 ở ROWS lũy kế và 100 ở toàn partition. |
| [Distribution Functions](http://127.0.0.1:5173/#/lesson/sql-intermediate-distribution-window/learn) | Đọc rõ năm giá trong bốn bucket, với số phần tử 2, 1, 1, 1. |
| [Cohort Retention](http://127.0.0.1:5173/#/lesson/sql-advanced-cohort-retention/learn) | Mẫu số tháng 12 giữ ở 3. Ô tháng 1 chưa quan sát đọc được riêng với các ô có dữ liệu. |
| [RFM](http://127.0.0.1:5173/#/lesson/sql-advanced-rfm/learn) | Đọc rõ hai trục R và F. Ô (3, 3) là Champions và (2, 3) là Loyal. |
