# GROUP BY

*3 phút đọc*

Ở chương trước, muốn biết mỗi thành phố có bao nhiêu khách hàng, bạn phải chạy một câu `COUNT` cho từng thành phố: một câu cho Hà Nội, một câu cho Đà Nẵng, một câu cho Cần Thơ… Với 6 thành phố đã đủ mệt, với 63 tỉnh thành thì gần như không thể.

`GROUP BY` giải quyết đúng vấn đề này. Nó chia dữ liệu thành từng **nhóm**, rồi tính hàm tổng hợp cho **mỗi nhóm**, tất cả trong một câu lệnh. Đây là một trong những công cụ mạnh nhất của SQL, và là nền tảng của gần như mọi báo cáo.

## Cú pháp

```sql
SELECT cột_nhóm, HÀM_TỔNG_HỢP(...)
FROM bảng
WHERE ...
GROUP BY cột_nhóm;
```

Hệ thống chia các dòng thành **nhóm**: mỗi nhóm gồm những dòng có cùng giá trị ở `cột_nhóm`. Sau đó, hàm tổng hợp được tính **riêng cho từng nhóm**, và kết quả có **một dòng cho mỗi nhóm**.

Số khách hàng của từng thành phố:

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
ORDER BY so_khach DESC, city;
```

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |
| Cần Thơ | 2 |
| Nha Trang | 2 |
| Đà Nẵng | 2 |
| Hải Phòng | 1 |

Một câu lệnh, sáu thành phố, sáu con số.

## Quy tắc vàng của SELECT khi có GROUP BY

Mỗi nhóm thu về **đúng một dòng**. Vì vậy, trong `SELECT` chỉ được có hai loại thứ:

- các cột có trong `GROUP BY`, vì chúng có cùng một giá trị trong cả nhóm;
- các hàm tổng hợp, vì chúng trả về một giá trị cho cả nhóm.

Một cột khác, chẳng hạn `full_name`, có rất nhiều giá trị khác nhau trong một nhóm thành phố. Hệ thống không biết nên hiển thị tên nào, nên báo lỗi:

```sql
SELECT city, full_name, COUNT(*) AS so_khach
FROM customers
GROUP BY city;
```

**Lỗi**

```text
Binder Error: column "full_name" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("full_name") if the exact value of "full_name" is not important.
```

## NULL cũng là một nhóm

Những dòng có `NULL` ở cột nhóm được gom vào **một nhóm `NULL`** chung:

```sql
SELECT department_id, COUNT(*) AS so_nv, ROUND(AVG(salary), 0) AS luong_tb
FROM employees
GROUP BY department_id
ORDER BY department_id;
```

**Kết quả:**

| department_id | so_nv | luong_tb |
|---|---|---|
| 1 | 1 | 60000.0 |
| 2 | 5 | 20000.0 |
| 3 | 4 | 28500.0 |
| 4 | 3 | 22333.0 |
| 5 | 3 | 15667.0 |
| NULL | 1 | 6000.0 |

Dòng `NULL` chính là thực tập sinh chưa có phòng ban. Còn phòng 6 (Pháp chế) thì **không** xuất hiện, vì không có nhân viên nào thuộc phòng đó: `GROUP BY` chỉ tạo nhóm từ những giá trị **thực sự có** trong dữ liệu.

## Câu lệnh được xử lý như thế nào?

Hãy xem số đơn và tổng tiền theo trạng thái, cho các đơn từ ngày 01/11/2025:

```sql
SELECT status, COUNT(*) AS so_don, SUM(total_amount) AS tong_tien
FROM orders
WHERE order_date >= DATE '2025-11-01'
GROUP BY status
ORDER BY so_don DESC;
```

**Bước 1 – FROM orders.** Hệ thống lấy 38 đơn hàng.

**Bước 2 – WHERE order_date >= DATE '2025-11-01'.** Còn lại 7 đơn.

**Bước 3 – GROUP BY status.** 7 dòng được chia thành 3 nhóm theo trạng thái. Bảng dưới xếp những dòng cùng nhóm cạnh nhau để bạn dễ thấy từng nhóm:

**Kết quả:**

| nhom | order_id | total_amount |
|---|---|---|
| delivered | 32 | 1940 |
| delivered | 33 | 2880 |
| pending | 36 | 660 |
| pending | 37 | 150 |
| pending | 38 | 770 |
| shipping | 34 | 600 |
| shipping | 35 | 5990 |

**Bước 4 – SELECT status, COUNT(\*), SUM(total_amount).** Mỗi nhóm thu về một dòng: đếm số đơn và cộng tiền **bên trong nhóm đó**.

**Bước 5 – ORDER BY so_don DESC.** Các nhóm được sắp theo số đơn giảm dần.

**Kết quả:**

| status | so_don | tong_tien |
|---|---|---|
| pending | 3 | 1580 |
| delivered | 2 | 4820 |
| shipping | 2 | 6590 |

## Những điều cần nhớ

**GROUP BY không sắp xếp kết quả.** Các nhóm có thể được trả về theo bất kỳ thứ tự nào, và thứ tự đó có thể thay đổi giữa các lần chạy. Hãy luôn thêm `ORDER BY` khi cần thứ tự. Bạn có thể sắp theo alias của hàm tổng hợp, như `ORDER BY so_khach DESC`.

**GROUP BY không tạo ra nhóm "rỗng".** Phòng ban chưa có nhân viên, tháng không có đơn hàng nào… sẽ không tự xuất hiện trong kết quả. Cách hiện cả những nhóm rỗng cần đến kỹ thuật nối bảng, bạn sẽ học ở khóa Intermediate.

**Khi gặp lỗi "must appear in the GROUP BY clause".** Lỗi này nghĩa là: cột đó có nhiều giá trị trong một nhóm. Bạn có hai lựa chọn: thêm cột đó vào `GROUP BY` (nếu bạn thực sự muốn chia nhóm nhỏ hơn), hoặc bọc nó trong một hàm tổng hợp.

> **Trên các hệ khác.** MySQL ở chế độ cũ (khi tắt tùy chọn `ONLY_FULL_GROUP_BY`) cho phép đặt cột không nhóm trong `SELECT`, và trả về một giá trị **bất kỳ** của nhóm. MySQL 8 ở chế độ mặc định, PostgreSQL, SQL Server và môi trường học đều báo lỗi. Môi trường học còn có cú pháp riêng `GROUP BY ALL`, tự nhóm theo mọi cột không phải hàm tổng hợp; các hệ khác không có, nên khóa học không dùng.

## Kết luận

`GROUP BY` biến những con số tổng hợp đơn lẻ thành cả một bảng thống kê:

- `GROUP BY cột` chia dữ liệu thành các nhóm có cùng giá trị ở cột đó;
- hàm tổng hợp được tính riêng cho từng nhóm, mỗi nhóm cho ra một dòng;
- trong `SELECT` chỉ được có cột nhóm và hàm tổng hợp;
- `NULL` tạo thành một nhóm riêng; giá trị không có trong dữ liệu thì không tạo nhóm;
- `GROUP BY` không sắp xếp kết quả; hãy dùng `ORDER BY`.

## Quiz

### Câu 1

Đơn hàng có 4 trạng thái. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT status, COUNT(*) AS so_don
FROM orders
GROUP BY status;
```

