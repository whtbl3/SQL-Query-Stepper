# Thực hành: Kiểm kê bảng, cột và ràng buộc

Cửa hàng chuẩn bị chuyển database sang một máy chủ mới, và trưởng nhóm kỹ thuật yêu cầu một bản **kiểm kê** đầy đủ trước khi chuyển: có những bảng nào, mỗi bảng có bao nhiêu cột, khóa chính và khóa ngoại ra sao, ràng buộc nào đang bảo vệ dữ liệu, và có chỗ nào đáng lo không. Không ai muốn phát hiện sau khi chuyển xong rằng một bảng quan trọng đã mất khóa chính.

Bạn sẽ làm bản kiểm kê đó hoàn toàn bằng các view của `information_schema`. Một điều cần nhớ trước khi bắt đầu: trong môi trường học, mỗi ràng buộc `NOT NULL` xuất hiện trong `information_schema.table_constraints` dưới dạng một ràng buộc loại `CHECK`, với điều kiện `cột IS NOT NULL`. Khi đếm ràng buộc `CHECK`, bạn sẽ phải tách chúng ra khỏi những điều kiện `CHECK` thật.

## Bài 1. Tổng quan các bảng

Với mỗi bảng thật trong schema `main`, hãy cho biết: số cột, có khóa chính hay không, số khóa ngoại **đi ra** (bảng này trỏ tới bảng khác bao nhiêu lần), và số khóa ngoại **đi vào** (bao nhiêu khóa ngoại của các bảng khác trỏ tới bảng này).

Gợi ý: dựng bản đồ quan hệ của bài A37 trong một CTE, rồi đếm theo `bang_con` cho khóa ngoại đi ra và theo `bang_cha` cho khóa ngoại đi vào, bằng các truy vấn con tương quan.

**Lời giải**

```sql
WITH quan_he AS (
    SELECT con.table_name AS bang_con, cha.table_name AS bang_cha
    FROM information_schema.referential_constraints rc
    JOIN information_schema.key_column_usage con
      ON con.constraint_schema = rc.constraint_schema
     AND con.constraint_name = rc.constraint_name
    JOIN information_schema.key_column_usage cha
      ON cha.constraint_schema = rc.unique_constraint_schema
     AND cha.constraint_name = rc.unique_constraint_name
     AND cha.ordinal_position = con.position_in_unique_constraint
    WHERE rc.constraint_schema = 'main'
),
so_cot AS (
    SELECT table_name, COUNT(*) AS so_cot
    FROM information_schema.columns
    WHERE table_schema = 'main'
    GROUP BY table_name
)
SELECT t.table_name,
       sc.so_cot,
       CASE WHEN EXISTS (SELECT 1
                         FROM information_schema.table_constraints tc
                         WHERE tc.table_schema = t.table_schema
                           AND tc.table_name = t.table_name
                           AND tc.constraint_type = 'PRIMARY KEY')
            THEN 'có' ELSE 'không' END AS khoa_chinh,
       (SELECT COUNT(*) FROM quan_he q WHERE q.bang_con = t.table_name) AS tro_di,
       (SELECT COUNT(*) FROM quan_he q WHERE q.bang_cha = t.table_name) AS duoc_tro_toi
FROM information_schema.tables t
JOIN so_cot sc ON sc.table_name = t.table_name
WHERE t.table_schema = 'main' AND t.table_type = 'BASE TABLE'
ORDER BY t.table_name;
```

**Kết quả:**

| table_name | so_cot | khoa_chinh | tro_di | duoc_tro_toi |
|---|---|---|---|---|
| categories | 3 | có | 0 | 1 |
| customers | 6 | có | 0 | 2 |
| departments | 3 | có | 0 | 1 |
| employees | 9 | có | 1 | 1 |
| months | 4 | có | 0 | 0 |
| order_items | 4 | có | 2 | 0 |
| orders | 8 | có | 2 | 1 |
| products | 6 | có | 2 | 2 |
| reviews | 6 | có | 2 | 0 |
| suppliers | 5 | có | 0 | 1 |

