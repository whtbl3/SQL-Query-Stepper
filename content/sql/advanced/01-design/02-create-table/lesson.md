---
schema_version: 1
id: sql-advanced-create-table
title: "CREATE TABLE, ràng buộc, ALTER và DROP"
description: Biến một quy tắc dữ liệu thành cột, kiểu và ràng buộc; phân biệt cấu
  trúc đúng với dữ liệu đúng.
order: 2
estimated_minutes: 20
time_breakdown:
  reading: 18
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-02
supersedes_pilot_ids: []
prerequisites:
- sql-basic-bang-khoa-quan-he
- sql-basic-kieu-du-lieu-null
status: published
---

# CREATE TABLE, ràng buộc, ALTER và DROP

Mỗi sản phẩm cần một mã để tra cứu và một giá để tính tiền. PostgreSQL có thể kiểm tra những quy tắc đó ngay lúc ghi dòng. Hãy đọc định nghĩa từng cột trong bảng thử rồi theo dấu một sản phẩm từ lúc được thêm đến lúc được chấp nhận.

Hãy chạy các khối SQL theo thứ tự trong một phiên PostgreSQL thử nghiệm. Hai bảng tạm sẽ dùng chung dữ liệu từ phần đầu.

## CREATE TABLE

### Khai báo những cột và quy tắc của bảng sản phẩm

Hãy thiết kế bảng từ việc sẽ xảy ra khi nhập một mặt hàng. Trước hết cần một số để các bảng khác tham chiếu, rồi đến mã như `PEN` mà kho dùng để tra cứu. Hai giá trị ấy cần hai quy tắc riêng. Một dòng có mã nội bộ mới vẫn phải bị từ chối nếu dùng lại mã `PEN`.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    code text NOT NULL UNIQUE,
    unit_price numeric(10, 2) NOT NULL CHECK (unit_price >= 0),
    stock_quantity integer NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0)
);
```

Đọc định nghĩa từ trên xuống. `TEMP` giữ bảng trong phiên thử nghiệm. `PRIMARY KEY` bảo vệ mã nội bộ. `NOT NULL UNIQUE` trên `code` yêu cầu có mã kho và mỗi mã chỉ thuộc một sản phẩm. Ở cột `unit_price`, `numeric(10, 2)` lưu số thập phân với hai chữ số phần lẻ, còn `CHECK (unit_price >= 0)` thực thi quy tắc giá. PostgreSQL cần cả hai thông tin để biết giá được biểu diễn thế nào và giá nào được chấp nhận. Kiểu là lớp thứ nhất: nó quyết định giá trị được lưu thành gì, hoặc báo lỗi nếu không biểu diễn được. Ràng buộc là lớp thứ hai: nó quyết định giá trị đã có kiểu đó có được nhận hay không.

`CHECK` chỉ từ chối khi biểu thức ra FALSE. Nếu bỏ `NOT NULL`, giá `NULL` làm `NULL >= 0` ra UNKNOWN, và CHECK vẫn cho qua. Vì vậy `unit_price` cần `NOT NULL` riêng bên cạnh CHECK. Tương tự, khóa chính chỉ chặn `product_id` trùng. Một dòng `(2, 'PEN', …)` có mã nội bộ mới nên qua khóa chính, và chính `UNIQUE` trên `code` mới chặn nó.

Riêng với tồn kho, ta muốn thêm sản phẩm mới ngay cả khi chưa nhập hàng. Sau khi xác định số lượng là số nguyên và có thể bắt đầu từ 0, ta đặt `DEFAULT 0`. Bây giờ hãy thử để trống hẳn cột tồn kho trong danh sách cột của câu `INSERT`.

## Lần theo một bản ghi được chấp nhận

Trong lệnh ghi dưới đây, có ba giá trị cho ba cột được nêu tên. Trước khi đọc kết quả, hãy dự đoán giá trị của cột thứ tư.

```sql
INSERT INTO demo_products (product_id, code, unit_price)
VALUES (1, 'PEN', 5.00);
SELECT product_id, code, unit_price, stock_quantity
FROM demo_products;
```

Dòng đọc lại là `(1, 'PEN', 5.00, 0)`. PostgreSQL điền 0 vì `stock_quantity` bị bỏ khỏi câu lệnh. Nếu câu lệnh có ghi cột này và giá trị đưa vào là `NULL`, đó là dữ liệu được truyền tường minh. `DEFAULT` chỉ dùng khi cột vắng mặt, nên nó không thay thế `NULL` này, và ràng buộc `NOT NULL` sẽ từ chối.

Bảng dưới thử từng đầu vào trên `demo_products` lúc đang chỉ có PEN. Mỗi lần thử là `INSERT INTO demo_products (product_id, code, unit_price) VALUES …`; lần thử tồn kho `NULL` thêm `stock_quantity` vào danh sách cột. Trước khi đọc cột cuối, hãy đoán quy tắc nào quyết định từng dòng.

| Đầu vào thử | Quy tắc quyết định | Kết quả trên PostgreSQL 16 |
| --- | --- | --- |
| `(1, 'PEN', 5.00)`, bỏ tồn kho | `DEFAULT 0` | Nhận, đọc lại `(1, PEN, 5.00, 0)` |
| `(2, 'PEN', 7.00)` | `UNIQUE` trên `code` | `duplicate key value violates unique constraint "demo_products_code_key"` |
| `(2, 'INK', 7.00, NULL)` | `NOT NULL` trên `stock_quantity` | `null value in column "stock_quantity" of relation "demo_products" violates not-null constraint` |
| `(2, 'INK', NULL)` | `NOT NULL` trên `unit_price` | `null value in column "unit_price" of relation "demo_products" violates not-null constraint` |
| `(2, 'INK', -1)` | `CHECK (unit_price >= 0)` | `new row for relation "demo_products" violates check constraint "demo_products_unit_price_check"` |
| `(2, 'INK', 100000000.00)` | Kiểu `numeric(10, 2)` | `numeric field overflow` |

Dòng cuối dừng ở lớp kiểu. `numeric(10, 2)` có 10 chữ số, 2 chữ số ở phần lẻ, nên phần nguyên chỉ còn 8 chữ số và giá phải nhỏ hơn 10^8. Giá trị không chuyển được sang kiểu của cột thì chưa tới bước xét ràng buộc. Mỗi lệnh lỗi bị hủy hoàn toàn, nên sau năm lần thử bảng vẫn chỉ có dòng PEN.

![Cùng một bảng nhận hai lần ghi. Giá hợp lệ và cột tồn kho bị bỏ qua tạo thành dòng có mặc định 0. Giá âm bị chặn bởi kiểm tra giá.](/images/lessons/sql-advanced-02-create-table.svg)

## Kiểu dữ liệu và CHECK

### Thử một giá có nhiều chữ số và một mã rỗng

Cửa hàng nhận giá 5.235 từ hệ thống nhập hàng. Khi lưu vào cột numeric(10, 2), PostgreSQL làm tròn về 5.24. Mã bưu chính '00123' lại cần giữ nguyên năm ký tự. Nếu ép mã này thành integer, kết quả là 123 và hai số 0 đầu biến mất. Chạy câu đọc sau để nhìn cả hai thay đổi cùng lúc.

```sql
SELECT 5.235::numeric(10, 2) AS saved_price,
       '00123'::text AS postal_code,
       '00123'::integer AS postal_code_as_number,
       ''::text IS NULL AS empty_is_null;
