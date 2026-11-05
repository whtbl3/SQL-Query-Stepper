# INTERSECT và EXCEPT

*4 phút đọc*

Năm 2025 vừa khép lại, và giám đốc muốn kiểm tra sức khỏe của tệp khách hàng bằng ba câu hỏi: bao nhiêu khách của năm 2024 đã **quay lại** mua tiếp trong năm 2025? Ai là khách **mới** của năm 2025? Và ai đã **rời bỏ** cửa hàng?

Cả ba câu hỏi đều so sánh hai danh sách: khách mua năm 2024 và khách mua năm 2025. Khách quay lại là những người có mặt ở **cả hai** danh sách; khách mới là người có ở danh sách 2025 nhưng **không có** ở danh sách 2024; khách rời bỏ thì ngược lại. Bài trước, bạn đã dùng `UNION` để gộp hai danh sách. Bài này giới thiệu hai toán tử còn lại để so sánh chúng: `INTERSECT` và `EXCEPT`.

## Ba phép toán trên hai tập hợp

![A gồm 1, 2, 3, 4 và B gồm 3, 4, 5. A UNION B là 1, 2, 3, 4, 5; A INTERSECT B là 3, 4; A EXCEPT B là 1, 2](images/intermediate-16/phep-toan-tap-hop.svg)

Nếu coi mỗi kết quả `SELECT` là một tập hợp các dòng, thì ba toán tử tập hợp tương ứng với ba phép toán quen thuộc:

- `A UNION B`: những dòng có ở A **hoặc** ở B (phép hợp);
- `A INTERSECT B`: những dòng có ở **cả** A **và** B (phép giao);
- `A EXCEPT B`: những dòng có ở A nhưng **không có** ở B (phép hiệu).

Hãy thử với hai danh sách thành phố. Khách hàng ở Cần Thơ, Hà Nội, Hải Phòng, Nha Trang, TP. Hồ Chí Minh và Đà Nẵng. Nhà cung cấp cũng ở sáu thành phố, gồm năm thành phố trên (trừ Nha Trang) cộng thêm Huế.

## INTERSECT: phần chung

Những thành phố vừa có khách hàng, vừa có nhà cung cấp:

