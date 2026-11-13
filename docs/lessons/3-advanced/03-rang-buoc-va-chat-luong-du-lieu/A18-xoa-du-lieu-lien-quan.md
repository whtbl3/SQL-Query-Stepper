# Xóa dữ liệu liên quan: chặn, CASCADE, SET NULL

*4 phút đọc*

Ở bài A09, khi bạn thử xóa khách hàng số 1, khóa ngoại đã chặn lại, vì năm đơn hàng của khách vẫn trỏ tới khách đó. Đó là hành vi mặc định, và cũng là hành vi an toàn nhất. Nhưng nó đặt ra một câu hỏi mà người thiết kế database phải trả lời cho **từng** khóa ngoại: khi một dòng cha bị xóa, các dòng con nên ra sao?

Có ba câu trả lời phổ biến. **Chặn** việc xóa, như bạn đã thấy. **Xóa theo** các dòng con, gọi là `CASCADE`. Hoặc **giữ lại** các dòng con nhưng cắt liên kết, bằng cách đặt khóa ngoại của chúng thành `NULL`, gọi là `SET NULL`. Bài này giải thích từng lựa chọn, khi nào nên dùng lựa chọn nào, và cách thực hiện chúng trong môi trường học.

## Chuẩn bị dữ liệu

Cửa hàng lập các câu lạc bộ khách hàng theo khu vực. Mỗi câu lạc bộ có các hội viên và tổ chức các sự kiện. Một hội viên có thể chưa thuộc câu lạc bộ nào, nhưng một sự kiện thì luôn thuộc về một câu lạc bộ.

```sql
CREATE TABLE cau_lac_bo (
    ma_clb   INTEGER PRIMARY KEY,
    ten_clb  VARCHAR NOT NULL
);

CREATE TABLE hoi_vien (
    ma_hv    INTEGER PRIMARY KEY,
    ho_ten   VARCHAR NOT NULL,
    ma_clb   INTEGER REFERENCES cau_lac_bo (ma_clb)
);

CREATE TABLE su_kien (
    ma_sk        INTEGER PRIMARY KEY,
    ma_clb       INTEGER NOT NULL REFERENCES cau_lac_bo (ma_clb),
    ten_su_kien  VARCHAR NOT NULL
);

INSERT INTO cau_lac_bo VALUES (1, 'CLB Đà Nẵng'), (2, 'CLB Hà Nội');

INSERT INTO hoi_vien VALUES
    (1, 'Ngô Quốc Khánh', 1),
    (2, 'Lê Văn Cường', 1),
    (3, 'Nguyễn Văn An', 2);

INSERT INTO su_kien VALUES
    (1, 1, 'Gặp mặt đầu năm'),
    (2, 1, 'Trải nghiệm sản phẩm mới'),
    (3, 2, 'Hội thảo mua sắm thông minh');
```

## Hành vi mặc định: chặn

CLB Đà Nẵng giải thể. Thử xóa nó:

