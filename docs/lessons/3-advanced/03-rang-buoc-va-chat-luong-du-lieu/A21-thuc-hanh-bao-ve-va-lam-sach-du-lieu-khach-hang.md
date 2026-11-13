# Thực hành: Bảo vệ và làm sạch dữ liệu khách hàng

Cửa hàng chuẩn bị ra mắt chương trình **thành viên**: khách đăng ký bằng email, mua hàng để tích điểm, rồi dùng điểm để đổi quà. Trong tháng chạy thử, khách đăng ký theo hai cách, trên website hoặc bằng phiếu giấy tại cửa hàng, và mọi thứ được ghi tạm vào hai bảng không có ràng buộc nào: `dk_thanh_vien` cho các lần đăng ký, `diem_tam` cho số điểm tích được. Kết quả là dữ liệu có đủ loại vấn đề mà chương này đã bàn: một người đăng ký nhiều lần, email gõ lúc hoa lúc thường, tên thừa khoảng trắng, có phiếu thiếu email, có phiếu không đọc được tên.

Việc của bạn là chuyển dữ liệu chạy thử sang hai bảng chính thức: khám dữ liệu, thiết kế bảng có ràng buộc, nạp dữ liệu sạch, chuyển điểm, và bảo đảm dữ liệu **vẫn sạch** khi chương trình chạy thật.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE dk_thanh_vien (
    ma_dk          INTEGER,
    ho_ten         VARCHAR,
    email          VARCHAR,
    so_dien_thoai  VARCHAR,
    ngay_dang_ky   DATE,
    nguon          VARCHAR
);

INSERT INTO dk_thanh_vien VALUES
    (1,  'Nguyễn Văn An',   'an.nguyen@mail.vn',  '0901234567', DATE '2026-01-05', 'web'),
    (2,  'Trần Thị Bình',   'binh.tran@mail.vn',  NULL,         DATE '2026-01-05', 'web'),
    (3,  '   ',             'cuong.le@mail.vn',   NULL,         DATE '2026-01-06', 'cửa hàng'),
    (4,  '  nguyễn văn an', 'An.Nguyen@Mail.vn ', NULL,         DATE '2026-01-08', 'cửa hàng'),
    (5,  'Phạm Thị Dung',   'dung.pham@mail.vn',  '0987654321', DATE '2026-01-09', 'web'),
    (6,  'Lê Văn Cường',    'Cuong.Le@mail.vn',   '0905111222', DATE '2026-01-10', 'web'),
    (7,  'Trần Thị Bình',   'BINH.TRAN@MAIL.VN',  '0912345678', DATE '2026-01-12', 'cửa hàng'),
    (8,  'Vũ Thị Em',       NULL,                 '0934567890', DATE '2026-01-12', 'cửa hàng'),
    (9,  'Ngô Quốc Khánh ', 'khanh.ngo@mail.vn',  NULL,         DATE '2026-01-15', 'web'),
    (10, 'Nguyễn Văn An',   'an.nguyen@mail.vn',  '0901234567', DATE '2026-01-20', 'web');

CREATE TABLE diem_tam (
    ma_gd  INTEGER,
    ma_dk  INTEGER,
    ngay   DATE,
    diem   INTEGER
);

INSERT INTO diem_tam VALUES
    (101, 1,  DATE '2026-01-07', 15), (102, 2,  DATE '2026-01-09', 32),
    (103, 3,  DATE '2026-01-06', 18), (104, 4,  DATE '2026-01-08', 42),
    (105, 5,  DATE '2026-01-11', 60), (106, 7,  DATE '2026-01-12', 25),
    (107, 8,  DATE '2026-01-12', 12), (108, 9,  DATE '2026-01-16', 9),
    (109, 10, DATE '2026-01-21', 45), (110, 1,  DATE '2026-01-25', 20);
