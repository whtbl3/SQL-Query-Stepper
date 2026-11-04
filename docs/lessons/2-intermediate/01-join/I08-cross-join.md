# CROSS JOIN: tạo mọi tổ hợp

*4 phút đọc*

Trưởng phòng Kinh doanh cần một bảng theo dõi: mỗi nhân viên trong phòng, mỗi tháng của quý 4/2025, bán được bao nhiêu đơn. Chị dặn thêm: "Tháng nào ai không bán được đơn nào thì cũng phải hiện số 0, để tôi còn biết mà hỏi thăm."

Bạn đã gặp vấn đề này ở bài B50: `GROUP BY` chỉ tạo nhóm từ dữ liệu **có sẵn**. Một nhân viên không có đơn nào trong tháng 10 thì không có dòng dữ liệu nào cho cặp (tháng 10, nhân viên đó), nên cũng không có nhóm nào, và con số 0 mà trưởng phòng cần sẽ không bao giờ xuất hiện. Muốn có những ô bằng 0, trước hết bạn phải **tạo ra** đủ các ô. Đó là việc của `CROSS JOIN`.

## Tích chéo

`A CROSS JOIN B` ghép **mỗi dòng của A với mọi dòng của B**, và không cần điều kiện nối nào. Nếu A có m dòng, B có n dòng, kết quả có m × n dòng. Phép ghép này còn được gọi là **tích chéo**.

Bảng `months` có 24 tháng, bảng `products` có 20 sản phẩm:

```sql
SELECT COUNT(*) AS so_dong
FROM months
CROSS JOIN products;
```

**Kết quả:**

| so_dong |
|---|
| 480 |

24 × 20 = 480 dòng: mỗi cặp (tháng, sản phẩm) có đúng một dòng. Để dễ hình dung, đây là "lưới" gồm 3 tháng của quý 4/2025 và 5 danh mục con (những danh mục có danh mục cha):

```sql
SELECT m.month_start, cat.category_name
FROM months m
CROSS JOIN categories cat
WHERE m.year = 2025 AND m.quarter = 4
  AND cat.parent_id IS NOT NULL
ORDER BY m.month_start, cat.category_name;
```

**Kết quả:**

| month_start | category_name |
|---|---|
| 2025-10-01 | Nhà bếp |
| 2025-10-01 | Phụ kiện điện tử |
| 2025-10-01 | Quần |
| 2025-10-01 | Áo |
| 2025-10-01 | Điện thoại |
| 2025-11-01 | Nhà bếp |

*… và 9 dòng nữa*

Mỗi tháng xuất hiện 5 lần, mỗi lần với một danh mục, tổng cộng 3 × 5 = 15 dòng. Lưới này chưa có số liệu nào, nhưng nó đã có đủ **mọi ô** của một bảng báo cáo.

> **Bạn có biết?** Bảng `months` là một **bảng lịch**: mỗi dòng là một tháng, kể cả những tháng không có đơn hàng nào. Bảng lịch rất phổ biến trong các hệ thống báo cáo, chính vì nó giúp tạo ra đủ các mốc thời gian. Một số hệ quản trị có hàm sinh dãy ngày tháng, nhưng cú pháp mỗi nơi một khác, còn bảng lịch thì dùng được ở mọi nơi.

## Lưới cộng LEFT JOIN: báo cáo có đủ ô

Giờ hãy làm bảng theo dõi cho trưởng phòng Kinh doanh:

```sql
SELECT m.month_start, e.full_name, COUNT(o.order_id) AS so_don
FROM months m
CROSS JOIN employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
      AND o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
WHERE m.year = 2025 AND m.quarter = 4
  AND e.department_id = 2
GROUP BY m.month_start, e.employee_id, e.full_name
ORDER BY m.month_start, e.employee_id;
```

**Kết quả:**

| month_start | full_name | so_don |
|---|---|---|
| 2025-10-01 | Trần Thu Hà | 0 |
| 2025-10-01 | Đặng Thị Mai | 0 |
| 2025-10-01 | Bùi Văn Long | 0 |
| 2025-10-01 | Hoàng Anh Tuấn | 1 |
| 2025-10-01 | Ngô Thị Hương | 0 |
| 2025-11-01 | Trần Thu Hà | 0 |
| 2025-11-01 | Đặng Thị Mai | 1 |
| 2025-11-01 | Bùi Văn Long | 0 |
| 2025-11-01 | Hoàng Anh Tuấn | 0 |
| 2025-11-01 | Ngô Thị Hương | 1 |
| 2025-12-01 | Trần Thu Hà | 0 |
| 2025-12-01 | Đặng Thị Mai | 0 |
| 2025-12-01 | Bùi Văn Long | 1 |
| 2025-12-01 | Hoàng Anh Tuấn | 1 |
| 2025-12-01 | Ngô Thị Hương | 1 |

