# Hàm ngày tháng: EXTRACT, DATE_TRUNC, INTERVAL, DATE_DIFF

*3 phút đọc*

Gần như mọi báo cáo kinh doanh đều xoay quanh thời gian. Doanh thu **theo tháng**. Đơn hàng **trong quý này**. Giao hàng mất **bao nhiêu ngày**. Bảo hành **hết hạn khi nào**. Để trả lời những câu hỏi đó, bạn cần biết cách lấy ra một phần của ngày, cộng trừ thời gian, và đo khoảng cách giữa hai ngày.

Có một điều cần biết trước: hàm ngày tháng là nhóm hàm **khác nhau nhiều nhất** giữa các hệ quản trị. Bài này dạy bộ hàm của môi trường học, và có một bảng đối chiếu ở cuối để bạn biết cách viết tương ứng trên các hệ khác.

## EXTRACT: lấy một phần của ngày

`EXTRACT(phần FROM ngày)` lấy ra một thành phần của giá trị ngày, với `phần` là `YEAR` (năm), `QUARTER` (quý), `MONTH` (tháng) hoặc `DAY` (ngày):

```sql
SELECT order_id, order_date,
       EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(QUARTER FROM order_date) AS quy,
       EXTRACT(MONTH FROM order_date) AS thang,
       EXTRACT(DAY FROM order_date) AS ngay
FROM orders
WHERE order_id IN (1, 9, 17, 38);
```

**Kết quả:**

| order_id | order_date | nam | quy | thang | ngay |
|---|---|---|---|---|---|
| 1 | 2024-01-05 | 2024 | 1 | 1 | 5 |
| 9 | 2024-05-28 | 2024 | 2 | 5 | 28 |
| 17 | 2024-11-11 | 2024 | 4 | 11 | 11 |
| 38 | 2025-12-28 | 2025 | 4 | 12 | 28 |

`EXTRACT` là cú pháp chuẩn SQL, chạy được trên MySQL, PostgreSQL, Oracle và môi trường học.

## DATE_TRUNC: đưa về đầu kỳ

`DATE_TRUNC('month', ngày)` trả về ngày đầu tiên của tháng chứa `ngày` đó. Bạn có thể thay `'month'` bằng `'quarter'` hoặc `'year'`. Hàm này rất tiện để gom dữ liệu theo tháng, như bạn sẽ thấy ở chương sau.

```sql
SELECT order_date,
       DATE_TRUNC('month', order_date) AS dau_thang,
       CAST(DATE_TRUNC('month', order_date) AS DATE) AS dau_thang_kieu_ngay
FROM orders
WHERE order_id IN (5, 17, 34);
```

**Kết quả:**

| order_date | dau_thang | dau_thang_kieu_ngay |
|---|---|---|
| 2024-03-03 | 2024-03-01 00:00:00 | 2024-03-01 |
| 2024-11-11 | 2024-11-01 00:00:00 | 2024-11-01 |
| 2025-11-28 | 2025-11-01 00:00:00 | 2025-11-01 |

Để ý cột `dau_thang`: trong môi trường học, `DATE_TRUNC` trả về kiểu **ngày giờ** (`TIMESTAMP`), nên có thêm phần `00:00:00`. Bọc kết quả trong `CAST(... AS DATE)` (bài B28) để giữ đúng kiểu ngày.

## INTERVAL: cộng trừ thời gian

Để cộng hoặc trừ một khoảng thời gian, dùng `INTERVAL 'n' đơn_vị`, với đơn vị là `DAY`, `MONTH` hay `YEAR`:

```sql
SELECT DATE '2024-01-05' + INTERVAL '7' DAY AS sau_7_ngay,
       DATE '2024-01-31' + INTERVAL '1' MONTH AS sau_1_thang,
       DATE '2024-02-29' + INTERVAL '1' YEAR AS sau_1_nam;
```

**Kết quả:**

