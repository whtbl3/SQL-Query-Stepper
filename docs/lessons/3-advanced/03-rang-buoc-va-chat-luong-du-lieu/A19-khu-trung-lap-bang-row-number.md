# Tìm và khử trùng lặp bằng ROW_NUMBER

*4 phút đọc*

Trong hai tháng cuối năm, website cho khách đăng ký nhận bản tin khuyến mãi qua một biểu mẫu rất đơn giản, không có ràng buộc gì. Đến lúc gửi bản tin đầu tiên, đội marketing phát hiện ra vấn đề: nhiều khách đã đăng ký **hai, ba lần**, lần thì gõ email chữ thường, lần thì chữ hoa, lần thì lỡ thêm một khoảng trắng. Gửi ba email giống hệt nhau cho cùng một người là cách nhanh nhất để bị đánh dấu là thư rác.

Dữ liệu trùng lặp là một trong những vấn đề chất lượng dữ liệu phổ biến nhất, và bạn đã có đủ công cụ để xử lý nó. Bài này đi qua ba bước: **tìm** các nhóm trùng, **đánh số** các dòng trong mỗi nhóm bằng `ROW_NUMBER`, rồi **giữ** một dòng cho mỗi nhóm, bằng cách tạo bảng sạch hoặc xóa những dòng thừa.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE dang_ky_nhan_tin (
    ma_dk          INTEGER PRIMARY KEY,
    ho_ten         VARCHAR,
    email          VARCHAR,
    so_dien_thoai  VARCHAR,
    ngay_dang_ky   DATE
);

INSERT INTO dang_ky_nhan_tin VALUES
    (1, 'Nguyễn Văn An', 'an.nguyen@mail.vn',  '0901234567', DATE '2025-11-02'),
    (2, 'Trần Thị Bình', 'binh.tran@mail.vn',  NULL,         DATE '2025-11-03'),
    (3, 'nguyễn văn an', 'An.Nguyen@Mail.vn',  NULL,         DATE '2025-11-20'),
    (4, 'Lê Văn Cường',  ' cuong.le@mail.vn',  '0905111222', DATE '2025-11-21'),
    (5, 'Phạm Thị Dung', 'dung.pham@mail.vn',  '0987654321', DATE '2025-12-01'),
    (6, 'Lê Văn Cường',  'cuong.le@mail.vn',   NULL,         DATE '2025-12-05'),
    (7, 'Trần Thị Bình', 'binh.tran@mail.vn',  '0912345678', DATE '2025-12-10'),
    (8, 'Nguyễn Văn An', 'an.nguyen@mail.vn ', NULL,         DATE '2025-12-15'),
    (9, 'Vũ Thị Em',     'em.vu@mail.vn',      NULL,         DATE '2025-12-20');
```

## Bước 1: thế nào là "trùng"?

Câu hỏi đầu tiên không phải là SQL, mà là nghiệp vụ: hai dòng được coi là cùng một người khi nào? Ở đây, câu trả lời là **cùng email**, sau khi đã bỏ khoảng trắng thừa và không phân biệt hoa thường. Giá trị dùng để nhận ra các bản ghi trùng được gọi là **khóa nghiệp vụ**; ở đây, nó là `LOWER(TRIM(email))`.

Với khóa nghiệp vụ trong tay, tìm các nhóm trùng chỉ là một câu `GROUP BY` quen thuộc:

```sql
SELECT LOWER(TRIM(email)) AS email_chuan, COUNT(*) AS so_lan_dang_ky
FROM dang_ky_nhan_tin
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

Ba người đăng ký nhiều lần: một người ba lần, hai người hai lần. Nếu so sánh trực tiếp cột `email` mà không chuẩn hóa, bạn chỉ thấy **một** nhóm trùng: hai lần đăng ký giống hệt nhau của Trần Thị Bình. Chọn sai khóa nghiệp vụ là cách chắc chắn nhất để bỏ sót dữ liệu trùng.

## Bước 2: đánh số trong từng nhóm

