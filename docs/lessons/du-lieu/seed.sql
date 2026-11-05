-- =====================================================================
-- The course's shared data: a small shop and its staff (spec 048).
-- Money in US dollars. Orders: 01/2024 – 12/2024.
-- Tables: departments, employees, categories, suppliers, products,
--         customers, orders, order_items, reviews, months
-- Each table holds just enough rows for each case once (the author, 2026-11-05): NULLs,
-- equal salaries, a customer who never bought, a product never sold, products
-- with no review, a department with no one, an employee with no department, a 3-level
-- manager tree, badly typed customer names, months with no order.
-- The text after "--" on a column line is its description, shown with the schema.
-- =====================================================================

CREATE TABLE departments (
    department_id   INTEGER PRIMARY KEY,     -- Mã phòng ban
    department_name VARCHAR NOT NULL,        -- Tên phòng ban
    location        VARCHAR                  -- Thành phố đặt văn phòng
);

INSERT INTO departments (department_id, department_name, location) VALUES
    (1, 'Management',  'New York'),
    (2, 'Sales',       'New York'),
    (3, 'Engineering', 'San Francisco'),
    (4, 'Legal',       'New York');          -- no one works here yet

CREATE TABLE employees (
    employee_id   INTEGER PRIMARY KEY,       -- Mã nhân viên
    full_name     VARCHAR NOT NULL,          -- Họ tên
    email         VARCHAR,                   -- Email công ty
    phone         VARCHAR,                   -- Số điện thoại, NULL nếu chưa có
    department_id INTEGER REFERENCES departments (department_id), -- Phòng ban, NULL nếu chưa phân phòng
    job_title     VARCHAR NOT NULL,          -- Chức danh
    salary        INTEGER NOT NULL,          -- Lương tháng (đô la)
    hire_date     DATE NOT NULL,             -- Ngày vào làm
    manager_id    INTEGER                    -- Mã người quản lý trực tiếp, NULL nếu là người đứng đầu
);

INSERT INTO employees (employee_id, full_name, email, phone, department_id, job_title, salary, hire_date, manager_id) VALUES
    (1, 'Grace Hopper', 'grace.hopper@shop.com', '555-0101', 1,    'Chief Executive',     12000, DATE '2015-03-01', NULL),
    (2, 'Henry Ford',   'henry.ford@shop.com',   '555-0102', 2,    'Head of Sales',        7000, DATE '2016-06-15', 1),
    (3, 'Ada Lovelace', 'ada.lovelace@shop.com', '555-0103', 3,    'Head of Engineering',  7600, DATE '2016-09-01', 1),
    (4, 'Lucy Grant',   'lucy.grant@shop.com',   '555-0104', 2,    'Sales Rep',            3000, DATE '2019-04-01', 2),
    (5, 'Ben Ortiz',    'ben.ortiz@shop.com',    '555-0105', 2,    'Sales Rep',            3000, DATE '2020-07-15', 2),
    (6, 'Sam Patel',    'sam.patel@shop.com',    '555-0106', 3,    'Software Engineer',    5600, DATE '2019-10-05', 3),
    (7, 'Nora Kim',     'nora.kim@shop.com',     NULL,       3,    'QA Engineer',          5000, DATE '2022-01-17', 3),
    (8, 'Leo Russo',    'leo.russo@shop.com',    NULL,       NULL, 'Intern',               1200, DATE '2024-06-02', 3);

CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY,       -- Mã danh mục
    category_name VARCHAR NOT NULL,          -- Tên danh mục
    parent_id     INTEGER                    -- Danh mục cha, NULL nếu là danh mục gốc
);

INSERT INTO categories (category_id, category_name, parent_id) VALUES
    (1, 'Clothing',    NULL),
    (2, 'Electronics', NULL),
    (3, 'Home',        NULL),               -- no product yet
    (4, 'Tops',        1),
    (5, 'Phones',      2);

CREATE TABLE suppliers (
    supplier_id   INTEGER PRIMARY KEY,       -- Mã nhà cung cấp
    supplier_name VARCHAR NOT NULL,          -- Tên nhà cung cấp
    contact_name  VARCHAR,                   -- Người liên hệ, NULL nếu chưa có
    phone         VARCHAR,                   -- Số điện thoại, NULL nếu chưa có
    city          VARCHAR                    -- Thành phố
);

