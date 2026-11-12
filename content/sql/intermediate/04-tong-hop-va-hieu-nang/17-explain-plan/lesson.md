---
schema_version: 1
id: sql-intermediate-explain-plan
title: EXPLAIN và Execution Plan
description: 'Bài 17: Cost, actual rows, scan, join strategies và đo lường.'
order: 3
estimated_minutes: 50
time_breakdown:
  reading: 35
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
- customers
columns_used:
  orders:
  - order_id
  - customer_id
  - status
  products:
  - product_id
  - name
  - unit_price
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-index-sargable
status: published
---

# Bài 17. EXPLAIN — Đọc kế hoạch thực thi truy vấn

Viết SQL đúng mới là bước đầu. Khi một truy vấn chậm, chúng ta cần biết PostgreSQL **dự định xử lý** và **thực tế đã xử lý** thế nào. `EXPLAIN` là công cụ đọc kế hoạch thực thi (Execution Plan).

**Lưu ý:** Runner Chalkline chỉ đọc bằng SELECT và chưa xác nhận hỗ trợ EXPLAIN. Những câu EXPLAIN sau là ví dụ để học cách đọc, không gắn nút Chạy SQL.

## 1. Đọc một cây kế hoạch

```sql
EXPLAIN
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

Một kế hoạch minh họa có thể là:

> Aggregate → Seq Scan on orders → Filter: status = 'completed'

Nút Seq Scan đọc và lọc dòng của orders. Nút Aggregate nhận dòng phù hợp và đếm. Đây **không phải kế hoạch đo được trên database Chalkline**; PostgreSQL có thể chọn thao tác khác tùy trạng thái index và thống kê.

## 2. Cost, rows, width

Trong EXPLAIN thật, một nút có thể ghi `(cost=0.00..20.00 rows=120 width=16)`. Đây là ví dụ định dạng: cost là đơn vị **chi phí tương đối**, không phải mili giây; rows là số dòng ước tính; width là kích thước trung bình ước tính (byte). `cost` giúp optimizer so sánh các phương án chứ không trực tiếp cho thời gian chạy.

## 3. EXPLAIN ANALYZE thực thi truy vấn

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT product_id, name, unit_price
FROM products
WHERE unit_price >= 50;
```

`ANALYZE` thực sự thực thi SQL để thu thập actual rows, actual time và loops. Với UPDATE/DELETE, nó có thể **thay đổi dữ liệu thật**; vì vậy chỉ chạy trong môi trường an toàn/được cấp quyền và không áp dụng tùy tiện trên production.

## 4. Estimated vs Actual Rows

Giả sử planner dự đoán 10 dòng nhưng thật sự có 10.000 dòng. Sai lệch lớn có thể làm lựa chọn JOIN hoặc bộ nhớ chưa phù hợp. Nguyên nhân có thể từ thống kê cũ, phân phối lệch hoặc điều kiện có tương quan. Khi đọc kế hoạch, hãy tìm các nút có chênh lệch lớn, không chỉ nhìn tổng cost.

## 5. Các loại truy cập bảng

| Nút | Cách hiểu |
|---|---|
| Seq Scan | Đọc tuần tự bảng |
| Index Scan | Tìm qua index và có thể đọc bảng |
| Index Only Scan | Đọc dữ liệu chủ yếu từ index, còn phụ thuộc MVCC visibility |
| Bitmap Heap Scan | Tập hợp các vị trí dòng phù hợp để đọc bảng hiệu quả |

Seq Scan không tự động là chậm; nó có thể tối ưu cho bảng nhỏ hoặc khi lấy phần lớn dữ liệu.

## 6. Các thuật toán JOIN

**Nested Loop Join:** với mỗi dòng một phía, tìm các dòng khớp phía còn lại. **Hash Join:** dùng cấu trúc băm để tìm khóa khớp. **Merge Join:** kết hợp hai nguồn theo thứ tự khóa phù hợp. Đây là **thuật toán thực thi**, khác với INNER/LEFT/FULL JOIN là **ý nghĩa của kết quả**. Mỗi thuật toán có điều kiện phù hợp và chi phí khác nhau.

## 7. Sort, Aggregate, WindowAgg

Nút Sort liên quan sắp xếp; Aggregate và HashAggregate xử lý tổng hợp; WindowAgg xử lý ROW_NUMBER, LAG và những hàm OVER. Không nhất thiết truy vấn GROUP BY phải có Sort riêng, vì planner còn có HashAggregate hoặc nguồn dữ liệu sắp sẵn.

## 8. Quy trình phân tích truy vấn chậm

1. Kiểm tra kết quả và grain trước; sửa JOIN sai nếu có.
2. Xác định bảng và điều kiện chọn lọc.
3. Đọc EXPLAIN để hiểu phương án dự kiến.
4. Nếu môi trường cho phép, dùng EXPLAIN ANALYZE để đo actual rows/time/loops.
5. Tìm chênh lệch số dòng, scans tốn kém hoặc bước Sort/Aggregate lớn.
6. Đề xuất thay đổi truy vấn/index và **đo lại trong điều kiện có thể so sánh**.

## Kết luận

EXPLAIN giải thích kế hoạch; EXPLAIN ANALYZE thực thi và đo. Tối ưu dựa vào bằng chứng, không phải bắt mọi truy vấn phải hiện Index Scan hay Hash Join.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
