# Truy vấn cấu trúc: khóa và quan hệ

*4 phút đọc*

Bài A36 cho bạn biết database có những bảng nào, mỗi bảng có những cột nào. Nhưng để thật sự hiểu một database, bạn cần biết thêm hai điều: cột nào **nhận diện** mỗi dòng của một bảng, và bảng nào **trỏ tới** bảng nào. Đó chính là khóa chính và khóa ngoại, khung xương của mọi thiết kế. Với chúng, bạn có thể vẽ lại sơ đồ quan hệ của một database lạ mà không cần mở một tài liệu nào, chỉ bằng SQL.

Bài này dùng thêm hai view của `information_schema`: `key_column_usage`, cho biết mỗi ràng buộc khóa gồm những cột nào, và `referential_constraints`, cho biết mỗi khóa ngoại trỏ tới khóa nào.

## Khóa chính gồm những cột nào?

`table_constraints` cho biết bảng nào có khóa chính, nhưng không cho biết khóa đó gồm những cột nào. Thông tin này nằm ở `key_column_usage`, nối với `table_constraints` theo tên ràng buộc:

```sql
SELECT tc.table_name, kcu.column_name, kcu.ordinal_position
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
  ON kcu.constraint_schema = tc.constraint_schema
 AND kcu.constraint_name = tc.constraint_name
WHERE tc.table_schema = 'main' AND tc.constraint_type = 'PRIMARY KEY'
ORDER BY tc.table_name, kcu.ordinal_position;
```

**Kết quả:**

| table_name | column_name | ordinal_position |
|---|---|---|
| categories | category_id | 1 |
| customers | customer_id | 1 |
| departments | department_id | 1 |
| employees | employee_id | 1 |
| months | month_start | 1 |
| order_items | order_id | 1 |
| order_items | product_id | 2 |
| orders | order_id | 1 |
| products | product_id | 1 |
| reviews | review_id | 1 |
| suppliers | supplier_id | 1 |

Mười bảng, mười một dòng: `order_items` có khóa chính **ghép** từ hai cột, `order_id` ở vị trí 1 và `product_id` ở vị trí 2, đúng như thiết kế ở bài A03. Cột `ordinal_position` cho biết thứ tự các cột trong khóa, điều quan trọng với khóa ghép.

## Khóa ngoại trỏ tới đâu?

Mỗi khóa ngoại có một dòng trong `referential_constraints`. Dòng đó không ghi tên bảng cha, mà ghi tên của **khóa chính** mà khóa ngoại trỏ tới, trong cột `unique_constraint_name`:

```sql
SELECT constraint_name, unique_constraint_name, delete_rule
FROM information_schema.referential_constraints
WHERE constraint_schema = 'main' AND constraint_name LIKE 'orders%'
ORDER BY constraint_name;
```

**Kết quả:**

| constraint_name | unique_constraint_name | delete_rule |
|---|---|---|
| orders_customer_id_customer_id_fkey | customers_customer_id_pkey | NO ACTION |
| orders_employee_id_employee_id_fkey | employees_employee_id_pkey | NO ACTION |

Hai khóa ngoại của `orders` trỏ tới khóa chính của `customers` và của `employees`. Cột `delete_rule` là chính sách khi dòng cha bị xóa, mà bạn đã gặp ở bài A18: `NO ACTION`, tức hành vi chặn mặc định. Nếu khóa ngoại được khai báo với `ON DELETE CASCADE` trên một hệ hỗ trợ nó, cột này sẽ ghi `CASCADE`.

## Câu lệnh được xử lý như thế nào?

Muốn có một "bản đồ quan hệ" dễ đọc, dạng "cột này của bảng này trỏ tới cột kia của bảng kia", bạn cần ghép ba mảnh thông tin. Hãy làm từng bước với hai khóa ngoại của `orders`.

**Bước 1 – Khóa ngoại và khóa được trỏ tới.** Từ `referential_constraints`, như ở trên: tên khóa ngoại, và tên khóa chính mà nó trỏ tới.

**Kết quả:**

| constraint_name | unique_constraint_name |
|---|---|
| orders_customer_id_customer_id_fkey | customers_customer_id_pkey |
| orders_employee_id_employee_id_fkey | employees_employee_id_pkey |

**Bước 2 – Phía con.** `key_column_usage` cho biết mỗi khóa ngoại nằm trên cột nào của bảng nào. Cột `position_in_unique_constraint` cho biết cột này ứng với cột thứ mấy của khóa được trỏ tới.

**Kết quả:**

| constraint_name | table_name | column_name | position_in_unique_constraint |
|---|---|---|---|
| orders_customer_id_customer_id_fkey | orders | customer_id | 1 |
| orders_employee_id_employee_id_fkey | orders | employee_id | 1 |

