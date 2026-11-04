-- =====================================================================
-- Bộ dữ liệu chung của khóa học SQL (cửa hàng + nhân sự)
-- Tiền tệ: nghìn đồng (150 = 150.000 đ). Dữ liệu đơn hàng: 01/2024 – 12/2025.
-- Bảng: departments, employees, categories, suppliers, products,
--       customers, orders, order_items, reviews, months
-- Dữ liệu cố ý có: NULL, giá trùng, khách chưa mua, sản phẩm chưa bán,
-- sản phẩm chưa có đánh giá, phòng ban chưa có nhân viên, nhân viên chưa
-- có phòng ban, cây quản lý 4 cấp, tên khách hàng "bẩn", tháng không có đơn.
-- =====================================================================

CREATE TABLE departments (
    department_id   INTEGER PRIMARY KEY,
    department_name VARCHAR NOT NULL,
    location        VARCHAR
);

INSERT INTO departments (department_id, department_name, location) VALUES
    (1, 'Ban Giám đốc', 'Hà Nội'),
    (2, 'Kinh doanh',   'Hà Nội'),
    (3, 'Kỹ thuật',     'TP. Hồ Chí Minh'),
    (4, 'Marketing',    'TP. Hồ Chí Minh'),
    (5, 'Kho vận',      'Đà Nẵng'),
    (6, 'Pháp chế',     'Hà Nội');          -- chưa có nhân viên

CREATE TABLE employees (
    employee_id   INTEGER PRIMARY KEY,
    full_name     VARCHAR NOT NULL,
    email         VARCHAR,
    phone         VARCHAR,
    department_id INTEGER REFERENCES departments (department_id),
    job_title     VARCHAR NOT NULL,
    salary        INTEGER NOT NULL,          -- lương tháng, nghìn đồng
    hire_date     DATE NOT NULL,
    manager_id    INTEGER                    -- tham chiếu employees.employee_id
);

INSERT INTO employees (employee_id, full_name, email, phone, department_id, job_title, salary, hire_date, manager_id) VALUES
    (1,  'Nguyễn Minh Quân', 'quan.nguyen@shop.vn', '0903000001', 1,    'Giám đốc điều hành',    60000, DATE '2015-03-01', NULL),
    (2,  'Trần Thu Hà',      'ha.tran@shop.vn',     '0903000002', 2,    'Trưởng phòng Kinh doanh', 35000, DATE '2016-06-15', 1),
    (3,  'Lê Hoàng Nam',     'nam.le@shop.vn',      '0903000003', 3,    'Trưởng phòng Kỹ thuật',   38000, DATE '2016-09-01', 1),
    (4,  'Phạm Ngọc Lan',    'lan.pham@shop.vn',    '0903000004', 4,    'Trưởng phòng Marketing',  32000, DATE '2018-02-12', 1),
    (5,  'Võ Đức Thịnh',     'thinh.vo@shop.vn',    '0903000005', 5,    'Trưởng kho',            25000, DATE '2017-11-20', 1),
    (6,  'Đặng Thị Mai',     'mai.dang@shop.vn',    '0903000006', 2,    'Nhân viên kinh doanh',  15000, DATE '2019-04-01', 2),
    (7,  'Bùi Văn Long',     'long.bui@shop.vn',    '0903000007', 2,    'Nhân viên kinh doanh',  15000, DATE '2020-07-15', 2),
    (8,  'Hoàng Anh Tuấn',   'tuan.hoang@shop.vn',  '0903000008', 2,    'Trưởng nhóm kinh doanh', 22000, DATE '2018-08-01', 2),
    (9,  'Ngô Thị Hương',    'huong.ngo@shop.vn',   NULL,         2,    'Nhân viên kinh doanh',  13000, DATE '2022-03-01', 8),
    (10, 'Đỗ Quang Huy',     'huy.do@shop.vn',      '0903000010', 3,    'Kỹ sư phần mềm',        28000, DATE '2019-10-10', 3),
    (11, 'Lý Thanh Tâm',     'tam.ly@shop.vn',      '0903000011', 3,    'Kỹ sư phần mềm',        28000, DATE '2021-05-17', 3),
    (12, 'Trịnh Bảo Ngọc',   'ngoc.trinh@shop.vn',  '0903000012', 3,    'Kỹ sư kiểm thử',        20000, DATE '2022-09-05', 10),
    (13, 'Phan Gia Bảo',     'bao.phan@shop.vn',    '0903000013', 4,    'Chuyên viên marketing', 18000, DATE '2021-01-04', 4),
    (14, 'Mai Thùy Linh',    'linh.mai@shop.vn',    NULL,         4,    'Chuyên viên marketing', 17000, DATE '2023-06-19', 4),
    (15, 'Huỳnh Văn Phúc',   'phuc.huynh@shop.vn',  '0903000015', 5,    'Nhân viên kho',         11000, DATE '2020-12-01', 5),
    (16, 'Châu Ngọc Ánh',    NULL,                  NULL,         5,    'Nhân viên kho',         11000, DATE '2023-02-13', 5),
    (17, 'Tạ Minh Khoa',     'khoa.ta@shop.vn',     NULL,         NULL, 'Thực tập sinh',          6000, DATE '2024-07-01', 3);

CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY,
    category_name VARCHAR NOT NULL,
    parent_id     INTEGER                    -- danh mục cha, NULL = danh mục gốc
);

INSERT INTO categories (category_id, category_name, parent_id) VALUES
    (1, 'Thời trang',       NULL),
    (2, 'Điện tử',          NULL),
    (3, 'Gia dụng',         NULL),
    (4, 'Áo',               1),
    (5, 'Quần',             1),
    (6, 'Điện thoại',       2),
    (7, 'Phụ kiện điện tử', 2),
    (8, 'Nhà bếp',          3),
    (9, 'Sách',             NULL);           -- chưa có sản phẩm

CREATE TABLE suppliers (
    supplier_id   INTEGER PRIMARY KEY,
    supplier_name VARCHAR NOT NULL,
    contact_name  VARCHAR,
    phone         VARCHAR,
    city          VARCHAR
);

INSERT INTO suppliers (supplier_id, supplier_name, contact_name, phone, city) VALUES
    (1, 'Công ty May Việt',     'Nguyễn Thị Hoa', '0241000001', 'Hà Nội'),
    (2, 'Điện máy Sao Mai',     'Trần Văn Bình',  '0281000002', 'TP. Hồ Chí Minh'),
    (3, 'Gia dụng An Phú',      'Lê Văn Cường',   '0236100003', 'Đà Nẵng'),
    (4, 'Phụ kiện Tân Tiến',    'Phạm Thị Dung',  NULL,         'Cần Thơ'),
    (5, 'Thời trang Lụa Xanh',  'Hoàng Thị Yến',  '0234100005', 'Huế'),
    (6, 'Linh kiện Bắc Hà',     NULL,             '0225100006', 'Hải Phòng');   -- chưa cung cấp sản phẩm nào

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name VARCHAR NOT NULL,
    category_id  INTEGER REFERENCES categories (category_id),
    supplier_id  INTEGER REFERENCES suppliers (supplier_id),
    price        INTEGER,                    -- nghìn đồng; NULL = chưa có giá
    stock        INTEGER NOT NULL            -- số lượng tồn kho
);