- A. 1
- B. 4
- C. 38
- D. Báo lỗi

**Đáp án: B.** Mỗi trạng thái là một nhóm, và mỗi nhóm cho ra một dòng.

**Kết quả:**

| status | so_don |
|---|---|
| delivered | 29 |
| cancelled | 4 |
| shipping | 2 |
| pending | 3 |

### Câu 2

Nhân viên thuộc 5 phòng ban (1 đến 5), và một thực tập sinh chưa có phòng ban. Câu lệnh sau trả về gì?

```sql
SELECT department_id, COUNT(*) AS so_nv
FROM employees
GROUP BY department_id;
```

- A. 5 dòng
- B. 6 dòng, trong đó có một nhóm `NULL`
- C. 6 dòng, gồm cả phòng 6
- D. 17 dòng

**Đáp án: B.** `NULL` tạo thành một nhóm riêng. Phòng 6 không có nhân viên nên không xuất hiện.

**Kết quả:**

| department_id | so_nv |
|---|---|
| NULL | 1 |
| 1 | 1 |
| 2 | 5 |
| 3 | 4 |
| 4 | 3 |
| 5 | 3 |

### Câu 3

Câu lệnh nào **báo lỗi**?

- A. `SELECT city, COUNT(*) FROM customers GROUP BY city;`
- B. `SELECT city, MAX(joined_date) FROM customers GROUP BY city;`
- C. `SELECT city, email FROM customers GROUP BY city;`
- D. `SELECT COUNT(*) FROM customers GROUP BY city;`

**Đáp án: C.** `email` không có trong `GROUP BY` và không nằm trong hàm tổng hợp. D vẫn hợp lệ: có thể nhóm theo `city` mà không hiển thị `city`, dù kết quả khi đó khá khó hiểu.

### Câu 4

