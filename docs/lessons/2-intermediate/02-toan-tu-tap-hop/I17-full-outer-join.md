# FULL OUTER JOIN

*4 phút đọc*

Bộ phận kiểm toán nội bộ yêu cầu đối soát dữ liệu nhân sự, với hai câu hỏi: có nhân viên nào **chưa thuộc** phòng ban nào không? Và có phòng ban nào **chưa có** ai không?

Bạn đã biết cách trả lời từng câu. `employees LEFT JOIN departments` giữ đủ nhân viên, nên tìm được người chưa có phòng. `departments LEFT JOIN employees` giữ đủ phòng ban, nên tìm được phòng chưa có ai. Nhưng đó là hai câu lệnh, hai kết quả. Kiểm toán muốn một bảng đối soát duy nhất, nơi mọi dòng của **cả hai** bảng đều có mặt. Đó là việc của `FULL OUTER JOIN`.

## Cú pháp và ý nghĩa

![Bảng trái có khóa 1, 2, 3, bảng phải có 2, 3, 4. INNER JOIN giữ 2 dòng khớp; LEFT JOIN giữ thêm dòng 1 với bên phải là NULL; RIGHT JOIN giữ thêm dòng 4 với bên trái là NULL; FULL JOIN giữ cả bốn](images/intermediate-03/cac-loai-join.svg)

```sql
SELECT ...
FROM bảng_A a
FULL OUTER JOIN bảng_B b ON a.khóa = b.khóa;
```

Kết quả gồm ba loại dòng:

1. Dòng **khớp** ở cả hai bảng: được ghép như `INNER JOIN`.
2. Dòng của A **không khớp** dòng nào của B: vẫn được giữ, với các cột của B là `NULL`, giống `LEFT JOIN`.
3. Dòng của B **không khớp** dòng nào của A: cũng được giữ, với các cột của A là `NULL`, giống `RIGHT JOIN`.

Bạn có thể viết gọn `FULL JOIN` thay cho `FULL OUTER JOIN`. Đây là bảng đối soát giữa nhân viên và phòng ban:

```sql
SELECT e.full_name, e.department_id AS phong_cua_nv,
       d.department_id, d.department_name
FROM employees e
FULL JOIN departments d ON e.department_id = d.department_id
ORDER BY d.department_id NULLS FIRST, e.full_name NULLS FIRST;
```

**Kết quả:**

| full_name | phong_cua_nv | department_id | department_name |
|---|---|---|---|
| Tạ Minh Khoa | NULL | NULL | NULL |
| Nguyễn Minh Quân | 1 | 1 | Ban Giám đốc |
| Bùi Văn Long | 2 | 2 | Kinh doanh |
| Hoàng Anh Tuấn | 2 | 2 | Kinh doanh |
| Ngô Thị Hương | 2 | 2 | Kinh doanh |
| Trần Thu Hà | 2 | 2 | Kinh doanh |

*… và 12 dòng nữa*

Kết quả có 18 dòng: 16 nhân viên khớp với phòng của mình, cộng thực tập sinh Tạ Minh Khoa chưa có phòng (các cột phòng ban là `NULL`), cộng phòng Pháp chế chưa có ai (các cột nhân viên là `NULL`). Không dòng nào của hai bảng bị bỏ sót.

## Đối soát: chỉ giữ những dòng không khớp

Kiểm toán thường không cần xem 16 dòng khớp; họ chỉ cần những dòng **có vấn đề**:

```sql
SELECT e.full_name, d.department_name
FROM employees e
FULL JOIN departments d ON e.department_id = d.department_id
WHERE e.employee_id IS NULL OR d.department_id IS NULL
ORDER BY e.full_name NULLS FIRST;
```

**Kết quả:**

| full_name | department_name |
|---|---|
| NULL | Pháp chế |
| Tạ Minh Khoa | NULL |

Hai dòng, hai vấn đề cần xử lý. Đây là một mẫu kiểm tra chất lượng dữ liệu rất hay dùng: nếu kết quả rỗng, hai bảng "khớp" nhau hoàn toàn.

> **Lưu ý.** Để biết một dòng không khớp ở phía nào, hãy kiểm tra `IS NULL` trên **khóa chính** của từng phía: `e.employee_id` và `d.department_id`. Đừng dùng `e.department_id IS NULL`: điều kiện này đúng với cả thực tập sinh (người có `department_id` là `NULL` ngay trong dữ liệu) lẫn dòng của phòng Pháp chế (nơi mọi cột nhân viên đều là `NULL`), nên không phân biệt được hai trường hợp.

