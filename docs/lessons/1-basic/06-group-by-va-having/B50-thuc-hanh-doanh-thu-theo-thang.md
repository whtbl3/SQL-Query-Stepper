# Thực hành: Doanh thu theo tháng

Ban Giám đốc muốn nhìn lại doanh thu theo thời gian để lập kế hoạch cho năm 2026. Đây là bài thực hành cuối cùng của khóa Basic, và bạn sẽ cần đến gần như mọi thứ đã học: lọc dữ liệu, hàm ngày tháng, nhóm theo biểu thức, lọc nhóm, sắp xếp và giới hạn.

Quy ước cho cả bài: doanh thu được tính trên các đơn **không bị hủy** (gồm cả đơn đang giao và đang chờ), dựa vào cột `total_amount` của bảng `orders`, đơn vị nghìn đồng.

## Bài 1. Doanh thu từng tháng

Hiển thị theo từng tháng: `nam`, `thang`, số đơn (`so_don`) và doanh thu (`doanh_thu`). Sắp theo thời gian.

Gợi ý: loại đơn hủy ở `WHERE`; nhóm theo **cả** năm và tháng.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | so_don | doanh_thu |
|---|---|---|---|
| 2024 | 1 | 2 | 6590 |
| 2024 | 2 | 2 | 2630 |
| 2024 | 3 | 1 | 8050 |
| 2024 | 4 | 1 | 1310 |
| 2024 | 5 | 2 | 1190 |
| 2024 | 6 | 1 | 8990 |
| 2024 | 7 | 1 | 1090 |
| 2024 | 9 | 2 | 2950 |
| 2024 | 10 | 1 | 1090 |
| 2024 | 11 | 2 | 7070 |
| 2024 | 12 | 1 | 990 |
| 2025 | 1 | 2 | 2190 |
| 2025 | 2 | 1 | 640 |
| 2025 | 4 | 1 | 1890 |
| 2025 | 5 | 2 | 1580 |
| 2025 | 6 | 1 | 1190 |
| 2025 | 7 | 1 | 5990 |
| 2025 | 8 | 1 | 470 |
| 2025 | 9 | 1 | 590 |
| 2025 | 10 | 1 | 9110 |
| 2025 | 11 | 3 | 5420 |
| 2025 | 12 | 4 | 7570 |

Hai năm có 24 tháng, nhưng kết quả chỉ có **22** dòng: tháng 8/2024 và tháng 3/2025 không có đơn nào, nên không có nhóm. Nếu vẽ biểu đồ từ bảng này, đường biểu diễn sẽ nối thẳng từ tháng 7 sang tháng 9/2024 như thể không có chuyện gì xảy ra. Ở khóa Intermediate (bài I49), bạn sẽ dùng bảng `months` để hiện cả những tháng có doanh thu bằng 0.

## Bài 2. Ba tháng có doanh thu cao nhất

Hiển thị 3 tháng có doanh thu cao nhất: `nam`, `thang`, `doanh_thu`.

Gợi ý: dùng lại câu lệnh của Bài 1, sắp theo doanh thu giảm dần và thêm `LIMIT 3`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
ORDER BY doanh_thu DESC
LIMIT 3;
```

**Kết quả:**

| nam | thang | doanh_thu |
|---|---|---|
| 2025 | 10 | 9110 |
| 2024 | 6 | 8990 |
| 2024 | 3 | 8050 |

Ba tháng cao nhất là tháng 10/2025, tháng 6/2024 và tháng 3/2024, mỗi tháng đều có một đơn điện thoại giá trị lớn.

## Bài 3. Doanh thu theo quý

Hiển thị doanh thu theo từng quý: `nam`, `quy`, `doanh_thu`, sắp theo thời gian. So sánh quý 4/2025 với quý 4/2024.

Gợi ý: dùng `EXTRACT(QUARTER FROM order_date)`, và nhóm theo cả năm lẫn quý.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(QUARTER FROM order_date) AS quy,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date)
ORDER BY nam, quy;
```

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
| 2025 | 4 | 22100 |

Quý 4/2025 (22100) cao gấp hơn hai lần quý 4/2024 (9150). Nhưng hãy thận trọng khi báo cáo: một phần doanh thu quý 4/2025 đến từ những đơn **chưa giao**, và nếu có đơn nào bị hủy sau này, con số sẽ giảm.

## Bài 4. Những tháng bận rộn

Những tháng nào có từ 3 đơn (không hủy) trở lên? Hiển thị `nam`, `thang` và `so_don`.

Gợi ý: giống Bài 1, thêm một điều kiện nhóm bằng `HAVING COUNT(*) >= 3`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       COUNT(*) AS so_don
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
HAVING COUNT(*) >= 3
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | so_don |
|---|---|---|
| 2025 | 11 | 3 |
| 2025 | 12 | 4 |

Hai tháng cuối năm 2025 là những tháng bận rộn nhất.

## Bài 5. Những tháng ế ẩm

Những tháng nào có doanh thu dưới 1000? Hiển thị `nam`, `thang`, `doanh_thu`, sắp theo thời gian. Kết quả đã có **đầy đủ** mọi tháng doanh thu thấp chưa?

Gợi ý: dùng `HAVING SUM(total_amount) < 1000`. Rồi hãy nghĩ: một tháng không có đơn nào thì có xuất hiện trong kết quả không?

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
HAVING SUM(total_amount) < 1000
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | doanh_thu |
|---|---|---|
| 2024 | 12 | 990 |
| 2025 | 2 | 640 |
| 2025 | 8 | 470 |
| 2025 | 9 | 590 |

Kết quả **chưa đầy đủ**. Tháng 8/2024 và tháng 3/2025 có doanh thu bằng 0, thấp nhất trong mọi tháng, nhưng lại không xuất hiện, vì không có dòng nào để tạo nhóm. Đây chính là giới hạn của `GROUP BY` mà khóa Intermediate sẽ giúp bạn vượt qua.

Chúc mừng bạn đã hoàn thành khóa Basic! Bạn đã có thể lấy, lọc, sắp xếp, tính toán và tổng hợp dữ liệu từ một bảng. Ở khóa Intermediate, bạn sẽ học cách kết hợp nhiều bảng với nhau, và mở ra cả một thế giới câu hỏi mới.
