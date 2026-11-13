# DATASET — Chalkline Store (`sales_orders_v1`)

Tài liệu này được sinh tự động từ `content/datasets.json` (metadata công khai mà bài học dùng) và từ chính database PostgreSQL 16 đã seed (revision 1). Số liệu, giá trị mẫu và các trường hợp đặc biệt dưới đây là dữ liệu thật, không phải ước đoán. Mọi bài tập SQL được chấm trên đúng dữ liệu này.

- Dataset ID: `sales_orders_v1` · seed revision: `1` · tiền tệ: USD · múi giờ báo cáo: UTC
- Tên hiển thị: Chalkline Store
- Runner chỉ đọc (read-only): chỉ chạy được câu `SELECT` trên các bảng trong `allowed_tables` của bài tập.
- Cột giá sản phẩm là `products.unit_price` (không có cột `price`).

## Số dòng mỗi bảng

| Bảng | Số dòng | Mô tả |
| --- | ---: | --- |
| `customers` | 30 | Hồ sơ khách hàng của cửa hàng. |
| `stores` | 4 | Các cửa hàng ghi nhận đơn bán hàng. |
| `employees` | 16 | Nhân viên làm việc tại cửa hàng và quan hệ quản lý trực tiếp. |
| `categories` | 10 | Danh mục sản phẩm, có thể lồng theo cấp cha và cấp con. |
| `products` | 30 | Sản phẩm được bán và phân loại trong cửa hàng. |
| `vendors` | 8 | Nhà cung cấp sản phẩm cho hệ thống cửa hàng. |
| `product_vendors` | 46 | Liên kết nhiều-nhiều giữa sản phẩm và nhà cung cấp. |
| `orders` | 120 | Đơn hàng do khách đặt tại một cửa hàng. |
| `order_items` | 238 | Các dòng sản phẩm và giá bán được chốt tại thời điểm đặt hàng. |
| `payments` | 75 | Các khoản thu và hoàn tiền gắn với đơn hàng. |

## Quan hệ (khóa ngoại)

- `orders.customer_id → customers.customer_id`
- `employees.store_id → stores.store_id`
- `employees.manager_id → employees.employee_id`
- `categories.parent_category_id → categories.category_id`
- `products.category_id → categories.category_id`
- `product_vendors.product_id → products.product_id`
- `product_vendors.vendor_id → vendors.vendor_id`
- `orders.store_id → stores.store_id`
- `orders.employee_id → employees.employee_id`
- `order_items.order_id → orders.order_id`
- `order_items.product_id → products.product_id`
- `payments.order_id → orders.order_id`
- `payments.(order_id, refund_of_payment_id) → payments.(order_id, payment_id)`

## Bảng và cột

Kiểu dữ liệu ghi theo PostgreSQL. PK = khóa chính, FK = khóa ngoại. Cột “NULL thật” là số dòng đang NULL trong seed (chỉ ghi cho cột có NULL).

### `customers`

Hồ sơ khách hàng của cửa hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `customer_id` | integer | PK |  | Mã định danh duy nhất của khách hàng. |
| `name` | text |  |  | Tên hiển thị của khách hàng. |
| `email` | text |  | 2 | Địa chỉ email liên hệ; có thể chưa được cung cấp. |
| `phone` | text |  | 15 | Số điện thoại liên hệ; có thể chưa được cung cấp. |
| `city` | text |  | 2 | Thành phố cư trú; có thể chưa xác định. |
| `joined_on` | date |  |  | Ngày khách hàng tham gia. |
| `is_active` | boolean |  |  | Cho biết hồ sơ khách hàng còn hoạt động. |

5 dòng đầu (theo `customer_id`):

| customer_id | name | email | phone | city | joined_on | is_active |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Alex Rivers | NULL | +1-202-555-0001 | NULL | 2020-01-01 | True |
| 2 | Alex Rivers | NULL | NULL | NULL | 2020-01-01 | True |
| 3 |   ALEX RIVERS   | customer3@example.test | +1-202-555-0003 | New York | 2020-01-01 | True |
| 4 | Customer 4 | customer4@example.test | NULL | Boston | 2020-01-01 | True |
| 5 | Customer 5 | customer5@example.test | +1-202-555-0005 | New York | 2020-01-01 | True |

