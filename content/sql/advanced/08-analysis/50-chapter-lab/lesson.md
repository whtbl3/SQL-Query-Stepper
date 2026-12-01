---
schema_version: 1
id: sql-advanced-chapter-lab-50
title: "Đồ án tổng hợp về nhập đơn và báo cáo khách hàng"
description: "Kiểm tra nhập lại tệp đơn rồi tự dựng báo cáo doanh thu tháng cho cả khách chưa mua."
order: 10
estimated_minutes: 30
time_breakdown:
  reading: 5
  practice: 25
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-50
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-upsert
- sql-advanced-calendar-metrics
status: published
---

# Đồ án tổng hợp về nhập đơn và báo cáo khách hàng

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Một đối tác có thể gửi lại tệp đơn hàng sau khi đường truyền gián đoạn. Báo cáo phải giữ đúng số đơn dù bạn nhập tệp hai lần, và vẫn phải hiển thị những khách chưa có đơn hoàn tất. Ta sẽ chốt ý nghĩa một dòng ở mỗi bước rồi dùng số liệu để kiểm tra.

## PRIMARY KEY và ON CONFLICT

### Nhập lại cùng một đơn mà chỉ giữ một bản ghi

Mỗi dòng trong bảng đơn là một mã đơn duy nhất. Trong đồ án này, một mã gửi lại mang cùng dữ liệu như lần đầu, nên ta có thể bỏ qua lần gửi lại. Nếu đối tác gửi cả bản sửa, cần xác định quy tắc xử lý bản sửa riêng.

```sql
CREATE TEMP TABLE lab_customers (customer_id int PRIMARY KEY);
CREATE TEMP TABLE lab_orders (
  order_id int PRIMARY KEY,
  customer_id int NOT NULL REFERENCES lab_customers,
  status text NOT NULL CHECK (status IN ('draft', 'completed'))
);
INSERT INTO lab_customers VALUES (1), (2), (3);

INSERT INTO lab_orders (order_id, customer_id, status)
VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
ON CONFLICT (order_id) DO NOTHING
RETURNING order_id;
```

Lần đầu `RETURNING` cho ba mã đơn. Hãy chạy riêng câu `INSERT INTO lab_orders` lần hai. Lần này `RETURNING` rỗng vì cả ba mã đã tồn tại.

![Lần nhập thứ hai trả rỗng và báo cáo vẫn là 2, 0, 0. Hai kết quả kiểm tra hai yêu cầu khác nhau.](/images/lessons/sql-advanced-50-chapter-lab.svg)

## LEFT JOIN và COUNT

### Đếm đơn hoàn tất mà vẫn giữ mọi khách

Báo cáo đổi đơn vị từ một dòng mỗi đơn sang một dòng mỗi khách. Có một khách chỉ có đơn nháp và một khách chưa từng đặt đơn. Hãy kiểm tra xem hai người đó xuất hiện như thế nào.

