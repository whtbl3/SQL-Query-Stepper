# GROUPING SETS, CUBE và hàm GROUPING

*4 phút đọc*

Bài A41 kết thúc với một câu hỏi chưa có lời đáp: `ROLLUP (payment_method, status)` cho tổng theo phương thức thanh toán, `ROLLUP (status, payment_method)` cho tổng theo trạng thái, nhưng nếu báo cáo cần **cả hai** thì sao? Và một vấn đề nữa: dòng tổng được đánh dấu bằng `NULL`, nhưng nếu chính dữ liệu cũng có `NULL` thì làm sao phân biệt?

Bài này giới thiệu ba công cụ: `GROUPING SETS` để tự chọn chính xác những cấp gộp nhóm cần có, `CUBE` để có mọi tổ hợp, và hàm `GROUPING()` để biết chắc một dòng có phải là dòng tổng hay không.

## GROUPING SETS: tự chọn các cấp gộp nhóm

Ban giám đốc muốn xem doanh thu đã giao theo **năm**, theo **phương thức thanh toán**, và tổng cộng, nhưng không cần chi tiết từng năm cho từng phương thức. Mỗi cách gộp nhóm cần có được liệt kê trong `GROUPING SETS`, mỗi cách trong một cặp ngoặc; cặp ngoặc rỗng `()` là "toàn bộ bảng":

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       payment_method,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY GROUPING SETS (
    (EXTRACT(YEAR FROM order_date)),
    (payment_method),
    ()
)
ORDER BY nam NULLS LAST, payment_method NULLS LAST;
```

**Kết quả:**

| nam | payment_method | doanh_thu |
|---|---|---|
| 2024 | NULL | 41950 |
| 2025 | NULL | 28470 |
| NULL | bank | 8330 |
| NULL | card | 45540 |
| NULL | cod | 16550 |
| NULL | NULL | 70420 |

Sáu dòng: hai dòng theo năm, ba dòng theo phương thức thanh toán, một dòng tổng cộng. Thanh toán bằng thẻ chiếm 45540 trên 70420, gần hai phần ba doanh thu. Đây là hai báo cáo nhỏ trong một câu truy vấn, và dữ liệu chỉ được đọc một lần.

`ROLLUP` thực ra chỉ là một cách viết tắt của `GROUPING SETS`: `ROLLUP (a, b)` chính là `GROUPING SETS ((a, b), (a), ())`.

## CUBE: mọi tổ hợp

`CUBE (a, b)` gộp nhóm theo **mọi tổ hợp** của các cột: `(a, b)`, `(a)`, `(b)` và `()`. Với n cột, nó tạo ra 2ⁿ cấp, nên thường chỉ dùng với hai hay ba cột. Đây là câu trả lời cho câu hỏi cuối bài A41:

```sql
SELECT payment_method, status, COUNT(*) AS so_don
FROM orders
GROUP BY CUBE (payment_method, status)
ORDER BY payment_method NULLS LAST, status NULLS LAST;
```

**Kết quả:**

| payment_method | status | so_don |
|---|---|---|
| bank | delivered | 7 |
| bank | pending | 1 |
| bank | NULL | 8 |
| card | cancelled | 2 |
| card | delivered | 13 |
| card | pending | 1 |

*… và 12 dòng nữa*

Mười tám dòng, gồm cả tổng theo phương thức thanh toán lẫn tổng theo trạng thái. Đây là kiểu bảng mà các công cụ bảng tính gọi là "bảng tổng hợp": chi tiết ở giữa, tổng ở cuối mỗi hàng, cuối mỗi cột, và một tổng cộng ở góc.

| Cách viết | Tương đương với `GROUPING SETS` | Số cấp với 2 cột |
|---|---|---|
| `ROLLUP (a, b)` | `((a, b), (a), ())` | 3 |
| `CUBE (a, b)` | `((a, b), (a), (b), ())` | 4 |

## Câu lệnh được xử lý như thế nào?

Hãy tách `CUBE (payment_method, status)` thành bốn cấp gộp nhóm của nó.

**Bước 1 – Theo cả hai cột.** Mười tổ hợp có thật trong dữ liệu:

**Kết quả:**

| payment_method | status | so_don |
|---|---|---|
| bank | delivered | 7 |
| bank | pending | 1 |
| card | cancelled | 2 |
| card | delivered | 13 |
| card | pending | 1 |
| card | shipping | 1 |
| cod | cancelled | 2 |
| cod | delivered | 9 |
| cod | pending | 1 |
| cod | shipping | 1 |

**Bước 2 – Chỉ theo phương thức thanh toán.** Cột `status` được cuộn lại thành `NULL`:

**Kết quả:**

| payment_method | status | so_don |
|---|---|---|
| bank | NULL | 8 |
| card | NULL | 17 |
| cod | NULL | 13 |

**Bước 3 – Chỉ theo trạng thái.** Lần này cột `payment_method` được cuộn lại; đây là cấp mà `ROLLUP (payment_method, status)` không có:

**Kết quả:**

| payment_method | status | so_don |
|---|---|---|
| NULL | cancelled | 4 |
| NULL | delivered | 29 |
| NULL | pending | 3 |
| NULL | shipping | 2 |

**Bước 4 – Toàn bộ bảng.**

**Kết quả:**

| so_don |
|---|
| 38 |

10 + 3 + 4 + 1 = 18 dòng, đúng bằng kết quả của `CUBE`.

## Khi dữ liệu cũng có NULL

Hãy đếm nhân viên và tổng lương theo phòng ban, với một dòng tổng cho toàn công ty:

```sql
SELECT d.department_name, COUNT(*) AS so_nv, SUM(e.salary) AS tong_luong
FROM employees e
LEFT JOIN departments d ON d.department_id = e.department_id
GROUP BY ROLLUP (d.department_name)
ORDER BY d.department_name NULLS LAST;
```

**Kết quả:**

| department_name | so_nv | tong_luong |
|---|---|---|
| Ban Giám đốc | 1 | 60000 |
| Kho vận | 3 | 47000 |
| Kinh doanh | 5 | 100000 |
| Kỹ thuật | 4 | 114000 |
| Marketing | 3 | 67000 |
| NULL | 1 | 6000 |
| NULL | 17 | 394000 |

Có **hai** dòng với `department_name` là `NULL`. Một dòng là thực tập sinh Tạ Minh Khoa, người chưa được phân phòng ban: `NULL` của dữ liệu. Dòng còn lại là tổng của cả 17 nhân viên: `NULL` của `ROLLUP`. Nhìn vào cột `department_name`, không có cách nào phân biệt hai dòng này, và một `COALESCE(d.department_name, 'Toàn công ty')` sẽ gắn nhầm nhãn "Toàn công ty" cho cả thực tập sinh.

Hàm `GROUPING(cột)` giải quyết đúng vấn đề này. Nó trả về 1 nếu ở dòng hiện tại, cột đó **đã được cuộn lại** bởi `ROLLUP`, `CUBE` hay `GROUPING SETS`, và 0 nếu cột mang một giá trị thật, kể cả khi giá trị thật đó là `NULL`:

```sql
SELECT d.department_name,
       GROUPING(d.department_name) AS la_dong_tong,
       COUNT(*) AS so_nv,
       SUM(e.salary) AS tong_luong
