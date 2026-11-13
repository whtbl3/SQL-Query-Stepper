# Thực hành: Khách hàng chưa mua

Trong kinh doanh, những câu hỏi "ai **chưa** …" thường quan trọng không kém những câu hỏi "ai đã …". Khách chưa mua cần được chăm sóc, nhân viên vắng đơn cần được hỗ trợ, sản phẩm đã bán mà chưa ai đánh giá cần được nhắc khách để lại nhận xét.

Ở bài I05, bạn đã thấy mẫu câu lệnh để trả lời những câu hỏi như vậy:

```sql
SELECT ...
FROM bảng_A a
LEFT JOIN bảng_B b ON b.khóa = a.khóa [AND điều_kiện_trên_B]
WHERE b.khóa_chính IS NULL;
```

`LEFT JOIN` giữ lại mọi dòng của A; những dòng không tìm được dòng khớp nào ở B có các cột của B là `NULL`, và `WHERE … IS NULL` giữ lại đúng những dòng đó. Kỹ thuật này thường được gọi là **anti-join**. Hãy kiểm tra `IS NULL` trên một cột **không bao giờ** `NULL` khi có dòng khớp, thường là khóa chính của B.

## Bài 1. Nhà cung cấp chưa có sản phẩm

Liệt kê những nhà cung cấp chưa cung cấp sản phẩm nào cho cửa hàng: `supplier_id`, `supplier_name`, `city`.

Gợi ý: bảng cần giữ đủ ở đây là bảng nào, `suppliers` hay `products`?

**Lời giải**

```sql
SELECT s.supplier_id, s.supplier_name, s.city
FROM suppliers s
LEFT JOIN products p ON p.supplier_id = s.supplier_id
WHERE p.product_id IS NULL;
```

**Kết quả:**

| supplier_id | supplier_name | city |
|---|---|---|
| 6 | Linh kiện Bắc Hà | Hải Phòng |

Chỉ có "Linh kiện Bắc Hà". Chiều của phép nối rất quan trọng: nếu bạn viết `FROM products p LEFT JOIN suppliers s … WHERE s.supplier_id IS NULL`, câu lệnh vẫn chạy, nhưng nó trả lời một câu hỏi khác hẳn: sản phẩm nào **chưa rõ nhà cung cấp**, và bạn sẽ nhận được "Bình giữ nhiệt 500ml".

## Bài 2. Khách chưa có đơn đã giao trong năm 2025

Liệt kê những khách **chưa có đơn đã giao nào trong năm 2025**: `customer_id`, `full_name`, sắp theo `customer_id`. Những khách này có thể đã mua năm 2024, hoặc có đơn năm 2025 nhưng đơn đó bị hủy hay chưa giao, hoặc chưa từng mua.

Gợi ý: "đã giao" và "năm 2025" là điều kiện trên bảng phải, đặt ở đâu? Còn điều kiện "không ghép được đơn nào" đặt ở đâu?

**Lời giải**

```sql
SELECT c.customer_id, c.full_name
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status = 'delivered'
      AND o.order_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 5 | Hoàng  Minh Đức |
| 7 | Đỗ Văn Giang |
| 11 | Lý Văn Minh |
| 12 | Trương Thị Ngân |
| 13 | Hồ Văn Phát |
| 15 | Lâm Văn Sơn |

Có 6 khách: khách 5 và 7 (có đơn năm 2025 nhưng không đơn nào đã giao), cùng bốn khách chưa từng mua. Câu lệnh này kết hợp cả hai bài học của I05: điều kiện trên `orders` đặt ở `ON` để chọn đơn nào được ghép, còn `IS NULL` đặt ở `WHERE` để giữ những khách không ghép được. Nếu bạn chuyển `o.status = 'delivered'` xuống `WHERE`, kết quả sẽ là 0 dòng: ở những dòng có `o.order_id` là `NULL` thì `o.status` cũng là `NULL`, nên hai điều kiện không bao giờ cùng đúng.

## Bài 3. Nhân viên kinh doanh vắng đơn

Trưởng phòng Kinh doanh muốn biết những nhân viên **trong phòng** (mã phòng 2) không phụ trách đơn nào trong **quý 1/2025**, không tính đơn bị hủy. Hiển thị `employee_id`, `full_name`, sắp theo `employee_id`.

Gợi ý: bài này có ba loại điều kiện. Điều kiện phòng ban nằm trên bảng nào? Điều kiện về ngày và trạng thái nằm trên bảng nào?

**Lời giải**

```sql
SELECT e.employee_id, e.full_name
FROM employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
      AND o.order_date BETWEEN DATE '2025-01-01' AND DATE '2025-03-31'
WHERE e.department_id = 2
  AND o.order_id IS NULL
ORDER BY e.employee_id;
```

**Kết quả:**

| employee_id | full_name |
|---|---|
| 2 | Trần Thu Hà |
| 7 | Bùi Văn Long |
| 9 | Ngô Thị Hương |

Có 3 người, trong đó có trưởng phòng Trần Thu Hà, người vốn không trực tiếp bán hàng. Mỗi điều kiện ở đúng chỗ của nó: phòng ban là điều kiện trên bảng **trái** nên ở `WHERE`; ngày và trạng thái là điều kiện trên bảng **phải** nên ở `ON`; còn `IS NULL` ở `WHERE` để giữ những người không ghép được. Nếu bạn lỡ đặt `e.department_id = 2` vào `ON`, bạn sẽ nhận được 15 dòng, gồm cả nhân viên các phòng khác, vì điều kiện trên bảng trái đặt ở `ON` không lọc được ai.

## Bài 4. Sản phẩm đã bán nhưng chưa có đánh giá

Liệt kê những sản phẩm **đã bán** (có trong ít nhất một dòng hàng) nhưng **chưa có đánh giá nào**, để nhắc khách để lại nhận xét: `product_id`, `product_name`, sắp theo `product_id`.

Gợi ý: có hai điều kiện, "có dòng khớp ở `order_items`" và "không có dòng khớp ở `reviews`". Mỗi điều kiện ứng với một kiểu nối khác nhau. Và một sản phẩm bán nhiều lần sẽ xuất hiện nhiều lần.

**Lời giải**

```sql
SELECT DISTINCT p.product_id, p.product_name
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
LEFT JOIN reviews r ON r.product_id = p.product_id
WHERE r.review_id IS NULL
ORDER BY p.product_id;
```

**Kết quả:**

| product_id | product_name |
|---|---|
| 3 | Áo khoác gió |
| 5 | Quần short thể thao |
| 9 | Hộp đựng tai nghe |
| 10 | Sạc nhanh 20W |
| 11 | Cáp sạc USB-C |
| 14 | Chảo chống dính 26cm |
| 19 | Bình giữ nhiệt 500ml |

Có 7 sản phẩm. `JOIN order_items` chỉ giữ sản phẩm đã bán, còn `LEFT JOIN reviews … IS NULL` giữ những sản phẩm chưa có đánh giá. Nếu quên `DISTINCT`, bạn sẽ nhận 22 dòng, mỗi dòng ứng với một lần bán. Còn nếu bỏ hẳn bước nối với `order_items`, kết quả sẽ có 9 sản phẩm, thêm hai sản phẩm chưa từng bán, và đương nhiên những sản phẩm đó chưa có ai đánh giá.

`LEFT JOIN … IS NULL` là cách đầu tiên để trả lời câu hỏi "chưa có". Ở chương Subquery, bạn sẽ học thêm `NOT EXISTS`, một cách viết khác cho cùng câu hỏi, cùng một cái bẫy đáng nhớ của `NOT IN` khi gặp `NULL`.
