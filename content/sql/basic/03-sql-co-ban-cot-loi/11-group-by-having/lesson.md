---
schema_version: 1
id: sql-basic-group-by-having
title: GROUP BY và HAVING
description: 'Bài 11: GROUP BY và HAVING; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 8
estimated_minutes: 35
time_breakdown:
  reading: 22
  practice: 8
  quiz: 5
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- orders
columns_used:
  customers:
  - customer_id
  - name
  - email
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - customer_id
  - status
replaces_legacy_id: basic-41
supersedes_pilot_ids: []
prerequisites:
- sql-basic-ham-tong-hop
status: published
---

# GROUP BY và HAVING

Ở bài trước, `COUNT(*)` trả về một con số cho toàn bộ tập đơn hàng. Giờ quản lý Chalkline Store cần một danh sách để xem **khách nào đã hoàn tất ít nhất hai đơn hàng**. Bạn có thể lấy mã khách từ bảng `orders`, nhưng nhìn vào bảng dưới đây, mã khách 1 xuất hiện đến ba lần. Bảng đang ghi từng đơn hàng. Danh sách quản lý cần lại có một dòng cho mỗi khách, kèm số đơn mà khách đó đã hoàn tất.

Ta sẽ làm thử với năm đơn này trước khi chạy báo cáo trên cả cửa hàng.

| Mã đơn (`order_id`) | Mã khách (`customer_id`) | Trạng thái (`status`) |
| ---: | ---: | --- |
| 1 | 2 | `completed` |
| 10 | 1 | `completed` |
| 11 | 1 | `completed` |
| 12 | 1 | `placed` |
| 51 | 2 | `cancelled` |

## WHERE

### Chọn các đơn được tính vào báo cáo

`WHERE` lọc từng dòng. Hãy bắt đầu ở đơn 12 của khách số 1. Đơn này đã được đặt (`placed`), nên chưa đủ điều kiện để tính. Đơn 51 đã bị hủy (`cancelled`) cũng bị bỏ qua. Ta dùng `status = 'completed'` để giữ những đơn đã hoàn tất. Điều kiện `order_id IN (...)` giúp ta chạy đúng trên năm đơn đang xem.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
ORDER BY order_id;
```

| Mã đơn | Mã khách |
| ---: | ---: |
| 1 | 2 |
| 10 | 1 |
| 11 | 1 |

Trong ba dòng còn lại, khách số 1 có đơn 10 và 11. Nếu đưa bảng này thẳng vào báo cáo, quản lý vẫn phải tự đếm hai dòng đó. Ta cần thu chúng về một dòng ghi khách số 1 có hai đơn hoàn tất.

## GROUP BY

### Gom đơn của cùng một khách rồi đếm

`GROUP BY customer_id` đặt các đơn có cùng mã khách vào chung một nhóm. Bạn có thể hình dung mình chia ba dòng vừa lọc thành hai xấp nhỏ. Xấp của khách số 1 gồm đơn 10 và 11. Xấp của khách số 2 chỉ có đơn 1. Ta có thể kiểm tra từng nhóm trước khi viết phép đếm.

| Mã khách dùng để gom | Các mã đơn trong nhóm | Số dòng trong nhóm |
| ---: | --- | ---: |
| 1 | 10, 11 | 2 |
| 2 | 1 | 1 |

Bây giờ ta mới đếm số dòng ở từng nhóm bằng `COUNT(*)`. Giữ nguyên phần `WHERE` vì ta vẫn muốn đếm các đơn đã hoàn tất. Phần `SELECT` đổi sang hai thứ cần ghi lên báo cáo cho mỗi nhóm là mã khách và số đơn.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
ORDER BY customer_id;
```

| Mã khách | Số đơn hoàn tất (`completed_orders`) |
| ---: | ---: |
| 1 | 2 |
| 2 | 1 |

Giờ ta có thể nhìn vào dòng của khách số 2 và biết ngay người này chỉ có một đơn hoàn tất. Báo cáo đang yêu cầu từ hai đơn trở lên, nên ta cần bỏ dòng này.

Ở đây, khách 1 đứng trước khách 2 vì câu SQL có `ORDER BY customer_id`. `GROUP BY` tạo hai nhóm, còn vị trí của chúng trong bảng kết quả do `ORDER BY` quyết định. Nếu bỏ dòng sắp xếp, PostgreSQL có thể trả hai nhóm theo thứ tự khác.

## HAVING

### Giữ những khách có ít nhất hai đơn hoàn tất

