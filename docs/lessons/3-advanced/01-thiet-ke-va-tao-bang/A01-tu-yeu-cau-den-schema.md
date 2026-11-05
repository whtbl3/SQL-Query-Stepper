# Từ yêu cầu đến schema: tách bảng, tránh lặp dữ liệu

*6 phút đọc*

Hai khóa học vừa qua, bạn luôn làm việc với một database đã được thiết kế sẵn: khách hàng ở một bảng, đơn hàng ở một bảng, dòng hàng ở một bảng khác, và mọi thứ nối với nhau gọn gàng bằng khóa. Bạn có bao giờ tự hỏi vì sao dữ liệu lại được chia nhỏ như vậy, thay vì gom hết vào một bảng lớn cho dễ xem?

Khóa Advanced bắt đầu từ chính câu hỏi đó. Trước khi học cách tạo bảng bằng SQL, bạn cần biết **nên tạo những bảng nào**. Bản thiết kế các bảng, cột và quan hệ giữa chúng được gọi là **schema**. Bài này cho bạn thấy điều gì xảy ra khi dữ liệu không được tách bảng, và cách tách một bảng "một tờ" thành một schema tốt.

## Chuẩn bị dữ liệu

Bài này dùng một bảng ví dụ của một cửa hàng thời trang nhỏ, nơi mọi đơn hàng được ghi vào **một bảng duy nhất**. Hãy chạy đoạn lệnh sau để tạo bảng; bạn sẽ học kỹ về `CREATE TABLE` ở bài A02 và `INSERT` ở bài A07.

```sql
CREATE TABLE don_hang_phang (
    ma_don        INTEGER,
    ngay_dat      DATE,
    ten_khach     VARCHAR,
    sdt_khach     VARCHAR,
    thanh_pho     VARCHAR,
    ten_san_pham  VARCHAR,
    don_gia       INTEGER,
    so_luong      INTEGER
);

INSERT INTO don_hang_phang VALUES
    (1001, DATE '2025-03-02', 'Trần Minh Khôi', '0901111222', 'Hà Nội',  'Áo thun cotton', 150, 2),
    (1001, DATE '2025-03-02', 'Trần Minh Khôi', '0901111222', 'Hà Nội',  'Quần kaki',      320, 1),
    (1002, DATE '2025-03-05', 'Lê Thu Trang',   '0912333444', 'Huế',     'Áo thun cotton', 150, 3),
    (1003, DATE '2025-03-09', 'Trần Minh Khôi', '0901111222', 'Hà Nội',  'Mũ lưỡi trai',    90, 1),
    (1004, DATE '2025-03-15', 'Phạm Gia Huy',   '0987555666', 'Đà Nẵng', 'Quần kaki',      320, 2),
    (1005, DATE '2025-03-20', 'Trần Minh Khôi', '0909999888', 'Hà Nội',  'Áo khoác dù',    480, 1),
    (1006, DATE '2025-03-22', 'Lê Thu Trang',   '0912333444', 'Huế',     'Áo thun cotton', 165, 1),
    (1006, DATE '2025-03-22', 'Lê Thu Trang',   '0912333444', 'Huế',     'Tất cổ ngắn',     35, 4);
```

## Bảng một tờ: tiện lúc đầu, rắc rối về sau

```sql
SELECT *
FROM don_hang_phang
ORDER BY ma_don, ten_san_pham;
```

**Kết quả:**