```

Mỗi dòng của `diem_tam` là số điểm khách tích được trong một lần mua hàng, gắn với **mã đăng ký** mà khách dùng lúc đó. Phiếu số 3 là một phiếu giấy mà nhân viên không đọc được tên, chỉ đọc được email.

## Bài 1. Khám dữ liệu đăng ký

Trước khi sửa bất cứ thứ gì, hãy đo xem dữ liệu "ốm" đến mức nào. Viết một câu truy vấn trả về đúng một dòng, gồm: tổng số lần đăng ký (`so_dong`), số lần có email (`co_email`), số lần có họ tên bỏ trống hoặc chỉ toàn khoảng trắng (`ten_trong`), và số email khác nhau sau khi chuẩn hóa (`so_email_khac_nhau`). Sau đó, liệt kê các email (đã chuẩn hóa) được đăng ký nhiều hơn một lần, kèm số lần.

Gợi ý: `COUNT(cột)` bỏ qua `NULL`; `SUM(CASE … THEN 1 ELSE 0 END)` đếm theo điều kiện; `COALESCE(TRIM(ho_ten), '') = ''` đúng với cả tên `NULL` lẫn tên chỉ toàn khoảng trắng; `COUNT(DISTINCT …)` nhận được cả một biểu thức.

**Lời giải**

```sql
SELECT COUNT(*) AS so_dong,
       COUNT(email) AS co_email,
       SUM(CASE WHEN COALESCE(TRIM(ho_ten), '') = '' THEN 1 ELSE 0 END) AS ten_trong,
       COUNT(DISTINCT LOWER(TRIM(email))) AS so_email_khac_nhau
FROM dk_thanh_vien;
```

**Kết quả:**

| so_dong | co_email | ten_trong | so_email_khac_nhau |
|---|---|---|---|
| 10 | 9 | 1 | 5 |

```sql
SELECT LOWER(TRIM(email)) AS email_chuan, COUNT(*) AS so_lan_dang_ky
FROM dk_thanh_vien
WHERE email IS NOT NULL
GROUP BY LOWER(TRIM(email))
HAVING COUNT(*) > 1
ORDER BY email_chuan;
```

**Kết quả:**

| email_chuan | so_lan_dang_ky |
|---|---|
| an.nguyen@mail.vn | 3 |
| binh.tran@mail.vn | 2 |
| cuong.le@mail.vn | 2 |

Mười lần đăng ký, nhưng chỉ có 5 email khác nhau: chương trình có nhiều nhất 5 thành viên, chưa kể Vũ Thị Em, người chưa có email. Ba người đăng ký nhiều lần, riêng Nguyễn Văn An đăng ký đến 3 lần. Cả hai dòng hỏng, dòng thiếu email và dòng thiếu tên, đều đến từ phiếu giấy ở cửa hàng. Đó là một thông tin đáng giá cho người thiết kế lại mẫu phiếu, vì sửa từ gốc luôn rẻ hơn làm sạch về sau.

## Bài 2. Bảng thành viên tự bảo vệ

Tạo hai bảng chính thức theo các quy tắc nghiệp vụ sau.

Bảng `thanh_vien`:

- `ma_tv` là khóa chính;
- `ho_ten` bắt buộc, và không được chỉ toàn khoảng trắng;
- `email` bắt buộc, không được trùng, và phải được lưu ở dạng chuẩn: chữ thường, không có khoảng trắng ở hai đầu;
- `so_dien_thoai` không bắt buộc;
- `ngay_dang_ky` bắt buộc;
- `trang_thai` chỉ nhận `'hoạt động'` hoặc `'đã hủy'`, mặc định là `'hoạt động'`.

Bảng `giao_dich_diem`: `ma_gd` là khóa chính; `ma_tv` bắt buộc và phải là một thành viên có thật; `ngay` và `diem` bắt buộc.

Sau đó, viết ít nhất hai câu `INSERT` cố tình vi phạm quy tắc, để chắc chắn rằng các ràng buộc thật sự hoạt động.

Gợi ý: quy tắc "lưu ở dạng chuẩn" có thể viết thành một `CHECK` so sánh cột với phiên bản đã chuẩn hóa của chính nó. Bảng cha phải được tạo trước bảng con.

**Lời giải**

```sql
CREATE TABLE thanh_vien (
    ma_tv          INTEGER PRIMARY KEY,
    ho_ten         VARCHAR NOT NULL CHECK (LENGTH(TRIM(ho_ten)) > 0),
    email          VARCHAR NOT NULL UNIQUE CHECK (email = LOWER(TRIM(email))),
    so_dien_thoai  VARCHAR,
    ngay_dang_ky   DATE NOT NULL,
    trang_thai     VARCHAR NOT NULL DEFAULT 'hoạt động'
                   CHECK (trang_thai IN ('hoạt động', 'đã hủy'))
);

