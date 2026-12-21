---
schema_version: 1
id: sql-basic-thuc-hanh-tong-hop
title: Thực hành tổng hợp SQL Basic
description: 'Bài 18: Tổng hợp kỹ năng SELECT, WHERE, GROUP BY, HAVING, CASE và hàm SQL.'
order: 3
estimated_minutes: 45
time_breakdown:
  reading: 30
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
  - status
  products:
  - product_id
  - unit_price
  - stock_quantity
  customers:
  - customer_id
  - name
  - email
replaces_legacy_id: basic-50
supersedes_pilot_ids: []
prerequisites:
- sql-basic-cau-select-hoan-chinh
status: published
---

# Bài 18. Thực hành tổng hợp SQL Basic

Bạn nhận yêu cầu lập báo cáo giá trị tồn kho. Trước khi viết công thức, hãy xác định báo cáo cần một dòng cho từng sản phẩm hay từng mức giá. Một khi chọn được ý nghĩa của một dòng, ta mới biết cần đọc cột nào, lọc ở đâu và phải cộng những giá trị nào để quản lý dùng được kết quả.

Hãy thử nguyên tắc đó với báo cáo đơn hàng trước. Một dòng sẽ đại diện cho một trạng thái, nên ta đã biết cột nào dùng để gom nhóm. Sau đó ta áp dụng cách đọc tương tự cho hàng tồn kho.

## GROUP BY và HAVING

### Đếm đơn theo trạng thái và giữ những nhóm đạt ngưỡng

Ví dụ: “Trong từng trạng thái đơn hàng, có bao nhiêu đơn? Chỉ xem các trạng thái có từ 27 đơn trở lên.”

Ta phải xác định bảng `orders`, cột `status`, phép đếm `COUNT(*)`, cấp nhóm `status` và điều kiện trên số dòng của từng nhóm.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

Bảng kết quả có ba dòng vì chỉ ba trạng thái đạt ngưỡng. Nó không nói gì về những trạng thái bị loại, trừ khi ta xem tổng thể dữ liệu ban đầu.

Ở báo cáo đơn hàng, ta cần tổng hợp nhiều dòng để có một dòng cho mỗi trạng thái. Giờ hãy thử một báo cáo có một dòng cho mỗi sản phẩm. Phần cần tính thay đổi theo ý nghĩa của một dòng.

## Biểu thức trong SELECT

### Tính giá trị hàng tồn của từng sản phẩm

Người quản lý muốn xem giá trị niêm yết của hàng tồn kho từng sản phẩm. Từ bảng `products`, ta có `unit_price` và `stock_quantity`.

```sql runnable
SELECT
    product_id,
    unit_price,
    stock_quantity,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
|---:|---:|---:|---:|
| 1 | 75.00 | 101 | 7575.00 |
| 2 | 30.00 | 102 | 3060.00 |
| 3 | 40.00 | 103 | 4120.00 |

Đây là giá trị theo **giá niêm yết**, không phải doanh thu hay giá vốn. Một kết quả số học đúng vẫn có thể bị hiểu sai nếu người đọc không hiểu định nghĩa chỉ số.

## Không nhầm NULL và không có dòng

Dùng `IS NULL` để tìm khách có ô email còn thiếu. Mỗi dòng kết quả vẫn đại diện cho một khách hàng.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL
ORDER BY customer_id;
```

| customer_id | name | email |
|---:|---|---|
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Khách 1 và 2 có mặt trong kết quả, và cả hai ô `email` đều là `NULL`. Bây giờ tìm mã khách 999 trong cùng bảng.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id = 999;
```

Kết quả có **0 dòng** vì không có khách nào mang mã 999 trong Chalkline Store. Ở bảng trên, ta vẫn có hai dòng và chỉ thiếu giá trị ở cột `email`.

## Quy trình giải một bài tập SQL

1. Xác định đối tượng: khách hàng, đơn hàng hay sản phẩm.
2. Xác định bảng/cột và kiểu dữ liệu.
3. Viết SELECT/FROM đơn giản, sau đó thêm WHERE khi cần.
4. Nếu là báo cáo tổng hợp, chọn GROUP BY và các hàm tổng hợp đúng mục tiêu.
5. Sắp xếp kết quả bằng ORDER BY; dùng khóa phụ nếu cần thứ tự ổn định.
6. Đối chiếu vài dòng kết quả và số lượng dòng với yêu cầu.

Đừng cố đưa tất cả những gì đã học vào một câu truy vấn. Dùng đúng công cụ cần thiết cho câu hỏi.

## Một báo cáo cần nhiều hơn một công thức đúng

Quản lý muốn tính tổng giá trị niêm yết của hàng còn trong kho theo mức giá. Chỉ hiển thị mức giá có ít nhất hai sản phẩm còn hàng và xếp theo giá trị tồn kho giảm dần. Hãy viết trước câu “Mỗi dòng kết quả là một mức giá”. Từ đó xác định bốn quyết định: đọc `products`, giữ những dòng có tồn kho dương, gom theo `unit_price`, rồi cộng giá trị niêm yết của mỗi sản phẩm trong nhóm.

Dùng sơ đồ để đặt từng quyết định vào đúng chỗ. Điều kiện số lượng tồn kho được kiểm tra khi vẫn còn từng sản phẩm, còn điều kiện ít nhất hai sản phẩm chỉ có đáp án sau khi gom nhóm.

![Sản phẩm được lọc, gom nhóm, lọc nhóm và sắp xếp thành báo cáo.](/images/lessons/sql-inventory-flow.svg)

Chọn mức giá 50 để kiểm tra tay trước. Dòng cuối có tồn kho bằng 0. Nếu bỏ `WHERE stock_quantity > 0`, dòng đó không làm đổi tổng giá trị, nhưng nhóm sẽ hiện sáu sản phẩm thay vì năm. Điều này khó phát hiện nếu chỉ kiểm tra cột tổng.

```sql runnable
SELECT product_id, unit_price, stock_quantity,
       unit_price * stock_quantity AS inventory_value
