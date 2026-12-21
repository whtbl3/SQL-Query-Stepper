---
schema_version: 1
id: sql-advanced-update
title: "INSERT và UPDATE"
description: Dự đoán chính xác tập dòng bị sửa và kiểm tra giá trị sau cập nhật bằng
  RETURNING.
order: 2
estimated_minutes: 25
time_breakdown:
  reading: 17
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-08
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-create-table
- sql-basic-where
status: published
---

# INSERT và UPDATE

Kho muốn giảm giá sản phẩm 1 đi 10%. Bảng thử có giá 100 cho sản phẩm 1 và 50 cho sản phẩm 2. Hãy chỉ ra dòng nào sẽ được sửa trước khi tính giá mới. Hai quyết định đó nằm ở hai chỗ khác nhau trong cùng câu `UPDATE`.

## INSERT

### Nạp hai giá ban đầu trước khi sửa

Tạo bảng tạm rồi chỉ rõ hai cột cần nhập. Trong bộ giá trị `(1, 100)`, số 1 đi vào `product_id` và số 100 vào `price` theo đúng thứ tự danh sách cột. Chạy phần chuẩn bị một lần trong cùng phiên với câu UPDATE phía dưới.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0)
);
INSERT INTO demo_products (product_id, price)
VALUES (1, 100), (2, 50)
RETURNING product_id, price;
```

Câu INSERT trả `1 | 100.00` và `2 | 50.00`. Cột nào vắng trong danh sách cột sẽ nhận `DEFAULT` của nó, và nhận `NULL` nếu cột không có `DEFAULT`. Bảng này không đặt `DEFAULT` cho `price`, nên `INSERT INTO demo_products (product_id) VALUES (3)` đưa `NULL` vào `price` và bị `NOT NULL` từ chối.

Gửi lại một khóa đã có thì vi phạm khóa chính, và cả câu lệnh bị hủy chứ không chỉ dòng trùng. Với `INSERT INTO demo_products (product_id, price) VALUES (3, 30), (1, 100)`, dòng `(1, 100)` gây lỗi `duplicate key value violates unique constraint "demo_products_pkey"`. Dòng 3 hợp lệ nhưng cũng không được ghi, và bảng vẫn chỉ có hai dòng. Trong tình huống giảm giá, mã 1 đã tồn tại và cần giữ nguyên, nên bước tiếp theo dùng UPDATE để thay giá của dòng đó.

## SELECT

### Xem trước giá mới trước khi ghi

Trước khi ghi, tính thử giá mới bằng một câu chỉ đọc. Truy vấn dưới dựng lại hai dòng bằng `VALUES` rồi áp công thức giảm giá cho mã 1, nên không chạm vào bảng thử. Hãy dự đoán hai giá trị `new_price` trước khi chạy.

```sql runnable
WITH stock(product_id, price) AS (
    VALUES (1,100), 
           (2,50)
)
SELECT product_id, CASE WHEN product_id=1 THEN price*0.90 ELSE price END AS new_price FROM stock ORDER BY product_id;
```

| product_id | new_price |
| ---: | ---: |
| 1 | 90.00 |
| 2 | 50 |

Mã 1 ra 90.00 vì `100 * 0.90` mang hai chữ số lẻ của 0.90. Mã 2 không đi qua nhánh giảm giá nên giữ giá cũ 50. Công thức đã đúng. Bước còn lại là chọn đúng dòng trên bảng thử.

## UPDATE và RETURNING

### Giảm giá đúng một sản phẩm và đọc giá mới

Trên bảng thử, chạy `SELECT` với cùng điều kiện sẽ dùng cho `UPDATE`. Ta kỳ vọng thấy đúng mã 1 và giá 100. Sau khi ghi, dùng `RETURNING` để đối chiếu dòng vừa sửa với dự đoán.

```sql
SELECT * FROM demo_products WHERE product_id = 1;
UPDATE demo_products
SET price = price * 0.90
WHERE product_id = 1
RETURNING product_id, price;
```

`WHERE product_id = 1` tìm được đúng một dòng. Trên dòng đó, `SET` lấy giá hiện tại là 100 và nhân với 0,90, rồi `RETURNING` đưa giá 90,00 ra kết quả. Mọi biểu thức trong `SET` đều đọc giá trị của dòng trước khi cập nhật, kể cả khi lệnh gán nhiều cột. Còn `RETURNING` trả giá trị sau cập nhật và chỉ cho các dòng đã sửa. Dòng mã 2 không qua được điều kiện chọn nên giá 50,00 giữ nguyên và vắng trong `RETURNING`. Vì vậy số dòng trả về là tín hiệu tốt để kiểm tra phạm vi lệnh ghi.

![WHERE chọn sản phẩm 1. SET tính giá mới từ 100, và RETURNING chỉ trả dòng sản phẩm 1 vừa sửa.](/images/lessons/sql-advanced-08-update.svg)

Mũi tên chỉ theo dòng thỏa `WHERE product_id = 1`. Giá của dòng đó đi qua công thức trong `SET`.

Nếu thay mã 1 bằng một mã chưa có, chẳng hạn `WHERE product_id = 99`, lệnh vẫn chạy xong với kết quả `UPDATE 0`, `RETURNING` rỗng và không có exception. Có thể mã không tồn tại hoặc tiền đề trạng thái không còn đúng. Caller cần kiểm tra số dòng/RETURNING khi thành công nghiệp vụ đòi đúng một bản ghi được sửa.

Ngược lại, UPDATE không có WHERE tác động mọi dòng. Hãy thử xóa `WHERE` trên giấy và tính lại cho cả hai mã. Lúc đó giá của mã 2 cũng thành 45. Chênh lệch giữa 50 và 45 làm cho lỗi phạm vi dễ nhận ra hơn lời nhắc chung chung “hãy cẩn thận với `WHERE`”.

## Chạy hai lần không giống chạy một lần

Khi ứng dụng nhận lỗi mạng sau lúc gửi yêu cầu, có thể người gọi không biết giá 90 đã được lưu chưa. Nếu chạy lại đúng câu nhân 0,90, lần thứ hai dùng 90 làm đầu vào và tính 81, không phải vẫn 90. “Giảm theo giá hiện tại” khác “đặt giá bằng giá cơ sở nhân 0,9”. Chính sách phải được chọn từ yêu cầu nghiệp vụ, không từ cú pháp tiện nhất.

Nếu mục tiêu thật sự là đưa giá về 90, có hai cách viết để chạy lại an toàn. Bảng thử lúc này đã có giá 90 cho mã 1, đúng tình huống lần chạy đầu đã thành công. Cách thứ nhất gán một giá đích cố định.

```sql
UPDATE demo_products
SET price = 90
WHERE product_id = 1
RETURNING product_id, price;
```

Lệnh này trả `1 | 90.00` dù chạy một hay nhiều lần, vì giá mới không phụ thuộc giá cũ. Cách thứ hai giữ công thức nhưng chỉ ghi khi giá vẫn là giá lúc ứng dụng quyết định.

```sql
UPDATE demo_products
SET price = price * 0.90
WHERE product_id = 1 AND price = 100
RETURNING product_id, price;
```

Ở lần chạy đầu, khi giá còn 100, lệnh này trả `1 | 90.00`. Lần chạy lại ở đây gặp giá 90 nên kết quả là `UPDATE 0` và `RETURNING` rỗng. Số dòng 0 cho caller biết dòng đã đổi kể từ lúc ứng dụng quyết định giá, và giá 90 không bị giảm thêm.

Kết quả của công thức nhân còn đi qua bước làm tròn của kiểu cột. Với giá 45.55, `45.55 * 0.90` ra 40.9950, và cột `numeric(10, 2)` lưu thành 41.00.

## Thời điểm đọc và thời điểm ghi

Câu `SELECT` xem trước chỉ là ảnh tại lúc đọc. Giữa lúc đó và lúc `UPDATE` ghi, một phiên khác có thể sửa cùng dòng. PostgreSQL 16 mặc định dùng mức cô lập Read Committed. Ở mức này, nếu dòng cần sửa đang bị một phiên khác sửa mà chưa commit, `UPDATE` chờ phiên đó kết thúc. Khi phiên kia commit, `UPDATE` đánh giá lại `WHERE` trên phiên bản mới của dòng rồi mới quyết định có sửa hay không.

Theo dấu hai phiên trên bảng thử, bắt đầu với giá 100 cho mã 1.

| Bước | Phiên A | Phiên B | Giá mã 1 đã commit |
| ---: | --- | --- | ---: |
| 1 | `SELECT` thấy giá 100 | | 100 |
| 2 | | `BEGIN;` rồi `UPDATE … SET price = 95 WHERE product_id = 1;` | 100 |
| 3 | `UPDATE … SET price = price * 0.90 WHERE product_id = 1 AND price = 100` bắt đầu chờ | | 100 |
| 4 | | `COMMIT;` | 95 |
| 5 | Đánh giá lại `WHERE` trên giá 95: `price = 100` sai, kết quả `UPDATE 0` | | 95 |

Nếu phiên A chỉ viết `WHERE product_id = 1`, ở bước 5 điều kiện vẫn đúng và A tính trên giá mới: `95 * 0.90` ra 85.50. Phiên A khi đó giảm tiếp một mức giá nó chưa từng xem. Vì vậy điều kiện nghiệp vụ, như “giá vẫn là 100”, phải nằm ngay trong `WHERE` của lệnh ghi, không chỉ trong câu `SELECT` bạn vừa xem trên màn hình.

## Ghi nhớ

Tách câu hỏi “sửa dòng nào” khỏi “tính giá trị mới thế nào”, kiểm tra cả hai và xác định hành vi khi chạy lại hoặc khi không có dòng nào khớp.

- INSERT: giá trị đi vào cột theo thứ tự danh sách cột. Cột bị bỏ nhận `DEFAULT`, hoặc `NULL` nếu không có `DEFAULT`. Một dòng vi phạm khóa chính làm hủy cả câu lệnh.
- UPDATE: `WHERE` chọn dòng, `SET` tính trên giá trị cũ, `RETURNING` trả giá trị mới của các dòng đã sửa. Không dòng nào khớp thì `UPDATE 0`, không phải lỗi.
- Công thức dựa trên giá hiện tại không chạy lại an toàn. Dùng giá đích cố định, hoặc đặt giá cũ vào `WHERE` và kiểm tra số dòng.
- Ở Read Committed, `UPDATE` đánh giá lại `WHERE` sau khi phiên kia commit, nên điều kiện nghiệp vụ phải nằm trong `WHERE`.

## Đọc thêm

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
