---
schema_version: 1
id: sql-intermediate-advanced-grouping
title: ROLLUP, CUBE và GROUPING SETS
description: 'Bài 15: Tổng phụ, tổng toàn bộ và nhiều chiều nhóm.'
order: 1
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
columns_used:
  orders:
  - order_id
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-distribution-window
status: published
---

# Bài 15. ROLLUP, CUBE và GROUPING SETS

GROUP BY thông thường chỉ tính một cấp nhóm. Nhưng người quản lý có thể cần báo cáo vừa có **chi tiết**, vừa có tổng theo từng kênh, từng trạng thái và tổng toàn bộ. PostgreSQL hỗ trợ ROLLUP, CUBE và GROUPING SETS cho mục tiêu này.

**Lưu ý:** Cú pháp GROUPING SETS/ROLLUP/CUBE/GROUPING chưa có trong allowlist SQL runner Chalkline được bàn giao. Ví dụ sau dùng để học cách đọc và hiểu SQL; Practice không bắt học viên chạy các hàm chưa được hỗ trợ.

## 1. Tập dữ liệu giao dịch minh họa

| channel | status | amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Store | completed | 80 |
| Store | completed | 20 |
| Store | cancelled | 30 |

Tập được mô tả bằng VALUES, không sửa database. Tổng giá trị các dòng là 280. Các trạng thái được dùng để minh họa phân nhóm, không đại diện doanh thu đã ghi nhận chính thức.

## 2. GROUP BY và ROLLUP

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount
FROM sales
GROUP BY ROLLUP(channel, status)
ORDER BY GROUPING(channel), channel, GROUPING(status), status;
```

| channel | status | total_amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Online | NULL | 150 |
| Store | cancelled | 30 |
| Store | completed | 100 |
| Store | NULL | 130 |
| NULL | NULL | 280 |

ROLLUP(channel,status) tạo cấp `(channel,status)`, tổng `(channel)` rồi tổng `()`. **Thứ tự cột trong ROLLUP** quyết định các cấp được sinh ra.

## 3. GROUPING() phân biệt NULL tổng hợp

`NULL` ở dòng Online/NULL nghĩa là cấp tổng của mọi trạng thái Online; nó không nhất thiết là dữ liệu gốc có status NULL. `GROUPING(channel,status)` trả về mã bit để xác định cột bị loại khỏi cấp nhóm: 0 cho chi tiết, 1 cho tổng theo channel, 3 cho tổng toàn bộ. Đây là cách an toàn hơn đoán ý nghĩa NULL từ ô hiển thị.

## 4. CUBE — Mọi tổ hợp chiều phân tích

```sql
GROUP BY CUBE(channel, status)
```

Ngoài các cấp của ROLLUP, CUBE còn tạo tổng theo riêng status. Trong ví dụ: completed = 200, placed = 50, cancelled = 30, cùng tổng mọi dòng 280. Với hai chiều có bốn grouping sets: `(channel,status)`, `(channel)`, `(status)`, `()`; với n chiều có 2^n tổ hợp (trước khi xét dữ liệu).

## 5. GROUPING SETS — Chọn cấp mình cần

```sql
GROUP BY GROUPING SETS ((channel), (status), ())
```

Chỉ tính tổng theo kênh, tổng theo trạng thái và tổng toàn bộ; không cần dòng chi tiết `(channel,status)`. Nó phù hợp khi không muốn toàn bộ tổ hợp mà CUBE tạo ra.

## 6. ROLLUP một chiều trên dataset thật

```sql
SELECT CASE WHEN GROUPING(status)=1 THEN 'Tất cả trạng thái'
            ELSE status END AS status_label,
       COUNT(*) AS order_count
FROM orders
GROUP BY ROLLUP(status)
ORDER BY GROUPING(status), status;
```

Kết quả gồm cancelled 26, completed 36, draft 1, placed 30, shipped 27 và dòng tổng tất cả trạng thái = 120.

## 7. Chọn công cụ phù hợp

GROUP BY thường cho một cấp nhóm; ROLLUP cho các cấp phân cấp; CUBE cho mọi tổ hợp; GROUPING SETS cho các cấp chỉ định. Không cần dùng cấu trúc phức tạp nếu báo cáo chỉ cần đếm theo status.

## Kết luận

ROLLUP, CUBE và GROUPING SETS mở rộng GROUP BY để tạo nhiều cấp tổng hợp. GROUPING() giúp nhận diện những dòng tổng phụ/tổng toàn bộ. Nội dung này là lý thuyết PostgreSQL chuẩn, chờ hỗ trợ runner trước khi trở thành SQL Coding bắt buộc.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