| ma_don | ngay_dat | ten_khach | sdt_khach | thanh_pho | ten_san_pham | don_gia | so_luong |
|---|---|---|---|---|---|---|---|
| 1001 | 2025-03-02 | Trần Minh Khôi | 0901111222 | Hà Nội | Quần kaki | 320 | 1 |
| 1001 | 2025-03-02 | Trần Minh Khôi | 0901111222 | Hà Nội | Áo thun cotton | 150 | 2 |
| 1002 | 2025-03-05 | Lê Thu Trang | 0912333444 | Huế | Áo thun cotton | 150 | 3 |
| 1003 | 2025-03-09 | Trần Minh Khôi | 0901111222 | Hà Nội | Mũ lưỡi trai | 90 | 1 |
| 1004 | 2025-03-15 | Phạm Gia Huy | 0987555666 | Đà Nẵng | Quần kaki | 320 | 2 |
| 1005 | 2025-03-20 | Trần Minh Khôi | 0909999888 | Hà Nội | Áo khoác dù | 480 | 1 |
| 1006 | 2025-03-22 | Lê Thu Trang | 0912333444 | Huế | Tất cổ ngắn | 35 | 4 |
| 1006 | 2025-03-22 | Lê Thu Trang | 0912333444 | Huế | Áo thun cotton | 165 | 1 |

Thoạt nhìn, bảng này rất tiện: mọi thông tin của một đơn hàng nằm ngay trên một dòng, không cần `JOIN` gì cả. Nhưng hãy nhìn kỹ hơn. Tên, số điện thoại và thành phố của Trần Minh Khôi được ghi lại **bốn lần**. Tên và giá của "Áo thun cotton" được ghi **ba lần**. Một đơn có hai sản phẩm thì ngày đặt và thông tin khách cũng bị chép thành hai dòng.

Việc chép lại cùng một thông tin ở nhiều nơi gọi là **dư thừa dữ liệu**. Nó không chỉ tốn chỗ; nó gây ra ba vấn đề nghiêm trọng hơn nhiều.

## Ba vấn đề của dữ liệu dư thừa

**Sửa sót.** Khi khách đổi số điện thoại, người nhập liệu phải sửa ở **mọi** dòng của khách đó. Chỉ cần sót một dòng, dữ liệu sẽ tự mâu thuẫn. Bảng ví dụ đã có sẵn một mâu thuẫn như vậy:

```sql
SELECT ten_khach, COUNT(DISTINCT sdt_khach) AS so_sdt_khac_nhau
FROM don_hang_phang
GROUP BY ten_khach
HAVING COUNT(DISTINCT sdt_khach) > 1;
```

**Kết quả:**

| ten_khach | so_sdt_khac_nhau |
|---|---|
| Trần Minh Khôi | 2 |

Trần Minh Khôi có hai số điện thoại khác nhau. Số nào là số đúng? Không ai biết chắc: có thể khách đã đổi số ở đơn 1005, cũng có thể người nhập liệu gõ nhầm.

**Xóa mất thông tin.** "Mũ lưỡi trai" chỉ xuất hiện ở một dòng, của đơn 1003. Nếu đơn này bị hủy và dòng đó bị xóa, cửa hàng sẽ mất luôn thông tin rằng mình **có bán** mũ lưỡi trai, với giá 90 nghìn. Thông tin về sản phẩm bị xóa theo thông tin về đơn hàng, dù hai thứ đó chẳng liên quan gì đến nhau.

**Không thêm được.** Ngược lại, cửa hàng vừa nhập về một mẫu áo mới nhưng chưa ai mua. Ghi nó vào đâu? Mỗi dòng của bảng là một dòng của một đơn hàng, nên muốn ghi một sản phẩm, bạn phải "bịa" ra một đơn hàng, hoặc để trống hàng loạt cột.

Cả ba vấn đề có chung một nguyên nhân: bảng đang trộn lẫn **nhiều loại thông tin khác nhau** (khách hàng, sản phẩm, đơn hàng) vào trong cùng một dòng.

## Tách thành các thực thể

![Một bảng phẳng có ba dòng lặp lại tên và điện thoại của khách Dung cùng tên sản phẩm; tách thành bốn bảng customers, orders, products và order_items, mỗi điều chỉ ghi một lần](images/advanced-01/tach-thuc-the.svg)

Cách giải quyết là tách bảng theo **thực thể**: mỗi loại "thứ" mà doanh nghiệp quan tâm có một bảng riêng, và mỗi bảng chỉ chứa thông tin của chính thứ đó.