| sau_7_ngay | sau_1_thang | sau_1_nam |
|---|---|---|
| 2024-01-12 00:00:00 | 2024-02-29 00:00:00 | 2025-02-28 00:00:00 |

Hai điều đáng chú ý:

- Cộng tháng vào ngày cuối tháng sẽ "dồn" về ngày cuối cùng của tháng đích: 31/01 cộng 1 tháng thành 29/02, vì năm 2024 là năm nhuận. Tương tự, 29/02/2024 cộng 1 năm thành 28/02/2025.
- Kết quả có kiểu `TIMESTAMP`; dùng `CAST(... AS DATE)` khi bạn chỉ cần ngày.

## DATE_DIFF: khoảng cách giữa hai ngày

`DATE_DIFF('day', ngày_bắt_đầu, ngày_kết_thúc)` cho biết từ ngày bắt đầu đến ngày kết thúc là bao nhiêu ngày. Với kiểu `DATE`, phép trừ trực tiếp `ngày_kết_thúc - ngày_bắt_đầu` cũng cho ra số ngày:

```sql
SELECT order_id, order_date, delivered_date,
       DATE_DIFF('day', order_date, delivered_date) AS so_ngay_giao,
       delivered_date - order_date AS phep_tru
FROM orders
WHERE order_id IN (1, 2, 33);
```

**Kết quả:**

| order_id | order_date | delivered_date | so_ngay_giao | phep_tru |
|---|---|---|---|---|
| 1 | 2024-01-05 | 2024-01-08 | 3 | 3 |
| 2 | 2024-01-18 | 2024-01-25 | 7 | 7 |
| 33 | 2025-11-11 | 2025-11-19 | 8 | 8 |

Thứ tự tham số rất quan trọng: "từ ngày nào, đến ngày nào". Đảo ngược hai ngày, bạn sẽ nhận một số âm.

> **Lưu ý.** Với `'month'` hay `'year'`, `DATE_DIFF` đếm số lần **vượt qua ranh giới** tháng hoặc năm, chứ không phải số tháng, số năm tròn. Từ 31/12/2024 đến 01/01/2025 chỉ cách nhau một ngày, nhưng `DATE_DIFF('year', ...)` vẫn cho ra 1:

```sql
SELECT DATE_DIFF('year', DATE '2024-12-31', DATE '2025-01-01') AS so_nam,
       DATE_DIFF('month', DATE '2024-01-31', DATE '2024-02-01') AS so_thang;
```

**Kết quả:**

| so_nam | so_thang |
|---|---|
| 1 | 1 |

Vì vậy, đừng dùng `DATE_DIFF('year', ...)` để tính tuổi hay thâm niên chính xác.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ tính tháng đặt hàng và hạn giao hàng (ngày đặt cộng 5 ngày) của các đơn đang chờ:

```sql
SELECT order_id, order_date,
       EXTRACT(MONTH FROM order_date) AS thang,
       CAST(order_date + INTERVAL '5' DAY AS DATE) AS han_giao
FROM orders
WHERE status = 'pending'
ORDER BY order_date;
```

**Bước 1 – FROM orders, WHERE status = 'pending'.** Còn 3 đơn đang chờ xử lý.

**Bước 2 – SELECT.** Với từng đơn, hệ thống lấy tháng từ `order_date`, rồi cộng 5 ngày và đưa về kiểu ngày để có hạn giao. Đơn 38 đặt ngày 28/12/2025 có hạn giao sang tận năm mới, ngày 02/01/2026.

**Bước 3 – ORDER BY order_date.** Các đơn được sắp theo ngày đặt.

**Kết quả:**

| order_id | order_date | thang | han_giao |
|---|---|---|---|
| 36 | 2025-12-18 | 12 | 2025-12-23 |
| 37 | 2025-12-22 | 12 | 2025-12-27 |
| 38 | 2025-12-28 | 12 | 2026-01-02 |

