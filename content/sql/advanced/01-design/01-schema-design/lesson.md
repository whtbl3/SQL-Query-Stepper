---
schema_version: 1
id: sql-advanced-schema-design
title: Từ yêu cầu đến schema
description: "Từ quy tắc bán hàng đến ERD, chuẩn hóa 1NF–3NF và mô hình sao OLAP."
order: 1
estimated_minutes: 36
time_breakdown:
  reading: 34
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-01
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-explain-plan
status: published
---

# Từ yêu cầu đến schema

Alex đặt đơn 101 ngày 1 tháng 2. Khách mua hai bút PEN giá 5 mỗi chiếc và một sách BOOK giá 20. Ngày 3 tháng 2, sau khi giá niêm yết của PEN lên 6, Alex đặt đơn 102 mua thêm một chiếc. Hệ thống bán hàng phải lưu đúng cả hai lần mua. Báo cáo cuối tháng phải đọc lại được tổng hàng văn phòng là 16 và sách là 20. Ta sẽ dùng hai đơn này từ bản yêu cầu đến sơ đồ và truy vấn báo cáo.

## ERD

### Đổi quy tắc nghiệp vụ thành thực thể và quan hệ

Đầu tiên hỏi điều gì có thể tồn tại riêng. Một khách đã đăng ký có thể chưa đặt đơn. Một sản phẩm mới có thể chưa được bán. Hai dòng hàng trong đơn 101 lại không tồn tại như hai đơn riêng. Vì vậy cần các thực thể customers, orders, products và `order_items`. Mỗi dòng `order_items` diễn tả một món được ghi trong một đơn. categories lưu tên nhóm sản phẩm, để đổi tên nhóm chỉ cần sửa một bản ghi.

Trong phạm vi bài này, mỗi đơn thuộc đúng một khách. Một khách có thể có 0 hoặc nhiều đơn. Một đơn nháp có thể chưa có dòng hàng, còn khi chốt đơn phải có ít nhất một dòng. Mỗi dòng hàng trỏ đến đúng một sản phẩm. Từ hai hướng đó, đặt khóa ngoại ở nơi giữ mã của bản ghi được tham chiếu. `orders.customer_id` trỏ đến `customers.customer_id`. `order_items.order_id` và `order_items.product_id` giữ hai liên kết của mỗi dòng hàng.

![ERD của hệ bán hàng. Khách có nhiều đơn, đơn có nhiều dòng hàng, sản phẩm có thể xuất hiện trên nhiều dòng hàng và danh mục có nhiều sản phẩm.](/images/lessons/sql-order-erd.svg)

Trong ERD, PK đánh dấu cột thuộc khóa chính, FK đánh dấu cột tham chiếu. Đọc 1 phía customers là một khách cho mỗi đơn, còn 0..N phía orders là số đơn một khách có thể có.

Đọc cạnh từ orders sang `order_items`. Đơn 101 nối đến dòng số 1 và 2. Dòng 2 chỉ trỏ về đơn 101. Đơn 102 cũng có dòng số 1 nên `line_no` không đủ để nhận diện một dòng trên toàn bảng. Cặp (`order_id`, `line_no`) phân biệt (101, 1) với (102, 1). Product_id làm khóa ngoại. Nếu một sản phẩm được chia theo hai lô, nó có thể xuất hiện nhiều lần cùng đơn mà hai dòng vẫn có khóa khác nhau.

Khóa ngoại chặn việc tạo dòng cho đơn không tồn tại. Nó vẫn cho phép một đơn tồn tại nhưng chưa có dòng. Quy tắc “đơn chốt phải có ít nhất một dòng” cần kiểm tra lúc chuyển trạng thái ở đường ghi. Nhìn ERD giúp tách được quy tắc nào do khóa bảo vệ và quy tắc nào thuộc thao tác nghiệp vụ.

## 1NF

### Đặt mỗi món của đơn vào một dòng

Bản yêu cầu đầu có hai cụm cột product_1, quantity_1, price_1 và product_2, quantity_2, price_2. Đơn 101 dùng cả hai cụm, còn đơn 102 để trống cụm thứ hai. Đơn có ba món sẽ đòi thêm cột hoặc bị cắt dữ liệu. Thay nhóm cột lặp bằng ba dòng dưới đây. Bây giờ thêm món là thêm dòng và có thể truy vấn từng mã sản phẩm bằng một cột.