Cả mười bảng đều có khóa chính. Bảng tổng quan còn cho thấy vai trò của từng bảng: `customers` và `products` là hai "trung tâm", mỗi bảng được hai khóa ngoại trỏ tới; `order_items` và `reviews` là những bảng "lá", chỉ trỏ đi mà không ai trỏ tới; còn `months` đứng một mình, không trỏ đi cũng không được trỏ tới, đúng với vai trò bảng lịch phụ trợ của nó. Khi chuyển dữ liệu, các bảng phải được nạp theo thứ tự cha trước con sau, và bảng này cho bạn biết thứ tự đó.

## Bài 2. Ràng buộc nào đang bảo vệ dữ liệu?

Đếm số ràng buộc của schema `main` theo từng loại. Sau đó, kiểm chứng rằng mọi ràng buộc `CHECK` hiện có thực ra đều là `NOT NULL`: so sánh số `CHECK` có điều kiện dạng `… IS NOT NULL` với số cột có `is_nullable = 'NO'`. Cuối cùng, tạo một bảng thử `vi_dien_tu (ma_vi INTEGER PRIMARY KEY, so_du INTEGER NOT NULL CHECK (so_du >= 0))`, liệt kê những ràng buộc `CHECK` **thật**, tức không phải `NOT NULL`, rồi xóa bảng thử để bản kiểm kê không bị lẫn.

Gợi ý: điều kiện của mỗi `CHECK` nằm trong cột `check_clause` của `information_schema.check_constraints`, nối với `table_constraints` theo tên ràng buộc.

**Lời giải**

```sql
SELECT constraint_type, COUNT(*) AS so_rang_buoc
FROM information_schema.table_constraints
WHERE table_schema = 'main'
GROUP BY constraint_type
ORDER BY constraint_type;
```

**Kết quả:**

| constraint_type | so_rang_buoc |
|---|---|
| CHECK | 35 |
| FOREIGN KEY | 9 |
| PRIMARY KEY | 10 |

```sql
SELECT (SELECT COUNT(*)
        FROM information_schema.check_constraints
        WHERE constraint_schema = 'main'
          AND check_clause LIKE '% IS NOT NULL') AS check_not_null,
       (SELECT COUNT(*)
        FROM information_schema.columns
        WHERE table_schema = 'main' AND is_nullable = 'NO') AS cot_bat_buoc;
```

**Kết quả:**

| check_not_null | cot_bat_buoc |
|---|---|
| 35 | 35 |

35 ràng buộc `CHECK`, 35 cột bắt buộc: database của cửa hàng chỉ có khóa chính, khóa ngoại và `NOT NULL`, không có một điều kiện `CHECK` thật nào, cũng không có `UNIQUE`. Đó là một phát hiện đáng ghi vào bản kiểm kê: những quy tắc như "giá không âm" hay "điểm đánh giá từ 1 đến 5" hiện chỉ được bảo vệ bởi ứng dụng. Với bảng thử:

```sql
CREATE TABLE vi_dien_tu (
    ma_vi  INTEGER PRIMARY KEY,
    so_du  INTEGER NOT NULL CHECK (so_du >= 0)
);
```

✓ Lệnh chạy thành công.

```sql
SELECT tc.table_name, tc.constraint_name, cc.check_clause
FROM information_schema.table_constraints tc
JOIN information_schema.check_constraints cc
  ON cc.constraint_schema = tc.constraint_schema
 AND cc.constraint_name = tc.constraint_name
WHERE tc.table_schema = 'main'
  AND tc.constraint_type = 'CHECK'
  AND cc.check_clause NOT LIKE '% IS NOT NULL'
ORDER BY tc.table_name;
```

**Kết quả:**

