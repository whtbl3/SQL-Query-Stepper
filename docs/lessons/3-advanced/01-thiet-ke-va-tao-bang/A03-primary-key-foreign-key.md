# PRIMARY KEY, FOREIGN KEY và quan hệ

*4 phút đọc*

Bảng `khuyen_mai` ở bài trước có một lỗ hổng lớn: không gì ngăn hai chương trình khuyến mãi có cùng mã. Một nhân viên nhập chương trình mới với mã 1, quên rằng mã 1 đã được dùng, và từ đó mọi báo cáo theo mã khuyến mãi đều cộng lẫn hai chương trình. Tệ hơn, khi gắn khuyến mãi cho sản phẩm, không gì ngăn bạn gắn cho sản phẩm số 99, một sản phẩm không hề tồn tại.

Kiểu dữ liệu chặn được giá trị sai **kiểu**, nhưng không chặn được giá trị sai **nghĩa**. Để database tự bảo vệ những quy tắc như "mã không được trùng" hay "sản phẩm phải có thật", bạn cần **ràng buộc** (constraint). Bài này giới thiệu hai ràng buộc quan trọng nhất, những ràng buộc tạo nên chính các "quan hệ" trong một database quan hệ: khóa chính và khóa ngoại.

## PRIMARY KEY: mỗi dòng một danh tính

**Khóa chính** (primary key) là cột, hoặc nhóm cột, xác định **duy nhất** mỗi dòng của bảng. Khai báo `PRIMARY KEY` bảo đảm hai điều: giá trị khóa không bao giờ trùng nhau, và không bao giờ là `NULL`.

```sql
CREATE TABLE khuyen_mai (
    ma_km           INTEGER PRIMARY KEY,
    ten_km          VARCHAR,
    ngay_bat_dau    DATE,
    ngay_ket_thuc   DATE,
    phan_tram_giam  DECIMAL(5, 2)
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO khuyen_mai VALUES
    (1, 'Mừng năm mới', DATE '2026-01-01', DATE '2026-01-15', 10),
    (2, 'Xả hàng cuối mùa', DATE '2026-03-01', DATE '2026-03-31', 25);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Giờ thử thêm một chương trình trùng mã:

```sql
INSERT INTO khuyen_mai VALUES (1, 'Trùng mã', DATE '2026-04-01', DATE '2026-04-05', 5);
```

**Lỗi**

```text
Constraint Error: Duplicate key "ma_km: 1" violates primary key constraint.
```

Hay một chương trình không có mã:

```sql
INSERT INTO khuyen_mai VALUES (NULL, 'Không có mã', DATE '2026-04-01', DATE '2026-04-05', 5);
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: khuyen_mai.ma_km
```

Cả hai đều bị từ chối. Quy tắc "mỗi chương trình một mã riêng" giờ được database tự kiểm tra, ở mọi lần thêm dữ liệu, bất kể ai nhập và nhập từ đâu.

## Khóa chính gồm nhiều cột

Một chương trình khuyến mãi áp dụng cho nhiều sản phẩm, và một sản phẩm có thể nằm trong nhiều chương trình: đây là quan hệ nhiều–nhiều, nên cần một bảng ở giữa, như bạn đã thấy ở bài A01. Mỗi dòng của bảng đó là một cặp (chương trình, sản phẩm), và chính **cặp** đó phải là duy nhất. Khi khóa chính gồm nhiều cột, bạn khai báo nó ở cuối, như một dòng riêng:

```sql
PRIMARY KEY (ma_km, product_id)
```

Mỗi cột riêng lẻ vẫn có thể lặp lại: chương trình 1 có thể có nhiều sản phẩm, sản phẩm 6 có thể nằm trong nhiều chương trình. Chỉ có **cùng một cặp** là không được xuất hiện hai lần. Bảng `order_items` của cửa hàng cũng dùng đúng kiểu khóa này, với cặp (`order_id`, `product_id`).

## FOREIGN KEY: tham chiếu phải có thật

**Khóa ngoại** (foreign key) là cột mà giá trị của nó phải **tồn tại** ở khóa chính của một bảng khác. Bảng chứa khóa ngoại gọi là bảng **con**; bảng được tham chiếu gọi là bảng **cha**. Bạn khai báo khóa ngoại bằng `REFERENCES bảng_cha (cột)`:

```sql
CREATE TABLE khuyen_mai_san_pham (
    ma_km       INTEGER REFERENCES khuyen_mai (ma_km),
    product_id  INTEGER REFERENCES products (product_id),
    PRIMARY KEY (ma_km, product_id)
);
```

✓ Lệnh chạy thành công.

Bảng này có hai khóa ngoại: `ma_km` tham chiếu tới `khuyen_mai`, còn `product_id` tham chiếu tới bảng `products` có sẵn của cửa hàng. Thêm hai điện thoại vào chương trình năm mới:

```sql
INSERT INTO khuyen_mai_san_pham VALUES (1, 6), (1, 7);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Giờ thử gắn khuyến mãi cho một sản phẩm không tồn tại:

