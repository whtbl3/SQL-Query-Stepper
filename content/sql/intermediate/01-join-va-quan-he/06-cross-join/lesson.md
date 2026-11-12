---
schema_version: 1
id: sql-intermediate-cross-join
title: CROSS JOIN — Tạo mọi tổ hợp
description: 'Bài 06: Tích Descartes, số dòng N × M và tổ hợp không phải quan hệ thực.'
order: 6
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- stores
- products
columns_used:
  stores:
  - store_id
  - name
  products:
  - product_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-self-join
status: published
---

# Bài 06. CROSS JOIN — Tạo tất cả tổ hợp

Khác với JOIN theo khóa, CROSS JOIN **không tìm bản ghi có sẵn quan hệ**. Nó tạo mọi cặp giữa hai tập dữ liệu. Ví dụ, quản lý muốn xem danh sách các cặp cửa hàng–sản phẩm có thể có khi lập kế hoạch phân phối.

## 1. Tạo các tổ hợp từ hai tập

Hai cửa hàng đầu có tên North Store và East Store, hai sản phẩm đầu là Product 1 và Product 2.

```sql runnable
SELECT s.store_id, s.name AS store_name,
       p.product_id, p.name AS product_name
FROM stores AS s
CROSS JOIN products AS p
WHERE s.store_id IN (1, 2)
  AND p.product_id IN (1, 2)
ORDER BY s.store_id, p.product_id;
```

| store_id | store_name | product_id | product_name |
|---:|---|---:|---|
| 1 | North Store | 1 | Product 1 |
| 1 | North Store | 2 | Product 2 |
| 2 | East Store | 1 | Product 1 |
| 2 | East Store | 2 | Product 2 |

Có 2 cửa hàng và 2 sản phẩm nên tạo 2 × 2 = 4 dòng. CROSS JOIN không cần ON.

## 2. Công thức số dòng N × M

Chalkline Store có bốn cửa hàng và 30 sản phẩm. CROSS JOIN toàn bộ hai bảng tạo 120 tổ hợp:

```sql runnable
SELECT COUNT(*) AS combination_count
FROM stores AS s CROSS JOIN products AS p;
```

| combination_count |
|---:|
| 120 |

Nếu một bảng có 1.000 dòng, bảng còn lại có 1.000 dòng, kết quả tạo 1.000.000 dòng **trước khi lọc**. Vì vậy hãy ước lượng quy mô trước khi sử dụng CROSS JOIN.

## 3. Tổ hợp khác quan hệ có thật

Một dòng `North Store – Product 1` tạo bởi CROSS JOIN chỉ có nghĩa là tổ hợp được liệt kê, **không chứng minh** cửa hàng đó có sản phẩm trong kho hoặc đã bán sản phẩm. Để phân tích quan hệ có thật, cần bảng chứa mối quan hệ và JOIN theo khóa phù hợp.

## 4. CROSS JOIN và INNER JOIN

```sql
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
```

Điều kiện ON chỉ ghép đơn với khách hàng có liên kết. Nếu thay bằng CROSS JOIN, mỗi đơn được kết hợp với mọi khách hàng, khiến kết quả không còn mô tả quan hệ đặt hàng.

## 5. Lỗi bỏ quên điều kiện JOIN

Cú pháp dấu phẩy `FROM stores s, products p` cũng tạo tích Descartes. Nếu vô tình liệt kê hai bảng nhưng không viết điều kiện ghép, số dòng có thể phình rất lớn. Dùng `CROSS JOIN` khi chủ ý tạo tổ hợp; dùng JOIN có ON khi khai thác quan hệ.

## 6. Phân biệt nhân dòng đúng và sai

Một đơn có ba dòng hàng nên JOIN orders–order_items tạo ba dòng là **đúng grain**. CROSS JOIN tạo mọi cặp, dù có liên kết thực hay không. Khi số dòng bất thường, hãy kiểm tra grain và điều kiện JOIN trước khi dùng DISTINCT.

## Kết luận

CROSS JOIN tạo mọi tổ hợp. Số dòng bằng tích số dòng của hai phía trước bước lọc ngoài; hãy dùng có chủ đích và không nhầm tổ hợp với giao dịch thực tế.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