### `stores`

Các cửa hàng ghi nhận đơn bán hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `store_id` | integer | PK |  | Mã định danh duy nhất của cửa hàng. |
| `store_code` | varchar(30) |  |  | Mã cửa hàng duy nhất. |
| `name` | text |  |  | Tên hiển thị của cửa hàng. |
| `city` | text |  |  | Thành phố đặt cửa hàng. |
| `opened_on` | date |  |  | Ngày cửa hàng bắt đầu hoạt động. |
| `is_active` | boolean |  |  | Cho biết cửa hàng còn nhận đơn mới. |

5 dòng đầu (theo `store_id`):

| store_id | store_code | name | city | opened_on | is_active |
| --- | --- | --- | --- | --- | --- |
| 1 | STORE-NY | North Store | New York | 2020-01-01 | True |
| 2 | STORE-BOS | East Store | Boston | 2020-01-01 | True |
| 3 | STORE-SEA | West Store | Seattle | 2020-01-01 | True |
| 4 | STORE-AUS | Training Store | Austin | 2020-01-01 | True |

### `employees`

Nhân viên làm việc tại cửa hàng và quan hệ quản lý trực tiếp.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `employee_id` | integer | PK |  | Mã định danh duy nhất của nhân viên. |
| `store_id` | integer | FK |  | Cửa hàng nhân viên được phân công. |
| `manager_id` | integer | FK | 4 | Mã nhân viên quản lý trực tiếp; NULL nếu là người đứng đầu. |
| `name` | text |  |  | Tên hiển thị của nhân viên. |
| `email` | text |  |  | Địa chỉ email công việc duy nhất. |
| `job_title` | text |  |  | Chức danh công việc. |
| `hired_on` | date |  |  | Ngày bắt đầu làm việc. |
| `salary` | numeric(12,2) |  | 6 | Lương tháng tính bằng USD; NULL nếu chưa công bố. |
| `is_active` | boolean |  |  | Cho biết nhân viên còn hoạt động. |

5 dòng đầu (theo `employee_id`):

| employee_id | store_id | manager_id | name | email | job_title | hired_on | salary | is_active |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | NULL | Employee 1 | employee1@example.test | Manager | 2020-01-01 | 5000.00 | True |
| 2 | 1 | NULL | Employee 2 | employee2@example.test | Manager | 2020-01-01 | 5000.00 | True |
| 3 | 1 | 2 | Employee 3 | employee3@example.test | Associate | 2020-01-01 | 4000.00 | True |
| 4 | 1 | 3 | Employee 4 | employee4@example.test | Associate | 2020-01-01 | 0.00 | True |
| 5 | 2 | 1 | Employee 5 | employee5@example.test | Associate | 2020-01-01 | NULL | True |

### `categories`

Danh mục sản phẩm, có thể lồng theo cấp cha và cấp con.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `category_id` | integer | PK |  | Mã định danh duy nhất của danh mục. |
| `parent_category_id` | integer | FK | 4 | Danh mục cấp cha; NULL nếu là danh mục gốc. |
| `category_code` | varchar(30) |  |  | Mã danh mục duy nhất. |
| `name` | text |  |  | Tên hiển thị của danh mục. |
| `is_active` | boolean |  |  | Cho biết danh mục còn được sử dụng. |

5 dòng đầu (theo `category_id`):

| category_id | parent_category_id | category_code | name | is_active |
| --- | --- | --- | --- | --- |
| 1 | NULL | RETAIL | Retail | True |
| 2 | 1 | HOME | Home | True |
| 3 | 2 | KITCHEN | Kitchen | True |
| 4 | NULL | OUTDOOR | Outdoor | True |
| 5 | 4 | SPORTS | Sports | True |

### `products`

Sản phẩm được bán và phân loại trong cửa hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `product_id` | integer | PK |  | Mã định danh duy nhất của sản phẩm. |
| `category_id` | integer | FK |  | Danh mục của sản phẩm. |
| `sku` | varchar(40) |  |  | Mã SKU duy nhất của sản phẩm. |
| `name` | text |  |  | Tên hiển thị của sản phẩm. |
| `unit_price` | numeric(12,2) |  |  | Giá niêm yết cho một đơn vị, tính bằng USD. |
| `stock_quantity` | integer |  |  | Số lượng sản phẩm hiện có trong kho. |
| `discontinued_on` | date |  | 29 | Ngày ngừng kinh doanh; NULL nếu vẫn còn kinh doanh. |
| `is_active` | boolean |  |  | Cho biết sản phẩm có thể được bán. |