```

| saved_price | postal_code | postal_code_as_number | empty_is_null |
| ---: | --- | ---: | --- |
| 5.24 | 00123 | 123 | false |

Dòng cuối của câu SELECT kiểm tra điều dễ nhầm khi nhập mã kho. Chuỗi rỗng '' khác NULL, nên NOT NULL vẫn chấp nhận mã rỗng. Nếu cửa hàng muốn chặn cả mã chỉ toàn dấu cách, dùng CHECK (btrim(code) <> '') cùng NOT NULL. Mã 'PEN' qua điều kiện vì sau khi bỏ khoảng trắng vẫn còn chữ. Mã '   ' thành '' và bị từ chối.

## CREATE TABLE AS

### Chụp danh sách sản phẩm đang có để đối soát

Giả sử cần giữ giá và tồn kho lúc bắt đầu đối soát. Bảng demo_products hiện có dòng PEN giá 5.00, tồn 0 từ câu INSERT phía trên. Tạo một bảng tạm từ kết quả SELECT rồi đọc dòng vừa chép.

```sql
CREATE TEMP TABLE demo_product_snapshot AS
SELECT product_id, code, unit_price, stock_quantity
FROM demo_products;

SELECT product_id, code, unit_price, stock_quantity
FROM demo_product_snapshot
ORDER BY product_id;
```

Bảng mới đang có đúng (1, 'PEN', 5.00, 0). Số 0 này là **giá trị đã chép** từ dòng PEN. Muốn biết bảng mới có DEFAULT 0 hay không, hãy thêm một sản phẩm mà không gửi cột tồn kho. Chạy hai lệnh dưới đây trong cùng phiên rồi đối chiếu stock_quantity của BOOK.

```sql
INSERT INTO demo_products (product_id, code, unit_price)
VALUES (2, 'BOOK', 12.00)
RETURNING stock_quantity;

