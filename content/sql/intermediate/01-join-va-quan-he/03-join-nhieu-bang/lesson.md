---
schema_version: 1
id: sql-intermediate-join-nhieu-bang
title: JOIN nhiều bảng và grain dữ liệu
description: 'Bài 03: Nhiều phép JOIN, quan hệ N–N, tránh nhân đôi số liệu.'
order: 3
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- customers
- order_items
- products
- product_vendors
- vendors
columns_used:
  orders:
  - order_id
  - customer_id
  - total
  customers:
  - customer_id
  - name
  order_items:
  - order_id
  - line_number
  - product_id
  - line_total
  products:
  - product_id
  - name
  - unit_price
  product_vendors:
  - product_id
  - vendor_id
  vendors:
  - vendor_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-left-join
status: published
---

# Bài 03. JOIN nhiều bảng — Từ đơn hàng đến sản phẩm

Quản lý muốn mở một đơn và xem tên khách cùng tên từng sản phẩm đã mua. Mã khách đưa ta đến hồ sơ người đặt; mã đơn và mã sản phẩm đưa ta đến từng món trong đơn. Sau mỗi lần ghép, hãy kiểm tra xem một dòng đang mô tả đơn hay món hàng, vì điều đó quyết định con số đếm ở bước cuối.

## Bốn bảng trong quy trình bán hàng

| Bảng | Khóa liên kết | Ý nghĩa |
|---|---|---|
| customers | customer_id | Hồ sơ khách hàng |
| orders | order_id, customer_id | Đơn hàng và khách đặt |
| order_items | order_id, product_id | Các dòng sản phẩm của đơn |
| products | product_id | Danh mục sản phẩm |

`order_items` là nơi nối đơn hàng với sản phẩm. Một đơn hàng có thể có nhiều dòng; một sản phẩm có thể xuất hiện trong nhiều đơn khác nhau. Quan hệ N–N giữa đơn hàng và sản phẩm được biểu diễn thông qua bảng trung gian này.

## JOIN theo từng mối quan hệ

### Gắn tên người đặt vào từng đơn

Trong bài LEFT JOIN, ta đã chọn bảng cần giữ dòng. Báo cáo này hỏi về hai đơn 1 và 2, cả hai có hồ sơ khách tương ứng. Đọc mã khách trên từng đơn để tra tên người đặt. Khóa chính của `customers` cho phép mỗi mã khớp tối đa một hồ sơ. Viết `JOIN` thì mặc định là `INNER JOIN`, chỉ giữ các cặp khớp.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers |
| 2 | 3 | `  ALEX RIVERS  ` |

Tên khách đã có, nhưng chưa có dòng nào cho biết đơn gồm những món nào. Ta vẫn đang nhìn đúng hai đơn, mỗi đơn một dòng.

### Mở từng đơn thành các dòng hàng

Giữ phép ghép tên khách. Bây giờ nối `order_items` bằng `order_id`. Đơn 1 khớp hai dòng hàng. Đơn 2 cũng khớp hai dòng, dù cả hai dòng đều tham chiếu cùng mã sản phẩm 2. Cặp `(order_id, line_number)` phân biệt các dòng.

```sql runnable
SELECT o.order_id, oi.line_number, oi.product_id, oi.line_total
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id, oi.line_number;
```

| order_id | line_number | product_id | line_total |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 100.00 |
| 1 | 2 | 2 | 50.00 |
| 2 | 1 | 2 | 50.00 |
| 2 | 2 | 2 | 50.00 |

Ta đã chuyển từ hai dòng đơn sang bốn dòng hàng. Mã sản phẩm bây giờ cho ta biết cần lấy tên nào vào từng dòng.

### Đọc tên sản phẩm mà vẫn giữ bốn dòng

Dùng mã sản phẩm trên từng dòng hàng để tra tên. Khóa chính của `products` giới hạn mỗi dòng hàng ở tối đa một cặp khớp. Khóa ngoại bắt buộc `order_items.product_id` bảo đảm có sản phẩm khớp. Hai dòng của đơn 2 cùng tìm được Product 2 và vẫn là hai dòng hàng riêng. Hãy kiểm tra cả bốn cặp `(order_id, line_number)` đều có mặt như ở bảng trước.

Khi không có dấu ngoặc, chuỗi JOIN lồng từ trái sang phải trong câu SQL. Các bảng trên theo cách lồng đó để ta suy ra kết quả (2 → 4 → 4 dòng). PostgreSQL có thể thực thi các phép nối theo thứ tự khác nếu vẫn cho cùng kết quả.

```sql runnable
SELECT
    o.order_id,
    c.name AS customer_name,
    oi.line_number,
    p.name AS product_name,
    oi.line_total
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS p ON p.product_id = oi.product_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id, oi.line_number;
```

| order_id | customer_name | line_number | product_name | line_total |
|---:|---|---:|---|---:|
| 1 | Alex Rivers | 1 | Product 1 | 100.00 |
| 1 | Alex Rivers | 2 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 1 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 2 | Product 2 | 50.00 |

