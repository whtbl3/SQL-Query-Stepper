# ALTER TABLE, DROP TABLE an toàn

*4 phút đọc*

Bảng khuyến mãi mới chạy được một tuần thì yêu cầu thay đổi đã đến. Bộ phận marketing muốn biết mỗi chương trình áp dụng cho kênh nào: online, cửa hàng hay cả hai. Cột `phan_tram_giam` nên đổi tên thành `muc_giam` cho ngắn gọn. Một bảng tạm dùng để thử nghiệm cần được xóa đi. Và bảng gắn khuyến mãi cho sản phẩm, vốn được tạo vội từ một câu `SELECT`, đang thiếu cả khóa chính lẫn khóa ngoại.

Bạn có thể xóa bảng đi và tạo lại từ đầu, nhưng như thế sẽ mất toàn bộ dữ liệu. `ALTER TABLE` cho phép **sửa cấu trúc** của một bảng đang có dữ liệu. Còn `DROP TABLE` xóa hẳn một bảng, và vì không thể hoàn tác, nó cần được dùng một cách cẩn thận.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE khuyen_mai (
    ma_km           INTEGER PRIMARY KEY,
    ten_km          VARCHAR,
    ngay_bat_dau    DATE,
    ngay_ket_thuc   DATE,
    phan_tram_giam  DECIMAL(5, 2)
);

INSERT INTO khuyen_mai VALUES
    (1, 'Mừng năm mới', DATE '2026-01-01', DATE '2026-01-15', 10),
    (2, 'Xả hàng cuối mùa', DATE '2026-03-01', DATE '2026-03-31', 25);

CREATE TABLE gan_km AS
SELECT 1 AS ma_km, 6 AS product_id
UNION ALL SELECT 1, 7
UNION ALL SELECT 2, 1;
```

## Thêm cột

`ALTER TABLE … ADD COLUMN` thêm một cột mới vào cuối bảng. Những dòng đã có sẽ nhận giá trị `DEFAULT` của cột nếu bạn khai báo, hoặc `NULL` nếu không:

```sql
ALTER TABLE khuyen_mai ADD COLUMN kenh VARCHAR DEFAULT 'tất cả';
```

✓ Lệnh chạy thành công.

```sql
SELECT ma_km, ten_km, kenh FROM khuyen_mai ORDER BY ma_km;
```

**Kết quả:**

| ma_km | ten_km | kenh |
|---|---|---|
| 1 | Mừng năm mới | tất cả |
| 2 | Xả hàng cuối mùa | tất cả |

Hai chương trình đã có tự động nhận giá trị `'tất cả'`. Những chương trình thêm sau cũng nhận giá trị này, trừ khi bạn ghi rõ một kênh khác.

Còn nếu cột mới **bắt buộc** phải có giá trị, khai báo `NOT NULL` mà không có `DEFAULT`, thì sao?

```sql
ALTER TABLE khuyen_mai ADD COLUMN nguoi_phu_trach VARCHAR NOT NULL;
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: khuyen_mai.nguoi_phu_trach
```

Câu lệnh bị từ chối: hai dòng đã có sẽ nhận giá trị `NULL` cho cột mới, và điều đó vi phạm chính ràng buộc vừa khai báo. Muốn thêm một cột bắt buộc vào một bảng đã có dữ liệu, hãy cho nó một giá trị mặc định, hoặc thêm cột cho phép `NULL`, điền dữ liệu cho mọi dòng, rồi mới đặt `NOT NULL`.

## Đổi tên và xóa cột

```sql
ALTER TABLE khuyen_mai RENAME COLUMN phan_tram_giam TO muc_giam;
```

✓ Lệnh chạy thành công.

`RENAME COLUMN` chỉ đổi tên, dữ liệu trong cột giữ nguyên. Nhưng hãy nhớ: mọi câu lệnh, báo cáo hay ứng dụng đang dùng tên cũ `phan_tram_giam` sẽ **hỏng** ngay sau lệnh này. Đổi tên thì dễ; tìm và sửa mọi nơi đang dùng tên cũ mới là phần khó.

Xóa một cột cũng chỉ cần một dòng, và cột đó mất cùng toàn bộ dữ liệu của nó:

```sql
ALTER TABLE tên_bảng DROP COLUMN tên_cột;
```

```sql
DESCRIBE khuyen_mai;
```

**Kết quả:**

| column_name | column_type | null | key | default | extra |
|---|---|---|---|---|---|
| ma_km | INTEGER | NO | PRI | NULL | NULL |
| ten_km | VARCHAR | YES | NULL | NULL | NULL |
| ngay_bat_dau | DATE | YES | NULL | NULL | NULL |
| ngay_ket_thuc | DATE | YES | NULL | NULL | NULL |
| muc_giam | DECIMAL(5,2) | YES | NULL | NULL | NULL |
| kenh | VARCHAR | YES | NULL | 'tất cả' | NULL |

Bảng giờ có cột `muc_giam` thay cho `phan_tram_giam`, và có thêm cột `kenh` với giá trị mặc định `'tất cả'`.

## Thêm khóa chính và khóa ngoại cho bảng đã có

Bảng `gan_km` được tạo bằng `CREATE TABLE … AS SELECT`, nên không có ràng buộc nào, như bạn đã biết từ bài A02. Thêm khóa chính cho nó:

```sql
ALTER TABLE gan_km ADD PRIMARY KEY (ma_km, product_id);
```

✓ Lệnh chạy thành công.

Câu lệnh thành công vì dữ liệu hiện có không có cặp nào trùng. Nếu đã có sẵn hai dòng giống nhau, hệ thống sẽ từ chối, và bạn phải xử lý dữ liệu trùng trước, việc bạn sẽ học ở bài A19.

Còn khóa ngoại thì sao?

```sql
ALTER TABLE gan_km ADD FOREIGN KEY (ma_km) REFERENCES khuyen_mai (ma_km);
```

**Lỗi**

```text
Not implemented Error: No support for adding FOREIGN_KEY constraints with ALTER TABLE
```

Môi trường học không hỗ trợ thêm khóa ngoại bằng `ALTER TABLE`. Trên PostgreSQL, MySQL hay SQL Server, câu lệnh này chạy được bình thường. Ở đây, bạn cần làm theo cách vòng, gồm bốn bước: **đổi tên** bảng cũ, **tạo bảng mới** với đúng tên cũ và đầy đủ ràng buộc, **chép dữ liệu** sang, rồi **xóa bảng cũ**.

```sql
ALTER TABLE gan_km RENAME TO gan_km_cu;

