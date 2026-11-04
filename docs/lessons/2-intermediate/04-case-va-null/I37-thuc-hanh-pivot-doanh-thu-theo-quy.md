# Thực hành: Pivot doanh thu theo quý

Ban Giám đốc chuẩn bị họp kế hoạch năm mới và yêu cầu một bộ bảng doanh thu theo quý. Họ dặn rõ: "Mỗi năm, mỗi nhóm hàng hay mỗi người chỉ **một dòng**, các quý xếp thành **cột** từ trái sang phải, để chúng tôi đọc ngang như đọc một bảng tính."

Đó chính là pivot. Với mỗi bảng, bạn sẽ quyết định hai điều: cái gì tạo thành **dòng** (đi vào `GROUP BY`), và cái gì tạo thành **cột** (mỗi giá trị là một `SUM(CASE …)` hoặc `COUNT(CASE …)`). Quý của một ngày được lấy bằng `EXTRACT(QUARTER FROM ngày)`, cho ra một số từ 1 đến 4.

## Bài 1. Doanh thu bốn quý của từng năm

Lập bảng doanh thu (đơn không bị hủy), mỗi năm một dòng: `nam`, `q1`, `q2`, `q3`, `q4` và `ca_nam`. Sắp theo năm.

Gợi ý: dòng là năm; cột là quý.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 1 THEN total_amount ELSE 0 END) AS q1,
       SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 2 THEN total_amount ELSE 0 END) AS q2,
       SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 3 THEN total_amount ELSE 0 END) AS q3,
       SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 4 THEN total_amount ELSE 0 END) AS q4,
       SUM(total_amount) AS ca_nam
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | q1 | q2 | q3 | q4 | ca_nam |
|---|---|---|---|---|---|
| 2024 | 17270 | 11490 | 4040 | 9150 | 41950 |
| 2025 | 2830 | 4660 | 7050 | 22100 | 36640 |

Chỉ hai dòng, nhưng kể được cả một câu chuyện: năm 2024 bắt đầu rất mạnh rồi chững lại, còn năm 2025 khởi đầu chậm nhưng bứt phá ở quý 4. Kiểm tra nhanh: trên mỗi dòng, bốn cột quý cộng lại bằng `ca_nam`.

## Bài 2. Nhóm hàng theo quý năm 2025

Với năm 2025, lập bảng doanh thu (đơn không bị hủy, tính từ dòng hàng) của từng **nhóm hàng cha**, mỗi nhóm một dòng: `nhom`, `q1`, `q2`, `q3`, `q4`, `ca_nam`. Sắp `ca_nam` giảm dần.

Gợi ý: đường đi giống bài I32: `order_items → orders` và `order_items → products → categories (con) → categories (cha)`. Lọc năm 2025 ở `WHERE`.

**Lời giải**

```sql
SELECT cha.category_name AS nhom,
       SUM(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 1
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS q1,
       SUM(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 2
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS q2,
       SUM(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 3
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS q3,
       SUM(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 4
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS q4,
       SUM(oi.quantity * oi.unit_price) AS ca_nam
FROM order_items oi
JOIN orders o       ON o.order_id = oi.order_id
JOIN products p     ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status <> 'cancelled'
  AND o.order_date >= DATE '2025-01-01'
GROUP BY cha.category_name
ORDER BY ca_nam DESC;
```

**Kết quả:**

| nhom | q1 | q2 | q3 | q4 | ca_nam |
|---|---|---|---|---|---|
| Điện tử | 1470 | 770 | 6580 | 17040 | 25860 |
| Gia dụng | 640 | 3080 | 0 | 3540 | 7260 |
| Thời trang | 720 | 810 | 470 | 1520 | 3520 |

Nhóm Điện tử chiếm phần lớn doanh thu và là động lực của cú bứt phá quý 4. Nhóm Gia dụng có một ô bằng 0 ở quý 3: nhờ `ELSE 0`, ô đó hiện là 0 chứ không phải `NULL`. Hãy kiểm tra chéo: cột `ca_nam` của ba nhóm cộng lại được 36640, đúng bằng doanh thu cả năm 2025 ở Bài 1.

## Bài 3. Tỷ trọng từng quý trong năm

Từ bảng của Bài 1, tính tỷ trọng phần trăm của mỗi quý trong doanh thu cả năm: `nam`, `q1_pct`, `q2_pct`, `q3_pct`, `q4_pct` (một chữ số thập phân). Sắp theo năm.