1. **Tìm các thực thể.** Đọc lại yêu cầu và gạch chân các danh từ quan trọng: khách hàng, sản phẩm, đơn hàng.
2. **Gán thuộc tính cho đúng thực thể.** Số điện thoại là của khách hàng, không phải của đơn hàng; giá niêm yết là của sản phẩm; ngày đặt là của đơn hàng.
3. **Cho mỗi thực thể một khóa.** Tên không phải là khóa tốt: hai khách có thể trùng tên, và tên có thể được sửa. Hãy dùng một mã riêng, như `ma_khach`.
4. **Xác định quan hệ.** Một khách có nhiều đơn: quan hệ một–nhiều, nên bảng đơn hàng có cột `ma_khach`. Một đơn có nhiều sản phẩm, và một sản phẩm nằm trong nhiều đơn: quan hệ nhiều–nhiều, nên cần thêm một bảng ở giữa, mỗi dòng là một **dòng hàng**.

Kết quả là bốn bảng:

```text
khach_hang (ma_khach, ten_khach, sdt_khach, thanh_pho)
san_pham   (ma_sp, ten_san_pham, gia_niem_yet)
don_hang   (ma_don, ngay_dat, ma_khach)
dong_hang  (ma_don, ma_sp, so_luong, don_gia)
```

Đây chính là hình dạng của database mà bạn đã dùng suốt hai khóa học: `customers`, `products`, `orders` và `order_items`. Giờ số điện thoại của mỗi khách chỉ nằm ở **một** dòng của `khach_hang`: sửa một chỗ là đúng ở mọi nơi. Một sản phẩm có thể tồn tại trong `san_pham` mà không cần đơn hàng nào. Và xóa một đơn hàng không làm mất thông tin về khách hay sản phẩm.

## Bảng phẳng luôn dựng lại được

Tách bảng có làm mất đi sự tiện lợi của bảng một tờ không? Không hề: bất cứ lúc nào cần, bạn có thể dựng lại bảng phẳng bằng `JOIN`. Đây là đơn hàng số 5 của cửa hàng chính, trình bày như một dòng của bảng một tờ:

```sql
SELECT o.order_id, o.order_date, c.full_name, c.phone, c.city,
       p.product_name, oi.unit_price, oi.quantity
FROM order_items oi
JOIN orders o    ON o.order_id = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN products p  ON p.product_id = oi.product_id
WHERE o.order_id = 5
ORDER BY p.product_name;
```

**Kết quả:**

| order_id | order_date | full_name | phone | city | product_name | unit_price | quantity |
|---|---|---|---|---|---|---|---|
| 5 | 2024-03-03 | PHẠM THỊ DUNG  | 0987654321 | Hà Nội | Cáp sạc USB-C | 90 | 3 |
| 5 | 2024-03-03 | PHẠM THỊ DUNG  | 0987654321 | Hà Nội | Sạc nhanh 20W | 250 | 1 |
| 5 | 2024-03-03 | PHẠM THỊ DUNG  | 0987654321 | Hà Nội | Tai nghe Bluetooth Q2 | 650 | 2 |
| 5 | 2024-03-03 | PHẠM THỊ DUNG  | 0987654321 | Hà Nội | Điện thoại Nova 5 | 5990 | 1 |
| 5 | 2024-03-03 | PHẠM THỊ DUNG  | 0987654321 | Hà Nội | Ốp lưng điện thoại | 120 | 2 |

Chiều ngược lại thì không dễ như vậy: từ một bảng một tờ đầy mâu thuẫn, bạn không thể biết chắc số điện thoại nào là đúng. Đó là lý do người ta **lưu** dữ liệu ở dạng đã tách bảng, và chỉ **dựng** bảng phẳng khi cần xem hay báo cáo.

## Câu lệnh được xử lý như thế nào?

Bước đầu tiên khi tách một bảng một tờ là trích ra danh sách của từng thực thể. Thử trích danh sách khách hàng:

