---
schema_version: 1
id: sql-advanced-parameterized-sql
title: Truy vấn tham số hóa và SQL injection
description: Giữ value của người dùng ở vị trí dữ liệu và dùng cơ chế riêng cho identifier
  động.
order: 3
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-38
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-inspect-constraints
status: published
---

# Truy vấn tham số hóa và SQL injection

Một màn hình cần tìm đơn theo trạng thái người dùng chọn. Ta muốn PostgreSQL nhận giá trị trạng thái riêng, trong khi cấu trúc câu truy vấn giữ cố định. Ví dụ đầu đưa giá trị vào vị trí `$1`, sau đó ta sẽ nối cách làm này với API truyền tham số của driver.

## PREPARE và EXECUTE

### Truyền trạng thái như một giá trị

Đọc lệnh theo hai thời điểm. `PREPARE` xác định dạng câu truy vấn và kiểu của tham số. `EXECUTE` mới truyền nội dung muốn tìm. Hãy dự đoán kết quả khi truyền `paid`, rồi khi truyền một trạng thái thứ ba.

```sql
PREPARE demo_lookup(text) AS
SELECT value
FROM (VALUES ('placed'), ('paid')) AS statuses(value)
WHERE value = $1;
EXECUTE demo_lookup('paid');
DEALLOCATE demo_lookup;
```

Ở lần chạy với `paid`, điều kiện được đánh giá như phép so sánh giá trị ở bên trái với văn bản ở vị trí `$1`. Dòng `paid` khớp và `placed` bị bỏ. Nếu thực thi với `cancelled` trước khi `DEALLOCATE`, ta nhận tập rỗng vì trong ví dụ chỉ có hai trạng thái. Hai lần chạy chia sẻ cùng danh sách cột, nguồn và điều kiện trong cấu trúc truy vấn.

![Cấu trúc điều kiện giữ nguyên. Hai đối số thay đổi giá trị dùng để so sánh.](/images/lessons/sql-advanced-38-parameterized-sql.svg)

Trong ứng dụng, API của driver thực hiện việc truyền câu lệnh và giá trị bằng hai đối số hoặc hai thành phần riêng của lời gọi. Ta dùng API đó để kiểm soát cách nhập giá trị. Bài toán khác phát sinh khi người dùng chọn **cột** để sắp xếp, vì lựa chọn ấy thuộc cấu trúc truy vấn.

## Ở ứng dụng, dùng API parameter binding của driver

Mỗi driver có cú pháp placeholder riêng. Hãy truyền câu SQL và tập argument theo giao diện driver, không format string bằng f-string hoặc nối chuỗi rồi gọi execute. Cũng không tự đặt dấu nháy quanh placeholder theo thói quen, vì driver chịu trách nhiệm biểu diễn value đúng.

Nếu bộ lọc gửi giá trị paid, câu đã chuẩn bị phía trên trả đúng một dòng. Nếu gửi giá trị placed, câu `SELECT` vẫn dùng cùng cột và toán tử =, còn dòng trả về đổi thành placed. Khi câu SQL do Python gửi qua psycopg, giá trị nằm trong đối số thứ hai của cursor.execute. Đọc hai đầu vào riêng sẽ thấy phần nào là cấu trúc và phần nào là dữ liệu.

## Tên bảng không phải một value parameter

Parameter thường dùng cho value trong biểu thức, không thay tên bảng, tên cột hoặc từ khóa ASC/DESC. Nếu người dùng chọn cột sắp xếp, ánh xạ lựa chọn qua một allowlist cố định sang identifier do ứng dụng kiểm soát, hoặc dùng công cụ compose identifier của driver khi phù hợp.

Ví dụ lựa chọn price hoặc date nên ánh xạ sang hai biểu thức đã định nghĩa. Không nối nguyên text do người dùng gửi vào ORDER BY và nghĩ các value filter khác đã được bind thì toàn truy vấn đã an toàn.

Đơn 101 được tạo ngày 03 và đơn 102 ngày 01. `ORDER BY` `order_id` trả 101 trước 102. `ORDER BY` `created_at` trả 102 trước 101. Nếu `ORDER BY` nhận chuỗi '`created_at`' qua một tham số, chuỗi này giống nhau ở mọi dòng. Nó không chọn cột ngày. Chọn biểu thức sắp xếp từ hai lựa chọn có sẵn rồi tiếp tục truyền các giá trị lọc qua tham số.

## Tham số hóa không thay quyền truy cập

Một truy vấn bind đúng vẫn có thể đọc dữ liệu mà người dùng không được phép xem nếu ứng dụng thiếu điều kiện quyền. Role tối thiểu, kiểm soát bản ghi, timeout và giới hạn tài nguyên bảo vệ những vấn đề khác. Chống injection là một phần của thiết kế truy vấn, không phải bằng chứng đầy đủ cho mọi quyền dữ liệu.

Giả sử người đăng nhập chỉ sở hữu đơn 101 nhưng truyền mã 102 vào bộ lọc. Dù bộ lọc dùng tham số đúng cách, chỉ điều kiện `order_id` vẫn tìm được 102 nếu bảng và quyền cho phép. Đường đọc còn phải lấy mã chủ sở hữu từ phiên đăng nhập và lọc theo cả mã đó. Kết quả cho yêu cầu đọc 102 khi ấy rỗng.

## Parameter binding

### Phân biệt giá trị lọc với tên cột

Với demo_lookup, đọc phần `WHERE` trước khi đặt đối số. Vị trí $1 dành một ô cho giá trị text. Khi truyền paid, phép so sánh tìm một trong hai dòng. Truyền cancelled vẫn là cùng phép so sánh nhưng không có kết quả. Đây là hai lần chạy với cùng cấu trúc SQL và dữ liệu đầu vào khác nhau. Trong ứng dụng, đưa text qua tham số của driver để nó được xử lý như giá trị.

Nếu lựa chọn là sắp theo mã hoặc theo ngày, SQL cần hai cấu trúc `ORDER BY` khác nhau. Một tham số truyền chuỗi tên cột vẫn là giá trị, không biến nó thành định danh cột. Ánh xạ lựa chọn nghiệp vụ sang danh sách định danh đã định trong mã ứng dụng, rồi truyền các giá trị tìm kiếm riêng. Tự kiểm tra bằng hai dòng có thứ tự ngược nhau theo mã và ngày. Đổi lựa chọn cần làm hai dòng đổi vị trí.

## Ghi nhớ

Giữ ba loại đầu vào tách bạch: value dùng binding; identifier động dùng cơ chế identifier và allowlist; cấu trúc SQL do ứng dụng định nghĩa. Không trao cả ba vai trò cho một string bên ngoài.

## Đọc thêm

[PostgreSQL 16: Prepared statements](https://www.postgresql.org/docs/16/sql-prepare.html)
