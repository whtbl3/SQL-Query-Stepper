---
schema_version: 1
id: sql-intermediate-inner-join
title: INNER JOIN — Kết hợp dữ liệu từ hai bảng
description: 'Bài 01: INNER JOIN, khóa liên kết, alias và quan hệ một-nhiều.'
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
  - customer_id
  - status
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-basic-thuc-hanh-tong-hop
status: published
---

# Bài 01. INNER JOIN — Kết hợp dữ liệu từ hai bảng

Quản lý muốn xem mã đơn, trạng thái và tên người đặt trong cùng một danh sách. Dòng đơn hàng có mã khách; tên nằm trong hồ sơ khách hàng. Hãy chọn một đơn và tìm đúng hồ sơ bằng mã khách. Cách tra một cặp bằng tay sẽ trở thành điều kiện `ON` khi ghép cả hai bảng.

## Bốn cách giữ dòng khi JOIN

Báo cáo có cần hiện Maya dù cô chưa mua hàng? Có cần hiện đơn của khách vãng lai dù chưa có tên? Hai câu hỏi này xác định báo cáo giữ những dòng không ghép được ở phía nào. Trong ví dụ dưới đây, A là `customers` đứng sau `FROM`, B là `orders` đứng sau `JOIN`. Điều kiện ghép là hai `customer_id` bằng nhau.

Ở sơ đồ Venn, vùng giao biểu thị những dòng có cặp khớp. Hai vùng ngoài lần lượt biểu thị dòng chỉ có ở A hoặc chỉ có ở B. INNER tô vùng giao. LEFT tô thêm vùng chỉ A, RIGHT tô thêm vùng chỉ B, còn FULL tô cả ba. Chuyển giữa bốn lựa chọn và nhìn Maya cùng đơn 103 trong phần ghép dòng.

![Các vùng được giữ ở bốn phép JOIN và các cặp dòng của customers với orders. INNER có 3 dòng, LEFT có 4, RIGHT có 4, FULL có 5.](/images/lessons/sql-join-explorer.svg)

Vùng giao cho biết nên giữ **loại dòng nào**. Muốn đếm số dòng kết quả, đọc từng đường nối. Mã khách 1 nối với hai đơn, tạo hai cặp riêng cho Alex. Mã 3 tạo cặp thứ ba. Maya đứng riêng phía A. Đơn 103 đứng riêng phía B. Dấu `=` so sánh với khóa `NULL` cho `UNKNOWN` (chưa biết), còn `ON` chỉ tạo cặp khi điều kiện là `TRUE`. LEFT bổ sung một dòng Maya và điền `NULL` vào cột đơn. RIGHT bổ sung một dòng 103 và điền `NULL` vào các cột khách được chọn. FULL giữ cả hai dòng bổ sung.

Một dòng INNER JOIN ở đây đại diện cho **một cặp khách–đơn khớp**, nên một khách có thể xuất hiện nhiều lần. `INTERSECT` so sánh các dòng đầu ra của hai truy vấn theo vị trí cột. Mặc định, `INTERSECT` khử lặp. Giao hai tập mã khách chỉ trả về một dòng mã 1 và một dòng mã 3.

Có thể kiểm tra tập mẫu trong SQL. Chạy INNER trước, rồi đổi riêng từ khóa JOIN sang LEFT, RIGHT hoặc FULL OUTER. Giữ cùng điều kiện và thứ tự hiển thị.

```sql runnable
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya'), (3, 'John')
), orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, NULL), (104, 3)
)
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
INNER JOIN orders AS o
  ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;
```

Giữ INNER và thay danh sách cột bằng `SELECT c.name`. PostgreSQL mặc định giữ cả các dòng có cùng giá trị (`SELECT ALL`), nên ba cặp của hai khách vẫn cho ba dòng sau.

| name |
| --- |
| Alex |
| Alex |
| John |

## Khóa chính và khóa ngoại là cầu nối