5 dòng đầu (theo `product_id`):

| product_id | category_id | sku | name | unit_price | stock_quantity | discontinued_on | is_active |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | SKU-001 | Product 1 | 75.00 | 101 | NULL | True |
| 2 | 6 | SKU-002 | Product 2 | 30.00 | 102 | NULL | True |
| 3 | 8 | SKU-003 | Product 3 | 40.00 | 103 | NULL | True |
| 4 | 10 | SKU-004 | Product 4 | 50.00 | 104 | NULL | True |
| 5 | 3 | SKU-005 | Product 5 | 10.00 | 105 | NULL | True |

### `vendors`

Nhà cung cấp sản phẩm cho hệ thống cửa hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `vendor_id` | integer | PK |  | Mã định danh duy nhất của nhà cung cấp. |
| `vendor_code` | varchar(30) |  |  | Mã nhà cung cấp duy nhất. |
| `name` | text |  |  | Tên hiển thị của nhà cung cấp. |
| `contact_email` | text |  | 2 | Địa chỉ email liên hệ; có thể chưa có. |
| `city` | text |  | 2 | Thành phố của nhà cung cấp; có thể chưa xác định. |
| `is_active` | boolean |  |  | Cho biết nhà cung cấp còn hoạt động. |

5 dòng đầu (theo `vendor_id`):

| vendor_id | vendor_code | name | contact_email | city | is_active |
| --- | --- | --- | --- | --- | --- |
| 1 | VENDOR-1 | Alex Rivers | NULL | NULL | True |
| 2 | VENDOR-2 | Alex Rivers | NULL | NULL | True |
| 3 | VENDOR-3 | Vendor 3 | vendor3@example.test | Portland | True |
| 4 | VENDOR-4 | Vendor 4 | vendor4@example.test | Boston | True |
| 5 | VENDOR-5 | Vendor 5 | vendor5@example.test | Portland | True |

### `product_vendors`

Liên kết nhiều-nhiều giữa sản phẩm và nhà cung cấp.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `product_id` | integer | PK |  | Sản phẩm do nhà cung cấp này cung ứng. |
| `vendor_id` | integer | PK |  | Nhà cung cấp cung ứng sản phẩm. |
| `vendor_sku` | varchar(60) |  |  | Mã sản phẩm theo danh mục của nhà cung cấp; có thể chưa có. |
| `unit_cost` | numeric(12,2) |  |  | Giá vốn cho một đơn vị, tính bằng USD. |
| `lead_time_days` | integer |  | 10 | Số ngày dự kiến để giao hàng; có thể chưa biết. |
| `is_preferred` | boolean |  |  | Cho biết đây có phải nhà cung cấp ưu tiên của sản phẩm. |

5 dòng đầu (theo `product_id`):

| product_id | vendor_id | vendor_sku | unit_cost | lead_time_days | is_preferred |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | VP-1-1 | 11.00 | 3 | True |
| 1 | 2 | VP-1-2 | 11.00 | 3 | False |
| 2 | 2 | VP-2-2 | 12.00 | 4 | True |
| 2 | 3 | VP-2-3 | 12.00 | 4 | False |
| 3 | 3 | VP-3-3 | 13.00 | 5 | False |

### `orders`

Đơn hàng do khách đặt tại một cửa hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `order_id` | integer | PK |  | Mã định danh duy nhất của đơn hàng. |
| `order_number` | varchar(40) |  |  | Mã đơn hàng duy nhất để tra cứu. |
| `customer_id` | integer | FK | 1 | Khách hàng đặt đơn; NULL nếu không xác định. |
| `store_id` | integer | FK |  | Cửa hàng ghi nhận đơn hàng. |
| `employee_id` | integer | FK | 12 | Nhân viên phụ trách; NULL nếu đơn trực tuyến. |
| `ordered_at` | timestamptz |  |  | Thời điểm đơn hàng được tạo. |
| `status` | text |  |  | Trạng thái hiện tại của đơn hàng. |
| `shipped_at` | timestamptz |  | 57 | Thời điểm đơn được gửi đi; NULL nếu chưa gửi. |
| `delivered_at` | timestamptz |  | 84 | Thời điểm đơn được giao; NULL nếu chưa giao. |
| `cancelled_at` | timestamptz |  | 94 | Thời điểm đơn bị hủy; NULL nếu chưa hủy. |
| `total` | numeric(18,2) |  |  | Tổng giá trị các dòng hàng của đơn, tính bằng USD. |
| `notes` | text |  | 119 | Ghi chú không nhạy cảm về đơn hàng; có thể không có. |

