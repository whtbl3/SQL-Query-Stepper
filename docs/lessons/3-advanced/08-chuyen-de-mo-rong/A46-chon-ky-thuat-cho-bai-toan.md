# Chọn kỹ thuật cho bài toán

*5 phút đọc*

Tới đây, với cùng một câu hỏi, bạn thường có nhiều cách trả lời: một truy vấn con, một chuỗi CTE, một window function, hay vài bảng trung gian. Người mới hay hỏi: cách nào là **đúng**? Câu trả lời thật là: thường thì mọi cách đều đúng, và câu hỏi đáng hỏi là cách nào **phù hợp nhất** với bài toán trước mặt, với người sẽ đọc câu truy vấn sau bạn, và với lượng dữ liệu mà nó phải xử lý.

Bài này giải cùng một bài toán theo bốn cách, so sánh chúng, rồi đưa ra một vài quy tắc chọn lựa. Không có cú pháp mới nào ở đây, trừ bảng tạm; đây là bài để nhìn lại mọi thứ đã học như một hộp đồ nghề.

## Một câu hỏi, bốn cách viết

Bộ phận chăm sóc khách hàng muốn biết: những khách nào có tổng chi tiêu, tính trên các đơn đã giao, **cao hơn mức trung bình** của những khách đã mua hàng?

**Cách 1: truy vấn con.** Mức trung bình là một giá trị duy nhất, nên một truy vấn con vô hướng trong `WHERE` là đủ, như ở bài I20; chỉ có điều giá trị đó lại cần một bảng dẫn xuất bên trong:

```sql
SELECT x.customer_id, x.tong_chi
FROM (SELECT customer_id, SUM(total_amount) AS tong_chi
      FROM orders
      WHERE status = 'delivered'
      GROUP BY customer_id) x
WHERE x.tong_chi > (SELECT AVG(y.tong_chi)
                    FROM (SELECT customer_id, SUM(total_amount) AS tong_chi
                          FROM orders
                          WHERE status = 'delivered'
                          GROUP BY customer_id) y)
ORDER BY x.tong_chi DESC;
```

**Kết quả:**

| customer_id | tong_chi |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |
| 4 | 9910 |
| 2 | 7870 |

Đúng, nhưng phép tính tổng chi tiêu bị viết hai lần, và người đọc phải đi từ trong ra ngoài mới hiểu.