INSERT INTO suppliers (supplier_id, supplier_name, contact_name, phone, city) VALUES
    (1, 'Northwind Apparel', 'Emma Stone',   '555-0201', 'New York'),
    (2, 'Bolt Electronics',  'Jack Miller',  '555-0202', 'San Francisco'),
    (3, 'Pixel Parts',       'Liam Davis',   NULL,       'Austin'),
    (4, 'Linen & Co.',       NULL,           '555-0204', 'Boston');

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,        -- Mã sản phẩm
    product_name VARCHAR NOT NULL,           -- Tên sản phẩm
    category_id  INTEGER REFERENCES categories (category_id), -- Danh mục
    supplier_id  INTEGER REFERENCES suppliers (supplier_id),  -- Nhà cung cấp, NULL nếu chưa rõ
    price        INTEGER,                    -- Giá bán (đô la), NULL nếu chưa có giá
    stock        INTEGER NOT NULL            -- Số lượng còn trong kho
);

INSERT INTO products (product_id, product_name, category_id, supplier_id, price, stock) VALUES
    (1, 'Basic T-Shirt', 4, 1,    15,   120),
    (2, 'Linen Shirt',   4, 4,    32,    45),
    (3, 'Rain Jacket',   1, 1,    45,     0),   -- out of stock
    (4, 'Denim Jeans',   1, 1,    42,    60),
    (5, 'Nova Phone',    5, 2,    599,   25),
    (6, 'Phone Case',    2, 3,    12,   200),
    (7, 'USB-C Cable',   2, NULL, 9,    300),   -- supplier not known
    (8, 'Wool Sweater',  1, 1,    NULL,  50);    -- no price yet, never sold

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,         -- Mã khách hàng
    full_name   VARCHAR NOT NULL,            -- Họ tên (vài tên được nhập chưa chuẩn)
    email       VARCHAR,                     -- Email, NULL nếu chưa có
    phone       VARCHAR,                     -- Số điện thoại, NULL nếu chưa có
    city        VARCHAR,                     -- Thành phố
    joined_date DATE NOT NULL                -- Ngày đăng ký
);

INSERT INTO customers (customer_id, full_name, email, phone, city, joined_date) VALUES
    (1, 'Alice Carter',  'alice.carter@mail.com', '555-1001', 'New York', DATE '2023-01-15'),
    (2, 'bob martin',    NULL,                    '555-1002', 'Chicago',  DATE '2023-02-20'),
    (3, '  Carol White', 'carol.white@mail.com',  NULL,       'Boston',   DATE '2023-03-05'),
    (4, 'DANA LEE ',     'Dana.Lee@Mail.com',     '555-1004', 'New York', DATE '2023-04-10'),
    (5, 'Evan  Brooks',  'evan.brooks@mail.com',  '555-1005', 'Austin',   DATE '2023-05-12'),
    (6, 'Julia Adams',   NULL,                    NULL,       'Austin',   DATE '2024-02-14');   -- never bought

CREATE TABLE orders (
    order_id       INTEGER PRIMARY KEY,      -- Mã đơn hàng
    customer_id    INTEGER NOT NULL REFERENCES customers (customer_id), -- Khách đặt đơn
    employee_id    INTEGER REFERENCES employees (employee_id),          -- Nhân viên phụ trách, NULL nếu đặt online
    order_date     DATE NOT NULL,            -- Ngày đặt
    delivered_date DATE,                     -- Ngày giao, NULL nếu chưa giao
    status         VARCHAR NOT NULL,         -- delivered, shipping, pending hoặc cancelled
    payment_method VARCHAR NOT NULL,         -- cod, card hoặc bank
    total_amount   INTEGER                   -- Tổng tiền đơn (đô la), tính từ order_items
);

