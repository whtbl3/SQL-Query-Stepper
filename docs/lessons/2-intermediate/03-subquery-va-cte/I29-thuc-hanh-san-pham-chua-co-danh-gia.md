# Thực hành: Sản phẩm chưa có đánh giá

Đánh giá của khách hàng là "tài sản" quý của một cửa hàng online: người mua mới thường đọc nhận xét trước khi quyết định. Đội marketing muốn chạy một chiến dịch "Viết đánh giá, nhận quà", và cần bạn trả lời vài câu hỏi: sản phẩm nào còn trống đánh giá, nên nhắc khách nào viết đánh giá cho sản phẩm nào, và những sản phẩm nào đang bị chấm điểm thấp hơn mặt bằng chung.

Phần lớn các câu hỏi này có dạng "có hay chưa có", nên `EXISTS` và `NOT EXISTS` sẽ là công cụ chính. Ở bài cuối, bạn sẽ cần thêm một CTE.

## Bài 1. Sản phẩm chưa có đánh giá nào

Liệt kê những sản phẩm chưa có đánh giá nào: `product_id`, `product_name`. Sắp theo `product_id`. Dùng `NOT EXISTS`.

Gợi ý: với mỗi sản phẩm, truy vấn con tìm các đánh giá của chính sản phẩm đó.

**Lời giải**

```sql
SELECT p.product_id, p.product_name
FROM products p
WHERE NOT EXISTS (
    SELECT 1
    FROM reviews r
    WHERE r.product_id = p.product_id
)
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
| 18 | Áo len cổ lọ |
| 19 | Bình giữ nhiệt 500ml |
| 20 | Đồng hồ thông minh Fit |

Có 9 sản phẩm. Đây cũng chính là kết quả của câu hỏi trắc nghiệm về `LEFT JOIN … IS NULL` ở bài I05. Ba cách viết, `NOT EXISTS`, `LEFT JOIN … IS NULL` và `NOT IN`, đều cho cùng kết quả ở đây, vì cột `product_id` của bảng `reviews` không có `NULL`. Nhưng `NOT EXISTS` là cách duy nhất bạn không phải bận tâm đến điều đó.

## Bài 2. Đã giao tới khách nhưng chưa có đánh giá

Một sản phẩm chưa từng đến tay khách hàng thì đương nhiên chưa thể có đánh giá. Đội marketing chỉ quan tâm những sản phẩm **đã nằm trong ít nhất một đơn đã giao** mà vẫn chưa có đánh giá nào: `product_id`, `product_name`, sắp theo `product_id`.

Gợi ý: một `EXISTS` cho điều kiện "đã giao", một `NOT EXISTS` cho điều kiện "chưa có đánh giá". Truy vấn con của `EXISTS` cần nối `order_items` với `orders` để biết trạng thái đơn.

**Lời giải**

```sql
SELECT p.product_id, p.product_name
FROM products p
WHERE EXISTS (
        SELECT 1
        FROM order_items oi
        JOIN orders o ON o.order_id = oi.order_id
        WHERE oi.product_id = p.product_id
          AND o.status = 'delivered'
      )
  AND NOT EXISTS (
        SELECT 1
        FROM reviews r
        WHERE r.product_id = p.product_id
      )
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

Còn 7 sản phẩm: hai sản phẩm chưa từng được bán, "Áo len cổ lọ" và "Đồng hồ thông minh Fit", đã được loại ra. Đây là những sản phẩm đáng để đội marketing tập trung, vì đã có khách dùng thật mà chưa ai chia sẻ cảm nhận.

## Bài 3. Nhắc khách viết đánh giá

Với mỗi lần mua hàng thành công, đội marketing muốn gửi lời nhắc tới khách, nhưng chỉ khi khách **chưa** đánh giá chính sản phẩm đó. Liệt kê mọi cặp (khách, sản phẩm) như vậy: `customer_id`, `product_id`, mỗi cặp một lần. Sắp theo `customer_id`, rồi `product_id`.

Gợi ý: lấy các cặp (khách, sản phẩm) từ những đơn đã giao. Truy vấn con của `NOT EXISTS` cần khớp **cả hai** cột: cùng khách **và** cùng sản phẩm. Một khách có thể mua một sản phẩm nhiều lần, vậy cần gì để mỗi cặp chỉ xuất hiện một lần?