`GROUP BY` cho biết có bao nhiêu bản trùng, nhưng gộp mất các dòng. Để **chọn** dòng nào được giữ, bạn cần nhìn thấy từng dòng, cùng thứ tự của nó trong nhóm. Đây đúng là việc của `ROW_NUMBER` với `PARTITION BY`, như ở bài I39:

```sql
SELECT LOWER(TRIM(email)) AS email_chuan, ma_dk, ho_ten, so_dien_thoai, ngay_dang_ky,
       ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email))
                          ORDER BY ngay_dang_ky, ma_dk) AS thu_tu
FROM dang_ky_nhan_tin
ORDER BY email_chuan, thu_tu;
```

**Kết quả:**

| email_chuan | ma_dk | ho_ten | so_dien_thoai | ngay_dang_ky | thu_tu |
|---|---|---|---|---|---|
| an.nguyen@mail.vn | 1 | Nguyễn Văn An | 0901234567 | 2025-11-02 | 1 |
| an.nguyen@mail.vn | 3 | nguyễn văn an | NULL | 2025-11-20 | 2 |
| an.nguyen@mail.vn | 8 | Nguyễn Văn An | NULL | 2025-12-15 | 3 |
| binh.tran@mail.vn | 2 | Trần Thị Bình | NULL | 2025-11-03 | 1 |
| binh.tran@mail.vn | 7 | Trần Thị Bình | 0912345678 | 2025-12-10 | 2 |
| cuong.le@mail.vn | 4 | Lê Văn Cường | 0905111222 | 2025-11-21 | 1 |
| cuong.le@mail.vn | 6 | Lê Văn Cường | NULL | 2025-12-05 | 2 |
| dung.pham@mail.vn | 5 | Phạm Thị Dung | 0987654321 | 2025-12-01 | 1 |
| em.vu@mail.vn | 9 | Vũ Thị Em | NULL | 2025-12-20 | 1 |

Mỗi nhóm trùng được đánh số lại từ 1, theo ngày đăng ký. Dòng có `thu_tu = 1` là lần đăng ký **đầu tiên** của mỗi người; những dòng có `thu_tu` lớn hơn 1 là bản trùng. `ORDER BY` trong `OVER` chính là **quy tắc chọn dòng giữ lại**: ở đây là giữ lần đăng ký sớm nhất; đổi thành `ngay_dang_ky DESC` sẽ giữ lần mới nhất. Khóa phụ `ma_dk` đảm bảo kết quả luôn cố định, kể cả khi hai lần đăng ký cùng một ngày.

## Bước 3, cách 1: tạo bảng sạch

Cách an toàn nhất là **không đụng** vào bảng gốc, mà tạo một bảng mới chỉ chứa những dòng được giữ:

```sql
CREATE TABLE nhan_tin_sach AS
WITH danh_so AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email))
                              ORDER BY ngay_dang_ky, ma_dk) AS thu_tu
    FROM dang_ky_nhan_tin
)
SELECT ma_dk, ho_ten, LOWER(TRIM(email)) AS email, so_dien_thoai, ngay_dang_ky
FROM danh_so
WHERE thu_tu = 1;
```

**Kết quả:**

| Count |
|---|
| 5 |

```sql
SELECT * FROM nhan_tin_sach ORDER BY ma_dk;
```

**Kết quả:**

| ma_dk | ho_ten | email | so_dien_thoai | ngay_dang_ky |
|---|---|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn | 0901234567 | 2025-11-02 |
| 2 | Trần Thị Bình | binh.tran@mail.vn | NULL | 2025-11-03 |
| 4 | Lê Văn Cường | cuong.le@mail.vn | 0905111222 | 2025-11-21 |
| 5 | Phạm Thị Dung | dung.pham@mail.vn | 0987654321 | 2025-12-01 |
| 9 | Vũ Thị Em | em.vu@mail.vn | NULL | 2025-12-20 |

Năm người, mỗi người một dòng, email đã được chuẩn hóa. Đây là mẫu "ROW_NUMBER trong CTE, lọc `= 1` ở ngoài" của bài I39 và I43, chỉ khác là kết quả được lưu thành bảng. Bảng gốc vẫn còn nguyên, nên nếu quy tắc chọn dòng có vấn đề, bạn có thể làm lại.

