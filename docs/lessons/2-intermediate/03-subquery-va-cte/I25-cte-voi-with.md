# CTE với WITH

*3 phút đọc*

Đội marketing quay lại với một yêu cầu mới: "Cho chị danh sách những khách hàng chi tiêu **nhiều hơn mức trung bình**." Bạn đã biết cách tính tổng tiền của từng khách (một bảng dẫn xuất), và cách tính mức trung bình của những con số tổng đó (một bảng dẫn xuất nữa). Ghép lại, bạn được câu lệnh sau:

```sql
SELECT ct.customer_id, ct.tong_tien
FROM (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
) ct
WHERE ct.tong_tien > (
    SELECT AVG(tong_tien)
    FROM (
        SELECT customer_id, SUM(total_amount) AS tong_tien
        FROM orders
        WHERE status = 'delivered'
        GROUP BY customer_id
    ) ct2
)
ORDER BY ct.tong_tien DESC;
```

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |
| 4 | 9910 |
| 2 | 7870 |

Kết quả đúng, nhưng câu lệnh có hai vấn đề. Đoạn tính tổng tiền theo khách bị **viết lặp lại hai lần**: nếu sau này cần sửa điều kiện, bạn phải nhớ sửa ở cả hai chỗ. Và để hiểu câu lệnh, người đọc phải đọc **từ trong ra ngoài**, nhảy qua lại giữa các tầng ngoặc. SQL có một cách viết giải quyết cả hai vấn đề: **CTE** (Common Table Expression), bắt đầu bằng từ khóa `WITH`.

## Đặt tên cho một truy vấn con

CTE cho phép bạn đặt tên cho một truy vấn con **trước**, rồi dùng tên đó trong câu lệnh chính, như dùng một bảng:

```sql
WITH tên_cte AS (
    SELECT ...
)
SELECT ...
FROM tên_cte;
```

Đây là câu lệnh tính chi tiêu trung bình của bài I22, viết lại bằng CTE:

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
)
SELECT ROUND(AVG(tong_tien), 1) AS chi_tieu_tb, COUNT(*) AS so_khach
FROM chi_tieu;
```

**Kết quả:**

| chi_tieu_tb | so_khach |
|---|---|
| 6401.8 | 11 |

Kết quả giống hệt bài I22, nhưng câu lệnh giờ được đọc **từ trên xuống dưới**, theo đúng thứ tự suy nghĩ: "trước hết, tính chi tiêu của từng khách và gọi nó là `chi_tieu`; sau đó, lấy trung bình của `chi_tieu`".

## Dùng một CTE nhiều lần

Ưu điểm lớn nhất của CTE là một khi đã đặt tên, bạn có thể dùng nó **nhiều lần** trong câu lệnh chính. Đây là câu lệnh của đội marketing, viết lại bằng CTE, và có thêm tên khách:

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
)
SELECT c.customer_id, c.full_name, ct.tong_tien
FROM chi_tieu ct
JOIN customers c ON c.customer_id = ct.customer_id
WHERE ct.tong_tien > (SELECT AVG(tong_tien) FROM chi_tieu)
ORDER BY ct.tong_tien DESC;
```

**Kết quả:**

| customer_id | full_name | tong_tien |
|---|---|---|
| 6 | Vũ Thị Em | 13540 |
| 9 | Ngô Quốc Khánh | 10580 |
| 8 | Bùi Thị Hạnh | 10290 |
| 4 | PHẠM THỊ DUNG  | 9910 |
| 2 | trần thị bình | 7870 |

`chi_tieu` được dùng hai lần: một lần trong `FROM` để lấy từng khách, một lần trong truy vấn con để tính mức trung bình. Đoạn tính tổng tiền chỉ viết **một lần**, và muốn sửa thì chỉ cần sửa một chỗ. Trong `FROM`, bạn cũng có thể đặt alias cho CTE (`ct`) và nối nó với bảng khác, như với mọi bảng bình thường.

