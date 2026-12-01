---
schema_version: 1
id: sql-basic-cau-select-hoan-chinh
title: SELECT hoàn chỉnh và thứ tự xử lý logic
description: 'Bài 17: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT.'
order: 2
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
columns_used:
  orders:
  - order_id
  - status
  products:
  - product_id
  - unit_price
  - stock_quantity
replaces_legacy_id: basic-45
supersedes_pilot_ids: []
prerequisites:
- sql-basic-case-when
status: published
---

# Bài 17. Câu SELECT hoàn chỉnh và thứ tự xử lý logic

Quản lý muốn xem hai trạng thái có nhiều đơn nhất. Bản nháp `draft` không được tính, và mỗi trạng thái phải có từ 27 đơn. Hãy dùng yêu cầu ấy để theo dõi một đơn từ bảng nguồn đến số đếm của nhóm, rồi kiểm tra vì sao báo cáo cuối cùng chỉ còn hai dòng.

## Một truy vấn nhiều thành phần

Trong bài GROUP BY và HAVING, ta đã gom các đơn của từng khách rồi giữ khách có ít nhất hai đơn hoàn tất. Lần này, mỗi dòng cần đại diện cho một **trạng thái**, nên dùng `status` làm khóa nhóm. Trong 120 đơn, đơn 120 là bản nháp. `WHERE` bỏ đơn đó, rồi `GROUP BY` gom 119 đơn còn lại thành bốn nhóm. Hãy xem bốn số đếm trước khi áp ngưỡng 27.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
ORDER BY status;
```

| status | order_count |
| --- | ---: |
| cancelled | 26 |
| completed | 36 |
| placed | 30 |
| shipped | 27 |

`HAVING` bỏ nhóm `cancelled` có 26 đơn. Nhóm `shipped` có đúng 27 và vẫn đủ điều kiện. Báo cáo chỉ lấy hai nhóm, nên cần xếp ba nhóm đủ điều kiện theo số đơn rồi dùng `LIMIT 2`.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status
LIMIT 2;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Đơn 4 được đếm trong nhóm `shipped` với 27 đơn. Nhóm này đứng thứ ba sau khi sắp xếp và dừng ở `LIMIT`. Đơn 13 được đếm trong nhóm `cancelled` với 26 đơn. Nhóm đó dừng sớm hơn, ngay ở `HAVING`.

## Thứ tự viết và xử lý logic

| Thứ tự viết | Thứ tự xử lý logic |
|---|---|
| `SELECT` (viết `DISTINCT` ngay sau `SELECT` nếu dùng) | `FROM` |
| `FROM` | `WHERE` |
| `WHERE` | `GROUP BY` |
| `GROUP BY` | `HAVING` |
| `HAVING` | `SELECT` |
| `ORDER BY` | `DISTINCT` (nếu có) |
| `LIMIT` / `OFFSET` | `ORDER BY` |
| | `OFFSET` bỏ qua dòng, rồi `LIMIT` lấy số dòng yêu cầu |

Theo một đơn từ bảng `orders` vào nhóm theo trạng thái. Nếu trạng thái là `draft`, đơn dừng ở `WHERE`. Các đơn còn lại được đếm trong từng nhóm. Sau đó `HAVING` kiểm tra số đếm và `LIMIT` lấy hai nhóm đứng đầu sau khi sắp xếp.

![Luồng xử lý logic của báo cáo trên orders: bỏ draft, gom nhóm trạng thái, giữ nhóm đủ 27 đơn, sắp xếp rồi lấy hai dòng.](/images/lessons/sql-query-flow.svg)

Sơ đồ cho thấy thứ tự để đọc ý nghĩa câu SQL. PostgreSQL có thể chọn kế hoạch thực thi khác mà vẫn cho cùng kết quả. Ví dụ, một biểu thức đầu ra không được dùng trong `DISTINCT`, `ORDER BY` hay `GROUP BY` có thể được tính sau khi sắp xếp và giới hạn. Ở bài EXPLAIN, ta sẽ dùng các nút của kế hoạch và số lượt chạy `loops` để kiểm tra PostgreSQL thực hiện truy vấn cụ thể ra sao.

### Chọn cột rồi mới xét các dòng trùng nhau

Hãy xem giá của sản phẩm 1, 4 và 9. Mỗi sản phẩm đóng góp một dòng. Dù hai sản phẩm có cùng giá 50, PostgreSQL mặc định dùng `SELECT ALL` nên giữ cả hai dòng giá đó.

```sql runnable
SELECT unit_price
FROM products
WHERE product_id IN (1, 4, 9)
ORDER BY unit_price;
```

| unit_price |
|---:|
| 50.00 |
| 50.00 |
| 75.00 |

Thêm `DISTINCT` ngay sau `SELECT` để lấy danh sách giá duy nhất. PostgreSQL xét dòng kết quả sau khi đã chọn cột. Ở đây mỗi dòng chỉ có một ô giá, nên hai dòng `50.00` gộp thành một. Nếu đưa cả `product_id` vào `SELECT DISTINCT`, hai dòng giá 50 vẫn khác nhau theo mã sản phẩm.

```sql runnable
SELECT DISTINCT unit_price
FROM products
WHERE product_id IN (1, 4, 9)
ORDER BY unit_price;
```

| unit_price |
|---:|
| 50.00 |
| 75.00 |

## WHERE khác HAVING như thế nào?

`WHERE status <> 'draft'` lọc **dòng đơn hàng** trước GROUP BY. Sau đó `GROUP BY status` tạo mỗi nhóm trạng thái một dòng tổng hợp. `HAVING COUNT(*) >= 27` chỉ giữ **những nhóm** đủ lớn.

Đừng viết `WHERE COUNT(*) >= 27` trong cùng cấp truy vấn: WHERE không dùng để lọc kết quả tổng hợp theo cách đó.

Quay lại năm đơn ở bài GROUP BY và HAVING. `WHERE status = 'completed'` bỏ đơn 12 đang đặt và đơn 51 đã hủy. Ba đơn còn lại gom theo mã khách thành hai nhóm có số đếm 2 và 1. `HAVING COUNT(*) >= 2` loại nhóm khách 2. Đổi từ báo cáo khách sang báo cáo trạng thái sẽ đổi khóa gom nhóm, còn thứ tự kiểm tra hai điều kiện vẫn giữ nguyên.

## Bí danh SELECT và ORDER BY

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

Đây là báo cáo lúc đầu sau khi bỏ riêng `LIMIT 2`. `HAVING` giữ ba nhóm, nên `shipped` giờ xuất hiện ở vị trí thứ ba. Thử từ truy vấn đầu bài bỏ riêng `HAVING` và giữ `LIMIT 2`. Lúc đó cả bốn nhóm đi đến bước sắp xếp. `cancelled` có 26 đơn, xếp thứ tư, nên hai dòng cuối vẫn là `completed` và `placed`. Cần xem nhóm ở từng bước mới biết một điều kiện đã tác động thế nào.

PostgreSQL cho phép `ORDER BY order_count` dùng **bí danh**, tức tên đặt bằng `AS` cho một cột kết quả. `GROUP BY` cũng có thể dùng một bí danh cột đơn giản khi nó chỉ một biểu thức có thể dùng làm khóa nhóm. Ví dụ, có thể viết `SELECT status AS order_status, COUNT(*)` rồi `GROUP BY order_status`. `WHERE` và `HAVING` ở cùng cấp truy vấn tra tên cột từ đầu vào trong phạm vi của mỗi mệnh đề. Khi cần lọc nhóm theo số đơn, viết lại biểu thức `COUNT(*)` trong `HAVING`.

### Dùng thứ tự logic để hiểu lỗi

Một lỗi dễ gặp là đọc câu SQL theo vị trí chữ. Vì `AS order_count` nằm ở dòng đầu, ta tưởng `HAVING` có thể dùng tên đó để so sánh.

```sql
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING order_count >= 27;
```

PostgreSQL báo `column "order_count" does not exist`. `HAVING` tìm cột đầu vào mang tên `order_count` và bảng `orders` không có cột đó. Đổi thành `HAVING COUNT(*) >= 27` để tính từ các dòng trong nhóm. Với `ORDER BY order_count DESC, status` và `LIMIT 2` như đầu bài, kết quả lại là `completed = 36` và `placed = 30`.

## Không phải truy vấn nào cũng cần GROUP BY

Nếu chỉ muốn xếp ba sản phẩm có giá trị tồn kho cao nhất trong năm sản phẩm đầu, ta tính trực tiếp trên từng dòng:

```sql runnable
SELECT
    product_id,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY inventory_value DESC, product_id