```sql
SELECT city FROM customers
INTERSECT
SELECT city FROM suppliers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Hải Phòng |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Năm thành phố chung. Nha Trang (chỉ có khách) và Huế (chỉ có nhà cung cấp) không có mặt.

## EXCEPT: phần chỉ có ở vế thứ nhất

Những thành phố có khách hàng nhưng **chưa có** nhà cung cấp nào:

```sql
SELECT city FROM customers
EXCEPT
SELECT city FROM suppliers;
```

**Kết quả:**

| city |
|---|
| Nha Trang |

Hãy đọc `A EXCEPT B` là "A, trừ đi những gì có trong B". Khác với `UNION` và `INTERSECT`, `EXCEPT` **không đối xứng**: đảo hai vế, bạn sẽ nhận được thành phố có nhà cung cấp nhưng chưa có khách hàng, tức là Huế.

## Phân tích khách hàng theo năm

Giờ hãy trả lời câu hỏi của giám đốc. Ta chỉ tính những đơn không bị hủy, vì một đơn bị hủy không phải là một lần mua hàng thật sự.

**Khách quay lại**, tức là khách có mua ở cả hai năm:

```sql
SELECT customer_id FROM orders
WHERE status <> 'cancelled' AND order_date < DATE '2025-01-01'
INTERSECT
SELECT customer_id FROM orders
WHERE status <> 'cancelled' AND order_date >= DATE '2025-01-01'
ORDER BY customer_id;
```

**Kết quả:**

| customer_id |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 6 |
| 7 |
| 8 |
| 10 |

**Khách mới năm 2025**, tức là khách có mua năm 2025 nhưng không mua năm 2024:

```sql
SELECT customer_id FROM orders
WHERE status <> 'cancelled' AND order_date >= DATE '2025-01-01'
EXCEPT
SELECT customer_id FROM orders
WHERE status <> 'cancelled' AND order_date < DATE '2025-01-01'
ORDER BY customer_id;
```

**Kết quả:**

| customer_id |
|---|
| 9 |
| 14 |

Có 8 khách quay lại và 2 khách mới. Khách 9 thật ra không hoàn toàn mới: họ từng đặt một đơn năm 2024, nhưng đơn đó đã bị hủy. Với định nghĩa "mua hàng thật sự", đây vẫn là lần mua đầu tiên của họ.

Để ý rằng không cần `DISTINCT`: một khách có ba đơn năm 2024 vẫn chỉ xuất hiện một lần. Giống `UNION`, hai toán tử `INTERSECT` và `EXCEPT` tự loại các dòng trùng trong kết quả.

## Câu lệnh được xử lý như thế nào?

Hãy xem lại câu lệnh tìm thành phố chung:

```sql
SELECT city FROM customers
INTERSECT
SELECT city FROM suppliers
ORDER BY city;
```

**Bước 1 – Vế thứ nhất.** Các thành phố của khách hàng. Sau khi loại trùng, còn 6 thành phố.

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

**Bước 2 – Vế thứ hai.** Các thành phố của nhà cung cấp, cũng 6 thành phố.

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Huế |
| Hà Nội |
| Hải Phòng |
| TP. Hồ Chí Minh |
| Đà Nẵng |

**Bước 3 – INTERSECT.** Chỉ giữ những thành phố xuất hiện ở cả hai danh sách. Nha Trang chỉ có ở danh sách thứ nhất, Huế chỉ có ở danh sách thứ hai, nên cả hai bị loại.

**Bước 4 – ORDER BY city.** Sắp xếp kết quả cuối cùng.

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Hải Phòng |
| TP. Hồ Chí Minh |
| Đà Nẵng |

## Những điều cần nhớ

**Cùng quy tắc với UNION.** Hai vế phải có cùng số cột, kiểu tương thích; cột được ghép theo vị trí; `ORDER BY` đặt một lần ở cuối.

**So sánh cả dòng, không chỉ một cột.** Hai dòng chỉ được coi là giống nhau khi **mọi** cột đều giống nhau. Vì vậy, chỉ đưa vào `SELECT` những cột bạn thật sự muốn so sánh. Chẳng hạn, nếu thêm `order_id` vào câu lệnh tìm khách quay lại, bạn sẽ nhận được 0 dòng: mỗi đơn chỉ thuộc về một năm, nên không có cặp (khách, đơn) nào xuất hiện ở cả hai năm.

**Hai NULL được coi là giống nhau.** Khác với phép so sánh `=`, các toán tử tập hợp coi hai giá trị `NULL` là trùng nhau, giống như `DISTINCT`. Điều này có thể gây bất ngờ. Thử tìm những số điện thoại vừa là của khách hàng, vừa là của nhân viên:

```sql
SELECT phone FROM customers
INTERSECT
SELECT phone FROM employees;
```

**Kết quả:**

| phone |
|---|
| NULL |

Không có số điện thoại nào trùng nhau, nhưng kết quả vẫn có một dòng: `NULL`. Cả hai bảng đều có người chưa có số điện thoại, và `INTERSECT` coi hai `NULL` đó là "giống nhau". Muốn tránh, hãy lọc `WHERE phone IS NOT NULL` ở cả hai vế.

**Dữ liệu phải sạch.** Với `INTERSECT` và `EXCEPT`, `'  Lê Văn Cường'` và `'Lê Văn Cường'` là hai giá trị khác nhau. Khi so sánh tên, hãy chuẩn hóa bằng `TRIM`, `UPPER` trước, như bạn sẽ làm ở bài thực hành I19.

> **Trên các hệ khác.** `INTERSECT` và `EXCEPT` có trên PostgreSQL, SQL Server, SQLite và môi trường học; MySQL chỉ hỗ trợ từ phiên bản 8.0.31. Oracle dùng từ khóa `MINUS` thay cho `EXCEPT` (các phiên bản mới chấp nhận cả hai). Một số hệ còn có `INTERSECT ALL` và `EXCEPT ALL` để giữ dòng trùng, nhưng không phải hệ nào cũng có.

## Kết luận

`INTERSECT` và `EXCEPT` giúp bạn so sánh hai danh sách một cách tự nhiên:

- `INTERSECT` lấy những dòng có ở cả hai vế; `EXCEPT` lấy những dòng có ở vế thứ nhất mà không có ở vế thứ hai;
- `EXCEPT` không đối xứng: `A EXCEPT B` khác `B EXCEPT A`;
- cả hai tự loại dòng trùng, và tuân theo cùng quy tắc với `UNION`;
- hai dòng giống nhau khi mọi cột đều giống nhau, nên chỉ chọn những cột cần so sánh;
- hai `NULL` được coi là giống nhau, và dữ liệu cần được chuẩn hóa trước khi so sánh;
- các câu hỏi "quay lại", "mới", "rời bỏ" đều là phép so sánh giữa hai tập khách hàng.

## Quiz

### Câu 1

Khách hàng ở Cần Thơ, Hà Nội, Hải Phòng, Nha Trang, TP. Hồ Chí Minh, Đà Nẵng. Nhà cung cấp ở Hà Nội, TP. Hồ Chí Minh, Đà Nẵng, Cần Thơ, Huế, Hải Phòng. Câu lệnh sau trả về gì?

```sql
SELECT city FROM suppliers
EXCEPT
SELECT city FROM customers;
```

- A. Nha Trang
- B. Huế
- C. Nha Trang và Huế
- D. 5 thành phố chung

**Đáp án: B.** Đây là thành phố có nhà cung cấp mà không có khách hàng. A là kết quả khi đảo hai vế.

**Kết quả:**

| city |
|---|
| Huế |

### Câu 2

Câu hỏi "khách nào mua năm 2024 nhưng **không** mua năm 2025?" (khách rời bỏ) được viết thế nào?

- A. `khách_2024 INTERSECT khách_2025`
- B. `khách_2024 EXCEPT khách_2025`
- C. `khách_2025 EXCEPT khách_2024`
- D. `khách_2024 UNION khách_2025`

**Đáp án: B.** Lấy tập khách năm 2024, trừ đi những ai có trong tập năm 2025. C là khách mới năm 2025.

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT NULL AS x
INTERSECT
SELECT NULL;
```

