---
schema_version: 1
id: sql-advanced-chapter-lab-31
title: "So sánh hai kế hoạch thực thi"
description: "Kiểm tra kết quả tương đương rồi đối chiếu công việc trong hai kế hoạch."
order: 5
estimated_minutes: 12
time_breakdown:
  reading: 3
  practice: 9
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-31
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-30
status: published
---

# So sánh hai kế hoạch thực thi

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Báo cáo cần mỗi khách đã đặt đơn xuất hiện đúng một lần. So sánh JOIN kết hợp DISTINCT với EXISTS. Đầu tiên dự đoán kết quả, rồi mới xem số dòng trung gian trong kế hoạch.

## EXPLAIN ANALYZE

### Tìm các bước thực thi làm cùng một việc

Trong dữ liệu này khách 1 có hai đơn, khách 2 có một đơn, khách 3 chưa có đơn. Cả hai truy vấn phải trả mã 1 và 2.

```sql
CREATE TEMP TABLE lab_customers (id integer PRIMARY KEY);
CREATE TEMP TABLE lab_orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL);
INSERT INTO lab_customers VALUES (1), (2), (3);
INSERT INTO lab_orders VALUES (101, 1), (102, 1), (103, 2);
EXPLAIN (ANALYZE, BUFFERS)
SELECT DISTINCT c.id FROM lab_customers c JOIN lab_orders o ON o.customer_id = c.id;
EXPLAIN (ANALYZE, BUFFERS)
SELECT c.id FROM lab_customers c WHERE EXISTS (
    SELECT 1 FROM lab_orders o WHERE o.customer_id = c.id
);
```

Ở câu thứ nhất, hãy tìm bước tạo các cặp khách–đơn và bước khử trùng. Ở câu thứ hai, hãy xác định PostgreSQL chọn kiểm tra tồn tại ra sao. So số dòng ở từng nút thay vì kết luận nhanh chậm từ một lần đo trên ba bản ghi.

![JOIN tạo ba cặp rồi rút về hai khách. EXISTS chỉ cần xác nhận hai khách có đơn.](/images/lessons/sql-advanced-31-chapter-lab.svg)

**Kết quả hai SELECT khi đọc mã khách**

| customer_id |
| --- |
| 1 |
| 2 |

## EXPLAIN ANALYZE và cùng một kết quả

### Đọc hai truy vấn theo những gì mỗi dòng đại diện

Tách `SELECT` của câu đầu khỏi EXPLAIN rồi chạy một lần với và một lần bỏ `DISTINCT`. Với ba đơn, khi bỏ `DISTINCT` tập khách thu được là 1, 1, 2 theo thứ tự nào đó. Sau `DISTINCT` còn 1 và 2. Ở câu `EXISTS`, thử đọc bên ngoài theo từng khách và viết có hoặc không. Tập đích cũng có 1 và 2. Nếu bỏ điều kiện liên kết trong câu con, khách 3 lọt qua và hai truy vấn không còn tương đương.

Bây giờ so cây thực thi. Tìm số dòng ở nhánh đơn và phép xử lý bội số đầu ra. Planner có thể gộp trước hoặc chọn semi join, nên tên nút và thứ tự vật lý có thể khác với mạch đọc logic trên hình. Lặp phép đo khi có tập đủ lớn và xem buffers cùng số dòng. Với ví dụ ba đơn, kết quả rõ nhưng thời gian đo rất nhỏ và thay đổi dễ dàng.