FROM employees e
LEFT JOIN departments d ON d.department_id = e.department_id
GROUP BY ROLLUP (d.department_name)
ORDER BY la_dong_tong, d.department_name NULLS LAST;
```

**Kết quả:**

| department_name | la_dong_tong | so_nv | tong_luong |
|---|---|---|---|
| Ban Giám đốc | 0 | 1 | 60000 |
| Kho vận | 0 | 3 | 47000 |
| Kinh doanh | 0 | 5 | 100000 |
| Kỹ thuật | 0 | 4 | 114000 |
| Marketing | 0 | 3 | 67000 |
| NULL | 0 | 1 | 6000 |
| NULL | 1 | 17 | 394000 |

Giờ hai dòng `NULL` đã khác nhau: dòng của thực tập sinh có `la_dong_tong` là 0, dòng tổng có `la_dong_tong` là 1. Dùng `GROUPING()` trong một biểu thức `CASE`, bạn gắn được nhãn đúng cho từng loại:

```sql
SELECT CASE WHEN GROUPING(d.department_name) = 1 THEN 'Toàn công ty'
            WHEN d.department_name IS NULL THEN '(Chưa phân phòng)'
            ELSE d.department_name
       END AS phong_ban,
       COUNT(*) AS so_nv,
       SUM(e.salary) AS tong_luong
