---
schema_version: 1
id: sql-advanced-chapter-lab-16
title: "Cập nhật giá hàng loạt"
description: "Ghép bảng sản phẩm với tệp giá và kiểm tra các mã được sửa."
order: 10
estimated_minutes: 10
time_breakdown:
  reading: 3
  practice: 7
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-16
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-lab-15
status: published
---

# Cập nhật giá hàng loạt

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Tệp gửi giá mới 12 cho mã 1 và 30 cho mã 3. Kho đang có mã 1 giá 10 và mã 2 giá 20. Hãy tìm mã nào đổi giá, rồi lập danh sách giá từ tệp chưa ghi được vào kho.

## UPDATE ... FROM

### Kiểm tra sản phẩm nào khớp tệp giá

Ở bảng `lab_products`, cột `price` là giá đang dùng. Ở bảng `lab_prices`, cột `new_price` là giá từ tệp. Hình nối hai dòng cùng mã 1. Kết quả ghép có một dòng, đủ cả giá 10 đang lưu và giá 12 từ tệp.

![Hai bảng ghép được đúng mã sản phẩm 1. Mã 3 có giá 30 trong tệp nhưng chưa có dòng trong bảng sản phẩm.](/images/lessons/sql-advanced-16-chapter-lab.svg)

```sql
CREATE TEMP TABLE lab_products (product_id integer PRIMARY KEY, price numeric NOT NULL);
CREATE TEMP TABLE lab_prices (product_id integer PRIMARY KEY, new_price numeric NOT NULL);
INSERT INTO lab_products VALUES (1, 10), (2, 20);
INSERT INTO lab_prices VALUES (1, 12), (3, 30);
SELECT p.product_id, p.price, s.new_price
FROM lab_products p JOIN lab_prices s USING (product_id);
UPDATE lab_products p
SET price = s.new_price
FROM lab_prices s
WHERE p.product_id = s.product_id
RETURNING p.product_id, p.price;
```

Chỉ mã 1 chuyển từ 10 sang 12. Mã 2 giữ giá 20. Thử tự viết phép đối chiếu ngược từ bảng nhập để tìm mã 3 trước khi gửi báo cáo nhập.

## LEFT JOIN để đối chiếu

### Tìm giá bị bỏ qua trước khi báo nhập thành công

`SELECT` theo `INNER JOIN` cho một dòng mã 1. Nó đủ để kiểm tra giá cũ và mới cho phần sẽ ghi, nhưng không cho biết giá nào của file bị bỏ qua. Để trả lời phần đó, bắt đầu từ lab_prices ở bên trái rồi ghép lab_products ở bên phải. Mã 1 có đích, mã 3 nhận cột phía sản phẩm là `NULL`. Lọc theo khóa của bảng đích để lập báo cáo mã chưa tìm được. Sau khi ghi, kiểm tra cả sản phẩm 2 vẫn giá 20, dù nó không xuất hiện trong `RETURNING`.

Nếu file có lặp mã, `COUNT` theo `product_id` của nguồn trước khi ghép. Hai dòng nguồn cho cùng đích phải được xử lý dựa trên ngày hiệu lực hoặc bị từ chối. Thêm `DISTINCT` lên các cặp (id, new_price) không xử lý được trường hợp cùng mã nhưng hai giá khác nhau.

Chạy câu đọc dưới đây sau lần cập nhật. Bắt đầu từ tệp giá để giữ cả mã 3. Điều kiện cuối chỉ lấy các dòng không tìm được mã ở bảng sản phẩm.

```sql
SELECT s.product_id, s.new_price
FROM lab_prices AS s
LEFT JOIN lab_products AS p ON p.product_id = s.product_id
WHERE p.product_id IS NULL
ORDER BY s.product_id;
```

**Dòng trong tệp chưa có sản phẩm tương ứng**

| product_id | new_price |
| --- | --- |
| 3 | 30 |
