# Hàm số: phép chia, ROUND, ABS

*3 phút đọc*

"Lương một ngày công của mỗi người là bao nhiêu?" "Giá sau khi giảm 15%, làm tròn đến chục nghìn, là bao nhiêu?" Tính toán với số là việc hằng ngày của người làm dữ liệu. Nhưng có một điều có thể khiến bạn bất ngờ: chỉ riêng phép chia `7 / 2` thôi đã cho ra `3.5` trên hệ quản trị này và `3` trên hệ quản trị khác. Biết trước điều đó sẽ giúp bạn tránh được những báo cáo lệch số khó hiểu.

## Phép chia

Hãy bắt đầu bằng ba phép tính đơn giản:

```sql
SELECT 7 / 2 AS chia, 7 % 2 AS phan_du, 10 / 4 AS chia_2;
```

**Kết quả:**

| chia | phan_du | chia_2 |
|---|---|---|
| 3.5 | 1 | 2.5 |

Trong môi trường học (và cả MySQL), chia hai số nguyên cho ra số thập phân: `7 / 2 = 3.5`. Nhưng trên **PostgreSQL, SQL Server và SQLite**, chia hai số nguyên cho ra **số nguyên**, phần lẻ bị bỏ đi: `7 / 2 = 3`.

Để kết quả giống nhau trên mọi hệ, hãy nói rõ ý định của mình:

- **Muốn kết quả thập phân**, đưa một vế về số thập phân, ví dụ nhân với `1.0`: `7 * 1.0 / 2`. Bạn cũng có thể dùng `CAST`, sẽ học ở bài B28.
- **Muốn lấy phần nguyên**, dùng `FLOOR` một cách tường minh: `FLOOR(7 * 1.0 / 2)`.

Toán tử `%` cho **phần dư** của phép chia: `7 % 2 = 1`. Một số hệ còn có cách viết `MOD(7, 2)`.

## Làm tròn

| Hàm | Ý nghĩa | Ví dụ | Kết quả |
|---|---|---|---|
| `ROUND(x)` | làm tròn đến số nguyên | `ROUND(2.5)` | 3 |
| `ROUND(x, n)` | làm tròn đến `n` chữ số thập phân | `ROUND(3.14159, 2)` | 3.14 |
| `ROUND(x, -n)` | làm tròn đến hàng chục, hàng trăm… | `ROUND(1234, -1)` | 1230 |
| `FLOOR(x)` | làm tròn **xuống** | `FLOOR(4.9)` | 4 |
| `CEIL(x)` | làm tròn **lên** | `CEIL(4.1)` | 5 |

```sql
SELECT ROUND(2.5) AS a, ROUND(-2.5) AS b, ROUND(3.14159, 2) AS c,
       ROUND(1234, -1) AS d, FLOOR(4.9) AS e, CEIL(4.1) AS f;
```

**Kết quả:**

| a | b | c | d | e | f |
|---|---|---|---|---|---|
| 3 | -3 | 3.14 | 1230 | 4 | 5 |

`ROUND` làm tròn số kết thúc bằng `.5` **ra xa số 0**: `2.5` thành `3`, còn `-2.5` thành `-3`.

## Trị tuyệt đối: ABS

`ABS(x)` bỏ dấu âm của một số: `ABS(-5) = 5`. Hàm này hữu ích khi bạn cần độ chênh lệch giữa hai giá trị mà không quan tâm bên nào lớn hơn, chẳng hạn `ABS(giá_mới - giá_cũ)`.

## Ví dụ: lương một ngày công

Một tháng tính 22 ngày công. Lương một ngày (nghìn đồng) của nhân viên phòng Kinh doanh, làm tròn đến hàng đơn vị:

```sql
SELECT full_name, salary, ROUND(salary * 1.0 / 22) AS luong_ngay
FROM employees
WHERE department_id = 2
ORDER BY salary DESC;
```

**Kết quả:**

