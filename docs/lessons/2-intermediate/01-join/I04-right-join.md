# RIGHT JOIN và khi nào đổi chiều thành LEFT JOIN

*3 phút đọc*

Nếu đã có `LEFT JOIN` giữ đủ bảng bên trái, thì chắc hẳn cũng có một phép nối giữ đủ bảng bên **phải**. Đúng vậy, đó là `RIGHT JOIN`. Bạn sẽ gặp nó trong câu lệnh của đồng nghiệp, trong tài liệu cũ, hay trong những câu SQL được công cụ tự động sinh ra.

Bài này giúp bạn đọc hiểu `RIGHT JOIN`, chuyển nó thành `LEFT JOIN` tương đương, và hiểu vì sao trong thực tế, người ta gần như luôn viết `LEFT JOIN`.

## RIGHT JOIN là LEFT JOIN nhìn từ phía kia

`A RIGHT JOIN B ON ...` giữ **mọi dòng của B**. Dòng của A không khớp thì bị bỏ; dòng của B không khớp thì các cột của A là `NULL`. Nói cách khác:

```text
A RIGHT JOIN B ON điều_kiện   ≡   B LEFT JOIN A ON điều_kiện
```

Hai câu lệnh dưới đây cho cùng một kết quả: mọi phòng ban, kèm nhân viên nếu có.

```sql
SELECT d.department_name, e.full_name
FROM employees e
RIGHT JOIN departments d ON e.department_id = d.department_id
ORDER BY d.department_name, e.full_name;
```

**Kết quả:**

| department_name | full_name |
|---|---|
| Ban Giám đốc | Nguyễn Minh Quân |
| Kho vận | Châu Ngọc Ánh |
| Kho vận | Huỳnh Văn Phúc |
| Kho vận | Võ Đức Thịnh |

*… và 13 dòng nữa*

```sql
SELECT d.department_name, e.full_name
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
ORDER BY d.department_name, e.full_name;
```

**Kết quả:**

| department_name | full_name |
|---|---|
| Ban Giám đốc | Nguyễn Minh Quân |
| Kho vận | Châu Ngọc Ánh |
| Kho vận | Huỳnh Văn Phúc |
| Kho vận | Võ Đức Thịnh |

*… và 13 dòng nữa*

## Vì sao nên viết LEFT JOIN?

Hai cách viết cho cùng kết quả, nhưng `LEFT JOIN` dễ đọc hơn rất nhiều, vì ba lý do:

- **Người đọc đọc từ trên xuống.** Bảng đầu tiên trong `FROM` giống như "nhân vật chính" của câu lệnh. Với `LEFT JOIN`, nhân vật chính luôn là bảng được giữ đủ.
- **Câu lệnh nhiều bảng sẽ rối.** Khi câu lệnh có ba, bốn bảng, trộn lẫn `LEFT` và `RIGHT` khiến rất khó biết bảng nào thật sự được giữ đủ.
- **Không phải hệ nào cũng hỗ trợ.** SQLite chỉ có `RIGHT JOIN` từ bản 3.39 (năm 2022).

> **Quy tắc của khóa học.** Đặt bảng cần giữ đủ lên trước và dùng `LEFT JOIN`. Chỉ dùng `RIGHT JOIN` khi đọc hoặc sửa câu lệnh có sẵn.

## Cách đổi chiều

Chuyển một `RIGHT JOIN` thành `LEFT JOIN` chỉ cần ba bước:

1. Đổi chỗ hai bảng trong `FROM ... RIGHT JOIN ...`.
2. Đổi `RIGHT` thành `LEFT`.
3. Giữ nguyên điều kiện `ON`, vì phép so sánh bằng không phụ thuộc thứ tự hai vế.

## Câu lệnh được xử lý như thế nào?

Hãy xem những danh mục gốc và sản phẩm của chúng:

```sql
SELECT c.category_name, p.product_name
FROM products p
RIGHT JOIN categories c ON p.category_id = c.category_id
WHERE c.parent_id IS NULL
ORDER BY c.category_name;
```

**Bước 1 – FROM products p RIGHT JOIN categories c.** Bảng được giữ đủ là `categories`, bảng bên phải. Vì sản phẩm chỉ gắn với danh mục **con**, các danh mục gốc như Thời trang, Điện tử, Gia dụng, Sách không khớp với sản phẩm nào, và có `product_name` là `NULL`. Bảng ghép có 24 dòng; dưới đây là 8 dòng đầu:

**Kết quả:**

| category_id | category_name | parent_id | product_name |
|---|---|---|---|
| 1 | Thời trang | NULL | NULL |
| 2 | Điện tử | NULL | NULL |
| 3 | Gia dụng | NULL | NULL |
| 4 | Áo | 1 | Áo khoác gió |
| 4 | Áo | 1 | Áo len cổ lọ |
| 4 | Áo | 1 | Áo sơ mi nữ |
| 4 | Áo | 1 | Áo thun nam basic |
| 5 | Quần | 1 | Quần jean nam |

*… và 16 dòng nữa*

**Bước 2 – WHERE c.parent_id IS NULL.** Chỉ giữ lại 4 danh mục gốc.

**Bước 3 – SELECT, ORDER BY.**

**Kết quả:**

| category_name | product_name |
|---|---|
| Gia dụng | NULL |
| Sách | NULL |
| Thời trang | NULL |
| Điện tử | NULL |

Kết quả cho thấy cách cửa hàng gắn sản phẩm: sản phẩm thuộc về danh mục con, không thuộc trực tiếp danh mục gốc. Muốn tính "sản phẩm của từng danh mục gốc", bạn cần nối thêm một bước qua `parent_id`, như ở bài I12.

## Hai lỗi hay gặp

**Đổi chiều mà quên đổi chỗ bảng.** `FROM employees e LEFT JOIN departments d` **không** tương đương với `FROM employees e RIGHT JOIN departments d`: câu đầu giữ đủ nhân viên, câu sau giữ đủ phòng ban.

**Trộn LEFT và RIGHT trong một câu lệnh.** `A LEFT JOIN B ... RIGHT JOIN C ...` được xử lý từ trái sang phải thành `(A LEFT JOIN B) RIGHT JOIN C`, tức là cuối cùng chỉ giữ đủ C, và có thể làm mất dòng của A. Khi gặp câu lệnh như vậy, hãy viết lại toàn bộ bằng `LEFT JOIN`, với bảng cần giữ đủ ở đầu.

## Kết luận

`RIGHT JOIN` không có gì khó, chỉ là `LEFT JOIN` nhìn từ phía bên kia:

- `A RIGHT JOIN B` giữ mọi dòng của B, tương đương với `B LEFT JOIN A`;
- để đổi chiều, đổi chỗ hai bảng, đổi `RIGHT` thành `LEFT`, giữ nguyên `ON`;
- nên viết `LEFT JOIN` với bảng cần giữ đủ ở đầu, vì dễ đọc và dễ bảo trì hơn;
- tránh trộn `LEFT` và `RIGHT` trong cùng một câu lệnh.

## Quiz

### Câu 1

`orders o RIGHT JOIN customers c ON o.customer_id = c.customer_id` tương đương với câu nào?

- A. `orders o LEFT JOIN customers c ON o.customer_id = c.customer_id`
- B. `customers c LEFT JOIN orders o ON o.customer_id = c.customer_id`
- C. `customers c JOIN orders o ON o.customer_id = c.customer_id`
- D. `orders o JOIN customers c ON o.customer_id = c.customer_id`

**Đáp án: B.** Đổi chỗ hai bảng và đổi `RIGHT` thành `LEFT`; điều kiện `ON` giữ nguyên.

### Câu 2

16 nhân viên có phòng ban, 1 thực tập sinh chưa có phòng, và phòng Pháp chế chưa có ai. Câu lệnh sau trả về gì?

```sql
SELECT e.full_name, d.department_name
FROM employees e
RIGHT JOIN departments d ON e.department_id = d.department_id;
```

- A. 16 dòng
- B. 17 dòng, có dòng Pháp chế với `full_name` là `NULL`
- C. 17 dòng, có thực tập sinh với `department_name` là `NULL`
- D. 18 dòng

**Đáp án: B.** Giữ đủ phòng ban: 16 dòng ghép, cộng 1 dòng cho phòng Pháp chế. Thực tập sinh bị bỏ, vì không khớp với phòng nào.

**Kết quả:**

| full_name | department_name |
|---|---|
| Nguyễn Minh Quân | Ban Giám đốc |
| Trần Thu Hà | Kinh doanh |
| Lê Hoàng Nam | Kỹ thuật |

*… và 14 dòng nữa*

### Câu 3

Vì sao khóa học khuyên dùng `LEFT JOIN` thay vì `RIGHT JOIN`?

