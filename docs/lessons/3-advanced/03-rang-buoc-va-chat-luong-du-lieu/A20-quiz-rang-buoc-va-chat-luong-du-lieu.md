# Quiz: Ràng buộc và chất lượng dữ liệu

Chương này chuyển trọng tâm từ việc ghi dữ liệu sang việc **giữ cho dữ liệu đúng**: các ràng buộc `NOT NULL`, `UNIQUE`, `DEFAULT` và `CHECK` để database tự từ chối dữ liệu sai, các chính sách khi xóa dữ liệu có liên quan (chặn, `CASCADE`, `SET NULL`), và cách tìm rồi khử những bản ghi trùng lặp đã lỡ lọt vào. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A17 · NOT NULL, UNIQUE, DEFAULT, CHECK

#### Câu 1

Cột `trang_thai VARCHAR NOT NULL DEFAULT 'hoạt động'`. Câu lệnh `INSERT INTO tai_khoan (ma_tk, ho_ten) VALUES (9, 'Ngô Quốc Khánh');` cho `trang_thai` giá trị gì?

- A. `NULL`
- B. `'hoạt động'`
- C. Chuỗi rỗng
- D. Câu lệnh báo lỗi vì thiếu `trang_thai`

**Đáp án: B.** Cột không có mặt trong câu `INSERT`, nên nhận giá trị mặc định.

#### Câu 2

Cột `email` có ràng buộc `UNIQUE` nhưng không có `NOT NULL`. Bảng đã có một tài khoản với `email` là `NULL`. Thêm một tài khoản nữa với `email` là `NULL` thì sao?

- A. Bị từ chối vì trùng `NULL`
- B. Được chấp nhận, vì hai `NULL` không bị coi là trùng nhau
- C. Email tự động được đặt thành chuỗi rỗng
- D. Tài khoản cũ bị ghi đè

**Đáp án: B.** Theo chuẩn SQL, `UNIQUE` cho phép nhiều `NULL`. SQL Server là ngoại lệ, chỉ cho phép một.

#### Câu 3

Cột `diem INTEGER CHECK (diem >= 0)`. Giá trị nào **được** chấp nhận?

- A. `-1`
- B. `NULL`
- C. `-100`
- D. Không giá trị nào trong ba giá trị trên

**Đáp án: B.** Với `NULL`, điều kiện là "không biết", và `CHECK` chỉ chặn khi điều kiện sai.

#### Câu 4

Quy tắc "ngày kết thúc không được trước ngày bắt đầu" nên được viết thế nào?

- A. `ngay_ket_thuc DATE CHECK (ngay_ket_thuc > 0)`
- B. Một ràng buộc ở mức bảng: `CHECK (ngay_ket_thuc >= ngay_bat_dau)`
- C. `ngay_ket_thuc DATE UNIQUE`
- D. `ngay_ket_thuc DATE DEFAULT ngay_bat_dau`

**Đáp án: B.** Điều kiện liên quan đến hai cột của cùng một dòng, nên được viết như một ràng buộc của bảng.

#### Câu 5

Bạn muốn thêm `NOT NULL` cho cột `phone` của bảng `customers`, nhưng câu lệnh bị từ chối. Bước tiếp theo hợp lý là gì?

- A. Xóa cột `phone`
- B. Tìm những khách có `phone` là `NULL`, bổ sung hoặc quyết định cách xử lý, rồi mới thêm ràng buộc
- C. Chạy lại câu lệnh nhiều lần
- D. Thêm `UNIQUE` thay cho `NOT NULL`

**Đáp án: B.** Ràng buộc chỉ thêm được khi dữ liệu hiện có đã thỏa nó.

### A18 · Xóa dữ liệu liên quan: chặn, CASCADE, SET NULL

#### Câu 1

Khóa ngoại `order_items.order_id` được khai báo `ON DELETE CASCADE`. Xóa đơn hàng 5, vốn có 5 dòng hàng, thì sao?

- A. Câu lệnh bị chặn
- B. Đơn 5 bị xóa, còn 5 dòng hàng được giữ lại với `order_id` là `NULL`
- C. Đơn 5 và cả 5 dòng hàng đều bị xóa
- D. Chỉ dòng hàng bị xóa, đơn được giữ lại