INSERT INTO products (product_id, product_name, category_id, supplier_id, price, stock) VALUES
    (1,  'Áo thun nam basic',        4, 1,    150, 120),
    (2,  'Áo sơ mi nữ',              4, 5,    320,  45),
    (3,  'Áo khoác gió',             4, 1,    450,  30),
    (4,  'Quần jean nam',            5, 1,    420,  60),
    (5,  'Quần short thể thao',      5, 5,    180,   0),
    (6,  'Điện thoại Nova 5',        6, 2,   5990,  25),
    (7,  'Điện thoại Nova 5 Pro',    6, 2,   8990,  10),
    (8,  'Tai nghe Bluetooth Q2',    7, 4,    650,  80),
    (9,  'Hộp đựng tai nghe',        7, 4,     90, 200),
    (10, 'Sạc nhanh 20W',            7, 2,    250, 150),
    (11, 'Cáp sạc USB-C',            7, 4,     90, 300),
    (12, 'Nồi chiên không dầu',      8, 3,   1890,  15),
    (13, 'Bộ dao nhà bếp',           8, 3,    650,  40),
    (14, 'Chảo chống dính 26cm',     8, 3,    320,   0),
    (15, 'Máy xay sinh tố',          8, 3,    990,  22),
    (16, 'Tai nghe chụp tai Studio', 7, 4,   1290,  12),
    (17, 'Ốp lưng điện thoại',       7, 4,    120, 500),
    (18, 'Áo len cổ lọ',             4, 5,   NULL,  50),   -- chưa có giá, chưa bán
    (19, 'Bình giữ nhiệt 500ml',     8, NULL, 220,  75),   -- chưa rõ nhà cung cấp
    (20, 'Đồng hồ thông minh Fit',   7, 2,   2490,  18);   -- chưa bán

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name   VARCHAR NOT NULL,            -- một số tên nhập "bẩn" có chủ đích
    email       VARCHAR,
    phone       VARCHAR,
    city        VARCHAR,
    joined_date DATE NOT NULL
);

INSERT INTO customers (customer_id, full_name, email, phone, city, joined_date) VALUES
    (1,  'Nguyễn Văn An',    'an.nguyen@mail.vn',    '0901234567', 'Hà Nội',          DATE '2023-01-15'),
    (2,  'trần thị bình',    NULL,                   '0912345678', 'TP. Hồ Chí Minh', DATE '2023-02-20'),
    (3,  '  Lê Văn Cường',   'cuong.le@mail.vn',     NULL,         'Đà Nẵng',         DATE '2023-03-05'),
    (4,  'PHẠM THỊ DUNG ',   'Dung.Pham@Mail.vn',    '0987654321', 'Hà Nội',          DATE '2023-04-10'),
    (5,  'Hoàng  Minh Đức',  'duc.hoang@mail.vn',    '0978123456', 'Cần Thơ',         DATE '2023-05-12'),
    (6,  'Vũ Thị Em',        'em.vu@mail.vn',        '0965432187', 'TP. Hồ Chí Minh', DATE '2023-06-18'),
    (7,  'Đỗ Văn Giang',     NULL,                   NULL,         'Hải Phòng',       DATE '2023-07-22'),
    (8,  'Bùi Thị Hạnh',     'hanh.bui@mail.vn',     '0934567812', 'Hà Nội',          DATE '2023-09-01'),
    (9,  'Ngô Quốc Khánh',   'khanh.ngo@mail.vn',    '0923456781', 'Đà Nẵng',         DATE '2024-01-10'),
    (10, 'Dương Thị Lan',    'lan.duong@mail.vn',    '0945678123', 'Nha Trang',       DATE '2024-03-15'),
    (11, 'Lý Văn Minh',      'minh.ly@mail.vn',      NULL,         'TP. Hồ Chí Minh', DATE '2024-05-20'),   -- chưa mua
    (12, 'Trương Thị Ngân',  'ngan.truong@mail.vn',  '0956781234', 'Hà Nội',          DATE '2024-08-08'),   -- chưa mua
    (13, 'Hồ Văn Phát',      NULL,                   '0967812345', 'Cần Thơ',         DATE '2025-02-14'),   -- chưa mua
    (14, 'Kiều Thị Quyên',   'quyen.kieu@mail.vn',   '0978901234', 'Nha Trang',       DATE '2025-06-01'),
    (15, 'Lâm Văn Sơn',      'son.lam@mail.vn',      '0989012345', 'Hà Nội',          DATE '2025-09-09');   -- chưa mua