**Cách 2: CTE.** Đặt tên cho bước tính tổng chi tiêu, rồi dùng nó hai lần:

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_chi
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
)
SELECT customer_id, tong_chi
FROM chi_tieu
WHERE tong_chi > (SELECT AVG(tong_chi) FROM chi_tieu)
ORDER BY tong_chi DESC;
```

**Kết quả:**

| customer_id | tong_chi |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |
| 4 | 9910 |
| 2 | 7870 |

Cùng kết quả, đọc từ trên xuống dưới như một đoạn văn: "trước hết tính chi tiêu của từng khách, rồi lấy những khách cao hơn trung bình".

**Cách 3: window function.** `AVG(…) OVER ()` đặt mức trung bình ngay bên cạnh mỗi dòng, như ở bài I38. Window function được tính sau `GROUP BY`, nên nó lấy được trung bình của chính các tổng vừa gộp; nhưng không thể dùng nó trong `WHERE` của cùng câu lệnh, nên vẫn cần một lớp bọc bên ngoài:

```sql
SELECT customer_id, tong_chi, ROUND(trung_binh, 1) AS trung_binh
FROM (
    SELECT customer_id,
           SUM(total_amount) AS tong_chi,
           AVG(SUM(total_amount)) OVER () AS trung_binh
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
) x
WHERE tong_chi > trung_binh
ORDER BY tong_chi DESC;
```

**Kết quả:**

| customer_id | tong_chi | trung_binh |
|---|---|---|
| 6 | 13540 | 6401.8 |
| 9 | 10580 | 6401.8 |
| 8 | 10290 | 6401.8 |
| 4 | 9910 | 6401.8 |
| 2 | 7870 | 6401.8 |

Cách này có thêm một lợi ích: mức trung bình, 6401.8, hiện ra trên từng dòng, nên báo cáo tự giải thích được vì sao mỗi khách có mặt.

**Cách 4: bảng tạm.** Một **bảng tạm** (*temporary table*) là một bảng chỉ tồn tại trong phiên làm việc hiện tại, và tự biến mất khi phiên kết thúc. Nó hợp khi một kết quả trung gian được dùng lại cho **nhiều câu lệnh**:

```sql
CREATE TEMPORARY TABLE chi_tieu_tam AS
SELECT customer_id, SUM(total_amount) AS tong_chi
FROM orders
WHERE status = 'delivered'
GROUP BY customer_id;
```

**Kết quả:**

| Count |
|---|
| 11 |

```sql
SELECT customer_id, tong_chi
FROM chi_tieu_tam
WHERE tong_chi > (SELECT AVG(tong_chi) FROM chi_tieu_tam)
ORDER BY tong_chi DESC;
```

**Kết quả:**

| customer_id | tong_chi |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |
| 4 | 9910 |
| 2 | 7870 |

Năm khách, cả bốn cách như nhau. Khác với CTE, bảng tạm còn đó sau câu lệnh, nên những câu lệnh tiếp theo trong cùng phiên, như một báo cáo thứ hai hay một lần kiểm tra, dùng lại được nó mà không phải tính lại.

## Câu lệnh được xử lý như thế nào?

Lợi thế lớn nhất của CTE là mỗi bước có một cái tên, và có thể được chạy, kiểm tra riêng. Hãy đi lại cách 2 theo từng bước, đúng như cách bạn nên làm khi tự viết một câu truy vấn nhiều bước.

**Bước 1 – Kiểm tra bước `chi_tieu`.** Chạy riêng phần CTE: 11 khách đã có đơn được giao.

**Kết quả:**

| customer_id | tong_chi |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |
| 4 | 9910 |
| 2 | 7870 |

*… và 6 dòng nữa*

**Bước 2 – Kiểm tra mức trung bình.** Trên 11 khách đó:

**Kết quả:**

| trung_binh | so_khach |
|---|---|
| 6401.8 | 11 |

**Bước 3 – Ghép lại.** Chỉ khi hai bước trên cho những con số hợp lý, câu truy vấn cuối cùng mới đáng tin: 5 khách có tổng chi tiêu trên 6401.8.

Thói quen "viết từng bước, kiểm tra từng bước" quan trọng hơn bất kỳ lựa chọn kỹ thuật nào. Phần lớn lỗi trong các câu truy vấn dài không nằm ở cú pháp, mà ở một bước trung gian cho ra con số sai mà không ai nhìn thấy.

## Khi các cách viết cho kết quả khác nhau

Không phải lúc nào các cách viết cũng tương đương. Hãy tìm sản phẩm bán được nhiều nhất trong mỗi nhóm, tính theo số lượng trên các đơn đã giao. Với `RANK` của bài I39, những sản phẩm **hòa nhau** ở vị trí đầu đều được giữ lại:

```sql
WITH ban AS (
    SELECT p.category_id, p.product_name, SUM(oi.quantity) AS so_luong
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'delivered'
    GROUP BY p.category_id, p.product_id, p.product_name
),
xep_hang AS (
    SELECT category_id, product_name, so_luong,
           RANK() OVER (PARTITION BY category_id ORDER BY so_luong DESC) AS hang
    FROM ban
)
SELECT category_id, product_name, so_luong
FROM xep_hang
WHERE hang = 1
ORDER BY category_id, product_name;
```

**Kết quả:**

| category_id | product_name | so_luong |
|---|---|---|
| 4 | Áo thun nam basic | 8 |
| 5 | Quần jean nam | 4 |
| 6 | Điện thoại Nova 5 | 4 |
| 7 | Cáp sạc USB-C | 6 |
| 7 | Tai nghe Bluetooth Q2 | 6 |
| 8 | Bình giữ nhiệt 500ml | 4 |
| 8 | Chảo chống dính 26cm | 4 |
| 8 | Nồi chiên không dầu | 4 |

Năm nhóm có hàng bán, nhưng 8 dòng: nhóm 7 có hai sản phẩm cùng bán 6 chiếc, nhóm 8 có ba sản phẩm cùng bán 4 chiếc. Một truy vấn con tương quan, "những sản phẩm có số lượng bằng số lượng lớn nhất của nhóm mình", cũng cho đúng 8 dòng đó. Nhưng `ROW_NUMBER` sẽ chỉ giữ **một** sản phẩm cho mỗi nhóm, và nếu không có khóa phụ trong `ORDER BY`, sản phẩm được chọn có thể khác nhau giữa các lần chạy. Không cách nào sai; chúng trả lời ba câu hỏi khác nhau, và bạn phải biết mình đang hỏi câu nào.

## Chọn kỹ thuật nào?

| Kỹ thuật | Hợp nhất khi | Cần lưu ý |
|---|---|---|
| Truy vấn con | cần một giá trị hay một danh sách, dùng một lần; kiểm tra "có hay không" với `EXISTS` | lồng nhiều tầng rất khó đọc |
| CTE | bài toán có nhiều bước logic; một kết quả trung gian dùng nhiều lần trong cùng câu lệnh; đệ quy | chỉ tồn tại trong một câu lệnh |
| Window function | cần giữ chi tiết từng dòng cùng với giá trị tổng hợp; xếp hạng; so với dòng trước, dòng sau | không dùng được trong `WHERE`; cần một lớp bọc để lọc |
| Bảng tạm | kết quả trung gian dùng cho nhiều câu lệnh; xử lý dữ liệu lớn qua nhiều bước, có kiểm tra giữa chừng | tồn tại tới hết phiên; nên xóa khi xong |
| View | một định nghĩa dùng chung, lâu dài, cho nhiều người và nhiều báo cáo | không lưu dữ liệu; xem chương Views |

Và ba quy tắc, theo đúng thứ tự ưu tiên:

1. **Đúng trước.** Viết từng bước, kiểm tra từng bước, đối chiếu tổng với một nguồn khác khi có thể.
2. **Dễ đọc sau.** Người đọc câu truy vấn của bạn nhiều nhất là chính bạn, sáu tháng sau. Một chuỗi CTE có tên rõ ràng thường tốt hơn một câu truy vấn lồng ba tầng.
3. **Nhanh khi cần.** Đừng đoán; hãy đo bằng `EXPLAIN ANALYZE` như ở chương Hiệu năng. Bộ tối ưu thường xử lý cách 1, 2 và 3 ở trên gần như nhau.

> **Trên các hệ khác.** `CREATE TEMPORARY TABLE` chạy được trên PostgreSQL, MySQL, SQLite và môi trường học; PostgreSQL chấp nhận cả cách viết ngắn `CREATE TEMP TABLE`. SQL Server không dùng từ khóa này, mà đặt tên bảng bắt đầu bằng dấu `#`, như `#chi_tieu_tam`. Ở mọi hệ, bảng tạm chỉ hiện ra với phiên đã tạo nó, nên hai người dùng cùng lúc có thể có hai bảng tạm trùng tên mà không ảnh hưởng nhau.

