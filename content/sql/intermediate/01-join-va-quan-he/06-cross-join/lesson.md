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

Cửa hàng muốn lập bảng phân phối thử với hai điểm bán và hai sản phẩm. Mỗi điểm bán phải được ghép thử với cả hai sản phẩm, kể cả khi chưa có dữ liệu tồn kho. Hãy liệt kê bốn cặp bằng tay, rồi kiểm tra số dòng khi mở rộng sang tất cả điểm bán.

## Tạo các tổ hợp từ hai tập

Hai cửa hàng đầu có tên North Store và East Store, hai sản phẩm đầu là Product 1 và Product 2.

Chọn cửa hàng 1 và liệt kê đủ các sản phẩm cần thử. Khi hết danh sách đó, chuyển sang cửa hàng 2 và lặp lại với cùng hai sản phẩm. Truy vấn tạo đúng các cặp ấy từ những mã đã chọn.

Đọc hàng ngang là một cửa hàng. Đọc cột dọc là một sản phẩm. Mỗi ô là một cặp trong báo cáo, kể cả khi hai mã ở hai phía khác nhau. Từ hai hàng và hai cột, dự đoán `2 × 2 = 4` dòng.

![Ma trận hai cửa hàng nhân hai sản phẩm tạo đủ (1,1), (1,2), (2,1), (2,2).](/images/lessons/sql-cross-join-grid.svg)

Các ô chính là các dòng sắp được `SELECT` đọc theo thứ tự cửa hàng rồi đến sản phẩm. Thêm một cột sản phẩm thì mỗi hàng trong ma trận thêm một ô.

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

Cửa hàng 1 sinh hai dòng với sản phẩm 1 và 2. Cửa hàng 2 cũng sinh hai dòng đó ở phía sản phẩm, nhưng mã cửa hàng khác. Tích `2 × 2` là phép đếm số cặp. `WHERE` ở đây giới hạn hai danh sách mã dùng trong ví dụ. Ta không cần `ON` để ghép theo quan hệ đơn hàng hay tồn kho.

Nếu thêm sản phẩm thứ ba vào phạm vi, mỗi cửa hàng sẽ thêm một dòng. Dự đoán kết quả thành 6 trước khi chạy. Kiểm tra như vậy giúp nhận ra khi một phép tích lớn hơn quy mô báo cáo mong muốn.

## Công thức số dòng N × M

Chalkline Store có bốn cửa hàng và 30 sản phẩm. CROSS JOIN toàn bộ hai bảng tạo 120 tổ hợp:

```sql runnable
SELECT COUNT(*) AS combination_count
FROM stores AS s CROSS JOIN products AS p;
```

| combination_count |
|---:|
| 120 |

Công thức đếm số dòng đầu vào, kể cả các dòng trùng. Hai dòng giống hệt nhau ở một phía vẫn lần lượt ghép với từng dòng ở phía kia. Về mặt logic, tích có `N × M` dòng trước bộ lọc ngoài. Thử đổi điều kiện sản phẩm ở truy vấn đầu thành `p.product_id IN (1, 2, 3)` để lấy sáu dòng. Khi một trong hai nguồn rỗng, số cặp bằng 0.

## Tổ hợp khác quan hệ có thật

Một dòng `North Store – Product 1` tạo bởi CROSS JOIN chỉ có nghĩa là tổ hợp được liệt kê, **không chứng minh** cửa hàng đó có sản phẩm trong kho hoặc đã bán sản phẩm. Để phân tích quan hệ có thật, cần bảng chứa mối quan hệ và JOIN theo khóa phù hợp.

Ghép cửa hàng A, B với tháng 1, 2 tạo bốn tổ hợp, kể cả (B, 2) chưa từng bán. Dòng đó là một ô báo cáo cần kiểm tra. `LEFT JOIN` sang doanh thu có thể xác nhận cửa hàng B tháng 2 không có dữ liệu. Không nên đọc sự có mặt của tổ hợp như bằng chứng đã phát sinh giao dịch.

## Lỗi bỏ quên điều kiện JOIN

Với hai nguồn, `A CROSS JOIN B`, `A INNER JOIN B ON TRUE` và `FROM A, B` đều ghép từng dòng của A với từng dòng của B. Nếu xóa `ON` khỏi cú pháp `A JOIN B ON ...`, PostgreSQL báo lỗi cú pháp. Với cách viết dấu phẩy, bỏ điều kiện ghép trong `WHERE` vẫn chạy được và để lại toàn bộ tích.

Thử cách viết dấu phẩy trên mẫu hai khách và ba đơn. Một cột đọc mã khách ở phía trái, cột kia đọc mã khách ghi trên đơn.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES (1), (2)
), sample_orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, 2)
)
SELECT c.customer_id, o.order_id,
       o.customer_id AS order_customer_id
