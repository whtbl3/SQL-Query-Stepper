# Quiz: Hàm xử lý dữ liệu

Chương này giới thiệu bốn nhóm hàm: hàm chuỗi, hàm số, hàm ngày tháng và chuyển kiểu bằng `CAST`. Trong thực tế, chúng hiếm khi đứng một mình mà thường được lồng vào nhau. Bài quiz gom lại câu hỏi của các bài B25 đến B28, rồi kết thúc bằng những câu hỏi tổng hợp mà bạn cần đọc kỹ từng lớp hàm mới trả lời được.

## Ôn lại quiz của từng bài

### B25 · Hàm chuỗi: CONCAT, ||, UPPER, LOWER, SUBSTRING, TRIM, REPLACE

#### Câu 1

Khách số 2 có `email` là `NULL`. Cột `ket_qua` có giá trị gì?

```sql
SELECT 'Email: ' || email AS ket_qua
FROM customers
WHERE customer_id = 2;
```

- A. `Email: `
- B. `Email: NULL`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Với `||`, chỉ cần một phần là `NULL` thì cả kết quả là `NULL`.

**Kết quả:**

| ket_qua |
|---|
| NULL |

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT LENGTH('  Lê') AS do_dai;
```

- A. 2
- B. 3
- C. 4
- D. 5

**Đáp án: C.** Hai khoảng trắng cộng hai chữ "L" và "ê": 4 ký tự. Chữ có dấu vẫn chỉ tính là một ký tự.

**Kết quả:**

| do_dai |
|---|
| 4 |

#### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT SUBSTRING('0901234567', 1, 4) AS ket_qua;
```

- A. `0901`
- B. `9012`
- C. `090`
- D. `4567`

**Đáp án: A.** Bắt đầu từ vị trí 1, lấy 4 ký tự.

**Kết quả:**

| ket_qua |
|---|
| 0901 |

#### Câu 4

Câu lệnh sau trả về gì?

```sql
SELECT TRIM('  Hoàng  Minh  ') AS ket_qua;
```

- A. `Hoàng Minh`
- B. `Hoàng  Minh`, vẫn còn hai khoảng trắng ở giữa
- C. `HoàngMinh`
- D. `  Hoàng  Minh`

**Đáp án: B.** `TRIM` chỉ bỏ khoảng trắng ở đầu và cuối; khoảng trắng ở giữa giữ nguyên.

**Kết quả:**

| ket_qua |
|---|
| 'Hoàng··Minh' |

*Dấu · biểu thị một khoảng trắng.*

#### Câu 5

Với `UPPER(TRIM(full_name))`, hàm nào được tính trước?

- A. `UPPER`
- B. `TRIM`
- C. Hai hàm được tính cùng lúc
- D. Tùy hệ quản trị

**Đáp án: B.** Các hàm lồng nhau được tính từ trong ra ngoài: `TRIM` trước, rồi `UPPER` trên kết quả của `TRIM`.

### B26 · Hàm số: phép chia, ROUND, ABS

#### Câu 1

Trong môi trường học, `7 / 2` bằng bao nhiêu?

```sql
SELECT 7 / 2 AS ket_qua;
```

- A. 3
- B. 3.5
- C. 4
- D. Báo lỗi

**Đáp án: B.** Môi trường học, giống MySQL, trả về số thập phân. Trên PostgreSQL hay SQL Server, kết quả lại là 3.

**Kết quả:**

| ket_qua |
|---|
| 3.5 |

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT 17 % 5 AS ket_qua;
```

- A. 3.4
- B. 3
- C. 2
- D. 5

**Đáp án: C.** 17 = 3 × 5 + 2, nên phần dư là 2.

**Kết quả:**

| ket_qua |
|---|
| 2 |

#### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT ROUND(2.5) AS a, ROUND(-2.5) AS b;
```

- A. a = 2, b = −2
- B. a = 3, b = −2
- C. a = 3, b = −3
- D. a = 2, b = −3

