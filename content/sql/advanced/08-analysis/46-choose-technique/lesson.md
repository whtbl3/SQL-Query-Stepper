---
schema_version: 1
id: sql-advanced-choose-technique
title: "Top N theo nhóm và Pivot"
description: Chọn JOIN, EXISTS, GROUP BY, window, CTE hoặc bảng tạm theo hình dạng
  kết quả và vòng đời dữ liệu.
order: 6
estimated_minutes: 32
time_breakdown:
  reading: 24
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-46
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-ranking-window
- sql-intermediate-conditional-aggregation
status: published
---

# Top N theo nhóm và Pivot

Quản lý muốn biết mỗi khách có bao nhiêu đơn và đứng hạng mấy theo số đơn. Trước khi ghép hay xếp hạng, hãy chốt có giữ khách chưa có đơn không và xử lý trường hợp bằng số đơn thế nào. Hai quyết định đó cho biết mỗi công cụ nên xuất hiện ở bước nào.

## Bắt đầu bằng hợp đồng đầu ra

Một dòng mỗi khách; khách chưa có đơn vẫn xuất hiện với số 0; cùng số đơn được đồng hạng; thứ tự hiển thị ổn định theo mã khách trong cùng hạng. Những quyết định này dẫn tới LEFT JOIN, COUNT khóa đơn, tổng hợp theo khách rồi DENSE_RANK.

Đọc ví dụ thành hai kết quả trung gian. Trước hết, mỗi khách cần nhận đúng số đơn. Sau đó, trên bảng đã có một dòng cho mỗi khách, ta mới so số đơn để xếp hạng.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id) AS (VALUES (101, 1), (102, 1), (103, 2)),
counts AS (
    SELECT c.customer_id, COUNT(o.order_id) AS order_count
    FROM customers AS c
    LEFT JOIN orders AS o ON o.customer_id = c.customer_id
    GROUP BY c.customer_id
)
SELECT customer_id, order_count,
       DENSE_RANK() OVER (ORDER BY order_count DESC) AS order_rank
