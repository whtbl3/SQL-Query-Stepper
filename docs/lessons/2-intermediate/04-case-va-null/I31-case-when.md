# CASE WHEN

*5 phút đọc*

Đội website muốn gắn cho mỗi sản phẩm một nhãn phân khúc để khách dễ lọc: "Bình dân" cho sản phẩm dưới 300 nghìn, "Trung cấp" cho sản phẩm từ 300 nghìn đến 1 triệu, và "Cao cấp" cho phần còn lại. Nhãn này không có sẵn trong bảng `products`; nó phải được **tính** từ giá của từng sản phẩm.

Ở các bài trước, khi cần gắn nhãn cho từng dòng, bạn đã phải dùng một mẹo: viết mỗi nhãn thành một câu `SELECT` riêng với một cột hằng, rồi nối chúng lại bằng `UNION ALL`. Cách đó chạy được, nhưng dài dòng, và mỗi vế lại phải lọc dữ liệu một lần. SQL có một công cụ được tạo ra đúng cho việc này: biểu thức `CASE`. Nó hoạt động như câu "nếu… thì…" trong lời nói hằng ngày.

## Cú pháp

```sql
CASE
    WHEN điều_kiện_1 THEN giá_trị_1
    WHEN điều_kiện_2 THEN giá_trị_2
    ...
    ELSE giá_trị_mặc_định
END
```

`CASE` xét lần lượt từng `WHEN`. Gặp điều kiện **đúng** đầu tiên, nó trả về giá trị đi kèm và dừng lại. Nếu không điều kiện nào đúng, nó trả về giá trị sau `ELSE`. Toàn bộ khối từ `CASE` đến `END` là **một biểu thức**, cho ra một giá trị cho mỗi dòng, nên bạn đặt nó trong `SELECT` và đặt alias như với mọi cột tính toán khác.

Đây là nhãn phân khúc của đội website:

```sql
SELECT product_id, product_name, price,
       CASE
           WHEN price IS NULL THEN 'Chưa có giá'
           WHEN price < 300 THEN 'Bình dân'
           WHEN price <= 1000 THEN 'Trung cấp'
           ELSE 'Cao cấp'
       END AS phan_khuc
FROM products
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price | phan_khuc |
|---|---|---|---|
| 1 | Áo thun nam basic | 150 | Bình dân |
| 2 | Áo sơ mi nữ | 320 | Trung cấp |
| 3 | Áo khoác gió | 450 | Trung cấp |
| 4 | Quần jean nam | 420 | Trung cấp |
| 5 | Quần short thể thao | 180 | Bình dân |
| 6 | Điện thoại Nova 5 | 5990 | Cao cấp |
| 7 | Điện thoại Nova 5 Pro | 8990 | Cao cấp |
| 8 | Tai nghe Bluetooth Q2 | 650 | Trung cấp |

*… và 12 dòng nữa*

Mỗi sản phẩm có đúng một nhãn. Hãy để ý điều kiện thứ ba chỉ cần viết `price <= 1000`, chứ không phải `price BETWEEN 300 AND 1000`: một sản phẩm đi được tới `WHEN` thứ ba thì chắc chắn đã **không** thỏa `price < 300`, nên giá của nó đã từ 300 trở lên.

## Thứ tự các WHEN rất quan trọng

Vì `CASE` dừng lại ở điều kiện đúng đầu tiên, viết các `WHEN` sai thứ tự có thể cho kết quả sai mà không báo lỗi. Hãy xem điều gì xảy ra nếu điều kiện rộng hơn đứng trước:

```sql
SELECT product_id, product_name, price,
       CASE
           WHEN price > 300 THEN 'Trung cấp'
           WHEN price > 1000 THEN 'Cao cấp'
           ELSE 'Bình dân'
       END AS phan_khuc
FROM products
WHERE product_id IN (6, 7, 12)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price | phan_khuc |
|---|---|---|---|
| 6 | Điện thoại Nova 5 | 5990 | Trung cấp |
| 7 | Điện thoại Nova 5 Pro | 8990 | Trung cấp |
| 12 | Nồi chiên không dầu | 1890 | Trung cấp |

