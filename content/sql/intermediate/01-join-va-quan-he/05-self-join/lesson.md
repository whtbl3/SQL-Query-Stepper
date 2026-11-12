---
schema_version: 1
id: sql-intermediate-self-join
title: SELF JOIN — Quan hệ trong cùng một bảng
description: 'Bài 05: Nhân viên–quản lý và danh mục cha–con.'
order: 5
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- employees
- categories
columns_used:
  employees:
  - employee_id
  - manager_id
  - name
  categories:
  - category_id
  - parent_category_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-right-full-join
status: published
---

# Bài 05. SELF JOIN — Kết hợp một bảng với chính nó

Không phải mọi quan hệ đều nằm giữa hai bảng khác nhau. Trong Chalkline Store, nhân viên có thể được một nhân viên khác quản lý; danh mục sản phẩm có thể có danh mục cha. Khi hai vai trò nằm trong cùng một bảng, ta dùng **SELF JOIN**.

## 1. Nhân viên và người quản lý

Bảng `employees` có `employee_id` là khóa chính và `manager_id` tham chiếu đến `employee_id` của một nhân viên khác. Một số dòng:

| employee_id | name | manager_id |
|---:|---|---:|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | 2 |
| 4 | Employee 4 | 3 |
| 5 | Employee 5 | 1 |

## 2. INNER JOIN cùng một bảng

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 3 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

`e` là nhân viên hiện tại, `m` là người quản lý. Dù cùng dùng bảng employees, hai bí danh đại diện cho **hai vai trò**, do đó phải viết rõ `e.name`, `m.name`.

## 3. Dùng LEFT JOIN để giữ người đứng đầu

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
LEFT JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

Nhân viên 1 và 2 có `manager_id=NULL`; LEFT JOIN giữ họ lại với `manager_name=NULL`. Điều này đúng với yêu cầu xem toàn bộ nhân viên.

## 4. Hai cấp quản lý

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name,
       gm.name AS managers_manager
FROM employees AS e
LEFT JOIN employees AS m ON m.employee_id = e.manager_id
LEFT JOIN employees AS gm ON gm.employee_id = m.manager_id
WHERE e.employee_id IN (4, 5)
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name | managers_manager |
|---:|---|---|---|
| 4 | Employee 4 | Employee 3 | Employee 2 |
| 5 | Employee 5 | Employee 1 | NULL |

Câu JOIN thông thường đi qua **hai cấp** vì ta viết hai lần JOIN. Nó không tự tìm sâu vô hạn theo cây tổ chức.

## 5. Danh mục cha–con

```sql runnable
SELECT c.category_id, c.name AS category_name,
       p.name AS parent_name
FROM categories AS c
LEFT JOIN categories AS p ON c.parent_category_id = p.category_id
WHERE c.category_id BETWEEN 1 AND 5
ORDER BY c.category_id;
```

| category_id | category_name | parent_name |
|---:|---|---|
| 1 | Retail | NULL |
| 2 | Home | Retail |
| 3 | Kitchen | Home |
| 4 | Outdoor | NULL |
| 5 | Sports | Outdoor |

Đây là một **self-referencing foreign key**, cùng bản chất với quan hệ nhân viên–quản lý.

## Kết luận

SELF JOIN là một cách dùng JOIN, không phải từ khóa riêng. Hãy chọn bí danh theo hai vai trò và chọn LEFT JOIN khi muốn giữ các dòng không có cha/người quản lý.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