**Đáp án: C.** `CASCADE` xóa theo mọi dòng con. B là hành vi của `SET NULL`, và ở đây cũng không thể áp dụng vì `order_id` là `NOT NULL`.

#### Câu 2

Khi nào **không** thể dùng `ON DELETE SET NULL`?

- A. Khi cột khóa ngoại có ràng buộc `NOT NULL`
- B. Khi bảng cha có nhiều dòng
- C. Khi bảng con không có khóa chính
- D. Khi dòng cha có tên

**Đáp án: A.** `SET NULL` cần đặt cột khóa ngoại thành `NULL`, điều mà `NOT NULL` không cho phép.

#### Câu 3

Với bảng `orders`, chính sách nào hợp lý nhất cho khóa ngoại `customer_id` khi một khách hàng bị xóa?

- A. `CASCADE`, để dọn sạch dữ liệu
- B. `SET NULL`, để giữ đơn hàng
- C. Chặn việc xóa (mặc định), và dùng xóa mềm cho khách hàng
- D. Không cần khóa ngoại

**Đáp án: C.** `CASCADE` làm mất lịch sử doanh thu; `SET NULL` để lại những đơn hàng không biết của ai. Đơn hàng là dữ liệu lịch sử cần được giữ nguyên vẹn.

#### Câu 4

Trong môi trường học, cách nào xóa được câu lạc bộ 2 khi nó còn hội viên và sự kiện, theo chính sách: hội viên giữ lại, sự kiện xóa theo?

- A. `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`
- B. `UPDATE hoi_vien SET ma_clb = NULL WHERE ma_clb = 2;`, rồi `DELETE FROM su_kien WHERE ma_clb = 2;`, rồi `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`
- C. `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`, rồi xử lý hội viên và sự kiện
- D. `TRUNCATE TABLE cau_lac_bo;`

**Đáp án: B.** Xử lý mọi dòng con theo đúng chính sách trước, rồi mới xóa dòng cha. A và C bị khóa ngoại chặn; D cũng bị chặn, và nếu chạy được thì xóa mọi câu lạc bộ.

#### Câu 5

Rủi ro lớn nhất của việc khai báo `ON DELETE CASCADE` cho mọi khóa ngoại là gì?

- A. Câu lệnh `DELETE` chạy chậm hơn
- B. Một câu `DELETE` nhỏ có thể kéo theo một chuỗi xóa qua nhiều bảng mà không có cảnh báo nào
- C. Không thể thêm dữ liệu mới
- D. Khóa ngoại không còn được kiểm tra khi thêm dữ liệu

**Đáp án: B.** Xóa nhầm một dòng cha có thể xóa luôn toàn bộ dữ liệu phụ thuộc vào nó, ở nhiều tầng.

### A19 · Tìm và khử trùng lặp bằng ROW_NUMBER

#### Câu 1

Vì sao nên tìm trùng lặp theo `LOWER(TRIM(email))` thay vì theo `email`?

- A. Vì `LOWER` chạy nhanh hơn
- B. Vì cùng một email có thể được nhập với chữ hoa, chữ thường hay khoảng trắng thừa khác nhau
- C. Vì cột `email` không dùng được với `GROUP BY`
- D. Vì `TRIM` xóa các dòng trùng

**Đáp án: B.** So sánh nguyên văn sẽ coi `'An.Nguyen@Mail.vn'` và `'an.nguyen@mail.vn'` là hai email khác nhau.

#### Câu 2

Trong `ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY ngay_dang_ky DESC, ma_dk)`, dòng nhận số 1 là dòng nào?

- A. Lần đăng ký sớm nhất của mỗi email
- B. Lần đăng ký mới nhất của mỗi email
- C. Dòng có mã nhỏ nhất của cả bảng
- D. Một dòng ngẫu nhiên

**Đáp án: B.** `DESC` sắp ngày giảm dần, nên lần đăng ký mới nhất đứng đầu mỗi nhóm.

#### Câu 3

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

#### Câu 4

Một bảng có hai dòng giống hệt nhau ở mọi cột, và không có khóa chính. Cách nào khử được trùng lặp?

- A. `DELETE FROM bảng WHERE … ` theo khóa chính
- B. Tạo bảng mới bằng `SELECT DISTINCT * FROM bảng`, rồi thay bảng cũ
- C. `UPDATE` một trong hai dòng
- D. Không có cách nào