Cả hai chiếc điện thoại lẫn chiếc nồi chiên đều thành "Trung cấp". Một sản phẩm giá 8990 thỏa `price > 300`, nên `CASE` dừng ngay ở `WHEN` đầu tiên, và không bao giờ đi tới `price > 1000`. Với cách viết này, **không** sản phẩm nào được gắn nhãn "Cao cấp". Quy tắc: khi các điều kiện lồng vào nhau, hãy viết điều kiện **hẹp nhất** trước, hoặc sắp các ngưỡng theo một chiều nhất quán như trong ví dụ đầu.

## ELSE và NULL

Nếu bỏ `ELSE`, những dòng không thỏa điều kiện nào sẽ nhận giá trị `NULL`. Ngược lại, nếu có `ELSE`, nó sẽ "hứng" **mọi** dòng còn lại, kể cả những dòng có `NULL`. Đây là lý do ví dụ đầu có `WHEN price IS NULL` đứng đầu tiên. Thử bỏ nó đi:

```sql
SELECT product_name, price,
       CASE
           WHEN price < 300 THEN 'Bình dân'
           WHEN price <= 1000 THEN 'Trung cấp'
           ELSE 'Cao cấp'
       END AS phan_khuc
FROM products
WHERE product_id IN (7, 18)
ORDER BY product_id;
```

**Kết quả:**

| product_name | price | phan_khuc |
|---|---|---|
| Điện thoại Nova 5 Pro | 8990 | Cao cấp |
| Áo len cổ lọ | NULL | Cao cấp |

"Áo len cổ lọ" chưa có giá, nhưng lại được gắn nhãn "Cao cấp"! Với sản phẩm này, `price < 300` và `price <= 1000` đều là "không biết", không phải "đúng", nên `CASE` đi tiếp tới `ELSE`. Khi một cột có thể có `NULL`, hãy xử lý trường hợp `NULL` một cách tường minh, bằng một `WHEN … IS NULL` riêng.

## CASE dạng đơn giản

Khi mọi điều kiện đều là phép so sánh **bằng** trên cùng một cột, bạn có thể viết `CASE` theo một dạng gọn hơn: tên cột đứng ngay sau `CASE`, và mỗi `WHEN` chỉ còn là một giá trị. Chẳng hạn, đổi trạng thái đơn hàng sang tiếng Việt:

```sql
SELECT status,
       CASE status
           WHEN 'delivered' THEN 'Đã giao'
           WHEN 'shipping' THEN 'Đang giao'
           WHEN 'pending' THEN 'Chờ xử lý'
           WHEN 'cancelled' THEN 'Đã hủy'
       END AS trang_thai,
       COUNT(*) AS so_don
FROM orders
GROUP BY status
ORDER BY so_don DESC;
```

**Kết quả:**

| status | trang_thai | so_don |
|---|---|---|
| delivered | Đã giao | 29 |
| cancelled | Đã hủy | 4 |
| pending | Chờ xử lý | 3 |
| shipping | Đang giao | 2 |

`CASE status WHEN 'delivered' THEN …` nghĩa là "nếu `status = 'delivered'` thì…". Dạng này dễ đọc, nhưng chỉ dùng được với phép so sánh bằng. Nó cũng **không** bắt được `NULL`: `CASE x WHEN NULL THEN …` không bao giờ khớp, vì `x = NULL` luôn là "không biết". Khi cần so sánh lớn hơn, nhỏ hơn, hay kiểm tra `NULL`, hãy dùng dạng đầy đủ `CASE WHEN …`.

## CASE trong ORDER BY và GROUP BY

`CASE` là một biểu thức, nên nó dùng được ở mọi nơi cần một giá trị, không chỉ trong `SELECT`.

**Trong ORDER BY**, nó giúp bạn sắp xếp theo một thứ tự tự chọn, chứ không phải thứ tự chữ cái. Bộ phận chăm sóc khách hàng muốn xem những đơn chưa giao xong, đơn chờ xử lý lên đầu, rồi đến đơn đang giao, cuối cùng là đơn đã hủy:

```sql
SELECT order_id, status, order_date
FROM orders
WHERE status <> 'delivered'
ORDER BY CASE status
             WHEN 'pending' THEN 1
             WHEN 'shipping' THEN 2
             ELSE 3
         END,
         order_date;
```

**Kết quả:**

| order_id | status | order_date |
|---|---|---|
| 36 | pending | 2025-12-18 |
| 37 | pending | 2025-12-22 |
| 38 | pending | 2025-12-28 |
| 34 | shipping | 2025-11-28 |
| 35 | shipping | 2025-12-05 |