## Câu lệnh được xử lý như thế nào?

Hãy theo dõi nhóm của Nguyễn Văn An qua câu lệnh tạo bảng sạch.

**Bước 1 – Tính khóa nghiệp vụ.** Ba dòng 1, 3 và 8 có email khác nhau về chữ hoa và khoảng trắng, nhưng cùng cho ra `'an.nguyen@mail.vn'` sau `LOWER(TRIM(…))`.

**Bước 2 – Chia phân vùng và đánh số.** Ba dòng nằm trong cùng một phân vùng, được sắp theo ngày đăng ký: dòng 1 (02/11) nhận số 1, dòng 3 (20/11) số 2, dòng 8 (15/12) số 3.

**Kết quả:**

| ma_dk | email | ngay_dang_ky | thu_tu |
|---|---|---|---|
| 1 | an.nguyen@mail.vn | 2025-11-02 | 1 |
| 3 | An.Nguyen@Mail.vn | 2025-11-20 | 2 |
| 8 | an.nguyen@mail.vn  | 2025-12-15 | 3 |

**Bước 3 – WHERE thu_tu = 1.** Chỉ dòng 1 được giữ.

**Bước 4 – Ghi vào bảng mới.** Email được ghi ở dạng đã chuẩn hóa.

## Bước 3, cách 2: xóa những dòng thừa

Khi không thể thay bảng, chẳng hạn vì bảng gốc đang được ứng dụng dùng, bạn có thể **xóa** những bản trùng ngay trong bảng gốc. Mấu chốt là bảng phải có một cột phân biệt được từng dòng, ở đây là khóa chính `ma_dk`:

```sql
WITH danh_so AS (
    SELECT ma_dk,
           ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email))
                              ORDER BY ngay_dang_ky, ma_dk) AS thu_tu
    FROM dang_ky_nhan_tin
)
SELECT ma_dk FROM danh_so WHERE thu_tu > 1 ORDER BY ma_dk;
```

**Kết quả:**

| ma_dk |
|---|
| 3 |
| 6 |
| 7 |
| 8 |

```sql
DELETE FROM dang_ky_nhan_tin
WHERE ma_dk IN (
    SELECT ma_dk
    FROM (
        SELECT ma_dk,
               ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email))
                                  ORDER BY ngay_dang_ky, ma_dk) AS thu_tu
        FROM dang_ky_nhan_tin
    ) danh_so
    WHERE thu_tu > 1
);
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_dong_con_lai FROM dang_ky_nhan_tin;
```

**Kết quả:**

| so_dong_con_lai |
|---|
| 5 |

Câu `SELECT` tập dượt liệt kê đúng 4 mã cần xóa, và câu `DELETE` báo "4 dòng bị ảnh hưởng". Hãy để ý cách viết: bảng dẫn xuất tính `ROW_NUMBER` nằm **bên trong** truy vấn con của `IN`, vì window function không dùng được trực tiếp trong `WHERE` của `DELETE`, như bạn đã biết từ bài I38.

Còn nếu bảng **không có** cột nào phân biệt được hai dòng trùng hoàn toàn? Khi đó, bạn không thể chỉ ra "dòng thứ hai" để xóa, và cách 1, tạo bảng sạch rồi thay thế, là lựa chọn duy nhất. Đây là một lý do nữa để mọi bảng đều có khóa chính.

## Ngăn trùng lặp từ đầu

Khử trùng lặp là chữa bệnh; ràng buộc là phòng bệnh. Một khi dữ liệu đã sạch, hãy thêm ràng buộc để nó **sạch mãi**. Với bản tin, cách làm phổ biến là lưu email ở dạng đã chuẩn hóa và đặt `UNIQUE` trên cột đó, như bảng `nhan_tin_sach` đã sẵn sàng để làm. Ứng dụng chuẩn hóa email trước khi ghi, còn database từ chối mọi email đã có; và với ràng buộc `UNIQUE` đó, website có thể dùng UPSERT của bài A12 để cập nhật thông tin của người đăng ký lại, thay vì tạo thêm một dòng trùng.