```sql
DELETE FROM cau_lac_bo WHERE ma_clb = 1;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "ma_clb: 1" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

Câu lệnh bị chặn, vì hai hội viên và hai sự kiện vẫn tham chiếu tới câu lạc bộ này. Hành vi chặn bảo vệ bạn khỏi việc vô tình xóa một dòng mà nhiều dữ liệu khác đang phụ thuộc vào. Muốn xóa, bạn phải **tự quyết định** điều gì xảy ra với hội viên và sự kiện, rồi làm điều đó trước.

Trong chuẩn SQL, hành vi này có hai tên gần giống nhau là `NO ACTION` và `RESTRICT`; cả hai đều chặn việc xóa, chỉ khác nhau ở thời điểm kiểm tra trong những tình huống nâng cao. Khi bạn không khai báo gì, đây là hành vi mặc định.

## CASCADE: xóa theo

Với `ON DELETE CASCADE`, xóa một dòng cha sẽ **tự động xóa** mọi dòng con đang tham chiếu tới nó. Trên PostgreSQL, MySQL hay SQL Server, bạn khai báo nó ngay trong khóa ngoại:

```sql
CREATE TABLE su_kien (
    ma_sk        INTEGER PRIMARY KEY,
    ma_clb       INTEGER NOT NULL REFERENCES cau_lac_bo (ma_clb) ON DELETE CASCADE,
    ten_su_kien  VARCHAR NOT NULL
);
```

Với khai báo này, `DELETE FROM cau_lac_bo WHERE ma_clb = 1;` sẽ xóa cả câu lạc bộ lẫn hai sự kiện của nó trong một câu lệnh.

`CASCADE` phù hợp khi dòng con là **một phần** của dòng cha và không có ý nghĩa nếu đứng một mình: sự kiện của một câu lạc bộ đã giải thể, dòng hàng của một đơn hàng bị xóa. Nhưng nó cũng nguy hiểm: một câu `DELETE` nhỏ có thể kéo theo cả một **chuỗi** xóa qua nhiều bảng, nếu các bảng con lại có bảng con với `CASCADE`. Một lần xóa nhầm một khách hàng, nếu mọi khóa ngoại đều là `CASCADE`, có thể xóa sạch đơn hàng, dòng hàng và đánh giá của khách đó mà không có thông báo nào.

## SET NULL: giữ lại, cắt liên kết

Với `ON DELETE SET NULL`, xóa một dòng cha sẽ **đặt khóa ngoại** của các dòng con thành `NULL`, còn bản thân các dòng con được giữ lại:

```sql
CREATE TABLE hoi_vien (
    ma_hv    INTEGER PRIMARY KEY,
    ho_ten   VARCHAR NOT NULL,
    ma_clb   INTEGER REFERENCES cau_lac_bo (ma_clb) ON DELETE SET NULL
);
```

`SET NULL` phù hợp khi dòng con **vẫn có ý nghĩa** mà không cần dòng cha: hội viên vẫn là khách hàng của cửa hàng, chỉ là không còn thuộc câu lạc bộ nào; sản phẩm vẫn còn bán, chỉ là chưa rõ nhà cung cấp. Điều kiện bắt buộc: cột khóa ngoại phải cho phép `NULL`. Với `su_kien.ma_clb NOT NULL`, `SET NULL` không thể áp dụng.

Môi trường học chưa hỗ trợ khai báo `CASCADE` hay `SET NULL`:

```sql
CREATE TABLE su_kien_thu (
    ma_sk   INTEGER PRIMARY KEY,
    ma_clb  INTEGER REFERENCES cau_lac_bo (ma_clb) ON DELETE CASCADE
);
```

**Lỗi**

```text
Parser Error: FOREIGN KEY constraints cannot use CASCADE, SET NULL or SET DEFAULT
```

Vì vậy, ở đây bạn sẽ **tự làm** những việc mà `CASCADE` và `SET NULL` vốn làm tự động. Cách làm thủ công này cũng giúp bạn hiểu rõ điều gì thực sự xảy ra bên trong.

## Câu lệnh được xử lý như thế nào?

Quyết định cho CLB Đà Nẵng: hội viên được giữ lại (như `SET NULL`), còn sự kiện bị xóa theo (như `CASCADE`). Đây là chính xác những gì hệ quản trị sẽ làm nếu các khóa ngoại được khai báo như ở hai đoạn mã trên, được viết thành ba bước:

**Bước 1 – SET NULL cho hội viên.** Cắt liên kết của hai hội viên khỏi câu lạc bộ sắp xóa.

```sql
UPDATE hoi_vien SET ma_clb = NULL WHERE ma_clb = 1;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

**Bước 2 – CASCADE cho sự kiện.** Xóa các sự kiện của câu lạc bộ.

