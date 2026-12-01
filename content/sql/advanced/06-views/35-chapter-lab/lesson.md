---
schema_version: 1
id: sql-advanced-chapter-lab-35
title: "Dựng view báo cáo đơn hoàn tất"
description: "Đếm đơn hoàn tất cho mọi khách và kiểm tra thay đổi đi qua view."
order: 4
estimated_minutes: 10
time_breakdown:
  reading: 3
  practice: 7
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-35
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-34
status: published
---

# Dựng view báo cáo đơn hoàn tất

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Một báo cáo cần hiện mọi khách, kể cả khách chưa mua. Nếu hai báo cáo tự viết lại điều kiện nhận diện đơn hoàn tất, một nơi có thể đếm đơn nháp mà nơi kia bỏ qua. Ta sẽ lưu quy tắc ấy trong một view và cho hai báo cáo cùng đọc từ đó.

## CREATE VIEW

### Giữ một dòng cho mỗi khách

Khách 1 có một đơn hoàn tất, còn khách 2 có một đơn nháp. Trước khi chạy, hãy dự đoán mỗi khách sẽ có bao nhiêu đơn trong kết quả và xem điều kiện trạng thái nằm ở đâu.

```sql
CREATE TEMP TABLE lab_customers (customer_id int PRIMARY KEY);
CREATE TEMP TABLE lab_orders (
  order_id int PRIMARY KEY, customer_id int, status text
);
INSERT INTO lab_customers VALUES (1), (2);
INSERT INTO lab_orders VALUES (101, 1, 'completed'), (102, 2, 'draft');

CREATE TEMP VIEW lab_completed_orders AS
SELECT order_id, customer_id
FROM lab_orders
WHERE status = 'completed';

SELECT c.customer_id, COUNT(o.order_id) AS completed_count
FROM lab_customers AS c
LEFT JOIN lab_completed_orders AS o USING (customer_id)
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

Khách 1 có kết quả 1. Với khách 2, `LEFT JOIN` vẫn giữ dòng bên khách và điền `NULL` vào mã đơn. `COUNT(o.order_id)` bỏ qua giá trị đó nên kết quả là 0.

![Khách 2 có một dòng được giữ với mã đơn NULL trước khi đơn 102 hoàn tất.](/images/lessons/sql-advanced-35-chapter-lab.svg)

Đổi đơn 102 sang `completed` bằng câu lệnh bên dưới, rồi chạy lại đúng câu `SELECT` cuối. Kết quả của khách 2 tăng lên 1 vì view thường đọc dữ liệu nguồn khi được truy vấn. Một báo cáo khác có thể lấy danh sách mã đơn từ view đó và sẽ thấy đơn 102 ngay lúc này.

```sql
UPDATE lab_orders SET status = 'completed' WHERE order_id = 102;
```

**Kết quả lần đọc đầu trước khi đổi trạng thái đơn 102**

| customer_id | completed_count |
| --- | --- |
| 1 | 1 |
| 2 | 0 |

## LEFT JOIN và COUNT

### Kiểm tra khách có số đếm 0

Tạm bỏ `GROUP BY` và nhìn bảng ghép. Viết hai dòng (1, 101) và (2, `NULL`). `COUNT(*)` đếm dòng được giữ của khách 2 thành 1. `COUNT`(o.`order_id`) mới bỏ qua `NULL` và trả 0. Nếu thêm `WHERE` o.`order_id` IS `NOT NULL`, khách 2 biến mất khỏi báo cáo. Do đó phải giữ được dòng khách và chọn cách đếm phù hợp ở bước tổng hợp.

Sau `UPDATE`, chạy lại câu đọc view một mình để thấy 102. Rồi chạy báo cáo để kiểm tra chỉ số của khách 2 đổi 0 thành 1, còn khách 1 vẫn là 1. Nếu kết quả sai, phép đọc view cho biết lỗi ở quy tắc chọn đơn hay ở phép ghép và gom khách.
