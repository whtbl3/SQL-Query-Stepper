---
schema_version: 1
id: sql-advanced-delete-policies
title: Chính sách xóa khi dữ liệu có liên quan
description: Chọn chặn xóa, CASCADE hoặc SET NULL theo vòng đời dữ liệu và yêu cầu
  giữ lịch sử.
order: 2
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-18
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-constraints
status: published
---

# Chính sách xóa khi dữ liệu có liên quan

Bạn cần bỏ hồ sơ của một khách nhưng vẫn giữ đơn đã phát sinh. Ta sẽ thử trên một khách và một đơn để xem giá trị `customer_id` trong bảng đơn thay đổi thế nào sau khi xóa. Sau đó hãy đổi chính sách và dự đoán cả hai bảng trước khi quyết định.

## ON DELETE SET NULL

### Giữ đơn khi hồ sơ khách bị xóa

Trước khi xóa, hãy đánh dấu điều nào cần còn lại. Đơn 101 là lịch sử mua hàng, nên bảng đơn cần giữ dòng ấy. Mã khách trỏ đến hồ sơ bị xóa cần được chuyển sang trạng thái chưa liên kết. Câu `REFERENCES` là nơi ghi lựa chọn này.

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY
);
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    customer_id integer REFERENCES demo_customers(customer_id)
        ON DELETE SET NULL
);
INSERT INTO demo_customers VALUES (1);
INSERT INTO demo_orders VALUES (101, 1);
DELETE FROM demo_customers WHERE customer_id = 1;
SELECT * FROM demo_orders;
```

Sau `DELETE` ở bảng khách, câu `SELECT` vẫn thấy đơn 101. PostgreSQL đã đặt `customer_id` của đơn thành `NULL` theo `ON DELETE SET NULL`. Mã đơn giữ nguyên vì chỉ cột khóa ngoại phải đổi. Cách làm phù hợp khi một báo cáo vẫn cần giao dịch, nhưng có thể chấp nhận thông tin khách không còn liên kết.

![Cùng một đơn có ba kết quả tùy chính sách tham chiếu. Với NO ACTION mặc định, phép xóa khách bị chặn khi còn đơn tham chiếu.](/images/lessons/sql-advanced-18-delete-policies.svg)

Nếu cột con có `NOT NULL`, cập nhật thành `NULL` sẽ bị chặn và lệnh xóa không thực hiện được theo chính sách này. Hãy đọc cả hai định nghĩa trước khi chọn chính sách. Để so sánh, giả sử dòng phụ thuộc là một món nằm trong đơn thử và không có ý nghĩa khi đứng riêng. Khi đó ta có thể cân nhắc giữ hay xóa cả dòng phụ thuộc.

## Khi nào CASCADE hợp lý?

Dòng hàng thuộc vòng đời một bản đơn thử và không còn ý nghĩa khi đơn bị xóa có thể dùng CASCADE. Nhưng đơn đã thanh toán là lịch sử giao dịch; xóa hồ sơ khách không nên mặc nhiên xóa doanh thu. Cùng một cây tham chiếu kỹ thuật có thể cần chính sách khác nhau ở từng cạnh.

CASCADE có thể tác động nhiều tầng. Một DELETE chọn một khách không có nghĩa chỉ một dòng trong toàn database thay đổi. Hãy liệt kê chuỗi phụ thuộc và ước lượng số bản ghi bị ảnh hưởng.

Giả sử hồ sơ khách 1 có hai địa chỉ tạm, mã 51 và 52. Nếu xóa khách đồng nghĩa xóa sổ địa chỉ của họ, `CASCADE` bỏ cả hai địa chỉ. Nhưng nếu đơn 101 phải tồn tại để đối soát, cùng hành vi trên bảng đơn cũng sẽ xóa 101. Xét quan hệ của từng bảng con: địa chỉ có thể chỉ phục vụ hồ sơ, còn đơn có vòng đời riêng.

## Hành vi chặn mặc định

NO ACTION là mặc định cho khóa ngoại khi không chọn chính sách khác. RESTRICT cũng chặn nhưng có khác biệt về thời điểm kiểm tra trong những cấu hình hoãn ràng buộc. Ở mức thiết kế ban đầu, cần hiểu rằng bản cha đang được tham chiếu có thể không được xóa; khi cần deferred constraints, phải xét kỹ sự khác biệt này.

Với đơn (101, 1), thử `DELETE` khách 1 dưới chính sách `NO ACTION`. Sau lỗi, đọc lại vẫn có khách 1 và đơn 101 cùng mã khách 1. Giờ đổi liên kết của đơn thành `NULL` nếu đơn được phép giữ riêng, rồi xóa khách 1. Lần này bảng đơn vẫn có 101 nhưng không còn tham chiếu tới dòng đã xóa.

## Thử chính sách bằng dữ liệu nhỏ

Tạo một cha có hai con và một cha chưa có con. Xóa từng cha trong môi trường thử rồi quan sát. Kiểm tra cả constraint khác trên con; một chính sách ON DELETE không vô hiệu hóa các quy tắc còn lại.

Dùng một cặp khách 1 và đơn 101 như đầu bài. Sau khi thử SET `NULL`, chạy `SELECT` để tìm cả hai mã. Khách 1 biến mất, đơn 101 còn. Dựng lại cùng cặp với `CASCADE` rồi xóa lại, lần này cả hai mã biến mất. Một phép kiểm tra chỉ nhìn bảng khách sẽ thấy giống nhau và bỏ qua thay đổi ở bảng đơn.

## ON DELETE

### Chọn điều còn phải tồn tại sau khi xóa dòng cha

Câu hỏi của tài chính là cuối tháng có còn thấy đơn 101 và số tiền không. Với `SET NULL`, đơn còn nguyên mã 101 nhưng không còn liên kết hồ sơ. Một báo cáo bắt đầu từ orders và `LEFT JOIN` customers vẫn thấy doanh thu. Nếu chuyển thành `INNER JOIN`, đơn mất khỏi kết quả dù còn trong bảng. Một quyết định ở DDL vì vậy kéo theo một câu hỏi ở báo cáo.

Với `CASCADE`, PostgreSQL xóa dòng phụ thuộc. Điều đó có lý với địa chỉ chỉ thuộc một hồ sơ nếu không cần giữ địa chỉ riêng, nhưng sẽ làm mất đơn trong ví dụ. Với `NO ACTION`, lần xóa bị chặn khi tham chiếu chưa được xử lý. Hãy so trước tổng số đơn, câu trả lời của báo cáo và dữ liệu còn lại sau mỗi cách. Chính ba thứ này cho biết chính sách nào đáp ứng nghiệp vụ.

## Ghi nhớ

Chọn chính sách xóa dựa trên sự tồn tại độc lập và lịch sử cần giữ. CASCADE là một hành vi nghiệp vụ mạnh, không phải cách làm cho lỗi khóa ngoại ngừng xuất hiện.

## Đọc thêm

[PostgreSQL 16: Foreign keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK)
