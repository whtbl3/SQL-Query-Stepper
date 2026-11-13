# Thực hành: Đơn hàng và khách hàng

Đội chăm sóc khách hàng đang chuẩn bị chương trình khách hàng thân thiết. Trước khi gửi quà và ưu đãi, họ cần biết: ai mua nhiều nhất, khách hàng tập trung ở những thành phố nào, những đơn nào cần gọi điện xác nhận, và ai đã lâu không quay lại.

Mỗi câu hỏi dưới đây cần ghép `orders` với `customers`. Trước khi viết, hãy tự hỏi: câu hỏi cần "chỉ những khách **có** đơn" hay "**mọi** khách, kể cả người chưa mua"? Câu trả lời quyết định bạn dùng `JOIN` hay `LEFT JOIN`.

## Bài 1. Năm khách chi tiêu nhiều nhất

Tìm 5 khách có tổng tiền các đơn **đã giao** lớn nhất. Hiển thị `customer_id`, `full_name`, `city`, số đơn đã giao (`so_don`) và tổng tiền (`tong_tien`).

Gợi ý: chỉ cần những khách có đơn, nên `JOIN` là đủ. Mọi cột của khách xuất hiện trong `SELECT` đều phải có trong `GROUP BY`.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name, c.city,
       COUNT(*) AS so_don,
       SUM(o.total_amount) AS tong_tien
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'delivered'
GROUP BY c.customer_id, c.full_name, c.city
ORDER BY tong_tien DESC
LIMIT 5;
```

**Kết quả:**

| customer_id | full_name | city | so_don | tong_tien |
|---|---|---|---|---|
| 6 | Vũ Thị Em | TP. Hồ Chí Minh | 3 | 13540 |
| 9 | Ngô Quốc Khánh | Đà Nẵng | 2 | 10580 |
| 8 | Bùi Thị Hạnh | Hà Nội | 3 | 10290 |
| 4 | PHẠM THỊ DUNG  | Hà Nội | 3 | 9910 |
| 2 | trần thị bình | TP. Hồ Chí Minh | 4 | 7870 |

Khách 6 dẫn đầu với hơn 13,5 triệu đồng. Ở đây `COUNT(*)` đếm đúng số đơn, vì mỗi dòng ghép là một đơn. Nhưng nếu bạn nối thêm `order_items` "cho đầy đủ thông tin", `COUNT(*)` sẽ đếm dòng hàng và `SUM(o.total_amount)` sẽ bị thổi phồng, đúng như cái bẫy ở bài I09.

## Bài 2. Bức tranh theo thành phố

Với mỗi thành phố có khách hàng, hiển thị số khách (`so_khach`), số đơn không bị hủy (`so_don`) và doanh thu từ những đơn đó (`doanh_thu`). Những khách chưa mua vẫn phải được tính vào số khách của thành phố mình. Sắp `doanh_thu` giảm dần.

Gợi ý: bắt đầu từ `customers`. Sau khi nối, một khách có nhiều đơn sẽ xuất hiện trên nhiều dòng, vậy đếm số khách thế nào cho đúng?

**Lời giải**

```sql
SELECT c.city,
       COUNT(DISTINCT c.customer_id) AS so_khach,
       COUNT(o.order_id) AS so_don,
       SUM(o.total_amount) AS doanh_thu
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status <> 'cancelled'
GROUP BY c.city
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| city | so_khach | so_don | doanh_thu |
|---|---|---|---|
| Hà Nội | 5 | 12 | 26750 |
| TP. Hồ Chí Minh | 3 | 8 | 22180 |
| Đà Nẵng | 2 | 6 | 14800 |
| Nha Trang | 2 | 5 | 12980 |
| Cần Thơ | 2 | 1 | 990 |
| Hải Phòng | 1 | 2 | 890 |

Bài này cần ba kỹ năng của chương cùng lúc. `LEFT JOIN` giữ lại những khách chưa mua. Điều kiện trạng thái nằm ở `ON`, nên không làm mất ai. Và `COUNT(DISTINCT c.customer_id)` đếm mỗi khách một lần: Hà Nội có 5 khách, nhưng nếu dùng `COUNT(*)`, bạn sẽ nhận được 14, là số dòng ghép của thành phố này.

## Bài 3. Đơn online cần gọi xác nhận

