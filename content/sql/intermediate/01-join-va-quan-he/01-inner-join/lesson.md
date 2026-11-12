---
schema_version: 1
id: sql-intermediate-inner-join
title: INNER JOIN — Kết hợp dữ liệu từ hai bảng
description: 'Bài 01: INNER JOIN, khóa liên kết, alias và quan hệ một-nhiều.'
order: 1
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- customers
columns_used:
  orders:
  - order_id
  - customer_id
  - status
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-basic-thuc-hanh-tong-hop
status: published
---

# Bài 01. INNER JOIN — Kết hợp dữ liệu từ hai bảng

Trong SQL Basic, bạn đã truy vấn từng bảng riêng lẻ và tìm hiểu Primary Key, Foreign Key, các quan hệ một–một, một–nhiều và nhiều–nhiều. Bây giờ chúng ta sử dụng chính những mối quan hệ đó để lấy thông tin từ **nhiều bảng trong cùng một truy vấn**.

Người quản lý Chalkline Store muốn xem mã đơn hàng, trạng thái đơn và tên người đặt. Bảng `orders` có đơn hàng, còn `customers` có tên khách hàng. Cột `customer_id` liên kết chúng.

## 1. Khóa chính và khóa ngoại là cầu nối

| Bảng | Khóa | Vai trò |
|---|---|---|
| `customers` | `customer_id` (PK) | Định danh duy nhất khách hàng |
| `orders` | `customer_id` (FK) | Cho biết đơn thuộc khách hàng nào |

Ví dụ, `orders.order_id=1` gắn với `customer_id=2`; `customers.customer_id=2` có tên `Alex Rivers`. Đơn số 7 lại có `customer_id=NULL` vì đây là khách vãng lai.

## 2. Viết INNER JOIN đầu tiên

```sql runnable
SELECT o.order_id, c.name AS customer_name, o.status
FROM orders AS o
INNER JOIN customers AS c
    ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 2, 3, 7)
ORDER BY o.order_id;
```

| order_id | customer_name | status |
|---:|---|---|
| 1 | Alex Rivers | completed |
| 2 | `  ALEX RIVERS  ` | completed |
| 3 | Customer 4 | completed |

Đơn số 7 không xuất hiện vì điều kiện ON không tìm được khách hàng tương ứng. **INNER JOIN chỉ giữ những cặp dòng khớp điều kiện liên kết**. `o` và `c` là bí danh để viết ngắn và chỉ rõ cột nào thuộc bảng nào.

## 3. ON và WHERE có nhiệm vụ riêng

`ON o.customer_id = c.customer_id` quy định cách ghép hai bảng. `WHERE o.status = 'completed'` lọc những dòng sau khi chúng được kết hợp theo yêu cầu. Khi học OUTER JOIN, vị trí đặt điều kiện còn ảnh hưởng đến những dòng không khớp được giữ lại.

```sql runnable
SELECT o.order_id, c.customer_id, c.name
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id BETWEEN 1 AND 3
ORDER BY o.order_id;
```

| order_id | customer_id | name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 2 | 3 | `  ALEX RIVERS  ` |
| 3 | 4 | Customer 4 |

Hai bảng đều có `customer_id`; hãy dùng `o.customer_id` hoặc `c.customer_id` thay vì viết mơ hồ `customer_id` trong SELECT.

## 4. Cardinality và grain của kết quả

Một khách hàng có thể đặt nhiều đơn hàng: quan hệ **một–nhiều (1–N)**. Vì thế, JOIN có thể trả về nhiều dòng cho cùng một khách hàng. Điều này đúng, không phải dữ liệu bị trùng: một dòng kết quả đang đại diện cho **một đơn hàng có liên kết khách hàng**.

Khi đọc JOIN, hãy hỏi: mỗi dòng đại diện cho khách hàng, đơn hàng hay dòng sản phẩm? Câu trả lời được gọi là **grain**. Nó rất quan trọng trước khi dùng COUNT và SUM.

## 5. Không JOIN bằng tên hiển thị

Trong Chalkline Store có hai khách hàng cùng tên Alex Rivers nhưng khóa khác nhau. Tên không phải định danh duy nhất. Nếu ghép bằng `name`, kết quả có thể sai. Quan hệ dữ liệu được xác lập qua khóa, không dựa vào việc hai chuỗi nhìn có vẻ giống nhau.

## Kết luận

INNER JOIN kết hợp các dòng theo điều kiện ON và chỉ giữ các cặp khớp. Hãy dùng đúng PK/FK, đặt bí danh, xác định cardinality và grain. Ở bài tiếp theo, chúng ta sẽ giữ lại cả những dòng không có bản ghi liên quan bằng LEFT JOIN.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