## Câu lệnh được xử lý như thế nào?

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
)
SELECT c.customer_id, c.full_name, ct.tong_tien
FROM chi_tieu ct
JOIN customers c ON c.customer_id = ct.customer_id
WHERE ct.tong_tien > (SELECT AVG(tong_tien) FROM chi_tieu)
ORDER BY ct.tong_tien DESC;
```

**Bước 1 – WITH chi_tieu AS (…).** Hệ thống định nghĩa bảng tạm `chi_tieu`: mỗi khách có đơn đã giao một dòng, tổng cộng 11 dòng.

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 1 | 5890 |
| 2 | 7870 |
| 3 | 3620 |
| 4 | 9910 |

*… và 7 dòng nữa*

**Bước 2 – Truy vấn con trên chi_tieu.** `SELECT AVG(tong_tien) FROM chi_tieu` cho ra khoảng 6401.8.

**Kết quả:**

| chi_tieu_tb |
|---|
| 6401.8 |

**Bước 3 – FROM chi_tieu ct JOIN customers c.** Mỗi dòng của `chi_tieu` được ghép với thông tin của khách tương ứng.

**Bước 4 – WHERE ct.tong_tien > 6401.8.** Còn lại 5 khách.

**Bước 5 – SELECT, ORDER BY.**

**Kết quả:**

| customer_id | full_name | tong_tien |
|---|---|---|
| 6 | Vũ Thị Em | 13540 |
| 9 | Ngô Quốc Khánh | 10580 |
| 8 | Bùi Thị Hạnh | 10290 |
| 4 | PHẠM THỊ DUNG  | 9910 |
| 2 | trần thị bình | 7870 |

## CTE sống được bao lâu?

CTE chỉ tồn tại **trong câu lệnh chứa nó**. Khi câu lệnh chạy xong, `chi_tieu` biến mất: nó không được lưu vào database, và câu lệnh tiếp theo không thể dùng lại nó. Nếu bạn chạy riêng `SELECT * FROM chi_tieu;` ở một câu lệnh mới, hệ thống sẽ báo lỗi không tìm thấy bảng có tên này. Muốn lưu một truy vấn để dùng lại nhiều lần, bạn sẽ cần đến **view**, ở khóa Advanced.

Vài điều nữa nên biết:

- **Chọn tên không trùng với bảng thật.** Nếu bạn đặt tên CTE là `orders`, câu lệnh chính sẽ dùng CTE thay vì bảng `orders` thật, và người đọc rất dễ nhầm.
- **Có thể đặt tên cột ngay sau tên CTE**, như `WITH chi_tieu (ma_khach, tong) AS (…)`. Cách này ít dùng hơn đặt alias bên trong, nhưng bạn có thể gặp khi đọc câu lệnh của người khác.
- **CTE và bảng dẫn xuất làm được cùng một việc.** Mọi bảng dẫn xuất đều có thể viết lại thành CTE. Hãy chọn CTE khi câu lệnh có nhiều bước, hoặc khi một kết quả trung gian được dùng nhiều lần; với một truy vấn con ngắn dùng một lần, bảng dẫn xuất vẫn hoàn toàn ổn.

> **Trên các hệ khác.** CTE có trên PostgreSQL, SQL Server, Oracle, SQLite và môi trường học. MySQL hỗ trợ CTE từ phiên bản 8.0; các phiên bản cũ hơn, như 5.7, vẫn còn chạy ở nhiều nơi, thì không. Nếu phải làm việc với một hệ cũ như vậy, bạn có thể viết lại CTE thành bảng dẫn xuất.

## Kết luận

CTE giúp những câu lệnh nhiều bước trở nên dễ đọc và dễ sửa:

- `WITH tên AS (truy vấn)` đặt tên cho một truy vấn con, rồi câu lệnh chính dùng tên đó như một bảng;
- câu lệnh có CTE được đọc từ trên xuống, theo đúng thứ tự các bước xử lý;
- một CTE có thể được dùng nhiều lần trong câu lệnh chính, nên không phải viết lặp lại một truy vấn con;
- CTE chỉ tồn tại trong câu lệnh chứa nó, không được lưu vào database;
- mọi bảng dẫn xuất đều có thể viết lại thành CTE; hãy chọn cách viết dễ đọc hơn.

## Quiz

### Câu 1

Ưu điểm chính của CTE so với bảng dẫn xuất là gì?

- A. CTE luôn chạy nhanh hơn
- B. CTE được đặt tên trước và có thể dùng nhiều lần, giúp câu lệnh dễ đọc và không phải viết lặp lại
- C. CTE được lưu vào database để dùng lại sau
- D. CTE cho phép lồng hàm tổng hợp

**Đáp án: B.** CTE không lưu vào database (C sai), và không phải lúc nào cũng nhanh hơn (A sai). Lợi ích chính là sự rõ ràng và tránh lặp lại.

### Câu 2

Câu lệnh sau trả về gì?

```sql
WITH so_don_khach AS (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
)
SELECT MAX(so_don) AS nhieu_nhat
FROM so_don_khach;
```

- A. 38
- B. 11
- C. 5
- D. 1

**Đáp án: C.** CTE đếm số đơn của từng khách; câu lệnh chính lấy giá trị lớn nhất, là 5 đơn của khách 1.

**Kết quả:**

| nhieu_nhat |
|---|
| 5 |

### Câu 3

Ngay sau câu lệnh ở Câu 2, bạn chạy một câu lệnh mới: `SELECT * FROM so_don_khach;`. Điều gì xảy ra?

- A. Trả về 11 dòng
- B. Trả về 1 dòng
- C. Báo lỗi, vì CTE chỉ tồn tại trong câu lệnh chứa nó
- D. Trả về 0 dòng

**Đáp án: C.** CTE không được lưu lại sau khi câu lệnh kết thúc.

### Câu 4

Trong câu lệnh sau, CTE `chi_tieu` được dùng mấy lần?

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    GROUP BY customer_id
)
SELECT customer_id
FROM chi_tieu
WHERE tong_tien > (SELECT AVG(tong_tien) FROM chi_tieu);
```

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: C.** Một lần trong `FROM` của câu lệnh chính, một lần trong truy vấn con tính mức trung bình. Phần định nghĩa sau `WITH` không phải là một lần dùng.