| order_id | line_no | ordered_on | customer_id | customer_name | product_id | qty | sale_price |
| ---: | ---: | --- | ---: | --- | --- | ---: | ---: |
| 101 | 1 | 2026-02-01 | 1 | Alex | PEN | 2 | 5 |
| 101 | 2 | 2026-02-01 | 1 | Alex | BOOK | 1 | 20 |
| 102 | 1 | 2026-02-03 | 1 | Alex | PEN | 1 | 6 |

Giá 5 và 6 của PEN đều đúng vì chúng thuộc hai lần bán. Việc chuẩn hóa phải giữ được cả hai giá. Ngày đặt lặp hai lần ở đơn 101 vì bảng này đang trộn thông tin cấp đơn vào từng dòng hàng. Đó là vấn đề tiếp theo cần xử lý.

## 2NF

### Tách thuộc tính chỉ cần một phần khóa ghép

Khóa trong bảng trên là (`order_id`, `line_no`). Muốn biết số lượng, ta cần cả hai vì dòng 1 và 2 của đơn 101 có thể có số lượng khác nhau. Muốn biết ngày đặt thì chỉ cần `order_id`: cả hai đều đặt ngày 1 tháng 2. Customer_id cũng thuộc đơn. Ký hiệu `order_id` → `ordered_on` đọc là “cùng `order_id` thì có cùng `ordered_on` theo quy tắc của hệ thống”.

Tách thành bảng orders với hai dòng 101 và 102, và bảng `order_items` với ba dòng. Ở bước này, bảng orders tạm vẫn mang `customer_id` và `customer_name` để ta xem còn vấn đề gì. Sau khi tách, sửa nhầm ngày đặt chỉ phải sửa đúng một dòng của đơn 101. Đừng đưa `sale_price` sang orders. Đơn 101 có hai giá 5 và 20 ở hai dòng khác nhau.

**orders ở bước 2NF**

| order_id | ordered_on | customer_id | customer_name |
| ---: | --- | ---: | --- |
| 101 | 2026-02-01 | 1 | Alex |
| 102 | 2026-02-03 | 1 | Alex |

**order_items ở bước 2NF**

| order_id | line_no | product_id | qty | sale_price |
| ---: | ---: | --- | ---: | ---: |
| 101 | 1 | PEN | 2 | 5 |
| 101 | 2 | BOOK | 1 | 20 |
| 102 | 1 | PEN | 1 | 6 |

## 3NF

### Tách dữ liệu sau khi tìm ra nó phụ thuộc vào mã khác

Trong bảng orders tạm, hai đơn đều chứa tên Alex vì cùng `customer_id` 1. Nếu Alex sửa tên hồ sơ mà chỉ đơn 101 được cập nhật, hai đơn sẽ hiển thị hai tên hiện tại. Ta đã có chuỗi `order_id` → `customer_id` → `customer_name`. Tên phụ thuộc vào mã khách hiện tại, nên đưa nó về customers và lấy qua liên kết khi cần. Với danh mục cũng vậy. Nếu PEN và một sản phẩm khác cùng `category_id` 10, tên Stationery thuộc categories. Đổi nhãn danh mục sửa một dòng mã 10.

Sale_price trên (101, 1) vẫn là 5, còn (102, 1) vẫn là 6. Hai dòng cùng `product_id` nhưng có giá bán khác nhau, nên mã sản phẩm không quyết định giá đã bán. Bảng products có thể giữ `list_price` hiện tại là 6. Nếu cần tên hoặc địa chỉ **đã sử dụng lúc giao**, nhiều đơn có thể lưu giá trị lịch sử khác với hồ sơ hiện tại. Đó là một thuộc tính nghiệp vụ khác, cần đặt tên và lưu theo sự kiện.

Kiểm tra lại bằng một câu hỏi cụ thể. Sửa giá niêm yết của PEN thành 7 rồi tính lại đơn 101. Tiền đúng vẫn là 2 × 5 + 1 × 20 = 30. Nếu báo cáo trả 34, câu truy vấn đã dùng `list_price` hiện tại cho hai bút thay vì `sale_price`.

## OLTP và OLAP

### Dùng cùng dữ liệu bán hàng để trả lời hai loại câu hỏi