CREATE TABLE gan_km (
    ma_km       INTEGER REFERENCES khuyen_mai (ma_km),
    product_id  INTEGER REFERENCES products (product_id),
    PRIMARY KEY (ma_km, product_id)
);

INSERT INTO gan_km
SELECT ma_km, product_id FROM gan_km_cu;

DROP TABLE gan_km_cu;
```

✓ Lệnh chạy thành công.

`INSERT INTO … SELECT` chép mọi dòng của bảng cũ sang bảng mới; bạn sẽ học kỹ câu lệnh này ở bài A07. Đổi tên bảng cũ **trước** giúp bảng mới mang đúng cái tên mà mọi câu lệnh khác đang dùng, nên không phải đổi tên một bảng đã có khóa ngoại. Một lợi ích phụ của cách làm này: nếu dữ liệu cũ có dòng nào vi phạm khóa ngoại, bước chép sẽ báo lỗi, và bạn phát hiện ra vấn đề trước khi xóa bảng cũ.

```sql
SELECT * FROM gan_km ORDER BY ma_km, product_id;
```

**Kết quả:**

| ma_km | product_id |
|---|---|
| 1 | 6 |
| 1 | 7 |
| 2 | 1 |

## Câu lệnh được xử lý như thế nào?

Hãy xem kỹ chuyện gì xảy ra với từng dòng khi bạn thêm một cột có giá trị mặc định:

```sql
ALTER TABLE khuyen_mai ADD COLUMN uu_tien INTEGER DEFAULT 0;
```

**Bước 1 – Kiểm tra cấu trúc.** Bảng chưa có cột nào tên `uu_tien`, và kiểu `INTEGER` hợp lệ.

**Bước 2 – Thêm cột vào cuối bảng.** Mọi dòng đang có nhận giá trị mặc định 0.

**Bước 3 – Ghi nhận giá trị mặc định cho tương lai.** Những dòng thêm sau, nếu không ghi rõ `uu_tien`, cũng nhận 0.

✓ Lệnh chạy thành công.

**Kết quả:**

| ma_km | ten_km | uu_tien |
|---|---|---|
| 1 | Mừng năm mới | 0 |
| 2 | Xả hàng cuối mùa | 0 |

## Xóa bảng an toàn

`DROP TABLE` xóa cả cấu trúc lẫn dữ liệu của một bảng, và **không có lệnh nào hoàn tác**. Vài thói quen giúp bạn tránh những sự cố khó cứu vãn:

**Sao lưu trước khi xóa.** Một câu `CREATE TABLE … AS SELECT` là đủ để giữ lại một bản sao dữ liệu:

```sql
CREATE TABLE khuyen_mai_sao_luu AS SELECT * FROM khuyen_mai;
```

**Kết quả:**

| Count |
|---|
| 2 |

**Xóa bảng con trước bảng cha.** Như bạn đã thấy ở bài A03, một bảng đang được khóa ngoại tham chiếu không thể bị xóa:

```sql
DROP TABLE khuyen_mai;
```

**Lỗi**

```text
Catalog Error: Could not drop the table because this table is main key table of the table "gan_km"
```

Trong môi trường học, chính việc **đổi tên** một bảng đang được tham chiếu cũng bị chặn, trong khi PostgreSQL cho phép và tự cập nhật các khóa ngoại. Muốn xóa `khuyen_mai`, bạn phải xóa `gan_km` trước.

**Dùng `IF EXISTS` trong các đoạn lệnh chạy lại nhiều lần.** `DROP TABLE IF EXISTS tên_bảng;` không báo lỗi nếu bảng không tồn tại. Nhưng chính vì không báo lỗi, nó cũng không cảnh báo bạn nếu gõ nhầm tên bảng.

```sql
DROP TABLE gan_km;
DROP TABLE khuyen_mai;
```

✓ Lệnh chạy thành công.

```sql
SELECT COUNT(*) AS so_dong_con_lai FROM khuyen_mai_sao_luu;
```

**Kết quả:**

| so_dong_con_lai |
|---|
| 2 |

Hai bảng đã được xóa theo đúng thứ tự, và nhờ bản sao lưu, hai chương trình khuyến mãi vẫn còn đó nếu cần khôi phục.

> **Lưu ý.** Trên một database đang phục vụ ứng dụng thật, việc thay đổi cấu trúc thường không được làm bằng tay. Người ta viết các thay đổi thành những đoạn lệnh có đánh số thứ tự (thường gọi là **migration**), kiểm tra trên một bản sao của database trước, rồi mới chạy trên database thật. Mỗi đoạn lệnh nên có cả phần "làm" lẫn phần "hoàn tác".

## Kết luận

`ALTER TABLE` và `DROP TABLE` thay đổi cấu trúc của database, nên cần được dùng có kế hoạch:

- `ADD COLUMN` thêm cột; dòng đã có nhận giá trị `DEFAULT`, hoặc `NULL` nếu không khai báo;
- thêm cột `NOT NULL` không có `DEFAULT` vào một bảng đã có dữ liệu sẽ bị từ chối;
- `RENAME COLUMN`, `DROP COLUMN` và `RENAME TO` đổi tên cột, xóa cột và đổi tên bảng; mọi câu lệnh đang dùng tên cũ sẽ hỏng;
- `ADD PRIMARY KEY` chạy được khi dữ liệu không trùng; trong môi trường học, muốn thêm khóa ngoại phải tạo lại bảng, chép dữ liệu, xóa bảng cũ và đổi tên;
- `DROP TABLE` không hoàn tác được: hãy sao lưu trước, xóa bảng con trước bảng cha, và cẩn thận với `IF EXISTS`.

## Quiz

### Câu 1

Bảng `khuyen_mai` có 2 dòng. Sau câu lệnh `ALTER TABLE khuyen_mai ADD COLUMN ghi_chu VARCHAR;`, cột `ghi_chu` của hai dòng đó có giá trị gì?

- A. Chuỗi rỗng `''`
- B. `NULL`
- C. `'ghi_chu'`
- D. Câu lệnh báo lỗi vì bảng đã có dữ liệu

**Đáp án: B.** Không có `DEFAULT`, những dòng đã có nhận `NULL` cho cột mới.

### Câu 2

Câu lệnh nào sẽ bị từ chối khi bảng `khuyen_mai` đã có dữ liệu?

- A. `ALTER TABLE khuyen_mai ADD COLUMN kenh VARCHAR DEFAULT 'online';`
- B. `ALTER TABLE khuyen_mai ADD COLUMN ma_nv INTEGER NOT NULL;`
- C. `ALTER TABLE khuyen_mai ADD COLUMN ghi_chu VARCHAR;`
- D. `ALTER TABLE khuyen_mai ADD COLUMN uu_tien INTEGER DEFAULT 0;`

**Đáp án: B.** Những dòng đã có sẽ nhận `NULL` cho cột mới, vi phạm `NOT NULL`.

### Câu 3

Sau khi chạy `ALTER TABLE products RENAME COLUMN price TO gia;`, điều gì xảy ra với câu lệnh `SELECT price FROM products;` đã được lưu trong một báo cáo?

- A. Vẫn chạy bình thường
- B. Báo lỗi, vì cột `price` không còn tồn tại
- C. Trả về toàn `NULL`
- D. Tự động được sửa thành `SELECT gia FROM products;`

**Đáp án: B.** Đổi tên cột làm hỏng mọi câu lệnh đang dùng tên cũ. Đó là lý do đổi tên cột cần được lên kế hoạch.

### Câu 4

Trong môi trường học, cách nào để thêm khóa ngoại cho một bảng đã có dữ liệu?

- A. `ALTER TABLE … ADD FOREIGN KEY …`
- B. Đổi tên bảng cũ, tạo bảng mới có khóa ngoại với tên cũ, chép dữ liệu sang bằng `INSERT … SELECT`, rồi xóa bảng cũ
- C. `ALTER TABLE … ADD PRIMARY KEY …`
- D. Không có cách nào

**Đáp án: B.** A chạy được trên PostgreSQL, MySQL hay SQL Server, nhưng chưa được hỗ trợ trong môi trường học.

### Câu 5

Bảng `orders` được bảng `order_items` tham chiếu bằng khóa ngoại. Thứ tự nào xóa được cả hai bảng?

- A. `DROP TABLE orders;` rồi `DROP TABLE order_items;`
- B. `DROP TABLE order_items;` rồi `DROP TABLE orders;`
- C. Thứ tự nào cũng được
- D. Không xóa được bảng có khóa ngoại

**Đáp án: B.** Bảng con phải bị xóa trước, để không còn tham chiếu nào tới bảng cha.

## Thực hành

### Bài 1. Bổ sung thông tin cho nhà cung cấp

Tạo một bản sao của bảng `suppliers` tên là `ncc` (chỉ cần dữ liệu, không cần ràng buộc). Sau đó: thêm cột `trang_thai` với giá trị mặc định `'đang hợp tác'`; đổi tên cột `contact_name` thành `nguoi_lien_he`; và thêm khóa chính trên `supplier_id`. Cuối cùng, xem lại `supplier_id`, `supplier_name`, `nguoi_lien_he` và `trang_thai` của mọi nhà cung cấp, sắp theo `supplier_id`.

Gợi ý: bốn câu lệnh, theo đúng thứ tự đề bài.

**Lời giải**

```sql
CREATE TABLE ncc AS SELECT * FROM suppliers;