## Kết luận

Chọn kỹ thuật là chọn cách diễn đạt phù hợp nhất cho một bài toán:

- cùng một câu hỏi thường có nhiều cách viết đúng: truy vấn con, CTE, window function, bảng tạm;
- truy vấn con hợp với một giá trị hay một danh sách dùng một lần; CTE hợp với bài toán nhiều bước;
- window function giữ chi tiết từng dòng cùng với giá trị tổng hợp, nhưng cần một lớp bọc để lọc;
- bảng tạm (`CREATE TEMPORARY TABLE`) giữ kết quả trung gian cho nhiều câu lệnh trong cùng phiên;
- khi có giá trị hòa nhau, `RANK`, truy vấn con tương quan và `ROW_NUMBER` trả lời những câu hỏi khác nhau;
- thứ tự ưu tiên: đúng, rồi dễ đọc, rồi nhanh; và luôn kiểm tra từng bước.

## Quiz

### Câu 1

Vì sao cách viết bằng CTE thường dễ đọc hơn cách viết bằng truy vấn con lồng nhau?

- A. Vì CTE luôn chạy nhanh hơn
- B. Vì mỗi bước có một cái tên, được viết một lần, và đọc theo thứ tự từ trên xuống
- C. Vì truy vấn con không dùng được với `GROUP BY`
- D. Vì CTE không cần `SELECT`

**Đáp án: B.** Về tốc độ, bộ tối ưu thường xử lý hai cách gần như nhau.

### Câu 2

Một window function như `AVG(…) OVER ()` không dùng được trực tiếp ở đâu?