FROM employees e
LEFT JOIN departments d ON d.department_id = e.department_id
GROUP BY ROLLUP (d.department_name)
ORDER BY GROUPING(d.department_name), d.department_name;
```

**Kết quả:**

| phong_ban | so_nv | tong_luong |
|---|---|---|
| Ban Giám đốc | 1 | 60000 |
| Kho vận | 3 | 47000 |
| Kinh doanh | 5 | 100000 |
| Kỹ thuật | 4 | 114000 |
| Marketing | 3 | 67000 |
| (Chưa phân phòng) | 1 | 6000 |
| Toàn công ty | 17 | 394000 |

Thứ tự các nhánh `WHEN` là quan trọng: kiểm tra `GROUPING()` trước, vì ở dòng tổng, `d.department_name` cũng là `NULL`. Và `ORDER BY GROUPING(…)` đặt các dòng tổng xuống cuối mà không cần `NULLS LAST`, một cách sắp xếp chạy được trên cả MySQL.

> **Trên các hệ khác.** PostgreSQL, SQL Server và Oracle có đủ `GROUPING SETS`, `CUBE` và `GROUPING()`. MySQL 8 chỉ có `WITH ROLLUP`, không có `CUBE` hay `GROUPING SETS`, nhưng có hàm `GROUPING()`; muốn có kết quả như `CUBE` trên MySQL, bạn ghép thêm các cấp còn thiếu bằng `UNION ALL`. SQL Server còn có hàm `GROUPING_ID()`, gộp các giá trị `GROUPING()` của nhiều cột thành một số.

## Kết luận

Ba công cụ cho mọi kiểu báo cáo có dòng tổng:

- `GROUPING SETS ((…), (…), ())` gộp nhóm theo đúng những cách được liệt kê; `()` là toàn bộ bảng;
- `ROLLUP (a, b)` là `GROUPING SETS ((a, b), (a), ())`, theo thứ bậc;
- `CUBE (a, b)` là `GROUPING SETS ((a, b), (a), (b), ())`: mọi tổ hợp, 2ⁿ cấp với n cột;
- dòng tổng đánh dấu cột đã cuộn lại bằng `NULL`, dễ nhầm với `NULL` có sẵn trong dữ liệu;
- `GROUPING(cột)` trả về 1 khi cột đã được cuộn lại, 0 khi cột mang giá trị thật, kể cả `NULL`; hãy dùng nó để gắn nhãn và để sắp xếp dòng tổng.

## Quiz

### Câu 1

`GROUP BY GROUPING SETS ((nam), (payment_method), ())` tạo ra những cấp gộp nhóm nào?

- A. Theo năm và phương thức thanh toán cùng lúc
- B. Theo năm; theo phương thức thanh toán; và toàn bộ bảng
- C. Mọi tổ hợp của năm và phương thức thanh toán
- D. Chỉ toàn bộ bảng

**Đáp án: B.** `GROUPING SETS` tạo đúng những cấp được liệt kê, không hơn không kém.

### Câu 2

`CUBE (a, b, c)` tạo ra bao nhiêu cấp gộp nhóm?

- A. 3
- B. 4
- C. 6
- D. 8

**Đáp án: D.** Mỗi cột có mặt hoặc không, nên có 2³ = 8 tổ hợp, kể cả tổ hợp rỗng cho toàn bộ bảng.

### Câu 3

Cách viết nào tương đương với `ROLLUP (nam, quy)`?

- A. `GROUPING SETS ((nam, quy), (nam), ())`
- B. `GROUPING SETS ((nam, quy), (quy), ())`
- C. `CUBE (nam, quy)`
- D. `GROUPING SETS ((nam), (quy))`

**Đáp án: A.** `ROLLUP` bỏ dần các cột từ phải sang trái. C có thêm cấp `(quy)`.

### Câu 4

Trong kết quả của `ROLLUP (department_name)`, một dòng có `department_name` là `NULL` và `GROUPING(department_name)` là 0. Dòng đó là gì?

- A. Dòng tổng của toàn công ty
- B. Nhóm những nhân viên có `department_name` thật sự là `NULL` trong dữ liệu
- C. Một lỗi
- D. Không thể xảy ra

**Đáp án: B.** `GROUPING()` bằng 0 nghĩa là cột không bị cuộn lại, nên `NULL` ở đây là giá trị thật của dữ liệu.

### Câu 5

Vì sao `COALESCE(department_name, 'Toàn công ty')` có thể gắn nhãn sai trong một báo cáo `ROLLUP`?

- A. Vì `COALESCE` không dùng được với `ROLLUP`
- B. Vì nó gắn nhãn "Toàn công ty" cho mọi dòng có `department_name` là `NULL`, kể cả nhóm có `NULL` thật trong dữ liệu
- C. Vì `COALESCE` chỉ nhận số
- D. Vì dòng tổng không có cột `department_name`

**Đáp án: B.** Chỉ `GROUPING()` biết một `NULL` đến từ dữ liệu hay từ việc cuộn lại.

## Thực hành

### Bài 1. Hai báo cáo trong một

Viết một câu truy vấn trả về số khách hàng theo **thành phố**, số khách hàng theo **năm đăng ký**, và tổng số khách hàng, mà không có chi tiết thành phố theo từng năm. Thêm một cột `loai_dong` cho biết mỗi dòng thuộc báo cáo nào: `'Theo thành phố'`, `'Theo năm'` hay `'Tổng cộng'`.

Gợi ý: `GROUPING SETS` với ba cấp; cột `loai_dong` dựa vào `GROUPING()` của hai cột.

**Lời giải**

```sql
SELECT CASE WHEN GROUPING(city) = 0 THEN 'Theo thành phố'
            WHEN GROUPING(EXTRACT(YEAR FROM joined_date)) = 0 THEN 'Theo năm'
            ELSE 'Tổng cộng'
       END AS loai_dong,
       city,
       EXTRACT(YEAR FROM joined_date) AS nam_dang_ky,
       COUNT(*) AS so_khach