- A. 0 dòng, vì `NULL = NULL` không đúng
- B. 1 dòng `NULL`
- C. Báo lỗi
- D. 2 dòng `NULL`

**Đáp án: B.** Các toán tử tập hợp coi hai `NULL` là giống nhau, giống như `DISTINCT`, khác với phép so sánh `=`.

**Kết quả:**

| x |
|---|
| NULL |

### Câu 4

Với `INTERSECT`, khi nào hai dòng được coi là giống nhau?

- A. Khi cột đầu tiên giống nhau
- B. Khi mọi cột trong `SELECT` đều giống nhau
- C. Khi khóa chính của bảng giống nhau
- D. Khi có ít nhất một cột giống nhau

**Đáp án: B.** Đơn vị so sánh là cả dòng. Vì vậy, thêm một cột không cần thiết vào `SELECT` có thể làm kết quả rỗng.

### Câu 5

Một khách có 3 đơn không hủy trong năm 2024 và 2 đơn không hủy trong năm 2025. Trong kết quả của câu lệnh tìm khách quay lại bằng `INTERSECT`, mã của khách này xuất hiện mấy lần?

- A. 1
- B. 2
- C. 3
- D. 5

**Đáp án: A.** `INTERSECT` tự loại các dòng trùng, nên mỗi khách chỉ xuất hiện một lần.

## Thực hành

### Bài 1. Khách hàng quay lại

Liệt kê mã những khách có đơn **không bị hủy** ở cả năm 2024 lẫn năm 2025, sắp tăng dần.

Gợi ý: hai câu `SELECT customer_id`, mỗi câu lọc một năm và loại đơn hủy.

**Lời giải**

```sql
SELECT customer_id FROM orders
WHERE status <> 'cancelled'
  AND order_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
INTERSECT
SELECT customer_id FROM orders
WHERE status <> 'cancelled'
  AND order_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
ORDER BY customer_id;
```

**Kết quả:**

| customer_id |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 6 |
| 7 |
| 8 |
| 10 |

Có 8 khách quay lại. Nếu quên loại đơn hủy, bạn sẽ nhận được 10 khách: thêm khách 5, người chỉ có đơn hủy trong năm 2025, và khách 9, người chỉ có đơn hủy trong năm 2024.

### Bài 2. Khách rời bỏ

Liệt kê mã những khách có đơn không bị hủy trong năm 2024, nhưng **không có** đơn không bị hủy nào trong năm 2025.

Gợi ý: tập nào đứng trước `EXCEPT`?

**Lời giải**

```sql
SELECT customer_id FROM orders
WHERE status <> 'cancelled'
  AND order_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
EXCEPT
SELECT customer_id FROM orders
WHERE status <> 'cancelled'
  AND order_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31';
```

**Kết quả:**

| customer_id |
|---|
| 5 |

Chỉ có khách 5: khách này có mua năm 2024, còn đơn năm 2025 thì đã bị hủy. Nếu đảo hai vế, bạn sẽ nhận được khách 9 và 14, tức là khách **mới** của năm 2025.

### Bài 3. Sản phẩm đã bán nhưng chưa có đánh giá

Dùng `EXCEPT`, liệt kê mã những sản phẩm đã từng xuất hiện trong đơn hàng nhưng chưa có đánh giá nào, sắp tăng dần. So sánh với kết quả Bài 4 của bài thực hành I13.

Gợi ý: tập thứ nhất là các mã sản phẩm trong `order_items`, tập thứ hai là các mã sản phẩm trong `reviews`.

**Lời giải**

```sql
SELECT product_id FROM order_items
EXCEPT
SELECT product_id FROM reviews
ORDER BY product_id;
```

**Kết quả:**

| product_id |
|---|
| 3 |
| 5 |
| 9 |
| 10 |
| 11 |
| 14 |
| 19 |

Cùng 7 sản phẩm như khi dùng `LEFT JOIN … IS NULL`, nhưng câu lệnh ngắn hơn nhiều, và không cần `DISTINCT`. Đổi lại, kết quả chỉ có mã sản phẩm. Muốn có thêm tên, bạn không thể chỉ thêm `product_name` vào vế đầu, vì hai vế phải có cùng số cột; cách của bài I13 lúc đó sẽ tiện hơn.