FROM sample_customers AS c, sample_orders AS o
ORDER BY c.customer_id, o.order_id;
```

| customer_id | order_id | order_customer_id |
| ---: | ---: | ---: |
| 1 | 101 | 1 |
| 1 | 102 | 1 |
| 1 | 103 | 2 |
| 2 | 101 | 1 |
| 2 | 102 | 1 |
| 2 | 103 | 2 |

Khách 1 bị ghép với đơn 103 dù đơn đó thuộc khách 2. Thêm `WHERE c.customer_id = o.customer_id` trước `ORDER BY` để chỉ giữ ba cặp có mã bằng nhau. Cách viết `JOIN ... ON c.customer_id = o.customer_id` cũng diễn đạt quan hệ theo khóa đó.

## Phân biệt nhân dòng đúng và sai

Một đơn có ba dòng hàng nên JOIN orders–order_items tạo ba dòng là **đúng grain**. CROSS JOIN tạo mọi cặp, dù có liên kết thực hay không. Khi số dòng bất thường, hãy kiểm tra grain và điều kiện JOIN trước khi dùng DISTINCT.

Hai cửa hàng nhân ba tháng ra sáu dòng là đúng cho báo cáo mỗi cửa hàng mỗi tháng. Nếu thấy một đơn xuất hiện sáu lần trong báo cáo mỗi đơn một dòng, cùng mức tăng ấy là sai. Đọc một ID cụ thể trong đầu ra để kiểm tra một dòng đại diện cho tổ hợp hay cho một bản ghi đã có.

## Tạo khung báo cáo kể cả khi chưa phát sinh dữ liệu

Cửa hàng cần báo cáo doanh thu theo kênh và ca. Mỗi ô đại diện cho một cặp kênh–ca, kể cả ô chưa ghi nhận lượt bán nào. Dùng mẫu tự chứa gồm hai kênh (`web` và `store`) cùng ba ca (`morning`, `afternoon`, và `evening`). Trước hết, tạo đủ sáu ô.

```sql runnable
WITH channels(channel) AS (
    VALUES ('web'), ('store')
), shifts(shift) AS (
    VALUES ('morning'), ('afternoon'), ('evening')
)
SELECT channel, shift
FROM channels CROSS JOIN shifts
ORDER BY channel, shift;
```

| channel | shift |
| --- | --- |
| store | afternoon |
| store | evening |
| store | morning |
| web | afternoon |
| web | evening |
| web | morning |

Thêm bốn giao dịch minh họa. Mỗi giao dịch đóng góp một số tiền cho một ô.

| channel | shift | amount |
| --- | --- | ---: |
| web | morning | 30 |
| web | morning | 50 |
| web | afternoon | 40 |
| store | evening | 20 |

Gom theo cả `channel` và `shift` để mỗi ô nhận tối đa một dòng tổng. Hai lượt bán của web ca sáng cộng lại thành 80. Bảng tổng hợp `sales` có ba dòng.

| channel | shift | revenue |
| --- | --- | ---: |
| store | evening | 20 |
| web | afternoon | 40 |
| web | morning | 80 |

Dùng LEFT JOIN để giữ đủ sáu ô. Điều kiện so cả hai khóa, nên `(web, evening)` thiếu cặp và nhận `NULL` ở `revenue`. Thử dự đoán nếu chỉ ghép theo kênh. Ô web ca tối sẽ nhận hai dòng, lấy số liệu của hai ca khác có lượt bán trên web.

```sql runnable
WITH channels(channel) AS (
    VALUES ('web'), ('store')
), shifts(shift) AS (
    VALUES ('morning'), ('afternoon'), ('evening')
), transactions(channel, shift, amount) AS (
    VALUES ('web', 'morning', 30), ('web', 'morning', 50),
           ('web', 'afternoon', 40), ('store', 'evening', 20)
), sales AS (
    SELECT channel, shift, SUM(amount) AS revenue
    FROM transactions
    GROUP BY channel, shift
)
SELECT c.channel, s.shift, sales.revenue
FROM channels AS c
CROSS JOIN shifts AS s
LEFT JOIN sales ON sales.channel = c.channel AND sales.shift = s.shift
ORDER BY c.channel, s.shift;
```

| channel | shift | revenue |
| --- | --- | ---: |
| store | afternoon | NULL |
| store | evening | 20 |
| store | morning | NULL |
| web | afternoon | 40 |
| web | evening | NULL |
| web | morning | 80 |

Nếu sổ giao dịch đã đầy đủ và quy tắc báo cáo coi ca chưa bán được hàng có doanh thu bằng 0, dùng `COALESCE(sales.revenue, 0)`. Giữ `NULL` nếu thiếu bản ghi có thể do dữ liệu chưa về.

### Giới hạn đầu vào khi khung lớn

Ba tập gồm 100 sản phẩm, 365 ngày và 20 cửa hàng tạo 730.000 ô trước khi ghép số liệu. Hãy lọc các nguồn theo phạm vi báo cáo trước khi tạo tổ hợp.

Ở bài CTE, ta sẽ ghép danh sách đối tượng cần theo dõi với các ngày UTC, rồi dùng cả khóa và khoảng thời gian để đối chiếu giao dịch.

## Kết luận

CROSS JOIN tạo mọi tổ hợp. Số dòng bằng tích số dòng của hai phía trước bước lọc ngoài; hãy dùng có chủ đích và không nhầm tổ hợp với giao dịch thực tế.