| table_name | constraint_name | check_clause |
|---|---|---|
| vi_dien_tu | vi_dien_tu_so_du_check | CHECK((so_du >= 0)) |

```sql
DROP TABLE vi_dien_tu;
```

✓ Lệnh chạy thành công.

Điều kiện `so_du >= 0` hiện ra với tên do hệ quản trị đặt, `vi_dien_tu_so_du_check`, trong khi `NOT NULL` của cùng cột bị lọc ra. Trên PostgreSQL, bạn không cần bước lọc này, vì `NOT NULL` không xuất hiện trong `table_constraints`.

## Bài 3. Những quan hệ chưa được khai báo

Một cột có tên kết thúc bằng `id` thường là một khóa: hoặc khóa chính của chính bảng đó, hoặc một tham chiếu tới bảng khác. Hãy tìm những cột như vậy mà **không** thuộc bất kỳ ràng buộc khóa nào. Với mỗi cột tìm được, kiểm tra dữ liệu: có giá trị nào trỏ tới một dòng không tồn tại không?

Gợi ý: `LIKE '%id'`, và `NOT EXISTS` trên `key_column_usage`. Nhắc lại từ bài B09: trong mẫu `LIKE`, dấu `_` khớp với một ký tự bất kỳ, nên ở đây chỉ cần tìm theo đuôi `id`.

**Lời giải**

```sql
SELECT c.table_name, c.column_name
FROM information_schema.columns c
WHERE c.table_schema = 'main'
  AND c.column_name LIKE '%id'
  AND NOT EXISTS (
      SELECT 1
      FROM information_schema.key_column_usage k
      WHERE k.table_schema = c.table_schema
        AND k.table_name = c.table_name
        AND k.column_name = c.column_name
  )
ORDER BY c.table_name, c.column_name;
```

**Kết quả:**

| table_name | column_name |
|---|---|
| categories | parent_id |
| employees | manager_id |

Hai cột: `parent_id` của `categories`, trỏ tới nhóm cha, và `manager_id` của `employees`, trỏ tới người quản lý. Cả hai đều trỏ về **chính bảng của mình**, và không có khóa ngoại nào bảo vệ chúng. Dữ liệu hiện tại có còn đúng không?

```sql
SELECT e.employee_id, e.manager_id
FROM employees e
WHERE e.manager_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM employees m WHERE m.employee_id = e.manager_id);
```

**Kết quả:**

*(Không có dòng nào)*

| employee_id | manager_id |
|---|---|

```sql
SELECT c.category_id, c.parent_id
FROM categories c
WHERE c.parent_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM categories p WHERE p.category_id = c.parent_id);
```

**Kết quả:**

*(Không có dòng nào)*

| category_id | parent_id |
|---|---|

Không có dòng nào: cả 16 nhân viên có người quản lý và cả 5 nhóm có nhóm cha đều trỏ tới những dòng có thật. Dữ liệu đang đúng, nhưng chỉ nhờ may mắn và sự cẩn thận của những người nhập liệu. Khuyến nghị cho bản kiểm kê: khai báo hai khóa ngoại tự tham chiếu này trên máy chủ mới, chẳng hạn `manager_id INTEGER REFERENCES employees (employee_id)`. Trong môi trường học, việc đó đòi hỏi tạo lại bảng theo các bước của bài A04. Bạn sẽ dùng chính hai cột này để duyệt cây phân cấp ở chương tiếp theo.

## Bài 4. Bảng sao lưu có giữ được ràng buộc?

Trước khi chuyển máy chủ, một đồng nghiệp đã sao lưu bảng `products` bằng `CREATE TABLE products_sao_luu AS SELECT * FROM products;`. Hãy so sánh, cho từng cột, cột đó có bắt buộc hay không ở bảng gốc và ở bản sao, rồi đếm số ràng buộc của mỗi bảng. Kết luận: bản sao này có dùng thay bảng gốc được không? Sau đó, xóa bản sao.