Hai dòng đầu cùng có mã đơn 1 và tên Alex Rivers. Chúng khác nhau ở `line_number`, tên sản phẩm và thành tiền. Tên khách xuất hiện hai lần vì ta đang đọc hai món của cùng đơn. Khi thêm bảng `products`, mỗi dòng hàng tìm tên sản phẩm bằng mã của chính nó. Khóa sản phẩm là duy nhất nên chặng đó không tự nhân thêm số dòng hàng.

Cần giữ cả hai món nếu báo cáo hiển thị chi tiết. Nếu câu hỏi chỉ là có bao nhiêu đơn, hãy quay về mã đơn hoặc đếm từ bảng nguồn có một dòng mỗi đơn.

Sau khi đã tới từng dòng hàng, hãy đếm tay các dòng của một đơn có nhiều món. Con số ấy cho biết `COUNT(*)` trong truy vấn hiện tại đang đếm gì.

## COUNT(*) sau JOIN

### Xác định một dòng đang đại diện cho gì

Hai đơn 1 và 2 tạo bốn dòng hàng sau phép ghép. Hãy đọc cột `order_id` của bốn dòng trước khi chạy câu đếm. Bạn sẽ thấy 1, 1, 2, 2.

```sql runnable
SELECT COUNT(*) AS item_rows,
       COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2);
```

| item_rows | distinct_orders |
|---:|---:|
| 4 | 2 |

`COUNT(*)` tính cả bốn dòng. `COUNT(DISTINCT o.order_id)` lấy hai mã khác nhau là 1 và 2. Nếu một đơn chưa có dòng hàng, phép `JOIN` trong truy vấn này đã bỏ đơn đó trước khi đếm. Nếu cần tính cả đơn chưa có hàng, xuất phát từ `orders` và chọn kiểu ghép theo yêu cầu.

Cùng lý do có thể làm tổng tiền sai. Một cột tổng đã tính theo đơn sẽ lặp trên mỗi dòng món hàng. Để cộng tiền mỗi đơn một lần, hãy tính từ bảng vẫn giữ đúng một dòng cho mỗi đơn.

## Tránh nhân đôi tổng tiền

`orders.total` là tổng giá trị đơn, nhưng sau khi ghép dòng hàng, đơn 1 mang số 150.00 trên hai dòng, còn đơn 2 mang số 100.00 trên hai dòng. Hãy thử cộng cột đó như thể mỗi dòng vẫn là một đơn.

```sql runnable
SELECT SUM(o.total) AS wrong_total
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2);
```

| wrong_total |
| ---: |
| 500.00 |

Bốn số được cộng là 150, 150, 100 và 100. Nếu câu hỏi là tổng giá trị hai đơn, hãy đọc trực tiếp từ bảng còn đúng một dòng mỗi đơn.

```sql runnable
SELECT SUM(total) AS order_total_sum
FROM orders
WHERE order_id IN (1, 2);
```

| order_total_sum |
|---:|
| 250.00 |

Trong khi đó, muốn tính tổng các dòng hàng hãy tổng hợp `order_items.line_total` ở đúng grain. Đừng dùng DISTINCT để che lỗi JOIN sai, vì nó có thể loại những dòng hợp lệ.

## Quan hệ N–N qua bảng product_vendors

Một sản phẩm có thể có nhiều nhà cung cấp, và một nhà cung cấp có thể cung ứng nhiều sản phẩm. Bảng `product_vendors(product_id, vendor_id)` giữ các cặp liên kết.

```sql runnable
SELECT p.product_id, p.name AS product_name,
       v.vendor_id, v.name AS vendor_name
FROM products AS p
JOIN product_vendors AS pv ON pv.product_id = p.product_id
JOIN vendors AS v ON v.vendor_id = pv.vendor_id
WHERE p.product_id = 1
ORDER BY v.vendor_id;
```

| product_id | product_name | vendor_id | vendor_name |
|---:|---|---:|---|
| 1 | Product 1 | 1 | Alex Rivers |
| 1 | Product 1 | 2 | Alex Rivers |

Hai nhà cung cấp có cùng tên nhưng mã khác nhau. Ghép theo `vendor_id`, **không ghép theo tên**. Đây là cầu nối trực tiếp từ bài Relationships ở SQL Basic sang JOIN trong Intermediate.

## JOIN khi hai bảng con cùng nối vào một đơn

### Đối soát tiền hàng và tiền thu

Dùng một mẫu tự chứa. Đơn 101 có hai dòng hàng giá 40 và 60. Khách trả ba khoản 20, 30 và 50. Báo cáo cần một dòng cho đơn 101 với tổng hàng 100 và tổng tiền thu 100. Trước khi viết `SUM`, lấy dòng 40 và ghép theo mã đơn. Nó khớp cả ba khoản thanh toán. Dòng 60 cũng vậy.

Trong hình, theo riêng mũi tên từ dòng hàng 40 sang ba khoản thanh toán. Sau đó dùng bảng ngay dưới hình để kiểm tra dòng hàng 60 có đi qua các khoản thu đó lần nữa hay không.

