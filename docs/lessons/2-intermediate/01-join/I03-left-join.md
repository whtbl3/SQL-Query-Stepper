# LEFT JOIN

*3 phút đọc*

Đội marketing nhờ bạn: "Cho chị danh sách **mọi** khách hàng và số đơn mỗi người đã đặt." Bạn dùng `INNER JOIN` như bài trước, và kết quả chỉ có 11 khách. Bốn khách chưa từng mua hàng đã biến mất. Trớ trêu thay, đó lại chính là những người đội marketing muốn chăm sóc nhất.

`LEFT JOIN` giải quyết vấn đề này: nó giữ lại **mọi** dòng của bảng bên trái, kể cả những dòng không tìm được dòng nào để ghép ở bảng bên phải.

## Cú pháp và ý nghĩa

![Bảng trái có khóa 1, 2, 3, bảng phải có 2, 3, 4. INNER JOIN giữ 2 dòng khớp; LEFT JOIN giữ thêm dòng 1 với bên phải là NULL; RIGHT JOIN giữ thêm dòng 4 với bên trái là NULL; FULL JOIN giữ cả bốn](images/intermediate-03/cac-loai-join.svg)

```sql
SELECT ...
FROM bảng_trái a
LEFT JOIN bảng_phải b ON a.khóa = b.khóa;
```

- Dòng của bảng trái **khớp** với bảng phải: được ghép như `INNER JOIN`.
- Dòng của bảng trái **không khớp** dòng nào: vẫn được giữ lại, và các cột của bảng phải là `NULL`.

Hãy xem các khách từ số 10 trở đi cùng đơn hàng của họ:

```sql
SELECT c.customer_id, c.full_name, o.order_id, o.order_date
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE c.customer_id >= 10
ORDER BY c.customer_id, o.order_id;
```

**Kết quả:**

| customer_id | full_name | order_id | order_date |
|---|---|---|---|
| 10 | Dương Thị Lan | 14 | 2024-09-25 |
| 10 | Dương Thị Lan | 24 | 2025-05-06 |
| 10 | Dương Thị Lan | 35 | 2025-12-05 |
| 11 | Lý Văn Minh | NULL | NULL |
| 12 | Trương Thị Ngân | NULL | NULL |
| 13 | Hồ Văn Phát | NULL | NULL |
| 14 | Kiều Thị Quyên | 26 | 2025-06-15 |
| 14 | Kiều Thị Quyên | 33 | 2025-11-11 |
| 15 | Lâm Văn Sơn | NULL | NULL |

Khách 11, 12, 13 và 15 chưa có đơn nào, nhưng vẫn xuất hiện trong kết quả, với `order_id` và `order_date` là `NULL`.

## Đếm "kể cả 0"

Giờ hãy trả lời yêu cầu của đội marketing:

```sql
SELECT c.customer_id, c.full_name,
       COUNT(o.order_id) AS so_don,
       COUNT(*) AS so_dong_ghep
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY so_don DESC, c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | so_dong_ghep |
|---|---|---|---|
| 1 | Nguyễn Văn An | 5 | 5 |
| 2 | trần thị bình | 4 | 4 |
| 3 |   Lê Văn Cường | 4 | 4 |
| 4 | PHẠM THỊ DUNG  | 4 | 4 |
| 6 | Vũ Thị Em | 4 | 4 |
| 5 | Hoàng  Minh Đức | 3 | 3 |
| 7 | Đỗ Văn Giang | 3 | 3 |
| 8 | Bùi Thị Hạnh | 3 | 3 |
| 9 | Ngô Quốc Khánh | 3 | 3 |
| 10 | Dương Thị Lan | 3 | 3 |
| 14 | Kiều Thị Quyên | 2 | 2 |
| 11 | Lý Văn Minh | 0 | 1 |
| 12 | Trương Thị Ngân | 0 | 1 |
| 13 | Hồ Văn Phát | 0 | 1 |
| 15 | Lâm Văn Sơn | 0 | 1 |

Hãy so sánh hai cột cuối:

- `COUNT(o.order_id)` đếm số đơn thật. Với khách chưa mua, `o.order_id` là `NULL`, nên kết quả là 0. Đây là con số đúng.
- `COUNT(*)` đếm số **dòng ghép**. Khách chưa mua vẫn có **1** dòng ghép, là dòng toàn `NULL` ở phía đơn hàng, nên kết quả là 1. Con số này sai.

> **Lưu ý.** Sau `LEFT JOIN`, muốn đếm số dòng khớp ở bảng phải, hãy đếm **một cột của bảng phải**, thường là khóa chính của nó. Dùng `COUNT(*)` ở đây là một trong những lỗi phổ biến nhất khi làm báo cáo.

## Bên nào là bên trái?

Bảng viết **trước** từ `LEFT JOIN` là bảng được giữ đủ. `customers LEFT JOIN orders` giữ mọi khách hàng; còn `orders LEFT JOIN customers` giữ mọi đơn hàng (và ở đây cho kết quả giống `INNER JOIN`, vì đơn nào cũng có khách). Quy tắc dễ nhớ: đặt bảng **cần có đủ** lên trước.

## Câu lệnh được xử lý như thế nào?

Hãy xem số nhân viên của từng phòng ban, kể cả phòng chưa có ai:

```sql
SELECT d.department_name, COUNT(e.employee_id) AS so_nv
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY so_nv DESC, d.department_name;
```

**Bước 1 – FROM departments d.** Hệ thống lấy 6 phòng ban.

**Bước 2 – LEFT JOIN employees e.** Mỗi phòng ban được ghép với các nhân viên của mình. Phòng Pháp chế không có ai, nên được giữ lại với các cột nhân viên là `NULL`. Còn thực tập sinh chưa có phòng thì **không** xuất hiện, vì bảng được giữ đủ ở đây là `departments`, không phải `employees`.

**Kết quả:**

| department_id | department_name | employee_id | full_name |
|---|---|---|---|
| 1 | Ban Giám đốc | 1 | Nguyễn Minh Quân |
| 2 | Kinh doanh | 2 | Trần Thu Hà |
| 2 | Kinh doanh | 6 | Đặng Thị Mai |
| 2 | Kinh doanh | 7 | Bùi Văn Long |
| 2 | Kinh doanh | 8 | Hoàng Anh Tuấn |
| 2 | Kinh doanh | 9 | Ngô Thị Hương |
| 3 | Kỹ thuật | 3 | Lê Hoàng Nam |
| 3 | Kỹ thuật | 10 | Đỗ Quang Huy |
| 3 | Kỹ thuật | 11 | Lý Thanh Tâm |
| 3 | Kỹ thuật | 12 | Trịnh Bảo Ngọc |
| 4 | Marketing | 4 | Phạm Ngọc Lan |
| 4 | Marketing | 13 | Phan Gia Bảo |
| 4 | Marketing | 14 | Mai Thùy Linh |
| 5 | Kho vận | 5 | Võ Đức Thịnh |
| 5 | Kho vận | 15 | Huỳnh Văn Phúc |
| 5 | Kho vận | 16 | Châu Ngọc Ánh |
| 6 | Pháp chế | NULL | NULL |

**Bước 3 – GROUP BY, SELECT COUNT(e.employee_id).** `COUNT(e.employee_id)` bỏ qua `NULL`, nên phòng Pháp chế có 0 nhân viên.

**Bước 4 – ORDER BY.** Phòng Kinh doanh, đông người nhất, đứng đầu.

**Kết quả:**

| department_name | so_nv |
|---|---|
| Kinh doanh | 5 |
| Kỹ thuật | 4 |
| Kho vận | 3 |
| Marketing | 3 |
| Ban Giám đốc | 1 |
| Pháp chế | 0 |

## Những điều cần cẩn thận

**LEFT JOIN chỉ giữ đủ một phía.** Nó giữ mọi dòng của bảng **trái**, còn dòng không khớp của bảng phải thì vẫn bị bỏ. Muốn giữ đủ cả hai phía, bạn sẽ cần `FULL OUTER JOIN` ở bài I17.

**Điều kiện trên bảng phải đặt ở WHERE.** Nếu bạn thêm `WHERE o.status = 'delivered'` sau `LEFT JOIN`, những khách chưa mua sẽ lại biến mất. Đây là cái bẫy quan trọng nhất của `LEFT JOIN`, và nó xứng đáng có riêng một bài: bài I05.

## Kết luận

`LEFT JOIN` giúp bạn không bỏ sót ai trong báo cáo:

- `LEFT JOIN` giữ mọi dòng của bảng trái; dòng không khớp có các cột của bảng phải là `NULL`;
- bảng viết trước `LEFT JOIN` là bảng được giữ đủ;
- để đếm "kể cả 0", hãy đếm một cột của bảng phải, đừng dùng `COUNT(*)`;
- `LEFT JOIN` chỉ giữ đủ một phía; muốn giữ đủ cả hai, dùng `FULL OUTER JOIN`.

## Quiz

### Câu 1

Có 15 khách hàng; 11 khách có tổng cộng 38 đơn, 4 khách chưa có đơn nào. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT c.customer_id, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id;
```

