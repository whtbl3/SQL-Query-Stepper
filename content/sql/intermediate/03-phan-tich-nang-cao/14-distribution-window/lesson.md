---
schema_version: 1
id: sql-intermediate-distribution-window
title: Distribution Functions
description: 'Bài 14: NTILE, PERCENT_RANK, CUME_DIST, xử lý đồng hạng.'
order: 5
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
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-value-offset-window
status: published
---

# Bài 14. Distribution Functions — Phân tích phân phối

ROW_NUMBER và RANK cho biết thứ tự hoặc hạng của mỗi dòng. Nhưng người quản lý có thể muốn chia sản phẩm thành bốn nhóm gần bằng nhau hoặc biết một giá trị đang ở **vị trí tương đối** nào trong tập dữ liệu. Ta sử dụng NTILE, PERCENT_RANK và CUME_DIST.

**Lưu ý môi trường học:** Các hàm này có trong PostgreSQL 16 nhưng chưa nằm trong allowlist SQL runner của bản Chalkline được bàn giao. Các câu SQL trong bài là **ví dụ lý thuyết để đọc**, không gắn nút Chạy SQL. Practice sẽ dùng bài chọn/ghép hoặc những Window Functions đã được runner hỗ trợ.

## 1. Tập sản phẩm theo giá giảm dần

| Vị trí | product_id | unit_price |
|---:|---:|---:|
| 1 | 1 | 75.00 |
| 2 | 4 | 50.00 |
| 3 | 3 | 40.00 |
| 4 | 2 | 30.00 |
| 5 | 5 | 10.00 |

Năm giá trị đều khác nhau. Tập này giúp chúng ta nhìn rõ cách mỗi hàm phân phối hoạt động.

## 2. NTILE(n) — Chia số dòng thành các nhóm

```sql
SELECT product_id, unit_price,
       NTILE(4) OVER (ORDER BY unit_price DESC, product_id) AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---:|
| 1 | 75.00 | 1 |
| 4 | 50.00 | 1 |
| 3 | 40.00 | 2 |
| 2 | 30.00 | 3 |
| 5 | 10.00 | 4 |

Có năm dòng chia vào bốn nhóm: nhóm 1 có hai dòng, ba nhóm sau mỗi nhóm một dòng. NTILE chia **số dòng gần bằng nhau**, không chia khoảng giá bằng nhau. Khi 103 dòng chia bốn nhóm, kích thước có thể là 26, 26, 26, 25.

## 3. PERCENT_RANK — Vị trí tương đối của hạng

```sql
SELECT product_id, unit_price,
       ROUND((PERCENT_RANK() OVER (ORDER BY unit_price DESC))::numeric,2) AS percent_rank
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| unit_price | percent_rank |
|---:|---:|
| 75.00 | 0.00 |
| 50.00 | 0.25 |
| 40.00 | 0.50 |
| 30.00 | 0.75 |
| 10.00 | 1.00 |

Trong partition có N>1, công thức là `(RANK - 1)/(N - 1)`. Giá cao nhất nhận 0 vì được xếp **đầu danh sách theo DESC**, không có nghĩa nó là giá thấp nhất.

## 4. CUME_DIST — Tỷ lệ tích lũy

```sql
SELECT product_id, unit_price,
       ROUND((CUME_DIST() OVER (ORDER BY unit_price DESC))::numeric,2) AS cume_dist
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| unit_price | cume_dist |
|---:|---:|
| 75.00 | 0.20 |
| 50.00 | 0.40 |
| 40.00 | 0.60 |
| 30.00 | 0.80 |
| 10.00 | 1.00 |

Với DESC, CUME_DIST cho tỷ lệ dòng có giá **lớn hơn hoặc bằng** giá của dòng hiện tại (gồm những dòng đồng hạng), trên tổng N dòng. CUME_DIST của dòng cuối luôn bằng 1.

## 5. Peer rows — Khi hai sản phẩm bằng giá

Nếu giá là 75, 50, 50, 30, 10, hai dòng giá 50 có cùng RANK=2, PERCENT_RANK=0.25 và CUME_DIST=0.60. Nhưng NTILE(4) có thể đặt hai dòng giá 50 vào **hai nhóm khác nhau** để giữ số dòng các nhóm gần nhau. Nếu yêu cầu là nhóm các giá trị bằng nhau cùng một nhóm, NTILE không nhất thiết phù hợp.

## 6. PARTITION BY và trường hợp chỉ một dòng

Các hàm có thể chia nhóm theo status hoặc category trước khi phân phối. Mỗi partition được tính độc lập. Nếu partition chỉ có một dòng, PostgreSQL cho `PERCENT_RANK() = 0`, `CUME_DIST() = 1`; NTILE(4) cho nhóm 1.

## 7. Phân vị và NTILE khác nhau

NTILE(4) gán dòng vào bốn nhóm gần bằng về kích thước. Nó **không trực tiếp tính ngưỡng tứ phân vị thống kê** theo phương pháp nội suy. PostgreSQL còn có percentile_cont/percentile_disc dành cho những nhu cầu khác; không đưa vào bài thực hành khi runner chưa hỗ trợ.

## Kết luận

NTILE để phân nhóm dòng; PERCENT_RANK đo vị trí hạng tương đối; CUME_DIST đo tỷ lệ tích lũy. Luôn kiểm tra chiều ORDER BY và cách xử lý giá trị đồng hạng.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