5 dòng đầu (theo `order_id`):

| order_id | order_number | customer_id | store_id | employee_id | ordered_at | status | shipped_at | delivered_at | cancelled_at | total | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ORDER-0001 | 2 | 1 | 1 | 2024-01-15 10:00:00+00:00 | completed | 2024-01-16 10:00:00+00:00 | 2024-01-17 10:00:00+00:00 | NULL | 150.00 | Synthetic historical transfer and partial refund fixture |
| 2 | ORDER-0002 | 3 | 3 | 7 | 2024-01-15 10:00:00+00:00 | completed | 2024-01-16 10:00:00+00:00 | 2024-01-17 10:00:00+00:00 | NULL | 100.00 | NULL |
| 3 | ORDER-0003 | 4 | 1 | 2 | 2024-02-29 10:00:00+00:00 | completed | 2024-03-01 10:00:00+00:00 | 2024-03-02 10:00:00+00:00 | NULL | 99.99 | NULL |
| 4 | ORDER-0004 | 5 | 2 | 1 | 2024-03-31 10:00:00+00:00 | shipped | 2024-04-01 10:00:00+00:00 | NULL | NULL | 100.00 | NULL |
| 5 | ORDER-0005 | 6 | 3 | 7 | 2024-04-01 10:00:00+00:00 | placed | NULL | NULL | NULL | 100.01 | NULL |

### `order_items`

Các dòng sản phẩm và giá bán được chốt tại thời điểm đặt hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `order_id` | integer | PK |  | Đơn hàng chứa dòng sản phẩm này. |
| `line_number` | integer | PK |  | Số thứ tự dòng trong đơn hàng. |
| `product_id` | integer | FK |  | Sản phẩm được đặt. |
| `quantity` | integer |  |  | Số lượng sản phẩm trong dòng hàng. |
| `unit_price` | numeric(12,2) |  |  | Giá bán một đơn vị tại thời điểm đặt, tính bằng USD. |
| `discount_amount` | numeric(18,2) |  |  | Tổng mức giảm giá của dòng hàng, tính bằng USD. |
| `unit_cost` | numeric(12,2) |  | 3 | Giá vốn một đơn vị tại thời điểm đặt; NULL nếu chưa biết. |
| `line_total` | numeric(18,2) |  |  | Thành tiền dòng hàng sau giảm giá, được tính tự động. |

5 dòng đầu (theo `order_id`):

| order_id | line_number | product_id | quantity | unit_price | discount_amount | unit_cost | line_total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 2 | 60.00 | 20.00 | 30.00 | 100.00 |
| 1 | 2 | 2 | 1 | 50.00 | 0.00 | 30.00 | 50.00 |
| 2 | 1 | 2 | 1 | 50.00 | 0.00 | 30.00 | 50.00 |
| 2 | 2 | 2 | 1 | 50.00 | 0.00 | 30.00 | 50.00 |
| 3 | 1 | 3 | 1 | 50.00 | 0.00 | NULL | 50.00 |

### `payments`

Các khoản thu và hoàn tiền gắn với đơn hàng.

