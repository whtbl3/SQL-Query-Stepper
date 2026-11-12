---
schema_version: 1
id: sql-intermediate-value-offset-window
title: Value / Offset Functions
description: 'Bài 13: LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE.'
order: 4
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- orders
columns_used:
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - ordered_at
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-aggregate-window
status: published
---

# Bài 13. Value / Offset Functions — Lấy giá trị từ dòng khác

Ở hai bài trước, ta đánh số, xếp hạng và tổng hợp nhiều dòng. Nhưng đôi khi ta muốn so sánh **giá trị của dòng hiện tại với dòng trước hoặc sau**, hay đọc giá đầu tiên/cuối cùng trong một nhóm. Đó là mục đích của LAG, LEAD, FIRST_VALUE, LAST_VALUE và NTH_VALUE.

## 1. LAG — Dòng đứng trước

Năm sản phẩm đầu có các giá lần lượt 75, 30, 40, 50, 10 USD. Sắp theo product_id, ta lấy giá của dòng trước:

```sql runnable
SELECT product_id, unit_price,
       LAG(unit_price) OVER (ORDER BY product_id) AS previous_price,
       unit_price - LAG(unit_price) OVER (ORDER BY product_id) AS difference
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | previous_price | difference |
|---:|---:|---:|---:|
| 1 | 75.00 | NULL | NULL |
| 2 | 30.00 | 75.00 | -45.00 |
| 3 | 40.00 | 30.00 | 10.00 |
| 4 | 50.00 | 40.00 | 10.00 |
| 5 | 10.00 | 50.00 | -40.00 |

LAG lấy dòng **trước trong thứ tự Window**, không phải sản phẩm có giá thấp hơn hoặc thời điểm trước một ngày. Dòng đầu không có dòng trước, kết quả NULL.

## 2. LEAD — Dòng đứng sau

```sql runnable
SELECT product_id, unit_price,
       LEAD(unit_price) OVER (ORDER BY product_id) AS next_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | next_price |
|---:|---:|
| 1 | 30.00 |
| 2 | 40.00 |
| 3 | 50.00 |
| 4 | 10.00 |
| 5 | NULL |

LEAD tương tự LAG nhưng lấy về phía **sau**. Dòng cuối không có giá trị kế tiếp nên nhận NULL.

## 3. Offset và giá trị mặc định

Cú pháp `LAG(value, offset, default)` dùng offset mặc định 1; có thể lấy hai dòng trước bằng `LAG(unit_price, 2)`. Default chỉ được dùng nếu dòng ở vị trí cần lấy **không tồn tại**, không thay thế giá trị NULL nằm trong dòng có thật.

```sql runnable
SELECT product_id,
       LAG(unit_price, 2, 0) OVER (ORDER BY product_id) AS price_two_before
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | price_two_before |
|---:|---:|
| 1 | 0.00 |
| 2 | 0.00 |
| 3 | 75.00 |
| 4 | 30.00 |
| 5 | 40.00 |

Ở đây 0 là **giá trị thay thế để minh họa**, không chứng minh giá trước đó thực sự bằng 0.

## 4. PARTITION BY — So sánh trong từng nhóm

```sql runnable
SELECT order_id, status,
       LAG(order_id) OVER (
           PARTITION BY status ORDER BY order_id
       ) AS previous_in_status
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | previous_in_status |
|---:|---|---:|
| 1 | completed | NULL |
| 2 | completed | 1 |
| 3 | completed | 2 |
| 4 | shipped | NULL |
| 5 | placed | NULL |

LAG không vượt sang partition khác. Khi so sánh thời gian giữa các đơn, hãy ORDER BY `ordered_at, order_id` thay vì mặc định theo mã nếu yêu cầu nghiệp vụ dựa trên thời điểm.

## 5. FIRST_VALUE và LAST_VALUE

```sql runnable
SELECT product_id, unit_price,
       FIRST_VALUE(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS first_price,
       LAST_VALUE(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS last_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | first_price | last_price |
|---:|---:|---:|
| 1 | 75.00 | 10.00 |
| 2 | 75.00 | 10.00 |
| 3 | 75.00 | 10.00 |
| 4 | 75.00 | 10.00 |
| 5 | 75.00 | 10.00 |

FIRST_VALUE/LAST_VALUE xem **đầu/cuối của Window Frame**, không đơn giản là đầu/cuối toàn partition. Đặc biệt, `LAST_VALUE(unit_price) OVER (ORDER BY product_id)` có thể trả về chính giá của dòng hiện tại do **frame mặc định** thường kết thúc ở dòng hiện tại và các dòng đồng hạng. Phải xác định frame tường minh khi muốn giá trị cuối toàn partition.

## 6. NTH_VALUE — Vị trí thứ N trong frame

```sql runnable
SELECT product_id, unit_price,
       NTH_VALUE(unit_price, 3) OVER (
           ORDER BY unit_price DESC, product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

Sản phẩm sắp giá 75, 50, 40, 30, 10. Giá ở **vị trí thứ 3** là 40, nên `third_price = 40.00` ở mọi dòng. NTH_VALUE đánh số vị trí từ 1; nếu frame không đủ N dòng sẽ trả về NULL.

## 7. Các điểm cần nhớ

LAG/LEAD dựa trên vị trí dòng trong partition và ORDER BY, **không bị Window Frame giới hạn** theo cách của FIRST/LAST/NTH_VALUE. PostgreSQL 16 chưa hỗ trợ tùy chọn `IGNORE NULLS` cho nhóm hàm này; khi giá trị đầu vào là NULL, không nên mặc định hàm tự bỏ qua nó.

## Kết luận

Value/Offset Functions giúp truy xuất dòng trước, sau, đầu, cuối hay vị trí thứ N. Kết quả chỉ có ý nghĩa khi xác định đúng thứ tự, partition và frame.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
