---
schema_version: 1
id: sql-advanced-upsert
title: UPSERT và chính sách khi trùng khóa
description: Xác định khóa xung đột và lựa chọn bỏ qua hoặc cập nhật mà vẫn giữ đúng
  ý nghĩa nhập lại dữ liệu.
order: 6
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-12
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-create-table
- sql-advanced-commit-rollback
status: published
---

# UPSERT và chính sách khi trùng khóa

Bảng giá vừa nhận mã `PEN` từ nguồn đồng bộ. Nếu đây là mã mới thì cần thêm dòng. Nếu đã có, người vận hành muốn cập nhật giá trên dòng đó. Trước khi thử hai lần nhập, hãy chỉ ra ràng buộc nào cho PostgreSQL biết hai dòng nói về cùng một mã.

## INSERT ... ON CONFLICT

### Thêm giá mới hoặc cập nhật mã đã có

Chạy phần chuẩn bị trước. Bảng có một dòng `PEN` giá 5, và `code` là khóa chính.

```sql
CREATE TEMP TABLE demo_products (
    code text PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0)
);
INSERT INTO demo_products VALUES ('PEN', 5);
```

Theo riêng mã `PEN` qua lần nhập thứ hai. Hãy phân biệt dòng đang có giá 5 trong bảng với dòng đề xuất giá 6. Cả hai có cùng mã, nên khóa chính sẽ quyết định có đi qua nhánh xung đột hay không.

```sql
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 6)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

`(code)` sau `ON CONFLICT` là conflict target. PostgreSQL dùng nó để tìm một unique index hoặc ràng buộc unique có đúng các cột ấy. Ở đây đó là chỉ mục của khóa chính, `demo_products_pkey`. Chỉ mục được chọn gọi là arbiter: dòng đề xuất "xung đột" khi chèn nó sẽ vi phạm arbiter. `PEN` đã có, nên `DO UPDATE` được xét. `RETURNING` trả một dòng `PEN | 6.00`, vì cột `numeric(10, 2)` luôn in hai chữ số thập phân.

![Mã PEN chạm khóa hai lần. Lần khác giá cập nhật, lần trùng giá không trả dòng. BOOK có thể chèn mới.](/images/lessons/sql-advanced-12-upsert.svg)

### Khi conflict target không khớp ràng buộc nào

Cột `price` không có unique index. Hãy đoán xem PostgreSQL sẽ bỏ qua đề xuất hay báo lỗi. Bản ghi phiên psql dưới đây cho thấy phản hồi của PostgreSQL 16, mỗi phản hồi nằm ngay dưới câu lệnh của nó:

```text
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6)
ON CONFLICT (price) DO NOTHING;
ERROR:  there is no unique or exclusion constraint matching the ON CONFLICT specification
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6)
ON CONFLICT DO UPDATE SET price = EXCLUDED.price;
ERROR:  ON CONFLICT DO UPDATE requires inference specification or constraint name
LINE 3: ON CONFLICT DO UPDATE SET price = EXCLUDED.price;
        ^
HINT:  For example, ON CONFLICT (column_name).
```

Câu thứ nhất báo lỗi trước khi xét dòng nào: PostgreSQL không tìm được arbiter cho `(price)`, dù `PEN` thật ra trùng khóa chính. Câu thứ hai thiếu target. `DO UPDATE` bắt buộc phải có target, vì PostgreSQL cần biết sẽ cập nhật dòng nào. `DO NOTHING` thì cho phép bỏ target: khi đó vi phạm bất kỳ ràng buộc unique nào cũng khiến dòng bị bỏ qua.

## ON CONFLICT DO UPDATE

### Đọc ba kết quả của cùng một lệnh nhập

Trong nhánh cập nhật, `EXCLUDED` là dòng đề xuất bị từ chối chèn, còn `current` là alias đặt bằng `AS current` cho dòng đang lưu. Lần đầu, `current.price` đọc 5 và `EXCLUDED.price` đọc 6. Điều kiện `WHERE` đúng, nên `SET` ghi giá 6. Đó là kết quả thứ nhất: cập nhật, có trong `RETURNING`.

Giờ bảng có PEN 6. Gửi lại PEN giá 6 cùng một mã mới `BOOK` giá 9. Dự đoán `RETURNING` có mấy dòng.

```sql
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 6), ('BOOK', 9)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