*… và 4 dòng nữa*

`CASE` biến mỗi trạng thái thành một con số ưu tiên, và `ORDER BY` sắp theo con số đó.

**Trong GROUP BY**, nó giúp bạn nhóm theo một nhãn tự tạo. Mỗi phân khúc có bao nhiêu sản phẩm?

```sql
SELECT CASE
           WHEN price IS NULL THEN 'Chưa có giá'
           WHEN price < 300 THEN 'Bình dân'
           WHEN price <= 1000 THEN 'Trung cấp'
           ELSE 'Cao cấp'
       END AS phan_khuc,
       COUNT(*) AS so_sp
FROM products
GROUP BY CASE
             WHEN price IS NULL THEN 'Chưa có giá'
             WHEN price < 300 THEN 'Bình dân'
             WHEN price <= 1000 THEN 'Trung cấp'
             ELSE 'Cao cấp'
         END
ORDER BY so_sp DESC, phan_khuc;
```

**Kết quả:**

| phan_khuc | so_sp |
|---|---|
| Bình dân | 7 |
| Trung cấp | 7 |
| Cao cấp | 5 |
| Chưa có giá | 1 |

Biểu thức `CASE` được viết lại nguyên văn trong `GROUP BY`. Như bạn đã biết từ khóa Basic, môi trường học cho phép viết gọn `GROUP BY phan_khuc`, nhưng nhiều hệ quản trị khác thì không. Nếu thấy việc viết lặp quá dài, bạn có thể tính nhãn trong một CTE, rồi nhóm theo cột của CTE đó.

## Câu lệnh được xử lý như thế nào?

Hãy đi qua câu lệnh đếm sản phẩm theo phân khúc ở trên.

**Bước 1 – FROM products.** Hệ thống lấy 20 sản phẩm.

**Bước 2 – Tính biểu thức CASE cho từng dòng.** Mỗi sản phẩm được xét qua các `WHEN` từ trên xuống, và nhận nhãn của điều kiện đúng đầu tiên.

**Kết quả:**

| product_id | price | phan_khuc |
|---|---|---|
| 1 | 150 | Bình dân |
| 2 | 320 | Trung cấp |
| 3 | 450 | Trung cấp |
| 4 | 420 | Trung cấp |
| 5 | 180 | Bình dân |
| 6 | 5990 | Cao cấp |

*… và 14 dòng nữa*

**Bước 3 – GROUP BY theo nhãn.** Các sản phẩm cùng nhãn tạo thành một nhóm. Có 4 nhóm.

**Bước 4 – SELECT COUNT(*), ORDER BY.** Đếm số sản phẩm trong mỗi nhóm, rồi sắp xếp. "Bình dân" và "Trung cấp" cùng có 7 sản phẩm, nên khóa sắp xếp thứ hai `phan_khuc` quyết định thứ tự giữa chúng.

**Kết quả:**

| phan_khuc | so_sp |
|---|---|
| Bình dân | 7 |
| Trung cấp | 7 |
| Cao cấp | 5 |
| Chưa có giá | 1 |

> **Trên các hệ khác.** `CASE` là chuẩn SQL và có trên mọi hệ quản trị. Một số hệ có thêm hàm rút gọn cho trường hợp hai nhánh, như `IF(điều_kiện, a, b)` trên MySQL hay `IIF(điều_kiện, a, b)` trên SQL Server, nhưng chúng không chạy được ở nơi khác. Ngoài ra, mọi nhánh của `CASE` nên trả về **cùng một kiểu**: môi trường học tự chuyển kiểu khi một nhánh là số và nhánh kia là chuỗi, còn PostgreSQL thì báo lỗi.

## Kết luận

`CASE` cho phép bạn tính một giá trị mới cho từng dòng theo điều kiện:

- `CASE WHEN điều_kiện THEN giá_trị … ELSE … END` xét các điều kiện từ trên xuống và dừng ở điều kiện đúng đầu tiên;
- thứ tự các `WHEN` rất quan trọng; khi các điều kiện lồng vào nhau, hãy sắp chúng theo một chiều nhất quán;
- không có `ELSE` thì những dòng không thỏa điều kiện nào nhận `NULL`; có `ELSE` thì nó hứng cả những dòng có `NULL`, nên hãy xử lý `NULL` bằng một `WHEN … IS NULL` riêng;
- dạng đơn giản `CASE cột WHEN giá_trị THEN …` chỉ dùng cho phép so sánh bằng, và không bắt được `NULL`;
- `CASE` là một biểu thức, dùng được trong `SELECT`, `ORDER BY`, `GROUP BY`, và cả `WHERE`.