**Bước 3 – Phía cha.** Cũng `key_column_usage`, nhưng lần này cho các khóa chính được trỏ tới: chúng nằm trên cột nào của bảng nào.

**Kết quả:**

| constraint_name | table_name | column_name | ordinal_position |
|---|---|---|---|
| customers_customer_id_pkey | customers | customer_id | 1 |
| employees_employee_id_pkey | employees | employee_id | 1 |

**Bước 4 – Ghép lại.** Nối `referential_constraints` với `key_column_usage` **hai lần**, một lần cho phía con, một lần cho phía cha, như một phép tự nối ở bài I07. Điều kiện nối phía cha khớp vị trí của cột trong khóa, để khóa ghép cũng được ghép đúng từng cột:

```sql
SELECT con.table_name AS bang_con,
       con.column_name AS cot_con,
       cha.table_name AS bang_cha,
       cha.column_name AS cot_cha
FROM information_schema.referential_constraints rc
JOIN information_schema.key_column_usage con
  ON con.constraint_schema = rc.constraint_schema
 AND con.constraint_name = rc.constraint_name
JOIN information_schema.key_column_usage cha
  ON cha.constraint_schema = rc.unique_constraint_schema
 AND cha.constraint_name = rc.unique_constraint_name
 AND cha.ordinal_position = con.position_in_unique_constraint
WHERE rc.constraint_schema = 'main'
ORDER BY bang_con, cot_con;
```

**Kết quả:**

| bang_con | cot_con | bang_cha | cot_cha |
|---|---|---|---|
| employees | department_id | departments | department_id |
| order_items | order_id | orders | order_id |
| order_items | product_id | products | product_id |
| orders | customer_id | customers | customer_id |
| orders | employee_id | employees | employee_id |
| products | category_id | categories | category_id |
| products | supplier_id | suppliers | supplier_id |
| reviews | customer_id | customers | customer_id |
| reviews | product_id | products | product_id |

Chín mũi tên, và bạn đã có toàn bộ sơ đồ quan hệ của cửa hàng: `orders` trỏ tới `customers` và `employees`, `order_items` nối `orders` với `products`, và cứ thế. Câu truy vấn này đáng được lưu lại, chẳng hạn thành một view: nó hoạt động với mọi database có khóa ngoại được khai báo đầy đủ.

> **Lưu ý.** Bản đồ chỉ cho thấy những quan hệ **được khai báo**. Cột `manager_id` của bảng `employees` trỏ tới một nhân viên khác, nhưng không có khóa ngoại nào được khai báo cho nó, nên nó không xuất hiện ở đây. Đây là một lý do nữa để luôn khai báo khóa ngoại: chúng không chỉ bảo vệ dữ liệu, mà còn là tài liệu sống của database.

> **Trên các hệ khác.** PostgreSQL có đủ các view và các cột dùng trong bài, nên câu truy vấn trên chạy được gần như nguyên văn, chỉ cần đổi `'main'` thành `'public'`. MySQL thì đơn giản hơn: `key_column_usage` của nó có sẵn hai cột `REFERENCED_TABLE_NAME` và `REFERENCED_COLUMN_NAME`, nên không cần ghép phía cha. SQL Server có thêm các view riêng như `sys.foreign_keys` và `sys.foreign_key_columns`. Ở mọi hệ, hãy nối theo cả schema lẫn tên ràng buộc, vì tên ràng buộc chỉ cần là duy nhất trong một schema, có hệ thì chỉ trong một bảng.

## Những câu hỏi thường gặp

Bản đồ quan hệ trả lời được những câu hỏi rất thực tế. Trước khi xóa hay đổi cấu trúc một bảng, như ở bài A18 và A33, câu hỏi đầu tiên luôn là: **những bảng nào trỏ tới nó?** Với bảng `customers`:

```sql
SELECT con.table_name AS bang_con, con.column_name AS cot_con
FROM information_schema.referential_constraints rc
JOIN information_schema.key_column_usage con
  ON con.constraint_schema = rc.constraint_schema
 AND con.constraint_name = rc.constraint_name
JOIN information_schema.key_column_usage cha
  ON cha.constraint_schema = rc.unique_constraint_schema
 AND cha.constraint_name = rc.unique_constraint_name
 AND cha.ordinal_position = con.position_in_unique_constraint
WHERE rc.constraint_schema = 'main' AND cha.table_name = 'customers'
ORDER BY bang_con;
```

**Kết quả:**

| bang_con | cot_con |
|---|---|
| orders | customer_id |
| reviews | customer_id |

Hai bảng, `orders` và `reviews`. Xóa một khách hàng nghĩa là phải xử lý dữ liệu ở cả hai bảng này trước.