INSERT INTO demo_product_snapshot (product_id, code, unit_price)
VALUES (2, 'BOOK', 12.00)
RETURNING stock_quantity;
```

| Nơi ghi BOOK | stock_quantity |
| --- | --- |
| demo_products | 0 |
| demo_product_snapshot | NULL |

Bảng nguồn có DEFAULT 0. Bảng chụp có cùng cột nhưng không có mặc định và không có NOT NULL trên cột đó. Thử tiếp đổi giá BOOK xuống -1. UPDATE dưới đây chạy được trên bản chụp. Khi thay tên đích bằng demo_products, cùng thao tác bị CHECK từ chối và BOOK ở bảng nguồn vẫn giá 12.00. Khóa chính và chỉ mục nguồn cũng không được tạo lại bằng câu SELECT. Trước khi dùng một bản chụp để tiếp nhận lần nhập mới, kiểm tra riêng những quy tắc mà đường ghi cần.

```sql
UPDATE demo_product_snapshot
SET unit_price = -1
WHERE product_id = 2
RETURNING product_id, unit_price, stock_quantity;
```

| product_id | unit_price | stock_quantity |
| ---: | ---: | --- |
| 2 | -1.00 | NULL |

Bản chụp nhận giá -1.00 vì không có CHECK. Tồn kho vẫn là `NULL` như lúc ghi BOOK vào bản chụp ở bảng trên.

## ALTER TABLE và DROP TABLE

### Thêm đơn vị tiền tệ rồi dọn bảng đối soát

Giá của PEN và BOOK được lưu bằng VND. Khi thêm cột tiền tệ bắt buộc, ta cần xác định giá trị cho cả hai sản phẩm đã có. Thử trên bảng `demo_products`, nơi đang có PEN và BOOK. Trước khi chạy, hãy dự đoán: nếu bỏ `DEFAULT 'VND'` khỏi lệnh `ALTER`, hai dòng cũ sẽ nhận giá trị gì? Câu SELECT đọc cột mới, còn câu đọc metadata kiểm tra khai báo của chính cột đó trong schema tạm của phiên.

```sql
ALTER TABLE demo_products ADD COLUMN currency_code text NOT NULL DEFAULT 'VND';

SELECT code, currency_code FROM demo_products ORDER BY code;

SELECT column_name, is_nullable
FROM information_schema.columns
WHERE table_name = 'demo_products'
  AND column_name = 'currency_code'
  AND table_schema = (SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema());

DROP TABLE demo_product_snapshot;
```

Câu đọc dữ liệu trả BOOK và PEN, đều mang mã VND. Metadata trả một dòng `currency_code | NO`, xác nhận cột được khai báo bắt buộc. Ở đây `DEFAULT 'VND'` cũng áp dụng cho các lần nhập sau nếu câu lệnh bỏ cột tiền tệ. Chỉ chọn giá trị đó nếu phù hợp với cả dữ liệu cũ lẫn cách nhập mới.

Nếu bỏ `DEFAULT 'VND'`, PEN và BOOK sẽ nhận `NULL` ở cột mới. Ràng buộc `NOT NULL` không cho phép điều đó, nên cả lệnh `ALTER` lỗi với `column "currency_code" of relation "demo_products" contains null values`. Bảng giữ nguyên và không có cột mới. Trên bảng đã có dòng, cột bắt buộc cần một `DEFAULT`, hoặc phải thêm cột cho phép NULL, điền giá trị rồi mới đặt `NOT NULL`.

Câu cuối bỏ **bảng chụp** cùng các dòng trong đó. Bảng `demo_products` vẫn giữ hai mặt hàng. Khi không ghi tùy chọn, `DROP TABLE` dùng `RESTRICT`. Nếu một view hay khóa ngoại của bảng khác phụ thuộc vào bảng, lệnh lỗi `cannot drop table … because other objects depend on it` và không bỏ gì. `CASCADE` bỏ luôn view phụ thuộc hoặc ràng buộc khóa ngoại trỏ tới bảng. Kiểm tra đối tượng nào dùng bảng trước khi cân nhắc `CASCADE`.

Ôn lại khi một cột phải tham chiếu sang bảng khác trong [Bảng, khóa và các mối quan hệ](/#/lesson/basic-02/learn). Bài [Kiểm tra cấu trúc qua metadata](/#/lesson/advanced-36/learn) giải thích cách tìm cột của một bảng chưa quen.

## Ghi nhớ

Đọc một định nghĩa bảng bằng các đầu vào thử: thiếu cột, NULL, giá âm, mã trùng và giá quá lớn. Với mỗi đầu vào, chỉ ra chính quy tắc nào chấp nhận hoặc từ chối nó. Đó là cách kiểm tra thiết kế có thể thực thi được.

- Thiếu cột: `DEFAULT` điền giá trị. `NULL` ghi tường minh: `NOT NULL` chặn, còn `CHECK` một mình cho qua vì biểu thức ra UNKNOWN.
- Giá âm: `CHECK` chặn. Mã trùng: `UNIQUE` chặn dù khóa chính mới. Giá quá lớn: kiểu `numeric(10, 2)` báo `numeric field overflow`.
- `CREATE TABLE AS` chỉ chép dữ liệu và kiểu, không mang theo `DEFAULT`, `NOT NULL`, `CHECK` hay khóa.
- Thêm cột `NOT NULL` vào bảng đã có dòng cần `DEFAULT`. `DROP TABLE` mặc định `RESTRICT`.

## Đọc thêm

[PostgreSQL 16: Data definition](https://www.postgresql.org/docs/16/ddl.html)