## Quiz

### Câu 1

Một sản phẩm có giá 650. Biểu thức sau trả về gì?

```sql
CASE
    WHEN price < 300 THEN 'Bình dân'
    WHEN price < 1000 THEN 'Trung cấp'
    WHEN price < 5000 THEN 'Cao cấp'
    ELSE 'Siêu cao cấp'
END
```

- A. `'Bình dân'`
- B. `'Trung cấp'`
- C. `'Cao cấp'`
- D. `'Trung cấp'` và `'Cao cấp'`

**Đáp án: B.** 650 thỏa cả `price < 1000` lẫn `price < 5000`, nhưng `CASE` dừng ở điều kiện đúng đầu tiên. Một biểu thức `CASE` luôn chỉ trả về một giá trị.

### Câu 2

Biểu thức `CASE WHEN price > 1000 THEN 'Đắt' END` trả về gì với sản phẩm giá 500?

- A. `'Đắt'`
- B. `'Rẻ'`
- C. `NULL`
- D. Báo lỗi vì thiếu `ELSE`

**Đáp án: C.** `ELSE` không bắt buộc. Khi không có `ELSE` và không điều kiện nào đúng, `CASE` trả về `NULL`.

### Câu 3

Sản phẩm "Áo len cổ lọ" có `price` là `NULL`. Biểu thức sau trả về gì với sản phẩm này?

```sql
CASE
    WHEN price < 300 THEN 'Bình dân'
    WHEN price <= 1000 THEN 'Trung cấp'
    ELSE 'Cao cấp'
END
```

- A. `'Bình dân'`
- B. `'Trung cấp'`
- C. `'Cao cấp'`
- D. `NULL`

**Đáp án: C.** Hai điều kiện so sánh với `NULL` đều là "không biết", không phải "đúng", nên `CASE` đi tới `ELSE`. Đây là lý do nên có một nhánh `WHEN price IS NULL` riêng.

### Câu 4

Biểu thức nào **không bao giờ** trả về `'Chưa rõ'`, kể cả khi `phone` là `NULL`?

- A. `CASE WHEN phone IS NULL THEN 'Chưa rõ' ELSE phone END`
- B. `CASE phone WHEN NULL THEN 'Chưa rõ' ELSE phone END`
- C. `CASE WHEN phone IS NOT NULL THEN phone ELSE 'Chưa rõ' END`
- D. Cả ba đều có thể trả về `'Chưa rõ'`

**Đáp án: B.** Dạng đơn giản so sánh `phone = NULL`, và phép so sánh đó luôn là "không biết". A và C đều đúng.

### Câu 5

Bạn muốn đơn `pending` lên đầu danh sách, rồi đến `shipping`, rồi các trạng thái khác. Cách viết nào đúng?

- A. `ORDER BY status`
- B. `ORDER BY status DESC`
- C. `ORDER BY CASE status WHEN 'pending' THEN 1 WHEN 'shipping' THEN 2 ELSE 3 END`
- D. `ORDER BY 'pending', 'shipping'`

**Đáp án: C.** A và B sắp theo thứ tự chữ cái, không theo mức ưu tiên; D sắp theo hai giá trị hằng, không có tác dụng gì.

## Thực hành

### Bài 1. Phân loại thâm niên

Phân loại nhân viên theo ngày vào làm: trước năm 2018 là `'Lâu năm'`, từ 2018 đến hết 2021 là `'Trung bình'`, từ 2022 trở đi là `'Mới'`. Đếm số người trong mỗi nhóm: `tham_nien`, `so_nguoi`. Sắp các nhóm từ lâu năm nhất đến mới nhất.

Gợi ý: so sánh `hire_date` với các mốc ngày `DATE '2018-01-01'` và `DATE '2022-01-01'`. Để sắp đúng thứ tự thâm niên, bạn có thể sắp theo ngày vào làm sớm nhất của mỗi nhóm.

**Lời giải**