**Lời giải**

```sql
SELECT DISTINCT o.customer_id, oi.product_id
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'delivered'
  AND NOT EXISTS (
        SELECT 1
        FROM reviews r
        WHERE r.customer_id = o.customer_id
          AND r.product_id = oi.product_id
      )
ORDER BY o.customer_id, oi.product_id;
```

**Kết quả:**

| customer_id | product_id |
|---|---|
| 1 | 2 |
| 1 | 5 |
| 1 | 8 |
| 1 | 16 |
| 2 | 10 |
| 2 | 11 |
| 2 | 17 |
| 3 | 14 |

*… và 21 dòng nữa*

Có 29 lời nhắc cần gửi. Một cách kiểm tra chéo: các đơn đã giao tạo ra 49 cặp (khách, sản phẩm) khác nhau, và cả 20 đánh giá đều thuộc về một trong những cặp đó, nên 49 − 20 = 29. Điều kiện tương quan trên hai cột là điểm mấu chốt: nếu chỉ viết `r.customer_id = o.customer_id`, bạn sẽ bỏ qua mọi khách đã từng đánh giá bất kỳ sản phẩm nào, kể cả khi họ chưa đánh giá sản phẩm vừa mua.

## Bài 4. Sản phẩm bị chấm điểm thấp

Điểm trung bình của mọi đánh giá trong cửa hàng là 4,05 sao. Liệt kê những sản phẩm có điểm trung bình **thấp hơn** mức chung đó: `product_name`, số lượt đánh giá (`so_danh_gia`) và điểm trung bình của sản phẩm (`diem_tb`, làm tròn hai chữ số thập phân). Sắp `diem_tb` tăng dần, rồi theo `product_name`.

Gợi ý: một CTE tính số lượt và điểm trung bình theo sản phẩm; câu lệnh chính so sánh với một truy vấn con tính điểm trung bình trên **toàn bộ** bảng `reviews`.

**Lời giải**

```sql
WITH diem_sp AS (
    SELECT product_id, COUNT(*) AS so_danh_gia, AVG(rating) AS diem_tb
    FROM reviews
    GROUP BY product_id
)
SELECT p.product_name, d.so_danh_gia, ROUND(d.diem_tb, 2) AS diem_tb
FROM diem_sp d
JOIN products p ON p.product_id = d.product_id
WHERE d.diem_tb < (SELECT AVG(rating) FROM reviews)
ORDER BY d.diem_tb, p.product_name;
```

**Kết quả:**

| product_name | so_danh_gia | diem_tb |
|---|---|---|
| Tai nghe chụp tai Studio | 1 | 2.0 |
| Ốp lưng điện thoại | 1 | 3.0 |
| Quần jean nam | 2 | 3.5 |
| Tai nghe Bluetooth Q2 | 3 | 3.67 |
| Áo sơ mi nữ | 1 | 4.0 |
| Điện thoại Nova 5 | 3 | 4.0 |

Có 6 sản phẩm, đứng đầu là "Tai nghe chụp tai Studio" với chỉ 2 sao. Hãy để ý con số `so_danh_gia`: một sản phẩm có một đánh giá 2 sao chưa chắc đã tệ, nhưng một sản phẩm có ba đánh giá trung bình 3,67 thì đáng để xem xét hơn.

Có một điểm tinh tế: mức "trung bình chung" ở đây là trung bình của **20 đánh giá** (4,05). Nếu bạn lấy trung bình của **11 điểm trung bình sản phẩm**, bằng `SELECT AVG(diem_tb) FROM diem_sp`, bạn sẽ nhận được khoảng 3,98, vì mỗi sản phẩm lúc đó được tính ngang nhau, bất kể có bao nhiêu đánh giá. Cả hai con số đều có ý nghĩa, nhưng chúng trả lời hai câu hỏi khác nhau, nên khi báo cáo, hãy nói rõ bạn đang dùng mức trung bình nào.

Câu hỏi "có hay chưa có" xuất hiện ở khắp nơi trong công việc với dữ liệu. Với `EXISTS` và `NOT EXISTS`, bạn có thể trả lời chúng một cách chính xác, kể cả khi điều kiện "có" cần đến nhiều bảng và nhiều cột.
