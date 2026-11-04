# Đọc lỗi dữ liệu: trùng khóa, sai kiểu, CHECK và khóa ngoại

*4 phút đọc*

Bạn chạy một câu `INSERT`, và màn hình hiện ra một dòng chữ đỏ dài với những từ như *Constraint Error*, *Conversion Error*, *Binder Error*. Phản xạ đầu tiên của nhiều người là sửa bừa vài chỗ rồi chạy lại, hy vọng lần này may mắn hơn.

Thông báo lỗi thật ra là người bạn tốt nhất của bạn khi ghi dữ liệu. Mỗi thông báo cho biết chính xác **loại** lỗi, **ở đâu**, và thường cả **vì sao**. Bài này đi qua những lỗi bạn sẽ gặp nhiều nhất khi thêm và sửa dữ liệu, mỗi lỗi với ba câu hỏi: thông báo nói gì, nó có nghĩa là gì, và sửa thế nào.

## Chuẩn bị dữ liệu

Bài này dùng bảng phiếu bảo hành của cửa hàng. Bảng có một ràng buộc mà bạn chưa học: `CHECK`, dùng để giới hạn những giá trị được phép trong một cột. Bạn sẽ học kỹ về nó ở bài A17; ở đây, chỉ cần biết rằng `trang_thai` chỉ được là một trong ba giá trị `'mới'`, `'đang xử lý'`, `'xong'`, còn `chi_phi` không được âm.

```sql
CREATE TABLE phieu_bao_hanh (
    ma_phieu        INTEGER PRIMARY KEY,
    order_id        INTEGER NOT NULL REFERENCES orders (order_id),
    product_id      INTEGER NOT NULL REFERENCES products (product_id),
    ngay_tiep_nhan  DATE NOT NULL,
    trang_thai      VARCHAR NOT NULL CHECK (trang_thai IN ('mới', 'đang xử lý', 'xong')),
    chi_phi         DECIMAL(10, 2) CHECK (chi_phi >= 0)
);

INSERT INTO phieu_bao_hanh VALUES (1, 5, 8, DATE '2026-01-05', 'mới', 0);
```

## Đọc một thông báo lỗi

Một thông báo lỗi thường có hai phần: **loại lỗi** ở đầu, trước dấu hai chấm, và **mô tả** ngay sau đó. Loại lỗi cho bạn biết vấn đề nằm ở tầng nào:

| Loại lỗi | Nghĩa | Ví dụ |
|---|---|---|
| `Parser Error` | câu lệnh sai cú pháp, hệ thống không "đọc" được | thiếu dấu phẩy, sai thứ tự từ khóa |
| `Binder Error` | câu lệnh đúng cú pháp, nhưng tên bảng, tên cột hay số cột không khớp | gõ sai tên cột, thiếu giá trị |
| `Conversion Error` | một giá trị không chuyển được sang kiểu của cột | chữ vào cột số, ngày không tồn tại |
| `Constraint Error` | dữ liệu hợp lệ về kiểu, nhưng vi phạm một ràng buộc | trùng khóa, thiếu giá trị bắt buộc, sai `CHECK`, sai khóa ngoại |

Tên chính xác của các loại lỗi khác nhau giữa các hệ quản trị, nhưng bốn tầng này thì có ở mọi nơi. Phần còn lại của bài đi qua từng lỗi cụ thể.

## Trùng khóa chính

```sql
INSERT INTO phieu_bao_hanh VALUES (1, 10, 7, DATE '2026-01-06', 'mới', 0);
```

**Lỗi**

```text
Constraint Error: Duplicate key "ma_phieu: 1" violates primary key constraint.
```

**Nghĩa:** đã có một phiếu mang mã 1, và khóa chính không cho phép hai dòng cùng mã. Thông báo còn cho biết chính xác giá trị bị trùng.

