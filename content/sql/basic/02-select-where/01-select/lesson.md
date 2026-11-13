---
schema_version: 1
id: sql-pilot-select
title: SELECT — chọn cột
description: Chọn cột khách hàng trong dataset mẫu.
order: 1
estimated_minutes: 5
dataset_id: sales_orders_v1
tables_used: [customers, orders]
prerequisites: []
status: published
---
## Chọn dữ liệu cần xem

`SELECT` xác định các cột; `FROM` xác định bảng. Đây là **nội dung pilot** để kiểm thử kiến trúc.

<!-- dc:schema tables="customers,orders" -->

```sql runnable
SELECT customer_id, name FROM customers;
```

| Thành phần | Ý nghĩa |
| --- | --- |
| SELECT | Chọn cột |
| FROM | Chọn bảng |

> **Lưu ý:** Nút Chạy SQL dùng PostgreSQL ở chế độ chỉ đọc khi runner đã được cấu hình. Đây vẫn là bài pilot kiểm thử kiến trúc; chưa chấm tự động.

1. Đọc tên cột trong schema.
2. Chọn các cột bạn cần.

<!-- dc:exercise id="sql-ex-select" -->

## Kiểm tra nhanh

<!-- dc:quiz id="sql-quiz-select" -->