### Câu 5

Câu lệnh nào viết đúng cú pháp CTE?

- A. `SELECT * FROM t WITH t AS (SELECT 1 AS x);`
- B. `WITH t AS (SELECT 1 AS x) SELECT * FROM t;`
- C. `WITH (SELECT 1 AS x) AS t SELECT * FROM t;`
- D. `CTE t = (SELECT 1 AS x); SELECT * FROM t;`

**Đáp án: B.** `WITH` đứng đầu câu lệnh, tiếp theo là tên CTE, từ khóa `AS`, truy vấn trong ngoặc, rồi mới đến câu lệnh chính.

## Thực hành

### Bài 1. Phân bố khách hàng theo số đơn, viết bằng CTE

Viết lại bài thực hành "Phân bố khách hàng theo số đơn" của bài I22 bằng CTE: hiển thị `so_don` và số khách tương ứng (`so_khach`), sắp theo `so_don`.

Gợi ý: phần đếm số đơn theo khách trở thành CTE; câu lệnh chính nhóm theo `so_don`.

**Lời giải**

```sql
WITH so_don_khach AS (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
)
SELECT so_don, COUNT(*) AS so_khach
FROM so_don_khach
GROUP BY so_don
ORDER BY so_don;
```

**Kết quả:**

| so_don | so_khach |
|---|---|
| 2 | 1 |
| 3 | 5 |
| 4 | 4 |
| 5 | 1 |

Cùng kết quả với bài I22. Hãy đặt hai cách viết cạnh nhau và tự hỏi: cách nào bạn đọc hiểu nhanh hơn? Với hai bước như thế này, khác biệt chưa lớn; khi có ba, bốn bước, như ở bài sau, CTE sẽ cho thấy ưu thế rõ rệt.

### Bài 2. Sản phẩm bán chạy hơn mức trung bình

Với mỗi sản phẩm đã bán (chỉ tính đơn không bị hủy), tính tổng số lượng bán. Liệt kê những sản phẩm có số lượng bán **cao hơn mức trung bình** của các sản phẩm đã bán: `product_name`, `so_luong`. Sắp `so_luong` giảm dần, rồi theo `product_name`.

Gợi ý: CTE `ban_hang` tính số lượng bán theo `product_id`; câu lệnh chính nối nó với `products` để lấy tên, và so sánh với `AVG` trên chính CTE đó.

**Lời giải**

```sql
WITH ban_hang AS (
    SELECT oi.product_id, SUM(oi.quantity) AS so_luong
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
)
SELECT p.product_name, bh.so_luong
FROM ban_hang bh
JOIN products p ON p.product_id = bh.product_id
WHERE bh.so_luong > (SELECT AVG(so_luong) FROM ban_hang)
ORDER BY bh.so_luong DESC, p.product_name;
```

**Kết quả:**

| product_name | so_luong |
|---|---|
| Áo thun nam basic | 9 |
| Bình giữ nhiệt 500ml | 7 |
| Cáp sạc USB-C | 6 |
| Tai nghe Bluetooth Q2 | 6 |
| Quần jean nam | 5 |
| Áo sơ mi nữ | 5 |
| Điện thoại Nova 5 | 5 |
| Ốp lưng điện thoại | 5 |

Trung bình mỗi sản phẩm đã bán được khoảng 4,4 chiếc, và 8 sản phẩm vượt mức đó. Cũng như trong bài, CTE được dùng hai lần: lấy từng sản phẩm, và tính mức trung bình.

### Bài 3. Tháng có doanh thu cao nhất

Tính doanh thu (đơn không bị hủy) theo từng tháng, rồi tìm (các) tháng có doanh thu cao nhất: `nam`, `thang`, `doanh_thu`.

Gợi ý: CTE `doanh_thu_thang` nhóm theo năm và tháng, bằng `EXTRACT` như ở bài B42. Câu lệnh chính giữ những tháng có doanh thu bằng `MAX` của chính CTE đó.

**Lời giải**

```sql
WITH doanh_thu_thang AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
)
SELECT nam, thang, doanh_thu
FROM doanh_thu_thang
WHERE doanh_thu = (SELECT MAX(doanh_thu) FROM doanh_thu_thang);
```

**Kết quả:**

| nam | thang | doanh_thu |
|---|---|---|
| 2025 | 10 | 9110 |

Tháng 10/2025 có doanh thu cao nhất, hơn 9,1 triệu đồng. So với `ORDER BY doanh_thu DESC LIMIT 1`, cách viết này trả về đủ mọi tháng nếu có đồng hạng. Để ý rằng trong CTE, `GROUP BY` lặp lại nguyên biểu thức `EXTRACT`, chứ không dùng alias `nam`, `thang`, để câu lệnh chạy được trên mọi hệ quản trị.