```sql
INSERT INTO khuyen_mai_san_pham VALUES (1, 99);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "product_id: 99" does not exist in the referenced table
```

Hay gắn sản phẩm vào một chương trình không tồn tại:

```sql
INSERT INTO khuyen_mai_san_pham VALUES (9, 6);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "ma_km: 9" does not exist in the referenced table
```

Cả hai đều bị chặn. Nhờ khóa ngoại, mỗi dòng của `khuyen_mai_san_pham` chắc chắn trỏ tới một chương trình và một sản phẩm có thật, nên mọi phép `JOIN` theo các cột này đều tìm được dòng tương ứng. Tính chất "mọi tham chiếu đều có thật" được gọi là **toàn vẹn tham chiếu**.

Với dữ liệu đã được bảo vệ như vậy, bạn có thể tính giá sau khuyến mãi một cách an toàn:

```sql
SELECT km.ten_km, p.product_name, p.price,
       ROUND(p.price * (1 - km.phan_tram_giam / 100), 0) AS gia_sau_giam
FROM khuyen_mai_san_pham kmsp
JOIN khuyen_mai km ON km.ma_km = kmsp.ma_km
JOIN products p    ON p.product_id = kmsp.product_id
ORDER BY p.product_id;
```

**Kết quả:**

| ten_km | product_name | price | gia_sau_giam |
|---|---|---|---|
| Mừng năm mới | Điện thoại Nova 5 | 5990 | 5391.0 |
| Mừng năm mới | Điện thoại Nova 5 Pro | 8990 | 8091.0 |

## Câu lệnh được xử lý như thế nào?

Hãy xem hệ thống làm gì khi bạn thêm một dòng vào bảng có cả khóa chính lẫn khóa ngoại:

```sql
INSERT INTO khuyen_mai_san_pham VALUES (2, 1);
```

**Bước 1 – Kiểm tra kiểu.** `2` và `1` đều hợp lệ với `INTEGER`.

**Bước 2 – Kiểm tra khóa chính.** Cặp (2, 1) chưa có trong bảng, nên không vi phạm.

**Bước 3 – Kiểm tra khóa ngoại.** Chương trình 2 có trong `khuyen_mai`; sản phẩm 1 có trong `products`.

**Bước 4 – Ghi dòng mới.** Mọi kiểm tra đều qua, dòng được thêm vào.

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Nếu bất kỳ bước nào thất bại, câu lệnh dừng lại và báo lỗi, và không có gì được ghi.

## Thứ tự tạo bảng và thứ tự xóa

Khóa ngoại tạo ra một thứ tự bắt buộc giữa các bảng. Khi **tạo**, bảng cha phải có trước: bạn không thể tham chiếu tới một bảng chưa tồn tại. Khi **xóa**, thứ tự ngược lại: bảng con phải bị xóa trước. Thử xóa bảng `khuyen_mai` khi bảng con vẫn còn:

```sql
DROP TABLE khuyen_mai;
```

**Lỗi**

```text
Catalog Error: Could not drop the table because this table is main key table of the table "khuyen_mai_san_pham"
```

Hệ thống từ chối, vì nếu bảng cha biến mất, mọi tham chiếu của bảng con sẽ trỏ vào hư không. Bạn sẽ học thêm về việc xóa bảng an toàn ở bài A04, và về việc xóa những **dòng** đang được tham chiếu ở bài A18.

> **Trên các hệ khác.** Khóa chính và khóa ngoại là chuẩn SQL và có ở mọi hệ quản trị, nhưng có vài điểm cần biết. Trên SQLite, khóa ngoại **mặc định không được kiểm tra** cho tới khi bật bằng lệnh `PRAGMA foreign_keys = ON`. Trên MySQL, khóa ngoại chỉ có hiệu lực với kiểu lưu trữ InnoDB, vốn là mặc định ở các phiên bản hiện nay. Ngoài ra, mỗi hệ có một cách riêng để tạo **khóa tự tăng**, tức mã tự động tăng dần mỗi khi thêm dòng: `SERIAL` hoặc `GENERATED … AS IDENTITY` trên PostgreSQL, `AUTO_INCREMENT` trên MySQL, `IDENTITY` trên SQL Server.

