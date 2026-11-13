# WHERE so với HAVING; thứ tự xử lý logic của SELECT

*3 phút đọc*

"Khách hàng nào có doanh thu trên 10 triệu, **chỉ tính những đơn đã giao**?" Câu hỏi này chứa hai điều kiện thuộc hai loại khác nhau. "Chỉ tính đơn đã giao" là điều kiện trên **từng đơn hàng**. "Doanh thu trên 10 triệu" là điều kiện trên **tổng của cả nhóm**. Đặt nhầm chỗ, câu lệnh có thể báo lỗi, hoặc tệ hơn, chạy trơn tru nhưng cho ra con số sai.

Bài này giúp bạn phân biệt rạch ròi `WHERE` và `HAVING`, đồng thời tổng kết toàn bộ thứ tự xử lý của một câu `SELECT`.

## Hai thời điểm lọc

- `WHERE` lọc **dòng**, **trước** khi chia nhóm. Nó dùng cho điều kiện trên giá trị của từng dòng, như `status = 'delivered'` hay `employee_id IS NOT NULL`.
- `HAVING` lọc **nhóm**, **sau** khi đã tổng hợp. Nó dùng cho điều kiện trên kết quả tổng hợp, như `SUM(total_amount) > 10000` hay `COUNT(*) >= 8`.

Câu hỏi ở đầu bài cần cả hai:

```sql
SELECT customer_id, COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY customer_id
HAVING SUM(total_amount) > 10000
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| customer_id | so_don | doanh_thu |
|---|---|---|
| 6 | 3 | 13540 |
| 9 | 2 | 10580 |
| 8 | 3 | 10290 |

Nếu bỏ `WHERE`, đơn hủy và đơn chưa giao cũng được cộng vào doanh thu, và danh sách sẽ khác đi.

## Giải quyết bẫy nhóm NULL của bài trước

Ở bài B43, khi tìm nhân viên phụ trách từ 8 đơn trở lên, nhóm `NULL` (đơn online) lọt vào kết quả. Cách sửa là loại các dòng đó **ngay từ `WHERE`**, trước khi chia nhóm:

```sql
SELECT employee_id, COUNT(*) AS so_don
FROM orders
WHERE employee_id IS NOT NULL
GROUP BY employee_id
HAVING COUNT(*) >= 8;
```

**Kết quả:**

| employee_id | so_don |
|---|---|
| 6 | 8 |

Khi các dòng `NULL` đã bị loại, nhóm `NULL` không còn được tạo ra nữa.

## Khi đặt ở đâu cũng được

Với điều kiện trên **cột nhóm**, đặt ở `WHERE` hay `HAVING` đều cho cùng một kết quả. Ví dụ, `WHERE city <> 'Hà Nội'` và `HAVING city <> 'Hà Nội'` đều loại nhóm Hà Nội. Nhưng nên dùng `WHERE`: loại dòng sớm thì hệ thống bớt việc phải chia nhóm, và người đọc hiểu ngay đó là điều kiện trên dòng.

## Thứ tự xử lý logic đầy đủ

![Bảy mệnh đề theo thứ tự xử lý: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT; WHERE lọc từng dòng trước khi gộp, HAVING lọc từng nhóm sau khi gộp; alias sinh ra ở SELECT nên chỉ ORDER BY dùng được](images/basic-44/thu-tu-xu-ly.svg)

Đến đây, bạn đã biết mọi mệnh đề của một câu `SELECT` cơ bản. Đây là thứ tự chúng được xử lý:

| Thứ tự | Mệnh đề | Làm gì |
|---|---|---|
| 1 | `FROM` | lấy nguồn dữ liệu |
| 2 | `WHERE` | lọc dòng |
| 3 | `GROUP BY` | chia nhóm |
| 4 | `HAVING` | lọc nhóm |
| 5 | `SELECT` | tính các cột kết quả, đặt alias |
| 6 | `DISTINCT` | loại dòng trùng |
| 7 | `ORDER BY` | sắp xếp |
| 8 | `LIMIT` / `OFFSET` | cắt kết quả |

Hãy để ý rằng thứ tự **viết** khác với thứ tự **xử lý**: bạn viết `SELECT` đầu tiên, nhưng nó lại được xử lý ở bước thứ năm.

## Vì sao alias chỉ nên dùng ở ORDER BY?

Bảng trên trả lời câu hỏi đã theo bạn từ bài B05. Alias được tạo ra ở bước 5 (`SELECT`). Theo chuẩn SQL, nó **chưa tồn tại** ở `WHERE` (bước 2), `GROUP BY` (bước 3) và `HAVING` (bước 4), nhưng đã có sẵn ở `ORDER BY` (bước 7).

Môi trường học thì dễ tính hơn: nó "nhìn trước" các alias trong `SELECT`, để bạn có thể viết `WHERE luong_nam > 300000` hay `HAVING so_khach >= 2`. Đây chỉ là một tiện ích riêng của môi trường học, không làm thay đổi thứ tự xử lý ở trên. PostgreSQL, SQL Server, và cả MySQL (với `WHERE`) đều báo lỗi những câu lệnh như vậy.

> **Quy tắc của khóa học.** Chỉ dùng alias ở `ORDER BY`. Ở mọi chỗ khác, viết lại biểu thức gốc.

## Câu lệnh được xử lý như thế nào?

Hãy đi lại câu lệnh ở đầu bài theo đúng thứ tự xử lý.

**Bước 1 – FROM orders.** Hệ thống lấy 38 đơn hàng.

**Bước 2 – WHERE status = 'delivered'.** Còn lại 29 đơn đã giao.

**Bước 3 – GROUP BY customer_id.** 29 đơn được chia thành 11 nhóm khách hàng. Bảng dưới là giá trị tổng hợp của từng nhóm:

**Kết quả:**

| nhom | so_don | doanh_thu |
|---|---|---|
| 1 | 5 | 5890 |
| 2 | 4 | 7870 |
| 3 | 3 | 3620 |
| 4 | 3 | 9910 |
| 5 | 1 | 990 |
| 6 | 3 | 13540 |
| 7 | 1 | 740 |
| 8 | 3 | 10290 |
| 9 | 2 | 10580 |
| 10 | 2 | 2920 |
| 14 | 2 | 4070 |

**Bước 4 – HAVING SUM(total_amount) > 10000.** Chỉ 3 nhóm có doanh thu vượt 10000.

**Bước 5 và 6 – SELECT, ORDER BY doanh_thu DESC.** Ba nhóm còn lại được hiển thị, xếp theo doanh thu giảm dần:

**Kết quả:**

| customer_id | so_don | doanh_thu |
|---|---|---|
| 6 | 3 | 13540 |
| 9 | 2 | 10580 |
| 8 | 3 | 10290 |

## Hai lỗi hay gặp

**Đặt điều kiện trên dòng vào HAVING.** Khi `status` không phải cột nhóm, `HAVING status = 'delivered'` sẽ báo lỗi: sau khi chia nhóm theo khách hàng, mỗi nhóm có nhiều trạng thái khác nhau.

```sql
SELECT customer_id, SUM(total_amount) AS doanh_thu
FROM orders
GROUP BY customer_id
HAVING status = 'delivered';
```

**Lỗi**

```text
Binder Error: column "status" must appear in the GROUP BY clause or be used in an aggregate function
```

**Quên WHERE nên tổng hợp sai phạm vi.** Câu lệnh không báo lỗi, nhưng doanh thu bao gồm cả đơn hủy. Hãy luôn tự hỏi "dòng nào được tính?" trước khi hỏi "nhóm nào được giữ?".

## Kết luận

`WHERE` và `HAVING` đều là bộ lọc, nhưng hoạt động ở hai thời điểm khác nhau:

- `WHERE` lọc dòng trước khi chia nhóm; `HAVING` lọc nhóm sau khi tổng hợp;
- điều kiện trên giá trị từng dòng đặt ở `WHERE`; điều kiện trên hàm tổng hợp đặt ở `HAVING`;
- loại `NULL` ở `WHERE` để không tạo ra nhóm `NULL`;
- thứ tự xử lý: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`;
- alias chỉ nên dùng ở `ORDER BY`.

## Quiz

### Câu 1

Điều kiện "chỉ tính những đơn đã giao" nên đặt ở đâu?

- A. `WHERE`
- B. `HAVING`
- C. `ORDER BY`
- D. `SELECT`

**Đáp án: A.** Đây là điều kiện trên từng dòng, cần được áp dụng **trước** khi tổng hợp.

### Câu 2

Điều kiện "tổng doanh thu trên 10000" nên đặt ở đâu?

- A. `WHERE`
- B. `HAVING`
- C. `GROUP BY`
- D. `LIMIT`

**Đáp án: B.** Đây là điều kiện trên kết quả tổng hợp của nhóm.

### Câu 3