LIMIT 3;
```

| product_id | inventory_value |
|---:|---:|
| 1 | 7575.00 |
| 4 | 5200.00 |
| 3 | 4120.00 |

Phép nhân tính ngay trên từng dòng, nên ta dùng `SELECT` trực tiếp ở cấp sản phẩm. Thử bỏ riêng `LIMIT 3`. Kết quả giữ cả năm sản phẩm theo thứ tự `1, 4, 3, 2, 5`. Nếu giữ `LIMIT 3` và bỏ riêng `ORDER BY`, PostgreSQL được phép trả bất kỳ ba dòng nào trong năm dòng đạt `WHERE`. Để lấy đúng ba giá trị cao nhất, cần cả quy tắc xếp hạng và giới hạn.

## Tự kiểm tra truy vấn dài

Đọc câu hỏi theo trình tự: nguồn dữ liệu nào; lọc những dòng nào; cần nhóm theo đâu; cần lọc nhóm không; đầu ra những cột gì; sắp xếp theo gì; giới hạn bao nhiêu dòng. Khi từng bước có nhiệm vụ rõ ràng, việc viết SQL dài dễ kiểm soát hơn.

## Viết truy vấn dài bằng các phiên bản nhỏ

Yêu cầu: “Trong các sản phẩm còn hàng, tìm mức giá có ít nhất hai sản phẩm, xếp nhóm đông nhất lên trước.” Đầu tiên chỉ xem product_id, unit_price và stock_quantity để hiểu dòng nguồn. Thêm WHERE stock_quantity > 0 và kiểm tra sản phẩm nào còn lại. Sau đó mới GROUP BY unit_price và COUNT(*).

```sql runnable
SELECT unit_price, COUNT(*) AS product_count
FROM products
WHERE stock_quantity > 0
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY product_count DESC, unit_price;
```

Trước GROUP BY, một dòng là một sản phẩm. Sau GROUP BY, một dòng là một mức giá. Vì thế HAVING nhìn số sản phẩm của nhóm; ORDER BY product_count sắp những nhóm đã tạo. Khóa phụ unit_price làm thứ tự rõ khi hai nhóm có cùng số sản phẩm.

## Kết luận

Một câu SELECT hoàn chỉnh là sự phối hợp của nhiều thành phần, mỗi phần có vai trò riêng. Nhớ phân biệt thứ tự **viết** với thứ tự **xử lý logic**, và phân biệt WHERE trên dòng với HAVING trên nhóm.
