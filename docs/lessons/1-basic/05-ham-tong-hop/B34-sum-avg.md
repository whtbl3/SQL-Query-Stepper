# SUM, AVG

*2 phút đọc*

"Doanh thu năm nay là bao nhiêu?" "Trung bình mỗi đơn hàng khách chi bao nhiêu tiền?" "Quỹ lương mỗi tháng của công ty là bao nhiêu?" Đây là những con số đầu tiên mà bất kỳ ai làm việc với dữ liệu kinh doanh cũng phải trả lời được, và hai hàm `SUM` và `AVG` giúp bạn làm điều đó chỉ trong một dòng lệnh.

Nhưng trước khi tính tổng hay trung bình, luôn có một câu hỏi quan trọng hơn cả công thức: **những dòng nào được tính?**

## SUM: tính tổng

`SUM(cột)` cộng các giá trị của một cột số:

```sql
SELECT SUM(total_amount) AS doanh_thu_da_giao
FROM orders
WHERE status = 'delivered';
```

**Kết quả:**

| doanh_thu_da_giao |
|---|
| 70420 |

Doanh thu từ các đơn đã giao là 70.420 nghìn đồng, tức là hơn 70 triệu đồng. `SUM` chỉ dùng được với cột số.

## AVG: tính trung bình

`AVG(cột)` tính giá trị trung bình:

```sql
SELECT AVG(salary) AS luong_tb, ROUND(AVG(salary), 0) AS luong_tb_lam_tron
FROM employees;
```

**Kết quả:**

| luong_tb | luong_tb_lam_tron |
|---|---|
| 23176.470588235294 | 23176.0 |

Trung bình của các số nguyên thường không phải là số nguyên, nên kết quả có rất nhiều chữ số thập phân. Hãy dùng `ROUND` (bài B26) để làm tròn khi trình bày.

## Tổng hợp trên một biểu thức

Hàm tổng hợp nhận cả biểu thức. Tổng tiền của đơn số 5, tính từ các dòng hàng:

```sql
SELECT SUM(quantity * unit_price) AS tong_tien, SUM(quantity) AS tong_so_luong
FROM order_items
WHERE order_id = 5;
```

**Kết quả:**

| tong_tien | tong_so_luong |
|---|---|
| 8050 | 9 |

Với từng dòng hàng, hệ thống tính `quantity * unit_price`, rồi cộng tất cả các kết quả lại. Con số 8050 khớp với `total_amount` của đơn 5 trong bảng `orders`.

## Câu lệnh được xử lý như thế nào?

Hãy xem câu lệnh tính số đơn, doanh thu và giá trị trung bình mỗi đơn của các đơn đã giao trong năm 2025:

```sql
SELECT COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu,
       ROUND(AVG(total_amount), 1) AS tb_moi_don
FROM orders
WHERE status = 'delivered' AND order_date >= DATE '2025-01-01';
```

**Bước 1 – FROM orders, WHERE.** Còn lại 13 đơn đã giao trong năm 2025:

**Kết quả:**

| order_id | order_date | status | total_amount |
|---|---|---|---|
| 19 | 2025-01-08 | delivered | 720 |
| 20 | 2025-01-22 | delivered | 1470 |
| 21 | 2025-02-10 | delivered | 640 |
| 23 | 2025-04-18 | delivered | 1890 |
| 24 | 2025-05-06 | delivered | 810 |
| 25 | 2025-05-30 | delivered | 770 |
| 26 | 2025-06-15 | delivered | 1190 |
| 27 | 2025-07-07 | delivered | 5990 |
| 28 | 2025-08-19 | delivered | 470 |
| 29 | 2025-09-02 | delivered | 590 |
| 31 | 2025-10-10 | delivered | 9110 |
| 32 | 2025-11-11 | delivered | 1940 |
| 33 | 2025-11-11 | delivered | 2880 |

**Bước 2 – Tổng hợp.** 13 dòng được gom lại thành một: hệ thống đếm số đơn, cộng `total_amount`, rồi chia tổng cho số đơn để có trung bình, và cuối cùng làm tròn.

