# Dòng tổng cộng với ROLLUP

*4 phút đọc*

Kế toán trưởng cần một bảng doanh thu theo từng quý, nhưng không chỉ vậy: sau bốn quý của mỗi năm phải có một dòng **tổng của năm**, và cuối bảng phải có một dòng **tổng cộng**. Đó là dạng báo cáo quen thuộc của mọi bảng tính. Với những gì đã học, bạn có thể làm được: viết ba câu `GROUP BY`, một theo năm và quý, một theo năm, một cho cả bảng, rồi ghép chúng bằng `UNION ALL`. Nhưng cùng một điều kiện lọc phải viết ba lần, và bảng dữ liệu bị đọc ba lần.

SQL có một cách viết gọn hơn nhiều: `GROUP BY ROLLUP`. Bài này cho bạn thấy nó làm gì, đọc kết quả của nó ra sao, và vì sao thứ tự các cột trong `ROLLUP` lại quan trọng.

## Cách làm thủ công

Hãy bắt đầu bằng cách làm mà bạn đã biết, để thấy rõ ta muốn có kết quả gì:

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(QUARTER FROM order_date) AS quy,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date)
UNION ALL
SELECT EXTRACT(YEAR FROM order_date), NULL, SUM(total_amount)
FROM orders
WHERE status = 'delivered'
GROUP BY EXTRACT(YEAR FROM order_date)
UNION ALL
SELECT NULL, NULL, SUM(total_amount)
FROM orders
WHERE status = 'delivered'
ORDER BY nam NULLS LAST, quy NULLS LAST;
```

**Kết quả:**

| nam | quy | doanh_thu |
|---|---|---|
| 2024 | 1 | 17270 |
| 2024 | 2 | 11490 |
| 2024 | 3 | 4040 |
| 2024 | 4 | 9150 |
| 2024 | NULL | 41950 |
| 2025 | 1 | 2830 |
| 2025 | 2 | 4660 |
| 2025 | 3 | 7050 |
| 2025 | 4 | 13930 |
| 2025 | NULL | 28470 |
| NULL | NULL | 70420 |

Mười một dòng: tám dòng chi tiết cho tám quý, hai dòng tổng của năm, có `quy` là `NULL`, và một dòng tổng cộng, có cả `nam` lẫn `quy` là `NULL`. `NULLS LAST` của bài B17 đặt các dòng tổng sau các dòng chi tiết. Kết quả đúng, nhưng câu truy vấn dài, lặp lại, và dễ sai: chỉ cần sửa điều kiện lọc ở một trong ba chỗ là các dòng tổng không còn khớp với các dòng chi tiết.

## GROUP BY ROLLUP

`ROLLUP` tạo ra đúng ba cấp gộp nhóm đó, trong một câu lệnh:

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(QUARTER FROM order_date) AS quy,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY ROLLUP (EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date))
ORDER BY nam NULLS LAST, quy NULLS LAST;
```

**Kết quả:**

| nam | quy | doanh_thu |
|---|---|---|
| 2024 | 1 | 17270 |
| 2024 | 2 | 11490 |
| 2024 | 3 | 4040 |
| 2024 | 4 | 9150 |
| 2024 | NULL | 41950 |
| 2025 | 1 | 2830 |
| 2025 | 2 | 4660 |
| 2025 | 3 | 7050 |
| 2025 | 4 | 13930 |
| 2025 | NULL | 28470 |
| NULL | NULL | 70420 |

Cùng mười một dòng, cùng những con số. Năm 2024 có doanh thu 41950, năm 2025 có 28470, và tổng cộng là 70420. Ở mỗi dòng tổng, cột nào đã được "cuộn lại" mang giá trị `NULL`: `NULL` trong cột `quy` nghĩa là "mọi quý", `NULL` trong cả hai cột nghĩa là "mọi năm, mọi quý".

## Câu lệnh được xử lý như thế nào?

`ROLLUP (a, b)` gộp nhóm theo nhiều **cấp**, mỗi cấp bỏ bớt một cột từ bên phải, rồi ghép kết quả của mọi cấp lại với nhau.

**Bước 1 – Cấp chi tiết: theo năm và quý.** Đây chính là một câu `GROUP BY` bình thường:

**Kết quả:**

