---
schema_version: 1
id: sql-basic-cau-select-hoan-chinh
title: SELECT hoàn chỉnh và thứ tự xử lý logic
description: 'Bài 17: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT.'
order: 2
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
columns_used:
  orders:
  - order_id
  - status
  products:
  - product_id
  - unit_price
  - stock_quantity
replaces_legacy_id: basic-45
supersedes_pilot_ids: []
prerequisites:
- sql-basic-case-when
status: published
---

# Bài 17. Câu SELECT hoàn chỉnh và thứ tự xử lý logic

Từ đầu khóa Basic, chúng ta đã học SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, DISTINCT và LIMIT. Khi nhiều thành phần xuất hiện cùng một truy vấn, cách hiểu **thứ tự xử lý logic** giúp ta sửa lỗi và đọc báo cáo chính xác hơn.

## 1. Một truy vấn nhiều thành phần

Giả sử cần hai trạng thái có số đơn lớn nhất, nhưng chỉ xét những trạng thái khác draft và có ít nhất 27 đơn.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status
LIMIT 2;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Bảng `orders` có 120 đơn, gồm completed 36, placed 30, shipped 27, cancelled 26, draft 1. Điều kiện WHERE loại một đơn draft trước khi nhóm. HAVING loại nhóm cancelled vì số lượng nhỏ hơn 27. ORDER BY xếp completed, placed, shipped; LIMIT chỉ lấy hai dòng đầu.

## 2. Thứ tự viết và xử lý logic

| Thứ tự viết | Thứ tự xử lý logic |
|---|---|
| SELECT | FROM |
| FROM | WHERE |
| WHERE | GROUP BY |
| GROUP BY | HAVING |
| HAVING | SELECT |
| ORDER BY | DISTINCT (nếu có) |
| LIMIT / OFFSET | ORDER BY → LIMIT / OFFSET |

Đây là mô hình **logic** giúp hiểu câu SQL, không phải khẳng định PostgreSQL thực thi từng thao tác vật lý theo đúng trình tự. Bộ tối ưu có thể chọn kế hoạch khác nhưng vẫn phải giữ ý nghĩa kết quả.

## 3. WHERE khác HAVING như thế nào?

`WHERE status <> 'draft'` lọc **dòng đơn hàng** trước GROUP BY. Sau đó `GROUP BY status` tạo mỗi nhóm trạng thái một dòng tổng hợp. `HAVING COUNT(*) >= 27` chỉ giữ **những nhóm** đủ lớn.

Đừng viết `WHERE COUNT(*) >= 27` trong cùng cấp truy vấn: WHERE không dùng để lọc kết quả tổng hợp theo cách đó.

## 4. Bí danh SELECT và ORDER BY

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY order_count DESC, status
LIMIT 3;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

PostgreSQL cho phép `ORDER BY order_count` dùng bí danh của biểu thức SELECT. Nhưng không nên sử dụng bí danh đó trong WHERE hoặc HAVING của cùng cấp: hãy dùng lại biểu thức, chẳng hạn `HAVING COUNT(*) >= 27`.

## 5. Không phải truy vấn nào cũng cần GROUP BY

Nếu chỉ muốn xếp ba sản phẩm có giá trị tồn kho cao nhất trong năm sản phẩm đầu, ta tính trực tiếp trên từng dòng:

```sql runnable
SELECT
    product_id,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY inventory_value DESC, product_id
LIMIT 3;
```

| product_id | inventory_value |
|---:|---:|
| 1 | 7575.00 |
| 4 | 5200.00 |
| 3 | 4120.00 |

Ở đây không có nhóm nhiều dòng, nên GROUP BY không cần thiết. Trước khi chọn mệnh đề SQL, hãy hỏi: đầu ra là từng sản phẩm, từng đơn hàng hay một nhóm?

## 6. Tự kiểm tra truy vấn dài

Đọc câu hỏi theo trình tự: nguồn dữ liệu nào; lọc những dòng nào; cần nhóm theo đâu; cần lọc nhóm không; đầu ra những cột gì; sắp xếp theo gì; giới hạn bao nhiêu dòng. Khi từng bước có nhiệm vụ rõ ràng, việc viết SQL dài dễ kiểm soát hơn.

## Kết luận

Một câu SELECT hoàn chỉnh là sự phối hợp của nhiều thành phần, mỗi phần có vai trò riêng. Nhớ phân biệt thứ tự **viết** với thứ tự **xử lý logic**, và phân biệt WHERE trên dòng với HAVING trên nhóm.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