| Bảng | Khóa | Vai trò |
|---|---|---|
| `customers` | `customer_id` (PK) | Định danh duy nhất khách hàng |
| `orders` | `customer_id` (FK) | Cho biết đơn thuộc khách hàng nào |

Ví dụ, `orders.order_id=1` gắn với `customer_id=2`; `customers.customer_id=2` có tên `Alex Rivers`. Đơn số 7 lại có `customer_id=NULL` vì đây là khách vãng lai.

Ta đã có hai cột mã khách để ghép. Hãy tìm khách của đơn 1 bằng phép so sánh đó, rồi dùng cùng điều kiện cho các đơn còn lại.

## INNER JOIN

### Lấy tên người đặt cho từng đơn có mã khách khớp

Giữ bốn mã đơn 1, 2, 3 và 7 để có thể kiểm tra bằng tay. Trên mỗi dòng của `orders`, đọc `customer_id` và tìm dòng `customers` có cùng mã. Ta đặt tên `o` và `c` cho hai bảng để thấy ngay mỗi cột đến từ phía nào.

```sql runnable
SELECT o.order_id, c.name AS customer_name, o.status
FROM orders AS o
INNER JOIN customers AS c
    ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 2, 3, 7)
ORDER BY o.order_id;
```

| order_id | customer_name | status |
|---:|---|---|
| 1 | Alex Rivers | completed |
| 2 | `  ALEX RIVERS  ` | completed |
| 3 | Customer 4 | completed |

Đơn 1 có mã khách 2. Cặp dòng khớp cho phép ta lấy mã đơn và trạng thái từ `o`, rồi lấy Alex Rivers từ `c`. Làm tương tự với hai đơn kế tiếp sẽ có đủ ba dòng trên. Riêng đơn 7 có mã khách `NULL`. Điều kiện bằng trong `ON` không cho kết quả `TRUE` với bất kỳ hồ sơ nào, nên `INNER JOIN` không tạo dòng cho đơn đó.

Nếu quản lý hỏi “đơn 7 có biến mất khỏi bảng không?”, hãy tách dữ liệu nguồn khỏi báo cáo. Đơn vẫn ở `orders`. Bảng kết quả chỉ thiếu nó vì chưa có cặp ghép. Yêu cầu xem đầy đủ mọi đơn sẽ dẫn đến một kiểu JOIN khác.

## ON và WHERE có nhiệm vụ riêng

Viết `JOIN` thì PostgreSQL mặc định dùng `INNER JOIN`. Có thể viết bí danh bảng có `AS` (`orders AS o`) hoặc bỏ `AS` (`orders o`). Trong câu dưới, `ON o.customer_id = c.customer_id` dùng mã khách của đơn ở `o` để tìm hồ sơ cùng mã ở `c`. Sau khi xác định các cặp, `WHERE o.order_id BETWEEN 1 AND 3` giữ những cặp có mã đơn từ 1 đến 3. Khi học OUTER JOIN, vị trí đặt điều kiện còn ảnh hưởng đến những dòng không khớp được giữ lại.

```sql runnable
SELECT o.order_id, c.customer_id, c.name
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id BETWEEN 1 AND 3
ORDER BY o.order_id;
```

| order_id | customer_id | name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 2 | 3 | `  ALEX RIVERS  ` |
| 3 | 4 | Customer 4 |

Hai bảng đều có `customer_id`; hãy dùng `o.customer_id` hoặc `c.customer_id` thay vì viết mơ hồ `customer_id` trong SELECT.

## Cardinality và grain của kết quả

Một khách hàng có thể đặt nhiều đơn hàng: quan hệ **một–nhiều (1–N)**. Vì thế, JOIN có thể trả về nhiều dòng cho cùng một khách hàng. Điều này đúng, không phải dữ liệu bị trùng: một dòng kết quả đang đại diện cho **một đơn hàng có liên kết khách hàng**.

