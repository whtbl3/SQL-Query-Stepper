---
schema_version: 1
id: sql-advanced-deduplication
title: Khử trùng có quy tắc bằng ROW_NUMBER
description: Định nghĩa thế nào là trùng, chọn bản ghi giữ lại một cách xác định và
  kiểm tra tập sẽ xóa trước khi thay đổi.
order: 3
estimated_minutes: 28
time_breakdown:
  reading: 20
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-19
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-ranking-window
- sql-advanced-update
status: published
---

# Khử trùng có quy tắc bằng ROW_NUMBER

Bảng liên hệ có nhiều bản ghi cùng email. Trước khi xóa gì, hãy chọn một email và xếp các bản ghi theo tiêu chí giữ lại. Khi thứ tự rõ ràng, `ROW_NUMBER()` cho ta kiểm tra dòng nào đứng đầu và dòng nào sẽ là ứng viên để loại.

## ROW_NUMBER

### Đánh số các hồ sơ để chọn bản giữ lại

Chưa xóa dòng nào ở bước này. Trước tiên, đặt hai dòng có email Alex cạnh nhau và chọn thứ tự mong muốn. Dòng nào cần đứng đầu nếu cùng email được cập nhật ở hai ngày khác nhau?

```sql runnable
WITH contacts(contact_id, email, updated_at) AS (
    VALUES (1, 'alex@example.test', DATE '2026-01-01'),
           (2, 'alex@example.test', DATE '2026-01-03'),
           (3, 'maya@example.test', DATE '2026-01-02')
), numbered AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY email
        ORDER BY updated_at DESC, contact_id DESC
    ) AS rn
    FROM contacts
)
SELECT contact_id, email, updated_at, rn
FROM numbered
ORDER BY email, rn;
```

| contact_id | email | updated_at | rn |
| ---: | --- | --- | ---: |
| 2 | alex@example.test | 2026-01-03 | 1 |
| 1 | alex@example.test | 2026-01-01 | 2 |
| 3 | maya@example.test | 2026-01-02 | 1 |

Đọc danh sách kiểm tra theo email trước. Nếu dữ liệu giả định có chung ngày 03/01 cho cả hai dòng Alex, mã 2 vẫn đứng đầu vì khóa phụ giảm dần. Hãy dự đoán danh sách ID `rn > 1` trước khi chạy lại. Kết quả ở mức dòng ứng viên phải đúng một mã, 1, trước khi bàn chuyện chuyển tham chiếu hoặc xóa.

`PARTITION BY email` tách Alex và Maya thành hai nhóm. Trong nhóm Alex, ngày 3 đứng trước ngày 1, nên mã 2 nhận `rn = 1`, mã 1 nhận `rn = 2`. Maya có nhóm riêng và bắt đầu lại từ 1. Việc xếp số giúp ta nhìn thấy cả bản được giữ lẫn ứng viên loại trước khi sửa dữ liệu.

![Hai email bắt đầu đánh số độc lập. Giữ dòng 2 và 3; mã 1 là ứng viên cần xử lý.](/images/lessons/sql-advanced-19-deduplication.svg)

Thử đổi ngày cập nhật của mã 1 thành ngày 3. Hai dòng Alex lúc này cùng ngày, nên điều kiện phụ `contact_id DESC` giữ mã 2 ở đầu. Khi dùng một thứ tự khác, hãy kiểm tra nó diễn đạt đúng ưu tiên nghiệp vụ và cho một kết quả xác định. Nếu email có thể `NULL`, cần quyết định trước có đem các hồ sơ thiếu mã nhận diện vào cùng nhóm hay loại chúng khỏi dữ liệu khử trùng.

## Bản mới nhất có luôn là bản tốt nhất?

Một bản mới có email đúng nhưng thiếu tên hoặc địa chỉ mà bản cũ giữ. Xóa thẳng bản cũ có thể mất thông tin. Có thể cần một bước hợp nhất field theo quy tắc trước, cùng cách chuyển các tham chiếu từ mã cũ sang mã giữ.

NULL email cũng cần chính sách riêng: PARTITION BY email gom các NULL vào cùng nhóm, nhưng không có email không chứng minh các hồ sơ là cùng người. Thường phải tách chúng khỏi việc khử trùng theo email.