| full_name | salary | luong_ngay |
|---|---|---|
| Trần Thu Hà | 35000 | 1591.0 |
| Hoàng Anh Tuấn | 22000 | 1000.0 |
| Đặng Thị Mai | 15000 | 682.0 |
| Bùi Văn Long | 15000 | 682.0 |
| Ngô Thị Hương | 13000 | 591.0 |

Nhờ `* 1.0`, phép chia cho ra số thập phân trên mọi hệ, trước khi được làm tròn.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ tính giá khuyến mãi giảm 15%, làm tròn đến hàng chục, cho danh mục Áo:

```sql
SELECT product_name, price, ROUND(price * 0.85, -1) AS gia_khuyen_mai
FROM products
WHERE category_id = 4
ORDER BY price DESC NULLS LAST;
```

**Bước 1 – FROM products, WHERE category_id = 4.** Hệ thống lấy 4 sản phẩm thuộc danh mục Áo.

**Bước 2 – SELECT.** Với từng dòng, hệ thống nhân giá với 0.85, rồi làm tròn đến hàng chục (tham số `-1`). Bảng dưới hiện cả giá trị **trước** khi làm tròn để bạn so sánh:

**Kết quả:**

| product_name | price | chua_lam_tron | gia_khuyen_mai |
|---|---|---|---|
| Áo thun nam basic | 150 | 127.50 | 130 |
| Áo sơ mi nữ | 320 | 272.00 | 270 |
| Áo khoác gió | 450 | 382.50 | 380 |
| Áo len cổ lọ | NULL | NULL | NULL |

**Bước 3 – ORDER BY price DESC NULLS LAST.** Sản phẩm được sắp theo giá giảm dần; "Áo len cổ lọ" chưa có giá nằm cuối, và giá khuyến mãi của nó cũng là `NULL`.

## Những bẫy cần tránh

**Chia số nguyên trên hệ khác.** Tính tỉ lệ phần trăm bằng `so_luong_ban / tong_so * 100`: với 1 trên 3, môi trường học cho khoảng 33.33, nhưng PostgreSQL cho **0**, vì `1 / 3` bằng 0 ngay từ trước khi nhân với 100. Hãy viết `100.0 * a / b` để đúng ở mọi nơi.

**Làm tròn quá sớm.** `ROUND(a) * ROUND(b)` có thể khác `ROUND(a * b)`. Hãy làm tròn ở bước cuối cùng, khi trình bày kết quả.

**Chia cho 0.** Trong môi trường học, chia cho 0 không báo lỗi mà cho ra một giá trị vô cực; trên PostgreSQL, câu lệnh sẽ báo lỗi. Bài I33 sẽ dạy cách phòng tránh.

> **Trên các hệ khác.** Kết quả của cùng một biểu thức có thể khác nhau:
>
> | Biểu thức | Môi trường học | MySQL | PostgreSQL | SQL Server |
> |---|---|---|---|---|
> | `7 / 2` | 3.5 | 3.5000 | 3 | 3 |
> | `7 * 1.0 / 2` | 3.5 | 3.5000 | 3.5 | 3.5 |
> | `7 % 2` | 1 | 1 | 1 | 1 |
>
> Môi trường học còn có toán tử `//` (chia lấy phần nguyên), nhưng các hệ khác không có; hãy dùng `FLOOR`.

## Kết luận

Làm việc với số trong SQL cần để ý một vài chi tiết nhỏ nhưng quan trọng:

- phép chia hai số nguyên có thể cho kết quả khác nhau giữa các hệ; nhân với `1.0` để chắc chắn ra số thập phân;
- `%` cho phần dư, `ABS` cho trị tuyệt đối;
- `ROUND(x, n)` làm tròn đến `n` chữ số thập phân, với `n` âm thì làm tròn đến hàng chục, hàng trăm;
- `FLOOR` làm tròn xuống, `CEIL` làm tròn lên;
- làm tròn ở bước cuối cùng, và cẩn thận với phép chia cho 0.

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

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

### Câu 4