**Cách sửa:** dùng một mã chưa có. Nếu ý định của bạn là "thêm nếu chưa có, sửa nếu đã có", hãy dùng UPSERT như ở bài A12. Và nếu lỗi này xuất hiện khi chạy lại một đoạn lệnh nhập dữ liệu, có thể dữ liệu đã được nhập từ lần trước: hãy kiểm tra trước khi sửa câu lệnh.

## Thiếu giá trị bắt buộc

```sql
INSERT INTO phieu_bao_hanh (ma_phieu, order_id, product_id, trang_thai)
VALUES (2, 10, 7, 'mới');
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: phieu_bao_hanh.ngay_tiep_nhan
```

**Nghĩa:** cột `ngay_tiep_nhan` có ràng buộc `NOT NULL`, nhưng câu lệnh không cung cấp giá trị cho nó, và cột không có giá trị mặc định. Thông báo cho biết đúng tên bảng và tên cột.

**Cách sửa:** thêm cột đó vào danh sách cột và cung cấp giá trị. Nếu giá trị đó thật sự chưa biết, hãy hỏi lại: có nên cho phép `NULL` ở cột này không, hay quy trình nhập liệu đang thiếu một bước?

## Vi phạm CHECK

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 10, 7, DATE '2026-01-06', 'hoàn tất', 0);
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "phieu_bao_hanh" with expression CHECK((trang_thai IN ('mới', 'đang xử lý', 'xong')))
```

**Nghĩa:** `'hoàn tất'` không nằm trong danh sách trạng thái được phép. Thông báo in ra nguyên văn biểu thức `CHECK` bị vi phạm, nên bạn biết ngay quy tắc nào.

**Cách sửa:** dùng một giá trị hợp lệ, ở đây là `'xong'`. Lỗi kiểu này rất hay gặp khi dữ liệu đến từ một hệ thống khác dùng từ ngữ khác: thay vì nới lỏng ràng buộc, hãy chuyển đổi dữ liệu cho đúng quy ước, chẳng hạn bằng `CASE`.

## Vi phạm khóa ngoại

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 99, 7, DATE '2026-01-06', 'mới', 0);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "order_id: 99" does not exist in the referenced table
```

**Nghĩa:** phiếu tham chiếu tới đơn hàng 99, nhưng không có đơn nào mang mã đó. Cụm "does not exist in the referenced table" cho biết lỗi nằm ở phía **thêm** dòng con.

Khóa ngoại còn báo lỗi theo chiều ngược lại, khi bạn **xóa** một dòng cha đang được tham chiếu:

```sql
DELETE FROM orders WHERE order_id = 5;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "order_id: 5" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

Cụm "is still referenced" cho biết lỗi nằm ở phía **xóa** dòng cha: đơn 5 đang được phiếu bảo hành số 1, cùng các dòng hàng của nó, tham chiếu tới.

**Cách sửa:** khi thêm, kiểm tra mã tham chiếu có đúng không, hoặc thêm dòng cha trước. Khi xóa, xử lý các dòng con trước, như ở bài A09.

## Sai kiểu dữ liệu

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 10, 7, DATE '2026-01-06', 'mới', 'miễn phí');
```

**Lỗi**

```text
Conversion Error: Could not convert string "miễn phí" to DECIMAL(10,2)
```

**Nghĩa:** cột `chi_phi` có kiểu `DECIMAL(10, 2)`, và chuỗi `'miễn phí'` không chuyển được sang số. Thông báo cho biết cả giá trị lẫn kiểu đích.

**Cách sửa:** đưa vào đúng kiểu, ở đây là số `0`. Nếu dữ liệu nguồn dùng chữ cho một khái niệm số, như "miễn phí", hãy chuyển đổi nó trước khi ghi.