## Kết luận

Khử trùng lặp gồm ba bước: định nghĩa, đánh số, giữ lại:

- trước hết, xác định khóa nghiệp vụ: hai dòng là "cùng một thứ" khi nào, thường sau khi chuẩn hóa bằng `LOWER`, `TRIM`;
- `GROUP BY khóa_nghiệp_vụ HAVING COUNT(*) > 1` tìm các nhóm trùng;
- `ROW_NUMBER() OVER (PARTITION BY khóa_nghiệp_vụ ORDER BY …)` đánh số trong từng nhóm; `ORDER BY` chính là quy tắc chọn dòng giữ lại;
- cách an toàn: tạo bảng sạch từ những dòng có số thứ tự 1;
- khi phải sửa tại chỗ: xóa những dòng có số thứ tự lớn hơn 1, theo khóa chính;
- sau khi làm sạch, thêm ràng buộc `UNIQUE` để trùng lặp không quay lại.

## Quiz

### Câu 1

Vì sao nên tìm trùng lặp theo `LOWER(TRIM(email))` thay vì theo `email`?

- A. Vì `LOWER` chạy nhanh hơn
- B. Vì cùng một email có thể được nhập với chữ hoa, chữ thường hay khoảng trắng thừa khác nhau
- C. Vì cột `email` không dùng được với `GROUP BY`
- D. Vì `TRIM` xóa các dòng trùng

**Đáp án: B.** So sánh nguyên văn sẽ coi `'An.Nguyen@Mail.vn'` và `'an.nguyen@mail.vn'` là hai email khác nhau.

### Câu 2

Trong `ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY ngay_dang_ky DESC, ma_dk)`, dòng nhận số 1 là dòng nào?

- A. Lần đăng ký sớm nhất của mỗi email
- B. Lần đăng ký mới nhất của mỗi email
- C. Dòng có mã nhỏ nhất của cả bảng
- D. Một dòng ngẫu nhiên

**Đáp án: B.** `DESC` sắp ngày giảm dần, nên lần đăng ký mới nhất đứng đầu mỗi nhóm.

### Câu 3

Vì sao câu lệnh sau báo lỗi?

```sql
DELETE FROM dang_ky_nhan_tin
WHERE ROW_NUMBER() OVER (PARTITION BY email ORDER BY ma_dk) > 1;
```

- A. Vì `DELETE` không có `WHERE`
- B. Vì window function không dùng được trực tiếp trong `WHERE`; cần tính nó trong một truy vấn con
- C. Vì thiếu `GROUP BY`
- D. Vì `ROW_NUMBER` cần tham số

**Đáp án: B.** Tính `ROW_NUMBER` trong một bảng dẫn xuất hoặc CTE, rồi xóa theo khóa chính của những dòng có số lớn hơn 1.

**Lỗi**

```text
Binder Error: WHERE clause cannot contain window functions!
```

### Câu 4

Một bảng có hai dòng giống hệt nhau ở mọi cột, và không có khóa chính. Cách nào khử được trùng lặp?

- A. `DELETE FROM bảng WHERE … ` theo khóa chính
- B. Tạo bảng mới bằng `SELECT DISTINCT * FROM bảng`, rồi thay bảng cũ
- C. `UPDATE` một trong hai dòng
- D. Không có cách nào

**Đáp án: B.** Không có cột nào phân biệt được hai dòng, nên không thể chỉ ra dòng nào để xóa. Tạo bảng sạch là cách duy nhất.

### Câu 5

Sau khi đã khử trùng lặp, việc nên làm tiếp theo là gì?

- A. Không cần làm gì thêm
- B. Thêm ràng buộc `UNIQUE` trên khóa nghiệp vụ (đã chuẩn hóa) để trùng lặp không quay lại
- C. Xóa khóa chính
- D. Chạy lại câu lệnh khử trùng lặp mỗi giờ