`HAVING` lọc các nhóm. Để thấy vì sao cần đến nó, hãy thử áp điều kiện “có ít nhất hai đơn” lên riêng dòng đơn 1. Dòng đó cho biết trạng thái và mã khách của **một đơn**. Phải đến khi gom đơn theo khách và đếm xong, ta mới có con số để so với 2.

Thêm `HAVING COUNT(*) >= 2` vào truy vấn vừa viết. Dòng của khách số 2 bị loại vì số đếm là 1. Khách số 1 có đúng hai đơn nên được giữ.

Trước khi chạy, đọc ba đơn đã qua `WHERE` ở bên trái. Đơn 10 và 11 vào nhóm khách 1. Đơn 1 vào nhóm khách 2.

![Đơn 10 và 11 nhập vào nhóm khách 1, đủ hai đơn nên được giữ. Đơn 1 vào nhóm khách 2, chỉ có một đơn nên nhóm bị loại.](/images/lessons/sql-group-by.svg)

Ở giữa hình, có hai dòng mang số đếm 2 và 1. `HAVING` so từng số đếm với 2. Nhóm có 2 đơn đi tiếp, nhóm có 1 dừng lại. Dự đoán bảng cuối có một dòng, rồi chạy truy vấn để kiểm tra.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id;
```

Theo thứ tự logic khi đọc truy vấn, `HAVING` kiểm tra nhóm trước khi `SELECT` đặt tên cho các cột đầu ra. Hãy dùng `HAVING COUNT(*) >= 2` để điều kiện dùng trực tiếp phép đếm. `ORDER BY` cuối câu sắp xếp kết quả đã có tên cột, nên dùng được bí danh `completed_orders`.

| Mã khách | Số đơn hoàn tất |
| ---: | ---: |
| 1 | 2 |

**Thử dự đoán.** Nếu đơn 51 chuyển sang `completed`, khách số 2 có vào báo cáo không? Hãy tìm bước đầu tiên có kết quả thay đổi.

Ở bước `WHERE`, đơn 51 bây giờ được giữ lại. Vì có cùng mã khách với đơn 1, nó làm số đếm của nhóm khách 2 tăng từ 1 lên 2. Với cùng câu SQL, báo cáo lúc này có cả hai khách.

## SELECT sau GROUP BY

### Thêm thông tin mà vẫn giữ một dòng cho mỗi khách

Giả sử quản lý thấy khách số 1 có hai đơn và muốn thêm một mã đơn để tiện tra cứu. Ở nhóm ban đầu, khách này có đơn 10 và 11. Nếu thêm thẳng `order_id` vào `SELECT`, PostgreSQL sẽ báo lỗi. Truy vấn đang yêu cầu một dòng cho cả nhóm, còn mã đơn có hai giá trị cần chọn.

```sql
SELECT customer_id, order_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2;
```

Trong truy vấn này, PostgreSQL yêu cầu `order_id` phải có trong `GROUP BY` hoặc trong một hàm tổng hợp. Nếu thêm mã đơn vào nhóm, truy vấn chạy được nhưng (1, 10) và (1, 11) thành hai nhóm khác nhau. Mỗi nhóm chỉ có một đơn, cả hai đều không qua `HAVING` và báo cáo rỗng.

Nếu quản lý muốn **mã đơn nhỏ nhất** trong nhóm, hãy viết `MIN(order_id)`. Phép tính đó trả một giá trị trên cùng nhóm mà `COUNT(*)` đang đếm.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders, MIN(order_id) AS smallest_order_id
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY customer_id;
```

| Mã khách | Số đơn hoàn tất | Mã đơn nhỏ nhất |
| ---: | ---: | ---: |
| 1 | 2 | 10 |

Mã đơn nhỏ nhất chỉ là mã để tra cứu. Nếu cần tìm đơn sớm nhất theo thời gian, hãy dùng cột thời điểm đặt đơn.

## GROUP BY nhiều cột

### Đổi câu hỏi thì đổi cách gom nhóm

Một yêu cầu khác là xem **mỗi khách có bao nhiêu đơn ở từng trạng thái**. Ta sẽ giữ cả những đơn đã đặt hoặc đã hủy, rồi gom theo `customer_id, status`. Trong năm đơn đầu bài, hai đơn hoàn tất của khách số 1 vào chung nhóm. Đơn 12 cũng của khách số 1 nhưng thuộc nhóm `placed`. Mỗi dòng lúc này mô tả một cặp **khách và trạng thái**.

```sql runnable
SELECT customer_id, status, COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
GROUP BY customer_id, status
ORDER BY customer_id, status;
```