## Kết luận

Khóa chính và khóa ngoại cũng là metadata, và bạn đọc được chúng bằng SQL:

- `key_column_usage` cho biết mỗi ràng buộc khóa gồm những cột nào, theo thứ tự `ordinal_position`;
- khóa chính của một bảng: nối `table_constraints` (loại `PRIMARY KEY`) với `key_column_usage`;
- `referential_constraints` nối mỗi khóa ngoại với khóa mà nó trỏ tới, qua `unique_constraint_name`, kèm chính sách `delete_rule`;
- bản đồ quan hệ: nối `referential_constraints` với `key_column_usage` hai lần, khớp `position_in_unique_constraint` với `ordinal_position`;
- bản đồ chỉ chứa những quan hệ được khai báo: hãy luôn khai báo khóa ngoại;
- nối các view metadata theo cả schema lẫn tên ràng buộc.

## Quiz

### Câu 1

Vì sao cần `key_column_usage`, khi `table_constraints` đã cho biết bảng nào có khóa chính?

- A. Vì `table_constraints` không có tên bảng
- B. Vì `table_constraints` không cho biết ràng buộc gồm những cột nào
- C. Vì `key_column_usage` chạy nhanh hơn
- D. Không cần; hai view chứa cùng thông tin

**Đáp án: B.** Một ràng buộc có thể gồm nhiều cột, nên các cột được ghi ở một view riêng, mỗi cột một dòng.

### Câu 2

Khóa chính của `order_items` xuất hiện trong `key_column_usage` thế nào?

- A. Một dòng, với cột `order_id`
- B. Hai dòng: `order_id` ở vị trí 1 và `product_id` ở vị trí 2
- C. Hai dòng, cùng vị trí 1
- D. Không xuất hiện, vì khóa ghép không được ghi lại

**Đáp án: B.** Mỗi cột của khóa ghép là một dòng, và `ordinal_position` giữ thứ tự của chúng.

### Câu 3

Trong `referential_constraints`, cột `unique_constraint_name` chứa gì?

- A. Tên bảng cha
- B. Tên cột khóa ngoại
- C. Tên khóa chính, hay khóa duy nhất, mà khóa ngoại trỏ tới
- D. Tên của chính khóa ngoại

**Đáp án: C.** Muốn biết bảng và cột cha, bạn tra tiếp tên khóa đó trong `key_column_usage`.

### Câu 4

Cột `delete_rule` của một khóa ngoại ghi `NO ACTION`. Điều này nghĩa là gì?

- A. Xóa dòng cha sẽ xóa theo các dòng con
- B. Xóa dòng cha đang được tham chiếu sẽ bị chặn
- C. Khóa ngoại không được kiểm tra
- D. Các dòng con được đặt thành `NULL`

**Đáp án: B.** Đây là hành vi mặc định mà bạn đã gặp ở bài A18; `CASCADE` và `SET NULL` sẽ hiện ra với chính tên của chúng.

### Câu 5

Cột `manager_id` của `employees` trỏ tới một nhân viên khác, nhưng không xuất hiện trong bản đồ quan hệ. Vì sao?

- A. Vì một bảng không thể trỏ tới chính nó
- B. Vì không có khóa ngoại nào được khai báo cho cột này
- C. Vì cột này có giá trị `NULL`
- D. Vì `information_schema` bỏ qua các cột tên `manager_id`

**Đáp án: B.** Một bảng hoàn toàn có thể có khóa ngoại trỏ tới chính nó; nhưng metadata chỉ ghi lại những gì được khai báo.

## Thực hành

### Bài 1. Ai đang trỏ tới sản phẩm?

Trước khi đổi cấu trúc bảng `products`, hãy liệt kê mọi bảng và cột đang trỏ tới nó, kèm chính sách khi xóa của mỗi khóa ngoại.

Gợi ý: câu truy vấn bản đồ quan hệ, lọc theo bảng cha, thêm cột `delete_rule` của `referential_constraints`.

**Lời giải**

```sql
SELECT con.table_name AS bang_con,
       con.column_name AS cot_con,
       rc.delete_rule
FROM information_schema.referential_constraints rc
JOIN information_schema.key_column_usage con
  ON con.constraint_schema = rc.constraint_schema
 AND con.constraint_name = rc.constraint_name
JOIN information_schema.key_column_usage cha
  ON cha.constraint_schema = rc.unique_constraint_schema
 AND cha.constraint_name = rc.unique_constraint_name
 AND cha.ordinal_position = con.position_in_unique_constraint
WHERE rc.constraint_schema = 'main' AND cha.table_name = 'products'
ORDER BY bang_con;
```

