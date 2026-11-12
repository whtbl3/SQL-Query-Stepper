---
schema_version: 1
id: sql-basic-bai-moi
title: Tên bài mới
description: 'Bài 12: một câu mô tả; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 1
estimated_minutes: 30
time_breakdown:
  reading: 18
  practice: 8
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
columns_used:
  products:
  - product_id
  - name
  - unit_price
replaces_legacy_id: basic-05
supersedes_pilot_ids: []
prerequisites:
- sql-basic-group-by-having
status: draft
---

# Tên bài mới — một dòng nói bài học làm được gì

Một đoạn mở đầu: nối với bài trước, nêu câu hỏi bài này trả lời.

## 1. Ý chính đầu tiên

Giải thích bằng lời, rồi một ví dụ chạy được trên dữ liệu thật:

```sql runnable
SELECT product_id, unit_price, unit_price * 2 AS double_price
FROM products
WHERE product_id <= 3;
```

Một đoạn đọc kết quả: dòng nào, cột nào, vì sao.

<!-- dc:schema tables="products" -->

## 2. Ý chính thứ hai

> Ghi chú: một lưu ý hoặc lỗi hay gặp.

| Cách viết | Ý nghĩa |
| --- | --- |
| `unit_price * 2` | Một biểu thức trên cột |
| `AS double_price` | Đặt tên cho cột kết quả |

## Kết luận

- Điều thứ nhất cần nhớ.
- Điều thứ hai cần nhớ.