Gợi ý: tự nối `information_schema.columns` theo tên cột, một phía cho `products`, một phía cho `products_sao_luu`.

**Lời giải**

```sql
CREATE TABLE products_sao_luu AS SELECT * FROM products;
```

**Kết quả:**

| Count |
|---|
| 20 |

```sql
SELECT g.column_name,
       g.is_nullable AS ban_goc,
       s.is_nullable AS ban_sao
FROM information_schema.columns g
JOIN information_schema.columns s
  ON s.table_schema = g.table_schema
 AND s.table_name = 'products_sao_luu'
 AND s.column_name = g.column_name
WHERE g.table_schema = 'main' AND g.table_name = 'products'
ORDER BY g.ordinal_position;
```

**Kết quả:**

| column_name | ban_goc | ban_sao |
|---|---|---|
| product_id | NO | YES |
| product_name | NO | YES |
| category_id | YES | YES |
| supplier_id | YES | YES |
| price | YES | YES |
| stock | NO | YES |

```sql
SELECT t.table_name, COUNT(tc.constraint_name) AS so_rang_buoc
FROM information_schema.tables t
LEFT JOIN information_schema.table_constraints tc
  ON tc.table_schema = t.table_schema AND tc.table_name = t.table_name
WHERE t.table_schema = 'main'
  AND t.table_name IN ('products', 'products_sao_luu')
GROUP BY t.table_name
ORDER BY t.table_name;
```

**Kết quả:**

| table_name | so_rang_buoc |
|---|---|
| products | 6 |
| products_sao_luu | 0 |

```sql
DROP TABLE products_sao_luu;
```

✓ Lệnh chạy thành công.

Dữ liệu và kiểu được chép đủ, nhưng ba cột bắt buộc của bảng gốc, `product_id`, `product_name` và `stock`, đều thành tùy chọn ở bản sao, và bản sao không có ràng buộc nào, so với 6 của bảng gốc: không khóa chính, không khóa ngoại, không `NOT NULL`. Bản sao dùng tốt để **khôi phục dữ liệu**, nhưng không thể thay bảng gốc. Đếm bằng `COUNT(tc.constraint_name)` sau một `LEFT JOIN` là chủ ý: với `COUNT(*)`, bản sao sẽ được ghi nhầm là có 1 ràng buộc.

## Bài 5. Từ điển dữ liệu của cả database

Biến câu truy vấn từ điển dữ liệu của bài A37 thành view `v_tu_dien_du_lieu`, áp dụng cho **mọi** bảng thật của schema `main`, với các cột `bang`, `thu_tu`, `cot`, `kieu`, `cho_phep_null`, `khoa_chinh`, `bang_cha`, `cot_cha`. Dùng view để xem toàn bộ từ điển, rồi trả lời một câu hỏi cho bản kiểm kê: những cột khóa ngoại nào được phép để trống?

Gợi ý: so với bài A37, bỏ điều kiện tên bảng, và nối thêm `information_schema.tables` để chỉ giữ bảng thật. Vì là view, từ điển sẽ luôn đúng với cấu trúc hiện tại.

**Lời giải**