## Câu lệnh được xử lý như thế nào?

Hãy đối soát sản phẩm với nhà cung cấp:

```sql
SELECT p.product_name, s.supplier_name
FROM products p
FULL JOIN suppliers s ON p.supplier_id = s.supplier_id
WHERE p.product_id IS NULL OR s.supplier_id IS NULL;
```

**Bước 1 – FROM products p FULL JOIN suppliers s.** 19 sản phẩm khớp với nhà cung cấp của mình. "Bình giữ nhiệt 500ml" chưa rõ nhà cung cấp, và "Linh kiện Bắc Hà" chưa có sản phẩm nào. Bảng ghép có 19 + 1 + 1 = 21 dòng. Bảng dưới đưa hai dòng không khớp lên đầu.

**Kết quả:**

| product_id | product_name | supplier_id | supplier_name |
|---|---|---|---|
| NULL | NULL | 6 | Linh kiện Bắc Hà |
| 1 | Áo thun nam basic | 1 | Công ty May Việt |
| 2 | Áo sơ mi nữ | 5 | Thời trang Lụa Xanh |
| 3 | Áo khoác gió | 1 | Công ty May Việt |
| 4 | Quần jean nam | 1 | Công ty May Việt |
| 5 | Quần short thể thao | 5 | Thời trang Lụa Xanh |

*… và 15 dòng nữa*

**Bước 2 – WHERE p.product_id IS NULL OR s.supplier_id IS NULL.** Chỉ giữ những dòng thiếu một trong hai phía. Còn lại 2 dòng.

**Bước 3 – SELECT.**

**Kết quả:**

| product_name | supplier_name |
|---|---|
| NULL | Linh kiện Bắc Hà |
| Bình giữ nhiệt 500ml | NULL |

## FULL JOIN và UNION khác nhau thế nào?

Cả hai đều có thể đưa dữ liệu của hai bảng vào một kết quả, nên người mới học hay nhầm lẫn. Nhưng chúng làm hai việc rất khác nhau:

| | `FULL JOIN` | `UNION` |
|---|---|---|
| Cách ghép | theo chiều **ngang**, đặt cột của hai bảng cạnh nhau | theo chiều **dọc**, xếp chồng dòng |
| Điều kiện | cần `ON` để biết dòng nào ghép với dòng nào | không cần điều kiện ghép |
| Số cột của kết quả | cột của bảng A cộng cột của bảng B | bằng số cột của mỗi vế |
| Dùng khi | đối chiếu hai bảng có quan hệ với nhau | gộp hai danh sách cùng "khuôn" |

Dù vậy, bạn có thể **viết** một `FULL JOIN` bằng `UNION ALL`: lấy toàn bộ kết quả `LEFT JOIN` (gồm dòng khớp và dòng riêng của bảng trái), rồi xếp chồng thêm những dòng riêng của bảng phải.

```sql
SELECT e.full_name, d.department_name
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
UNION ALL
SELECT e.full_name, d.department_name
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
WHERE e.employee_id IS NULL
ORDER BY department_name NULLS FIRST, full_name NULLS FIRST;
```

**Kết quả:**

| full_name | department_name |
|---|---|
| Tạ Minh Khoa | NULL |
| Nguyễn Minh Quân | Ban Giám đốc |
| Châu Ngọc Ánh | Kho vận |
| Huỳnh Văn Phúc | Kho vận |

*… và 14 dòng nữa*

Cùng 18 dòng như `FULL JOIN`. Cách viết này hữu ích để hiểu `FULL JOIN` thực chất làm gì, và cần thiết trên những hệ không hỗ trợ nó. Còn khi hệ có `FULL JOIN`, hãy dùng trực tiếp: ngắn hơn và ít chỗ sai hơn.

> **Trên các hệ khác.** `FULL OUTER JOIN` có trên PostgreSQL, SQL Server, Oracle, SQLite (từ phiên bản 3.39) và môi trường học. MySQL **không có** `FULL OUTER JOIN`; ở đó bạn phải dùng cách viết bằng `LEFT JOIN` và `UNION ALL` như trên.

## Cẩn thận với WHERE

Cái bẫy của bài I05 vẫn còn nguyên với `FULL JOIN`. Một điều kiện trong `WHERE` trên cột của một phía sẽ loại mọi dòng không khớp của phía **kia**, vì ở những dòng đó, các cột này là `NULL`. Chẳng hạn, chỉ xem các phòng ở Hà Nội:

