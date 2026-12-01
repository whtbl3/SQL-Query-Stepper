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

Bạn có hai danh sách trạng thái đã xuất hiện trong hai nhóm đơn. Quản lý lần lượt hỏi trạng thái nào xuất hiện ở một trong hai nhóm, xuất hiện ở cả hai, và chỉ xuất hiện ở nhóm đầu. Hãy đánh dấu một trạng thái có mặt ở cả hai nguồn để theo dõi nó qua từng phép toán.

## Hai nhóm trạng thái để so sánh

Nhóm A gồm trạng thái của đơn 1 và 4: `completed`, `shipped`. Nhóm B gồm trạng thái của đơn 4 và 5: `shipped`, `placed`.

| Nhóm A | Nhóm B |
|---|---|
| completed | shipped |
| shipped | placed |

## UNION và UNION ALL

Hai nhánh `SELECT` đều xuất ra một cột `status`. Hãy đánh dấu `shipped` trong mỗi nhánh, rồi đọc kết quả theo yêu cầu “trạng thái nào từng xuất hiện?”.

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

Hai dòng `shipped` giống nhau trên toàn bộ cột đã chọn nên `UNION` chỉ giữ một dòng. Đổi thành `UNION ALL` sẽ cộng số lần xuất hiện từ hai nhánh. Với cùng `ORDER BY`, kết quả có bốn dòng, lần lượt là `completed`, `placed`, `shipped`, `shipped`.

### Chọn cột nào, so trùng trên cột đó

Lấy riêng đơn 1 ở nhánh trái và đơn 2 ở nhánh phải. Cả hai đều `completed`. Hãy dự đoán số dòng khi mỗi nhánh chỉ lấy cột `status`.

```sql runnable
SELECT status FROM orders WHERE order_id = 1
UNION
SELECT status FROM orders WHERE order_id = 2;
```

| status |
| --- |
| completed |

Giờ thêm `order_id` vào cả hai nhánh. `UNION` so trùng trên cả dòng đã chọn. Hai dòng cùng trạng thái nhưng khác mã, nên cả hai xuất hiện trong kết quả.

```sql runnable
SELECT order_id, status FROM orders WHERE order_id = 1
UNION
SELECT order_id, status FROM orders WHERE order_id = 2
ORDER BY order_id;
```

| order_id | status |
| ---: | --- |
| 1 | completed |
| 2 | completed |

## INTERSECT — phần giao

Giờ yêu cầu thu hẹp lại thành “trạng thái nào xuất hiện ở cả hai nhóm?”. Với mỗi giá trị của A, thử tìm chính giá trị đó trong B.

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
INTERSECT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| shipped |

`completed` của A không có trong B. `shipped` xuất hiện ở cả A và B nên đi vào kết quả. `placed` chỉ có ở B. Đổi chỗ hai nhánh của `INTERSECT` vẫn trả `shipped`. Khi câu hỏi chuyển sang “chỉ ở nhóm đầu”, vị trí hai nhánh sẽ quan trọng.

## EXCEPT — phần khác biệt

Đọc `EXCEPT` từ trái sang phải. Bắt đầu với A, rồi gạch mỗi dòng của A có đối chiếu trong B.

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
EXCEPT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |

Từ A gồm `completed` và `shipped`, ta gạch `shipped` vì B cũng có. Dòng `completed` còn lại. Nếu bắt đầu từ B, ta gạch `shipped` và giữ `placed`. Hai truy vấn lần lượt trả lời hai câu hỏi đối soát khác nhau, nên hãy xác định “chỉ có ở đâu” trước khi viết.

Đối chiếu cùng một giá trị `shipped` qua ba kết quả. Nó xuất hiện trong cả hai nguồn, nên còn lại ở `UNION` và `INTERSECT` nhưng bị bỏ khỏi `A EXCEPT B`.

![UNION lấy cả ba trạng thái. INTERSECT lấy shipped. A EXCEPT B lấy completed.](/images/lessons/sql-set-operations.svg)

## Quy tắc về cột và kiểu dữ liệu

Các SELECT được ghép phải có **cùng số cột** và các kiểu ở cùng vị trí phải tương thích. SQL ghép cột **theo vị trí**, không tự ghép theo tên hay ý nghĩa. Hai SELECT `(customer_id, name)` có thể UNION; nhưng SELECT hai cột với SELECT một cột không hợp lệ.

Nếu nửa đầu `SELECT` `order_id`, amount và nửa sau `SELECT` amount, `order_id`, tên cột không sắp lại giá trị. Dòng (25, 102) từ nửa sau có thể bị đọc thành mã đơn 25 và tiền 102. Viết cùng danh sách cột theo cùng thứ tự ở hai vế và kiểm tra một dòng mẫu mỗi bên.

## EXCEPT ALL

### Đối soát số bản ghi lặp ở hai nguồn