```sql
SELECT c.customer_id, COUNT(o.order_id) AS completed_count
FROM lab_customers AS c
LEFT JOIN lab_orders AS o
  ON o.customer_id = c.customer_id
 AND o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

Ba khách lần lượt có số đếm 2, 0, 0. Điều kiện trong `ON` chỉ cho đơn hoàn tất ghép vào. Với hai khách còn lại, dòng bên phải có mã đơn `NULL` và `COUNT(o.order_id)` đếm 0. Thử đổi đơn 103 thành hoàn tất rồi chạy lại báo cáo. Khi chỉ khách 2 tăng từ 0 lên 1, bạn đã kiểm tra được cả việc đếm đúng trạng thái lẫn việc giữ đủ khách.

**Kết quả cần đọc lại**

| customer_id | completed_count |
| --- | --- |
| 1 | 2 |
| 2 | 0 |
| 3 | 0 |

## ON CONFLICT và kiểm tra từ nguồn đến báo cáo

### Kiểm tra riêng lần ghi và số đếm cuối

Lập bảng kiểm thử trước khi chạy. Sau lần nhập đầu, đếm ba dòng đã ghi và đọc đủ mã 101, 102, 103. Sau lần thử lại, xác nhận `RETURNING` rỗng và `COUNT(*)` ở bảng đơn vẫn là 3. Nếu bảng có hơn ba dòng, sai lệch nằm ở khóa hoặc cách xác định mã nguồn. Nếu đủ ba đơn nhưng báo cáo không đúng, chuyển sang xem điều kiện trạng thái, kiểu `JOIN` và phép đếm.

Trước `GROUP BY`, có hai dòng cho khách 1 với mã 101 và 102, cộng một dòng trống phía đơn cho mỗi khách 2 và 3. Nếu chuyển o.status = 'completed' xuống `WHERE`, hai khách sau biến mất. Nếu giữ ON nhưng dùng `COUNT(*)`, họ có số 1 giả. Đổi trạng thái 103 xong, chỉ khách 2 tăng thêm một. Đây là cách tách lỗi mất khách khỏi lỗi đếm đơn.

## Thực hành tổng hợp tự chọn

### Báo cáo doanh thu từng khách theo tháng

Đội kinh doanh muốn biết doanh thu tháng 2 của từng khách tăng hay giảm bao nhiêu so với tháng 1. Báo cáo cần đủ cả ba khách trong cả hai tháng. Chỉ đơn hoàn tất tạo doanh thu. Tháng không có đơn hoàn tất có doanh thu 0. Tháng đầu trả `NULL` cho chênh lệch vì báo cáo chưa có tháng để so sánh.

Chạy phần chuẩn bị sau trong cùng phiên với các bảng tạm ở trên. Lệnh đầu đưa đơn 103 về trạng thái ban đầu, phòng trường hợp bạn đã đổi nó ở bước kiểm tra.

```sql
UPDATE lab_orders SET status = 'draft' WHERE order_id = 103;
INSERT INTO lab_orders VALUES (104, 2, 'completed');

CREATE TEMP TABLE lab_order_values (
  order_id integer PRIMARY KEY REFERENCES lab_orders (order_id),
  ordered_on date NOT NULL,
  amount numeric(10, 2) NOT NULL
);
INSERT INTO lab_order_values VALUES
  (101, DATE '2026-01-31', 40),
  (102, DATE '2026-02-10', 80),
  (103, DATE '2026-02-11', 999),
  (104, DATE '2026-02-12', 20);
```

Viết hai CTE trước. Từ bảng đơn và bảng số tiền, dùng `JOIN` theo mã đơn rồi lọc đơn hoàn tất và `SUM` theo khách, theo tháng. CTE đó có ba dòng. Trong CTE còn lại, tạo sáu cặp khách–tháng bằng `CROSS JOIN`. Ghép doanh thu vào lịch bằng `LEFT JOIN` trên cả khách lẫn tháng và dùng `COALESCE` cho các ô trống. Sau đó dùng `LAG` theo từng khách để lấy doanh thu tháng ngay trước. Sắp kết quả theo tháng rồi theo mã khách.

| month_start | customer_id | completed_revenue | revenue_change |
| --- | ---: | ---: | ---: |
| 2026-01-01 | 1 | 40.00 | NULL |
| 2026-01-01 | 2 | 0.00 | NULL |
| 2026-01-01 | 3 | 0.00 | NULL |
| 2026-02-01 | 1 | 80.00 | 40.00 |
| 2026-02-01 | 2 | 20.00 | 20.00 |
| 2026-02-01 | 3 | 0.00 | 0.00 |

Kiểm tra khách 2 trước. Dòng tháng 1 có doanh thu 0, nên tháng 2 tăng 20. Nếu tính `LAG` trước khi điền tháng trống, chênh lệch tháng 2 của khách này sẽ là `NULL`. Đơn 103 có giá trị 999 và còn nháp, nên tự nó không đóng góp vào doanh thu. Thử chuyển riêng đơn 103 thành hoàn tất. Dòng tháng 2 của khách 2 sẽ thành 1.019,00 ở cả doanh thu lẫn chênh lệch, còn năm dòng kia giữ nguyên.