FROM customers
GROUP BY GROUPING SETS ((city), (EXTRACT(YEAR FROM joined_date)), ())
ORDER BY GROUPING(city), city, GROUPING(EXTRACT(YEAR FROM joined_date)), nam_dang_ky;
```

**Kết quả:**

| loai_dong | city | nam_dang_ky | so_khach |
|---|---|---|---|
| Theo thành phố | Cần Thơ | NULL | 2 |
| Theo thành phố | Hà Nội | NULL | 5 |
| Theo thành phố | Hải Phòng | NULL | 1 |
| Theo thành phố | Nha Trang | NULL | 2 |
| Theo thành phố | TP. Hồ Chí Minh | NULL | 3 |
| Theo thành phố | Đà Nẵng | NULL | 2 |
| Theo năm | NULL | 2023 | 8 |
| Theo năm | NULL | 2024 | 4 |
| Theo năm | NULL | 2025 | 3 |
| Tổng cộng | NULL | NULL | 15 |

Sáu thành phố, ba năm đăng ký và một dòng tổng cộng: mười dòng, và tổng 15 khách. Hà Nội có nhiều khách nhất. Cột `loai_dong` cho người đọc biết ngay phải đọc mỗi dòng theo chiều nào, thay vì đoán từ vị trí của các ô `NULL`.

### Bài 2. Sản phẩm theo nhà cung cấp

Đếm số sản phẩm của từng nhà cung cấp, với một dòng tổng. Một sản phẩm chưa rõ nhà cung cấp phải hiện ra với nhãn `'(Chưa rõ nhà cung cấp)'`, còn dòng tổng với nhãn `'Tổng cộng'`. Sắp các nhà cung cấp theo tên, dòng tổng ở cuối.

Gợi ý: `LEFT JOIN` từ `products` sang `suppliers`, để không mất sản phẩm chưa rõ nhà cung cấp.

**Lời giải**

```sql
SELECT CASE WHEN GROUPING(s.supplier_name) = 1 THEN 'Tổng cộng'
            WHEN s.supplier_name IS NULL THEN '(Chưa rõ nhà cung cấp)'
            ELSE s.supplier_name
       END AS nha_cung_cap,
       COUNT(*) AS so_san_pham
