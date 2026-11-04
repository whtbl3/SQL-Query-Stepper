# NOT NULL, UNIQUE, DEFAULT, CHECK

*5 phút đọc*

Suốt hai khóa học, bạn đã phải "sống chung" với dữ liệu bẩn: tên khách viết hoa viết thường lẫn lộn, có khoảng trắng thừa ở đầu, ở cuối; số điện thoại để trống; một sản phẩm chưa có giá. Mỗi lần làm báo cáo, bạn lại phải nhớ `TRIM`, `LOWER`, `COALESCE`, `IS NOT NULL`. Dữ liệu bẩn không tự sinh ra: nó lọt vào từ lúc **nhập**, vì không có gì ngăn nó lại.

Khóa chính và khóa ngoại đã chặn được hai loại lỗi: trùng mã và tham chiếu không có thật. Bài này giới thiệu bốn ràng buộc còn lại, để database tự từ chối dữ liệu sai **ngay từ cửa**: `NOT NULL` cho thông tin bắt buộc, `UNIQUE` cho thông tin không được trùng, `DEFAULT` cho giá trị mặc định, và `CHECK` cho mọi quy tắc còn lại.

## Một bảng có đủ ràng buộc

Cửa hàng chuẩn bị cho khách tạo tài khoản trên website. Đây là bảng tài khoản, với các quy tắc: mỗi tài khoản phải có họ tên không rỗng; email và số điện thoại, nếu có, không được trùng với tài khoản khác; ngày tạo mặc định là hôm nay; trạng thái mặc định là "hoạt động"; điểm thưởng mặc định là 0 và không bao giờ âm.

```sql
CREATE TABLE tai_khoan (
    ma_tk          INTEGER PRIMARY KEY,
    ho_ten         VARCHAR NOT NULL CHECK (LENGTH(TRIM(ho_ten)) > 0),
    email          VARCHAR UNIQUE,
    so_dien_thoai  VARCHAR UNIQUE,
    ngay_tao       DATE DEFAULT CURRENT_DATE,
    trang_thai     VARCHAR NOT NULL DEFAULT 'hoạt động',
    diem           INTEGER DEFAULT 0 CHECK (diem >= 0)
);
```

✓ Lệnh chạy thành công.

Ràng buộc của mỗi cột được viết ngay sau kiểu dữ liệu, và một cột có thể có nhiều ràng buộc cùng lúc. Hãy xem từng loại hoạt động thế nào.

## DEFAULT: giá trị khi không ai nói gì

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten, email)
VALUES (1, 'Nguyễn Văn An', 'an.nguyen@mail.vn');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tk, ho_ten, ngay_tao IS NOT NULL AS co_ngay_tao, trang_thai, diem
FROM tai_khoan;
```

**Kết quả:**

| ma_tk | ho_ten | co_ngay_tao | trang_thai | diem |
|---|---|---|---|---|
| 1 | Nguyễn Văn An | true | hoạt động | 0 |

Câu lệnh chỉ cung cấp ba cột, nhưng tài khoản có đủ ngày tạo, trạng thái và điểm, nhờ `DEFAULT`. `CURRENT_DATE` là ngày hiện tại lúc dòng được thêm vào. Giá trị mặc định chỉ được dùng khi cột **không có mặt** trong câu `INSERT`; nếu bạn ghi rõ `NULL`, cột nhận `NULL`, không nhận giá trị mặc định. Muốn chủ động dùng giá trị mặc định cho một cột có mặt trong danh sách, hãy viết từ khóa `DEFAULT` ở vị trí của giá trị.

## NOT NULL: thông tin bắt buộc

Bạn đã gặp `NOT NULL` từ chương trước. Kết hợp với `DEFAULT`, nó tạo ra một cột "luôn có giá trị": không ai được để trống trạng thái, nhưng cũng không ai phải nhớ ghi nó, vì đã có giá trị mặc định.

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten, trang_thai)
VALUES (2, 'Trần Thị Bình', NULL);
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: tai_khoan.trang_thai
```

Ghi rõ `NULL` vào một cột `NOT NULL` vẫn bị từ chối, dù cột có giá trị mặc định.

## UNIQUE: không được trùng