```sql
SELECT e.full_name, d.department_name, d.location
FROM employees e
FULL JOIN departments d ON e.department_id = d.department_id
WHERE d.location = 'Hà Nội'
ORDER BY d.department_id, e.employee_id;
```

**Kết quả:**

| full_name | department_name | location |
|---|---|---|
| Nguyễn Minh Quân | Ban Giám đốc | Hà Nội |
| Trần Thu Hà | Kinh doanh | Hà Nội |
| Đặng Thị Mai | Kinh doanh | Hà Nội |
| Bùi Văn Long | Kinh doanh | Hà Nội |
| Hoàng Anh Tuấn | Kinh doanh | Hà Nội |
| Ngô Thị Hương | Kinh doanh | Hà Nội |
| NULL | Pháp chế | Hà Nội |

Phòng Pháp chế (ở Hà Nội) vẫn còn, nhưng thực tập sinh chưa có phòng đã biến mất, vì `d.location` của dòng đó là `NULL`. Kết quả giờ chỉ còn là một `LEFT JOIN` từ phòng ban sang nhân viên. Nếu vẫn cần giữ những nhân viên chưa có phòng, hãy thêm `OR d.department_id IS NULL`.

## Kết luận

`FULL OUTER JOIN` là công cụ đối soát hai bảng:

- `FULL JOIN` giữ mọi dòng của cả hai bảng: dòng khớp được ghép, dòng không khớp có các cột của phía kia là `NULL`;
- lọc `khóa_A IS NULL OR khóa_B IS NULL` để chỉ xem những dòng không khớp; kết quả rỗng nghĩa là hai bảng khớp hoàn toàn;
- kiểm tra `IS NULL` trên khóa chính của từng phía, không phải trên cột có thể `NULL` sẵn;
- `FULL JOIN` ghép ngang theo khóa, `UNION` xếp chồng theo chiều dọc;
- trên hệ không có `FULL JOIN`, hãy ghép `LEFT JOIN` với phần riêng của bảng phải bằng `UNION ALL`;
- điều kiện `WHERE` trên một phía sẽ làm mất dòng không khớp của phía kia.

## Quiz

### Câu 1

