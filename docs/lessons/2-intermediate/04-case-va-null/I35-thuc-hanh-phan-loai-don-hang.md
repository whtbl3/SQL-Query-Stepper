# Thực hành: Phân loại đơn hàng

Bộ phận vận hành đang chuẩn bị buổi họp tổng kết hai năm bán hàng. Họ không muốn xem 38 dòng đơn hàng; họ muốn xem các đơn được **xếp vào nhóm**: bao nhiêu đơn giao nhanh, bao nhiêu đơn giao chậm, ai phụ trách nhiều đơn giao chậm, đơn nhỏ hay đơn lớn tăng lên, và khách ở vùng nào mang lại nhiều doanh thu nhất.

Mỗi câu hỏi cần bạn tự tạo ra một nhãn bằng `CASE`, rồi đếm hoặc cộng theo nhãn đó. Đừng quên những đơn có `NULL`: đơn chưa giao không có ngày giao, và đơn online không có nhân viên phụ trách.

## Bài 1. Tốc độ giao hàng

Gắn cho mỗi đơn một nhãn: `'Đã hủy'` cho đơn bị hủy; `'Chưa giao'` cho đơn chưa có ngày giao; với các đơn đã giao, `'Giao nhanh'` nếu giao trong vòng 3 ngày, `'Bình thường'` nếu từ 4 đến 6 ngày, và `'Giao chậm'` nếu từ 7 ngày trở lên. Đếm số đơn của mỗi nhãn: `nhan`, `so_don`. Sắp `so_don` giảm dần.

Gợi ý: số ngày giao là `DATE_DIFF('day', order_date, delivered_date)`, như ở bài B31. Hãy nghĩ kỹ về thứ tự các `WHEN`: với đơn chưa giao, phép tính số ngày cho ra gì?

**Lời giải**

```sql
SELECT CASE
           WHEN status = 'cancelled' THEN 'Đã hủy'
           WHEN delivered_date IS NULL THEN 'Chưa giao'
           WHEN DATE_DIFF('day', order_date, delivered_date) <= 3 THEN 'Giao nhanh'
           WHEN DATE_DIFF('day', order_date, delivered_date) <= 6 THEN 'Bình thường'
           ELSE 'Giao chậm'
       END AS nhan,
       COUNT(*) AS so_don
FROM orders
GROUP BY CASE
             WHEN status = 'cancelled' THEN 'Đã hủy'
             WHEN delivered_date IS NULL THEN 'Chưa giao'
             WHEN DATE_DIFF('day', order_date, delivered_date) <= 3 THEN 'Giao nhanh'
             WHEN DATE_DIFF('day', order_date, delivered_date) <= 6 THEN 'Bình thường'
             ELSE 'Giao chậm'
         END
ORDER BY so_don DESC;
```

**Kết quả:**

| nhan | so_don |
|---|---|
| Bình thường | 12 |
| Giao nhanh | 11 |
| Giao chậm | 6 |
| Chưa giao | 5 |
| Đã hủy | 4 |

Có 6 đơn giao chậm trong tổng số 29 đơn đã giao. Thứ tự các `WHEN` là chìa khóa của bài: với đơn chưa giao, `DATE_DIFF` cho ra `NULL`, các phép so sánh với `NULL` đều là "không biết", và nếu không có hai nhánh đầu, những đơn này sẽ rơi xuống `ELSE` và bị gắn nhầm nhãn "Giao chậm".

## Bài 2. Ai phụ trách nhiều đơn giao chậm?

Với các đơn **đã giao**, tính theo người phụ trách: số đơn (`so_don_giao`), số đơn giao chậm từ 7 ngày trở lên (`so_giao_cham`) và tỷ lệ phần trăm giao chậm (`ty_le_cham`, một chữ số thập phân). Đơn online, không có nhân viên phụ trách, gom vào một nhóm tên `'Đơn online'`. Hiển thị `phu_trach`, `so_don_giao`, `so_giao_cham`, `ty_le_cham`; sắp `ty_le_cham` giảm dần, rồi theo `phu_trach`.

Gợi ý: `LEFT JOIN employees` để giữ đơn online, rồi `COALESCE` tên nhân viên với `'Đơn online'`. Tỷ lệ là một đếm có điều kiện chia cho tổng số đơn; hãy viết phép chia an toàn với số 0, dù ở đây mẫu số không bao giờ bằng 0.

**Lời giải**

```sql
SELECT COALESCE(e.full_name, 'Đơn online') AS phu_trach,
       COUNT(*) AS so_don_giao,
       SUM(CASE WHEN DATE_DIFF('day', o.order_date, o.delivered_date) >= 7
                THEN 1 ELSE 0 END) AS so_giao_cham,
       ROUND(100.0 * SUM(CASE WHEN DATE_DIFF('day', o.order_date, o.delivered_date) >= 7
                              THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*), 0), 1) AS ty_le_cham
FROM orders o
LEFT JOIN employees e ON e.employee_id = o.employee_id
WHERE o.status = 'delivered'
GROUP BY COALESCE(e.full_name, 'Đơn online')
ORDER BY ty_le_cham DESC, phu_trach;
```

**Kết quả:**

| phu_trach | so_don_giao | so_giao_cham | ty_le_cham |
|---|---|---|---|
| Ngô Thị Hương | 4 | 2 | 50.0 |
| Bùi Văn Long | 6 | 2 | 33.3 |
| Hoàng Anh Tuấn | 6 | 1 | 16.7 |
| Đơn online | 6 | 1 | 16.7 |
| Đặng Thị Mai | 7 | 0 | 0.0 |