> **Trên các hệ khác.** Đây là cách viết tương ứng cho một số việc thường gặp:
>
> | Việc cần làm | Môi trường học, PostgreSQL | MySQL | SQL Server |
> |---|---|---|---|
> | Lấy năm | `EXTRACT(YEAR FROM d)` | `EXTRACT(YEAR FROM d)` hoặc `YEAR(d)` | `YEAR(d)` |
> | Ngày đầu tháng | `DATE_TRUNC('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` | `DATEFROMPARTS(YEAR(d), MONTH(d), 1)` |
> | Cộng 7 ngày | `d + INTERVAL '7' DAY` | `d + INTERVAL 7 DAY` | `DATEADD(day, 7, d)` |
> | Số ngày giữa hai ngày | `DATE_DIFF('day', a, b)` hoặc `b - a` | `DATEDIFF(b, a)` | `DATEDIFF(day, a, b)` |
>
> Hãy để ý hàng cuối: `DATEDIFF` của MySQL nhận **ngày kết thúc trước**, ngược với `DATE_DIFF` của môi trường học. PostgreSQL không có `DATE_DIFF`; ở đó, dùng phép trừ `b - a`.

## Kết luận

Với bốn công cụ trong bài, bạn đã xử lý được hầu hết các câu hỏi về thời gian:

- `EXTRACT(YEAR | QUARTER | MONTH | DAY FROM d)` lấy một phần của ngày;
- `DATE_TRUNC('month', d)` đưa ngày về đầu tháng (hoặc đầu quý, đầu năm); kết quả có kiểu ngày giờ;
- `d + INTERVAL 'n' đơn_vị` cộng thời gian; cộng tháng vào ngày cuối tháng sẽ dồn về cuối tháng đích;
- `DATE_DIFF('day', bắt_đầu, kết_thúc)` tính số ngày; với tháng, năm, nó đếm số lần vượt qua ranh giới;
- dùng `CAST(... AS DATE)` khi chỉ cần kiểu ngày;
- hàm ngày tháng khác nhau nhiều giữa các hệ, nhất là thứ tự tham số của `DATEDIFF`.

## Quiz

### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT EXTRACT(QUARTER FROM DATE '2024-08-15') AS quy;
```

- A. 2
- B. 3
- C. 8
- D. 15

**Đáp án: B.** Tháng 8 thuộc quý 3, gồm các tháng 7, 8, 9.

**Kết quả:**

| quy |
|---|
| 3 |

### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT DATE_DIFF('day', DATE '2024-01-05', DATE '2024-01-08') AS so_ngay;
```

- A. −3
- B. 3
- C. 4
- D. 8

**Đáp án: B.** Từ ngày 5 đến ngày 8 là 3 ngày. Nếu đảo thứ tự hai ngày, kết quả sẽ là −3.

**Kết quả:**