Có 19 sản phẩm khớp với nhà cung cấp, 1 sản phẩm chưa rõ nhà cung cấp, và 1 nhà cung cấp chưa có sản phẩm nào. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT p.product_name, s.supplier_name
FROM products p
FULL JOIN suppliers s ON p.supplier_id = s.supplier_id;
```

- A. 19
- B. 20
- C. 21
- D. 26

**Đáp án: C.** 19 dòng khớp, cộng 1 sản phẩm không khớp và 1 nhà cung cấp không khớp.

**Kết quả:**

| product_name | supplier_name |
|---|---|
| Áo thun nam basic | Công ty May Việt |
| Áo sơ mi nữ | Thời trang Lụa Xanh |
| Áo khoác gió | Công ty May Việt |

*… và 18 dòng nữa*

### Câu 2

Khác biệt chính giữa `FULL JOIN` và `UNION` là gì?

- A. `FULL JOIN` loại trùng, còn `UNION` thì không
- B. `FULL JOIN` ghép cột theo khóa (chiều ngang); `UNION` xếp chồng dòng (chiều dọc)
- C. `UNION` cần điều kiện `ON`
- D. Không có khác biệt

**Đáp án: B.** Kết quả `FULL JOIN` có cột của cả hai bảng; kết quả `UNION` có cùng số cột với mỗi vế.

### Câu 3

Trong kết quả `employees e FULL JOIN departments d`, điều kiện nào chọn ra đúng những **phòng ban chưa có nhân viên**?

- A. `e.department_id IS NULL`
- B. `e.employee_id IS NULL`
- C. `d.department_id IS NULL`
- D. `d.department_name IS NULL`

**Đáp án: B.** Ở dòng của một phòng không có nhân viên, mọi cột nhân viên đều là `NULL`, kể cả khóa chính. A còn chọn cả thực tập sinh, người có `department_id` là `NULL`; C chọn nhân viên chưa có phòng.

### Câu 4

Bảng A và bảng B có 10 cặp dòng khớp nhau (mỗi dòng khớp đúng một dòng), 3 dòng của A và 2 dòng của B không khớp. `A FULL JOIN B` có bao nhiêu dòng?

- A. 10
- B. 13
- C. 15
- D. 50

**Đáp án: C.** 10 dòng khớp, cộng 3 dòng riêng của A, cộng 2 dòng riêng của B.

### Câu 5

Trên MySQL, hệ không có `FULL OUTER JOIN`, bạn có thể thay nó bằng gì?

- A. `INNER JOIN`
- B. `CROSS JOIN`
- C. Kết quả `LEFT JOIN`, xếp chồng thêm những dòng riêng của bảng phải bằng `UNION ALL`
- D. Hai câu `LEFT JOIN` nối với nhau bằng `INTERSECT`

**Đáp án: C.** `LEFT JOIN` cho dòng khớp và dòng riêng của bảng trái; phần còn thiếu là những dòng riêng của bảng phải, lấy bằng một anti-join.

## Thực hành

### Bài 1. Bảng đối soát có trạng thái

Kiểm toán muốn bảng đối soát giữa `employees` và `departments` có thêm cột `trang_thai`, với giá trị là `'khớp'`, `'nhân viên chưa có phòng'` hoặc `'phòng chưa có nhân viên'`. Hiển thị `full_name`, `department_name`, `trang_thai`, sắp theo `trang_thai`, rồi `department_name`, rồi `full_name`.

Gợi ý: bạn chưa học cách gắn nhãn theo điều kiện, nhưng đã biết một mẹo ở bài I15: mỗi trạng thái là một câu `SELECT` với một cột hằng, rồi nối chúng bằng `UNION ALL`. Tổng số dòng phải bằng kết quả `FULL JOIN` ở trên.

**Lời giải**

```sql
SELECT e.full_name, d.department_name, 'khớp' AS trang_thai
FROM employees e
JOIN departments d ON e.department_id = d.department_id
UNION ALL
SELECT e.full_name, NULL, 'nhân viên chưa có phòng'
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
WHERE d.department_id IS NULL
UNION ALL
SELECT NULL, d.department_name, 'phòng chưa có nhân viên'
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
WHERE e.employee_id IS NULL
ORDER BY trang_thai, department_name, full_name;
```

**Kết quả:**

| full_name | department_name | trang_thai |
|---|---|---|
| Nguyễn Minh Quân | Ban Giám đốc | khớp |
| Châu Ngọc Ánh | Kho vận | khớp |
| Huỳnh Văn Phúc | Kho vận | khớp |
| Võ Đức Thịnh | Kho vận | khớp |
| Bùi Văn Long | Kinh doanh | khớp |
| Hoàng Anh Tuấn | Kinh doanh | khớp |

*… và 12 dòng nữa*

18 dòng: 16 dòng khớp, 1 nhân viên chưa có phòng và 1 phòng chưa có nhân viên. Ba vế ứng với ba loại dòng của `FULL JOIN`. Ở bài I31, bạn sẽ học `CASE` để viết gọn bảng này chỉ bằng một `FULL JOIN`.

### Bài 2. Danh mục chưa có sản phẩm

Đối soát `categories` với `products` bằng `FULL JOIN`, và chỉ hiển thị những dòng không khớp: `category_id`, `category_name`, `product_name`. Sắp theo `category_id`. Trước khi chạy, hãy đoán: có những danh mục nào chưa có sản phẩm?

Gợi ý: kiểm tra khóa chính của từng phía.

**Lời giải**

```sql
SELECT cat.category_id, cat.category_name, p.product_name
FROM categories cat
FULL JOIN products p ON p.category_id = cat.category_id
WHERE cat.category_id IS NULL OR p.product_id IS NULL
ORDER BY cat.category_id;
```

**Kết quả:**

| category_id | category_name | product_name |
|---|---|---|
| 1 | Thời trang | NULL |
| 2 | Điện tử | NULL |
| 3 | Gia dụng | NULL |
| 9 | Sách | NULL |

Có thể bạn chỉ đoán ra Sách, danh mục chưa có sản phẩm nào. Nhưng kết quả còn có Thời trang, Điện tử và Gia dụng! Đây không phải lỗi dữ liệu: sản phẩm chỉ gắn với danh mục **con**, nên các danh mục gốc không có sản phẩm trực tiếp nào. Đối soát không chỉ tìm ra lỗi, mà còn giúp bạn hiểu rõ hơn cách dữ liệu được tổ chức. Không có dòng nào có `category_id` là `NULL`, nghĩa là mọi sản phẩm đều có danh mục hợp lệ.