| Cột | Kiểu | Khóa | NULL thật | Ý nghĩa |
| --- | --- | --- | ---: | --- |
| `payment_id` | integer | PK |  | Mã định danh duy nhất của giao dịch thanh toán. |
| `order_id` | integer | FK |  | Đơn hàng liên quan đến giao dịch. |
| `refund_of_payment_id` | integer | FK | 70 | Khoản thanh toán gốc được hoàn; NULL nếu không phải hoàn tiền. |
| `type` | text |  |  | Loại giao dịch: thu tiền hoặc hoàn tiền. |
| `status` | text |  |  | Trạng thái xử lý giao dịch. |
| `method` | text |  |  | Phương thức thanh toán. |
| `amount` | numeric(18,2) |  |  | Số tiền giao dịch, tính bằng USD. |
| `requested_at` | timestamptz |  |  | Thời điểm yêu cầu thanh toán hoặc hoàn tiền. |
| `processed_at` | timestamptz |  | 2 | Thời điểm giao dịch được xử lý; NULL nếu chưa xử lý. |
| `provider_reference` | varchar(100) |  | 1 | Mã tham chiếu giả lập từ đơn vị xử lý; có thể chưa có. |
| `failure_reason` | text |  | 73 | Lý do giao dịch thất bại; chỉ có khi cần ghi nhận. |

5 dòng đầu (theo `payment_id`):

| payment_id | order_id | refund_of_payment_id | type | status | method | amount | requested_at | processed_at | provider_reference | failure_reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 1 | NULL | charge | succeeded | card | 150.00 | 2024-01-15 10:00:00+00:00 | 2024-01-15 10:05:00+00:00 | DEMO-CHARGE-1 | NULL |
| 11 | 1 | 10 | refund | succeeded | card | 20.00 | 2024-02-10 10:00:00+00:00 | 2024-02-10 10:05:00+00:00 | DEMO-REFUND-1 | NULL |
| 12 | 1 | 10 | refund | succeeded | card | 10.00 | 2024-02-11 10:00:00+00:00 | 2024-02-11 10:05:00+00:00 | DEMO-REFUND-2 | NULL |
| 20 | 2 | NULL | charge | succeeded | card | 100.00 | 2024-01-15 10:00:00+00:00 | 2024-01-15 10:05:00+00:00 | DEMO-CHARGE-2 | NULL |
| 30 | 3 | NULL | charge | succeeded | card | 99.99 | 2024-02-29 10:00:00+00:00 | 2024-02-29 10:05:00+00:00 | DEMO-CHARGE-3 | NULL |

## Giá trị và trường hợp đặc biệt hay dùng khi ra đề

### Trạng thái đơn hàng (`orders.status`)

```sql
SELECT status, COUNT(*) FROM orders GROUP BY status ORDER BY status;
```

| status | count |
| --- | --- |
| cancelled | 26 |
| completed | 36 |
| draft | 1 |
| placed | 30 |
| shipped | 27 |

### Thành phố khách hàng (`customers.city`, gồm NULL)

```sql
SELECT city, COUNT(*) FROM customers GROUP BY city ORDER BY city NULLS LAST;
```

| city | count |
| --- | --- |
| Boston | 14 |
| New York | 14 |
| NULL | 2 |

### Khách có tên giống "Alex Rivers" (khác hoa/khoảng trắng)

```sql
SELECT customer_id, name, email FROM customers WHERE LOWER(TRIM(name)) = 'alex rivers' ORDER BY customer_id;
```

| customer_id | name | email |
| --- | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 3 |   ALEX RIVERS   | customer3@example.test |

### Đơn không gắn khách hàng (`orders.customer_id IS NULL`)

```sql
SELECT order_id, order_number, status FROM orders WHERE customer_id IS NULL ORDER BY order_id;
```

| order_id | order_number | status |
| --- | --- | --- |
| 7 | ORDER-0007 | placed |

### Phân bố giá sản phẩm (`products.unit_price`)

```sql
SELECT unit_price, COUNT(*) FROM products GROUP BY unit_price ORDER BY unit_price;
```

| unit_price | count |
| --- | --- |
| 0.00 | 1 |
| 10.00 | 5 |
| 20.00 | 5 |
| 30.00 | 6 |
| 40.00 | 6 |
| 50.00 | 6 |
| 75.00 | 1 |

### Phương thức và trạng thái thanh toán

```sql
SELECT method, status, COUNT(*) FROM payments GROUP BY method, status ORDER BY method, status;
```

| method | status | count |
| --- | --- | --- |
| bank_transfer | pending | 1 |
| card | failed | 1 |
| card | pending | 1 |
| card | succeeded | 71 |
| cash | failed | 1 |

### Danh mục cha/con (`categories.parent_category_id`)