```sql
SELECT CASE
           WHEN hire_date < DATE '2018-01-01' THEN 'Lâu năm'
           WHEN hire_date < DATE '2022-01-01' THEN 'Trung bình'
           ELSE 'Mới'
       END AS tham_nien,
       COUNT(*) AS so_nguoi
FROM employees
GROUP BY CASE
             WHEN hire_date < DATE '2018-01-01' THEN 'Lâu năm'
             WHEN hire_date < DATE '2022-01-01' THEN 'Trung bình'
             ELSE 'Mới'
         END
ORDER BY MIN(hire_date);
```

**Kết quả:**

| tham_nien | so_nguoi |
|---|---|
| Lâu năm | 4 |
| Trung bình | 8 |
| Mới | 5 |

4 người lâu năm, 8 người thâm niên trung bình và 5 người mới. Sắp theo `tham_nien` sẽ cho thứ tự chữ cái "Lâu năm", "Mới", "Trung bình", không có nghĩa gì; `ORDER BY MIN(hire_date)` sắp các nhóm theo người vào làm sớm nhất của mỗi nhóm, nên thứ tự đúng với ý nghĩa thâm niên.

### Bài 2. Bảng đối soát có trạng thái, viết gọn

Ở bài I17, bạn đã làm bảng đối soát giữa nhân viên và phòng ban với cột `trang_thai`, bằng ba câu `SELECT` nối với nhau. Giờ hãy viết lại chỉ bằng **một** `FULL JOIN` và một biểu thức `CASE`: `full_name`, `department_name`, `trang_thai` (`'khớp'`, `'nhân viên chưa có phòng'` hoặc `'phòng chưa có nhân viên'`). Sắp theo `trang_thai`, rồi `department_name`, rồi `full_name`.

Gợi ý: trong kết quả `FULL JOIN`, kiểm tra `IS NULL` trên khóa chính của từng phía để biết dòng thuộc loại nào.

**Lời giải**

```sql
SELECT e.full_name, d.department_name,
       CASE
           WHEN e.employee_id IS NULL THEN 'phòng chưa có nhân viên'
           WHEN d.department_id IS NULL THEN 'nhân viên chưa có phòng'
           ELSE 'khớp'
       END AS trang_thai
FROM employees e
FULL JOIN departments d ON e.department_id = d.department_id
ORDER BY trang_thai, d.department_name, e.full_name;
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

Cùng 18 dòng như bài I17, nhưng câu lệnh ngắn hơn một nửa, và chỉ đọc hai bảng một lần. Đây là ví dụ điển hình: khi bạn từng phải dùng `UNION ALL` chỉ để gắn những nhãn khác nhau cho những dòng khác nhau, `CASE` thường là cách viết gọn hơn.

### Bài 3. Nhãn giá trị đơn hàng

Gắn cho mỗi đơn không bị hủy một nhãn theo giá trị: dưới 1000 là `'Nhỏ'`, từ 1000 đến dưới 5000 là `'Vừa'`, từ 5000 trở lên là `'Lớn'`. Hiển thị số đơn (`so_don`) và tổng tiền (`tong_tien`) của mỗi nhãn: `nhan`, `so_don`, `tong_tien`. Sắp `tong_tien` giảm dần.

Gợi ý: `CASE` trong cả `SELECT` lẫn `GROUP BY`; lọc đơn bị hủy bằng `WHERE`.

**Lời giải**

```sql
SELECT CASE
           WHEN total_amount < 1000 THEN 'Nhỏ'
           WHEN total_amount < 5000 THEN 'Vừa'
           ELSE 'Lớn'
       END AS nhan,
       COUNT(*) AS so_don,
       SUM(total_amount) AS tong_tien
FROM orders
WHERE status <> 'cancelled'
GROUP BY CASE
             WHEN total_amount < 1000 THEN 'Nhỏ'
             WHEN total_amount < 5000 THEN 'Vừa'
             ELSE 'Lớn'
         END
ORDER BY tong_tien DESC;
```

**Kết quả:**

| nhan | so_don | tong_tien |
|---|---|---|
| Lớn | 7 | 50480 |
| Vừa | 10 | 16860 |
| Nhỏ | 17 | 11250 |

Một bức tranh rất thường gặp trong bán lẻ: các đơn lớn ít về số lượng nhưng mang lại phần lớn doanh thu, còn các đơn nhỏ thì nhiều nhưng đóng góp ít. Bạn sẽ còn dùng nhãn này ở bài thực hành I35.