Một nửa số đơn đã giao của Ngô Thị Hương bị giao chậm, nhưng hãy cẩn thận khi kết luận: đó chỉ là 2 trên 4 đơn, một mẫu quá nhỏ để đánh giá một người. Khi trình bày tỷ lệ, luôn đặt nó cạnh con số tuyệt đối, như cột `so_don_giao` ở đây. Nếu dùng `JOIN` thay cho `LEFT JOIN`, 6 đơn online sẽ biến mất khỏi báo cáo.

## Bài 3. Đơn nhỏ, đơn vừa, đơn lớn qua hai năm

Với các đơn không bị hủy, gắn nhãn theo giá trị như ở bài I31 (`'Nhỏ'` dưới 1000, `'Vừa'` từ 1000 đến dưới 5000, `'Lớn'` từ 5000 trở lên), rồi đếm số đơn của mỗi nhãn trong từng năm: `nhan`, `nam_2024`, `nam_2025`, `tong`. Sắp các nhãn từ nhỏ đến lớn.

Gợi ý: nhãn là `CASE` trong `GROUP BY`; mỗi cột năm là một đếm có điều kiện theo ngày đặt. Để sắp từ nhỏ đến lớn, hãy sắp theo giá trị đơn nhỏ nhất của mỗi nhóm.

**Lời giải**

```sql
SELECT CASE
           WHEN total_amount < 1000 THEN 'Nhỏ'
           WHEN total_amount < 5000 THEN 'Vừa'
           ELSE 'Lớn'
       END AS nhan,
       SUM(CASE WHEN order_date < DATE '2025-01-01' THEN 1 ELSE 0 END) AS nam_2024,
       SUM(CASE WHEN order_date >= DATE '2025-01-01' THEN 1 ELSE 0 END) AS nam_2025,
       COUNT(*) AS tong
FROM orders
WHERE status <> 'cancelled'
GROUP BY CASE
             WHEN total_amount < 1000 THEN 'Nhỏ'
             WHEN total_amount < 5000 THEN 'Vừa'
             ELSE 'Lớn'
         END
ORDER BY MIN(total_amount);
```

**Kết quả:**

| nhan | nam_2024 | nam_2025 | tong |
|---|---|---|---|
| Nhỏ | 7 | 10 | 17 |
| Vừa | 5 | 5 | 10 |
| Lớn | 4 | 3 | 7 |

Số đơn nhỏ tăng từ 7 lên 10, trong khi số đơn lớn giảm từ 4 xuống 3. Bài này dùng `CASE` theo hai cách cùng lúc: một `CASE` tạo **dòng** (nhãn giá trị, trong `GROUP BY`), và hai `CASE` khác tạo **cột** (năm, trong `SUM`). Đây chính là hình dạng của một bảng pivot hai chiều.

## Bài 4. Doanh thu theo vùng

Xếp khách hàng vào ba vùng theo thành phố: Hà Nội và Hải Phòng là `'Miền Bắc'`; Đà Nẵng và Nha Trang là `'Miền Trung'`; TP. Hồ Chí Minh và Cần Thơ là `'Miền Nam'`. Với các đơn đã giao, tính theo vùng: số khách (`so_khach`), số đơn (`so_don`) và doanh thu (`doanh_thu`). Sắp `doanh_thu` giảm dần.

Gợi ý: nối `orders` với `customers` để lấy thành phố. `IN` dùng được ngay trong điều kiện của `CASE`. Một khách có nhiều đơn, vậy đếm số khách thế nào?

**Lời giải**

```sql
SELECT CASE
           WHEN c.city IN ('Hà Nội', 'Hải Phòng') THEN 'Miền Bắc'
           WHEN c.city IN ('Đà Nẵng', 'Nha Trang') THEN 'Miền Trung'
           ELSE 'Miền Nam'
       END AS vung,
       COUNT(DISTINCT c.customer_id) AS so_khach,
       COUNT(*) AS so_don,
       SUM(o.total_amount) AS doanh_thu
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'delivered'
GROUP BY CASE
             WHEN c.city IN ('Hà Nội', 'Hải Phòng') THEN 'Miền Bắc'
             WHEN c.city IN ('Đà Nẵng', 'Nha Trang') THEN 'Miền Trung'
             ELSE 'Miền Nam'
         END
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| vung | so_khach | so_don | doanh_thu |
|---|---|---|---|
| Miền Bắc | 4 | 12 | 26830 |
| Miền Nam | 3 | 8 | 22400 |
| Miền Trung | 4 | 9 | 21190 |

Ba vùng có doanh thu khá cân bằng, Miền Bắc nhỉnh hơn một chút. Một lưu ý về `ELSE`: nó gom **mọi** thành phố còn lại vào Miền Nam. Hôm nay điều đó đúng, nhưng nếu ngày mai có khách ở Huế, khách đó sẽ bị xếp nhầm vào Miền Nam mà không ai hay biết. Trong báo cáo thật, an toàn hơn là liệt kê đủ các thành phố của Miền Nam trong một `WHEN` riêng, và dùng `ELSE 'Chưa phân vùng'` để những thành phố mới lộ diện ngay.

Bốn bài, bốn cách phân loại, nhưng một quy trình chung: định nghĩa nhãn thật rõ ràng, xử lý `NULL` trước tiên, rồi mới đếm và cộng theo nhãn.
