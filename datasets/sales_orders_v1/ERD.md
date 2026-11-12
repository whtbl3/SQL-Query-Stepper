# Chalkline — sales_orders_v1 ERD v1

> **Phase 3 implementation:** schema.sql/seed.sql đã được thêm. Trạng thái thực thi và
> giới hạn kiểm thử hiện tại ở [ENFORCEMENT.md](ENFORCEMENT.md) và
> [TEST_RESULTS.md](TEST_RESULTS.md). Phần thiết kế/kiểm kê bên dưới ghi lại quyết định
> và snapshot Phase 2; các câu “chưa triển khai” trong snapshot không thay thế báo cáo
> Phase 3. Các transaction guards phức tạp vẫn chưa triển khai.

Mô hình đích, chưa có DDL/runtime. Columns đầy đủ và constraints ở
[DATA_DICTIONARY.md](DATA_DICTIONARY.md), nghiệp vụ ở [DESIGN.md](DESIGN.md).
Mermaid dưới đây dùng cardinality từ child FK; FK cho phép parent chưa có child.

```mermaid
erDiagram
    customers o|--o{ orders : customer_id
    stores ||--o{ employees : store_id
    employees o|--o{ employees : manager_id
    categories o|--o{ categories : parent_category_id
    categories ||--o{ products : category_id
    products ||--o{ product_vendors : product_id
    vendors ||--o{ product_vendors : vendor_id
    stores ||--o{ orders : store_id
    employees o|--o{ orders : employee_id
    orders ||--o{ order_items : order_id
    products ||--o{ order_items : product_id
    orders ||--o{ payments : order_id
    payments o|--o{ payments : refund_source

    customers {
        integer customer_id PK
        text name
        text email UK
    }
    stores {
        integer store_id PK
        varchar store_code UK
    }
    employees {
        integer employee_id PK
        integer store_id FK
        integer manager_id FK
    }
    categories {
        integer category_id PK
        integer parent_category_id FK
        varchar category_code UK
    }
    products {
        integer product_id PK
        integer category_id FK
        varchar sku UK
        numeric unit_price
        integer stock_quantity
    }
    vendors {
        integer vendor_id PK
        varchar vendor_code UK
    }
    product_vendors {
        integer product_id PK, FK
        integer vendor_id PK, FK
        numeric unit_cost
    }
    orders {
        integer order_id PK
        integer customer_id FK
        integer store_id FK
        integer employee_id FK
        text status
        numeric total
    }
    order_items {
        integer order_id PK, FK
        integer line_number PK
        integer product_id FK
        numeric unit_price
        numeric line_total
    }
    payments {
        integer payment_id PK
        integer order_id FK
        integer refund_of_payment_id FK
        text type
        text status
        numeric amount
    }
```

Sơ đồ chỉ hiển thị các cột tiêu biểu. Ký hiệu zero-or-many của order_items cho phép
order draft rỗng; placed/shipped/completed bắt buộc ít nhất một line qua guard nghiệp vụ.
Self-FK refund là composite (order_id, refund_of_payment_id); source payment tồn tại
trong chính order đó. Điều kiện source là charge succeeded không thể hiện bằng nét FK.

## Danh sách FK đầy đủ

Tất cả ON UPDATE NO ACTION, NOT DEFERRABLE; khóa nhận diện không được đổi qua workflow.
RESTRICT là chặn xóa parent khi còn reference; NO ACTION không dùng thay cho chính sách
xóa bên dưới. Cascade/SET NULL là hành vi dự kiến PostgreSQL, chưa được triển khai.

| # | Child FK → parent key | Parent mỗi child | Child mỗi parent | ON DELETE | Lý do |
| --- | --- | --- | --- | --- | --- |
| 01 | orders.customer_id → customers.customer_id | 0..1 | 0..N | RESTRICT | NULL cho guest; không biến lịch sử khách thành guest khi xóa |
| 02 | employees.store_id → stores.store_id | 1 | 0..N | RESTRICT | Không xóa store còn nhân viên |
| 03 | employees.manager_id → employees.employee_id | 0..1 | 0..N | SET NULL | Xóa quản lý làm cấp dưới thành root, workflow cần review trước |
| 04 | categories.parent_category_id → categories.category_id | 0..1 | 0..N | RESTRICT | Không xóa nhánh có con |
| 05 | products.category_id → categories.category_id | 1 | 0..N | RESTRICT | Không xóa category đang có sản phẩm |
| 06 | product_vendors.product_id → products.product_id | 1 | 0..N | CASCADE | Xóa product chưa có lịch sử bán sẽ dọn link báo giá |
| 07 | product_vendors.vendor_id → vendors.vendor_id | 1 | 0..N | CASCADE | Link báo giá hiện tại không phải chứng từ lịch sử |
| 08 | orders.store_id → stores.store_id | 1 | 0..N | RESTRICT | Giữ nơi ghi nhận đơn |
| 09 | orders.employee_id → employees.employee_id | 0..1 | 0..N | SET NULL | Cho phép xóa hồ sơ nhân viên, mất attribution cá nhân; đơn vẫn giữ store |
| 10 | order_items.order_id → orders.order_id | 1 | 0..N | CASCADE | Dọn line của draft đủ điều kiện xóa |
| 11 | order_items.product_id → products.product_id | 1 | 0..N | RESTRICT | Giữ catalog key cho lịch sử bán |
| 12 | payments.order_id → orders.order_id | 1 | 0..N | RESTRICT | Không xóa order đã có payment attempt |
| 13 | payments.(order_id, refund_of_payment_id) → payments.(order_id, payment_id) | 0..1 | 0..N | RESTRICT | Không xóa source đang có refund; source cùng order |

UNIQUE(payments.order_id, payments.payment_id) hỗ trợ target composite FK #13,
dù payment_id đã là PK. `order_id` bắt buộc, refund_of_payment_id nullable ở charge.

## N:N, cây và các trường hợp không khớp

- products ↔ vendors qua product_vendors: không trùng cặp; có product nhiều vendor,
  vendor nhiều product, cả hai phía có đối tượng không có link. Tối đa một preferred.
- orders ↔ products qua order_items: cùng product có thể có nhiều line trong order,
  ví dụ giá/discount khác nhau. Không giả định JOIN theo product_id cho ra duy nhất line.
- employees.manager_id: cây/rừng nhân sự; quản lý có thể thuộc store khác.
- categories.parent_category_id: cây/rừng danh mục; sản phẩm thuộc đúng một category.
- payments.refund_of_payment_id: một charge có nhiều refund, refund không làm source cho refund
  khác. Vì vậy graph tiền có độ sâu tối đa 1, không phải một cây rollback tùy ý.
- FULL OUTER JOIN dạy trên tập customers với vendors hoặc hai bảng tổng hợp được lọc;
  không bỏ FK hoặc tạo orders mồ côi để sinh dòng không khớp.

## Xóa, lịch sử và truy cập tương lai

FK actions không đồng nghĩa được phép xóa mọi row. Workflow cấm xóa final payments,
cấm xóa order ngoài draft chưa có payments; soft-disable dùng is_active cho catalog/
nhân viên. SET NULL có thể làm mất attribution; Q09 phải được review trước production.
Cascade xóa product_vendors không thay đổi unit_cost snapshot của line đã bán.

Trong workspace Advanced riêng, bài học có thể thử xóa để thấy CASCADE/SET NULL/RESTRICT,
rollback và reset sau đó. Không chạy DDL/DML trên baseline dùng chung. Sau này quyền
DB thực và workflow guard mới bảo vệ rules; hình ERD không phải cơ chế bảo mật.
