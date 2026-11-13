# Thực hành: Dashboard doanh thu

Ban Giám đốc muốn có một **dashboard** doanh thu năm 2025: một màn hình duy nhất, mở ra là thấy ngay tình hình kinh doanh. Đội phát triển sẽ lo phần biểu đồ và giao diện; việc của bạn là chuẩn bị dữ liệu cho từng ô trên màn hình đó.

Một dashboard thường gồm vài loại khối: những **thẻ chỉ số** (một con số lớn, như tổng doanh thu), một **biểu đồ theo thời gian**, vài **bảng so sánh**, và những **bảng xếp hạng** ngắn. Mỗi khối là một câu lệnh. Yêu cầu chung cho mọi khối: con số phải khớp với nhau, không tháng nào bị thiếu, và không ô nào hiện `inf` hay lỗi. Trong cả bài, "doanh thu" là tổng tiền các đơn không bị hủy.

## Bài 1. Thẻ chỉ số năm 2025

Tính trong **một** câu lệnh, cho các đơn đặt trong năm 2025: doanh thu (`doanh_thu`), số đơn không bị hủy (`so_don`), giá trị trung bình mỗi đơn không bị hủy (`gia_tri_tb`, làm tròn đến hàng đơn vị), số khách có ít nhất một đơn không bị hủy (`so_khach`) và tỷ lệ phần trăm đơn bị hủy trên tổng số đơn (`ty_le_huy`, một chữ số thập phân).

Gợi ý: kết quả chỉ có một dòng. Tỷ lệ hủy cần **mọi** đơn, kể cả đơn hủy, nên không thể loại đơn hủy ở `WHERE`; mọi chỉ số khác dùng đếm và cộng có điều kiện. Số khách có thể đếm bằng `COUNT(DISTINCT CASE … END)`.

**Lời giải**

```sql
SELECT SUM(CASE WHEN status <> 'cancelled' THEN total_amount ELSE 0 END) AS doanh_thu,
       SUM(CASE WHEN status <> 'cancelled' THEN 1 ELSE 0 END) AS so_don,
       ROUND(1.0 * SUM(CASE WHEN status <> 'cancelled' THEN total_amount ELSE 0 END)
             / NULLIF(SUM(CASE WHEN status <> 'cancelled' THEN 1 ELSE 0 END), 0), 0) AS gia_tri_tb,
       COUNT(DISTINCT CASE WHEN status <> 'cancelled' THEN customer_id END) AS so_khach,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*), 0), 1) AS ty_le_huy
FROM orders
WHERE order_date >= DATE '2025-01-01'
  AND order_date < DATE '2026-01-01';
```

**Kết quả:**

| doanh_thu | so_don | gia_tri_tb | so_khach | ty_le_huy |
|---|---|---|---|---|
| 36640 | 18 | 2036.0 | 10 | 10.0 |

Năm thẻ chỉ số chỉ từ một lần đọc bảng. Biểu thức `COUNT(DISTINCT CASE WHEN … THEN customer_id END)` là một mẹo đáng nhớ: `CASE` trả về mã khách cho đơn không bị hủy và `NULL` cho đơn bị hủy; `COUNT(DISTINCT …)` bỏ qua `NULL` và đếm mỗi khách một lần. Tỷ lệ hủy 10% là 2 trên 20 đơn của năm 2025.

## Bài 2. Biểu đồ doanh thu theo tháng

Khối chính của dashboard là biểu đồ 12 tháng của năm 2025. Với mỗi tháng, chuẩn bị: số đơn (`so_don`), doanh thu (`doanh_thu`), doanh thu cùng tháng năm 2024 (`cung_ky`), doanh thu lũy kế từ đầu năm (`luy_ke`) và tăng trưởng so với cùng kỳ (`tang_truong`, phần trăm, một chữ số thập phân). Đủ 12 tháng, tháng không có đơn ghi 0. Sắp theo tháng.