```sql
SELECT DISTINCT ten_khach, sdt_khach, thanh_pho
FROM don_hang_phang
ORDER BY ten_khach, sdt_khach;
```

**Bước 1 – FROM don_hang_phang.** Lấy 8 dòng của bảng một tờ.

**Bước 2 – SELECT ten_khach, sdt_khach, thanh_pho.** Chỉ giữ ba cột của thực thể khách hàng. Vẫn còn 8 dòng, nhiều dòng giống hệt nhau.

**Bước 3 – DISTINCT.** Gộp các dòng trùng. Nếu dữ liệu nhất quán, mỗi khách sẽ còn đúng một dòng.

**Bước 4 – ORDER BY.**

**Kết quả:**

| ten_khach | sdt_khach | thanh_pho |
|---|---|---|
| Lê Thu Trang | 0912333444 | Huế |
| Phạm Gia Huy | 0987555666 | Đà Nẵng |
| Trần Minh Khôi | 0901111222 | Hà Nội |
| Trần Minh Khôi | 0909999888 | Hà Nội |

Ba khách nhưng có tới 4 dòng: Trần Minh Khôi xuất hiện hai lần, với hai số điện thoại. Trích xuất thực thể là một cách rất tốt để **phát hiện** dữ liệu mâu thuẫn, và trước khi chuyển sang bảng mới, mâu thuẫn đó phải được giải quyết, chẳng hạn bằng cách hỏi lại khách.

## Khi nào lặp lại là có chủ đích?

Một schema tốt không có nghĩa là **không bao giờ** lặp thông tin. Hãy để ý bảng `dong_hang` ở trên có cột `don_gia`, trong khi `san_pham` đã có `gia_niem_yet`. Đó không phải là dư thừa, mà là hai thông tin khác nhau: `gia_niem_yet` là giá **hiện tại**, còn `don_gia` là giá **tại thời điểm bán**. Trong bảng ví dụ, "Áo thun cotton" được bán với giá 150 ở đơn 1001 và 165 ở đơn 1006: nếu chỉ lưu giá ở bảng sản phẩm, mỗi lần đổi giá sẽ làm sai toàn bộ lịch sử doanh thu.

Cũng có khi người thiết kế **cố ý** lưu một con số có thể tính được, như cột `total_amount` của bảng `orders`, vốn bằng tổng tiền các dòng hàng. Lưu sẵn giúp truy vấn nhanh và đơn giản hơn, nhưng đổi lại, phải có cách đảm bảo hai nơi luôn khớp nhau, như bảng kiểm tra chất lượng dữ liệu ở bài I50. Dư thừa có chủ đích là một lựa chọn có cân nhắc; dư thừa do thiếu thiết kế là một cái bẫy.

> **Bạn có biết?** Quá trình tách bảng để loại bỏ dư thừa có một tên gọi chính thức là **chuẩn hóa** (normalization), với các mức được đánh số như "dạng chuẩn 1", "dạng chuẩn 2", "dạng chuẩn 3". Bạn không cần thuộc định nghĩa của từng mức để thiết kế tốt: chỉ cần tự hỏi "thông tin này thuộc về thực thể nào?" và "nếu nó thay đổi, tôi phải sửa ở bao nhiêu chỗ?".

## Kết luận

Một schema tốt bắt đầu từ việc hiểu dữ liệu mô tả những thứ gì:

- gom mọi thông tin vào một bảng gây ra dư thừa, và dẫn tới ba vấn đề: sửa sót, xóa mất thông tin, không thêm được;
- hãy tách bảng theo thực thể: mỗi loại "thứ" một bảng, mỗi thuộc tính ở đúng thực thể của nó;
- mỗi thực thể cần một khóa riêng; tên thường không phải là khóa tốt;
- quan hệ một–nhiều dùng một cột khóa ở phía "nhiều"; quan hệ nhiều–nhiều cần một bảng ở giữa;
- bảng phẳng luôn dựng lại được bằng `JOIN`, nên hãy lưu dữ liệu ở dạng đã tách;
- lặp lại có chủ đích, như giá tại thời điểm bán, là chấp nhận được khi nó mang một ý nghĩa riêng.