CREATE TABLE orders (
    order_id       INTEGER PRIMARY KEY,
    customer_id    INTEGER NOT NULL REFERENCES customers (customer_id),
    employee_id    INTEGER REFERENCES employees (employee_id),  -- NULL = đơn đặt online
    order_date     DATE NOT NULL,
    delivered_date DATE,                     -- NULL = chưa giao
    status         VARCHAR NOT NULL,         -- delivered | shipping | pending | cancelled
    payment_method VARCHAR NOT NULL,         -- cod | card | bank
    total_amount   INTEGER                   -- tổng tiền đơn, nghìn đồng (tính từ order_items)
);

INSERT INTO orders (order_id, customer_id, employee_id, order_date, delivered_date, status, payment_method) VALUES
    (1,  1,  6,    DATE '2024-01-05', DATE '2024-01-08', 'delivered', 'cod'),
    (2,  2,  7,    DATE '2024-01-18', DATE '2024-01-25', 'delivered', 'card'),
    (3,  3,  NULL, DATE '2024-02-02', DATE '2024-02-06', 'delivered', 'bank'),
    (4,  1,  6,    DATE '2024-02-14', DATE '2024-02-16', 'delivered', 'card'),
    (5,  4,  8,    DATE '2024-03-03', DATE '2024-03-10', 'delivered', 'cod'),
    (6,  5,  9,    DATE '2024-03-21', NULL,              'cancelled', 'cod'),
    (7,  6,  7,    DATE '2024-04-09', DATE '2024-04-12', 'delivered', 'card'),
    (8,  2,  NULL, DATE '2024-05-15', DATE '2024-05-20', 'delivered', 'bank'),
    (9,  7,  6,    DATE '2024-05-28', DATE '2024-06-03', 'delivered', 'cod'),
    (10, 8,  8,    DATE '2024-06-11', DATE '2024-06-13', 'delivered', 'card'),
    (11, 3,  9,    DATE '2024-07-02', DATE '2024-07-09', 'delivered', 'cod'),
    (12, 9,  NULL, DATE '2024-07-19', NULL,              'cancelled', 'card'),
    (13, 1,  7,    DATE '2024-09-06', DATE '2024-09-10', 'delivered', 'bank'),
    (14, 10, 6,    DATE '2024-09-25', DATE '2024-10-01', 'delivered', 'cod'),
    (15, 4,  8,    DATE '2024-10-12', DATE '2024-10-15', 'delivered', 'card'),
    (16, 6,  NULL, DATE '2024-11-11', DATE '2024-11-14', 'delivered', 'card'),
    (17, 8,  9,    DATE '2024-11-11', DATE '2024-11-18', 'delivered', 'cod'),
    (18, 5,  7,    DATE '2024-12-20', DATE '2024-12-24', 'delivered', 'bank'),
    (19, 2,  6,    DATE '2025-01-08', DATE '2025-01-12', 'delivered', 'card'),
    (20, 9,  8,    DATE '2025-01-22', DATE '2025-01-27', 'delivered', 'cod'),
    (21, 3,  NULL, DATE '2025-02-10', DATE '2025-02-13', 'delivered', 'card'),
    (22, 7,  9,    DATE '2025-04-04', NULL,              'cancelled', 'cod'),
    (23, 1,  6,    DATE '2025-04-18', DATE '2025-04-21', 'delivered', 'card'),
    (24, 10, 7,    DATE '2025-05-06', DATE '2025-05-12', 'delivered', 'bank'),
    (25, 4,  NULL, DATE '2025-05-30', DATE '2025-06-02', 'delivered', 'card'),
    (26, 14, 8,    DATE '2025-06-15', DATE '2025-06-20', 'delivered', 'cod'),
    (27, 6,  9,    DATE '2025-07-07', DATE '2025-07-10', 'delivered', 'card'),
    (28, 8,  6,    DATE '2025-08-19', DATE '2025-08-22', 'delivered', 'bank'),
    (29, 2,  7,    DATE '2025-09-02', DATE '2025-09-09', 'delivered', 'cod'),
    (30, 5,  NULL, DATE '2025-09-27', NULL,              'cancelled', 'card'),
    (31, 9,  8,    DATE '2025-10-10', DATE '2025-10-14', 'delivered', 'card'),
    (32, 1,  9,    DATE '2025-11-11', DATE '2025-11-15', 'delivered', 'card'),
    (33, 14, NULL, DATE '2025-11-11', DATE '2025-11-19', 'delivered', 'bank'),
    (34, 3,  6,    DATE '2025-11-28', NULL,              'shipping',  'cod'),
    (35, 10, 7,    DATE '2025-12-05', NULL,              'shipping',  'card'),
    (36, 4,  8,    DATE '2025-12-18', NULL,              'pending',   'bank'),
    (37, 7,  NULL, DATE '2025-12-22', NULL,              'pending',   'cod'),
    (38, 6,  9,    DATE '2025-12-28', NULL,              'pending',   'card');

CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders (order_id),
    product_id INTEGER NOT NULL REFERENCES products (product_id),
    quantity   INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,             -- giá lúc bán, nghìn đồng
    PRIMARY KEY (order_id, product_id)
);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 2, 150),   (1, 5, 1, 180),
    (2, 6, 1, 5990),  (2, 17, 1, 120),
    (3, 12, 1, 1890),
    (4, 2, 1, 320),   (4, 4, 1, 420),
    (5, 6, 1, 5990),  (5, 8, 2, 650),  (5, 10, 1, 250), (5, 11, 3, 90), (5, 17, 2, 120),
    (6, 3, 1, 450),
    (7, 15, 1, 990),  (7, 14, 1, 320),
    (8, 1, 3, 150),
    (9, 8, 1, 650),   (9, 9, 1, 90),
    (10, 7, 1, 8990),
    (11, 13, 1, 650), (11, 19, 2, 220),
    (12, 16, 1, 1290),
    (13, 4, 2, 420),
    (14, 12, 1, 1890), (14, 19, 1, 220),
    (15, 2, 2, 320),  (15, 3, 1, 450),
    (16, 6, 1, 5990), (16, 10, 1, 250),
    (17, 8, 1, 650),  (17, 11, 2, 90),
    (18, 15, 1, 990),
    (19, 1, 2, 150),  (19, 4, 1, 420),
    (20, 16, 1, 1290), (20, 9, 2, 90),
    (21, 14, 2, 320),
    (22, 7, 1, 8990),
    (23, 12, 1, 1890),
    (24, 3, 1, 450),  (24, 5, 2, 180),
    (25, 8, 1, 650),  (25, 17, 1, 120),
    (26, 13, 1, 650), (26, 14, 1, 320), (26, 19, 1, 220),
    (27, 6, 1, 5990),
    (28, 2, 1, 320),  (28, 1, 1, 150),
    (29, 10, 2, 250), (29, 11, 1, 90),
    (30, 15, 1, 990),
    (31, 7, 1, 8990), (31, 17, 1, 120),
    (32, 8, 1, 650),  (32, 16, 1, 1290),
    (33, 12, 1, 1890), (33, 15, 1, 990),
    (34, 4, 1, 420),  (34, 5, 1, 180),
    (35, 6, 1, 5990),
    (36, 19, 3, 220),
    (37, 1, 1, 150),
    (38, 3, 1, 450),  (38, 2, 1, 320);

-- Tổng tiền mỗi đơn = tổng (số lượng × đơn giá) của các dòng hàng
UPDATE orders
SET total_amount = (
    SELECT SUM(oi.quantity * oi.unit_price)
    FROM order_items AS oi
    WHERE oi.order_id = orders.order_id
);