Gợi ý: đây là tổng hợp của nhiều bài: bảng lịch (I36), `LAG(…, 12)` (I41), lũy kế với frame `ROWS` (I40) và `NULLIF` (I33). Hãy giữ đủ 24 tháng cho tới khi đã tính xong các window function, rồi mới lọc năm 2025.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.year, m.month,
           COUNT(o.order_id) AS so_don,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month_start, m.year, m.month
),
chi_so AS (
    SELECT month_start, year, month, so_don, doanh_thu,
           LAG(doanh_thu, 12) OVER (ORDER BY month_start) AS cung_ky,
           SUM(doanh_thu) OVER (PARTITION BY year ORDER BY month_start
                                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS luy_ke
    FROM dt_thang
)
SELECT month, so_don, doanh_thu, cung_ky, luy_ke,
       ROUND(100.0 * (doanh_thu - cung_ky) / NULLIF(cung_ky, 0), 1) AS tang_truong
FROM chi_so
WHERE year = 2025
ORDER BY month_start;
```

**Kết quả:**

| month | so_don | doanh_thu | cung_ky | luy_ke | tang_truong |
|---|---|---|---|---|---|
| 1 | 2 | 2190 | 6590 | 2190 | -66.8 |
| 2 | 1 | 640 | 2630 | 2830 | -75.7 |
| 3 | 0 | 0 | 8050 | 2830 | -100.0 |
| 4 | 1 | 1890 | 1310 | 4720 | 44.3 |
| 5 | 2 | 1580 | 1190 | 6300 | 32.8 |
| 6 | 1 | 1190 | 8990 | 7490 | -86.8 |
| 7 | 1 | 5990 | 1090 | 13480 | 449.5 |
| 8 | 1 | 470 | 0 | 13950 | NULL |
| 9 | 1 | 590 | 2950 | 14540 | -80.0 |
| 10 | 1 | 9110 | 1090 | 23650 | 735.8 |
| 11 | 3 | 5420 | 7070 | 29070 | -23.3 |
| 12 | 4 | 7570 | 990 | 36640 | 664.6 |

Đủ 12 tháng, tháng 3 hiện rõ với 0 đơn. Ô `tang_truong` của tháng 8 là `NULL`, vì tháng 8/2024 không có doanh thu để so sánh; đội phát triển có thể hiển thị ô này là "–" thay vì một con số gây hiểu nhầm. Hãy kiểm tra hai điều trước khi bàn giao: `luy_ke` của tháng 12 bằng 36640, khớp với thẻ doanh thu ở Bài 1, và tổng cột `so_don` bằng 18, khớp với thẻ số đơn.

## Bài 3. Kênh bán hàng qua hai năm

Đơn có nhân viên phụ trách là đơn bán qua nhân viên; đơn không có nhân viên là đơn đặt online. Lập bảng so sánh hai kênh, mỗi năm một dòng: `nam`, doanh thu online (`online`), doanh thu qua nhân viên (`qua_nhan_vien`) và tỷ trọng online (`ty_le_online`, phần trăm, một chữ số thập phân). Sắp theo năm.

Gợi ý: một bảng pivot hai cột, với điều kiện trên `employee_id IS NULL`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       SUM(CASE WHEN employee_id IS NULL THEN total_amount ELSE 0 END) AS online,
       SUM(CASE WHEN employee_id IS NOT NULL THEN total_amount ELSE 0 END) AS qua_nhan_vien,
       ROUND(100.0 * SUM(CASE WHEN employee_id IS NULL THEN total_amount ELSE 0 END)
             / NULLIF(SUM(total_amount), 0), 1) AS ty_le_online
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | online | qua_nhan_vien | ty_le_online |
|---|---|---|---|
| 2024 | 8580 | 33370 | 20.5 |
| 2025 | 4440 | 32200 | 12.1 |

Tỷ trọng online giảm từ 20,5% xuống 12,1%: một phát hiện đáng để Ban Giám đốc thảo luận, vì nó đi ngược với xu hướng chung của bán lẻ. Hãy để ý cách viết điều kiện: `employee_id IS NULL` và `employee_id IS NOT NULL` chia các đơn thành hai nhóm không giao nhau và không sót đơn nào. Một điều kiện như `employee_id > 0` sẽ bỏ sót các đơn online, vì `NULL > 0` là "không biết".

## Bài 4. Bảng xếp hạng thu gọn

Ô cuối của dashboard là hai bảng xếp hạng ngắn đặt trong cùng một khung: **3 khách hàng** và **3 sản phẩm** có doanh thu cao nhất năm 2025. Đội phát triển muốn nhận chúng trong **một** kết quả duy nhất: `loai` (`'Khách hàng'` hoặc `'Sản phẩm'`), `hang`, `ten`, `doanh_thu`. Mỗi bảng đúng 3 dòng; đồng doanh thu thì ưu tiên mã nhỏ hơn. Sắp theo `loai`, rồi `hang`.

Gợi ý: mỗi bảng xếp hạng là một CTE với `ROW_NUMBER`; hai bảng có cùng "khuôn" bốn cột, nên có thể xếp chồng bằng `UNION ALL`, như ở bài I15. Doanh thu của khách tính từ `orders`, còn doanh thu của sản phẩm tính từ dòng hàng.

**Lời giải**

```sql
WITH top_khach AS (
    SELECT c.full_name AS ten,
           SUM(o.total_amount) AS doanh_thu,
           ROW_NUMBER() OVER (ORDER BY SUM(o.total_amount) DESC, c.customer_id) AS hang
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
    GROUP BY c.customer_id, c.full_name
),
top_san_pham AS (
    SELECT p.product_name AS ten,
           SUM(oi.quantity * oi.unit_price) AS doanh_thu,
           ROW_NUMBER() OVER (ORDER BY SUM(oi.quantity * oi.unit_price) DESC, p.product_id) AS hang
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
    GROUP BY p.product_id, p.product_name
)
SELECT 'Khách hàng' AS loai, hang, ten, doanh_thu FROM top_khach WHERE hang <= 3
UNION ALL
SELECT 'Sản phẩm', hang, ten, doanh_thu FROM top_san_pham WHERE hang <= 3
ORDER BY loai, hang;
```

**Kết quả:**

| loai | hang | ten | doanh_thu |
|---|---|---|---|
| Khách hàng | 1 | Ngô Quốc Khánh | 10580 |
| Khách hàng | 2 | Dương Thị Lan | 6800 |
| Khách hàng | 3 | Vũ Thị Em | 6760 |
| Sản phẩm | 1 | Điện thoại Nova 5 | 11980 |
| Sản phẩm | 2 | Điện thoại Nova 5 Pro | 8990 |
| Sản phẩm | 3 | Nồi chiên không dầu | 3780 |

Sáu dòng, hai bảng, một kết quả. Mỗi CTE dùng `ROW_NUMBER` ngay trên kết quả của `GROUP BY`: `ROW_NUMBER() OVER (ORDER BY SUM(…) DESC, …)` hợp lệ vì window function được tính **sau** `GROUP BY`, như bạn đã học ở bài I38. Cột hằng `loai` cho đội phát triển biết mỗi dòng thuộc bảng nào. Hãy để ý điều kiện `order_date >= DATE '2025-01-01'` chỉ có cận dưới: nó đúng với dữ liệu hiện có, nhưng khi sang năm 2026, dashboard "năm 2025" sẽ bắt đầu lẫn cả đơn của năm mới. Một câu lệnh dành cho dashboard nên luôn ghi đủ cả hai cận, như ở Bài 1.

Một dashboard tốt không chỉ là những biểu đồ đẹp, mà là những con số **khớp nhau** giữa các ô. Nếu thẻ doanh thu nói một con số còn biểu đồ cộng lại ra một con số khác, người xem sẽ mất niềm tin vào cả màn hình. Kiểm tra chéo giữa các khối, như bạn đã làm ở Bài 2, là bước cuối cùng không bao giờ được bỏ qua.