Hồ sơ Alex mã 2 cập nhật ngày 3 nhưng phone là `NULL`. Mã 1 cập nhật ngày 1, có phone và đang gắn với đơn 101. Chọn bản mới nhất sẽ giữ mã 2. Trước khi loại mã 1, cần quyết định có chuyển số điện thoại và liên kết của đơn 101 không. Dòng mới nhất chỉ là bản ưu tiên khi xếp hạng, chưa phải bản hợp nhất hoàn chỉnh.

## Chỉ ghi sau khi kiểm tra tập ứng viên

Với bảng thật, giữ danh sách mã rn > 1 để kiểm tra và thực hiện DELETE theo đúng các mã ấy trong một transaction phù hợp. Đừng dùng cùng một điều kiện mơ hồ vừa định nghĩa trùng vừa xóa mà không xem trước.

### Xóa theo danh sách mã đã xem trước

Không thể đặt window function vào `WHERE` của `DELETE`. Viết `DELETE FROM contacts WHERE ROW_NUMBER() OVER (...) > 1` sẽ gặp lỗi `window functions are not allowed in WHERE`. `WHERE` quyết định từng dòng có được giữ hay không trước khi các số thứ tự được tính. Vì vậy ta đánh số trong một CTE, rồi xóa theo danh sách mã lấy ra từ CTE đó.

Chalkline Store chỉ cho đọc, nên phần này dựng lại ba hồ sơ và đơn 101 bằng bảng tạm trong một phiên PostgreSQL riêng. `demo_orders` tham chiếu `demo_contacts` với `ON DELETE RESTRICT`, giống khóa ngoại `fk_orders_customer_id` của bảng `orders` thật.

```sql
CREATE TEMP TABLE demo_contacts (
    contact_id integer PRIMARY KEY,
    email      text,
    updated_at date NOT NULL,
    phone      text
);
CREATE TEMP TABLE demo_orders (
    order_id   integer PRIMARY KEY,
    contact_id integer NOT NULL
        REFERENCES demo_contacts (contact_id) ON DELETE RESTRICT
);
INSERT INTO demo_contacts VALUES
    (1, 'alex@example.test', DATE '2026-01-01', '555-0101'),
    (2, 'alex@example.test', DATE '2026-01-03', NULL),
    (3, 'maya@example.test', DATE '2026-01-02', '555-0103');
INSERT INTO demo_orders VALUES (101, 1);
```