| so_ngay |
|---|
| 3 |

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT CAST(DATE '2024-01-31' + INTERVAL '1' MONTH AS DATE) AS ket_qua;
```

- A. 2024-02-31
- B. 2024-03-02
- C. 2024-02-29
- D. Báo lỗi

**Đáp án: C.** Tháng 2/2024 không có ngày 31, nên kết quả dồn về ngày cuối cùng của tháng 2, là ngày 29 vì năm 2024 là năm nhuận.

**Kết quả:**

| ket_qua |
|---|
| 2024-02-29 |

### Câu 4

Câu lệnh sau trả về gì?

```sql
SELECT DATE_DIFF('year', DATE '2024-12-31', DATE '2025-01-01') AS so_nam;
```

- A. 0
- B. 1
- C. 0.003
- D. Báo lỗi

**Đáp án: B.** Với `'year'`, `DATE_DIFF` đếm số lần vượt qua ranh giới năm. Hai ngày chỉ cách nhau một ngày nhưng nằm ở hai năm khác nhau.

**Kết quả:**

| so_nam |
|---|
| 1 |

### Câu 5

Trên MySQL, `DATEDIFF(DATE '2024-01-08', DATE '2024-01-05')` cho kết quả 3. Cách viết nào cho cùng kết quả trong môi trường học?

- A. `DATE_DIFF('day', DATE '2024-01-08', DATE '2024-01-05')`
- B. `DATE_DIFF('day', DATE '2024-01-05', DATE '2024-01-08')`
- C. `DATEDIFF(DATE '2024-01-08', DATE '2024-01-05')`
- D. `DATE_DIFF(DATE '2024-01-05', DATE '2024-01-08')`

**Đáp án: B.** `DATEDIFF` của MySQL nhận ngày kết thúc trước, còn `DATE_DIFF` của môi trường học nhận ngày bắt đầu trước. A cho ra −3; C không tồn tại trong môi trường học; D thiếu tham số đơn vị.

## Thực hành

### Bài 1. Nhân viên vào làm trong quý 3

Công ty tổ chức "sinh nhật thâm niên" cho những nhân viên vào làm trong quý 3, dù là năm nào. Hiển thị `full_name`, `hire_date` và `thang_vao_lam`, sắp theo tháng rồi theo ngày vào làm.

Gợi ý: lọc bằng `EXTRACT(QUARTER FROM hire_date)`, hiển thị tháng bằng `EXTRACT(MONTH FROM hire_date)`.

**Lời giải**

```sql
SELECT full_name, hire_date, EXTRACT(MONTH FROM hire_date) AS thang_vao_lam
FROM employees
WHERE EXTRACT(QUARTER FROM hire_date) = 3
ORDER BY thang_vao_lam, hire_date;
```

**Kết quả:**

| full_name | hire_date | thang_vao_lam |
|---|---|---|
| Bùi Văn Long | 2020-07-15 | 7 |
| Tạ Minh Khoa | 2024-07-01 | 7 |
| Hoàng Anh Tuấn | 2018-08-01 | 8 |
| Lê Hoàng Nam | 2016-09-01 | 9 |
| Trịnh Bảo Ngọc | 2022-09-05 | 9 |

Có 5 người. Nếu bạn lọc bằng `hire_date BETWEEN DATE '2024-07-01' AND DATE '2024-09-30'`, bạn chỉ lấy được quý 3 của **năm 2024**, trong khi đề hỏi quý 3 của bất kỳ năm nào. Và nhớ rằng không nên viết `WHERE thang_vao_lam IN (7, 8, 9)`, vì alias chưa tồn tại ở bước `WHERE`.

### Bài 2. Hạn bảo hành 12 tháng

Sản phẩm được bảo hành 12 tháng kể từ ngày giao. Với các đơn **giao trong tháng 11/2025**, hiển thị `order_id`, `delivered_date` và `het_bao_hanh` (kiểu ngày), sắp theo `order_id`.

Gợi ý: lọc `delivered_date` trong tháng 11/2025, cộng `INTERVAL '12' MONTH`, rồi bọc trong `CAST(... AS DATE)`.

**Lời giải**

```sql
SELECT order_id, delivered_date,
       CAST(delivered_date + INTERVAL '12' MONTH AS DATE) AS het_bao_hanh
FROM orders
WHERE delivered_date BETWEEN DATE '2025-11-01' AND DATE '2025-11-30'
ORDER BY order_id;
```

**Kết quả:**

| order_id | delivered_date | het_bao_hanh |
|---|---|---|
| 32 | 2025-11-15 | 2026-11-15 |
| 33 | 2025-11-19 | 2026-11-19 |

Viết `INTERVAL '1' YEAR` cũng cho cùng kết quả. Nhưng nếu viết `delivered_date + 12`, bạn đang cộng 12 **ngày** chứ không phải 12 tháng: hạn bảo hành của đơn 32 sẽ thành ngày 27/11/2025.