## Quiz

### Câu 1

Trong bảng một tờ, khách hàng đổi số điện thoại nhưng người nhập liệu chỉ sửa ở một trong bốn dòng của khách đó. Đây là vấn đề nào?

- A. Xóa mất thông tin
- B. Sửa sót, khiến dữ liệu tự mâu thuẫn
- C. Không thêm được
- D. Sai kiểu dữ liệu

**Đáp án: B.** Cùng một thông tin được lưu ở nhiều nơi, và các nơi đó không còn khớp nhau.

### Câu 2

Cửa hàng muốn ghi một sản phẩm mới chưa ai mua vào bảng một tờ, nơi mỗi dòng là một dòng của một đơn hàng. Vấn đề gì xảy ra?

- A. Không có vấn đề gì
- B. Không thêm được sản phẩm nếu không có đơn hàng, trừ khi để trống hoặc bịa ra các cột của đơn
- C. Sản phẩm bị xóa ngay sau khi thêm
- D. Bảng tự tách thành hai bảng

**Đáp án: B.** Khi thông tin của nhiều thực thể bị trộn vào một dòng, bạn không thể ghi thông tin của thực thể này mà không có thực thể kia.

### Câu 3

Quan hệ giữa đơn hàng và sản phẩm là nhiều–nhiều. Cách thiết kế nào đúng?

- A. Thêm cột `ma_sp` vào bảng đơn hàng
- B. Thêm cột `ma_don` vào bảng sản phẩm
- C. Tạo một bảng ở giữa, mỗi dòng là một cặp (đơn hàng, sản phẩm), kèm số lượng và đơn giá
- D. Gom hai bảng thành một

**Đáp án: C.** A chỉ cho mỗi đơn một sản phẩm; B chỉ cho mỗi sản phẩm một đơn. Bảng ở giữa, như `order_items`, cho phép cả hai phía có nhiều.

### Câu 4

Vì sao bảng dòng hàng nên lưu `don_gia`, dù bảng sản phẩm đã có giá niêm yết?

- A. Vì đó là dư thừa không cần thiết
- B. Vì giá niêm yết có thể thay đổi, còn đơn giá là giá tại thời điểm bán, cần giữ nguyên để lịch sử doanh thu đúng
- C. Vì bảng sản phẩm không được có cột giá
- D. Vì `JOIN` không lấy được giá từ bảng sản phẩm

**Đáp án: B.** Hai cột mang hai ý nghĩa khác nhau, nên đây là lặp lại có chủ đích.

### Câu 5

Vì sao tên khách hàng không phải là một khóa tốt?

- A. Vì tên quá dài
- B. Vì hai khách có thể trùng tên, và tên có thể được sửa
- C. Vì tên có dấu
- D. Vì `JOIN` không chạy được với cột chuỗi

**Đáp án: B.** Khóa phải xác định duy nhất một dòng và nên ổn định theo thời gian. Một mã riêng, như `customer_id`, đáp ứng được cả hai điều đó.

## Thực hành

### Bài 1. Dữ liệu bị lặp bao nhiêu lần?

Với mỗi khách trong `don_hang_phang`, đếm số **dòng** (`so_dong`) và số **đơn hàng** khác nhau (`so_don`) có tên khách đó: `ten_khach`, `so_dong`, `so_don`. Sắp `so_dong` giảm dần.

Gợi ý: một đơn có nhiều sản phẩm chiếm nhiều dòng.

**Lời giải**

```sql
SELECT ten_khach,
       COUNT(*) AS so_dong,
       COUNT(DISTINCT ma_don) AS so_don
FROM don_hang_phang
GROUP BY ten_khach
ORDER BY so_dong DESC;
```

**Kết quả:**