```sql
DELETE FROM su_kien WHERE ma_clb = 1;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

**Bước 3 – Xóa dòng cha.** Không còn dòng con nào tham chiếu tới CLB Đà Nẵng, nên việc xóa thành công.

```sql
DELETE FROM cau_lac_bo WHERE ma_clb = 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT hv.ma_hv, hv.ho_ten, clb.ten_clb
FROM hoi_vien hv
LEFT JOIN cau_lac_bo clb ON clb.ma_clb = hv.ma_clb
ORDER BY hv.ma_hv;
```

**Kết quả:**

| ma_hv | ho_ten | ten_clb |
|---|---|---|
| 1 | Ngô Quốc Khánh | NULL |
| 2 | Lê Văn Cường | NULL |
| 3 | Nguyễn Văn An | CLB Hà Nội |

Ba hội viên vẫn còn, hai người không còn câu lạc bộ. Còn bảng `su_kien` chỉ còn sự kiện của CLB Hà Nội. Thứ tự các bước là bắt buộc: dòng con trước, dòng cha sau, như mọi lần xóa bạn đã làm từ bài A09.

## Chọn chính sách nào?

![Xóa dòng cha 1 còn hai dòng con trỏ tới qua cha_id: mặc định lệnh bị chặn và mọi dòng còn nguyên; ON DELETE CASCADE xóa cả hai dòng con; ON DELETE SET NULL giữ hai dòng con với cha_id là NULL](images/advanced-18/khi-xoa-dong-cha.svg)

Không có một chính sách đúng cho mọi khóa ngoại. Hãy tự hỏi: nếu dòng cha biến mất, dòng con còn ý nghĩa không, và có ai cần nó không?

| Dòng con đối với dòng cha | Chính sách thường chọn | Ví dụ trong cửa hàng |
|---|---|---|
| là một phần không tách rời | `CASCADE` | dòng hàng của một đơn hàng |
| vẫn có nghĩa khi đứng một mình | `SET NULL` | sản phẩm khi nhà cung cấp ngừng hợp tác |
| là dữ liệu lịch sử, cần giữ nguyên vẹn | chặn (mặc định), kết hợp xóa mềm | đơn hàng của một khách hàng |

Hàng cuối đáng được nhấn mạnh. Với dữ liệu kinh doanh như đơn hàng, cả `CASCADE` (xóa mất lịch sử doanh thu) lẫn `SET NULL` (đơn hàng không biết của ai) đều không chấp nhận được. Chặn việc xóa và dùng xóa mềm, như ở bài A09, là lựa chọn của hầu hết các hệ thống thật.

> **Trên các hệ khác.** `ON DELETE CASCADE` và `ON DELETE SET NULL` có trên PostgreSQL, MySQL (InnoDB), SQL Server, SQLite (khi đã bật kiểm tra khóa ngoại) và Oracle. Chuẩn SQL còn có `ON DELETE SET DEFAULT`, và `ON UPDATE …` cho trường hợp khóa chính của dòng cha bị sửa, nhưng nếu bạn không bao giờ sửa khóa chính, như lời khuyên ở bài A08, bạn sẽ hiếm khi cần đến nó. Ngoài ra, môi trường học còn một giới hạn riêng: sửa cột khóa ngoại của một dòng **đang được bảng khác tham chiếu**, chẳng hạn `UPDATE products SET supplier_id = NULL` với một sản phẩm đã có trong đơn hàng, có thể bị chặn, trong khi PostgreSQL thì cho phép.

## Kết luận

Mỗi khóa ngoại cần một câu trả lời cho câu hỏi "khi dòng cha bị xóa thì sao?":

- mặc định, việc xóa một dòng cha đang được tham chiếu bị **chặn**;
- `ON DELETE CASCADE` xóa theo mọi dòng con; hợp với dòng con là một phần của dòng cha, nhưng có thể gây ra chuỗi xóa ngoài ý muốn;
- `ON DELETE SET NULL` giữ lại dòng con và đặt khóa ngoại của chúng thành `NULL`; cột khóa ngoại phải cho phép `NULL`;
- với dữ liệu lịch sử quan trọng, hãy giữ hành vi chặn và dùng xóa mềm;
- trong môi trường học, hãy tự làm các bước của `CASCADE` và `SET NULL`: xử lý dòng con trước, xóa dòng cha sau.

## Quiz

### Câu 1

Khóa ngoại `order_items.order_id` được khai báo `ON DELETE CASCADE`. Xóa đơn hàng 5, vốn có 5 dòng hàng, thì sao?

- A. Câu lệnh bị chặn
- B. Đơn 5 bị xóa, còn 5 dòng hàng được giữ lại với `order_id` là `NULL`
- C. Đơn 5 và cả 5 dòng hàng đều bị xóa
- D. Chỉ dòng hàng bị xóa, đơn được giữ lại

**Đáp án: C.** `CASCADE` xóa theo mọi dòng con. B là hành vi của `SET NULL`, và ở đây cũng không thể áp dụng vì `order_id` là `NOT NULL`.

### Câu 2

Khi nào **không** thể dùng `ON DELETE SET NULL`?

- A. Khi cột khóa ngoại có ràng buộc `NOT NULL`
- B. Khi bảng cha có nhiều dòng
- C. Khi bảng con không có khóa chính
- D. Khi dòng cha có tên

**Đáp án: A.** `SET NULL` cần đặt cột khóa ngoại thành `NULL`, điều mà `NOT NULL` không cho phép.

### Câu 3

Với bảng `orders`, chính sách nào hợp lý nhất cho khóa ngoại `customer_id` khi một khách hàng bị xóa?

- A. `CASCADE`, để dọn sạch dữ liệu
- B. `SET NULL`, để giữ đơn hàng
- C. Chặn việc xóa (mặc định), và dùng xóa mềm cho khách hàng
- D. Không cần khóa ngoại

**Đáp án: C.** `CASCADE` làm mất lịch sử doanh thu; `SET NULL` để lại những đơn hàng không biết của ai. Đơn hàng là dữ liệu lịch sử cần được giữ nguyên vẹn.

### Câu 4

Trong môi trường học, cách nào xóa được câu lạc bộ 2 khi nó còn hội viên và sự kiện, theo chính sách: hội viên giữ lại, sự kiện xóa theo?

- A. `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`
- B. `UPDATE hoi_vien SET ma_clb = NULL WHERE ma_clb = 2;`, rồi `DELETE FROM su_kien WHERE ma_clb = 2;`, rồi `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`
- C. `DELETE FROM cau_lac_bo WHERE ma_clb = 2;`, rồi xử lý hội viên và sự kiện
- D. `TRUNCATE TABLE cau_lac_bo;`

**Đáp án: B.** Xử lý mọi dòng con theo đúng chính sách trước, rồi mới xóa dòng cha. A và C bị khóa ngoại chặn; D cũng bị chặn, và nếu chạy được thì xóa mọi câu lạc bộ.

### Câu 5

Rủi ro lớn nhất của việc khai báo `ON DELETE CASCADE` cho mọi khóa ngoại là gì?

- A. Câu lệnh `DELETE` chạy chậm hơn
- B. Một câu `DELETE` nhỏ có thể kéo theo một chuỗi xóa qua nhiều bảng mà không có cảnh báo nào
- C. Không thể thêm dữ liệu mới
- D. Khóa ngoại không còn được kiểm tra khi thêm dữ liệu

**Đáp án: B.** Xóa nhầm một dòng cha có thể xóa luôn toàn bộ dữ liệu phụ thuộc vào nó, ở nhiều tầng.

## Thực hành

### Bài 1. Tập dượt một lần xóa theo chuỗi

Giả sử cửa hàng khai báo `ON DELETE CASCADE` cho mọi khóa ngoại trỏ tới khách hàng và đơn hàng. Nếu khách 6 bị xóa, bao nhiêu đơn hàng, dòng hàng và đánh giá sẽ bị xóa theo? Hãy trả lời bằng một câu `SELECT`, **không** xóa gì cả.

Gợi ý: đơn hàng của khách 6 tham chiếu tới khách; dòng hàng tham chiếu tới đơn hàng; đánh giá tham chiếu tới khách. Mỗi con số là một truy vấn con.

**Lời giải**

```sql
SELECT (SELECT COUNT(*) FROM orders WHERE customer_id = 6) AS so_don,
       (SELECT COUNT(*) FROM order_items
        WHERE order_id IN (SELECT order_id FROM orders WHERE customer_id = 6)) AS so_dong_hang,
       (SELECT COUNT(*) FROM reviews WHERE customer_id = 6) AS so_danh_gia;