Bạn cần tính tỉ lệ phần trăm `a / b * 100` cho đúng **trên cả PostgreSQL và môi trường học**, với `a`, `b` là số nguyên. Viết thế nào?

- A. `a / b * 100`
- B. `100 * a / b`
- C. `100.0 * a / b`
- D. `ROUND(a / b) * 100`

**Đáp án: C.** `100.0` là số thập phân, nên ngay phép nhân đầu tiên đã cho ra số thập phân, và phép chia sau đó không bị cắt phần lẻ. Với B, PostgreSQL vẫn thực hiện phép chia số nguyên, ví dụ `100 * 1 / 3` cho ra 33.

### Câu 5

`ROUND(1234, -2)` cho kết quả bao nhiêu?

- A. 12.34
- B. 1234
- C. 1200
- D. 1300

**Đáp án: C.** Tham số âm làm tròn về bên trái dấu thập phân: `-2` là làm tròn đến hàng trăm.

## Thực hành

### Bài 1. Lương một ngày công

Tính lương một ngày công (lương tháng chia 22), làm tròn đến **một chữ số thập phân**, cho mọi nhân viên. Hiển thị `full_name`, `salary`, `luong_ngay`, sắp `luong_ngay` giảm dần rồi theo `full_name`. Phép chia phải cho kết quả thập phân trên mọi hệ.

Gợi ý: đưa phép chia về số thập phân bằng cách nhân với `1.0`, rồi dùng `ROUND(..., 1)`.

**Lời giải**

```sql
SELECT full_name, salary, ROUND(salary * 1.0 / 22, 1) AS luong_ngay
FROM employees
ORDER BY luong_ngay DESC, full_name;
```

**Kết quả:**

| full_name | salary | luong_ngay |
|---|---|---|
| Nguyễn Minh Quân | 60000 | 2727.3 |
| Lê Hoàng Nam | 38000 | 1727.3 |
| Trần Thu Hà | 35000 | 1590.9 |
| Phạm Ngọc Lan | 32000 | 1454.5 |
| Lý Thanh Tâm | 28000 | 1272.7 |

*… và 12 dòng nữa*

Viết `ROUND(salary / 22, 1)` vẫn cho kết quả đúng trong môi trường học, nhưng trên PostgreSQL, `salary / 22` bị cắt phần lẻ trước khi được làm tròn, và mọi con số đều thành số nguyên.

### Bài 2. Giá khuyến mãi làm tròn

Chương trình khuyến mãi giảm 15% cho danh mục Nhà bếp (8). Giá khuyến mãi được làm tròn đến **hàng chục** (nghìn đồng). Hiển thị `product_name`, `price`, `gia_khuyen_mai` và `tiet_kiem` (giá gốc trừ giá khuyến mãi), sắp `tiet_kiem` giảm dần.

Gợi ý: giá sau giảm 15% là giá × 0.85; làm tròn đến hàng chục là `ROUND(x, -1)`.

**Lời giải**

```sql
SELECT product_name,
       price,
       ROUND(price * 0.85, -1) AS gia_khuyen_mai,
       price - ROUND(price * 0.85, -1) AS tiet_kiem
FROM products
WHERE category_id = 8
ORDER BY tiet_kiem DESC;
```

**Kết quả:**

| product_name | price | gia_khuyen_mai | tiet_kiem |
|---|---|---|---|
| Nồi chiên không dầu | 1890 | 1610 | 280 |
| Máy xay sinh tố | 990 | 840 | 150 |
| Bộ dao nhà bếp | 650 | 550 | 100 |
| Chảo chống dính 26cm | 320 | 270 | 50 |
| Bình giữ nhiệt 500ml | 220 | 190 | 30 |

Nồi chiên không dầu giúp khách tiết kiệm nhiều nhất: 280 nghìn đồng. Nếu bạn viết `ROUND(price * 0.85, 1)`, kết quả được làm tròn đến một chữ số **sau** dấu phẩy, chứ không phải đến hàng chục.