**Đáp án: B.** Không có cột nào phân biệt được hai dòng, nên không thể chỉ ra dòng nào để xóa. Tạo bảng sạch là cách duy nhất.

#### Câu 5

Sau khi đã khử trùng lặp, việc nên làm tiếp theo là gì?

- A. Không cần làm gì thêm
- B. Thêm ràng buộc `UNIQUE` trên khóa nghiệp vụ (đã chuẩn hóa) để trùng lặp không quay lại
- C. Xóa khóa chính
- D. Chạy lại câu lệnh khử trùng lặp mỗi giờ

**Đáp án: B.** Ràng buộc chặn dữ liệu trùng ngay lúc nhập; chạy lại việc làm sạch định kỳ chỉ là chữa triệu chứng.

## Câu hỏi tổng hợp

### Câu 1

Cho bảng sau:

```sql
CREATE TABLE phieu_giam_gia (
    ma         VARCHAR PRIMARY KEY,
    phan_tram  INTEGER NOT NULL CHECK (phan_tram BETWEEN 1 AND 50),
    het_han    DATE,
    so_lan     INTEGER NOT NULL DEFAULT 1 CHECK (so_lan > 0)
);
```

Câu lệnh nào **được** chấp nhận?

- A. `INSERT INTO phieu_giam_gia (ma, phan_tram) VALUES ('TET2026', 60);`
- B. `INSERT INTO phieu_giam_gia (ma, phan_tram, so_lan) VALUES ('TET2026', 20, NULL);`
- C. `INSERT INTO phieu_giam_gia (ma, phan_tram, het_han) VALUES ('TET2026', 20, NULL);`
- D. `INSERT INTO phieu_giam_gia (phan_tram) VALUES (20);`

**Đáp án: C.** `het_han` không có `NOT NULL`, nên nhận `NULL` được; `so_lan` vắng mặt trong câu lệnh, nên nhận giá trị mặc định 1. A vi phạm `CHECK`, vì 60 vượt quá 50. B ghi rõ `NULL` vào một cột `NOT NULL`, và giá trị mặc định không được dùng khi cột có mặt trong câu lệnh. D thiếu khóa chính, mà khóa chính không bao giờ được là `NULL`.

### Câu 2

Bạn định thêm quy tắc "ngày giao không được trước ngày đặt", tức `CHECK (delivered_date >= order_date)`, cho bảng `orders`. Trước đó, bạn muốn liệt kê những đơn **sẽ vi phạm** quy tắc này. Điều kiện `WHERE` nào cho đúng danh sách đó?

- A. `WHERE delivered_date >= order_date`
- B. `WHERE delivered_date < order_date`
- C. `WHERE delivered_date < order_date OR delivered_date IS NULL`
- D. `WHERE delivered_date IS NULL`

**Đáp án: B.** A liệt kê những đơn **thỏa** quy tắc. Với 9 đơn chưa giao, `delivered_date` là `NULL`, điều kiện là "không biết", và `CHECK` không chặn chúng; C và D vì vậy báo động nhầm. Một cách dễ nhớ: những dòng vi phạm `CHECK (điều_kiện)` chính là những dòng mà `WHERE NOT (điều_kiện)` giữ lại. Ở đây, B không trả về dòng nào, nghĩa là dữ liệu hiện có đã thỏa quy tắc.

### Câu 3

Bảng `dang_ky` lưu email của người đăng ký bản tin. Định nghĩa cột nào đảm bảo **không thể** có hai dòng cho cùng một email, kể cả khi người dùng gõ khác nhau về chữ hoa, chữ thường hay khoảng trắng?

- A. `email VARCHAR UNIQUE`
- B. `email VARCHAR UNIQUE CHECK (email = LOWER(TRIM(email)))`
- C. `email VARCHAR NOT NULL`
- D. `email VARCHAR CHECK (LENGTH(TRIM(email)) > 0)`