```sql
CREATE VIEW v_tu_dien_du_lieu AS
WITH khoa_chinh AS (
    SELECT kcu.table_name, kcu.column_name
    FROM information_schema.table_constraints tc
    JOIN information_schema.key_column_usage kcu
      ON kcu.constraint_schema = tc.constraint_schema
     AND kcu.constraint_name = tc.constraint_name
    WHERE tc.table_schema = 'main' AND tc.constraint_type = 'PRIMARY KEY'
),
quan_he AS (
    SELECT con.table_name AS bang_con, con.column_name AS cot_con,
           cha.table_name AS bang_cha, cha.column_name AS cot_cha
    FROM information_schema.referential_constraints rc
    JOIN information_schema.key_column_usage con
      ON con.constraint_schema = rc.constraint_schema
     AND con.constraint_name = rc.constraint_name
    JOIN information_schema.key_column_usage cha
      ON cha.constraint_schema = rc.unique_constraint_schema
     AND cha.constraint_name = rc.unique_constraint_name
     AND cha.ordinal_position = con.position_in_unique_constraint
    WHERE rc.constraint_schema = 'main'
)
SELECT c.table_name AS bang,
       c.ordinal_position AS thu_tu,
       c.column_name AS cot,
       c.data_type AS kieu,
       c.is_nullable AS cho_phep_null,
       CASE WHEN kc.column_name IS NOT NULL THEN 'PK' END AS khoa_chinh,
       q.bang_cha,
       q.cot_cha
FROM information_schema.columns c
JOIN information_schema.tables t
  ON t.table_schema = c.table_schema
 AND t.table_name = c.table_name
 AND t.table_type = 'BASE TABLE'
LEFT JOIN khoa_chinh kc
  ON kc.table_name = c.table_name AND kc.column_name = c.column_name
LEFT JOIN quan_he q
  ON q.bang_con = c.table_name AND q.cot_con = c.column_name
WHERE c.table_schema = 'main';
```

✓ Lệnh chạy thành công.

```sql
SELECT bang, thu_tu, cot, kieu, cho_phep_null, khoa_chinh, bang_cha, cot_cha
FROM v_tu_dien_du_lieu
ORDER BY bang, thu_tu;
```

**Kết quả:**

| bang | thu_tu | cot | kieu | cho_phep_null | khoa_chinh | bang_cha | cot_cha |
|---|---|---|---|---|---|---|---|
| categories | 1 | category_id | INTEGER | NO | PK | NULL | NULL |
| categories | 2 | category_name | VARCHAR | NO | NULL | NULL | NULL |
| categories | 3 | parent_id | INTEGER | YES | NULL | NULL | NULL |
| customers | 1 | customer_id | INTEGER | NO | PK | NULL | NULL |
| customers | 2 | full_name | VARCHAR | NO | NULL | NULL | NULL |
| customers | 3 | email | VARCHAR | YES | NULL | NULL | NULL |
| customers | 4 | phone | VARCHAR | YES | NULL | NULL | NULL |
| customers | 5 | city | VARCHAR | YES | NULL | NULL | NULL |

*… và 46 dòng nữa*

```sql
SELECT bang, cot, bang_cha
FROM v_tu_dien_du_lieu
WHERE bang_cha IS NOT NULL AND cho_phep_null = 'YES'
ORDER BY bang, cot;
```

**Kết quả:**

| bang | cot | bang_cha |
|---|---|---|
| employees | department_id | departments |
| orders | employee_id | employees |
| products | category_id | categories |
| products | supplier_id | suppliers |

Từ điển có 54 dòng, một dòng cho mỗi cột của mười bảng. Bốn khóa ngoại được phép để trống, và mỗi cái đều có lý do nghiệp vụ: thực tập sinh chưa có phòng ban, đơn đặt qua website không có nhân viên phụ trách, sản phẩm có thể chưa được xếp nhóm hay chưa rõ nhà cung cấp. Bản kiểm kê nên ghi lại những lý do đó, để người tiếp quản không "sửa" chúng thành `NOT NULL` một cách vô tình.

Năm bài, và bạn đã có một bản kiểm kê hoàn chỉnh: tổng quan bảng, ràng buộc, những quan hệ chưa được khai báo, rủi ro của bảng sao lưu, và một từ điển dữ liệu luôn cập nhật, tất cả chỉ bằng `SELECT`. Chương cuối của khóa học sẽ dùng mọi thứ bạn đã học cho những bài toán khó hơn: tổng nhiều cấp, dữ liệu phân cấp như chính hai cột `manager_id` và `parent_id` vừa tìm thấy, và những chuỗi ngày liên tiếp.
