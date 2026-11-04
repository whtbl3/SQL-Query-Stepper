# Thực hành: Tính số ngày giao hàng

Bộ phận vận chuyển cam kết với khách hàng rằng mọi đơn sẽ được giao **trong vòng 5 ngày** kể từ ngày đặt. Họ muốn biết cam kết đó có được giữ không, và những đơn nào đang có nguy cơ bị trễ. Bốn bài dưới đây giúp bạn trả lời bằng các hàm ngày tháng.

Để kết quả không thay đổi theo ngày bạn chạy câu lệnh, các bài sử dụng một **ngày tham chiếu cố định là 31/12/2025** thay cho "hôm nay".

## Bài 1. Số ngày giao của từng đơn

Với các đơn đã giao (`delivered`), hiển thị `order_id`, `order_date`, `delivered_date` và `so_ngay_giao`. Sắp `so_ngay_giao` giảm dần; bằng nhau thì theo `order_id`.

Gợi ý: `DATE_DIFF('day', ngày_đặt, ngày_giao)`.

**Lời giải**

```sql
SELECT order_id, order_date, delivered_date,
       DATE_DIFF('day', order_date, delivered_date) AS so_ngay_giao
FROM orders
WHERE status = 'delivered'
ORDER BY so_ngay_giao DESC, order_id;
```

**Kết quả:**

| order_id | order_date | delivered_date | so_ngay_giao |
|---|---|---|---|
| 33 | 2025-11-11 | 2025-11-19 | 8 |
| 2 | 2024-01-18 | 2024-01-25 | 7 |
| 5 | 2024-03-03 | 2024-03-10 | 7 |
| 11 | 2024-07-02 | 2024-07-09 | 7 |
| 17 | 2024-11-11 | 2024-11-18 | 7 |
| 29 | 2025-09-02 | 2025-09-09 | 7 |
| 9 | 2024-05-28 | 2024-06-03 | 6 |
| 14 | 2024-09-25 | 2024-10-01 | 6 |

*… và 21 dòng nữa*

Đơn 33 mất 8 ngày mới tới tay khách. Viết `delivered_date - order_date` cũng cho cùng kết quả. Nếu bạn đảo thứ tự hai ngày trong `DATE_DIFF`, mọi con số sẽ thành số âm.

## Bài 2. Đơn giao chậm hơn cam kết

Liệt kê các đơn đã giao mất **hơn 5 ngày**: `order_id`, `customer_id`, `so_ngay_giao`, sắp như Bài 1.

Gợi ý: điều kiện trên số ngày phải viết lại biểu thức trong `WHERE`, không dùng alias.

**Lời giải**

```sql
SELECT order_id, customer_id,
       DATE_DIFF('day', order_date, delivered_date) AS so_ngay_giao
FROM orders
WHERE status = 'delivered'
  AND DATE_DIFF('day', order_date, delivered_date) > 5
ORDER BY so_ngay_giao DESC, order_id;
```

**Kết quả:**

| order_id | customer_id | so_ngay_giao |
|---|---|---|
| 33 | 14 | 8 |
| 2 | 2 | 7 |
| 5 | 4 | 7 |
| 11 | 3 | 7 |
| 17 | 8 | 7 |
| 29 | 2 | 7 |
| 9 | 7 | 6 |
| 14 | 10 | 6 |
| 24 | 10 | 6 |

Có 9 đơn giao chậm. Nếu bạn viết `>= 5`, kết quả sẽ có 12 đơn, vì những đơn giao đúng 5 ngày vẫn đạt cam kết và không nên bị tính là chậm.

## Bài 3. Đơn đang chờ bao lâu

Với các đơn **chưa giao và không bị hủy**, tính số ngày đã chờ tính đến ngày tham chiếu 31/12/2025. Hiển thị `order_id`, `order_date`, `status` và `so_ngay_cho`, chờ lâu nhất trước.

Gợi ý: lọc `status IN ('pending', 'shipping')`, rồi tính `DATE_DIFF('day', order_date, DATE '2025-12-31')`.

**Lời giải**

```sql
SELECT order_id, order_date, status,
       DATE_DIFF('day', order_date, DATE '2025-12-31') AS so_ngay_cho
FROM orders
WHERE status IN ('pending', 'shipping')
ORDER BY so_ngay_cho DESC;
```

**Kết quả:**

| order_id | order_date | status | so_ngay_cho |
|---|---|---|---|
| 34 | 2025-11-28 | shipping | 33 |
| 35 | 2025-12-05 | shipping | 26 |
| 36 | 2025-12-18 | pending | 13 |
| 37 | 2025-12-22 | pending | 9 |
| 38 | 2025-12-28 | pending | 3 |

Đơn 34 đã chờ hơn một tháng. Trong thực tế, bạn sẽ dùng `CURRENT_DATE` để lấy ngày hôm nay; bài này cố định ngày tham chiếu để ai chạy cũng nhận được cùng một kết quả. Và đừng dùng `delivered_date` ở đây: đơn chưa giao thì chưa có ngày giao.

## Bài 4. Hạn giao và đơn quá hạn

Với các đơn chưa giao và không bị hủy, tính `han_giao` bằng ngày đặt cộng 5 ngày (kiểu ngày), và cột `qua_han` cho biết hạn giao đã trước ngày tham chiếu 31/12/2025 hay chưa (`true` hoặc `false`). Hiển thị `order_id`, `order_date`, `han_giao`, `qua_han`, sắp theo `order_id`.

Gợi ý: `CAST(order_date + INTERVAL '5' DAY AS DATE)` cho hạn giao; một phép so sánh đặt trong `SELECT` sẽ cho ra giá trị đúng/sai.

**Lời giải**

```sql
SELECT order_id, order_date,
       CAST(order_date + INTERVAL '5' DAY AS DATE) AS han_giao,
       CAST(order_date + INTERVAL '5' DAY AS DATE) < DATE '2025-12-31' AS qua_han
FROM orders
WHERE status IN ('pending', 'shipping')
ORDER BY order_id;
```

**Kết quả:**

| order_id | order_date | han_giao | qua_han |
|---|---|---|---|
| 34 | 2025-11-28 | 2025-12-03 | true |
| 35 | 2025-12-05 | 2025-12-10 | true |
| 36 | 2025-12-18 | 2025-12-23 | true |
| 37 | 2025-12-22 | 2025-12-27 | true |
| 38 | 2025-12-28 | 2026-01-02 | false |

Bốn đơn đã quá hạn. Đơn 38 đặt ngày 28/12/2025 có hạn giao ngày 02/01/2026, nên vẫn còn trong hạn. Viết `order_date + 5` cũng cho kết quả đúng trong môi trường học, nhưng cộng một số nguyên vào ngày không chạy được trên mọi hệ; `INTERVAL` rõ ràng hơn.

Chương Hàm xử lý dữ liệu khép lại ở đây. Ở chương tiếp theo, bạn sẽ chuyển từ việc tính toán **trên từng dòng** sang tính toán **trên nhiều dòng**: đếm, cộng tổng, tính trung bình.