Gợi ý: đưa bảng của Bài 1 vào một CTE, rồi chia từng cột quý cho `ca_nam`. Viết phép chia an toàn với số 0.

**Lời giải**

```sql
WITH quy AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 1 THEN total_amount ELSE 0 END) AS q1,
           SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 2 THEN total_amount ELSE 0 END) AS q2,
           SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 3 THEN total_amount ELSE 0 END) AS q3,
           SUM(CASE WHEN EXTRACT(QUARTER FROM order_date) = 4 THEN total_amount ELSE 0 END) AS q4,
           SUM(total_amount) AS ca_nam
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date)
)
SELECT nam,
       ROUND(100.0 * q1 / NULLIF(ca_nam, 0), 1) AS q1_pct,
       ROUND(100.0 * q2 / NULLIF(ca_nam, 0), 1) AS q2_pct,
       ROUND(100.0 * q3 / NULLIF(ca_nam, 0), 1) AS q3_pct,
       ROUND(100.0 * q4 / NULLIF(ca_nam, 0), 1) AS q4_pct
FROM quy
ORDER BY nam;
```

**Kết quả:**

| nam | q1_pct | q2_pct | q3_pct | q4_pct |
|---|---|---|---|---|
| 2024 | 41.2 | 27.4 | 9.6 | 21.8 |
| 2025 | 7.7 | 12.7 | 19.2 | 60.3 |

Đây là cùng những con số bạn đã tính ở bài I26, nhưng giờ được xếp thành hai dòng thay vì tám dòng. Khi đã có bảng pivot, mọi phép tính tiếp theo chỉ là phép toán giữa các cột trên cùng một dòng, nên CTE là cách tự nhiên để đi tiếp từ bảng pivot.

## Bài 4. Số đơn của từng nhân viên kinh doanh theo quý

Với **mọi** nhân viên phòng Kinh doanh, kể cả người không có đơn nào, đếm số đơn không bị hủy mà họ phụ trách trong từng quý của năm 2025: `full_name`, `q1`, `q2`, `q3`, `q4`, `ca_nam`. Sắp theo `employee_id`.

Gợi ý: bắt đầu từ `employees` và `LEFT JOIN orders`. Điều kiện về trạng thái và năm đặt ở đâu để không mất người không có đơn? Mỗi cột quý là một `COUNT(CASE … END)`.

**Lời giải**

```sql
SELECT e.full_name,
       COUNT(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 1 THEN 1 END) AS q1,
       COUNT(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 2 THEN 1 END) AS q2,
       COUNT(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 3 THEN 1 END) AS q3,
       COUNT(CASE WHEN EXTRACT(QUARTER FROM o.order_date) = 4 THEN 1 END) AS q4,
       COUNT(o.order_id) AS ca_nam
FROM employees e
LEFT JOIN orders o
       ON o.employee_id = e.employee_id
      AND o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
      AND o.order_date < DATE '2026-01-01'
WHERE e.department_id = 2
GROUP BY e.employee_id, e.full_name
ORDER BY e.employee_id;
```

**Kết quả:**

| full_name | q1 | q2 | q3 | q4 | ca_nam |
|---|---|---|---|---|---|
| Trần Thu Hà | 0 | 0 | 0 | 0 | 0 |
| Đặng Thị Mai | 1 | 1 | 1 | 1 | 4 |
| Bùi Văn Long | 0 | 1 | 1 | 1 | 3 |
| Hoàng Anh Tuấn | 1 | 1 | 0 | 2 | 4 |
| Ngô Thị Hương | 0 | 0 | 1 | 2 | 3 |

Đủ 5 người, kể cả trưởng phòng Trần Thu Hà với một dòng toàn số 0. Bài này gom lại nhiều bài học: điều kiện trên bảng phải nằm ở `ON` (bài I05), điều kiện trên bảng trái nằm ở `WHERE`, và `COUNT(CASE … END)` cho ra 0 ở những ô trống. Nếu dùng `SUM(CASE … THEN 1 END)` mà quên `ELSE 0`, dòng của trưởng phòng sẽ đầy `NULL`.

Bạn đã hoàn thành chương CASE & NULL. Từ đây, bạn không chỉ đọc dữ liệu như nó vốn có, mà còn có thể sắp xếp lại nó thành đúng hình dạng mà người đọc báo cáo cần.