**Kết quả:**

| bang_con | cot_con | delete_rule |
|---|---|---|
| order_items | product_id | NO ACTION |
| reviews | product_id | NO ACTION |

Hai bảng con, `order_items` và `reviews`, cả hai đều chặn việc xóa. Một sản phẩm đã từng được bán hay được đánh giá không thể bị xóa, đúng như bạn đã gặp ở bài A09; còn trong môi trường học, đổi tên một bảng đang được tham chiếu cũng bị chặn, như bài A04 đã cho thấy.

### Bài 2. Bảng nào không có khóa chính?

Một bảng không có khóa chính thường là dấu hiệu của sự cố: nó có thể chứa dòng trùng lặp mà không có cách nào phân biệt. Tạo bảng sao lưu `kh_sao_luu` từ `customers` bằng `CREATE TABLE … AS`, rồi viết câu truy vấn tìm mọi bảng thật trong schema `main` không có khóa chính.

Gợi ý: `NOT EXISTS` trên `table_constraints` với loại `PRIMARY KEY`.

**Lời giải**

```sql
CREATE TABLE kh_sao_luu AS SELECT * FROM customers;
```

**Kết quả:**

| Count |
|---|
| 15 |

```sql
SELECT t.table_name
FROM information_schema.tables t
WHERE t.table_schema = 'main'
  AND t.table_type = 'BASE TABLE'
  AND NOT EXISTS (
      SELECT 1
      FROM information_schema.table_constraints tc
      WHERE tc.table_schema = t.table_schema
        AND tc.table_name = t.table_name
        AND tc.constraint_type = 'PRIMARY KEY'
  )
ORDER BY t.table_name;
```

**Kết quả:**

| table_name |
|---|
| kh_sao_luu |

Chỉ bảng sao lưu vừa tạo không có khóa chính, vì `CREATE TABLE … AS` chỉ chép dữ liệu và kiểu, như bạn đã biết từ bài A02. Chạy câu truy vấn này định kỳ trên một database thật giúp phát hiện những bảng tạm bị bỏ quên, hay những bảng được tạo vội mà thiếu thiết kế.

### Bài 3. Từ điển dữ liệu của một bảng

Viết câu truy vấn tạo **từ điển dữ liệu** cho bảng `orders`: mỗi cột một dòng, theo thứ tự trong bảng, gồm tên cột, kiểu, có được `NULL` không, có thuộc khóa chính không (`'PK'` hoặc để trống), và nếu là khóa ngoại thì trỏ tới bảng nào, cột nào.

Gợi ý: hai CTE, một cho các cột khóa chính, một cho bản đồ quan hệ; rồi `LEFT JOIN` cả hai vào `information_schema.columns`.

**Lời giải**

```sql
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
SELECT c.ordinal_position, c.column_name, c.data_type, c.is_nullable,
       CASE WHEN kc.column_name IS NOT NULL THEN 'PK' END AS khoa_chinh,
       q.bang_cha, q.cot_cha
FROM information_schema.columns c
LEFT JOIN khoa_chinh kc
  ON kc.table_name = c.table_name AND kc.column_name = c.column_name
LEFT JOIN quan_he q
  ON q.bang_con = c.table_name AND q.cot_con = c.column_name
WHERE c.table_schema = 'main' AND c.table_name = 'orders'
ORDER BY c.ordinal_position;
```

**Kết quả:**

| ordinal_position | column_name | data_type | is_nullable | khoa_chinh | bang_cha | cot_cha |
|---|---|---|---|---|---|---|
| 1 | order_id | INTEGER | NO | PK | NULL | NULL |
| 2 | customer_id | INTEGER | NO | NULL | customers | customer_id |
| 3 | employee_id | INTEGER | YES | NULL | employees | employee_id |
| 4 | order_date | DATE | NO | NULL | NULL | NULL |
| 5 | delivered_date | DATE | YES | NULL | NULL | NULL |
| 6 | status | VARCHAR | NO | NULL | NULL | NULL |
| 7 | payment_method | VARCHAR | NO | NULL | NULL | NULL |
| 8 | total_amount | INTEGER | YES | NULL | NULL | NULL |

Tám cột, đủ để một người mới hiểu bảng `orders` trong vài giây: `order_id` là khóa chính, `customer_id` bắt buộc và trỏ tới `customers`, `employee_id` được phép trống và trỏ tới `employees`. Đổi `'orders'` thành tên bảng khác, bạn có ngay từ điển của bảng đó; bỏ hẳn điều kiện tên bảng và sắp theo `c.table_name` trước, bạn có từ điển của cả database. Bài A40 sẽ dùng đúng ý tưởng này để kiểm kê toàn bộ cửa hàng.