Có 9 đơn online (`employee_id` là `NULL`); nhân viên 6 phụ trách 8 đơn; nhân viên 7, 8, 9 mỗi người phụ trách 7 đơn. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT employee_id, COUNT(*) AS so_don
FROM orders
WHERE employee_id IS NOT NULL
GROUP BY employee_id
HAVING COUNT(*) >= 7;
```

- A. 1
- B. 3
- C. 4
- D. 5

**Đáp án: C.** `WHERE` loại 9 đơn online trước khi chia nhóm, nên không có nhóm `NULL`. Cả 4 nhân viên đều có từ 7 đơn trở lên.

**Kết quả:**

| employee_id | so_don |
|---|---|
| 6 | 8 |
| 7 | 7 |
| 8 | 7 |
| 9 | 7 |

### Câu 4

Thứ tự xử lý logic nào đúng?

- A. `FROM` → `GROUP BY` → `WHERE` → `HAVING` → `SELECT` → `ORDER BY`
- B. `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY`
- C. `SELECT` → `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `ORDER BY`
- D. `FROM` → `WHERE` → `SELECT` → `GROUP BY` → `HAVING` → `ORDER BY`

**Đáp án: B.** Lọc dòng, chia nhóm, lọc nhóm, rồi mới tính các cột kết quả và sắp xếp.

### Câu 5

Câu lệnh `SELECT salary * 12 AS luong_nam FROM employees WHERE luong_nam > 300000;` chạy được trong môi trường học. Nhận định nào đúng?

- A. Câu lệnh đúng chuẩn SQL và chạy được ở mọi nơi
- B. Câu lệnh chỉ chạy được nhờ môi trường học "nhìn trước" alias; PostgreSQL hay SQL Server sẽ báo lỗi
- C. Câu lệnh chứng tỏ `WHERE` được xử lý sau `SELECT`
- D. Câu lệnh trả về 0 dòng

**Đáp án: B.** Thứ tự xử lý không thay đổi; đây chỉ là tiện ích riêng của môi trường học. Cách viết chuẩn là `WHERE salary * 12 > 300000`.

## Thực hành

### Bài 1. Nhân viên bán hàng chủ lực

Tìm những nhân viên phụ trách từ 8 đơn hàng trở lên, **không tính đơn online**. Hiển thị `employee_id` và `so_don`.

Gợi ý: loại đơn online trước khi chia nhóm, rồi lọc nhóm bằng `HAVING`.

**Lời giải**

```sql
SELECT employee_id, COUNT(*) AS so_don
FROM orders
WHERE employee_id IS NOT NULL
GROUP BY employee_id
HAVING COUNT(*) >= 8;
```

**Kết quả:**

| employee_id | so_don |
|---|---|
| 6 | 8 |

Chỉ có nhân viên 6, với 8 đơn. Viết `HAVING COUNT(*) >= 8 AND employee_id IS NOT NULL` cũng cho cùng kết quả, nhưng lọc ở `WHERE` rõ ràng hơn và loại dòng sớm hơn.

### Bài 2. Phòng ban lương trung bình cao, không tính thực tập sinh

Không tính thực tập sinh, phòng ban nào có lương trung bình trên 20000? Hiển thị `department_id`, `so_nv` và `luong_tb` (làm tròn 0 chữ số), sắp `luong_tb` giảm dần.

Gợi ý: "không tính thực tập sinh" là điều kiện trên từng dòng, dựa vào `job_title`; "lương trung bình trên 20000" là điều kiện trên nhóm.

**Lời giải**

```sql
SELECT department_id, COUNT(*) AS so_nv, ROUND(AVG(salary), 0) AS luong_tb
FROM employees
WHERE job_title <> 'Thực tập sinh'
GROUP BY department_id
HAVING AVG(salary) > 20000
ORDER BY luong_tb DESC;
```

**Kết quả:**

| department_id | so_nv | luong_tb |
|---|---|---|
| 1 | 1 | 60000.0 |
| 3 | 4 | 28500.0 |
| 4 | 3 | 22333.0 |

Ba phòng thỏa điều kiện: 1, 3 và 4. Phòng 2 có lương trung bình đúng 20000 nên không được tính là "trên 20000". Cũng nên lọc bằng giá trị gốc `AVG(salary)` thay vì giá trị đã làm tròn.

### Bài 3. Viết lại cho đúng chuẩn

Câu lệnh sau chạy được trong môi trường học nhưng báo lỗi trên PostgreSQL. Hãy viết lại để chạy được ở mọi nơi, với kết quả giữ nguyên.

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY nam
HAVING doanh_thu > 40000
ORDER BY nam;
```

Gợi ý: tìm những chỗ dùng alias ngoài `ORDER BY`, và thay chúng bằng biểu thức gốc.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date)
HAVING SUM(total_amount) > 40000
ORDER BY nam;
```

**Kết quả:**

| nam | doanh_thu |
|---|---|
| 2024 | 41950 |

Có hai chỗ cần sửa: `GROUP BY nam` và `HAVING doanh_thu`. Alias ở `ORDER BY` thì giữ nguyên được, vì nó chạy đúng trên mọi hệ. Kết quả cho thấy chỉ năm 2024 có doanh thu (không tính đơn hủy) vượt 40 triệu.