| Mã khách | Trạng thái | Số đơn |
| ---: | --- | ---: |
| 1 | `completed` | 2 |
| 1 | `placed` | 1 |
| 2 | `cancelled` | 1 |
| 2 | `completed` | 1 |

Đơn 10 và 11 giống nhau ở cả hai cột gom nhóm. Đơn 12 có chung mã khách nhưng khác trạng thái, nên được đếm ở dòng riêng. Cách suy nghĩ đó cũng giúp khi kiểm tra hồ sơ khách hàng. Muốn tìm hồ sơ có cùng **cả tên lẫn email**, ta lấy đúng hai cột ấy làm tiêu chí gom nhóm.

```sql runnable
SELECT name, email, COUNT(*) AS customer_count
FROM customers
WHERE customer_id IN (1, 2, 4)
GROUP BY name, email
ORDER BY name, email NULLS LAST;
```

| name | email | customer_count |
| --- | --- | ---: |
| Alex Rivers | NULL | 2 |
| Customer 4 | customer4@example.test | 1 |

Hồ sơ 1 và 2 cùng tên Alex Rivers và có email `NULL`. `GROUP BY` gom hai giá trị email thiếu của tên đó vào cùng nhóm, nên nhóm có số đếm là 2. Kết quả chỉ ra hai hồ sơ cần kiểm tra thêm. Dữ liệu email hiện tại chưa đủ để xác định chúng thuộc về ai.

## WHERE và NULL

### Mở rộng báo cáo ra toàn bộ cửa hàng

Hai hồ sơ trên cho thấy cách `GROUP BY` xử lý khóa bị thiếu. Trong dữ liệu Chalkline Store hiện tại, đơn 7 là đơn duy nhất có mã khách `NULL`. Đơn có trạng thái `placed`, nên `WHERE status = 'completed'` đã loại dòng đó.

Để thử, giữ ba đơn đã qua bộ lọc trạng thái là 1, 10 và 11. Thêm ba đơn hoàn tất giả định 901, 902 và 903 đều thiếu mã khách. Tập `VALUES` này chỉ gồm các đơn hoàn tất, nên ta có thể gom nhóm ngay. Trước khi chạy, hãy dự đoán nhóm mới có qua `HAVING COUNT(*) >= 2` không.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM (VALUES (1, 2), (10, 1), (11, 1), (901, NULL), (902, NULL), (903, NULL))
    AS sample(order_id, customer_id)
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id NULLS LAST;
```

| customer_id | completed_orders |
| ---: | ---: |
| NULL | 3 |
| 1 | 2 |

Ba đơn giả định vào cùng nhóm `NULL`. Số đếm 3 cho biết có ba đơn thiếu mã khách. Ta chưa biết bao nhiêu người đã đặt chúng. Nhóm này đứng đầu vì `completed_orders DESC` xếp 3 trước 2. Khóa sắp xếp thứ hai, `customer_id NULLS LAST`, chỉ có tác dụng khi các nhóm có cùng số đơn. Nếu bỏ đơn 903, cả hai nhóm còn hai đơn và khách 1 đứng trước. Trong PostgreSQL, thứ tự tăng dần mặc định xếp `NULL` sau cùng. Ghi rõ tùy chọn giúp người đọc thấy quy tắc này.

Bây giờ hãy dự đoán `WHERE customer_id IS NOT NULL` sẽ thay đổi bước nào. Điều kiện loại đơn 901, 902 và 903 trước khi gom nhóm, nên sau `HAVING` chỉ còn khách 1. Hãy dùng điều kiện này khi chạy báo cáo toàn cửa hàng nếu mỗi dòng cần xác định được khách.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE status = 'completed'
  AND customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id;
```

### Tự áp dụng

Cửa hàng muốn tìm **mức giá có ít nhất hai sản phẩm** trong bảng `products`. Trước khi viết SQL, hãy hoàn thành câu “Mỗi dòng kết quả đại diện cho một …”. Từ câu trả lời đó, chọn cột cho `GROUP BY` và quyết định nên kiểm tra “ít nhất hai” ở đâu.

Ở đây, mỗi dòng là một mức giá, nên dùng `GROUP BY unit_price`. Sau khi đếm sản phẩm ở từng mức giá, dùng `HAVING COUNT(*) >= 2` để tìm những mức giá đạt yêu cầu. Nếu chỉ muốn đếm các sản phẩm còn hàng, điều kiện tồn kho được kiểm tra trên từng sản phẩm bằng `WHERE` trước khi đếm.