ALTER TABLE ncc ADD COLUMN trang_thai VARCHAR DEFAULT 'đang hợp tác';

ALTER TABLE ncc RENAME COLUMN contact_name TO nguoi_lien_he;

ALTER TABLE ncc ADD PRIMARY KEY (supplier_id);
```

✓ Lệnh chạy thành công.

```sql
SELECT supplier_id, supplier_name, nguoi_lien_he, trang_thai
FROM ncc
ORDER BY supplier_id;
```

**Kết quả:**

| supplier_id | supplier_name | nguoi_lien_he | trang_thai |
|---|---|---|---|
| 1 | Công ty May Việt | Nguyễn Thị Hoa | đang hợp tác |
| 2 | Điện máy Sao Mai | Trần Văn Bình | đang hợp tác |
| 3 | Gia dụng An Phú | Lê Văn Cường | đang hợp tác |
| 4 | Phụ kiện Tân Tiến | Phạm Thị Dung | đang hợp tác |
| 5 | Thời trang Lụa Xanh | Hoàng Thị Yến | đang hợp tác |
| 6 | Linh kiện Bắc Hà | NULL | đang hợp tác |

Sáu nhà cung cấp, mỗi nhà cung cấp có trạng thái mặc định. Khóa chính thêm được vì `supplier_id` vốn đã duy nhất trong dữ liệu gốc. Làm thử trên một bản sao như thế này là cách an toàn để tập dượt mọi thay đổi cấu trúc trước khi đụng vào bảng thật.

### Bài 2. Thêm khóa ngoại cho bảng tạm

Bảng `ton_kho` dưới đây được tạo vội từ một câu `SELECT`, nên không có ràng buộc nào. Hãy biến nó thành một bảng, vẫn tên là `ton_kho`, có khóa chính trên `product_id` **và** khóa ngoại tham chiếu tới `products`, mà không mất dữ liệu.

```sql
CREATE TABLE ton_kho AS
SELECT product_id, stock AS so_luong_ton
FROM products
WHERE stock > 100;
```

**Kết quả:**

| Count |
|---|
| 5 |

Gợi ý: trong môi trường học, khóa ngoại không thêm được bằng `ALTER TABLE`; hãy làm theo bốn bước của bài: đổi tên, tạo mới, chép, xóa.

**Lời giải**

```sql
ALTER TABLE ton_kho RENAME TO ton_kho_cu;