CREATE TABLE giao_dich_diem (
    ma_gd  INTEGER PRIMARY KEY,
    ma_tv  INTEGER NOT NULL REFERENCES thanh_vien (ma_tv),
    ngay   DATE NOT NULL,
    diem   INTEGER NOT NULL
);
```

✓ Lệnh chạy thành công.

Giờ hãy thử "phá" hai bảng vừa tạo. Một email chưa chuẩn hóa:

```sql
INSERT INTO thanh_vien (ma_tv, ho_ten, email, ngay_dang_ky)
VALUES (99, 'Khách thử', 'Khach.Thu@mail.vn', DATE '2026-01-30');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "thanh_vien" with expression CHECK((email = lower("trim"(email))))
```

Một trạng thái không có trong danh sách:

```sql
INSERT INTO thanh_vien (ma_tv, ho_ten, email, ngay_dang_ky, trang_thai)
VALUES (99, 'Khách thử', 'khach.thu@mail.vn', DATE '2026-01-30', 'tạm khóa');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "thanh_vien" with expression CHECK((trang_thai IN ('hoạt động', 'đã hủy')))
```

Và một giao dịch điểm của một thành viên không có thật:

```sql
INSERT INTO giao_dich_diem (ma_gd, ma_tv, ngay, diem)
VALUES (1, 99, DATE '2026-01-30', 10);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "ma_tv: 99" does not exist in the referenced table
```

Ba câu lệnh, ba lần bị từ chối, và mỗi thông báo lỗi cho biết chính xác quy tắc nào bị vi phạm. Hai bảng vẫn trống. Thói quen thử phá bảng ngay sau khi tạo giúp bạn phát hiện một ràng buộc viết sai **trước khi** dữ liệu thật đổ vào, thay vì sau đó.

## Bài 3. Nạp dữ liệu sạch

Chép dữ liệu từ `dk_thanh_vien` sang `thanh_vien` theo các quy tắc:

- bỏ qua những lần đăng ký không có email, hoặc không có tên hợp lệ;
- với mỗi email (đã chuẩn hóa), chỉ giữ lần đăng ký **sớm nhất**, và dùng mã đăng ký của lần đó làm mã thành viên;
- họ tên được bỏ khoảng trắng ở hai đầu, email được chuẩn hóa;
- nếu lần được giữ thiếu số điện thoại, lấy số điện thoại từ một lần đăng ký khác có cùng email.

Gợi ý: trong một truy vấn con, loại dòng hỏng bằng `WHERE`, rồi tính hai window function trên cùng một `PARTITION BY`: `ROW_NUMBER` để chọn dòng giữ lại, và `MAX(so_dien_thoai) OVER (…)` để có một số điện thoại của cả nhóm. Bên ngoài, chỉ giữ những dòng có số thứ tự 1.

**Lời giải**

```sql
INSERT INTO thanh_vien (ma_tv, ho_ten, email, so_dien_thoai, ngay_dang_ky)
SELECT ma_dk, TRIM(ho_ten), email_chuan,
       COALESCE(so_dien_thoai, sdt_cua_nhom), ngay_dang_ky
