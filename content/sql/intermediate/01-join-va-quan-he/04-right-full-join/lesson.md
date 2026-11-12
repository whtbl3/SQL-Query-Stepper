---
schema_version: 1
id: sql-intermediate-right-full-join
title: RIGHT JOIN và FULL OUTER JOIN
description: 'Bài 04: Giữ dòng ở bên phải hoặc cả hai phía; phân biệt không khớp.'
order: 4
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- orders
- categories
- products
columns_used:
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - status
  categories:
  - category_id
  - name
  products:
  - product_id
  - category_id
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-join-nhieu-bang
status: published
---

# Bài 04. RIGHT JOIN và FULL OUTER JOIN

INNER JOIN chỉ giữ dòng khớp; LEFT JOIN giữ toàn bộ bên trái. Nếu muốn giữ bảng bên phải, dùng RIGHT JOIN. Nếu muốn giữ **cả hai phía**, dùng FULL OUTER JOIN.

## 1. RIGHT JOIN — Giữ mọi dòng bên phải

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM customers AS c
RIGHT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

`orders` nằm bên phải RIGHT JOIN, nên đơn 7 vẫn xuất hiện. Ta có thể đổi thứ tự bảng và viết tương đương `FROM orders o LEFT JOIN customers c`.

## 2. FULL OUTER JOIN và ba trường hợp

Để thấy đủ dòng chỉ bên trái, dòng khớp và dòng chỉ bên phải, ta tạo hai tập giá trị nhỏ ngay trong SELECT:

```sql runnable
SELECT a.id AS left_id, b.id AS right_id
FROM (VALUES (1), (2)) AS a(id)
FULL OUTER JOIN (VALUES (2), (3)) AS b(id)
    ON a.id = b.id
ORDER BY COALESCE(a.id, b.id);
```

| left_id | right_id |
|---:|---:|
| 1 | NULL |
| 2 | 2 |
| NULL | 3 |

Số 1 chỉ xuất hiện ở A. Số 2 ở cả hai phía. Số 3 chỉ có ở B. Đó là bản chất FULL OUTER JOIN.

## 3. Phân biệt bốn loại JOIN

| Loại | Dòng được giữ |
|---|---|
| INNER | Cặp dòng khớp điều kiện |
| LEFT | Các cặp khớp và dòng trái không khớp |
| RIGHT | Các cặp khớp và dòng phải không khớp |
| FULL | Các cặp khớp cùng dòng không khớp ở cả hai phía |

Đối với dữ liệu có khóa ngoại ràng buộc chặt, một số trường hợp không khớp có thể không xuất hiện; đây không phải lỗi của FULL JOIN.

## 4. Tìm danh mục không được gắn sản phẩm trực tiếp

```sql runnable
SELECT c.category_id, c.name
FROM categories AS c
LEFT JOIN products AS p ON p.category_id = c.category_id
WHERE p.product_id IS NULL
ORDER BY c.category_id;
```

Các danh mục cha như `Retail` hoặc `Home` có thể không được gắn sản phẩm **trực tiếp**, dù danh mục con của chúng có sản phẩm. Cần phân biệt không có sản phẩm trực tiếp và không có sản phẩm ở bất kỳ cấp con nào.

## 5. Cẩn thận khi lọc sau OUTER JOIN

Nếu viết `WHERE p.product_id = 1` sau FULL JOIN, những dòng không khớp có `p.product_id=NULL` sẽ bị loại. Hãy phân biệt điều kiện để **ghép** trong ON và điều kiện để **giữ kết quả cuối** trong WHERE.

## Kết luận

RIGHT JOIN và FULL OUTER JOIN mở rộng lựa chọn về những dòng được giữ. Kiểm tra ý nghĩa của NULL và vị trí điều kiện lọc để không vô tình làm mất những dòng muốn xem.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