CREATE TABLE ton_kho (
    product_id    INTEGER PRIMARY KEY REFERENCES products (product_id),
    so_luong_ton  INTEGER
);

INSERT INTO ton_kho
SELECT product_id, so_luong_ton FROM ton_kho_cu;

DROP TABLE ton_kho_cu;
```

✓ Lệnh chạy thành công.

```sql
SELECT * FROM ton_kho ORDER BY product_id;
```

**Kết quả:**

| product_id | so_luong_ton |
|---|---|
| 1 | 120 |
| 9 | 200 |
| 10 | 150 |
| 11 | 300 |
| 17 | 500 |

Năm sản phẩm có tồn kho trên 100 đã được chép sang bảng mới. Một cột có thể vừa là khóa chính vừa là khóa ngoại, như `product_id` ở đây: mỗi sản phẩm có tối đa một dòng tồn kho, và sản phẩm đó phải có thật. Thử thêm một dòng cho sản phẩm 99, bạn sẽ thấy khóa ngoại mới đã có hiệu lực.

### Bài 3. Dọn dẹp theo đúng thứ tự

Bảng `kho` dưới đây là bảng cha, còn `vi_tri_ke` tham chiếu tới nó. Hãy sao lưu dữ liệu của cả hai bảng, rồi xóa cả hai bảng gốc. Kiểm tra rằng hai bản sao lưu vẫn còn đủ dữ liệu.

```sql
CREATE TABLE kho (ma_kho INTEGER PRIMARY KEY, ten_kho VARCHAR);
CREATE TABLE vi_tri_ke (
    ma_ke   INTEGER PRIMARY KEY,
    ma_kho  INTEGER REFERENCES kho (ma_kho)
);
INSERT INTO kho VALUES (1, 'Kho Đà Nẵng');
INSERT INTO vi_tri_ke VALUES (101, 1), (102, 1);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Gợi ý: bảng nào phải xóa trước?

**Lời giải**

```sql
CREATE TABLE kho_sao_luu AS SELECT * FROM kho;
CREATE TABLE vi_tri_ke_sao_luu AS SELECT * FROM vi_tri_ke;

DROP TABLE vi_tri_ke;
DROP TABLE kho;
```

✓ Lệnh chạy thành công.

```sql
SELECT (SELECT COUNT(*) FROM kho_sao_luu) AS so_kho,
       (SELECT COUNT(*) FROM vi_tri_ke_sao_luu) AS so_ke;
```

**Kết quả:**

| so_kho | so_ke |
|---|---|
| 1 | 2 |

Một kho và hai kệ đã được sao lưu trước khi xóa. Nếu xóa `kho` trước, câu lệnh sẽ bị chặn vì `vi_tri_ke` còn tham chiếu tới nó. Để ý rằng hai bản sao lưu không có khóa chính hay khóa ngoại: nếu cần khôi phục, bạn sẽ phải tạo lại các bảng với đầy đủ ràng buộc, rồi chép dữ liệu từ bản sao lưu về.