## Kết luận

Khóa chính và khóa ngoại biến những quy tắc của doanh nghiệp thành những quy tắc mà database tự kiểm tra:

- `PRIMARY KEY` bảo đảm mỗi dòng có một giá trị khóa duy nhất và không `NULL`;
- khóa chính có thể gồm nhiều cột, khai báo bằng `PRIMARY KEY (cột_1, cột_2)`; khi đó, chính **cặp** giá trị phải duy nhất;
- `REFERENCES bảng (cột)` khai báo khóa ngoại: giá trị phải tồn tại ở bảng cha;
- khóa ngoại bảo đảm toàn vẹn tham chiếu, nên `JOIN` theo khóa luôn tìm được dòng tương ứng;
- tạo bảng cha trước, xóa bảng con trước;
- vi phạm bất kỳ ràng buộc nào, cả câu lệnh bị từ chối.

## Quiz

### Câu 1

Khai báo `PRIMARY KEY` cho một cột bảo đảm điều gì?

- A. Giá trị của cột luôn tăng dần
- B. Giá trị của cột không trùng nhau và không `NULL`
- C. Cột phải là số nguyên
- D. Cột được tự động điền giá trị

**Đáp án: B.** Khóa chính không quy định kiểu dữ liệu hay cách sinh giá trị; nó chỉ bảo đảm mỗi dòng có một giá trị khóa duy nhất, khác `NULL`.

### Câu 2

Bảng `khuyen_mai_san_pham` có khóa chính `(ma_km, product_id)` và đang có các dòng (1, 6) và (1, 7). Câu lệnh nào bị từ chối?

- A. `INSERT INTO khuyen_mai_san_pham VALUES (2, 6);`
- B. `INSERT INTO khuyen_mai_san_pham VALUES (1, 6);`
- C. `INSERT INTO khuyen_mai_san_pham VALUES (2, 7);`
- D. Không câu nào bị từ chối

**Đáp án: B.** Cặp (1, 6) đã tồn tại. A và C dùng lại từng giá trị riêng lẻ, nhưng là những cặp mới.

### Câu 3

Bảng `order_items` có khóa ngoại `product_id` tham chiếu tới `products`. Câu lệnh thêm một dòng hàng với `product_id = 99`, trong khi không có sản phẩm nào mã 99, sẽ thế nào?

- A. Được thêm, với tên sản phẩm là `NULL`
- B. Bị từ chối vì vi phạm khóa ngoại
- C. Được thêm, và sản phẩm 99 được tự động tạo ra
- D. Được thêm, nhưng không hiện khi `JOIN`

**Đáp án: B.** Khóa ngoại yêu cầu giá trị phải tồn tại ở bảng cha.

### Câu 4

Bạn cần tạo hai bảng: `khach_hang` và `don_hang`, trong đó `don_hang` có khóa ngoại tham chiếu tới `khach_hang`. Thứ tự nào đúng?

- A. Tạo `don_hang` trước, rồi `khach_hang`
- B. Tạo `khach_hang` trước, rồi `don_hang`
- C. Thứ tự nào cũng được
- D. Phải tạo cả hai trong cùng một câu lệnh

**Đáp án: B.** Bảng cha phải tồn tại trước khi bảng con tham chiếu tới nó. Khi xóa thì làm theo thứ tự ngược lại.

### Câu 5

Vì sao `DROP TABLE khuyen_mai;` bị từ chối trong bài?

- A. Vì bảng còn dữ liệu
- B. Vì bảng `khuyen_mai_san_pham` có khóa ngoại tham chiếu tới nó
- C. Vì không được xóa bảng có khóa chính
- D. Vì thiếu từ khóa `CASCADE`

**Đáp án: B.** Xóa bảng cha sẽ để lại những tham chiếu trỏ vào hư không, nên hệ thống chặn lại.

## Thực hành

### Bài 1. Đánh giá nhà cung cấp

Bộ phận mua hàng muốn chấm điểm nhà cung cấp sau mỗi lần nhận hàng. Tạo bảng `danh_gia_ncc` với các cột: mã đánh giá (`ma_dg`, khóa chính), mã nhà cung cấp (`supplier_id`, tham chiếu tới bảng `suppliers`), ngày đánh giá (`ngay_dg`) và điểm (`diem`, số nguyên). Thêm hai đánh giá cho nhà cung cấp 2 và 3, rồi thử thêm một đánh giá cho nhà cung cấp 10.