**Đáp án: C.** `ROUND` làm tròn `.5` ra xa số 0.

**Kết quả:**

| a | b |
|---|---|
| 3 | -3 |

#### Câu 4

Bạn cần tính tỉ lệ phần trăm `a / b * 100` cho đúng **trên cả PostgreSQL và môi trường học**, với `a`, `b` là số nguyên. Viết thế nào?

- A. `a / b * 100`
- B. `100 * a / b`
- C. `100.0 * a / b`
- D. `ROUND(a / b) * 100`

**Đáp án: C.** `100.0` là số thập phân, nên ngay phép nhân đầu tiên đã cho ra số thập phân, và phép chia sau đó không bị cắt phần lẻ. Với B, PostgreSQL vẫn thực hiện phép chia số nguyên, ví dụ `100 * 1 / 3` cho ra 33.

#### Câu 5

`ROUND(1234, -2)` cho kết quả bao nhiêu?

- A. 12.34
- B. 1234
- C. 1200
- D. 1300

**Đáp án: C.** Tham số âm làm tròn về bên trái dấu thập phân: `-2` là làm tròn đến hàng trăm.

### B27 · Hàm ngày tháng: EXTRACT, DATE_TRUNC, INTERVAL, DATE_DIFF

#### Câu 1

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

#### Câu 2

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

#### Câu 3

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

#### Câu 4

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

#### Câu 5

Trên MySQL, `DATEDIFF(DATE '2024-01-08', DATE '2024-01-05')` cho kết quả 3. Cách viết nào cho cùng kết quả trong môi trường học?

- A. `DATE_DIFF('day', DATE '2024-01-08', DATE '2024-01-05')`
- B. `DATE_DIFF('day', DATE '2024-01-05', DATE '2024-01-08')`
- C. `DATEDIFF(DATE '2024-01-08', DATE '2024-01-05')`
- D. `DATE_DIFF(DATE '2024-01-05', DATE '2024-01-08')`

**Đáp án: B.** `DATEDIFF` của MySQL nhận ngày kết thúc trước, còn `DATE_DIFF` của môi trường học nhận ngày bắt đầu trước. A cho ra −3; C không tồn tại trong môi trường học; D thiếu tham số đơn vị.

### B28 · CAST và lỗi chuyển kiểu

#### Câu 1

Câu lệnh sau cho kết quả gì?

```sql
SELECT CAST('2024-02-30' AS DATE) AS ket_qua;
```

- A. 2024-03-01
- B. 2024-02-29
- C. `NULL`
- D. Lỗi chuyển kiểu

**Đáp án: D.** Ngày 30/02 không tồn tại nên không chuyển được sang `DATE`; `CAST` báo lỗi chứ không trả về `NULL`.

**Lỗi**

```text
Conversion Error: date field value out of range: "2024-02-30"
```

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT CAST(2.7 AS INTEGER) AS ket_qua;
```

- A. 2
- B. 3
- C. 2.7
- D. Báo lỗi

**Đáp án: B.** Môi trường học làm tròn khi chuyển sang số nguyên. Trên SQL Server, kết quả lại là 2.

**Kết quả:**

| ket_qua |
|---|
| 3 |

#### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT CAST('0901234567' AS BIGINT) AS ket_qua;
```

- A. `0901234567`
- B. `901234567`
- C. Báo lỗi vì có số 0 ở đầu
- D. `NULL`

**Đáp án: B.** Với kiểu số, số 0 ở đầu không mang ý nghĩa nên bị bỏ đi. Đó là lý do số điện thoại nên được lưu dạng chuỗi.

**Kết quả:**

| ket_qua |
|---|
| 901234567 |

#### Câu 4

Câu lệnh `SELECT '10' + 5;` báo lỗi trong môi trường học. Cách sửa nào đúng và chạy được ở mọi hệ?