- A. Trong `SELECT`
- B. Trong `WHERE` của cùng câu lệnh
- C. Trong `ORDER BY`
- D. Trong một CTE

**Đáp án: B.** Window function được tính sau `WHERE`; muốn lọc theo nó, hãy đặt nó trong một truy vấn con hay CTE, rồi lọc ở lớp ngoài.

### Câu 3

Khi nào bảng tạm hợp hơn CTE?

- A. Khi kết quả trung gian chỉ dùng một lần trong một câu lệnh
- B. Khi kết quả trung gian được dùng lại cho nhiều câu lệnh khác nhau trong cùng phiên
- C. Khi cần đệ quy
- D. Khi muốn chia sẻ kết quả với người dùng khác

**Đáp án: B.** CTE chỉ sống trong một câu lệnh. D cần một bảng thật hay một view, vì bảng tạm chỉ thuộc về phiên đã tạo nó.

### Câu 4

Hai sản phẩm trong cùng nhóm hòa nhau ở vị trí bán chạy nhất. Lọc `hang = 1` với `RANK` và lọc `stt = 1` với `ROW_NUMBER` cho kết quả thế nào?

- A. Giống nhau
- B. `RANK` giữ cả hai sản phẩm; `ROW_NUMBER` chỉ giữ một
- C. `RANK` không giữ sản phẩm nào
- D. `ROW_NUMBER` giữ cả hai

**Đáp án: B.** Với `ROW_NUMBER`, hãy thêm khóa phụ vào `ORDER BY` để sản phẩm được giữ luôn cố định.

### Câu 5

Theo thứ tự ưu tiên của bài, điều gì quan trọng nhất khi viết một câu truy vấn nhiều bước?

- A. Viết ngắn nhất có thể
- B. Kết quả đúng, kiểm tra được từng bước
- C. Chạy nhanh nhất có thể
- D. Dùng nhiều kỹ thuật nâng cao nhất có thể

**Đáp án: B.** Một câu truy vấn nhanh nhưng sai còn tệ hơn không có câu truy vấn nào.

## Thực hành

### Bài 1. Gỡ một câu truy vấn lồng nhau

Câu truy vấn sau tìm những nhân viên có lương cao hơn lương trung bình của phòng ban mình, nhưng rất khó đọc:

```sql
SELECT e.full_name, e.salary, t.luong_tb
FROM employees e
JOIN (SELECT department_id, AVG(salary) AS luong_tb
      FROM employees
      WHERE department_id IS NOT NULL
      GROUP BY department_id) t
  ON t.department_id = e.department_id
WHERE e.salary > t.luong_tb;
```

Hãy viết lại bằng window function, không cần phép nối, và sắp theo tên.

Làm tròn lương trung bình (`luong_tb`) đến hàng đơn vị.

Gợi ý: `AVG(salary) OVER (PARTITION BY department_id)`, trong một CTE; lọc ở lớp ngoài.

**Lời giải**

```sql
WITH luong AS (
    SELECT full_name, department_id, salary,
           AVG(salary) OVER (PARTITION BY department_id) AS luong_tb
    FROM employees
    WHERE department_id IS NOT NULL
)
SELECT full_name, salary, ROUND(luong_tb, 0) AS luong_tb
FROM luong
WHERE salary > luong_tb
ORDER BY full_name;
```

**Kết quả:**

| full_name | salary | luong_tb |
|---|---|---|
| Hoàng Anh Tuấn | 22000 | 20000.0 |
| Lê Hoàng Nam | 38000 | 28500.0 |
| Phạm Ngọc Lan | 32000 | 22333.0 |
| Trần Thu Hà | 35000 | 20000.0 |
| Võ Đức Thịnh | 25000 | 15667.0 |

Năm nhân viên, giống hệt cách viết cũ. Cách mới không phải nối bảng với chính nó, và mức lương trung bình của phòng nằm ngay cạnh lương của từng người. Điều kiện `department_id IS NOT NULL` giữ nguyên ý của câu gốc: thực tập sinh không có phòng ban nên không có mức trung bình nào để so.

### Bài 2. Chọn kỹ thuật cho một báo cáo tháng

