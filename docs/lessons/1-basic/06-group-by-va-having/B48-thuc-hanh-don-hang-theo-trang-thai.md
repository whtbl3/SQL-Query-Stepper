# Thực hành: Đơn hàng theo trạng thái

Mỗi tuần, bộ phận vận hành họp để rà soát tình hình đơn hàng: đơn đang nằm ở trạng thái nào, tiền đang ở đâu, và khách thích trả tiền theo cách nào. Bốn bài dưới đây kết hợp `WHERE` để lọc thời gian, `GROUP BY` theo một hoặc nhiều cột, và `HAVING` để lọc nhóm.

## Bài 1. Tổng quan theo trạng thái

Với mỗi trạng thái, hiển thị `status`, số đơn (`so_don`), tổng tiền (`tong_tien`) và giá trị trung bình mỗi đơn làm tròn đến hàng đơn vị (`tb_moi_don`). Sắp `so_don` giảm dần.

Gợi ý: nhóm theo `status`, với `COUNT(*)`, `SUM(total_amount)` và `ROUND(AVG(total_amount), 0)`.

**Lời giải**

```sql
SELECT status,
       COUNT(*) AS so_don,
       SUM(total_amount) AS tong_tien,
       ROUND(AVG(total_amount), 0) AS tb_moi_don
FROM orders
GROUP BY status
ORDER BY so_don DESC;
```

**Kết quả:**

| status | so_don | tong_tien | tb_moi_don |
|---|---|---|---|
| delivered | 29 | 70420 | 2428.0 |
| cancelled | 4 | 11720 | 2930.0 |
| pending | 3 | 1580 | 527.0 |
| shipping | 2 | 6590 | 3295.0 |

Một chi tiết đáng chú ý: giá trị trung bình của đơn bị hủy (2930) cao hơn đơn đã giao (2428). Nguyên nhân là một trong bốn đơn bị hủy là chiếc điện thoại Nova 5 Pro giá 8990. Đơn giá trị cao bị hủy là thông tin mà bộ phận bán hàng nên tìm hiểu.

## Bài 2. Trạng thái và thanh toán năm 2025

Với các đơn năm 2025, đếm số đơn (`so_don`) theo từng cặp trạng thái và phương thức thanh toán. Sắp theo `status`, rồi theo `payment_method`.

Gợi ý: lọc năm 2025 ở `WHERE`, rồi nhóm theo hai cột.

**Lời giải**

```sql
SELECT status, payment_method, COUNT(*) AS so_don
FROM orders
WHERE order_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
GROUP BY status, payment_method
ORDER BY status, payment_method;
```

**Kết quả:**

| status | payment_method | so_don |
|---|---|---|
| cancelled | card | 1 |
| cancelled | cod | 1 |
| delivered | bank | 3 |
| delivered | card | 7 |
| delivered | cod | 3 |
| pending | bank | 1 |
| pending | card | 1 |
| pending | cod | 1 |
| shipping | card | 1 |
| shipping | cod | 1 |

Năm 2025 có 10 tổ hợp. Điều kiện thời gian là điều kiện trên từng dòng, nên phải đặt ở `WHERE`. Đặt nó ở `HAVING` sẽ báo lỗi, vì `order_date` không phải cột nhóm.

## Bài 3. Trạng thái "giữ" nhiều tiền

Những trạng thái nào có tổng tiền trên 5000? Hiển thị `status` và `tong_tien`, sắp giảm dần.

Gợi ý: nhóm theo `status`; điều kiện trên tổng tiền đặt ở `HAVING`.

**Lời giải**

```sql
SELECT status, SUM(total_amount) AS tong_tien
FROM orders
GROUP BY status
HAVING SUM(total_amount) > 5000
ORDER BY tong_tien DESC;
```

**Kết quả:**

| status | tong_tien |
|---|---|
| delivered | 70420 |
| cancelled | 11720 |
| shipping | 6590 |

Ba trạng thái thỏa điều kiện: delivered, cancelled và shipping. Hãy cẩn thận với cách viết `WHERE total_amount > 5000`: câu đó giữ lại những **đơn** trên 5000 rồi mới nhóm, và trả lời một câu hỏi hoàn toàn khác. Trùng hợp là nó cũng ra 3 dòng, nhưng các con số tổng tiền thì khác hẳn.

## Bài 4. Đơn tháng 12/2025

Trong tháng 12/2025, mỗi trạng thái có bao nhiêu đơn? Hiển thị `status`, `so_don` và `tong_tien`, sắp `so_don` giảm dần.

Gợi ý: lọc tháng 12/2025 bằng `BETWEEN` trên `order_date`, rồi nhóm theo `status`.

**Lời giải**

```sql
SELECT status, COUNT(*) AS so_don, SUM(total_amount) AS tong_tien
FROM orders
WHERE order_date BETWEEN DATE '2025-12-01' AND DATE '2025-12-31'
GROUP BY status
ORDER BY so_don DESC;
```

**Kết quả:**

| status | so_don | tong_tien |
|---|---|---|
| pending | 3 | 1580 |
| shipping | 1 | 5990 |

Tháng 12 có 3 đơn đang chờ và 1 đơn đang giao. Bạn có thể mong đợi thêm một dòng `delivered` với số 0, nhưng `GROUP BY` chỉ tạo nhóm cho những giá trị thực sự có trong dữ liệu đã lọc. Muốn hiện cả những trạng thái có 0 đơn, bạn cần kỹ thuật nối bảng ở khóa Intermediate.