Đơn đặt online là đơn không có nhân viên phụ trách. Liệt kê các đơn này kèm tên và số điện thoại của khách để gọi xác nhận: `order_id`, `order_date`, `status`, `full_name`, `phone`. Sắp theo ngày đặt.

Gợi ý: đơn online có `employee_id` là `NULL`. Bạn có cần đến bảng `employees` không?

**Lời giải**

```sql
SELECT o.order_id, o.order_date, o.status, c.full_name, c.phone
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.employee_id IS NULL
ORDER BY o.order_date;
```

**Kết quả:**

| order_id | order_date | status | full_name | phone |
|---|---|---|---|---|
| 3 | 2024-02-02 | delivered |   Lê Văn Cường | NULL |
| 8 | 2024-05-15 | delivered | trần thị bình | 0912345678 |
| 12 | 2024-07-19 | cancelled | Ngô Quốc Khánh | 0923456781 |
| 16 | 2024-11-11 | delivered | Vũ Thị Em | 0965432187 |
| 21 | 2025-02-10 | delivered |   Lê Văn Cường | NULL |
| 25 | 2025-05-30 | delivered | PHẠM THỊ DUNG  | 0987654321 |
| 30 | 2025-09-27 | cancelled | Hoàng  Minh Đức | 0978123456 |
| 33 | 2025-11-11 | delivered | Kiều Thị Quyên | 0978901234 |
| 37 | 2025-12-22 | pending | Đỗ Văn Giang | NULL |

Có 9 đơn online. Bài này không cần bảng `employees`. Nếu bạn nối thêm `JOIN employees e ON o.employee_id = e.employee_id` rồi lọc `e.employee_id IS NULL`, bạn sẽ nhận được 0 dòng, vì `JOIN` đã loại sẵn mọi đơn không có nhân viên. Để ý thêm: một vài khách trong danh sách không có số điện thoại, và đội chăm sóc sẽ cần liên hệ họ qua email.

## Bài 4. Lần mua gần nhất của từng khách

Với **mọi** khách hàng, hiển thị `customer_id`, `full_name`, ngày đặt đơn gần nhất (`don_gan_nhat`, tính mọi trạng thái) và số đơn (`so_don`). Khách chưa mua có `don_gan_nhat` là `NULL`. Sắp `don_gan_nhat` tăng dần, để những khách lâu chưa quay lại lên đầu, và đưa khách chưa mua xuống cuối.

Gợi ý: ngày gần nhất là ngày lớn nhất. Để chắc chắn `NULL` nằm cuối, hãy nói rõ điều đó trong `ORDER BY`, như bạn đã học ở bài B17.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name,
       MAX(o.order_date) AS don_gan_nhat,
       COUNT(o.order_id) AS so_don
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY don_gan_nhat NULLS LAST, c.customer_id;
```

**Kết quả:**

| customer_id | full_name | don_gan_nhat | so_don |
|---|---|---|---|
| 8 | Bùi Thị Hạnh | 2025-08-19 | 3 |
| 2 | trần thị bình | 2025-09-02 | 4 |
| 5 | Hoàng  Minh Đức | 2025-09-27 | 3 |
| 9 | Ngô Quốc Khánh | 2025-10-10 | 3 |
| 1 | Nguyễn Văn An | 2025-11-11 | 5 |
| 14 | Kiều Thị Quyên | 2025-11-11 | 2 |
| 3 |   Lê Văn Cường | 2025-11-28 | 4 |
| 10 | Dương Thị Lan | 2025-12-05 | 3 |

*… và 7 dòng nữa*

Khách 8 đứng đầu, với lần mua gần nhất từ tháng 8/2025. Hãy để ý khách 5: đơn gần nhất của khách này là một đơn **bị hủy**. Nếu đội chăm sóc chỉ muốn tính những lần mua thành công, hãy thêm điều kiện trạng thái vào `ON`, chứ không phải vào `WHERE`, để vẫn giữ đủ mọi khách.

Bốn bài, bốn câu hỏi kinh doanh, và lần nào bạn cũng phải chọn giữa `JOIN` và `LEFT JOIN`. Thói quen tự hỏi "có cần giữ những dòng không khớp không?" sẽ theo bạn trong mọi báo cáo sau này.