Khi đọc JOIN, hãy hỏi: mỗi dòng đại diện cho khách hàng, đơn hàng hay dòng sản phẩm? Câu trả lời được gọi là **grain**. Nó rất quan trọng trước khi dùng COUNT và SUM.

## Không JOIN bằng tên hiển thị

Trong Chalkline Store có hai khách hàng cùng tên Alex Rivers nhưng khóa khác nhau. Tên không phải định danh duy nhất. Nếu ghép bằng `name`, kết quả có thể sai. Quan hệ dữ liệu được xác lập qua khóa, không dựa vào việc hai chuỗi nhìn có vẻ giống nhau.

Hai hồ sơ (1, Alex) và (2, Alex) vẫn là hai người. Đơn 101 mang `customer_id` = 1. Ghép theo tên Alex có thể tạo hai dòng từ đơn 101, còn ghép đúng mã chỉ tạo một dòng với khách 1. Nếu số dòng bất ngờ tăng, kiểm tra cột nối có phân biệt được hai hồ sơ không.

## Lần theo phép ghép trước khi viết báo cáo

Hãy thử ghép hai bảng minh họa dưới đây. Mỗi mũi tên nối một đơn hàng với khách có cùng `customer_id`.

![Đơn 101 và 102 đều ghép với Alex. Đơn 103 thiếu mã khách và dừng ở bước ghép.](/images/lessons/sql-join-rows.svg)

Hình này chỉ vẽ đơn 101–103. Đọc hai đường đến Alex để thấy mỗi đường tạo một cặp riêng. Đơn 104 của John nằm ngoài phần được vẽ.

Đây là lý do phải quyết định **mỗi dòng kết quả đại diện cho điều gì** trước khi đếm. Nếu cần danh sách đơn, hai dòng Alex là đúng. Nếu cần số khách có đơn, đếm hai dòng ấy thành hai khách là sai: bạn cần đếm mã khách khác nhau hoặc tổng hợp về cấp khách.

**Dừng lại để tự giải thích:** thêm khách thứ ba chưa có đơn làm kết quả INNER JOIN thay đổi không? Không. Chỉ thêm một đơn khớp với khách đó mới tạo thêm dòng. Khả năng dự đoán này quan trọng hơn việc nhớ thứ tự các từ khóa.

### Một phép JOIN sai vẫn có thể trả kết quả

Ta muốn tra hai đơn của khách 1. Trong lúc gõ, có thể chép nhầm bí danh `o` ở cả hai vế của `ON`. Giữ ba đơn và ba khách đã biết để xem lỗi ảnh hưởng tới số cặp thế nào.

```sql runnable
SELECT o.order_id, COUNT(*) AS matched_customers
FROM orders AS o
JOIN customers AS c ON o.customer_id = o.customer_id
WHERE o.order_id IN (7, 8, 9)
  AND c.customer_id IN (1, 2, 3)
GROUP BY o.order_id
ORDER BY o.order_id;
```

| order_id | matched_customers |
| ---: | ---: |
| 8 | 3 |
| 9 | 3 |

Đơn 8 có mã khách 1 ở cả hai vế, nên phép kiểm tra luôn đúng dù hàng bên phải là khách 1, 2 hay 3. Đơn 9 cũng vậy. Đơn 7 có hai vế `NULL`, nên không ghép hàng nào. Đổi vế phải thành `c.customer_id`; số cặp của 8 và 9 đều trở lại 1. Lỗi này cho thấy cần kiểm tra điều kiện có dùng **cả hai nguồn**. Mã đơn và mã khách cũng không thể thay cho nhau chỉ vì cùng là số.

## Kết luận

INNER JOIN kết hợp các dòng theo điều kiện ON và chỉ giữ các cặp khớp. Hãy dùng đúng PK/FK, đặt bí danh, xác định cardinality và grain. Ở bài tiếp theo, chúng ta sẽ giữ lại cả những dòng không có bản ghi liên quan bằng LEFT JOIN.