`UNIQUE` bảo đảm không có hai dòng cùng một giá trị trong cột. Khác với khóa chính, một bảng có thể có nhiều cột `UNIQUE`, và cột `UNIQUE` **được phép** `NULL`.

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten, email)
VALUES (2, 'Trần Thị Bình', 'an.nguyen@mail.vn');
```

**Lỗi**

```text
Constraint Error: Duplicate key "email: an.nguyen@mail.vn" violates unique constraint.
```

Email đã được tài khoản 1 dùng, nên bị từ chối. Còn hai tài khoản đều chưa có email thì sao?

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten)
VALUES (2, 'Trần Thị Bình'),
       (3, 'Lê Văn Cường');
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Cả hai được thêm vào. Theo chuẩn SQL, `NULL` nghĩa là "chưa biết", và hai giá trị "chưa biết" không được coi là trùng nhau, nên `UNIQUE` cho phép nhiều dòng cùng là `NULL`. Nếu email là bắt buộc **và** không được trùng, hãy dùng cả hai: `email VARCHAR NOT NULL UNIQUE`.

`UNIQUE` cũng có thể áp dụng cho một **nhóm** cột, viết ở cuối bảng như khóa chính nhiều cột: `UNIQUE (customer_id, product_id)` cho phép một khách đánh giá nhiều sản phẩm, nhưng mỗi sản phẩm chỉ một lần.

## CHECK: mọi quy tắc còn lại

`CHECK (điều_kiện)` từ chối mọi dòng làm cho điều kiện **sai**. Họ tên chỉ toàn khoảng trắng:

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten) VALUES (4, '   ');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "tai_khoan" with expression CHECK((length("trim"(ho_ten)) > 0))
```

Điểm thưởng bị trừ thành âm:

```sql
UPDATE tai_khoan SET diem = -5 WHERE ma_tk = 1;
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "tai_khoan" with expression CHECK((diem >= 0))
```

`CHECK` được kiểm tra cả khi thêm lẫn khi sửa. Thông báo lỗi in ra nguyên văn biểu thức bị vi phạm, như bạn đã thấy ở bài A13.

Một điều kiện `CHECK` có thể liên quan đến **nhiều cột** của cùng một dòng. Khi đó, hãy viết nó ở cuối bảng như một dòng riêng, và đặt cho nó một cái tên bằng `CONSTRAINT tên`, để dễ nhận ra khi đọc lỗi:

```sql
CREATE TABLE khuyen_mai (
    ma_km           INTEGER PRIMARY KEY,
    ngay_bat_dau    DATE NOT NULL,
    ngay_ket_thuc   DATE NOT NULL,
    phan_tram_giam  DECIMAL(5, 2) NOT NULL,
    CONSTRAINT ck_thoi_gian CHECK (ngay_ket_thuc >= ngay_bat_dau),
    CONSTRAINT ck_muc_giam  CHECK (phan_tram_giam > 0 AND phan_tram_giam <= 50)
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO khuyen_mai VALUES (1, DATE '2026-01-10', DATE '2026-01-05', 10);
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "khuyen_mai" with expression CHECK((ngay_ket_thuc >= ngay_bat_dau))
```

Một chương trình kết thúc trước khi bắt đầu bị từ chối, đúng như mong muốn.

## CHECK và NULL

Có một chi tiết quan trọng: `CHECK` chỉ từ chối khi điều kiện **sai**, còn khi điều kiện là "không biết", dòng vẫn được chấp nhận.

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten, diem) VALUES (4, 'Phạm Thị Dung', NULL);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Với `diem` là `NULL`, `NULL >= 0` là "không biết", nên `CHECK` không chặn. Đây là điểm ngược với `WHERE`: `WHERE` chỉ **giữ** dòng khi điều kiện đúng, còn `CHECK` chỉ **chặn** dòng khi điều kiện sai. Nếu một cột không được phép `NULL`, `CHECK` không thay được `NOT NULL`; hãy dùng cả hai.

## Câu lệnh được xử lý như thế nào?

Hãy xem hệ thống làm gì với câu lệnh sau:

```sql
INSERT INTO tai_khoan (ma_tk, ho_ten, so_dien_thoai)
VALUES (5, 'Hoàng Minh Đức', '0978123456');
```

**Bước 1 – Điền giá trị mặc định.** `email` không có mặt và không có `DEFAULT`, nên là `NULL`; `ngay_tao` nhận ngày hiện tại; `trang_thai` nhận `'hoạt động'`; `diem` nhận 0.

**Bước 2 – Kiểm tra NOT NULL.** `ma_tk`, `ho_ten` và `trang_thai` đều có giá trị.