Danh mục 4 có 4 sản phẩm (giá 150, 320, 450, `NULL`); danh mục 5 có 2 sản phẩm (giá 420, 180). Trong kết quả dưới đây, dòng của danh mục 4 có `so_sp` và `gia_tb` bằng bao nhiêu?

```sql
SELECT category_id, COUNT(*) AS so_sp, ROUND(AVG(price), 1) AS gia_tb
FROM products
WHERE category_id IN (4, 5)
GROUP BY category_id
ORDER BY category_id;
```

- A. 4 và 230.0
- B. 4 và 306.7
- C. 3 và 306.7
- D. 6 và 304.0

**Đáp án: B.** `COUNT(*)` đếm cả 4 sản phẩm, còn `AVG` bỏ qua giá `NULL` nên chia cho 3. D là kết quả khi không chia nhóm.

**Kết quả:**

| category_id | so_sp | gia_tb |
|---|---|---|
| 4 | 4 | 306.7 |
| 5 | 2 | 300.0 |

### Câu 5

Phát biểu nào đúng về `GROUP BY`?

- A. `GROUP BY` tự sắp xếp kết quả theo cột nhóm
- B. `GROUP BY` tạo nhóm cho mọi giá trị có thể có, kể cả giá trị không có trong dữ liệu
- C. Mỗi nhóm cho ra đúng một dòng trong kết quả
- D. Trong `SELECT` có thể đặt bất kỳ cột nào

**Đáp án: C.** `GROUP BY` không sắp xếp (A sai), không tạo nhóm rỗng (B sai), và chỉ cho phép cột nhóm cùng hàm tổng hợp trong `SELECT` (D sai).

## Thực hành

### Bài 1. Số khách theo thành phố

Hiển thị mỗi thành phố và số khách hàng (`so_khach`), thành phố nhiều khách nhất trước; bằng nhau thì theo tên thành phố.

Gợi ý: nhóm theo `city`, đếm bằng `COUNT(*)`, sắp theo `so_khach DESC, city`.

**Lời giải**

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
ORDER BY so_khach DESC, city;
```

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |
| Cần Thơ | 2 |
| Nha Trang | 2 |
| Đà Nẵng | 2 |
| Hải Phòng | 1 |

Hà Nội dẫn đầu với 5 khách. Lưu ý rằng `SELECT DISTINCT city, COUNT(*)` không thay thế được `GROUP BY`: `DISTINCT` không chia nhóm, và câu lệnh đó sẽ báo lỗi.

### Bài 2. Sản phẩm theo danh mục

Với mỗi danh mục có sản phẩm, hiển thị `category_id`, số sản phẩm (`so_sp`), giá thấp nhất (`gia_min`) và giá cao nhất (`gia_max`), sắp theo `category_id`.

Gợi ý: nhóm theo `category_id`, với ba hàm tổng hợp `COUNT`, `MIN`, `MAX`.

**Lời giải**

```sql
SELECT category_id, COUNT(*) AS so_sp, MIN(price) AS gia_min, MAX(price) AS gia_max
FROM products
GROUP BY category_id
ORDER BY category_id;
```

**Kết quả:**

| category_id | so_sp | gia_min | gia_max |
|---|---|---|---|
| 4 | 4 | 150 | 450 |
| 5 | 2 | 180 | 420 |
| 6 | 2 | 5990 | 8990 |
| 7 | 7 | 90 | 2490 |
| 8 | 5 | 220 | 1890 |

Danh mục 7 (Phụ kiện điện tử) có nhiều sản phẩm nhất. Nếu bạn thêm `product_name` vào `SELECT`, câu lệnh sẽ báo lỗi: mỗi danh mục có nhiều sản phẩm, nên tên sản phẩm không phải giá trị chung của nhóm.

### Bài 3. Đơn hàng theo phương thức thanh toán

Với mỗi phương thức thanh toán, hiển thị số đơn (`so_don`) và tổng tiền (`tong_tien`) của **mọi** đơn hàng, sắp tổng tiền giảm dần.

Gợi ý: nhóm theo `payment_method`; dùng `COUNT(*)` và `SUM(total_amount)`.

**Lời giải**

```sql
SELECT payment_method, COUNT(*) AS so_don, SUM(total_amount) AS tong_tien
FROM orders
GROUP BY payment_method
ORDER BY tong_tien DESC;
```

**Kết quả:**

| payment_method | so_don | tong_tien |
|---|---|---|
| card | 17 | 54580 |
| cod | 13 | 26740 |
| bank | 8 | 8990 |

Thanh toán bằng thẻ chiếm phần lớn số tiền. Cột dùng để nhóm luôn là cột mà câu hỏi nhắc tới bằng cụm "theo từng…": ở đây là "theo từng phương thức thanh toán".