```sql
SELECT category_id, category_code, name, parent_category_id FROM categories ORDER BY category_id;
```

| category_id | category_code | name | parent_category_id |
| --- | --- | --- | --- |
| 1 | RETAIL | Retail | NULL |
| 2 | HOME | Home | 1 |
| 3 | KITCHEN | Kitchen | 2 |
| 4 | OUTDOOR | Outdoor | NULL |
| 5 | SPORTS | Sports | 4 |
| 6 | TEAM | Team | 5 |
| 7 | OFFICE | Office | NULL |
| 8 | WRITING | Writing | 7 |
| 9 | EMPTY | Empty category | 7 |
| 10 | CLEARANCE | Clearance | NULL |

## Lưu ý khi viết bài tập SQL

- Viết `reference_sql` rồi để server tự chạy ra kết quả mong đợi; **không** chép tay các dòng kết quả.
- Nếu đề yêu cầu thứ tự, ghi rõ `ORDER BY` trong đề và đặt `order_sensitive: true`; thêm khóa phụ (ví dụ `..., product_id`) để thứ tự không bị hòa.
- Kết quả tối đa 2000 dòng khi chấm; bảng lớn nhất (`order_items`) có 238 dòng.
- Dữ liệu cố định (seed revision 1): server từ chối chấm nếu checksum seed thay đổi.

## SQL mà runner chấp nhận (đọc từ `backend/sqlstepper/pg_policy.py`)

Bài tập SQL chạy qua một bộ biên dịch an toàn: chỉ các thành phần trong allowlist được gửi tới PostgreSQL. Đề và `reference_sql` chỉ được dùng những gì dưới đây; viết ngoài allowlist thì runner từ chối (học viên thấy “Môi trường học chưa hỗ trợ câu lệnh này”).

- **Câu lệnh:** chỉ `SELECT` (kể cả `WITH … AS` không đệ quy, subquery, `EXISTS`, `UNION`/`INTERSECT`/`EXCEPT`, `VALUES`). Không có INSERT/UPDATE/DELETE/DDL. CTE đệ quy (`WITH RECURSIVE`) **chưa hỗ trợ**.
- **Mệnh đề:** `FROM`, `JOIN` (mọi loại), `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY` (kể cả `NULLS FIRST/LAST`), `LIMIT`, `OFFSET`, `DISTINCT`, window (`OVER (PARTITION BY … ORDER BY …)`), `FILTER (WHERE …)`.
- **Toán tử:** `= <> < <= > >=`, `AND OR NOT`, `IN`, `BETWEEN`, `LIKE`, `ILIKE`, `IS [NOT] NULL`, `+ - * / %`, `||`, `CASE`, `AT TIME ZONE`, `INTERVAL`, `CAST(… AS …)` / `::`.
- **Hàm:** `ABS AVG CAST CEIL CHAR_LENGTH COALESCE CONCAT COUNT CURRENT_DATE CURRENT_TIMESTAMP CURRENT_USER DATE_TRUNC DENSE_RANK EXTRACT FIRST_VALUE FLOOR LAG LAST_VALUE LEAD LENGTH LOWER LTRIM MAX MIN NTH_VALUE NULLIF RANK REPLACE ROUND ROW_NUMBER RTRIM SUBSTRING SUM TRIM UPPER`.
- **EXTRACT/DATE_TRUNC part:** `DAY DOW EPOCH HOUR ISODOW ISOYEAR MINUTE MONTH QUARTER SECOND TIMEZONE WEEK YEAR`.
- **Kiểu khi CAST:** `BIGINT BOOLEAN CHAR DATE DECIMAL DOUBLE FLOAT INT INTERVAL SMALLINT TEXT TIMESTAMP TIMESTAMPTZ VARCHAR`.
- **Giới hạn:** tối đa 3 giây mỗi truy vấn; học viên thấy tối đa 200 dòng khi bấm “Chạy SQL”, còn lúc chấm thì server so sánh tới 2000 dòng.

Lưu ý: cửa sổ **“Xem từng bước”** của bài tập chạy trên DuckDB với một bản sao của chính dataset này (để minh họa); bài tập luôn được **chạy và chấm trên PostgreSQL**. Sandbox độc lập dùng bảng mẫu riêng, không phải dataset này.