**Bước 3 – Kiểm tra CHECK.** Họ tên sau khi bỏ khoảng trắng vẫn dài hơn 0; điểm 0 không âm.

**Bước 4 – Kiểm tra PRIMARY KEY và UNIQUE.** Mã 5 chưa có; số điện thoại chưa có ai dùng; email là `NULL` nên không xung đột.

**Bước 5 – Ghi dòng mới.**

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

**Kết quả:**

| ma_tk | ho_ten | email | so_dien_thoai | trang_thai | diem |
|---|---|---|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn | NULL | hoạt động | 0 |
| 2 | Trần Thị Bình | NULL | NULL | hoạt động | 0 |
| 3 | Lê Văn Cường | NULL | NULL | hoạt động | 0 |
| 4 | Phạm Thị Dung | NULL | NULL | hoạt động | NULL |
| 5 | Hoàng Minh Đức | NULL | 0978123456 | hoạt động | 0 |

## Thêm ràng buộc cho bảng đã có dữ liệu

Thêm ràng buộc vào một bảng đang có dữ liệu chỉ thành công khi **mọi dòng hiện có** đều thỏa ràng buộc. Chẳng hạn, đặt `NOT NULL` cho cột `email` sẽ thất bại, vì tài khoản 2 và 3 chưa có email:

```sql
ALTER TABLE tai_khoan ALTER COLUMN email SET NOT NULL;
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: tai_khoan.email
```

Quy trình đúng luôn là: tìm những dòng vi phạm bằng `SELECT`, xử lý chúng, rồi mới thêm ràng buộc. Với `CHECK`, môi trường học chưa hỗ trợ thêm bằng `ALTER TABLE`, trong khi PostgreSQL cho phép `ALTER TABLE … ADD CONSTRAINT tên CHECK (…)`; ở đây, bạn cần tạo lại bảng theo bốn bước của bài A04.

> **Trên các hệ khác.** MySQL **bỏ qua** `CHECK` ở các phiên bản trước 8.0.16: câu lệnh tạo bảng vẫn chạy, nhưng ràng buộc không hề được kiểm tra. SQL Server chỉ cho phép **một** dòng `NULL` trong một cột `UNIQUE`, khác với chuẩn SQL và các hệ còn lại. Và nhắc lại từ bài A02: nếu cần giới hạn độ dài chuỗi mà hệ không tự kiểm tra `VARCHAR(n)`, một `CHECK (LENGTH(cột) <= n)` sẽ làm việc đó ở mọi nơi.

## Kết luận

Bốn ràng buộc giúp database tự từ chối dữ liệu sai ngay lúc nhập:

- `NOT NULL` bắt buộc cột phải có giá trị;
- `DEFAULT` cho giá trị khi cột không có mặt trong câu `INSERT`; ghi rõ `NULL` thì không dùng giá trị mặc định;
- `UNIQUE` cấm hai dòng cùng giá trị, nhưng cho phép nhiều `NULL`; dùng cùng `NOT NULL` nếu cột là bắt buộc;
- `CHECK (điều_kiện)` chặn dòng khi điều kiện sai, cả khi thêm lẫn khi sửa; điều kiện có thể dùng nhiều cột của cùng dòng;
- `CHECK` không chặn khi điều kiện là "không biết", nên không thay được `NOT NULL`;
- chỉ thêm được ràng buộc vào bảng đã có dữ liệu khi mọi dòng hiện có đều thỏa ràng buộc.

## Quiz

### Câu 1

Cột `trang_thai VARCHAR NOT NULL DEFAULT 'hoạt động'`. Câu lệnh `INSERT INTO tai_khoan (ma_tk, ho_ten) VALUES (9, 'Ngô Quốc Khánh');` cho `trang_thai` giá trị gì?

- A. `NULL`
- B. `'hoạt động'`
- C. Chuỗi rỗng
- D. Câu lệnh báo lỗi vì thiếu `trang_thai`

**Đáp án: B.** Cột không có mặt trong câu `INSERT`, nên nhận giá trị mặc định.

### Câu 2

Cột `email` có ràng buộc `UNIQUE` nhưng không có `NOT NULL`. Bảng đã có một tài khoản với `email` là `NULL`. Thêm một tài khoản nữa với `email` là `NULL` thì sao?

- A. Bị từ chối vì trùng `NULL`
- B. Được chấp nhận, vì hai `NULL` không bị coi là trùng nhau
- C. Email tự động được đặt thành chuỗi rỗng
- D. Tài khoản cũ bị ghi đè