FROM products p
LEFT JOIN suppliers s ON s.supplier_id = p.supplier_id
GROUP BY ROLLUP (s.supplier_name)
ORDER BY GROUPING(s.supplier_name), s.supplier_name;
```

**Kết quả:**

| nha_cung_cap | so_san_pham |
|---|---|
| Công ty May Việt | 3 |
| Gia dụng An Phú | 4 |
| Phụ kiện Tân Tiến | 5 |
| Thời trang Lụa Xanh | 3 |
| Điện máy Sao Mai | 4 |
| (Chưa rõ nhà cung cấp) | 1 |
| Tổng cộng | 20 |

Năm nhà cung cấp, một sản phẩm chưa rõ nguồn gốc, bình giữ nhiệt 500ml, và tổng 20 sản phẩm. Với `COALESCE` thay cho `GROUPING()`, dòng của bình giữ nhiệt sẽ bị gắn nhãn "Tổng cộng", và báo cáo sẽ có hai dòng "Tổng cộng" với hai con số khác nhau. Nhà cung cấp thứ sáu, Linh kiện Bắc Hà, không xuất hiện vì chưa cung cấp sản phẩm nào; muốn thấy cả họ với số 0, hãy đi từ `suppliers` thay vì từ `products`.

### Bài 3. Bảng tổng hợp doanh thu

Lập "bảng tổng hợp" doanh thu đã giao theo năm và phương thức thanh toán, với đủ tổng theo năm, tổng theo phương thức và tổng cộng. Báo cáo có bao nhiêu dòng? Năm 2025, phương thức nào giảm mạnh nhất so với năm 2024?

Gợi ý: `CUBE` của hai biểu thức.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       payment_method,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY CUBE (EXTRACT(YEAR FROM order_date), payment_method)
ORDER BY GROUPING(EXTRACT(YEAR FROM order_date)), nam,
         GROUPING(payment_method), payment_method;
```

**Kết quả:**

| nam | payment_method | doanh_thu |
|---|---|---|
| 2024 | bank | 4170 |
| 2024 | card | 24480 |
| 2024 | cod | 13300 |
| 2024 | NULL | 41950 |
| 2025 | bank | 4160 |
| 2025 | card | 21060 |
| 2025 | cod | 3250 |
| 2025 | NULL | 28470 |
| NULL | bank | 8330 |
| NULL | card | 45540 |
| NULL | cod | 16550 |
| NULL | NULL | 70420 |

Mười hai dòng: 6 dòng chi tiết, 2 dòng tổng theo năm, 3 dòng tổng theo phương thức, và 1 dòng tổng cộng. Thanh toán khi nhận hàng giảm mạnh nhất, từ 13300 xuống 3250; thanh toán qua ngân hàng gần như không đổi. Đây là kiểu phát hiện mà một bảng tổng hợp đầy đủ giúp nhìn ra ngay: ở các dòng tổng theo phương thức, `'cod'` vẫn đứng thứ hai, và chỉ khi nhìn vào chi tiết từng năm, sự sụt giảm mới lộ ra.