`RETURNING` chỉ có một dòng `BOOK | 9.00`.

- Với `PEN`, hai vế đều là 6, điều kiện sai, nên dòng bị bỏ qua và không có trong `RETURNING`. Đó là kết quả thứ hai: gặp bản trùng nhưng giữ nguyên.
- Với `BOOK`, không có xung đột, nên dòng đi thẳng vào nhánh chèn với giá lấy từ `VALUES`. Đó là kết quả thứ ba: chèn mới.

Ở phía gọi, cần phân biệt kết quả rỗng “đã đồng bộ từ trước” với lỗi câu lệnh.

Ba chi tiết của nhánh này dễ bị bỏ sót:

- Điều kiện dùng `IS DISTINCT FROM` thay vì `<>`, vì `NULL <> 1` cho NULL, và `WHERE` coi NULL như sai. Còn `NULL IS DISTINCT FROM 1` cho true. Cột `price` ở đây là `NOT NULL`, nhưng cách viết này vẫn đúng khi áp dụng cho cột cho phép NULL.
- `CHECK` vẫn áp dụng ở nhánh cập nhật, trên dòng mà `SET` tạo ra. Bản ghi phiên psql ngay sau danh sách này cho thấy điều đó.
- Dòng bị `WHERE` loại khỏi cập nhật vẫn bị khóa dòng cho tới khi transaction kết thúc. Một phiên khác muốn sửa PEN lúc đó phải chờ.

Bảng đang có PEN 6. Lệnh thứ nhất gửi `('PEN', 1)`: giá 1 hợp lệ, `PEN` trùng khóa, nên lệnh đi nhánh `DO UPDATE`. Ở đó `SET price = current.price - 10` tính 6 − 10 = −4, và chính dòng sau cập nhật này vi phạm `CHECK`. Lệnh thứ hai cho thấy một đề xuất tự nó đã sai, như `('PEN', -1)`, bị từ chối trước khi PostgreSQL xét tới xung đột: `CHECK` được kiểm trên dòng đề xuất ngay lúc chèn thử, nên ngay cả `DO NOTHING` cũng không bỏ qua nó được.

```text
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 1)
ON CONFLICT (code) DO UPDATE
SET price = current.price - 10;
ERROR:  new row for relation "demo_products" violates check constraint "demo_products_price_check"
DETAIL:  Failing row contains (PEN, -4.00).
INSERT INTO demo_products (code, price)
VALUES ('PEN', -1)
ON CONFLICT (code) DO NOTHING;
ERROR:  new row for relation "demo_products" violates check constraint "demo_products_price_check"
DETAIL:  Failing row contains (PEN, -1.00).
```

### Đưa mỗi mã về một đề xuất trước khi ghi

Nếu tệp gửi cả PEN giá 6 và PEN giá 7 trong cùng một `INSERT`, PostgreSQL luôn từ chối. Lệnh dưới báo `ON CONFLICT DO UPDATE command cannot affect row a second time` và bỏ cả câu lệnh, kể cả các dòng không trùng. Hai đề xuất cùng tìm đến một dòng PEN.

```sql
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6), ('PEN', 7)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price;
```

Hãy nhóm tệp theo code trước, phát hiện trùng và chọn bản có thời điểm hiệu lực mới nhất khi nghiệp vụ cho phép. Nếu file có số phiên bản do nguồn cấp, đọc khối dưới để xác định một đề xuất trên mỗi mã. Ví dụ giả định phiên bản cao hơn thắng.