**Kết quả:**

| so_don | doanh_thu | tb_moi_don |
|---|---|---|
| 13 | 28470 | 2190.0 |

## Những bẫy cần tránh

**Tính nhầm phạm vi.** `SELECT SUM(total_amount) FROM orders` cộng cả đơn bị hủy lẫn đơn chưa giao. Con số đó không phải doanh thu. Trước khi tính, luôn hỏi: "những đơn nào được tính?"

**Tổng số lượng bán ra bao gồm cả đơn hủy.** `SUM(quantity)` trên bảng `order_items` cộng mọi dòng hàng, kể cả của những đơn đã bị hủy, vì trạng thái đơn hàng nằm ở một bảng khác là `orders`. Cách loại đơn hủy ra khỏi phép tính này cần nối hai bảng lại với nhau (JOIN), bạn sẽ học ở khóa Intermediate.

> **Trên các hệ khác.** Môi trường học, PostgreSQL và MySQL cho kết quả `AVG` là số thập phân. Riêng **SQL Server**, `AVG` của một cột số nguyên lại trả về **số nguyên** (phần lẻ bị bỏ đi). Viết `AVG(salary * 1.0)` để kết quả đúng ở mọi nơi. Ngoài ra, số chữ số thập phân được hiển thị cũng khác nhau giữa các hệ, nên hãy luôn `ROUND` khi trình bày.

## Kết luận

`SUM` và `AVG` biến hàng chục, hàng nghìn dòng dữ liệu thành những con số có ý nghĩa:

- `SUM(cột)` tính tổng, `AVG(cột)` tính trung bình, cả hai dùng cho cột số;
- hàm tổng hợp nhận cả biểu thức, như `SUM(quantity * unit_price)`;
- làm tròn kết quả trung bình bằng `ROUND` khi trình bày;
- luôn xác định rõ phạm vi dữ liệu bằng `WHERE` trước khi tổng hợp.

## Quiz

### Câu 1

Bảng `products` có 20 sản phẩm, cột `stock` không có `NULL`. Phát biểu nào đúng về kết quả của câu lệnh sau?

```sql
SELECT SUM(stock) AS tong_ton_kho
FROM products;
```

- A. Trả về 20 dòng, mỗi dòng là tồn kho của một sản phẩm
- B. Trả về 1 dòng, là tổng số chiếc hàng đang tồn của mọi sản phẩm
- C. Trả về 1 dòng, là số sản phẩm còn hàng
- D. Báo lỗi vì thiếu `GROUP BY`

**Đáp án: B.** `SUM` cộng giá trị `stock` của 20 dòng thành một con số: 1752 chiếc.

**Kết quả:**

| tong_ton_kho |
|---|
| 1752 |

### Câu 2

Câu lệnh sau tạo một bảng tạm 4 dòng có cột `x`, rồi tính trung bình. Kết quả là gì?

```sql
SELECT AVG(x) AS tb
FROM (VALUES (10), (20), (30), (40)) AS t(x);
```

- A. 10.0
- B. 25.0
- C. 100
- D. 4

**Đáp án: B.** (10 + 20 + 30 + 40) / 4 = 25. C là tổng, D là số dòng.

**Kết quả:**

| tb |
|---|
| 25.0 |

### Câu 3

Bạn muốn tính **doanh thu thực tế**, tức là chỉ các đơn đã giao. Câu lệnh nào đúng?

- A. `SELECT SUM(total_amount) FROM orders;`
- B. `SELECT SUM(total_amount) FROM orders WHERE status = 'delivered';`
- C. `SELECT SUM(total_amount) FROM orders WHERE status <> 'pending';`
- D. `SELECT COUNT(total_amount) FROM orders WHERE status = 'delivered';`

**Đáp án: B.** A tính cả đơn hủy và đơn chưa giao; C vẫn tính đơn hủy và đơn đang giao; D đếm số đơn chứ không cộng tiền.

### Câu 4

Đơn số 1 gồm 2 chiếc giá 150 và 1 chiếc giá 180. Câu lệnh sau trả về gì?

