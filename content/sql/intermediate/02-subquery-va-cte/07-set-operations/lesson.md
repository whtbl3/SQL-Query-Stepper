---
schema_version: 1
id: sql-intermediate-set-operations
title: UNION, INTERSECT và EXCEPT
description: 'Bài 07: Kết hợp các tập kết quả SELECT và xử lý dòng trùng.'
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
  - status
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cross-join
status: published
---

# Bài 07. UNION, INTERSECT và EXCEPT

JOIN kết hợp **các cột** của những dòng có quan hệ. Nhưng đôi khi ta đã có hai kết quả SELECT và muốn gộp dòng, tìm điểm chung hoặc tìm phần khác nhau. Đó là nhiệm vụ của **phép toán tập hợp**.

## 1. Hai nhóm trạng thái để so sánh

Nhóm A gồm trạng thái của đơn 1 và 4: `completed`, `shipped`. Nhóm B gồm trạng thái của đơn 4 và 5: `shipped`, `placed`.

| Nhóm A | Nhóm B |
|---|---|
| completed | shipped |
| shipped | placed |

## 2. UNION và UNION ALL

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
UNION
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |
| placed |
| shipped |

`UNION` gộp hai tập kết quả và **loại dòng trùng**. Nếu dùng `UNION ALL`, `shipped` xuất hiện hai lần: một lần từ A, một lần từ B. UNION ALL giữ đủ các dòng và tránh bước loại trùng không cần thiết khi bài toán yêu cầu bảo toàn chúng.

## 3. INTERSECT — phần giao

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
INTERSECT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| shipped |

Chỉ `shipped` có ở cả A và B. Mặc định INTERSECT loại các dòng trùng trong kết quả.

## 4. EXCEPT — phần khác biệt

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
EXCEPT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |

`A EXCEPT B` khác `B EXCEPT A`. Nếu đổi hai truy vấn, kết quả là `placed`. Hãy luôn xác định rõ phía nào là tập nguồn và phía nào là tập cần loại trừ.

## 5. Quy tắc về cột và kiểu dữ liệu

Các SELECT được ghép phải có **cùng số cột** và các kiểu ở cùng vị trí phải tương thích. SQL ghép cột **theo vị trí**, không tự ghép theo tên hay ý nghĩa. Hai SELECT `(customer_id, name)` có thể UNION; nhưng SELECT hai cột với SELECT một cột không hợp lệ.

## 6. NULL và thứ tự kết quả

UNION, INTERSECT, EXCEPT mặc định xét các dòng trùng theo quy tắc tập hợp, kể cả các dòng tương ứng có NULL. Kết quả không có thứ tự mặc định. Dùng `ORDER BY` ở cuối nếu muốn thứ tự ổn định, và thêm dấu ngoặc khi trộn nhiều phép toán: trong PostgreSQL, INTERSECT có độ ưu tiên cao hơn UNION và EXCEPT.

## Kết luận

UNION gộp dòng không trùng, UNION ALL giữ trùng, INTERSECT lấy phần chung, EXCEPT lấy phần riêng của truy vấn thứ nhất. Khác với JOIN, các phép này làm việc trên **tập dòng kết quả SELECT**.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