**Đáp án: B.** Ràng buộc chặn dữ liệu trùng ngay lúc nhập; chạy lại việc làm sạch định kỳ chỉ là chữa triệu chứng.

## Thực hành

### Bài 1. Khách hàng trùng số điện thoại

Bảng `khach_nhap` dưới đây được nhập từ hai hệ thống cũ. Hãy tìm những số điện thoại xuất hiện ở nhiều hơn một dòng, kèm số lần xuất hiện. Bỏ qua những dòng không có số điện thoại.

```sql
CREATE TABLE khach_nhap (
    ma        INTEGER PRIMARY KEY,
    ho_ten    VARCHAR,
    sdt       VARCHAR,
    nguon     VARCHAR,
    ngay_nhap DATE
);

INSERT INTO khach_nhap VALUES
    (1, 'Bùi Thị Hạnh',   '0934567812', 'hệ thống A', DATE '2025-06-01'),
    (2, 'Bùi Thị Hạnh',   '0934567812', 'hệ thống B', DATE '2025-09-15'),
    (3, 'Dương Thị Lan',  '0945678123', 'hệ thống A', DATE '2025-06-01'),
    (4, 'Kiều Thị Quyên', NULL,         'hệ thống B', DATE '2025-09-15'),
    (5, 'Kiều T. Quyên',  NULL,         'hệ thống A', DATE '2025-06-01'),
    (6, 'Dương Lan',      '0945678123', 'hệ thống B', DATE '2025-09-20');
```

Gợi ý: những dòng có `sdt` là `NULL` sẽ tạo thành một nhóm riêng khi `GROUP BY`; bạn cần loại chúng ra trước.

**Lời giải**

```sql
SELECT sdt, COUNT(*) AS so_dong
FROM khach_nhap
WHERE sdt IS NOT NULL
GROUP BY sdt
HAVING COUNT(*) > 1
ORDER BY sdt;
```

**Kết quả:**

| sdt | so_dong |
|---|---|
| 0934567812 | 2 |
| 0945678123 | 2 |

Hai số điện thoại bị trùng. Nếu thiếu `WHERE sdt IS NOT NULL`, kết quả sẽ có thêm một "nhóm" `NULL` gồm hai dòng 4 và 5. Đúng là hai dòng đó rất có thể là cùng một người, nhưng không phải vì cả hai **cùng không có** số điện thoại: khóa nghiệp vụ `NULL` không chứng minh được điều gì. Với những dòng như vậy, cần một tiêu chí khác, hoặc con người kiểm tra.

### Bài 2. Giữ bản ghi mới nhất

Với các dòng có số điện thoại của `khach_nhap`, tạo bảng `khach_sach` giữ **một** dòng cho mỗi số điện thoại: dòng được nhập **gần đây nhất**. Những dòng không có số điện thoại được giữ nguyên, chưa xử lý. Kiểm tra bảng kết quả.

Gợi ý: `ROW_NUMBER` với `ORDER BY ngay_nhap DESC`. Những dòng không có số điện thoại có thể được thêm vào bằng một vế `UNION ALL`.

**Lời giải**

```sql
CREATE TABLE khach_sach AS
WITH danh_so AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY sdt ORDER BY ngay_nhap DESC, ma) AS thu_tu
    FROM khach_nhap
    WHERE sdt IS NOT NULL
)
SELECT ma, ho_ten, sdt, nguon, ngay_nhap FROM danh_so WHERE thu_tu = 1
UNION ALL
SELECT ma, ho_ten, sdt, nguon, ngay_nhap FROM khach_nhap WHERE sdt IS NULL;
```

**Kết quả:**

| Count |
|---|
| 4 |

```sql
SELECT * FROM khach_sach ORDER BY ma;
```

**Kết quả:**

| ma | ho_ten | sdt | nguon | ngay_nhap |
|---|---|---|---|---|
| 2 | Bùi Thị Hạnh | 0934567812 | hệ thống B | 2025-09-15 |
| 4 | Kiều Thị Quyên | NULL | hệ thống B | 2025-09-15 |
| 5 | Kiều T. Quyên | NULL | hệ thống A | 2025-06-01 |
| 6 | Dương Lan | 0945678123 | hệ thống B | 2025-09-20 |