Câu lệnh này có ba phần, mỗi phần một việc:

1. **`CROSS JOIN` dựng lưới.** `WHERE` giữ lại 3 tháng của quý 4/2025 và 5 nhân viên phòng Kinh doanh: 3 × 5 = 15 ô.
2. **`LEFT JOIN` điền số liệu vào lưới.** Mỗi đơn được ghép vào đúng ô của nó: cùng nhân viên, và ngày đặt nằm trong tháng của ô đó. Mọi điều kiện trên `orders` đều nằm ở `ON`, đúng như bạn đã học ở bài I05, để ô không có đơn nào vẫn được giữ.
3. **`COUNT(o.order_id)` đếm đơn trong mỗi ô.** Ô không có đơn nào có số đếm là 0.

Kết quả có đủ 15 ô, trong đó 9 ô bằng 0. Trưởng phòng Trần Thu Hà có 0 đơn ở cả ba tháng, vì đây là người quản lý chứ không trực tiếp bán hàng.

> **Lưu ý.** Điều kiện `o.order_date >= m.month_start AND o.order_date < m.month_start + INTERVAL '1' MONTH` có nghĩa là "đơn đặt từ ngày đầu tháng, và trước ngày đầu tháng sau". Bạn cũng có thể viết `DATE_TRUNC('month', o.order_date) = m.month_start` và nhận cùng kết quả; cách viết khoảng ngày như trên thường được ưa chuộng hơn trên bảng lớn, vì nó không phải tính một hàm trên từng đơn hàng.

## Câu lệnh được xử lý như thế nào?

Hãy xem một lưới nhỏ: các điện thoại (danh mục 6) trong từng tháng của quý 4/2025.

```sql
SELECT m.month_start, p.product_name
FROM months m
CROSS JOIN products p
WHERE m.year = 2025 AND m.quarter = 4
  AND p.category_id = 6
ORDER BY m.month_start, p.product_name;
```

**Bước 1 – FROM months m CROSS JOIN products p.** Mỗi tháng được ghép với cả 20 sản phẩm, tạo ra 480 dòng. Bảng dưới chỉ hiện vài dòng đầu.

**Kết quả:**

| month_start | product_id | product_name |
|---|---|---|
| 2024-01-01 | 1 | Áo thun nam basic |
| 2024-01-01 | 2 | Áo sơ mi nữ |
| 2024-01-01 | 3 | Áo khoác gió |
| 2024-01-01 | 4 | Quần jean nam |

*… và 476 dòng nữa*

**Bước 2 – WHERE.** Chỉ giữ những dòng có tháng thuộc quý 4/2025 **và** sản phẩm thuộc danh mục 6. Hai điều kiện này lọc trên hai bảng khác nhau, nhưng vì bảng ghép đã có đủ cột của cả hai, `WHERE` lọc chúng cùng lúc. Còn lại 3 tháng × 2 điện thoại = 6 dòng.

**Bước 3 – SELECT, ORDER BY.**

**Kết quả:**

| month_start | product_name |
|---|---|
| 2025-10-01 | Điện thoại Nova 5 |
| 2025-10-01 | Điện thoại Nova 5 Pro |
| 2025-11-01 | Điện thoại Nova 5 |
| 2025-11-01 | Điện thoại Nova 5 Pro |
| 2025-12-01 | Điện thoại Nova 5 |
| 2025-12-01 | Điện thoại Nova 5 Pro |

Để ý rằng ở bước 1, hệ thống tạo ra 480 dòng chỉ để giữ lại 6. Với những bảng nhỏ như trong khóa học thì không sao, nhưng tích chéo của hai bảng lớn có thể tạo ra hàng tỷ dòng. Vì vậy, hãy luôn ước lượng m × n trước khi viết `CROSS JOIN`.

## CROSS JOIN vô tình

Bạn đã quen với cách viết `JOIN … ON`. Trong các câu lệnh cũ, bạn có thể gặp một cách viết khác: liệt kê các bảng cách nhau bằng dấu phẩy, rồi đặt điều kiện nối ở `WHERE`. Nếu lỡ quên điều kiện nối, bạn sẽ nhận được một tích chéo mà không có lời cảnh báo nào:

```sql
SELECT COUNT(*) AS so_dong
FROM orders, customers;
```

**Kết quả:**

| so_dong |
|---|
| 570 |

38 đơn × 15 khách = 570 dòng, trong đó hầu hết là những cặp (đơn, khách) không liên quan gì đến nhau. Đây là lý do nên dùng `JOIN … ON` tường minh: điều kiện nối nằm ngay cạnh bảng được nối nên khó bị quên, và trên hầu hết các hệ, thiếu `ON` thì câu lệnh báo lỗi ngay. Còn khi thực sự muốn tích chéo, hãy viết rõ `CROSS JOIN` để người đọc biết đó là chủ đích.