- A. 15
- B. 38
- C. 42
- D. 570

**Đáp án: C.** 38 dòng ghép cho các đơn hàng, cộng 4 dòng cho 4 khách chưa mua, với `order_id` là `NULL`.

**Kết quả:**

| customer_id | order_id |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |

*… và 39 dòng nữa*

### Câu 2

Khách 11 chưa có đơn nào. Trong kết quả dưới đây, `a` và `b` bằng bao nhiêu?

```sql
SELECT c.customer_id, COUNT(*) AS a, COUNT(o.order_id) AS b
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE c.customer_id = 11
GROUP BY c.customer_id;
```

- A. a = 0, b = 0
- B. a = 1, b = 0
- C. a = 1, b = 1
- D. a = 0, b = 1

**Đáp án: B.** Khách 11 có một dòng ghép, toàn `NULL` ở phía đơn hàng: `COUNT(*)` đếm dòng đó, còn `COUNT(o.order_id)` thì bỏ qua `NULL`.

**Kết quả:**

| customer_id | a | b |
|---|---|---|
| 11 | 1 | 0 |

### Câu 3

Bạn muốn danh sách **mọi sản phẩm** kèm tên nhà cung cấp, kể cả sản phẩm chưa rõ nhà cung cấp. Câu lệnh nào đúng?

- A. `FROM suppliers s LEFT JOIN products p ON p.supplier_id = s.supplier_id`
- B. `FROM products p LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id`
- C. `FROM products p JOIN suppliers s ON p.supplier_id = s.supplier_id`
- D. `FROM products p LEFT JOIN suppliers s ON p.product_id = s.supplier_id`

**Đáp án: B.** Bảng cần giữ đủ (`products`) phải đứng trước. A giữ đủ nhà cung cấp; C làm mất sản phẩm chưa rõ nhà cung cấp; D sai khóa nối.

### Câu 4

Với `departments LEFT JOIN employees`, thực tập sinh chưa được phân phòng có xuất hiện trong kết quả không?

- A. Có, với tên phòng là `NULL`
- B. Không, vì bảng được giữ đủ là `departments`
- C. Có, và được ghép với mọi phòng
- D. Tùy hệ quản trị

**Đáp án: B.** `LEFT JOIN` giữ đủ dòng của bảng trái. Một nhân viên không khớp với phòng nào thì không có chỗ trong kết quả.

### Câu 5

Sau `customers c LEFT JOIN orders o`, biểu thức nào đếm đúng số đơn của mỗi khách, kể cả những khách có 0 đơn?

- A. `COUNT(*)`
- B. `COUNT(c.customer_id)`
- C. `COUNT(o.order_id)`
- D. `SUM(o.order_id)`

**Đáp án: C.** Chỉ cột của bảng phải mới là `NULL` ở những khách chưa mua. A và B đều cho ra 1 với những khách này.