Lệnh xóa dùng đúng quy tắc của bảng xem trước. `RETURNING` in các mã đã xóa để đối chiếu, giống cách bài [UPDATE](/#/lesson/sql-advanced-update/learn) dùng nó sau một lệnh ghi.

```sql
WITH ranked AS (
    SELECT contact_id,
           ROW_NUMBER() OVER (
               PARTITION BY email
               ORDER BY updated_at DESC, contact_id DESC
           ) AS rn
    FROM demo_contacts
)
DELETE FROM demo_contacts
WHERE contact_id IN (SELECT contact_id FROM ranked WHERE rn > 1)
RETURNING contact_id;
```

Lần chạy này thất bại với lỗi `update or delete on table "demo_contacts" violates foreign key constraint "demo_orders_contact_id_fkey"`, kèm chi tiết `Key (contact_id)=(1) is still referenced from table "demo_orders"`. Mã 1 vẫn còn đơn 101, và `RESTRICT` không cho xóa một dòng đang được tham chiếu. Câu lệnh bị hủy nên không dòng nào bị xóa. Ta phải chuyển tham chiếu sang bản giữ lại trước. Đặt cả hai bước trong một transaction để hoặc cả hai cùng được ghi, hoặc không bước nào được ghi.

```sql
BEGIN;
UPDATE demo_orders SET contact_id = 2
WHERE contact_id = 1
RETURNING order_id, contact_id;

WITH ranked AS (
    SELECT contact_id,
           ROW_NUMBER() OVER (
               PARTITION BY email
               ORDER BY updated_at DESC, contact_id DESC
           ) AS rn
    FROM demo_contacts
)
DELETE FROM demo_contacts
WHERE contact_id IN (SELECT contact_id FROM ranked WHERE rn > 1)
RETURNING contact_id;
COMMIT;
```

`UPDATE` trả một dòng `(101, 2)`: đơn 101 giờ thuộc mã 2. `DELETE` trả đúng một mã, 1, khớp với danh sách `rn > 1` đã xem trước. Nếu `RETURNING` cho thêm mã nào khác, chạy `ROLLBACK` thay cho `COMMIT` rồi kiểm tra lại quy tắc. Số điện thoại `555-0101` của mã 1 mất theo dòng bị xóa nếu chưa được chép sang mã 2. Đó là bước hợp nhất field ở mục trước.

### Ngăn trùng tái phát

Sau làm sạch, nếu domain thực sự yêu cầu email chuẩn hóa duy nhất, thêm ràng buộc hoặc index phù hợp để ngăn tái phát. Nếu không có bảo vệ và chính sách nhập, một lần chạy ROW_NUMBER chỉ làm sạch thời điểm hiện tại.

Có hai hành vi mặc định cần biết. Thứ nhất, ràng buộc `UNIQUE (email)` so giá trị đúng như lưu, nên `' ALEX@example.test'` vẫn được thêm cạnh `alex@example.test`. Muốn chặn trùng theo email đã chuẩn hóa, tạo unique index trên chính biểu thức dùng để phân nhóm. Thứ hai, PostgreSQL 16 mặc định coi các `NULL` là khác nhau trong ràng buộc và index duy nhất (`NULLS DISTINCT`). Nhiều hồ sơ thiếu email vì vậy vẫn hợp lệ, đúng với chính sách không gom các `NULL` thành một người.

```sql
CREATE UNIQUE INDEX demo_contacts_email_norm
    ON demo_contacts (LOWER(TRIM(email)));

INSERT INTO demo_contacts VALUES
    (4, ' ALEX@example.test', DATE '2026-01-04', NULL);

INSERT INTO demo_contacts VALUES
    (5, NULL, DATE '2026-01-04', NULL),
    (6, NULL, DATE '2026-01-05', NULL);
```

Lệnh thêm mã 4 bị từ chối với lỗi `duplicate key value violates unique constraint "demo_contacts_email_norm"`, vì `LOWER(TRIM(' ALEX@example.test'))` bằng `alex@example.test` của mã 2. Lệnh thêm mã 5 và 6 thành công dù cả hai cùng thiếu email. Chỉ khi nghiệp vụ muốn tối đa một dòng thiếu email mới cần khai báo `NULLS NOT DISTINCT`.

Bài dùng dữ liệu tự chứa vì bảng `customers` của Chalkline Store đã có hai lớp bảo vệ này. Ràng buộc `uq_customers_email` giữ email duy nhất, còn CHECK `ck_customers_email` buộc `email = lower(btrim(email))`, nên mọi email lưu vào đã ở dạng chuẩn hóa. `TRIM(email)` và `btrim(email)` là cùng một phép bỏ khoảng trắng ở hai đầu.

## PARTITION BY và ORDER BY

### Xác định nhóm trùng, rồi mới chọn bản giữ lại

`PARTITION BY email` so khóa theo đúng giá trị đang lưu. Hai dòng Alex có cùng chuỗi `alex@example.test`, nên vào cùng một nhóm. Sắp giảm theo updated_at để bản mới hơn nhận số 1. Với Maya, chỉ có một dòng và nó nhận số 1 riêng. Nếu bỏ PARTITION BY, toàn bộ bảng là một nhóm và chỉ có một dòng rn = 1. Thứ tự khi đó là mã 2 (ngày 3) nhận 1, mã 3 (ngày 2) nhận 2, mã 1 (ngày 1) nhận 3. Điều kiện xóa rn > 1 sẽ chọn cả mã 1 lẫn Maya, mã 3. Hãy nhìn tập ranked có đủ ba dòng trước khi nghĩ đến `DELETE`.

Dữ liệu nhập tay hiếm khi gọn như vậy. Bốn hồ sơ dưới đây gồm hai email trống, một email có dấu cách ở đầu và chữ hoa, và một email đã viết thường. `TRIM` bỏ khoảng trắng ở hai đầu chuỗi, còn `LOWER` đổi về chữ thường. Hãy dự đoán số của từng dòng khi phân nhóm theo email thô (`raw_rn`) và theo `LOWER(TRIM(email))` (`norm_rn`). `ORDER BY contact_id` chỉ để số dễ đọc, vì ví dụ này chỉ xét cách chia nhóm.

```sql runnable
WITH contacts(contact_id, email) AS (
    VALUES (1, NULL::text),
           (2, NULL),
           (3, ' Alex@example.test'),
           (4, 'alex@example.test')
)
SELECT contact_id, email,
       ROW_NUMBER() OVER (
           PARTITION BY email ORDER BY contact_id
       ) AS raw_rn,
       ROW_NUMBER() OVER (
           PARTITION BY LOWER(TRIM(email)) ORDER BY contact_id
       ) AS norm_rn
FROM contacts
ORDER BY contact_id;
```

| contact_id | email | raw_rn | norm_rn |
| ---: | --- | ---: | ---: |
| 1 | NULL | 1 | 1 |
| 2 | NULL | 2 | 2 |
| 3 | ` Alex@example.test` | 1 | 1 |
| 4 | `alex@example.test` | 1 | 2 |

Theo `raw_rn`, mã 3 và mã 4 là hai chuỗi khác nhau, nên mỗi dòng mở một nhóm riêng và đều nhận 1. Điều kiện `rn > 1` bỏ sót bản trùng Alex. Theo `norm_rn`, cả hai cùng thành `alex@example.test`, nên mã 4 nhận 2. Cả hai cột còn cho thấy `PARTITION BY` gom mọi `NULL` vào **một** nhóm. Mã 2 nhận số 2 và thành ứng viên xóa, dù không có gì chứng minh mã 1 và mã 2 là cùng một người. Nhiều người có thể cùng thiếu email. Gom tất cả `NULL` rồi giữ một dòng có thể xóa những khách khác nhau. Hãy loại các dòng `email IS NULL` khỏi tập khử trùng theo email, hoặc xử lý chúng bằng một quy tắc nhận diện khác.

### Khi khóa sắp xếp có đồng hạng

Nếu hai bản Alex có cùng thời điểm, chọn contact_id làm khóa phá hòa để kết quả lặp lại ổn định. Giả sử mã 1 cũng cập nhật ngày 3 và ta chỉ viết `ORDER BY updated_at DESC`. Hai dòng Alex khi đó là các dòng đồng hạng (*peer*): chúng bằng nhau theo mọi khóa trong `ORDER BY` của `OVER`. PostgreSQL 16 đánh số các peer theo thứ tự xử lý, không theo một quy tắc xác định. `ROW_NUMBER` vẫn cho 1 và 2, nhưng dòng nhận số 1 có thể khác giữa các lần chạy, nên tập `rn > 1` lúc là mã 1, lúc là mã 2. Đổi sang `RANK()` cũng không giải quyết được.

```sql runnable
WITH contacts(contact_id, email, updated_at) AS (
    VALUES (1, 'alex@example.test', DATE '2026-01-03'),
           (2, 'alex@example.test', DATE '2026-01-03'),
           (3, 'maya@example.test', DATE '2026-01-02')
)
SELECT contact_id, email, updated_at,
       RANK() OVER (
           PARTITION BY email ORDER BY updated_at DESC
       ) AS rnk
FROM contacts
ORDER BY email, contact_id;
```

| contact_id | email | updated_at | rnk |
| ---: | --- | --- | ---: |
| 1 | alex@example.test | 2026-01-03 | 1 |
| 2 | alex@example.test | 2026-01-03 | 1 |
| 3 | maya@example.test | 2026-01-02 | 1 |

`RANK` cho mọi peer cùng hạng 1, nên điều kiện `rnk > 1` không chọn dòng nào và bản trùng Alex vẫn còn. Cách sửa là thêm một khóa duy nhất vào cuối `ORDER BY`, như `contact_id DESC` ở ví dụ đầu. Khi không còn hai dòng nào bằng nhau trên toàn bộ khóa sắp xếp, cùng dữ liệu luôn cho cùng tập `rn > 1`.

## Ghi nhớ

Khử trùng gồm nhận diện, lựa chọn, hợp nhất/tham chiếu và phòng ngừa. ROW_NUMBER giải quyết một phần lựa chọn có thứ tự; nó không quyết định hộ danh tính khách hàng.

## Đọc thêm

[PostgreSQL 16: Queries](https://www.postgresql.org/docs/16/queries.html)