Tệp giao hàng gửi SKU `PEN` hai lần và `BOOK` một lần. Sổ nhận hàng có một `PEN`. Nếu chỉ muốn biết tên SKU nào hoàn toàn vắng, `EXCEPT` cho `BOOK`. Nếu muốn đối soát **theo số lượng bản ghi**, một `PEN` vẫn thiếu vì phía giao có hai dòng và phía nhận có một dòng. `EXCEPT ALL` giữ mỗi giá trị `max(số dòng trái − số dòng phải, 0)` lần.

```sql runnable
WITH shipped(sku) AS (VALUES ('PEN'), ('PEN'), ('BOOK')),
received(sku) AS (VALUES ('PEN'))
SELECT sku FROM shipped
EXCEPT ALL
SELECT sku FROM received
ORDER BY sku;
```

| sku |
| --- |
| BOOK |
| PEN |

Nếu bỏ `ALL`, chỉ còn `BOOK`. Nếu sổ nhận có ba dòng `PEN`, `EXCEPT ALL` giữ `max(2 − 3, 0) = 0` dòng `PEN` và vẫn giữ một `BOOK`. Với `INTERSECT ALL`, số lần xuất hiện là số nhỏ hơn trong hai vế. Ví dụ ban đầu có một `PEN` chung và không có `BOOK` chung. Khi tệp có mã dòng giao hàng duy nhất, đối soát theo mã dòng cho biết cụ thể bản ghi nào thiếu.

## NULL và thứ tự kết quả

`UNION`, `INTERSECT` và `EXCEPT` mặc định loại dòng trùng. Ví dụ, `SELECT NULL::int UNION SELECT NULL::int` trả một dòng `NULL` vì phép so trùng coi hai dòng này là một. `UNION ALL` giữ cả hai dòng.

Nếu ghép mã 2 với mã 1, thứ tự viết hai vế không bảo đảm thứ tự đầu ra. `SELECT 2 AS order_id UNION SELECT 1 ORDER BY order_id` sắp xếp toàn bộ kết quả và trả 1 rồi 2.

Khi thiếu dấu ngoặc, PostgreSQL kết hợp `UNION` và `EXCEPT` từ trái sang phải. `INTERSECT` có độ ưu tiên cao hơn cả hai. Giữ nhóm A và B ở đầu bài, thêm nhóm C chỉ có `shipped` từ đơn 4. Đặt ngoặc để thấy thứ tự ghép ảnh hưởng đến trạng thái còn lại. [PostgreSQL 16 — Kết hợp truy vấn](https://www.postgresql.org/docs/16/queries-union.html)

| Biểu thức | Cách đặt ngoặc tương đương | Trạng thái còn lại |
| --- | --- | --- |
| `A UNION B EXCEPT C` | `(A UNION B) EXCEPT C` | `completed`, `placed` |
| `A UNION B INTERSECT C` | `A UNION (B INTERSECT C)` | `completed`, `shipped` |

Thử viết `A UNION (B EXCEPT C)`. Nhánh trong ngoặc chỉ còn `placed`, rồi `UNION` thêm cả hai trạng thái từ A. Lần này `shipped` xuất hiện trong kết quả.

## Hai dòng giống nhau có phải cùng một sự kiện?

Giả sử cửa hàng web ghi hai lần bán sản phẩm A, còn cửa hàng trực tiếp ghi một lần bán A và một lần bán B. Nếu mỗi dòng là một giao dịch, `UNION ALL` giữ cả ba lần bán A. `UNION` chỉ giữ một giá trị A nếu bạn chỉ chọn tên sản phẩm, làm mất số lần bán.

```sql
WITH web(product_code) AS (VALUES ('A'), ('A')),
     store(product_code) AS (VALUES ('A'), ('B'))
SELECT product_code FROM web
UNION ALL
SELECT product_code FROM store
ORDER BY product_code;
```

Kết quả có A, A, A, B. Đổi sang UNION thì chỉ còn A, B. Cả hai đều đúng cú pháp; lựa chọn phụ thuộc một dòng đang đại diện cho **một lần bán** hay **một mã sản phẩm có xuất hiện**.

### Đọc chiều của EXCEPT

“Đã đăng ký nhưng chưa thanh toán” là tập đăng ký EXCEPT tập thanh toán. Đảo hai vế thành “có thanh toán nhưng không có đăng ký”, một câu hỏi đối soát khác hẳn. INTERSECT chỉ lấy thành viên chung.

Các cột ghép theo vị trí, không theo tên: cột đầu của nhánh thứ nhất phải cùng ý nghĩa với cột đầu của nhánh thứ hai. Hai cột text có thể tương thích về kiểu nhưng một cột là thành phố, một cột là mã sản phẩm thì kết quả vẫn vô nghĩa. Khi cần giữ nguồn, thêm cột nhãn nguồn ở cả hai nhánh; lưu ý nhãn đó cũng tham gia so trùng của UNION.

## Kết luận

UNION gộp dòng không trùng, UNION ALL giữ trùng, INTERSECT lấy phần chung, EXCEPT lấy phần riêng của truy vấn thứ nhất. Khác với JOIN, các phép này làm việc trên **tập dòng kết quả SELECT**.