```

**Kết quả:**

| so_don | so_dong_hang | so_danh_gia |
|---|---|---|
| 4 | 7 | 2 |

Một câu `DELETE` xóa một khách sẽ kéo theo 4 đơn hàng, 7 dòng hàng và 2 đánh giá, tổng cộng 14 dòng, trong đó có cả những đơn đã giao với tổng tiền hơn 13 triệu đồng. Đây là loại câu hỏi bạn nên trả lời **trước** khi khai báo `CASCADE`, và trước bất kỳ lần xóa quan trọng nào: một câu `SELECT` tập dượt không làm hỏng được gì.

### Bài 2. Nhà tài trợ ngừng hợp tác

Thêm bảng `nha_tai_tro` (mã, tên) và cột tham chiếu `ma_ntt` cho bảng `su_kien` bằng cách tạo bảng sự kiện mới `su_kien_tai_tro` như dưới đây. Rồi nhà tài trợ 1 ngừng hợp tác: các sự kiện vẫn diễn ra, chỉ không còn nhà tài trợ. Hãy thực hiện điều đó, rồi kiểm tra.

```sql
CREATE TABLE nha_tai_tro (
    ma_ntt   INTEGER PRIMARY KEY,
    ten_ntt  VARCHAR NOT NULL
);

CREATE TABLE su_kien_tai_tro (
    ma_sk        INTEGER PRIMARY KEY,
    ten_su_kien  VARCHAR NOT NULL,
    ma_ntt       INTEGER REFERENCES nha_tai_tro (ma_ntt)
);