## Thực hành

### Bài 1. Số đơn của mọi khách hàng

Hiển thị **mọi** khách hàng cùng số đơn đã đặt (`so_don`, kể cả 0): `customer_id`, `full_name`, `so_don`. Sắp `so_don` giảm dần, rồi theo `customer_id`.

Gợi ý: đặt `customers` bên trái, `LEFT JOIN orders`, và đếm một cột của `orders`.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name, COUNT(o.order_id) AS so_don
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY so_don DESC, c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don |
|---|---|---|
| 1 | Nguyễn Văn An | 5 |
| 2 | trần thị bình | 4 |
| 3 |   Lê Văn Cường | 4 |
| 4 | PHẠM THỊ DUNG  | 4 |
| 6 | Vũ Thị Em | 4 |
| 5 | Hoàng  Minh Đức | 3 |

*… và 9 dòng nữa*

Kết quả có đủ 15 khách, trong đó khách 11, 12, 13 và 15 có 0 đơn. Nếu bạn dùng `JOIN`, bạn chỉ nhận được 11 dòng; nếu dùng `COUNT(*)`, những khách chưa mua sẽ có số đơn là 1.

### Bài 2. Nhân sự theo phòng ban, có tên phòng

Với **mọi** phòng ban, hiển thị `department_name`, `location`, số nhân viên (`so_nv`) và quỹ lương (`quy_luong`). Sắp theo `department_name`.

Gợi ý: đặt `departments` bên trái; dùng `COUNT(e.employee_id)` và `SUM(e.salary)`. Thử đoán trước: phòng không có nhân viên thì quỹ lương là bao nhiêu?

**Lời giải**

```sql
SELECT d.department_name, d.location,
       COUNT(e.employee_id) AS so_nv,
       SUM(e.salary) AS quy_luong
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_name, d.location
ORDER BY d.department_name;
```

**Kết quả:**

| department_name | location | so_nv | quy_luong |
|---|---|---|---|
| Ban Giám đốc | Hà Nội | 1 | 60000 |
| Kho vận | Đà Nẵng | 3 | 47000 |
| Kinh doanh | Hà Nội | 5 | 100000 |
| Kỹ thuật | TP. Hồ Chí Minh | 4 | 114000 |
| Marketing | TP. Hồ Chí Minh | 3 | 67000 |
| Pháp chế | Hà Nội | 0 | NULL |

Phòng Pháp chế có `so_nv` bằng 0 và `quy_luong` là `NULL`: tổng của "không có giá trị nào" là `NULL`, như bạn đã học ở bài B36. Lưu ý rằng `d.location` cũng phải có trong `GROUP BY`, vì nó xuất hiện trong `SELECT`.

### Bài 3. Sản phẩm và nhà cung cấp

Hiển thị **mọi** sản phẩm: `product_name`, `supplier_name` và `city` (thành phố của nhà cung cấp). Sắp theo `product_name`.

Gợi ý: đặt `products` bên trái và `LEFT JOIN suppliers` theo `supplier_id`.

**Lời giải**

```sql
SELECT p.product_name, s.supplier_name, s.city
FROM products p
LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
ORDER BY p.product_name;
```

**Kết quả:**

| product_name | supplier_name | city |
|---|---|---|
| Bình giữ nhiệt 500ml | NULL | NULL |
| Bộ dao nhà bếp | Gia dụng An Phú | Đà Nẵng |
| Chảo chống dính 26cm | Gia dụng An Phú | Đà Nẵng |
| Cáp sạc USB-C | Phụ kiện Tân Tiến | Cần Thơ |
| Hộp đựng tai nghe | Phụ kiện Tân Tiến | Cần Thơ |
| Máy xay sinh tố | Gia dụng An Phú | Đà Nẵng |

*… và 14 dòng nữa*

Kết quả có đủ 20 sản phẩm; "Bình giữ nhiệt 500ml" có hai cột cuối là `NULL` vì chưa rõ nhà cung cấp. Với `JOIN`, sản phẩm này sẽ bị mất.