| nam | quy | doanh_thu |
|---|---|---|
| 2024 | 1 | 17270 |
| 2024 | 2 | 11490 |
| 2024 | 3 | 4040 |
| 2024 | 4 | 9150 |
| 2025 | 1 | 2830 |
| 2025 | 2 | 4660 |
| 2025 | 3 | 7050 |
| 2025 | 4 | 13930 |

**Bước 2 – Bỏ cột cuối: chỉ theo năm.** Các dòng của mỗi năm được gộp lại; cột `quy` không còn ý nghĩa, nên nhận `NULL`:

**Kết quả:**

| nam | quy | doanh_thu |
|---|---|---|
| 2024 | NULL | 41950 |
| 2025 | NULL | 28470 |

**Bước 3 – Bỏ tiếp: toàn bộ bảng.** Một nhóm duy nhất, gồm mọi dòng:

**Kết quả:**

| doanh_thu |
|---|
| 70420 |

**Bước 4 – Ghép các cấp.** Kết quả của `ROLLUP` là 8 + 2 + 1 = 11 dòng của cả ba bước, sắp theo `ORDER BY` của câu lệnh. Dữ liệu chỉ được đọc và lọc **một lần**; các cấp tổng được tính từ cùng các dòng đó, nên chúng luôn khớp với nhau.

## Thứ tự các cột trong ROLLUP

`ROLLUP` coi các cột như một **thứ bậc** từ trái sang phải: năm chứa quý, nhóm cha chứa nhóm con, thành phố chứa quận. Với n cột, nó tạo ra n + 1 cấp: đủ n cột, rồi bỏ dần từ phải sang, cho tới khi không còn cột nào. `ROLLUP (nam, quy)` cho tổng theo năm, nhưng **không** cho tổng theo quý của cả hai năm; muốn có tổng đó, bạn phải viết `ROLLUP (quy, nam)`, và khi đó lại mất tổng theo năm. Vì vậy, hãy đặt cột "lớn" trước, cột "nhỏ" sau, theo đúng thứ bậc của báo cáo.

Trong một báo cáo thật, các ô `NULL` nên được thay bằng một nhãn dễ hiểu. Ở đây, hai cột không bao giờ có `NULL` thật, vì mọi đơn đều có ngày đặt, nên `COALESCE` của bài I33 là đủ:

```sql
SELECT COALESCE(CAST(EXTRACT(YEAR FROM order_date) AS VARCHAR), 'Tổng cộng') AS nam,
       COALESCE(CAST(EXTRACT(QUARTER FROM order_date) AS VARCHAR), 'Cả năm') AS quy,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
GROUP BY ROLLUP (EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date))
ORDER BY EXTRACT(YEAR FROM order_date) NULLS LAST,
         EXTRACT(QUARTER FROM order_date) NULLS LAST;
```

**Kết quả:**

| nam | quy | doanh_thu |
|---|---|---|
| 2024 | 1 | 17270 |
| 2024 | 2 | 11490 |
| 2024 | 3 | 4040 |
| 2024 | 4 | 9150 |
| 2024 | Cả năm | 41950 |
| 2025 | 1 | 2830 |
| 2025 | 2 | 4660 |
| 2025 | 3 | 7050 |
| 2025 | 4 | 13930 |
| 2025 | Cả năm | 28470 |
| Tổng cộng | Cả năm | 70420 |

Dòng tổng cộng giờ ghi "Tổng cộng · Cả năm". Nhưng nếu một cột gộp nhóm **có** giá trị `NULL` thật trong dữ liệu, `COALESCE` sẽ không phân biệt được `NULL` của dữ liệu với `NULL` của dòng tổng. Bài A42 giới thiệu hàm `GROUPING()` để giải quyết đúng vấn đề đó.

> **Trên các hệ khác.** PostgreSQL, SQL Server và Oracle viết `GROUP BY ROLLUP (a, b)` như môi trường học. MySQL viết `GROUP BY a, b WITH ROLLUP`, và SQL Server cũng chấp nhận cách viết này. SQLite không có `ROLLUP`; ở đó, bạn vẫn phải dùng `UNION ALL` như phần đầu bài. MySQL cũng không có `NULLS LAST`; bài A42 sẽ cho bạn một cách sắp xếp dòng tổng chạy được ở mọi hệ có `ROLLUP`.

## Kết luận

`ROLLUP` thêm các dòng tổng theo thứ bậc vào một báo cáo gộp nhóm:

- `GROUP BY ROLLUP (a, b)` gộp theo `(a, b)`, rồi theo `(a)`, rồi cho cả bảng, và ghép các kết quả lại;
- ở mỗi dòng tổng, cột đã được cuộn lại mang giá trị `NULL`;
- với n cột, `ROLLUP` tạo ra n + 1 cấp, bỏ dần các cột từ phải sang trái; hãy đặt cột cấp cao trước;
- dữ liệu chỉ được đọc và lọc một lần, nên các dòng tổng luôn khớp với các dòng chi tiết;
- `NULLS LAST` đặt các dòng tổng sau các dòng chi tiết; `COALESCE` gắn nhãn được cho dòng tổng khi cột không có `NULL` thật.

## Quiz

### Câu 1

`GROUP BY ROLLUP (nam, quy)` tạo ra những cấp gộp nhóm nào?

- A. `(nam, quy)` và `(quy)`
- B. `(nam, quy)`, `(nam)` và toàn bộ bảng
- C. `(nam, quy)`, `(nam)`, `(quy)` và toàn bộ bảng
- D. Chỉ `(nam, quy)`

**Đáp án: B.** `ROLLUP` bỏ dần các cột từ phải sang trái; tổng theo `(quy)` không nằm trong thứ bậc đó.

### Câu 2

Trong kết quả của `ROLLUP (nam, quy)`, một dòng có `nam` là 2025 và `quy` là `NULL`. Dòng đó là gì?

- A. Doanh thu của những đơn không có quý
- B. Tổng doanh thu của năm 2025, gộp mọi quý
- C. Tổng cộng của cả bảng
- D. Một lỗi của câu truy vấn

**Đáp án: B.** `NULL` ở cột `quy` nghĩa là cột đó đã được cuộn lại.

### Câu 3

Báo cáo có 3 năm, mỗi năm 4 quý. `ROLLUP (nam, quy)` trả về bao nhiêu dòng?

- A. 12
- B. 15
- C. 16
- D. 20

**Đáp án: C.** 12 dòng chi tiết, 3 dòng tổng của năm, và 1 dòng tổng cộng.

### Câu 4

Vì sao `ROLLUP` tốt hơn cách ghép ba câu `GROUP BY` bằng `UNION ALL`?

- A. Vì nó cho kết quả khác
- B. Vì điều kiện lọc chỉ viết một lần, dữ liệu chỉ đọc một lần, và các dòng tổng luôn khớp với các dòng chi tiết
- C. Vì `UNION ALL` không dùng được với `GROUP BY`
- D. Vì `ROLLUP` không cần `GROUP BY`

**Đáp án: B.** Kết quả của hai cách là như nhau; khác biệt nằm ở độ gọn, độ an toàn và công sức của hệ quản trị.

### Câu 5

Bạn cần tổng doanh thu theo **nhóm sản phẩm cha**, chi tiết theo nhóm con, và một dòng tổng cộng. Cách viết nào đúng?

- A. `GROUP BY ROLLUP (nhom_con, nhom_cha)`
- B. `GROUP BY ROLLUP (nhom_cha, nhom_con)`
- C. `GROUP BY nhom_cha, ROLLUP`
- D. `GROUP BY ROLLUP (nhom_cha)`

**Đáp án: B.** Cột cấp cao, nhóm cha, đứng trước. A cho tổng theo nhóm con, vốn đã là chi tiết, mà không có tổng theo nhóm cha; D không có chi tiết theo nhóm con.

## Thực hành

### Bài 1. Doanh thu theo nhóm cha và nhóm con

Mỗi nhóm sản phẩm thuộc về một nhóm cha qua cột `parent_id`: Áo và Quần thuộc Thời trang, Điện thoại và Phụ kiện điện tử thuộc Điện tử, Nhà bếp thuộc Gia dụng. Viết báo cáo doanh thu của các đơn đã giao theo nhóm cha và nhóm con, với dòng tổng cho từng nhóm cha và dòng tổng cộng.

Gợi ý: nối `categories` hai lần, một lần cho nhóm của sản phẩm, một lần cho nhóm cha của nó, như phép tự nối ở bài I07.

**Lời giải**