- A. Vì `RIGHT JOIN` chạy chậm hơn
- B. Vì `RIGHT JOIN` cho kết quả sai
- C. Vì đặt bảng cần giữ đủ lên đầu giúp câu lệnh dễ đọc, nhất là khi có nhiều bảng
- D. Vì `RIGHT JOIN` không có trong chuẩn SQL

**Đáp án: C.** Khi viết đúng, hai cách cho cùng một kết quả; lý do là để dễ đọc và dễ bảo trì. `RIGHT JOIN` có trong chuẩn SQL.

### Câu 4

Đổi `FROM reviews r RIGHT JOIN products p ON r.product_id = p.product_id` sang `LEFT JOIN`:

- A. `FROM reviews r LEFT JOIN products p ON r.product_id = p.product_id`
- B. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id`
- C. `FROM products p LEFT JOIN reviews r ON r.review_id = p.product_id`
- D. `FROM reviews r LEFT JOIN products p ON p.product_id = r.review_id`

**Đáp án: B.** Bảng được giữ đủ là `products`, nên nó được đưa lên đầu; khóa nối giữ nguyên.

### Câu 5

Câu lệnh `A LEFT JOIN B ON ... RIGHT JOIN C ON ...` cuối cùng giữ đủ dòng của bảng nào?

- A. A
- B. B
- C. C
- D. Cả ba bảng

**Đáp án: C.** Các phép nối được xử lý từ trái sang phải; phép `RIGHT JOIN` sau cùng giữ đủ C, và có thể làm mất dòng của A.

## Thực hành

### Bài 1. Viết lại RIGHT JOIN

Viết lại câu lệnh sau bằng `LEFT JOIN`, với kết quả giữ nguyên:

```sql
SELECT s.supplier_name, p.product_name
FROM products p
RIGHT JOIN suppliers s ON p.supplier_id = s.supplier_id
ORDER BY s.supplier_name, p.product_name;
```

Gợi ý: xác định bảng được giữ đủ, rồi đưa nó lên đầu.

**Lời giải**

```sql
SELECT s.supplier_name, p.product_name
FROM suppliers s
LEFT JOIN products p ON p.supplier_id = s.supplier_id
ORDER BY s.supplier_name, p.product_name;
```

**Kết quả:**

| supplier_name | product_name |
|---|---|
| Công ty May Việt | Quần jean nam |
| Công ty May Việt | Áo khoác gió |
| Công ty May Việt | Áo thun nam basic |
| Gia dụng An Phú | Bộ dao nhà bếp |
| Gia dụng An Phú | Chảo chống dính 26cm |
| Gia dụng An Phú | Máy xay sinh tố |

*… và 14 dòng nữa*

"Linh kiện Bắc Hà" có một dòng với `product_name` là `NULL`, còn "Bình giữ nhiệt 500ml" (chưa rõ nhà cung cấp) không xuất hiện. Nếu bạn chỉ đổi `RIGHT` thành `LEFT` mà quên đổi chỗ hai bảng, kết quả sẽ ngược lại: có sản phẩm chưa rõ nhà cung cấp và mất "Linh kiện Bắc Hà".

### Bài 2. Mọi danh mục và số sản phẩm

Với **mọi** danh mục, kể cả danh mục gốc và danh mục chưa có sản phẩm, hiển thị `category_name` và số sản phẩm gắn trực tiếp (`so_sp`). Dùng `LEFT JOIN`. Sắp `so_sp` giảm dần, rồi theo tên danh mục.

Gợi ý: đặt `categories` bên trái và đếm `p.product_id`.

**Lời giải**

```sql
SELECT c.category_name, COUNT(p.product_id) AS so_sp
FROM categories c
LEFT JOIN products p ON p.category_id = c.category_id
GROUP BY c.category_name
ORDER BY so_sp DESC, c.category_name;
```

**Kết quả:**

| category_name | so_sp |
|---|---|
| Phụ kiện điện tử | 7 |
| Nhà bếp | 5 |
| Áo | 4 |
| Quần | 2 |
| Điện thoại | 2 |
| Gia dụng | 0 |
| Sách | 0 |
| Thời trang | 0 |
| Điện tử | 0 |

Bốn danh mục có 0 sản phẩm gắn trực tiếp: ba danh mục gốc và danh mục "Sách". Nhớ bài trước: nếu dùng `COUNT(*)`, những danh mục này sẽ bị đếm là 1.
