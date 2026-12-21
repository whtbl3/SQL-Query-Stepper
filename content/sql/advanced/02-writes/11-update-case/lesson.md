---
schema_version: 1
id: sql-advanced-update-case
title: Cập nhật có điều kiện bằng CASE
description: Áp dụng các mức thay đổi dựa trên cùng giá trị gốc và tránh việc nhiều
  UPDATE nối tiếp vô tình tác động lại một dòng.
order: 5
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-11
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-writes-from-joins
status: published
---

# Cập nhật có điều kiện bằng CASE

Giá dưới 100 cần tăng 10%, còn giá từ 100 trở lên tăng 5%. Mặt hàng giá 95 sẽ vượt mốc 100 sau lần tăng đầu. Nếu tách làm hai lần ghi theo giá đang có, nó có thể bị tăng lần nữa. Ta sẽ theo giá ban đầu của từng dòng qua một biểu thức `CASE`.

## UPDATE với CASE

### Chọn tỷ lệ tăng từ giá trước khi ghi

Lấy giá 95 và kiểm tra câu hỏi đầu tiên trong `CASE`. Điều kiện “dưới 100” đúng ngay ở giá cũ, nên dòng này đi qua nhánh tăng 10%. Sau đó làm tương tự với 100 để kiểm tra điểm ranh giới.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL
);
INSERT INTO demo_products VALUES (1, 95), (2, 100);
UPDATE demo_products
SET price = CASE
    WHEN price < 100 THEN price * 1.10
    ELSE price * 1.05
END
RETURNING product_id, price;
```

Giá 95 nhân 1,10 thành 104,50. Giá mới đã vượt mốc 100, nhưng việc chọn nhánh diễn ra một lần cho dòng này từ giá ban đầu. Dòng có giá đúng 100 đi qua `ELSE`, nên giá mới là 105,00. Hai dòng được phân loại và cập nhật bằng cùng một câu lệnh. Nếu tách thành hai câu `UPDATE`, câu thứ hai có thể nhìn thấy giá 104,50 do câu thứ nhất vừa ghi và xử lý nhầm lần nữa.

![95 đi vào nhánh dưới 100. Đúng tại 100, điều kiện < 100 sai nên dùng ELSE.](/images/lessons/sql-advanced-11-update-case.svg)

Điều gì xảy ra nếu chỉ muốn tăng nhóm dưới 100 và giữ nguyên các giá còn lại? Ta có thể chỉ chọn nhóm cần sửa bằng `WHERE`. Nếu vẫn đặt điều kiện trong `CASE` vì cần nhiều nhánh, cần diễn đạt rõ giá trả về cho trường hợp ngoài các nhánh ấy.

## CASE không có ELSE

### Theo dõi giá cũ đúng tại mốc 100

Giữ `WHEN` price < 100 THEN price * 1.10 và xóa `ELSE`. Giá 95 khớp và ra 104.50. Giá 100 bỏ qua nhánh `WHEN`. Hãy chạy biểu thức dưới dạng `SELECT` trước. Cột giá dự kiến của mã 2 sẽ là `NULL`, nên nếu đưa biểu thức đó vào `UPDATE`, ràng buộc `NOT NULL` của bảng sẽ từ chối cả câu lệnh.

```sql
SELECT product_id, price,
       CASE WHEN price < 100 THEN price * 1.10 END AS projected_price
FROM (VALUES (1, 95.00), (2, 100.00)) AS p(product_id, price)
ORDER BY product_id;
```

| product_id | price | projected_price |
| ---: | ---: | ---: |
| 1 | 95.00 | 104.50 |
| 2 | 100.00 | NULL |

So hai phương án sửa theo mục đích. `ELSE price` giữ 100 nhưng hàng 2 vẫn nằm trong tập ghi nếu không có `WHERE`. Thêm `WHERE price < 100` cho công việc chỉ dự định sửa nhóm dưới 100. Khi đó `RETURNING` trả một hàng, với mã 1 và 104.50. Đọc số hàng trả về cùng với giá mới để kiểm tra phạm vi ghi.

## WHERE và CASE có trách nhiệm khác nhau

WHERE chọn tập dòng được UPDATE. CASE chọn giá trị mới cho các dòng đó. Nếu chỉ muốn tác động một nhóm mã, giữ điều kiện mã trong WHERE; đừng cập nhật toàn bảng rồi trả lại giá cũ cho hầu hết dòng mà không có lý do.

Chạy một SELECT với cùng CASE trước giúp nhìn old_price và proposed_price bên cạnh nhau. Hãy thử giá 99,99, đúng 100 và 100,01 để kiểm tra biên. Với tiền, quy tắc làm tròn của kiểu cột cũng phải phù hợp yêu cầu.

Nếu chỉ cập nhật giá của cửa hàng X, `WHERE` `store_id` = 'X' quyết định dòng nào còn được xét. Giá 95 của cửa hàng Y không đổi dù lọt vào khoảng < 100. Với cửa hàng X, mã giá 95 và mã giá 100 có thể cùng được cập nhật nhưng vào hai nhánh tính khác nhau.

## CASE WHEN

### Tìm dòng sát ranh giới trước khi cập nhật

Viết bảng dự đoán gồm mã, giá cũ, hệ số và giá mới. Với mã 1, xét điều kiện trên 95, chọn 1,10 rồi lấy 104,50. Giá mới đã vượt 100 nhưng câu `CASE` của dòng đã chọn xong nhánh. Với mã 2, 100 không nhỏ hơn 100 nên dùng 1,05 và trả 105. Hãy chiếu `CASE` trong `SELECT` trước khi chuyển biểu thức đó vào SET. Nếu kết quả 100 thành 110, xem lại dấu < và <= trước khi tìm lỗi ở phép nhân.

Nếu thêm `WHEN` price < 50 sau `WHEN` price < 100, giá 40 đã vào nhánh đầu và không bao giờ đến nhánh mới. Đặt điều kiện hẹp trước. `WHERE` lại trả lời câu hỏi khác, chẳng hạn chỉ chọn sản phẩm cửa hàng X. Sản phẩm ngoài X không đến `CASE`; sản phẩm đúng phạm vi nhưng không thỏa `WHEN` nhận `ELSE`. Nếu bỏ `ELSE`, phép tính trả `NULL` cho chúng và bảng `NOT NULL` sẽ từ chối lệnh.

## Ghi nhớ

CASE giải quyết việc phân nhánh trong một lần tính, nhưng không tự làm job idempotent. Chạy lại ví dụ vẫn tăng thêm theo giá mới; nếu retry là khả năng thực tế, cần một thiết kế nhận biết lần áp dụng chính sách.

## Đọc thêm

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