Bốn dòng: dòng 2 và dòng 6, bản mới nhất của hai số điện thoại bị trùng, cùng hai dòng chưa có số điện thoại. Hãy để ý tên của dòng 6 là "Dương Lan", ngắn hơn tên ở dòng 3. "Mới nhất" không phải lúc nào cũng là "đầy đủ nhất", và quy tắc chọn dòng nên được bàn với người dùng dữ liệu trước khi áp dụng.

### Bài 3. Gộp thông tin từ các bản trùng

Quay lại bảng `dang_ky_nhan_tin` ban đầu (trước khi bị xóa ở bài học, nên hãy làm trên bảng sạch `nhan_tin_sach`): Nguyễn Văn An và Lê Văn Cường có số điện thoại ở lần đăng ký đầu tiên, nhưng Trần Thị Bình chỉ để lại số điện thoại ở lần đăng ký **thứ hai**, dòng đã bị bỏ đi. Hãy bổ sung số điện thoại cho những người trong `nhan_tin_sach` đang thiếu, lấy từ bất kỳ bản đăng ký trùng nào của họ còn lưu trong bảng gốc. Bảng gốc đã bị xóa mất dòng 7, vì vậy hãy dùng bảng sao lưu `dang_ky_goc` được tạo lại dưới đây.

```sql
CREATE TABLE dang_ky_goc (ma_dk INTEGER, email VARCHAR, so_dien_thoai VARCHAR);

INSERT INTO dang_ky_goc VALUES
    (1, 'an.nguyen@mail.vn', '0901234567'), (2, 'binh.tran@mail.vn', NULL),
    (3, 'An.Nguyen@Mail.vn', NULL), (4, ' cuong.le@mail.vn', '0905111222'),
    (5, 'dung.pham@mail.vn', '0987654321'), (6, 'cuong.le@mail.vn', NULL),
    (7, 'binh.tran@mail.vn', '0912345678'), (8, 'an.nguyen@mail.vn ', NULL),
    (9, 'em.vu@mail.vn', NULL);
```

Gợi ý: một câu `UPDATE` với truy vấn con tương quan trong `SET`, tìm một số điện thoại khác `NULL` trong các bản đăng ký có cùng email chuẩn hóa. `MAX` bỏ qua `NULL`, nên rất tiện để "lấy một giá trị có thật" từ một nhóm. Đừng quên giới hạn bằng `WHERE`.

**Lời giải**

```sql
UPDATE nhan_tin_sach
SET so_dien_thoai = (SELECT MAX(g.so_dien_thoai)
                     FROM dang_ky_goc g
                     WHERE LOWER(TRIM(g.email)) = nhan_tin_sach.email)
WHERE so_dien_thoai IS NULL;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT ma_dk, ho_ten, email, so_dien_thoai FROM nhan_tin_sach ORDER BY ma_dk;
```

**Kết quả:**

| ma_dk | ho_ten | email | so_dien_thoai |
|---|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn | 0901234567 |
| 2 | Trần Thị Bình | binh.tran@mail.vn | 0912345678 |
| 4 | Lê Văn Cường | cuong.le@mail.vn | 0905111222 |
| 5 | Phạm Thị Dung | dung.pham@mail.vn | 0987654321 |
| 9 | Vũ Thị Em | em.vu@mail.vn | NULL |

Trần Thị Bình giờ có số điện thoại, lấy từ lần đăng ký thứ hai. Vũ Thị Em vẫn không có, vì không lần đăng ký nào của khách này để lại số. Câu lệnh báo "2 dòng bị ảnh hưởng": hai người đang thiếu số điện thoại đều được xử lý, dù chỉ một người tìm được số; với người còn lại, `MAX` của một nhóm toàn `NULL` là `NULL`, nên giá trị không đổi. Khử trùng lặp tốt không chỉ là "bỏ bớt dòng", mà còn là "gộp lại những thông tin tốt nhất" từ các bản trùng.