## Sai định dạng ngày

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 10, 7, '06/01/2026', 'mới', 0);
```

**Lỗi**

```text
Conversion Error: invalid date field format: "06/01/2026", expected format is (YYYY-MM-DD)
```

**Nghĩa:** chuỗi `'06/01/2026'` không theo định dạng `YYYY-MM-DD`. Thông báo nói rõ định dạng được mong đợi. Một biến thể khác của lỗi ngày là một ngày **không tồn tại**, như `DATE '2026-02-30'`, với thông báo "date field value out of range".

**Cách sửa:** viết lại ngày theo định dạng chuẩn. Hãy cẩn thận với chuỗi `'06/01/2026'`: đó là ngày 6 tháng 1 theo cách viết của người Việt, nhưng là ngày 1 tháng 6 theo cách viết của người Mỹ. Định dạng `YYYY-MM-DD` tồn tại chính là để không ai phải đoán.

## Câu lệnh được xử lý như thế nào?

Các lỗi trên xuất hiện ở những thời điểm khác nhau trong quá trình xử lý một câu lệnh. Biết thứ tự này giúp bạn hiểu vì sao một câu lệnh có hai lỗi chỉ báo **một** lỗi mỗi lần chạy:

**Bước 1 – Đọc cú pháp.** Câu lệnh có đúng ngữ pháp SQL không? Nếu không: `Parser Error`.

**Bước 2 – Đối chiếu tên.** Bảng và cột có tồn tại không, số giá trị có khớp số cột không? Nếu không: `Binder Error`.

```sql
INSERT INTO phieu_bao_hanh (ma_phieu, order_id, product_id, ngay_nhan, trang_thai)
VALUES (2, 10, 7, DATE '2026-01-06', 'mới');
```

**Lỗi**

```text
Binder Error: Table "phieu_bao_hanh" does not have a column with name "ngay_nhan"
Did you mean: "ngay_tiep_nhan"
```

Thông báo còn gợi ý tên cột gần đúng nhất, `ngay_tiep_nhan`. Đây là một trong những lỗi dễ sửa nhất, nếu bạn chịu đọc hết thông báo.

**Bước 3 – Chuyển kiểu từng giá trị.** Mỗi giá trị có chuyển được sang kiểu của cột không? Nếu không: `Conversion Error`.

**Bước 4 – Kiểm tra ràng buộc.** `NOT NULL`, `CHECK`, khóa chính, khóa ngoại. Nếu vi phạm: `Constraint Error`.

**Bước 5 – Ghi dữ liệu.** Chỉ khi mọi bước đều qua.

Vì vậy, khi sửa xong một lỗi mà câu lệnh lại báo một lỗi khác, đừng nản: đó thường là dấu hiệu bạn đang đi đúng hướng, từ tầng ngoài vào tầng trong.

## Kết luận

Đọc kỹ thông báo lỗi là cách nhanh nhất để sửa một câu lệnh ghi dữ liệu:

- phần đầu thông báo cho biết loại lỗi: cú pháp, tên và số cột, chuyển kiểu, hay ràng buộc;
- trùng khóa chính: dùng mã khác, hoặc UPSERT nếu đó là ý định;
- thiếu giá trị bắt buộc: cung cấp giá trị cho cột `NOT NULL`;
- vi phạm `CHECK`: dùng đúng giá trị được phép, và chuyển đổi dữ liệu nguồn nếu cần;
- vi phạm khóa ngoại: "does not exist" là lỗi khi thêm dòng con, "still referenced" là lỗi khi xóa dòng cha;
- sai kiểu và sai định dạng ngày: đưa dữ liệu về đúng kiểu, viết ngày theo `YYYY-MM-DD`;
- lỗi được kiểm tra theo thứ tự cú pháp, tên, kiểu, ràng buộc; mỗi lần chạy chỉ báo lỗi đầu tiên gặp phải.

## Quiz

### Câu 1

Thông báo "Constraint Error: NOT NULL constraint failed: phieu_bao_hanh.ngay_tiep_nhan" có nghĩa là gì?

- A. Cột `ngay_tiep_nhan` không tồn tại
- B. Câu lệnh không cung cấp giá trị (hoặc cung cấp `NULL`) cho cột `ngay_tiep_nhan`, vốn là cột bắt buộc
- C. Ngày tiếp nhận sai định dạng
- D. Ngày tiếp nhận bị trùng

**Đáp án: B.** Thông báo nêu rõ loại ràng buộc và tên cột bị vi phạm.

### Câu 2

Thông báo lỗi khóa ngoại nào xuất hiện khi bạn **xóa** một đơn hàng đang có dòng hàng tham chiếu tới?

- A. "key … does not exist in the referenced table"
- B. "key … is still referenced by a foreign key in a different table"
- C. "Duplicate key … violates primary key constraint"
- D. "CHECK constraint failed"

**Đáp án: B.** A là lỗi khi **thêm** một dòng con trỏ tới dòng cha không tồn tại.

### Câu 3

Câu lệnh sau có hai vấn đề: tên cột `ngay_nhan` sai, và trạng thái `'hoàn tất'` không hợp lệ. Lần chạy đầu tiên báo lỗi nào?

```sql
INSERT INTO phieu_bao_hanh (ma_phieu, order_id, product_id, ngay_nhan, trang_thai)
VALUES (3, 10, 7, DATE '2026-01-06', 'hoàn tất');
```

- A. Lỗi `CHECK` về trạng thái
- B. Lỗi `Binder Error` về tên cột không tồn tại
- C. Cả hai lỗi cùng lúc
- D. Không có lỗi nào

**Đáp án: B.** Tên cột được đối chiếu ở bước 2, trước khi ràng buộc được kiểm tra ở bước 4. Sau khi sửa tên cột, lần chạy tiếp theo mới báo lỗi `CHECK`.

**Lỗi**

```text
Binder Error: Table "phieu_bao_hanh" does not have a column with name "ngay_nhan"
Did you mean: "ngay_tiep_nhan"
```

### Câu 4

Một hệ thống khác gửi sang dữ liệu với trạng thái `'hoàn tất'`, trong khi bảng của bạn chỉ chấp nhận `'xong'`. Cách xử lý nào hợp lý nhất?

- A. Xóa ràng buộc `CHECK` để nhận mọi giá trị
- B. Chuyển `'hoàn tất'` thành `'xong'` trước khi ghi, chẳng hạn bằng `CASE`
- C. Ghi `NULL` vào cột trạng thái
- D. Bỏ qua những dòng đó

**Đáp án: B.** Ràng buộc bảo vệ quy ước dữ liệu của bạn; dữ liệu nguồn nên được chuyển cho đúng quy ước, thay vì để quy ước bị phá vỡ.

### Câu 5

`INSERT INTO phieu_bao_hanh VALUES (3, 10, 7, DATE '2026-01-06', 'mới');` báo lỗi "table has 6 columns but 5 values were supplied". Cách sửa nào tốt nhất?

- A. Thêm một giá trị bất kỳ vào cuối
- B. Liệt kê rõ các cột cần ghi trong câu `INSERT`, hoặc cung cấp đủ giá trị cho cả 6 cột
- C. Xóa cột `chi_phi` khỏi bảng
- D. Đổi `INSERT` thành `UPDATE`

**Đáp án: B.** Như bài A07 đã khuyên, liệt kê rõ các cột giúp câu lệnh không phụ thuộc vào số cột của bảng; cột `chi_phi` không được liệt kê sẽ nhận `NULL`.

## Thực hành

### Bài 1. Sửa bốn câu lệnh lỗi

Mỗi câu lệnh dưới đây có đúng một lỗi. Hãy chạy từng câu, đọc thông báo, rồi viết lại cho đúng, sao cho cuối cùng bảng có thêm bốn phiếu bảo hành mã 2, 3, 4 và 5.

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 10, 7, '06-01-2026', 'mới', 0);
INSERT INTO phieu_bao_hanh VALUES (3, 16, 6, DATE '2026-01-07', 'Mới', 0);
INSERT INTO phieu_bao_hanh VALUES (4, 27, 66, DATE '2026-01-08', 'đang xử lý', 150);
INSERT INTO phieu_bao_hanh VALUES (5, 31, 7, DATE '2026-01-09', 'xong', -20);
```