Gợi ý: khóa ngoại khai báo bằng `REFERENCES suppliers (supplier_id)`.

**Lời giải**

```sql
CREATE TABLE danh_gia_ncc (
    ma_dg        INTEGER PRIMARY KEY,
    supplier_id  INTEGER REFERENCES suppliers (supplier_id),
    ngay_dg      DATE,
    diem         INTEGER
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO danh_gia_ncc VALUES
    (1, 2, DATE '2026-01-10', 4),
    (2, 3, DATE '2026-01-12', 5);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
INSERT INTO danh_gia_ncc VALUES (3, 10, DATE '2026-01-15', 3);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "supplier_id: 10" does not exist in the referenced table
```

Hai đánh giá đầu được thêm vào, còn đánh giá cho nhà cung cấp 10 bị từ chối, vì không có nhà cung cấp nào mang mã đó. Bảng mới được nối vào bảng `suppliers` có sẵn, nên mọi báo cáo về điểm nhà cung cấp đều có thể lấy tên nhà cung cấp một cách an toàn.

### Bài 2. Đơn hàng được áp dụng khuyến mãi

Mỗi đơn hàng có thể được áp dụng nhiều chương trình khuyến mãi, và một chương trình được áp dụng cho nhiều đơn. Tạo bảng `don_hang_khuyen_mai` ghi lại điều đó, với khóa chính và các khóa ngoại phù hợp. Áp dụng chương trình 1 cho đơn 35, rồi thử áp dụng lại lần nữa.

Gợi ý: đây là quan hệ nhiều–nhiều giữa `orders` và `khuyen_mai`. Cặp nào phải là duy nhất?

**Lời giải**

```sql
CREATE TABLE don_hang_khuyen_mai (
    order_id  INTEGER REFERENCES orders (order_id),
    ma_km     INTEGER REFERENCES khuyen_mai (ma_km),
    PRIMARY KEY (order_id, ma_km)
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO don_hang_khuyen_mai VALUES (35, 1);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO don_hang_khuyen_mai VALUES (35, 1);
```

**Lỗi**

```text
Constraint Error: Duplicate key "order_id: 35, ma_km: 1" violates primary key constraint.
```

Lần áp dụng thứ hai bị chặn bởi khóa chính, vì cặp (35, 1) đã tồn tại: một chương trình không thể được áp dụng hai lần cho cùng một đơn. Nếu không có khóa chính này, một lỗi nhập liệu nhỏ có thể khiến đơn hàng được giảm giá hai lần.

### Bài 3. Bảng khuyến mãi nào đang tham chiếu tới đâu?

Liệt kê mọi dòng của `khuyen_mai_san_pham`, kèm tên chương trình, tên sản phẩm và tên nhà cung cấp của sản phẩm: `ten_km`, `product_name`, `supplier_name`. Sắp theo `ten_km`, rồi `product_name`.

Gợi ý: nhờ khóa ngoại, mỗi dòng chắc chắn khớp với một chương trình và một sản phẩm; còn nhà cung cấp của sản phẩm thì sao?

**Lời giải**

```sql
SELECT km.ten_km, p.product_name, s.supplier_name
FROM khuyen_mai_san_pham kmsp
JOIN khuyen_mai km     ON km.ma_km = kmsp.ma_km
JOIN products p        ON p.product_id = kmsp.product_id
LEFT JOIN suppliers s  ON s.supplier_id = p.supplier_id
ORDER BY km.ten_km, p.product_name;
```

**Kết quả:**

| ten_km | product_name | supplier_name |
|---|---|---|
| Mừng năm mới | Điện thoại Nova 5 | Điện máy Sao Mai |
| Mừng năm mới | Điện thoại Nova 5 Pro | Điện máy Sao Mai |
| Xả hàng cuối mùa | Áo thun nam basic | Công ty May Việt |

Ba dòng, gồm cả dòng (2, 1) được thêm ở phần "Câu lệnh được xử lý như thế nào?". Hai phép `JOIN` đầu không thể làm mất dòng nào, vì khóa ngoại bảo đảm mọi tham chiếu đều có thật. Nhưng cột `supplier_id` của `products` được phép `NULL` (nhớ "Bình giữ nhiệt 500ml"), nên phép nối cuối dùng `LEFT JOIN` cho an toàn. Khóa ngoại cho bạn biết khi nào có thể yên tâm dùng `JOIN`, và khi nào nên cẩn thận.