**Đáp án: B.** Theo chuẩn SQL, `UNIQUE` cho phép nhiều `NULL`. SQL Server là ngoại lệ, chỉ cho phép một.

### Câu 3

Cột `diem INTEGER CHECK (diem >= 0)`. Giá trị nào **được** chấp nhận?

- A. `-1`
- B. `NULL`
- C. `-100`
- D. Không giá trị nào trong ba giá trị trên

**Đáp án: B.** Với `NULL`, điều kiện là "không biết", và `CHECK` chỉ chặn khi điều kiện sai.

### Câu 4

Quy tắc "ngày kết thúc không được trước ngày bắt đầu" nên được viết thế nào?

- A. `ngay_ket_thuc DATE CHECK (ngay_ket_thuc > 0)`
- B. Một ràng buộc ở mức bảng: `CHECK (ngay_ket_thuc >= ngay_bat_dau)`
- C. `ngay_ket_thuc DATE UNIQUE`
- D. `ngay_ket_thuc DATE DEFAULT ngay_bat_dau`

**Đáp án: B.** Điều kiện liên quan đến hai cột của cùng một dòng, nên được viết như một ràng buộc của bảng.

### Câu 5

Bạn muốn thêm `NOT NULL` cho cột `phone` của bảng `customers`, nhưng câu lệnh bị từ chối. Bước tiếp theo hợp lý là gì?

- A. Xóa cột `phone`
- B. Tìm những khách có `phone` là `NULL`, bổ sung hoặc quyết định cách xử lý, rồi mới thêm ràng buộc
- C. Chạy lại câu lệnh nhiều lần
- D. Thêm `UNIQUE` thay cho `NOT NULL`

**Đáp án: B.** Ràng buộc chỉ thêm được khi dữ liệu hiện có đã thỏa nó.

## Thực hành

### Bài 1. Bảng mã giảm giá

Tạo bảng `ma_giam_gia` với các quy tắc: mã (`ma`, chuỗi, là khóa chính) phải dài từ 6 đến 10 ký tự; phần trăm giảm (`phan_tram`) là số nguyên từ 1 đến 50, bắt buộc; hạn dùng (`han_dung`) bắt buộc; số lần dùng tối đa (`so_lan_toi_da`) mặc định là 1 và phải dương; số lần đã dùng (`da_dung`) mặc định là 0, không âm, và không bao giờ vượt quá số lần tối đa. Thêm một mã hợp lệ, rồi thử ba câu lệnh vi phạm ba quy tắc khác nhau.

Gợi ý: quy tắc cuối liên quan đến hai cột, nên viết ở mức bảng. `BETWEEN` dùng được trong `CHECK`.

**Lời giải**

```sql
CREATE TABLE ma_giam_gia (
    ma              VARCHAR PRIMARY KEY CHECK (LENGTH(ma) BETWEEN 6 AND 10),
    phan_tram       INTEGER NOT NULL CHECK (phan_tram BETWEEN 1 AND 50),
    han_dung        DATE NOT NULL,
    so_lan_toi_da   INTEGER NOT NULL DEFAULT 1 CHECK (so_lan_toi_da > 0),
    da_dung         INTEGER NOT NULL DEFAULT 0 CHECK (da_dung >= 0),
    CONSTRAINT ck_so_lan CHECK (da_dung <= so_lan_toi_da)
);

INSERT INTO ma_giam_gia (ma, phan_tram, han_dung, so_lan_toi_da)
VALUES ('TET2026', 15, DATE '2026-02-15', 100);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO ma_giam_gia (ma, phan_tram, han_dung) VALUES ('TET', 15, DATE '2026-02-15');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "ma_giam_gia" with expression CHECK((length(ma) BETWEEN 6 AND 10))
```

```sql
INSERT INTO ma_giam_gia (ma, phan_tram, han_dung) VALUES ('SALE80', 80, DATE '2026-02-15');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "ma_giam_gia" with expression CHECK((phan_tram BETWEEN 1 AND 50))
```

```sql
UPDATE ma_giam_gia SET da_dung = 101 WHERE ma = 'TET2026';
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "ma_giam_gia" with expression CHECK((da_dung <= so_lan_toi_da))
```