Bộ phận kinh doanh cần, cho mỗi tháng có doanh thu của năm 2025, doanh thu tháng đó, doanh thu tháng trước đó (trong danh sách), và chênh lệch giữa hai tháng. Hãy chọn kỹ thuật phù hợp và viết câu truy vấn.

Gợi ý: so sánh một dòng với dòng trước nó là việc của `LAG`.

**Lời giải**

```sql
WITH thang AS (
    SELECT EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status = 'delivered'
      AND order_date >= DATE '2025-01-01' AND order_date < DATE '2026-01-01'
    GROUP BY EXTRACT(MONTH FROM order_date)
)
SELECT thang,
       doanh_thu,
       LAG(doanh_thu) OVER (ORDER BY thang) AS thang_truoc,
       doanh_thu - LAG(doanh_thu) OVER (ORDER BY thang) AS chenh_lech
FROM thang
ORDER BY thang;
```

**Kết quả:**

| thang | doanh_thu | thang_truoc | chenh_lech |
|---|---|---|---|
| 1 | 2190 | NULL | NULL |
| 2 | 640 | 2190 | -1550 |
| 4 | 1890 | 640 | 1250 |
| 5 | 1580 | 1890 | -310 |
| 6 | 1190 | 1580 | -390 |
| 7 | 5990 | 1190 | 4800 |
| 8 | 470 | 5990 | -5520 |
| 9 | 590 | 470 | 120 |
| 10 | 9110 | 590 | 8520 |
| 11 | 4820 | 9110 | -4290 |

Một CTE gộp doanh thu theo tháng, rồi `LAG` so mỗi tháng với tháng đứng trước nó. Làm điều này bằng truy vấn con tương quan cũng được, nhưng phải tự tìm "tháng lớn nhất nhỏ hơn tháng hiện tại", dài và dễ sai hơn nhiều. Để ý rằng "tháng trước" ở đây là tháng **trước đó trong danh sách**: tháng 3 không có doanh thu, nên tháng 4 được so với tháng 2. Nếu cần so với đúng tháng liền trước theo lịch, hãy dựng đủ các tháng từ bảng `months` như ở bài I36.

### Bài 3. Một bảng tạm cho hai báo cáo

Tạo bảng tạm `dong_da_giao` chứa các dòng hàng của những đơn đã giao, gồm `order_id`, `customer_id`, `product_id` và `thanh_tien`. Dùng nó cho hai báo cáo: tổng thành tiền theo khách (3 khách chi nhiều nhất), và số sản phẩm khác nhau mà mỗi khách đã mua (3 khách mua đa dạng nhất). Cuối cùng, xóa bảng tạm.

Gợi ý: một `CREATE TEMPORARY TABLE … AS SELECT`, hai câu truy vấn, một `DROP TABLE`.

**Lời giải**

```sql
CREATE TEMPORARY TABLE dong_da_giao AS
SELECT oi.order_id, o.customer_id, oi.product_id,
       oi.quantity * oi.unit_price AS thanh_tien
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status = 'delivered';
```

**Kết quả:**

| Count |
|---|
| 54 |

```sql
SELECT customer_id, SUM(thanh_tien) AS tong_chi
FROM dong_da_giao
GROUP BY customer_id
ORDER BY tong_chi DESC
LIMIT 3;
```

**Kết quả:**

| customer_id | tong_chi |
|---|---|
| 6 | 13540 |
| 9 | 10580 |
| 8 | 10290 |

```sql
SELECT customer_id, COUNT(DISTINCT product_id) AS so_san_pham
FROM dong_da_giao
GROUP BY customer_id
ORDER BY so_san_pham DESC, customer_id
LIMIT 3;
```

**Kết quả:**

| customer_id | so_san_pham |
|---|---|
| 1 | 7 |
| 4 | 7 |
| 2 | 6 |

```sql
DROP TABLE dong_da_giao;
```

✓ Lệnh chạy thành công.

Phép nối và điều kiện lọc chỉ chạy một lần, khi tạo bảng tạm; hai báo cáo đọc từ kết quả đã có. Với vài chục dòng, lợi ích này không đáng kể, nhưng với một bước chuẩn bị nặng, chạy hàng phút trên dữ liệu lớn, bảng tạm giúp bạn không phải trả giá đó hai lần. Xóa bảng tạm khi xong là một thói quen tốt, dù nó cũng tự biến mất khi phiên kết thúc.