FROM products
WHERE unit_price = 50
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
| ---: | ---: | ---: | ---: |
| 4 | 50.00 | 104 | 5200.00 |
| 9 | 50.00 | 109 | 5450.00 |
| 14 | 50.00 | 114 | 5700.00 |
| 19 | 50.00 | 119 | 5950.00 |
| 24 | 50.00 | 124 | 6200.00 |
| 29 | 50.00 | 0 | 0.00 |

Hãy cộng giá trị của năm dòng đầu để được 28 500. Để lập báo cáo cho cả bảng, thay `WHERE unit_price = 50` bằng `WHERE stock_quantity > 0`, rồi gom các sản phẩm còn lại theo `unit_price`. Sản phẩm 29 dừng ở `WHERE`, nên nhóm giá 50 sẽ có năm sản phẩm và tổng vẫn là 28 500.

```sql runnable
SELECT unit_price,
       COUNT(*) AS product_count,
       SUM(unit_price * stock_quantity) AS inventory_value
FROM products
WHERE stock_quantity > 0
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY inventory_value DESC, unit_price;
```

| unit_price | product_count | inventory_value |
| ---: | ---: | ---: |
| 50.00 | 5 | 28500.00 |
| 40.00 | 6 | 27720.00 |
| 30.00 | 6 | 20610.00 |
| 20.00 | 5 | 11600.00 |
| 10.00 | 5 | 5750.00 |

Nhóm giá 40 có sáu sản phẩm với tổng `27720.00`, nên xếp sau nhóm giá 50 có năm sản phẩm với tổng `28500.00`. Báo cáo ưu tiên tổng giá trị, rồi dùng `unit_price` để phân thứ tự khi hai nhóm có cùng tổng.

Sản phẩm 1 giá 75 còn 101 đơn vị trong kho. Ở giá 75 chỉ có một sản phẩm, nên nhóm dừng ở `HAVING COUNT(*) >= 2`. Nếu quản lý đổi yêu cầu thành “ít nhất hai **đơn vị** hàng”, hãy dự đoán nhóm giá 75 rồi đổi riêng điều kiện thành `HAVING SUM(stock_quantity) >= 2`. Nhóm này sẽ xuất hiện với `product_count = 1` và `inventory_value = 7575.00`, vì 101 đơn vị đã đủ ngưỡng mới.

## Chuẩn bị cho SQL Intermediate

Ở Basic, chúng ta đã hiểu mối quan hệ giữa bảng và khóa chính/khóa ngoại. Intermediate sẽ giúp biến những mối liên hệ này thành câu JOIN: ghép khách hàng với đơn hàng, đơn hàng với dòng sản phẩm, và hiểu tại sao JOIN có thể làm tăng số dòng.

Nếu báo cáo cần số đơn của mọi khách, hãy thử dự đoán dòng của khách 26 trong Chalkline Store. Mã 26 có trong `customers` và chưa có đơn nào trong `orders`. Gom nhóm trực tiếp trên `orders` sẽ thiếu dòng của khách này. Trong bài `LEFT JOIN`, ta sẽ bắt đầu từ `customers`, ghép đơn theo `customer_id` và theo dấu cách khách 26 xuất hiện với số đơn bằng 0.

## Kết luận

Sau khi hoàn thành Quiz và Practice tổng hợp, bạn đã đủ nền tảng để tự đọc yêu cầu cơ bản, viết SQL có điều kiện, tính toán và tổng hợp trên một bảng. Khóa Intermediate sẽ mở rộng sang truy vấn nhiều bảng và phân tích nâng cao.
