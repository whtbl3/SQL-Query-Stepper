---
schema_version: 1
id: sql-advanced-chapter-lab-06
title: "Thiết kế dữ liệu cửa hàng"
description: "Chọn khóa cho khách, đơn và dòng hàng rồi kiểm tra số lượng."
order: 6
estimated_minutes: 12
time_breakdown:
  reading: 3
  practice: 9
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-06
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-05
status: published
---

# Thiết kế dữ liệu cửa hàng

Một khách có một đơn gồm hai dòng sản phẩm. Tạo các bảng sao cho sửa tên khách chỉ cần chạm một dòng, và cùng số dòng hàng có thể lặp ở những đơn khác nhau. Trước khi xem lời giải, hãy chỉ ra khóa của từng bảng.

## PRIMARY KEY và FOREIGN KEY

### Cho phép nhiều dòng hàng trong cùng một đơn

Tạo bảng cha trước để mỗi dòng con có một nơi tham chiếu. Đơn 101 dùng mã khách 1; hai dòng hàng được phân biệt bởi cặp mã đơn và số dòng. Chạy ví dụ trong một phiên PostgreSQL thử nghiệm.

```sql
CREATE TEMP TABLE lab_customers (customer_id integer PRIMARY KEY, name text NOT NULL);
CREATE TEMP TABLE lab_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES lab_customers(customer_id)
);
CREATE TEMP TABLE lab_items (
    order_id integer REFERENCES lab_orders(order_id),
    line_no integer,
    quantity integer NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, line_no)
);
INSERT INTO lab_customers VALUES (1, 'Alex');
INSERT INTO lab_orders VALUES (101, 1);
INSERT INTO lab_items VALUES (101, 1, 2), (101, 2, 1);
SELECT order_id, COUNT(*) AS item_lines, SUM(quantity) AS units
FROM lab_items GROUP BY order_id;
```

Kết quả là một đơn với 2 dòng hàng và 3 món. Thêm dòng số 1 cho đơn mới là hợp lệ. Thêm lại cặp (101, 1) vi phạm khóa ghép. Hãy tự giải thích vì sao UNIQUE trên mỗi line_no sẽ chặn cả trường hợp hợp lệ.

![Hai dòng đầu thuộc đơn 101. Đơn 102 vẫn được dùng số dòng 1 vì cả cặp khóa khác nhau.](/images/lessons/sql-advanced-06-chapter-lab.svg)

**Kết quả cần đọc lại**

| order_id | item_lines | units |
| --- | --- | --- |
| 101 | 2 | 3 |

## COUNT và SUM

### Đối chiếu kết quả rồi thử một đơn mới

Đọc kết quả sau đoạn tạo dữ liệu như một báo cáo có đúng một dòng mỗi đơn. `COUNT(*)` trả 2 vì bảng lab_items chứa hai dòng mang `order_id` 101. `SUM`(quantity) trả 3 vì dòng đầu mua hai món và dòng sau mua một. Hai con số cùng đúng. Nếu ai hỏi “đơn 101 có bao nhiêu sản phẩm?”, hãy xác nhận họ muốn số dòng sản phẩm hay số đơn vị bán trước khi chọn cột.

Tiếp tục trong cùng phiên bằng cách thêm đơn 102 cho khách 1 rồi thêm dòng số 1 cho đơn đó. Tập khóa lúc này có ba cặp khác nhau. Trước khi thử chèn lại dòng số 1 của đơn 101, dự đoán báo cáo sau lỗi sẽ có bao nhiêu dòng. Lần chèn sai bị từ chối, nên báo cáo vẫn có hai đơn đã ghi thành công và số đơn vị của 101 vẫn là 3. Dùng trường hợp hợp lệ và trường hợp vi phạm để kiểm tra khóa ghép đang bảo vệ đúng một dòng hàng.