Ở quầy thanh toán, hệ thống cần mở đơn 101, sửa trạng thái và bảo đảm các dòng hàng tham chiếu bản ghi hợp lệ. Đây là luồng OLTP, tức xử lý các giao dịch vận hành. Báo cáo “hàng văn phòng bán được bao nhiêu trong tháng 2?” phải đọc nhiều đơn rồi gom theo thời gian và nhóm hàng. Đó là công việc OLAP, tức phân tích dữ liệu. Có thể đọc báo cáo trực tiếp từ các bảng nghiệp vụ. Khi xây kho báo cáo riêng, một thiết kế sao có thể gom dữ liệu cần phân tích quanh bảng fact.

Chọn grain trước: `fact_order_lines` có **một dòng mỗi dòng hàng bán**, cùng khóa (`order_id`, `line_no`). Từ đơn 101 có hai dòng, từ 102 có một dòng. Các số đo phù hợp ở cấp này là qty và `line_amount` = qty × `sale_price`. `dim_date` cho biết ngày thuộc tháng nào; `dim_product` cho biết sản phẩm thuộc nhóm nào. Các bảng dim dùng để lọc và gom, còn fact chứa khoản được cộng.

![Sơ đồ sao. Fact ở cấp dòng hàng, nối vào dim_date theo sale_date và dim_product theo product_id.](/images/lessons/sql-order-star-schema.svg)

Đoạn SQL dưới đây dựng fact từ dòng hàng và ngày đặt của bảng đơn. Tiền ở đây chỉ tính tiền hàng, nên lấy số lượng nhân với giá lúc bán để ra 10, 20 và 6. Đọc bằng mắt trước: hai dòng của PEN cùng Stationery nên cộng 10 + 6. Một dòng BOOK thuộc Books nên giữ 20.

```sql runnable
WITH source_orders(order_id, ordered_on) AS (
    VALUES (101, DATE '2026-02-01'), (102, DATE '2026-02-03')
), source_lines(order_id, line_no, product_id, qty, sale_price) AS (
    VALUES (101, 1, 'PEN', 2, 5), (101, 2, 'BOOK', 1, 20), (102, 1, 'PEN', 1, 6)
), source_products(product_id, category_id) AS (
    VALUES ('PEN', 10), ('BOOK', 20)
), source_categories(category_id, category_name) AS (
    VALUES (10, 'Stationery'), (20, 'Books')
), fact_order_lines AS (
    SELECT l.order_id, l.line_no, o.ordered_on AS sale_date,
           l.product_id, l.qty, l.qty * l.sale_price AS line_amount
    FROM source_lines AS l
    JOIN source_orders AS o ON o.order_id = l.order_id
), dim_date(sale_date, sale_month) AS (
    VALUES (DATE '2026-02-01', DATE '2026-02-01'),
           (DATE '2026-02-03', DATE '2026-02-01')
), dim_product AS (
    SELECT p.product_id, c.category_name
    FROM source_products AS p
    JOIN source_categories AS c ON c.category_id = p.category_id
)
SELECT d.sale_month, p.category_name, SUM(f.line_amount) AS revenue,
       COUNT(DISTINCT f.order_id) AS orders_with_category
FROM fact_order_lines AS f
JOIN dim_date AS d ON d.sale_date = f.sale_date
JOIN dim_product AS p ON p.product_id = f.product_id
GROUP BY d.sale_month, p.category_name
ORDER BY d.sale_month, p.category_name;
```

| sale_month | category_name | revenue | orders_with_category |
| --- | --- | ---: | ---: |
| 2026-02-01 | Books | 20 | 1 |
| 2026-02-01 | Stationery | 16 | 2 |

Tổng doanh thu là 36. Số đơn toàn cửa hàng là 2, tính trực tiếp trên hai mã 101 và 102. Cộng số đơn ở hai nhóm ra 3 vì đơn 101 xuất hiện ở cả Books và Stationery. Đây là lỗi dễ gặp khi báo cáo có nhiều cấp tổng. Mỗi đại lượng cần xác định có cộng xuyên các nhóm được không. Nếu việc chuyển PEN sang danh mục khác không được phép viết lại lịch sử, hãy nạp dimension theo danh mục tại thời điểm bán hoặc giữ phiên bản danh mục phù hợp với từng fact.

[IBM Informix — Normalization rules](https://www.ibm.com/docs/en/informix-servers/12.10.0?topic=SSGU8G_12.1.0%2Fcom.ibm.ddi.doc%2Fids_ddi_191.htm)

[Kimball Group — Grain và quy trình thiết kế mô hình chiều](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/four-4-step-design-process/)
