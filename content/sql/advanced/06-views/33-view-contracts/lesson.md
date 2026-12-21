---
schema_version: 1
id: sql-advanced-view-contracts
title: View, phân quyền và khả năng cập nhật
description: Đánh giá lời hứa giao diện của view và giới hạn quyền truy cập mà không
  giả định view luôn chỉ đọc hoặc luôn bảo mật.
order: 2
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-33
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-create-view
status: published
---

# View, phân quyền và khả năng cập nhật

Một view chỉ ra các đơn đang mở. Hãy thử thêm một đơn qua view rồi đọc bảng gốc để biết dòng mới được ghi ở đâu. Từ ví dụ đơn giản này, ta sẽ xét thêm view tổng hợp và quyền của vai trò dùng view.

## WITH CHECK OPTION

### Thử ghi một đơn qua view

View dưới đây chỉ công bố đơn ở trạng thái `placed`. Trước khi chạy `INSERT`, hãy kiểm tra xem dòng đề xuất có vào được tập mà view hiển thị hay không. Sau đó ta đọc bảng nguồn để xác nhận dòng thật sự nằm ở đâu.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
CREATE TEMP VIEW demo_open_orders AS
SELECT order_id, status
FROM demo_orders
WHERE status = 'placed'
WITH LOCAL CHECK OPTION;
INSERT INTO demo_open_orders VALUES (101, 'placed');
SELECT * FROM demo_orders;
```

Dòng 101 có trạng thái `placed`, nên `INSERT` qua view thành công và lần đọc bảng nguồn thấy dòng đó. View đơn giản này thỏa điều kiện để PostgreSQL chuyển thao tác ghi xuống bảng gốc. `WITH LOCAL CHECK OPTION` còn kiểm tra rằng dòng sau thao tác vẫn thỏa điều kiện hiển thị của chính view.

![Bảng gốc có thể nhận paid. Đường ghi qua view chỉ nhận dòng còn thỏa trạng thái placed.](/images/lessons/sql-advanced-33-view-contracts.svg)

Nếu thử thêm dòng 102 với trạng thái `paid` qua view, dữ liệu có thể hợp lệ với kiểu và ràng buộc của bảng nguồn, nhưng bị từ chối qua view vì trạng thái đó nằm ngoài phạm vi. Khi ứng dụng đọc hay ghi qua view, cần xem xét riêng khả năng ghi, điều kiện hiển thị và quyền của vai trò đang sử dụng.

## View tổng hợp có giới hạn khác

Nếu view có một dòng tổng doanh thu mỗi khách, UPDATE tổng ấy phải sửa giao dịch nào bên dưới? Không có một cách tự suy ra duy nhất. Những view phức tạp không được tự động cập nhật như view đơn giản; cần cơ chế riêng nếu muốn hỗ trợ ghi.

Giả sử view chỉ hiện (`customer_id` = 1, `paid_orders` = 2) từ đơn 101 và 102. Nếu đặt `paid_orders` thành 1, bạn chưa nói cần đổi trạng thái đơn nào. Một view tổng hợp như vậy không cập nhật tự động như view đơn giản có một dòng kết quả tương ứng một dòng nguồn.

## Phân quyền phải xét vai trò và cấu hình

Cần kiểm tra quyền SELECT trên view, quyền trực tiếp trên bảng và ngữ nghĩa quyền thực thi của view theo cấu hình, gồm các lựa chọn như security_invoker khi áp dụng. Với row-level security hoặc dữ liệu nhạy cảm, không thể suy luận toàn bộ bảo vệ chỉ từ WHERE của một view.

Vai trò báo cáo có thể được cấp `SELECT` trên view đơn mở để đọc đơn 101. Nếu vai trò đó không có quyền `UPDATE` trên view, đổi 101 thành trạng thái khác sẽ bị chặn ngay ở bước quyền. Với một vai trò có quyền ghi, thay đổi vẫn phải qua `CHECK OPTION`. Tách hai tình huống khi đọc thông báo lỗi.

## Giao diện ổn định cần định nghĩa nghiệp vụ ổn định

Nếu paid trước đây chỉ có trạng thái paid, nay gồm cả settled, view có thể tập trung thay đổi này. Nhưng người đọc cần biết chỉ số được mở rộng từ ngày nào và lịch sử có được tính lại không. Giữ tên cột không bảo đảm ý nghĩa cột không đổi.

Một nơi hiểu “đơn mở” là placed. Nơi khác còn muốn thấy draft. Khi thay bộ lọc từ status = 'placed' sang IN ('placed', 'draft'), đơn draft mới xuất hiện ngay cả khi tên view và danh sách cột giữ nguyên. Mở lại báo cáo đếm đơn mở và so kết quả trên một đơn placed cùng một đơn draft trước khi xác nhận hai bên đang dùng cùng định nghĩa.

## WITH CHECK OPTION

### Quan sát trạng thái dòng sau thao tác ghi

Theo dòng 101 qua hai vai trò của view. Khi đọc, `WHERE` hiện đơn có trạng thái placed. Khi ghi, `CHECK OPTION` xem giá trị mới có còn thỏa điều kiện ấy không. Nếu `UPDATE` qua view đổi 101 thành paid, dòng đang đọc có thể được tìm thấy, nhưng hình dạng mới không thỏa nên thao tác bị từ chối. Dự đoán lần `SELECT` kế tiếp vẫn trả 101 với placed.

Nếu đội muốn hoàn tất đơn, cần đường ghi được thiết kế cho chuyển trạng thái, chẳng hạn cập nhật bảng gốc qua dịch vụ có quyền thích hợp. Tách khả năng ghi, quyền của vai trò và điều kiện của `CHECK OPTION` khi xem lỗi. Một view tổng hợp mỗi khách một dòng đặt ra vấn đề khác. Một dòng tổng đại diện nhiều đơn, nên cập nhật số tổng không cho PostgreSQL biết phải sửa đơn nào.

## Ghi nhớ

View có thể là lớp tái sử dụng, giao diện quyền hoặc đường ghi có kiểm soát, nhưng mỗi vai trò có điều kiện riêng. Hãy kiểm tra bằng đúng vai trò và câu lệnh mà ứng dụng thực sự dùng.

## Đọc thêm

[PostgreSQL 16: CREATE VIEW](https://www.postgresql.org/docs/16/sql-createview.html)