**Đáp án: B.** Với A, `'an@mail.vn'` và `'An@Mail.vn'` là hai giá trị khác nhau, nên cả hai đều được nhận. `CHECK` của B buộc mọi email phải được lưu ở dạng đã chuẩn hóa (chữ thường, không có khoảng trắng ở hai đầu), còn `UNIQUE` chặn những email đã có. Ứng dụng chỉ cần chuẩn hóa email trước khi ghi; nếu quên, database sẽ từ chối, thay vì lặng lẽ nhận thêm một bản trùng.

### Câu 4

Hai lần đăng ký của cùng một email rơi vào **cùng một ngày**. Bạn đánh số bằng `RANK() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY ngay_dang_ky)`, rồi chỉ giữ những dòng có số 1. Kết quả thế nào?

- A. Mỗi email được giữ đúng một dòng
- B. Cả hai lần đăng ký cùng ngày đều nhận số 1, nên email đó vẫn bị trùng
- C. Câu lệnh báo lỗi vì `RANK` không dùng được với `PARTITION BY`
- D. Cả hai dòng đều bị loại

**Đáp án: B.** `RANK` cho các dòng hòa nhau cùng một hạng, như bạn đã thấy ở bài I39. Khi khử trùng lặp, hãy dùng `ROW_NUMBER`, vì nó luôn cho đúng một dòng số 1 trong mỗi nhóm; và thêm một khóa phụ như mã đăng ký vào `ORDER BY`, để dòng được giữ không thay đổi giữa các lần chạy.

### Câu 5

Bạn đã đánh số các lần đăng ký trong bảng `dang_ky_goc` bằng `ROW_NUMBER` (cột `thu_tu`). Bạn muốn có một bảng sạch, **đồng thời** được bảo vệ để trùng lặp không quay lại. Cách nào đạt được cả hai mục tiêu?

- A. `CREATE TABLE dang_ky_sach AS SELECT … WHERE thu_tu = 1;`
- B. Tạo `dang_ky_sach` bằng `CREATE TABLE`, khai báo `email VARCHAR NOT NULL UNIQUE`, rồi `INSERT INTO dang_ky_sach SELECT … WHERE thu_tu = 1;`
- C. Tạo `dang_ky_sach` như ở B, rồi `INSERT INTO dang_ky_sach SELECT * FROM dang_ky_goc;`
- D. `CREATE TABLE dang_ky_sach AS SELECT DISTINCT * FROM dang_ky_goc;`

**Đáp án: B.** A cho bảng sạch nhưng không có ràng buộc nào, vì `CREATE TABLE … AS` chỉ chép dữ liệu và kiểu. C bị `UNIQUE` từ chối, và vì một câu `INSERT` là một khối, không dòng nào được thêm. D chỉ bỏ những dòng giống hệt nhau ở mọi cột, nên các lần đăng ký khác ngày hay khác cách viết email vẫn còn đó, và bảng cũng không có ràng buộc. Với A, bạn vẫn có thể thêm `UNIQUE` sau bằng `ALTER TABLE … ADD UNIQUE (email)`, nhưng cách B khai báo được mọi ràng buộc, kể cả `CHECK`, ngay từ đầu.

### Câu 6

Trong bảng `khach`, khách 9 là bản trùng của khách 1. Bảng `don` có cột `ma_khach INTEGER NOT NULL REFERENCES khach (ma_khach)`, và khách 9 có hai đơn. Muốn gộp hai bản ghi về khách 1 mà không mất đơn nào, bạn làm thế nào?

- A. `DELETE FROM khach WHERE ma_khach = 9;`, các đơn sẽ tự chuyển sang khách 1
- B. `UPDATE don SET ma_khach = 1 WHERE ma_khach = 9;`, rồi `DELETE FROM khach WHERE ma_khach = 9;`
- C. `DELETE FROM don WHERE ma_khach = 9;`, rồi `DELETE FROM khach WHERE ma_khach = 9;`
- D. Đổi khóa ngoại thành `ON DELETE SET NULL`, rồi xóa khách 9

**Đáp án: B.** Chuyển các dòng con sang bản ghi được giữ lại, rồi mới xóa bản trùng. A bị khóa ngoại chặn, vì khách 9 vẫn còn đơn; database không thể tự đoán đơn nên thuộc về ai. C làm mất hai đơn hàng. D cũng thất bại, vì `ma_khach` không nhận `NULL`; và kể cả nhận được, hai đơn sẽ không còn biết là của ai.