FROM (
    SELECT ma_dk, ho_ten, so_dien_thoai, ngay_dang_ky,
           LOWER(TRIM(email)) AS email_chuan,
           MAX(so_dien_thoai) OVER (PARTITION BY LOWER(TRIM(email))) AS sdt_cua_nhom,
           ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email))
                              ORDER BY ngay_dang_ky, ma_dk) AS thu_tu
    FROM dk_thanh_vien
    WHERE email IS NOT NULL
      AND LENGTH(TRIM(ho_ten)) > 0
) x
WHERE thu_tu = 1;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
SELECT ma_tv, ho_ten, email, so_dien_thoai, ngay_dang_ky, trang_thai
FROM thanh_vien
ORDER BY ma_tv;
```

**Kết quả:**

| ma_tv | ho_ten | email | so_dien_thoai | ngay_dang_ky | trang_thai |
|---|---|---|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn | 0901234567 | 2026-01-05 | hoạt động |
| 2 | Trần Thị Bình | binh.tran@mail.vn | 0912345678 | 2026-01-05 | hoạt động |
| 5 | Phạm Thị Dung | dung.pham@mail.vn | 0987654321 | 2026-01-09 | hoạt động |
| 6 | Lê Văn Cường | cuong.le@mail.vn | 0905111222 | 2026-01-10 | hoạt động |
| 9 | Ngô Quốc Khánh | khanh.ngo@mail.vn | NULL | 2026-01-15 | hoạt động |

Năm thành viên, mỗi người một dòng. Trần Thị Bình được giữ theo lần đăng ký số 2, nhưng nhận số điện thoại từ lần số 7. Lê Văn Cường mang mã 6 chứ không phải mã 3, vì phiếu số 3 đã bị loại do không có tên. Trạng thái của mọi thành viên là `'hoạt động'` nhờ giá trị mặc định. Và cả năm dòng đều qua được các ràng buộc của Bài 2: nếu bạn quên `LOWER(TRIM(…))` ở email, `CHECK` sẽ từ chối toàn bộ câu `INSERT`, chứ không lặng lẽ nhận email chưa chuẩn hóa.

Thứ tự giữa **loại dòng hỏng** và **đánh số** rất quan trọng. Nếu bạn đánh số trên mọi dòng, rồi mới loại dòng hỏng ở truy vấn bên ngoài, phiếu số 3 sẽ nhận số 1 trong nhóm `cuong.le@mail.vn` rồi bị loại, còn phiếu số 6 mang số 2 nên cũng không được giữ. Lê Văn Cường biến mất, và bảng chỉ còn 4 thành viên. Quy tắc: loại dòng hỏng trước, rồi mới chọn dòng giữ lại.

Còn `MAX` ở đây chỉ là một cách lấy "một số điện thoại khác `NULL` bất kỳ" của nhóm. Nếu các lần đăng ký của một người có những số điện thoại khác nhau, bạn nên chọn có chủ đích hơn, chẳng hạn lấy số của lần đăng ký gần nhất.

## Bài 4. Chuyển điểm sang thành viên

Chép các giao dịch điểm từ `diem_tam` sang `giao_dich_diem`, gắn mỗi giao dịch với **thành viên** đúng của nó, kể cả những giao dịch được ghi bằng mã của một lần đăng ký trùng hay đã bị loại. Sau đó, tính tổng điểm của từng thành viên, và liệt kê những giao dịch chưa chuyển được.

Gợi ý: mã đăng ký không còn dùng được để tìm thành viên, nhưng email thì có. Đi từ `diem_tam` sang `dk_thanh_vien` để lấy email, rồi nối với `thanh_vien` theo email đã chuẩn hóa.

**Lời giải**

```sql
INSERT INTO giao_dich_diem (ma_gd, ma_tv, ngay, diem)
SELECT d.ma_gd, tv.ma_tv, d.ngay, d.diem
FROM diem_tam d
JOIN dk_thanh_vien k ON k.ma_dk = d.ma_dk
JOIN thanh_vien tv ON tv.email = LOWER(TRIM(k.email));
```

✓ Lệnh chạy thành công · 9 dòng bị ảnh hưởng.

Vì `email` của `thanh_vien` là `UNIQUE`, mỗi lần đăng ký khớp với **nhiều nhất một** thành viên, nên phép nối thứ hai không thể nhân dòng như ở bài I09. Ràng buộc không chỉ chặn dữ liệu sai; nó còn cho bạn sự yên tâm khi viết truy vấn. Giờ hãy xem kết quả:

```sql
SELECT tv.ma_tv, tv.ho_ten,
       COUNT(g.ma_gd) AS so_giao_dich,
       SUM(g.diem) AS tong_diem