FROM counts
ORDER BY order_rank, customer_id;
```

| customer_id | order_count | order_rank |
| ---: | ---: | ---: |
| 1 | 2 | 1 |
| 2 | 1 | 2 |
| 3 | 0 | 3 |

Theo khách 3 để thấy tác dụng của từng lựa chọn. `LEFT JOIN` giữ khách đó và để mã đơn là `NULL`. Khi gom theo khách, `COUNT(o.order_id)` đếm 0. Nếu dùng `COUNT(*)`, dòng được giữ để đại diện cho khách chưa mua cũng bị tính thành một đơn. Kết quả của `counts` là ba cặp `(1, 2)`, `(2, 1)` và `(3, 0)`.

![JOIN giữ đủ khách. COUNT chuyển về một dòng mỗi khách trước khi phép xếp hạng chạy.](/images/lessons/sql-advanced-46-choose-technique.svg)

`DENSE_RANK` nhận ba dòng khách đó và thêm hạng 1, 2, 3 mà không đổi số dòng. Thử thêm một đơn cho khách 2. Hai khách có cùng số đếm sẽ cùng hạng 1. Khách 3 chuyển sang hạng 2. Điều kiện `ORDER BY order_rank, customer_id` ở ngoài sắp hai khách đồng hạng theo mã, còn biểu thức trong `OVER` vẫn xét đồng hạng theo số đơn.

## Chọn công cụ theo việc cần làm

JOIN lấy dữ liệu từ các bản ghi liên quan. EXISTS chỉ hỏi có hay không, tránh sinh chi tiết không cần dùng. GROUP BY đổi grain để tổng hợp. Window giữ grain hiện tại và tính trong quan hệ giữa các dòng. CTE đặt tên một bước trong một câu lệnh; bảng tạm giữ một kết quả cho nhiều câu lệnh trong phạm vi được thiết kế.

CTE không tự là một bảng đã lưu hay một tối ưu. Bảng tạm có chi phí tạo, ghi, đọc, thống kê và quản lý vòng đời; nó chỉ đáng dùng khi lợi ích tái sử dụng hoặc kiểm soát xử lý phù hợp với chi phí ấy.

Hai công cụ cũng khác nhau ở vòng đời. CTE chỉ tồn tại trong câu lệnh chứa nó. Như bài [CTE](/#/lesson/sql-intermediate-cte/learn) đã cho thấy, PostgreSQL 16 có thể gộp một CTE chỉ được đọc một lần vào truy vấn chính rồi lập một kế hoạch chung. `CREATE TEMP TABLE` tạo một bảng mà chỉ phiên hiện tại nhìn thấy. Nếu không khai báo `ON COMMIT`, bảng tạm sống tới khi phiên kết thúc. `ON COMMIT DROP` xóa bảng khi transaction kết thúc, còn `ON COMMIT DELETE ROWS` giữ bảng nhưng xóa dữ liệu.

“Thống kê” là các số liệu mà planner dùng để ước lượng số dòng của từng bước, như số dòng của bảng và phân bố giá trị trong cột. Lệnh `ANALYZE` thu thập chúng. Với bảng thường, autovacuum tự chạy `ANALYZE` khi dữ liệu thay đổi đủ nhiều. Autovacuum không đọc được bảng tạm, nên sau khi nạp dữ liệu, ta phải tự chạy `ANALYZE` nếu các câu lệnh sau còn nối hoặc lọc trên bảng ấy.

```sql
CREATE TEMP TABLE customer_counts AS
SELECT c.customer_id, COUNT(o.order_id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id;

ANALYZE customer_counts;
```

Sau hai lệnh này, mọi câu lệnh khác trong cùng phiên đều đọc được `customer_counts` mà không phải đếm lại. Nếu chỉ một câu lệnh cần số đếm, CTE `counts` ở ví dụ đầu đã đủ và không tốn bước ghi bảng.

## Thử sửa yêu cầu để kiểm tra hiểu biết

Nếu chỉ cần khách có đơn, EXISTS có thể đủ và không cần tổng hợp. Nếu cần giữ từng đơn kèm số đơn của khách, window có thể phù hợp sau khi chọn đúng tập đơn. Nếu cần top đúng hai khách, phải có chính sách phá hòa khác với giữ hai mức số đơn cao nhất.

Từ dữ liệu mẫu, câu “ai chưa đặt đơn?” chỉ trả khách 3. Có thể viết `NOT EXISTS` với khóa khách trong câu con.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id) AS (VALUES (101, 1), (102, 1), (103, 2))
SELECT c.customer_id
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 3 |

Với từng dòng khách, câu con tìm đơn có cùng `customer_id`. Khách 1 và 2 có đơn nên bị loại, khách 3 không có nên được giữ. Câu hỏi chỉ cần biết có hay không. Nếu dùng `JOIN` để hỏi ngược lại “ai đã đặt đơn?”, mỗi đơn tạo một dòng và kết quả là 1, 1, 2, vì khách 1 có hai đơn. `EXISTS` trả mỗi khách tối đa một lần: 1, 2.

Câu “khách nào đứng hạng hai theo số đơn?” cần bảng số đếm trước, rồi mới xếp và chọn khách 2. Cùng dữ liệu nhưng phần trung gian khác nhau vì một câu cần biết có mặt hay không, câu kia cần độ lớn của số đếm.

## COUNT và DENSE_RANK

### Tách bước tạo số đếm khỏi bước xếp hạng

Đọc yêu cầu “xếp hạng khách theo số đơn và giữ khách chưa có đơn”. Bước đầu giữ những khách có thể xuất hiện, nên bảng customers đi bên trái. Bước tiếp theo đếm từng khách rồi mới xếp. Nếu đưa `DENSE_RANK` vào tập đã ghép nhưng chưa gom, khách 1 đang chiếm hai dòng đơn và tập được xếp theo cấp sai. Thử đọc `CTE` counts riêng và kiểm tra có chính xác ba dòng.

Giả sử khách 4 cũng có một đơn. Ta cần quyết định người bằng số đơn nhận cùng hạng hay phải phá hòa để trao một vị trí. `DENSE_RANK` đặt khách 2 và 4 cùng hạng 2, khách 3 vẫn hạng 3. Nếu muốn chỉ lấy hai khách thì phải nói cách phá hòa. Chọn kỹ thuật sau khi biết đầu ra dùng để lập bảng xếp hạng hay chọn đúng số người.

## Top N per Group

### Xếp hai sản phẩm đầu ở từng danh mục

Báo cáo mới cần bảng xếp hạng riêng cho mỗi danh mục. Dữ liệu đã được tổng hợp thành một dòng mỗi sản phẩm trong danh mục. Ở stationery, pen bán 8, book và ruler cùng bán 5. Quyết định còn lại là cần đúng hai chỗ trên màn hình, hay cần giữ cả hai sản phẩm đồng hạng nhì.

```sql
WITH product_sales(category, product, units_sold) AS (
  VALUES ('stationery', 'pen', 8), ('stationery', 'book', 5),
         ('stationery', 'ruler', 5), ('bags', 'tote', 6), ('bags', 'pouch', 4)
), ranked AS (
  SELECT category, product, units_sold,
         ROW_NUMBER() OVER (
           PARTITION BY category ORDER BY units_sold DESC, product
         ) AS slot,
         DENSE_RANK() OVER (
           PARTITION BY category ORDER BY units_sold DESC
         ) AS sales_rank
  FROM product_sales
)
SELECT category, product, units_sold, slot, sales_rank
FROM ranked
WHERE sales_rank <= 2
ORDER BY category, slot;
```

| category | product | units_sold | slot | sales_rank |
| --- | --- | ---: | ---: | ---: |
| bags | tote | 6 | 1 | 1 |
| bags | pouch | 4 | 2 | 2 |
| stationery | pen | 8 | 1 | 1 |
| stationery | book | 5 | 2 | 2 |
| stationery | ruler | 5 | 3 | 2 |

Tote đứng hạng 1 trong bags dù có số bán dưới pen vì `PARTITION BY` mở một bảng xếp hạng riêng. Ruler đứng ở chỗ 3 nhưng có hạng bán 2. Đổi bộ lọc thành `WHERE slot <= 2` sẽ giữ book và bỏ ruler theo thứ tự tên đã chọn. Đưa tên sản phẩm vào cả thứ tự của `DENSE_RANK` sẽ tách book và ruler thành hai hạng, làm sai chính sách giữ đồng hạng.

## Pivot

### Đặt hạng nhất và hạng nhì vào hai cột

Màn hình cần đúng một dòng mỗi danh mục, với hai cột sản phẩm. Dùng lại các dòng đã xếp ở trên. Cột `slot` bảo đảm trong một danh mục chỉ có một dòng mang số 1 và một dòng mang số 2 nếu có đủ sản phẩm. Với stationery, chọn pen vào cột đầu và book vào cột thứ hai theo chính sách phá hòa đã công bố.

Gom theo `category`. Để điền cột đầu, `FILTER (WHERE slot = 1)` chỉ đưa tên sản phẩm ở vị trí 1 vào `MAX`. Hàm nhận đúng một tên, nên trả chính tên đó. Cột thứ hai làm tương tự với vị trí 2. Xóa pouch khỏi mẫu để thử danh mục chỉ có một món. Ở bags, phép tính cột thứ hai khi ấy nhận tập rỗng và trả `NULL`.

```sql runnable
WITH product_sales(category, product, units_sold) AS (
  VALUES ('stationery', 'pen', 8), ('stationery', 'book', 5),
         ('stationery', 'ruler', 5), ('bags', 'tote', 6), ('bags', 'pouch', 4)
), ranked AS (
  SELECT category, product, units_sold,
         ROW_NUMBER() OVER (
           PARTITION BY category ORDER BY units_sold DESC, product
         ) AS slot,
         DENSE_RANK() OVER (
           PARTITION BY category ORDER BY units_sold DESC
         ) AS sales_rank
  FROM product_sales
)
SELECT category,
       MAX(product) FILTER (WHERE slot = 1) AS first_product,
       MAX(product) FILTER (WHERE slot = 2) AS second_product
FROM ranked
GROUP BY category
ORDER BY category;
```

| category | first_product | second_product |
| --- | --- | --- |
| bags | tote | pouch |
| stationery | pen | book |

Nếu dùng `sales_rank = 2` cho cột thứ hai, cả book lẫn ruler đều đi vào `MAX`. `MAX` trả tên lớn nhất theo thứ tự văn bản, nên ô của stationery thành `ruler` và book biến mất. Tên được giữ lại do vị trí trong bảng chữ cái quyết định, không do chính sách nghiệp vụ nào. Nếu báo cáo phải giữ cả hai món đồng hạng, giữ đầu ra một dòng mỗi sản phẩm hoặc hiển thị danh sách gồm cả hai trong một ô.

## Ghi nhớ

Chọn kỹ thuật từ hình dạng câu trả lời, rồi kiểm chứng trên tập nhỏ có NULL, trùng, không khớp và đồng hạng. Sau khi đúng nghĩa, dùng kế hoạch và số đo để quyết định tối ưu. Bạn cần giải thích được mỗi bước tồn tại vì yêu cầu nào, không chỉ vì đó là cú pháp vừa học.

## Đọc thêm

[PostgreSQL 16: Queries](https://www.postgresql.org/docs/16/queries.html)