INSERT INTO nha_tai_tro VALUES (1, 'Điện máy Sao Mai'), (2, 'Gia dụng An Phú');

INSERT INTO su_kien_tai_tro VALUES
    (1, 'Đêm nhạc cuối năm', 1),
    (2, 'Ngày hội công nghệ', 1),
    (3, 'Lớp nấu ăn cuối tuần', 2);
```

Gợi ý: đây là chính sách nào? Làm theo đúng thứ tự các bước.

**Lời giải**

```sql
UPDATE su_kien_tai_tro SET ma_ntt = NULL WHERE ma_ntt = 1;

DELETE FROM nha_tai_tro WHERE ma_ntt = 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT sk.ma_sk, sk.ten_su_kien, ntt.ten_ntt
FROM su_kien_tai_tro sk
LEFT JOIN nha_tai_tro ntt ON ntt.ma_ntt = sk.ma_ntt
ORDER BY sk.ma_sk;
```

**Kết quả:**

| ma_sk | ten_su_kien | ten_ntt |
|---|---|---|
| 1 | Đêm nhạc cuối năm | NULL |
| 2 | Ngày hội công nghệ | NULL |
| 3 | Lớp nấu ăn cuối tuần | Gia dụng An Phú |

Đây là chính sách `SET NULL`: hai sự kiện vẫn còn, với cột nhà tài trợ trống, còn sự kiện thứ ba vẫn giữ nhà tài trợ 2. Báo cáo dùng `LEFT JOIN` để không làm mất những sự kiện không còn nhà tài trợ, một bài học từ khóa Intermediate vẫn còn nguyên giá trị.

### Bài 3. Chọn chính sách cho database của cửa hàng

Với mỗi khóa ngoại dưới đây trong database của cửa hàng, hãy chọn chính sách xóa phù hợp (chặn, `CASCADE` hay `SET NULL`) và giải thích ngắn gọn: `orders.customer_id`, `order_items.order_id`, `order_items.product_id`, `products.supplier_id`, `reviews.product_id`.

Gợi ý: với mỗi khóa ngoại, hãy hỏi: nếu dòng cha biến mất, dòng con còn ý nghĩa không, và có ai cần giữ lại nó không?

**Lời giải**

| Khóa ngoại | Chính sách | Lý do |
|---|---|---|
| `orders.customer_id` | chặn | đơn hàng là lịch sử kinh doanh; khách hàng nên được xóa mềm |
| `order_items.order_id` | `CASCADE` | dòng hàng là một phần không tách rời của đơn; nhưng vì đơn hàng hầu như không bao giờ bị xóa, chính sách này hiếm khi được dùng tới |
| `order_items.product_id` | chặn | xóa sản phẩm sẽ làm hỏng lịch sử bán hàng; sản phẩm ngừng kinh doanh nên được xóa mềm |
| `products.supplier_id` | `SET NULL` | sản phẩm vẫn có thể bán khi nhà cung cấp ngừng hợp tác, như "Bình giữ nhiệt 500ml" |
| `reviews.product_id` | chặn hoặc `CASCADE` | tùy quy định: nếu đánh giá cần giữ làm bằng chứng, chọn chặn; nếu không, đánh giá của một sản phẩm đã bị xóa thật thì chẳng còn ý nghĩa |

Không có đáp án duy nhất đúng cho mọi doanh nghiệp, nhưng có một mẫu chung: những gì ghi lại **lịch sử giao dịch** gần như luôn được bảo vệ bằng hành vi chặn, còn `CASCADE` dành cho những quan hệ "thành phần" thật sự. Khi phân vân, hãy chọn chặn: một lần xóa bị từ chối có thể làm lại, còn một chuỗi xóa ngoài ý muốn thì không.