FROM thanh_vien tv
LEFT JOIN giao_dich_diem g ON g.ma_tv = tv.ma_tv
GROUP BY tv.ma_tv, tv.ho_ten
ORDER BY tv.ma_tv;
```

**Kết quả:**

| ma_tv | ho_ten | so_giao_dich | tong_diem |
|---|---|---|---|
| 1 | Nguyễn Văn An | 4 | 122 |
| 2 | Trần Thị Bình | 2 | 57 |
| 5 | Phạm Thị Dung | 1 | 60 |
| 6 | Lê Văn Cường | 1 | 18 |
| 9 | Ngô Quốc Khánh | 1 | 9 |

Câu `INSERT` vừa rồi dùng phép nối bên trong, nên những giao dịch không khớp với thành viên nào bị bỏ qua **mà không có thông báo nào**. Vì vậy, mọi lần chuyển dữ liệu nên kết thúc bằng một lần đối chiếu, để tìm những gì còn sót:

```sql
SELECT d.ma_gd, d.ma_dk, k.ho_ten, d.diem
FROM diem_tam d
JOIN dk_thanh_vien k ON k.ma_dk = d.ma_dk
WHERE NOT EXISTS (SELECT 1 FROM giao_dich_diem g WHERE g.ma_gd = d.ma_gd)
ORDER BY d.ma_gd;
```

**Kết quả:**

| ma_gd | ma_dk | ho_ten | diem |
|---|---|---|---|
| 107 | 8 | Vũ Thị Em | 12 |

Nguyễn Văn An có 122 điểm, gộp từ bốn giao dịch ghi dưới ba mã đăng ký khác nhau (1, 4 và 10). Lê Văn Cường nhận 18 điểm của phiếu số 3: phiếu đó bị loại khỏi `thanh_vien` vì không có tên, nhưng email trên phiếu vẫn dẫn đúng về người này. Chỉ còn giao dịch 107 của Vũ Thị Em là chưa chuyển được, vì không có email nào để nối. Đừng xóa nó: 12 điểm này thuộc về một khách có thật, và sẽ được chuyển khi người này bổ sung email. Phép cộng cuối cùng khớp: 266 điểm đã chuyển cộng 12 điểm còn chờ đúng bằng 278 điểm ban đầu.

## Bài 5. Khách đăng ký lại

Chương trình đã chạy thật. Ngày 02/02/2026, Nguyễn Văn An quên rằng mình đã là thành viên và đăng ký lại trên website, lần này với số điện thoại mới `0909999888`. Website đã chuẩn hóa email trước khi ghi. Viết câu lệnh ghi lần đăng ký này sao cho: nếu email chưa có, một thành viên mới được tạo với mã 11; nếu email đã có, chỉ cập nhật số điện thoại của thành viên hiện có.

Gợi ý: một câu `INSERT` thông thường sẽ bị `UNIQUE` chặn. Bài A12 có đúng công cụ cho tình huống "thêm nếu chưa có, sửa nếu đã có".

**Lời giải**

```sql
INSERT INTO thanh_vien (ma_tv, ho_ten, email, so_dien_thoai, ngay_dang_ky)
VALUES (11, 'Nguyễn Văn An', 'an.nguyen@mail.vn', '0909999888', DATE '2026-02-02')
ON CONFLICT (email) DO UPDATE SET so_dien_thoai = excluded.so_dien_thoai;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tv, ho_ten, so_dien_thoai, ngay_dang_ky
FROM thanh_vien
WHERE email = 'an.nguyen@mail.vn';
```

**Kết quả:**

| ma_tv | ho_ten | so_dien_thoai | ngay_dang_ky |
|---|---|---|---|
| 1 | Nguyễn Văn An | 0909999888 | 2026-01-05 |

Vẫn chỉ có một thành viên với email này, giữ nguyên mã 1 và ngày đăng ký đầu tiên, nhưng đã có số điện thoại mới. Đây là thành quả của các bài trước: `ON CONFLICT (email)` chỉ dùng được vì `email` có ràng buộc `UNIQUE`, và câu nạp dữ liệu ở Bài 3 chỉ chạy được vì dữ liệu đã được khử trùng lặp trước khi vào bảng. Còn nếu một ngày website quên chuẩn hóa và gửi `'An.Nguyen@Mail.vn'`, `CHECK` sẽ từ chối, thay vì để lọt một bản trùng mới.

## Bài 6. Hủy tư cách thành viên

Ngô Quốc Khánh (mã 9) đề nghị hủy tư cách thành viên. Thử xóa thành viên này và giải thích kết quả, rồi xử lý yêu cầu theo cách giữ được lịch sử điểm. Cuối cùng, liệt kê các thành viên đang hoạt động.

Gợi ý: nhớ lại các chính sách ở bài A18, và cột `trang_thai` mà bạn đã thiết kế ở Bài 2.

**Lời giải**

```sql
DELETE FROM thanh_vien WHERE ma_tv = 9;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "ma_tv: 9" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