Gợi ý: lỗi thứ hai nằm ở chữ hoa. Với lỗi thứ ba, hãy xem đơn 27 thật sự chứa sản phẩm nào.

**Lời giải**

```sql
SELECT order_id, product_id FROM order_items WHERE order_id = 27;
```

**Kết quả:**

| order_id | product_id |
|---|---|
| 27 | 6 |

```sql
INSERT INTO phieu_bao_hanh VALUES (2, 10, 7, DATE '2026-01-06', 'mới', 0);
INSERT INTO phieu_bao_hanh VALUES (3, 16, 6, DATE '2026-01-07', 'mới', 0);
INSERT INTO phieu_bao_hanh VALUES (4, 27, 6, DATE '2026-01-08', 'đang xử lý', 150);
INSERT INTO phieu_bao_hanh VALUES (5, 31, 7, DATE '2026-01-09', 'xong', 0);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_phieu, order_id, product_id, trang_thai, chi_phi
FROM phieu_bao_hanh
ORDER BY ma_phieu;
```

**Kết quả:**

| ma_phieu | order_id | product_id | trang_thai | chi_phi |
|---|---|---|---|---|
| 1 | 5 | 8 | mới | 0.00 |
| 2 | 10 | 7 | mới | 0.00 |
| 3 | 16 | 6 | mới | 0.00 |
| 4 | 27 | 6 | đang xử lý | 150.00 |
| 5 | 31 | 7 | xong | 0.00 |