![Hai dòng hàng tạo sáu cặp khi nối với ba khoản thanh toán cùng đơn.](/images/lessons/sql-join-fanout.svg)

| item_id | line_amount | payment_id | received |
| ---: | ---: | ---: | ---: |
| 1 | 40 | 1 | 20 |
| 1 | 40 | 2 | 30 |
| 1 | 40 | 3 | 50 |
| 2 | 60 | 1 | 20 |
| 2 | 60 | 2 | 30 |
| 2 | 60 | 3 | 50 |

Phép nối làm hai dòng hàng và ba khoản thanh toán nở thành sáu dòng, mỗi dòng là một cặp hàng–thanh toán. Hiện tượng nhân dòng này gọi là *fanout*. Mỗi giá hàng xuất hiện ba lần, mỗi khoản thanh toán xuất hiện hai lần. Chạy phép cộng trên sáu dòng ấy.

```sql runnable
WITH line_items(order_id, item_id, line_amount) AS (
    VALUES (101, 1, 40), (101, 2, 60)
), receipts(order_id, payment_id, received) AS (
    VALUES (101, 1, 20), (101, 2, 30), (101, 3, 50)
)
SELECT i.order_id, COUNT(*) AS pair_count,
       SUM(i.line_amount) AS goods_sum,
       SUM(p.received) AS payment_sum,
       SUM(DISTINCT i.line_amount) AS distinct_goods_sum
FROM line_items AS i
JOIN receipts AS p ON p.order_id = i.order_id
GROUP BY i.order_id;
```

| order_id | pair_count | goods_sum | payment_sum | distinct_goods_sum |
| ---: | ---: | ---: | ---: | ---: |
| 101 | 6 | 300 | 200 | 100 |

Đổi giá dòng thứ hai từ 60 thành 40 trong truy vấn này. Hai mã dòng hàng vẫn khác nhau nên tổng hàng đúng là 80. `SUM(DISTINCT i.line_amount)` lúc này chỉ cho 40 vì mỗi giá trị tiền khác nhau được cộng đúng một lần.

### Gom từng nhánh về một dòng mỗi đơn

Ta cần chặn phép ghép trước khi nó nhân bản hai số tiền. Trên nhánh hàng, cộng 40 với 60 cho đơn 101. Trên nhánh thanh toán, cộng 20, 30 và 50 cho cùng mã đơn. Hai bước đọc hai nguồn riêng, nên mỗi dòng chỉ đi vào một phép cộng. Kết quả `item_totals` và `payment_totals` lần lượt là:

| order_id | goods_total |
| ---: | ---: |
| 101 | 100 |

| order_id | paid_total |
| ---: | ---: |
| 101 | 100 |

Mỗi bảng tổng hợp bây giờ có đúng một dòng cho đơn 101, nên phép ghép chỉ còn một cặp. `WITH` đặt tên cho hai bảng vừa tính để truy vấn cuối đọc chúng. Bài CTE đi sâu vào cách xây và kiểm tra từng bảng trung gian.

```sql runnable
WITH line_items(order_id, item_id, line_amount) AS (
    VALUES (101, 1, 40), (101, 2, 60)
), receipts(order_id, payment_id, received) AS (
    VALUES (101, 1, 20), (101, 2, 30), (101, 3, 50)
), item_totals AS (
    SELECT order_id, SUM(line_amount) AS goods_total
    FROM line_items
    GROUP BY order_id
), payment_totals AS (
    SELECT order_id, SUM(received) AS paid_total
    FROM receipts
    GROUP BY order_id
)
SELECT i.order_id, i.goods_total, p.paid_total AS matched_paid_total,
       COALESCE(p.paid_total, 0) AS paid_total
FROM item_totals AS i
LEFT JOIN payment_totals AS p ON p.order_id = i.order_id;
```

| order_id | goods_total | matched_paid_total | paid_total |
| ---: | ---: | ---: | ---: |
| 101 | 100 | 100 | 100 |

Thử thêm `WHERE received > 50` trước `GROUP BY` trong `payment_totals`. Không khoản nào qua lọc nên nhánh này thiếu dòng cho đơn 101. Phép nối trái vẫn giữ tổng hàng. Nếu báo cáo quy ước không có khoản thanh toán nào được ghi nhận nghĩa là thu 0, `COALESCE` điền 0. Cột số tiền sau phép nối cho thấy số 0 đó đến từ đâu.

| order_id | goods_total | matched_paid_total | paid_total |
| ---: | ---: | ---: | ---: |
| 101 | 100 | NULL | 0 |

Nếu cần giữ cả đơn chưa có dòng hàng, bắt đầu từ `orders` và dùng LEFT JOIN với cả hai bảng tổng hợp.

## Kết luận

Khi JOIN nhiều bảng, hãy xác định quan hệ 1–N/N–N và grain của từng dòng. Tổng tiền đơn hàng và tổng tiền dòng hàng là hai cấp dữ liệu khác nhau. Nắm rõ cấp độ kết quả trước khi COUNT hoặc SUM.