```sql
WITH import_rows(code, price, source_version) AS (
  VALUES ('PEN', 6, 10), ('PEN', 7, 11), ('BOOK', 9, 2)
)
SELECT DISTINCT ON (code) code, price, source_version
FROM import_rows
ORDER BY code, source_version DESC;
```

| code | price | source_version |
| --- | ---: | ---: |
| BOOK | 9 | 2 |
| PEN | 7 | 11 |

`DISTINCT ON (code)` giữ dòng đầu tiên của mỗi mã theo `ORDER BY`. Nếu có hai dòng cùng mã và cùng phiên bản, hãy kiểm tra chúng giống nhau hoặc dùng tiêu chí phá hòa được nghiệp vụ chấp nhận. Sau đó chỉ đưa hai dòng đã kiểm tra vào `INSERT ... SELECT`:

```sql
INSERT INTO demo_products AS current (code, price)
SELECT DISTINCT ON (code) code, price
FROM (
  VALUES ('PEN', 6, 10), ('PEN', 7, 11), ('BOOK', 9, 2)
) AS import_rows(code, price, source_version)
ORDER BY code, source_version DESC
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

Bảng đang có BOOK 9 và PEN 6. `RETURNING` trả một dòng `PEN | 7.00`. BOOK 9 trùng giá đang lưu nên bị bỏ qua.

## ON CONFLICT DO NOTHING

### Một mã trùng có thể mang dữ liệu đã đổi

Sau các khối trên, bảng có BOOK 9 và PEN 7. Tệp gửi `('PEN', 8)`. Dự đoán `RETURNING` và lần đọc lại.

```sql
INSERT INTO demo_products (code, price)
VALUES ('PEN', 8)
ON CONFLICT (code) DO NOTHING
RETURNING code, price;
SELECT code, price FROM demo_products ORDER BY code;
```

PostgreSQL tìm thấy mã PEN và bỏ dòng gửi vào. `RETURNING` rỗng, còn `SELECT` đọc lại `BOOK | 9.00` và `PEN | 7.00`. Kết quả đó chỉ cho biết mã đã tồn tại. Để phân biệt tệp được gửi lại nguyên văn với bản sửa giá, đối chiếu giá đang lưu với giá tệp, hoặc đọc phiên bản của bản ghi nếu nguồn có cung cấp.

### Khóa NULL không bao giờ xung đột

Một ràng buộc `UNIQUE` trên cột cho phép NULL mặc định coi các NULL là khác nhau. Vì vậy một dòng có khóa NULL không bao giờ xung đột, và `ON CONFLICT` không chặn được bản trùng. Dự đoán số dòng sau hai lần gửi cùng một sản phẩm chưa có mã vạch.

```sql
CREATE TEMP TABLE demo_barcodes (
    barcode text UNIQUE,
    label text NOT NULL
);
INSERT INTO demo_barcodes VALUES (NULL, 'loose pen')
ON CONFLICT (barcode) DO NOTHING;
INSERT INTO demo_barcodes VALUES (NULL, 'loose pen')
ON CONFLICT (barcode) DO NOTHING;
SELECT count(*) AS rows FROM demo_barcodes;
```

Cả hai lần đều chèn, nên `rows` là 2. Muốn khóa NULL cũng được coi là trùng, đặt `NOT NULL` cho cột khóa, hoặc dùng `UNIQUE NULLS NOT DISTINCT` (có từ PostgreSQL 15).

## Nhập lại và đồng thời

### Nguyên tử không đồng nghĩa với idempotent

Khi hai phiên cùng gửi `INSERT ... ON CONFLICT` cho mã PEN ở mức cô lập mặc định Read Committed, PostgreSQL bảo đảm mỗi lệnh hoặc chèn hoặc cập nhật một cách nguyên tử, và không lệnh nào gặp lỗi trùng khóa. Nếu phiên đầu vừa chèn PEN mà chưa commit, phiên sau chờ. Khi phiên đầu commit, phiên sau đi nhánh cập nhật. Cách đọc `SELECT` để kiểm tra rồi mới `INSERT` không có bảo đảm này: cả hai phiên có thể cùng thấy “chưa có” và phiên thứ hai bị lỗi `duplicate key`.

Nguyên tử chưa có nghĩa là chạy lại an toàn. Hãy thử cộng số lượng thay vì đặt giá đích. Tồn ban đầu là 5, một sự kiện nhập thêm 2, rồi cùng sự kiện ấy được gửi lại. Dự đoán hai giá trị `RETURNING`.

```sql
CREATE TEMP TABLE demo_stock_levels (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock_levels VALUES ('PEN', 5);
-- First delivery
INSERT INTO demo_stock_levels AS current (code, quantity)
VALUES ('PEN', 2)
ON CONFLICT (code) DO UPDATE
SET quantity = current.quantity + EXCLUDED.quantity
RETURNING code, quantity;
-- The same event delivered again
INSERT INTO demo_stock_levels AS current (code, quantity)
VALUES ('PEN', 2)
ON CONFLICT (code) DO UPDATE
SET quantity = current.quantity + EXCLUDED.quantity
RETURNING code, quantity;
```

Lần đầu trả `PEN | 7`, lần gửi lại trả `PEN | 9`, dù chỉ mong đợi 7. `SET quantity = current.quantity + EXCLUDED.quantity` là cộng thêm, không phải đặt giá trị đích, nên mỗi lần chạy lại cộng thêm một lần. Tính idempotent phụ thuộc công thức và danh tính yêu cầu, không chỉ sự có mặt của `ON CONFLICT`. Dùng mã sự kiện để nhận ra lần gửi lại trước khi cộng.

### Bản ghi cũ đến muộn

UPSERT cũng không tự giải quyết bản ghi nguồn cũ đến sau bản mới. Bảng dưới lưu cả phiên bản nguồn. PEN đang ở phiên bản 11, giá 7. Bản ghi phiên bản 10, giá 6, đến muộn.

```sql
CREATE TEMP TABLE demo_synced_prices (
    code text PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0),
    source_version integer NOT NULL
);
INSERT INTO demo_synced_prices VALUES ('PEN', 7, 11);
INSERT INTO demo_synced_prices AS current (code, price, source_version)
VALUES ('PEN', 6, 10)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price,
    source_version = EXCLUDED.source_version