Bốn lỗi, bốn tầng: ngày sai định dạng (viết theo thứ tự ngày-tháng-năm thay vì năm-tháng-ngày), trạng thái sai chữ hoa (`CHECK` phân biệt `'Mới'` với `'mới'`), mã sản phẩm 66 không tồn tại (đơn 27 chứa sản phẩm 6, nên 66 nhiều khả năng là gõ nhầm), và chi phí âm. Với lỗi thứ tư, giá trị đúng phụ thuộc vào nghiệp vụ: một chi phí âm có thể là gõ nhầm dấu, cũng có thể là một khoản hoàn tiền mà bảng chưa được thiết kế để ghi nhận. Ở đây ta ghi 0, nhưng trong công việc thật, hãy hỏi lại người nhập liệu.

### Bài 2. Lỗi khi xóa

Phiếu bảo hành số 1 tham chiếu tới đơn 5. Hãy thử xóa phiếu số 1 trước, rồi xóa sản phẩm 8 (sản phẩm của phiếu số 1). Đọc thông báo lỗi của câu lệnh thứ hai, và giải thích vì sao xóa phiếu bảo hành vẫn chưa đủ để xóa được sản phẩm 8.

Gợi ý: những bảng nào khác đang tham chiếu tới sản phẩm 8?

**Lời giải**

```sql
DELETE FROM phieu_bao_hanh WHERE ma_phieu = 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
DELETE FROM products WHERE product_id = 8;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "product_id: 8" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

```sql
SELECT (SELECT COUNT(*) FROM order_items WHERE product_id = 8) AS so_dong_hang,
       (SELECT COUNT(*) FROM reviews WHERE product_id = 8) AS so_danh_gia;
```

**Kết quả:**

| so_dong_hang | so_danh_gia |
|---|---|
| 5 | 3 |

Phiếu bảo hành được xóa, nhưng sản phẩm 8 vẫn bị chặn: nó còn được 5 dòng hàng và 3 đánh giá tham chiếu tới. Thông báo "still referenced" không nói **bảng nào** đang tham chiếu, nên bạn phải tự tìm, và ở bài A37, bạn sẽ học cách tra cứu mọi khóa ngoại đang trỏ tới một bảng. Trong thực tế, một sản phẩm đã từng được bán gần như không bao giờ bị xóa thật; xóa mềm, như ở bài A09, là lựa chọn phù hợp hơn.