> **Trên các hệ khác.** MySQL là một ngoại lệ: nó chấp nhận `JOIN` không có `ON` và coi đó là `CROSS JOIN`. Thêm một lý do để luôn viết điều kiện nối, và kiểm tra số dòng của kết quả.

## Kết luận

`CROSS JOIN` là công cụ để tạo ra những thứ chưa có trong dữ liệu:

- `A CROSS JOIN B` ghép mỗi dòng của A với mọi dòng của B, không cần điều kiện, tạo ra m × n dòng;
- công dụng chính là dựng **lưới** mọi tổ hợp, chẳng hạn tháng × nhân viên hay tháng × danh mục;
- lưới cộng `LEFT JOIN` cho báo cáo có đủ mọi ô, kể cả những ô bằng 0; điều kiện trên bảng số liệu đặt ở `ON`;
- bảng lịch như `months` giúp tạo đủ các mốc thời gian;
- hãy ước lượng số dòng trước khi tích chéo, và viết `CROSS JOIN` tường minh thay vì để quên điều kiện nối.

## Quiz

### Câu 1

Có 6 phòng ban và 9 danh mục. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM departments
CROSS JOIN categories;
```

- A. 6
- B. 9
- C. 15
- D. 54

**Đáp án: D.** Tích chéo cho 6 × 9 = 54 dòng.

**Kết quả:**

| so_dong |
|---|
| 54 |

### Câu 2

Vì sao cần `CROSS JOIN` để làm báo cáo "số đơn mỗi nhân viên mỗi tháng" có cả những ô bằng 0?

- A. Vì `GROUP BY` không đếm được
- B. Vì `GROUP BY` chỉ tạo nhóm cho những tổ hợp có trong dữ liệu, còn `CROSS JOIN` tạo sẵn đủ mọi tổ hợp
- C. Vì `LEFT JOIN` không dùng được với bảng `months`
- D. Vì `CROSS JOIN` chạy nhanh hơn

**Đáp án: B.** Một ô (tháng, nhân viên) không có đơn nào sẽ không tự xuất hiện. Lưới tạo sẵn các ô, rồi `LEFT JOIN` điền số liệu vào.

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM orders, customers;
```

- A. 38
- B. 15
- C. 570
- D. Báo lỗi vì thiếu điều kiện nối

**Đáp án: C.** Với cách viết dùng dấu phẩy, thiếu điều kiện nối sẽ tạo ra tích chéo 38 × 15, không báo lỗi.

**Kết quả:**

| so_dong |
|---|
| 570 |

### Câu 4

Trong lưới tháng × nhân viên, điều kiện `o.status <> 'cancelled'` nên đặt ở đâu?

- A. `WHERE`
- B. `ON` của `LEFT JOIN orders`
- C. `GROUP BY`
- D. Đặt ở đâu cũng được

**Đáp án: B.** Đây là điều kiện trên bảng phải của `LEFT JOIN`. Đặt ở `WHERE` sẽ xóa mất những ô không có đơn nào, như bạn đã thấy ở bài I05.

### Câu 5

Trong lưới tháng × nhân viên ở trên, nếu thay `COUNT(o.order_id)` bằng `COUNT(*)`, những ô không có đơn nào sẽ có giá trị bao nhiêu?

- A. 0
- B. 1
- C. `NULL`
- D. 15

**Đáp án: B.** Mỗi ô của lưới là một dòng ghép, kể cả khi phía `orders` toàn `NULL`. `COUNT(*)` đếm dòng đó, nên ra 1.

## Thực hành

### Bài 1. Lịch trực kho

Phòng Kho vận cần một bảng lịch trực để điền tên: mỗi nhân viên của phòng (mã phòng 5), trong mỗi tháng của quý 1/2025, có một dòng. Hiển thị `month_start`, `full_name`, sắp theo tháng rồi theo `employee_id`.

Gợi ý: đây là một lưới thuần túy, chưa cần số liệu nào.

**Lời giải**

```sql
SELECT m.month_start, e.full_name
FROM months m
CROSS JOIN employees e
WHERE m.year = 2025 AND m.quarter = 1
  AND e.department_id = 5
ORDER BY m.month_start, e.employee_id;
```

**Kết quả:**

| month_start | full_name |
|---|---|
| 2025-01-01 | Võ Đức Thịnh |
| 2025-01-01 | Huỳnh Văn Phúc |
| 2025-01-01 | Châu Ngọc Ánh |
| 2025-02-01 | Võ Đức Thịnh |
| 2025-02-01 | Huỳnh Văn Phúc |
| 2025-02-01 | Châu Ngọc Ánh |

*… và 3 dòng nữa*

Phòng Kho vận có 3 người, quý 1 có 3 tháng, nên lưới có 9 dòng.