```sql
SELECT SUM(quantity * unit_price) AS tong
FROM order_items
WHERE order_id = 1;
```

- A. 330
- B. 480
- C. 3
- D. 990

**Đáp án: B.** 2 × 150 + 1 × 180 = 480. Đáp án A quên nhân với số lượng.

**Kết quả:**

| tong |
|---|
| 480 |

### Câu 5

Vì sao `SUM(quantity)` trên bảng `order_items` chưa phải là "số sản phẩm đã bán thành công"?

- A. Vì `SUM` không dùng được với `quantity`
- B. Vì nó cộng cả các dòng hàng thuộc đơn đã bị hủy
- C. Vì `quantity` có thể âm
- D. Vì cần dùng `COUNT` thay cho `SUM`

**Đáp án: B.** Trạng thái đơn nằm ở bảng `orders`; muốn loại đơn hủy, bạn cần nối hai bảng với nhau.

## Thực hành

### Bài 1. Quỹ lương tháng

Tính tổng quỹ lương tháng (`quy_luong`) và lương trung bình làm tròn đến hàng đơn vị (`luong_tb`) của toàn công ty.

Gợi ý: hai hàm tổng hợp trên cột `salary`, và `ROUND(AVG(...), 0)`.

**Lời giải**

```sql
SELECT SUM(salary) AS quy_luong, ROUND(AVG(salary), 0) AS luong_tb
FROM employees;
```

**Kết quả:**

| quy_luong | luong_tb |
|---|---|
| 394000 | 23176.0 |

Quỹ lương là 394 triệu đồng một tháng, lương trung bình khoảng 23,2 triệu. Viết `ROUND(SUM(salary) / 17)` cũng ra đúng hôm nay, nhưng con số 17 viết cứng sẽ sai ngay khi công ty tuyển thêm người. Hãy để `AVG` làm việc đó.

### Bài 2. Doanh thu năm 2024

Với các đơn **đã giao** và **đặt trong năm 2024**, tính số đơn (`so_don`), doanh thu (`doanh_thu`) và giá trị trung bình mỗi đơn làm tròn một chữ số thập phân (`tb_moi_don`).

Gợi ý: lọc trạng thái và năm trước khi tổng hợp; năm 2024 viết bằng `BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu,
       ROUND(AVG(total_amount), 1) AS tb_moi_don
FROM orders
WHERE status = 'delivered'
  AND order_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31';
```

**Kết quả:**

| so_don | doanh_thu | tb_moi_don |
|---|---|---|
| 16 | 41950 | 2621.9 |

Năm 2024 có 16 đơn đã giao. Lọc năm bằng `EXTRACT(YEAR FROM order_date) = 2024` cũng cho cùng kết quả.

### Bài 3. Số tai nghe Bluetooth đã bán

Sản phẩm 8 (Tai nghe Bluetooth Q2) đã được bán bao nhiêu chiếc (`tong_so_luong`), qua bao nhiêu đơn (`so_don`), và thu về bao nhiêu tiền (`doanh_thu`)? Tính trên bảng `order_items`; các đơn chứa sản phẩm này đều đã được giao.

Gợi ý: lọc `product_id = 8`; số chiếc là tổng `quantity`, số đơn là số dòng, doanh thu là tổng `quantity * unit_price`.

**Lời giải**

```sql
SELECT SUM(quantity) AS tong_so_luong,
       COUNT(*) AS so_don,
       SUM(quantity * unit_price) AS doanh_thu
FROM order_items
WHERE product_id = 8;
```

**Kết quả:**

| tong_so_luong | so_don | doanh_thu |
|---|---|---|
| 6 | 5 | 3900 |

Sản phẩm bán được 6 chiếc qua 5 đơn, thu về 3900 nghìn đồng. Hai lỗi hay gặp: dùng `COUNT(quantity)` cho số chiếc (ra 5, vì `COUNT` đếm số dòng, trong khi có một đơn mua 2 chiếc), và dùng `SUM(unit_price)` cho doanh thu (ra 3250, vì chưa nhân với số lượng).