| ten_khach | so_dong | so_don |
|---|---|---|
| Trần Minh Khôi | 4 | 3 |
| Lê Thu Trang | 3 | 2 |
| Phạm Gia Huy | 1 | 1 |

Thông tin của Trần Minh Khôi được chép 4 lần cho 3 đơn hàng. Trong schema đã tách, con số đó là **1**: một dòng duy nhất trong bảng khách hàng, dù khách có bao nhiêu đơn đi nữa.

### Bài 2. Trích danh sách sản phẩm

Từ `don_hang_phang`, liệt kê mỗi sản phẩm một dòng, kèm đơn giá thấp nhất (`gia_thap_nhat`) và cao nhất (`gia_cao_nhat`) từng xuất hiện: `ten_san_pham`, `gia_thap_nhat`, `gia_cao_nhat`. Sắp theo tên sản phẩm. Sản phẩm nào có hai mức giá? Điều đó nói gì về cách thiết kế bảng?

Gợi ý: nhóm theo tên sản phẩm.

**Lời giải**

```sql
SELECT ten_san_pham,
       MIN(don_gia) AS gia_thap_nhat,
       MAX(don_gia) AS gia_cao_nhat
FROM don_hang_phang
GROUP BY ten_san_pham
ORDER BY ten_san_pham;
```

**Kết quả:**

| ten_san_pham | gia_thap_nhat | gia_cao_nhat |
|---|---|---|
| Mũ lưỡi trai | 90 | 90 |
| Quần kaki | 320 | 320 |
| Tất cổ ngắn | 35 | 35 |
| Áo khoác dù | 480 | 480 |
| Áo thun cotton | 150 | 165 |

"Áo thun cotton" từng được bán với hai mức giá, 150 và 165. Khác với hai số điện thoại của một khách, đây **không** phải là mâu thuẫn: giá đã thay đổi theo thời gian. Khi tách bảng, bảng sản phẩm sẽ giữ giá niêm yết hiện tại, còn bảng dòng hàng giữ giá của từng lần bán. Nhận ra đâu là mâu thuẫn và đâu là lịch sử là một phần quan trọng của việc thiết kế.

### Bài 3. Thiết kế cho một thư viện

Một thư viện nhỏ muốn quản lý: thông tin **sách** (tên sách, tác giả, năm xuất bản), thông tin **độc giả** (họ tên, số điện thoại), và các **lượt mượn**: độc giả nào mượn cuốn sách nào, ngày mượn, ngày trả. Một độc giả có thể mượn nhiều sách; một cuốn sách có thể được mượn nhiều lần bởi nhiều người. Hãy phác thảo schema: những bảng nào, mỗi bảng có những cột nào, khóa là gì.

Gợi ý: đi qua bốn bước của bài. Quan hệ giữa độc giả và sách là gì? Ngày mượn là thuộc tính của sách, của độc giả, hay của một thứ khác?

**Lời giải**

```text
sach      (ma_sach, ten_sach, tac_gia, nam_xuat_ban)
doc_gia   (ma_doc_gia, ho_ten, so_dien_thoai)
luot_muon (ma_luot, ma_sach, ma_doc_gia, ngay_muon, ngay_tra)
```

Quan hệ giữa độc giả và sách là nhiều–nhiều, và bảng ở giữa chính là `luot_muon`. Ngày mượn và ngày trả không thuộc về sách hay độc giả, mà thuộc về **một lần mượn**, nên chúng nằm ở bảng giữa. Bảng `luot_muon` dùng một mã riêng `ma_luot` làm khóa, vì cùng một độc giả có thể mượn cùng một cuốn sách nhiều lần: cặp (`ma_sach`, `ma_doc_gia`) không đủ để phân biệt các lượt mượn. Cột `ngay_tra` để trống (`NULL`) khi sách chưa được trả, và chính `NULL` đó trả lời câu hỏi "những sách nào đang được mượn?". Ở bài A06, bạn sẽ tạo một schema như thế này bằng SQL.