### Bài 2. Doanh số theo quý của nhân viên kinh doanh

Với mỗi nhân viên phòng Kinh doanh và mỗi **quý** của năm 2025, hiển thị `quarter`, `full_name`, số đơn không bị hủy (`so_don`) và tổng tiền các đơn đó (`tong_tien`). Mọi ô đều phải có mặt. Sắp theo quý, rồi theo `employee_id`.

Gợi ý: dựng lưới tháng × nhân viên như trong bài, ghép đơn hàng theo tháng, rồi nhóm theo `m.quarter` thay vì theo tháng.

**Lời giải**

```sql
SELECT m.quarter, e.full_name,
       COUNT(o.order_id) AS so_don,
       SUM(o.total_amount) AS tong_tien
FROM months m
CROSS JOIN employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
      AND o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
WHERE m.year = 2025
  AND e.department_id = 2
GROUP BY m.quarter, e.employee_id, e.full_name
ORDER BY m.quarter, e.employee_id;
```

**Kết quả:**

| quarter | full_name | so_don | tong_tien |
|---|---|---|---|
| 1 | Trần Thu Hà | 0 | NULL |
| 1 | Đặng Thị Mai | 1 | 720 |
| 1 | Bùi Văn Long | 0 | NULL |
| 1 | Hoàng Anh Tuấn | 1 | 1470 |
| 1 | Ngô Thị Hương | 0 | NULL |
| 2 | Trần Thu Hà | 0 | NULL |
| 2 | Đặng Thị Mai | 1 | 1890 |
| 2 | Bùi Văn Long | 1 | 810 |
| 2 | Hoàng Anh Tuấn | 1 | 1190 |
| 2 | Ngô Thị Hương | 0 | NULL |

*… và 10 dòng nữa*

Lưới ban đầu có 12 tháng × 5 người = 60 ô; sau khi nhóm theo quý còn 4 × 5 = 20 dòng. Những ô không có đơn có `so_don` bằng 0 và `tong_tien` là `NULL`. Ở bài I33, bạn sẽ học cách đổi `NULL` đó thành 0.

### Bài 3. Tìm lỗi trong bảng theo dõi

Một đồng nghiệp viết lại bảng theo dõi quý 4/2025, nhưng kết quả trông rất lạ: tháng nào mỗi người cũng có số đơn giống hệt nhau (Đặng Thị Mai luôn là 8, Bùi Văn Long luôn là 7…).

```sql
SELECT m.month_start, e.full_name, COUNT(o.order_id) AS so_don
FROM months m
CROSS JOIN employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
WHERE m.year = 2025 AND m.quarter = 4
  AND e.department_id = 2
GROUP BY m.month_start, e.employee_id, e.full_name
ORDER BY m.month_start, e.employee_id;
```

Lỗi nằm ở đâu? Hãy sửa lại.

Gợi ý: một đơn hàng nên được ghép vào ô nào của lưới? Điều kiện `ON` hiện tại chỉ nói "cùng nhân viên".

**Lời giải**

```sql
SELECT m.month_start, e.full_name, COUNT(o.order_id) AS so_don
FROM months m
CROSS JOIN employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
      AND o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
WHERE m.year = 2025 AND m.quarter = 4
  AND e.department_id = 2
GROUP BY m.month_start, e.employee_id, e.full_name
ORDER BY m.month_start, e.employee_id;
```

**Kết quả:**

| month_start | full_name | so_don |
|---|---|---|
| 2025-10-01 | Trần Thu Hà | 0 |
| 2025-10-01 | Đặng Thị Mai | 0 |
| 2025-10-01 | Bùi Văn Long | 0 |
| 2025-10-01 | Hoàng Anh Tuấn | 1 |
| 2025-10-01 | Ngô Thị Hương | 0 |
| 2025-11-01 | Trần Thu Hà | 0 |
| 2025-11-01 | Đặng Thị Mai | 1 |
| 2025-11-01 | Bùi Văn Long | 0 |
| 2025-11-01 | Hoàng Anh Tuấn | 0 |
| 2025-11-01 | Ngô Thị Hương | 1 |
| 2025-12-01 | Trần Thu Hà | 0 |
| 2025-12-01 | Đặng Thị Mai | 0 |
| 2025-12-01 | Bùi Văn Long | 1 |
| 2025-12-01 | Hoàng Anh Tuấn | 1 |
| 2025-12-01 | Ngô Thị Hương | 1 |

Câu lệnh gốc thiếu điều kiện về tháng, nên mỗi ô được ghép với **mọi** đơn của nhân viên đó trong cả hai năm, và con số 8 của Đặng Thị Mai chính là tổng số đơn không hủy của nhân viên này. Một đơn hàng phải được ghép vào ô theo **cả** nhân viên **lẫn** tháng.