Mã hợp lệ được thêm, với `da_dung` mặc định là 0. Ba câu lệnh sau lần lượt vi phạm quy tắc độ dài mã, quy tắc mức giảm và quy tắc số lần dùng. Câu cuối là một `UPDATE`: nếu website có lỗi và cho một mã được dùng quá số lần cho phép, chính database sẽ chặn lại, bất kể lỗi nằm ở đâu trong ứng dụng.

### Bài 2. Tìm dòng vi phạm trước khi thêm ràng buộc

Ban Giám đốc muốn thêm quy tắc cho bảng `customers`: họ tên không được có khoảng trắng thừa ở đầu hoặc cuối. Trước khi thêm ràng buộc, hãy tìm những khách đang vi phạm quy tắc này, sửa tên của họ bằng một câu `UPDATE`, rồi kiểm tra rằng không còn ai vi phạm.

Gợi ý: một tên không có khoảng trắng thừa ở hai đầu thì bằng chính nó sau khi `TRIM`.

**Lời giải**

```sql
SELECT customer_id, full_name
FROM customers
WHERE full_name <> TRIM(full_name)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 3 | '··Lê·Văn·Cường' |
| 4 | 'PHẠM·THỊ·DUNG·' |

*Dấu · biểu thị một khoảng trắng.*

```sql
UPDATE customers
SET full_name = TRIM(full_name)
WHERE full_name <> TRIM(full_name);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_vi_pham
FROM customers
WHERE full_name <> TRIM(full_name);
```

**Kết quả:**

| so_vi_pham |
|---|
| 0 |

Hai khách vi phạm, và sau khi sửa, không còn ai. Giờ dữ liệu đã sẵn sàng cho ràng buộc `CHECK (full_name = TRIM(full_name))`. Hãy để ý rằng khách 5, "Hoàng··Minh Đức", không nằm trong danh sách: tên đó có hai khoảng trắng **ở giữa**, mà `TRIM` không xử lý, nên quy tắc này không bắt được. Nếu muốn cấm cả trường hợp đó, bạn cần thêm một điều kiện như `full_name NOT LIKE '%  %'`. Viết một ràng buộc tốt đòi hỏi hiểu đúng dữ liệu bẩn trông như thế nào.

### Bài 3. Mỗi khách chỉ đánh giá một sản phẩm một lần

Tạo bảng `danh_gia_moi` cho hệ thống đánh giá mới, với: mã đánh giá (khóa chính), mã khách và mã sản phẩm (đều bắt buộc, đều là khóa ngoại), số sao (bắt buộc, từ 1 đến 5), và quy tắc mỗi khách chỉ đánh giá mỗi sản phẩm **một lần**. Chép toàn bộ đánh giá cũ từ `reviews` sang, rồi thử thêm một đánh giá thứ hai của khách 1 cho sản phẩm 1.

Gợi ý: quy tắc "một lần" là một `UNIQUE` trên hai cột. Trước khi chép, bạn có thể kiểm tra dữ liệu cũ có vi phạm quy tắc này không.

**Lời giải**

```sql
SELECT customer_id, product_id, COUNT(*) AS so_lan
FROM reviews
GROUP BY customer_id, product_id
HAVING COUNT(*) > 1;
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | product_id | so_lan |
|---|---|---|

```sql
CREATE TABLE danh_gia_moi (
    ma_dg        INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers (customer_id),
    product_id   INTEGER NOT NULL REFERENCES products (product_id),
    so_sao       INTEGER NOT NULL CHECK (so_sao BETWEEN 1 AND 5),
    UNIQUE (customer_id, product_id)
);

INSERT INTO danh_gia_moi (ma_dg, customer_id, product_id, so_sao)
SELECT review_id, customer_id, product_id, rating
FROM reviews;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
INSERT INTO danh_gia_moi (ma_dg, customer_id, product_id, so_sao) VALUES (21, 1, 1, 4);
```

**Lỗi**

```text
Constraint Error: Duplicate key "customer_id: 1, product_id: 1" violates unique constraint.
```

Dữ liệu cũ không có cặp (khách, sản phẩm) nào bị lặp, nên cả 20 đánh giá được chép sang. Đánh giá thứ hai của khách 1 cho sản phẩm 1 bị `UNIQUE` chặn lại. Nếu website muốn cho khách **sửa** đánh giá của mình, cách đúng là `UPDATE` dòng đã có, hoặc UPSERT với `ON CONFLICT (customer_id, product_id)`, như ở bài A12: chính ràng buộc `UNIQUE` này làm cho `ON CONFLICT` hoạt động được.