- A. `SELECT "10" + 5;`
- B. `SELECT CAST('10' AS INTEGER) + 5;`
- C. `SELECT '10' || 5;`
- D. `SELECT '10' + '5';`

**Đáp án: B.** `CAST` chuyển chuỗi sang số trước khi cộng. A dùng nháy kép nên bị hiểu là tên cột; C ghép chuỗi thành `'105'` chứ không cộng; D vẫn là chuỗi.

#### Câu 5

Một cột có 1000 dòng, trong đó 999 dòng là chuỗi số hợp lệ và một dòng là `'N/A'`. Chạy `SELECT CAST(cot AS INTEGER) FROM bang;` sẽ thế nào?

- A. Trả về 999 dòng, bỏ qua dòng lỗi
- B. Trả về 1000 dòng, dòng lỗi là `NULL`
- C. Báo lỗi và không trả về kết quả nào
- D. Trả về 1000 dòng, dòng lỗi là 0

**Đáp án: C.** Một giá trị không chuyển được là đủ làm cả câu lệnh dừng lại.

## Câu hỏi tổng hợp

### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT UPPER(TRIM('  trần thị bình ')) AS ket_qua;
```

- A. `  TRẦN THỊ BÌNH `
- B. `TRẦN THỊ BÌNH`
- C. `Trần Thị Bình`
- D. `TRAN THI BINH`

**Đáp án: B.** Hàm trong cùng chạy trước: `TRIM` bỏ khoảng trắng hai đầu, rồi `UPPER` viết hoa, giữ nguyên dấu tiếng Việt.

**Kết quả:**

| ket_qua |
|---|
| TRẦN THỊ BÌNH |

### Câu 2

Từ 05/01/2024 đến 04/02/2024 là 30 ngày. Câu lệnh sau trả về gì?

```sql
SELECT ROUND(DATE_DIFF('day', DATE '2024-01-05', DATE '2024-02-04') * 1.0 / 7, 1) AS so_tuan;
```

- A. 4
- B. 4.2
- C. 4.3
- D. 5

**Đáp án: C.** 30 / 7 = 4.2857…, làm tròn một chữ số thập phân là 4.3. Nhân với `1.0` giúp phép chia cho kết quả thập phân trên mọi hệ.

**Kết quả:**

| so_tuan |
|---|
| 4.3 |

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT CAST(EXTRACT(YEAR FROM DATE '2025-11-28') AS VARCHAR)
       || '-Q'
       || CAST(EXTRACT(QUARTER FROM DATE '2025-11-28') AS VARCHAR) AS ky;
```

- A. `2025-Q4`
- B. `2025-Q11`
- C. `2025-11-28-Q4`
- D. Báo lỗi vì không thể ghép số

**Đáp án: A.** Lấy năm (2025) và quý (tháng 11 thuộc quý 4), chuyển sang chuỗi, rồi ghép lại.

**Kết quả:**

| ky |
|---|
| 2025-Q4 |

### Câu 4

Câu lệnh sau trả về gì?

```sql
SELECT LENGTH(CAST(1290 AS VARCHAR)) AS so_ky_tu;
```

- A. 1
- B. 4
- C. 1290
- D. Báo lỗi vì `LENGTH` chỉ dùng cho chuỗi

**Đáp án: B.** Sau khi chuyển sang chuỗi, `'1290'` có 4 ký tự.

**Kết quả:**

| so_ky_tu |
|---|
| 4 |

### Câu 5

Biểu thức nào cho **cùng một kết quả** trên MySQL, PostgreSQL và môi trường học?

- A. `7 / 2`
- B. `CONCAT('a', NULL)`
- C. `EXTRACT(YEAR FROM DATE '2024-03-05')`
- D. `'a' || 'b'`

**Đáp án: C.** `EXTRACT` là cú pháp chuẩn. Với A, PostgreSQL cho 3; với B, MySQL cho `NULL`; với D, `||` trên MySQL mặc định là phép OR.