```sql
SELECT cha.category_name AS nhom_cha,
       con.category_name AS nhom,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status = 'delivered'
GROUP BY ROLLUP (cha.category_name, con.category_name)
ORDER BY cha.category_name NULLS LAST, con.category_name NULLS LAST;
```

**Kết quả:**

| nhom_cha | nhom | doanh_thu |
|---|---|---|
| Gia dụng | Nhà bếp | 13990 |
| Gia dụng | NULL | 13990 |
| Thời trang | Quần | 2220 |
| Thời trang | Áo | 3380 |
| Thời trang | NULL | 5600 |
| Điện tử | Phụ kiện điện tử | 8890 |
| Điện tử | Điện thoại | 41940 |
| Điện tử | NULL | 50830 |
| NULL | NULL | 70420 |

Điện tử chiếm 50830 trên tổng 70420, phần lớn nhờ Điện thoại với 41940. Thời trang có hai nhóm con nhưng chỉ đạt 5600, kém cả nhóm Nhà bếp. Nhìn vào các dòng tổng, bạn biết ngay câu trả lời cho câu hỏi đầu tiên của mọi cuộc họp: mảng kinh doanh nào đang mang tiền về.

### Bài 2. Số đơn theo năm và trạng thái

Đếm số đơn hàng theo năm đặt hàng và trạng thái, với tổng của từng năm và tổng cộng. Năm nào còn đơn chưa hoàn tất, tức đang chờ hay đang giao?

Gợi ý: `ROLLUP` của hai biểu thức: năm, rồi trạng thái.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       status,
       COUNT(*) AS so_don
FROM orders
GROUP BY ROLLUP (EXTRACT(YEAR FROM order_date), status)
ORDER BY nam NULLS LAST, status NULLS LAST;
```

**Kết quả:**

| nam | status | so_don |
|---|---|---|
| 2024 | cancelled | 2 |
| 2024 | delivered | 16 |
| 2024 | NULL | 18 |
| 2025 | cancelled | 2 |
| 2025 | delivered | 13 |
| 2025 | pending | 3 |
| 2025 | shipping | 2 |
| 2025 | NULL | 20 |
| NULL | NULL | 38 |

Năm 2024 có 18 đơn, tất cả đã kết thúc: 16 đơn đã giao, 2 đơn bị hủy. Năm 2025 có 20 đơn, trong đó 3 đơn đang chờ và 2 đơn đang giao. Cả hai năm cộng lại đúng 38 đơn. Để ý rằng năm 2024 chỉ có hai dòng chi tiết: `ROLLUP` chỉ tạo dòng cho những tổ hợp có thật trong dữ liệu.

### Bài 3. Đổi thứ tự cột

Đếm số đơn theo `ROLLUP (payment_method, status)`, rồi theo `ROLLUP (status, payment_method)`. Mỗi cách cho bao nhiêu dòng, và mỗi cách trả lời được câu hỏi nào mà cách kia không trả lời được?

Gợi ý: đếm số dòng của mỗi kết quả bằng cách đặt câu truy vấn vào một bảng dẫn xuất.

**Lời giải**

```sql
SELECT payment_method, status, COUNT(*) AS so_don
FROM orders
GROUP BY ROLLUP (payment_method, status)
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
| card | shipping | 1 |
| card | NULL | 17 |
| cod | cancelled | 2 |
| cod | delivered | 9 |
| cod | pending | 1 |
| cod | shipping | 1 |
| cod | NULL | 13 |
| NULL | NULL | 38 |

```sql
SELECT COUNT(*) AS so_dong
FROM (
    SELECT status, payment_method, COUNT(*) AS so_don
    FROM orders
    GROUP BY ROLLUP (status, payment_method)
) x;
```

**Kết quả:**

| so_dong |
|---|
| 15 |

Cả hai cách đều có 10 dòng chi tiết, một cho mỗi tổ hợp có thật, và một dòng tổng cộng. Khác biệt nằm ở các dòng tổng giữa: cách thứ nhất có 3 dòng tổng theo phương thức thanh toán, nên trả lời được "khách trả bằng thẻ bao nhiêu đơn" (17 đơn); cách thứ hai có 4 dòng tổng theo trạng thái, nên trả lời được "bao nhiêu đơn đã giao" (29 đơn). Muốn có cả hai loại dòng tổng trong cùng một báo cáo, bạn cần `CUBE` hoặc `GROUPING SETS` của bài A42.