Khóa ngoại của `giao_dich_diem` chặn việc xóa, vì thành viên 9 còn một giao dịch. Đây là hành vi đúng: lịch sử điểm là dữ liệu cần giữ, nên `CASCADE` không phù hợp, còn `SET NULL` cũng không làm được vì `ma_tv` là `NOT NULL`. Cách xử lý là xóa mềm:

```sql
UPDATE thanh_vien SET trang_thai = 'đã hủy' WHERE ma_tv = 9;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tv, ho_ten, email
FROM thanh_vien
WHERE trang_thai = 'hoạt động'
ORDER BY ma_tv;
```

**Kết quả:**

| ma_tv | ho_ten | email |
|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn |
| 2 | Trần Thị Bình | binh.tran@mail.vn |
| 5 | Phạm Thị Dung | dung.pham@mail.vn |
| 6 | Lê Văn Cường | cuong.le@mail.vn |

Còn 4 thành viên hoạt động, và giao dịch điểm của Ngô Quốc Khánh vẫn còn nguyên. `CHECK` trên `trang_thai` bảo đảm không ai ghi nhầm một trạng thái lạ như `'huy'` hay `'Đã hủy'`, thứ sẽ khiến một báo cáo đếm thành viên đã hủy bằng `trang_thai = 'đã hủy'` đếm thiếu mà không ai hay biết. Và nếu một ngày người này quay lại đăng ký, câu UPSERT ở Bài 5 cần thêm `trang_thai = 'hoạt động'` vào phần `SET`; nếu không, thành viên được cập nhật số điện thoại nhưng vẫn ở trạng thái đã hủy.

Sáu bài, một vòng đời trọn vẹn của dữ liệu khách hàng: khám, thiết kế ràng buộc, làm sạch, chuyển dữ liệu liên quan, rồi giữ cho dữ liệu sạch khi có người đăng ký lại hay rời đi. Hãy để ý rằng Bài 3 và Bài 4 là hai câu lệnh phải **cùng** thành công: nếu câu thứ hai thất bại giữa chừng, bạn sẽ có thành viên mà không có điểm. Chương tiếp theo, Transactions, cho bạn cách gộp nhiều câu lệnh như thế thành một khối "tất cả hoặc không gì cả".