INSERT INTO orders (order_id, customer_id, employee_id, order_date, delivered_date, status, payment_method) VALUES
    (1,  1, 4,    DATE '2024-01-05', DATE '2024-01-08', 'delivered', 'cod'),
    (2,  2, 5,    DATE '2024-02-18', DATE '2024-02-22', 'delivered', 'card'),
    (3,  3, NULL, DATE '2024-03-02', DATE '2024-03-09', 'delivered', 'bank'),
    (4,  4, 4,    DATE '2024-04-11', DATE '2024-04-14', 'delivered', 'card'),
    (5,  1, 2,    DATE '2024-05-20', DATE '2024-05-23', 'delivered', 'card'),
    (6,  5, NULL, DATE '2024-06-07', NULL,              'cancelled', 'cod'),
    (7,  2, NULL, DATE '2024-08-03', DATE '2024-08-10', 'delivered', 'bank'),
    (8,  4, 4,    DATE '2024-10-21', DATE '2024-10-24', 'delivered', 'card'),
    (9,  1, 5,    DATE '2024-11-28', NULL,              'shipping',  'card'),
    (10, 3, NULL, DATE '2024-12-18', NULL,              'pending',   'bank');

CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders (order_id),     -- Đơn hàng
    product_id INTEGER NOT NULL REFERENCES products (product_id), -- Sản phẩm
    quantity   INTEGER NOT NULL,             -- Số lượng
    unit_price INTEGER NOT NULL,             -- Giá lúc bán (đô la)
    PRIMARY KEY (order_id, product_id)
);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 2, 15),   (1, 6, 1, 12),
    (2, 5, 1, 599),
    (3, 2, 1, 32),
    (4, 3, 1, 45),   (4, 4, 1, 42),
    (5, 7, 3, 9),    (5, 1, 1, 15),
    (6, 5, 1, 599),
    (7, 4, 2, 42),
    (8, 1, 3, 15),   (8, 2, 1, 32),
    (9, 6, 2, 12),
    (10, 7, 4, 9);

-- Each order's total = the sum of quantity × unit price of its items
UPDATE orders
SET total_amount = (
    SELECT SUM(oi.quantity * oi.unit_price)
    FROM order_items AS oi
    WHERE oi.order_id = orders.order_id
);

CREATE TABLE reviews (
    review_id   INTEGER PRIMARY KEY,         -- Mã đánh giá
    product_id  INTEGER NOT NULL REFERENCES products (product_id),   -- Sản phẩm được đánh giá
    customer_id INTEGER NOT NULL REFERENCES customers (customer_id), -- Khách viết đánh giá
    rating      INTEGER NOT NULL,            -- Số sao, từ 1 đến 5
    review_date DATE NOT NULL,               -- Ngày đánh giá
    comment     VARCHAR                      -- Nhận xét, NULL nếu khách chỉ chấm sao
);

INSERT INTO reviews (review_id, product_id, customer_id, rating, review_date, comment) VALUES
    (1, 1, 1, 5, DATE '2024-01-12', 'Soft and comfy'),
    (2, 5, 2, 4, DATE '2024-02-28', NULL),
    (3, 2, 3, 2, DATE '2024-03-15', 'Shrinks after washing'),
    (4, 3, 4, 3, DATE '2024-04-20', NULL),
    (5, 4, 1, 4, DATE '2024-07-20', 'Good fit');

-- A calendar: one row per month of 2024
CREATE TABLE months (
    month_start DATE PRIMARY KEY,            -- Ngày đầu tháng
    year        INTEGER NOT NULL,            -- Năm
    month       INTEGER NOT NULL,            -- Tháng (1 đến 12)
    quarter     INTEGER NOT NULL             -- Quý (1 đến 4)
);

INSERT INTO months (month_start, year, month, quarter) VALUES
    (DATE '2024-01-01', 2024, 1, 1),  (DATE '2024-02-01', 2024, 2, 1),  (DATE '2024-03-01', 2024, 3, 1),
    (DATE '2024-04-01', 2024, 4, 2),  (DATE '2024-05-01', 2024, 5, 2),  (DATE '2024-06-01', 2024, 6, 2),
    (DATE '2024-07-01', 2024, 7, 3),  (DATE '2024-08-01', 2024, 8, 3),  (DATE '2024-09-01', 2024, 9, 3),
    (DATE '2024-10-01', 2024, 10, 4), (DATE '2024-11-01', 2024, 11, 4), (DATE '2024-12-01', 2024, 12, 4);