WHERE current.source_version < EXCLUDED.source_version
RETURNING code, price, source_version;
```

`current.source_version < EXCLUDED.source_version` là 11 < 10, sai, nên `RETURNING` rỗng và bảng giữ `PEN | 7.00 | 11`. Thiếu điều kiện này, bản cũ sẽ ghi đè giá mới.

## Ghi nhớ

- Conflict target phải khớp một unique index hoặc ràng buộc unique. Nếu không khớp, lệnh báo lỗi. `DO UPDATE` bắt buộc có target, `DO NOTHING` thì không.
- Mỗi dòng đề xuất đi một trong ba đường: chèn mới, cập nhật, hoặc bỏ qua. Chỉ hai đường đầu xuất hiện trong `RETURNING`.
- Một lệnh không được chạm cùng một dòng hai lần. Lọc trùng trong đầu vào trước khi ghi.
- Khóa NULL trên cột `UNIQUE` thường không bao giờ xung đột.
- UPSERT nguyên tử dưới đồng thời, nhưng phép cộng và bản ghi đến muộn cần quy tắc riêng.

UPSERT là một chính sách xung đột có chủ ý. Chọn khóa, nguồn được ưu tiên và hành vi khi retry trước khi chọn DO NOTHING hay DO UPDATE.

## Đọc thêm

[PostgreSQL 16: INSERT / ON CONFLICT](https://www.postgresql.org/docs/16/sql-insert.html#SQL-ON-CONFLICT)