CREATE TABLE reviews (
    review_id   INTEGER PRIMARY KEY,
    product_id  INTEGER NOT NULL REFERENCES products (product_id),
    customer_id INTEGER NOT NULL REFERENCES customers (customer_id),
    rating      INTEGER NOT NULL,            -- 1..5 sao
    review_date DATE NOT NULL,
    comment     VARCHAR                      -- NULL = chỉ chấm sao, không viết nhận xét
);

INSERT INTO reviews (review_id, product_id, customer_id, rating, review_date, comment) VALUES
    (1,  1,  1,  5, DATE '2024-01-12', 'Vải mát, mặc thoải mái'),
    (2,  1,  2,  4, DATE '2024-05-25', NULL),
    (3,  6,  2,  5, DATE '2024-01-30', 'Máy chạy mượt'),
    (4,  6,  4,  4, DATE '2024-03-15', 'Pin tốt'),
    (5,  6,  6,  3, DATE '2024-11-20', NULL),
    (6,  8,  4,  4, DATE '2024-03-18', 'Âm thanh ổn'),
    (7,  8,  7,  2, DATE '2024-06-10', 'Hay mất kết nối'),
    (8,  8,  8,  5, DATE '2024-11-25', NULL),
    (9,  12, 3,  5, DATE '2024-02-10', 'Chiên giòn, dễ vệ sinh'),
    (10, 12, 10, 4, DATE '2024-10-05', NULL),
    (11, 12, 1,  5, DATE '2025-04-25', 'Mua lần hai vẫn hài lòng'),
    (12, 4,  1,  3, DATE '2024-02-20', 'Form hơi rộng'),
    (13, 4,  2,  4, DATE '2025-01-15', NULL),
    (14, 15, 6,  4, DATE '2024-04-15', NULL),
    (15, 15, 5,  5, DATE '2024-12-28', 'Xay êm'),
    (16, 7,  8,  5, DATE '2024-06-16', 'Camera đẹp'),
    (17, 16, 9,  2, DATE '2025-01-30', 'Đeo lâu bị đau tai'),
    (18, 2,  4,  4, DATE '2024-10-20', NULL),
    (19, 13, 3,  5, DATE '2024-07-12', 'Dao sắc'),
    (20, 17, 4,  3, DATE '2024-03-12', NULL);

-- Bảng tháng (lịch): mỗi dòng là ngày đầu tháng, bao trọn 01/2024 – 12/2025
CREATE TABLE months (
    month_start DATE PRIMARY KEY,
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    quarter     INTEGER NOT NULL
);

INSERT INTO months (month_start, year, month, quarter) VALUES
    (DATE '2024-01-01', 2024, 1, 1),  (DATE '2024-02-01', 2024, 2, 1),  (DATE '2024-03-01', 2024, 3, 1),
    (DATE '2024-04-01', 2024, 4, 2),  (DATE '2024-05-01', 2024, 5, 2),  (DATE '2024-06-01', 2024, 6, 2),
    (DATE '2024-07-01', 2024, 7, 3),  (DATE '2024-08-01', 2024, 8, 3),  (DATE '2024-09-01', 2024, 9, 3),
    (DATE '2024-10-01', 2024, 10, 4), (DATE '2024-11-01', 2024, 11, 4), (DATE '2024-12-01', 2024, 12, 4),
    (DATE '2025-01-01', 2025, 1, 1),  (DATE '2025-02-01', 2025, 2, 1),  (DATE '2025-03-01', 2025, 3, 1),
    (DATE '2025-04-01', 2025, 4, 2),  (DATE '2025-05-01', 2025, 5, 2),  (DATE '2025-06-01', 2025, 6, 2),
    (DATE '2025-07-01', 2025, 7, 3),  (DATE '2025-08-01', 2025, 8, 3),  (DATE '2025-09-01', 2025, 9, 3),
    (DATE '2025-10-01', 2025, 10, 4), (DATE '2025-11-01', 2025, 11, 4), (DATE '2025-12-01', 2025, 12, 4);
