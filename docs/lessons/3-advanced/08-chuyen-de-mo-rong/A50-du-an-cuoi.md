# Dự án cuối: Chương trình voucher mùa lễ

Đây là bài cuối cùng của khóa học, và cũng là bài duy nhất không dạy thêm điều gì mới. Thay vào đó, bạn sẽ làm một dự án nhỏ nhưng trọn vẹn, đúng như một nhóm kỹ thuật thật vẫn làm, với cả hai nửa của công việc:

- **phía ứng dụng**: thiết kế bảng có ràng buộc, nhập và cập nhật dữ liệu, và viết một transaction có thể thất bại một cách an toàn;
- **phía báo cáo**: một view dùng chung, một báo cáo có dòng tổng, và một chỉ số tính bằng window function.

Bối cảnh: cửa hàng chạy chương trình **voucher mùa lễ** cuối năm 2025. Mỗi voucher giảm một tỷ lệ phần trăm trên tổng tiền của một đơn hàng đang chờ, có hạn dùng, và có số lượt dùng tối đa. Mỗi khách chỉ được dùng mỗi voucher một lần. Bộ phận marketing cần hệ thống ghi nhận việc dùng voucher, và một bảng báo cáo cho biết chương trình đang hiệu quả thế nào.

## Phần 1. Phía ứng dụng

### Bài 1. Thiết kế hai bảng

Tạo hai bảng:

- `voucher`: mã voucher (khóa chính), tỷ lệ giảm từ 1 tới 50 phần trăm, hạn dùng, số lượt tối đa (dương), và số lượt đã dùng (mặc định 0, không âm, không vượt quá số lượt tối đa);
- `voucher_su_dung`: mỗi lần dùng một dòng, gồm mã voucher, mã đơn, mã khách, số tiền được giảm (dương) và ngày dùng; mọi mã đều phải trỏ tới dữ liệu có thật; một voucher chỉ dùng một lần cho mỗi đơn, và một lần cho mỗi khách.

Sau đó, thử thêm một voucher giảm 60% để chắc rằng ràng buộc hoạt động.

Gợi ý: quy tắc "đã dùng không vượt quá tối đa" liên quan đến hai cột, nên là một ràng buộc mức bảng, như ở bài A17. Bảng cha phải được tạo trước bảng con.

**Lời giải**

```sql
CREATE TABLE voucher (
    ma_voucher      VARCHAR PRIMARY KEY,
    phan_tram       INTEGER NOT NULL CHECK (phan_tram BETWEEN 1 AND 50),
    han_dung        DATE NOT NULL,
    so_luot_toi_da  INTEGER NOT NULL CHECK (so_luot_toi_da > 0),
    da_dung         INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT ck_so_luot CHECK (da_dung BETWEEN 0 AND so_luot_toi_da)
);

CREATE TABLE voucher_su_dung (
    ma_voucher    VARCHAR NOT NULL REFERENCES voucher (ma_voucher),
    order_id      INTEGER NOT NULL REFERENCES orders (order_id),
    customer_id   INTEGER NOT NULL REFERENCES customers (customer_id),
    so_tien_giam  INTEGER NOT NULL CHECK (so_tien_giam > 0),
    ngay_dung     DATE NOT NULL,
    PRIMARY KEY (ma_voucher, order_id),
    UNIQUE (ma_voucher, customer_id)
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO voucher (ma_voucher, phan_tram, han_dung, so_luot_toi_da)
VALUES ('SALE60', 60, DATE '2025-12-31', 5);
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "voucher" with expression CHECK((phan_tram BETWEEN 1 AND 50))
```

Khóa chính `(ma_voucher, order_id)` cấm dùng cùng một voucher hai lần cho một đơn; ràng buộc `UNIQUE (ma_voucher, customer_id)` cấm một khách dùng lại voucher ở một đơn khác. Ràng buộc `ck_so_luot` là lớp bảo vệ cuối cùng: dù ứng dụng có lỗi thế nào, số lượt đã dùng không bao giờ vượt quá số lượt cho phép.

### Bài 2. Nhập và cập nhật danh sách voucher

Bộ phận marketing gửi danh sách đầu tiên: `NOEL25` giảm 10%, hạn tới 25/12/2025, tối đa 2 lượt; `VIP15` giảm 15%, hạn tới 31/12/2025, chỉ 1 lượt. Vài ngày sau, họ gửi danh sách cập nhật: `NOEL25` được gia hạn tới 31/12/2025 và nâng lên 3 lượt, đồng thời có thêm `TANNIEN` giảm 5%, hạn tới 31/01/2026, tối đa 100 lượt. Hãy nhập danh sách đầu, rồi áp dụng danh sách cập nhật bằng **một** câu lệnh.

Gợi ý: "thêm nếu chưa có, sửa nếu đã có" là UPSERT của bài A12.

**Lời giải**

```sql
INSERT INTO voucher (ma_voucher, phan_tram, han_dung, so_luot_toi_da)
VALUES ('NOEL25', 10, DATE '2025-12-25', 2),
       ('VIP15', 15, DATE '2025-12-31', 1);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
INSERT INTO voucher (ma_voucher, phan_tram, han_dung, so_luot_toi_da)
VALUES ('NOEL25', 10, DATE '2025-12-31', 3),
       ('TANNIEN', 5, DATE '2026-01-31', 100)
ON CONFLICT (ma_voucher) DO UPDATE
SET han_dung = excluded.han_dung,
    so_luot_toi_da = excluded.so_luot_toi_da;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT ma_voucher, phan_tram, han_dung, so_luot_toi_da, da_dung
FROM voucher
ORDER BY ma_voucher;
```

**Kết quả:**

| ma_voucher | phan_tram | han_dung | so_luot_toi_da | da_dung |
|---|---|---|---|---|
| NOEL25 | 10 | 2025-12-31 | 3 | 0 |
| TANNIEN | 5 | 2026-01-31 | 100 | 0 |
| VIP15 | 15 | 2025-12-31 | 1 | 0 |

`NOEL25` đã được gia hạn và nâng lên 3 lượt, `TANNIEN` được thêm mới, còn `VIP15`, không có trong danh sách cập nhật, giữ nguyên. Câu UPSERT chạy lại bao nhiêu lần cũng cho cùng kết quả, nên bộ phận marketing có thể gửi lại cả danh sách mỗi khi thay đổi mà không sợ tạo bản trùng. Để ý rằng phần `SET` không động tới `da_dung`: cập nhật chương trình không bao giờ được xóa số lượt khách đã dùng.

### Bài 3. Dùng voucher cho một đơn hàng

Khách 4 dùng `NOEL25` cho đơn hàng 36, đang chờ, đặt ngày 18/12/2025, trị giá 660. Viết quy trình dùng voucher thành một transaction gồm ba bước, theo đúng tinh thần của bài A26:

1. tăng số lượt đã dùng của voucher, **chỉ khi** voucher còn lượt và còn hạn vào ngày đặt của đơn;
2. ghi lần dùng vào `voucher_su_dung`, với số tiền giảm tính từ tổng tiền của đơn, làm tròn xuống, chỉ cho đơn đang chờ;
3. trừ số tiền giảm vào tổng tiền của đơn.

Sau mỗi bước, kiểm tra số dòng bị ảnh hưởng; trước khi `COMMIT`, kiểm tra kết quả.

Gợi ý: bước 1 là một cập nhật có điều kiện như ở bài A24, với ngày đặt lấy từ một truy vấn con; bước 2 là một `INSERT … SELECT` nối `orders` với `voucher`; bước 3 lấy số tiền giảm vừa ghi bằng một truy vấn con.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE voucher
SET da_dung = da_dung + 1
WHERE ma_voucher = 'NOEL25'
  AND da_dung < so_luot_toi_da
  AND han_dung >= (SELECT order_date FROM orders WHERE order_id = 36);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO voucher_su_dung (ma_voucher, order_id, customer_id, so_tien_giam, ngay_dung)
SELECT v.ma_voucher, o.order_id, o.customer_id,
       CAST(FLOOR(o.total_amount * v.phan_tram / 100.0) AS INTEGER),
       o.order_date
FROM orders o
JOIN voucher v ON v.ma_voucher = 'NOEL25'
WHERE o.order_id = 36 AND o.status = 'pending';
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE orders
SET total_amount = total_amount - (SELECT so_tien_giam
                                   FROM voucher_su_dung
                                   WHERE ma_voucher = 'NOEL25' AND order_id = 36)
WHERE order_id = 36;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT o.total_amount AS tong_sau_giam, u.so_tien_giam, v.da_dung
FROM orders o
JOIN voucher_su_dung u ON u.order_id = o.order_id
JOIN voucher v ON v.ma_voucher = u.ma_voucher
WHERE o.order_id = 36;
```

**Kết quả:**

| tong_sau_giam | so_tien_giam | da_dung |
|---|---|---|
| 594 | 66 | 1 |

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Mỗi bước ảnh hưởng đúng 1 dòng, đơn 36 giảm 66 còn 594, và `NOEL25` đã dùng 1 trên 3 lượt. Mỗi bước có một người gác: điều kiện của bước 1 chặn voucher hết lượt hay hết hạn; các khóa và `UNIQUE` của bước 2 chặn việc dùng lặp lại; điều kiện `status = 'pending'` chặn đơn đã giao hay đã hủy, nhưng một cách **lặng lẽ**, bằng 0 dòng, nên con số "1 dòng bị ảnh hưởng" sau bước 2 cũng quan trọng như ở bước 1. Hai khách khác dùng voucher theo đúng quy trình này: khách 6 dùng `VIP15` cho đơn 38, và khách 7 dùng `NOEL25` cho đơn 37.

### Bài 4. Khi việc dùng voucher thất bại

Hãy chạy quy trình của Bài 3 cho hai yêu cầu sai, và bảo đảm rằng không yêu cầu nào để lại dấu vết:

- khách 7 muốn dùng thêm `VIP15` cho đơn 37, nhưng voucher này chỉ có 1 lượt và đã được khách 6 dùng;
- một lỗi của website gửi lại yêu cầu dùng `NOEL25` cho đơn 36, đơn đã được giảm giá ở Bài 3.

Sau cả hai, kiểm tra số lượt đã dùng của mọi voucher và số dòng của `voucher_su_dung`.

Gợi ý: yêu cầu thứ nhất dừng ở bước 1 với 0 dòng; yêu cầu thứ hai qua được bước 1 nhưng bị chặn ở bước 2.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE voucher
SET da_dung = da_dung + 1
WHERE ma_voucher = 'VIP15'
  AND da_dung < so_luot_toi_da
  AND han_dung >= (SELECT order_date FROM orders WHERE order_id = 37);
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

`VIP15` đã hết lượt, nên câu cập nhật có điều kiện ảnh hưởng 0 dòng, và ứng dụng hủy transaction ngay, trước khi ghi bất cứ thứ gì. Yêu cầu thứ hai:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE voucher
SET da_dung = da_dung + 1
WHERE ma_voucher = 'NOEL25'
  AND da_dung < so_luot_toi_da
  AND han_dung >= (SELECT order_date FROM orders WHERE order_id = 36);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO voucher_su_dung (ma_voucher, order_id, customer_id, so_tien_giam, ngay_dung)
SELECT v.ma_voucher, o.order_id, o.customer_id,
       CAST(FLOOR(o.total_amount * v.phan_tram / 100.0) AS INTEGER),
       o.order_date
FROM orders o
JOIN voucher v ON v.ma_voucher = 'NOEL25'
WHERE o.order_id = 36 AND o.status = 'pending';
```

**Lỗi**

```text
Constraint Error: Duplicate key "ma_voucher: NOEL25, order_id: 36" violates primary key constraint.
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT v.ma_voucher, v.da_dung, v.so_luot_toi_da,
       (SELECT COUNT(*) FROM voucher_su_dung u
        WHERE u.ma_voucher = v.ma_voucher) AS so_lan_ghi_nhan
FROM voucher v
ORDER BY v.ma_voucher;
```

**Kết quả:**

| ma_voucher | da_dung | so_luot_toi_da | so_lan_ghi_nhan |
|---|---|---|---|
| NOEL25 | 2 | 3 | 2 |
| TANNIEN | 0 | 100 | 0 |
| VIP15 | 1 | 1 | 1 |

Ở yêu cầu thứ hai, bước 1 đã tăng lượt dùng của `NOEL25` lên 3, nhưng khóa chính của `voucher_su_dung` từ chối lần dùng lặp lại, transaction bị hỏng, và `ROLLBACK` trả số lượt về 2. Kết quả cuối cùng là bằng chứng của tính nguyên tử: với mọi voucher, số lượt đã dùng đúng bằng số lần dùng được ghi nhận, `NOEL25` 2 lần, `VIP15` 1 lần, `TANNIEN` chưa lần nào, dù đã có hai yêu cầu thất bại giữa chừng.

## Phần 2. Phía báo cáo

### Bài 5. Một view cho mọi báo cáo về voucher

Tạo view `v_su_dung_voucher`, mỗi dòng một lần dùng voucher, gồm: mã voucher, tỷ lệ giảm, mã đơn, tên khách (đã bỏ khoảng trắng thừa ở hai đầu), ngày dùng, số tiền giảm, tổng tiền sau giảm, và tổng tiền trước giảm. Dùng view để liệt kê các lần dùng theo thứ tự thời gian.

Gợi ý: tổng tiền sau giảm là `total_amount` hiện tại của đơn; tổng tiền trước giảm là tổng đó cộng lại số tiền đã giảm.

**Lời giải**

```sql
CREATE VIEW v_su_dung_voucher AS
SELECT u.ma_voucher,
       v.phan_tram,
       u.order_id,
       TRIM(c.full_name) AS ten_khach,
       u.ngay_dung,
       u.so_tien_giam,
       o.total_amount AS tong_sau_giam,
       o.total_amount + u.so_tien_giam AS tong_truoc_giam
FROM voucher_su_dung u
JOIN voucher v ON v.ma_voucher = u.ma_voucher
JOIN orders o ON o.order_id = u.order_id
JOIN customers c ON c.customer_id = u.customer_id;
```

✓ Lệnh chạy thành công.

```sql
SELECT ma_voucher, order_id, ten_khach, ngay_dung, so_tien_giam,
       tong_truoc_giam, tong_sau_giam
FROM v_su_dung_voucher
ORDER BY ngay_dung;
```

**Kết quả:**

| ma_voucher | order_id | ten_khach | ngay_dung | so_tien_giam | tong_truoc_giam | tong_sau_giam |
|---|---|---|---|---|---|---|
| NOEL25 | 36 | PHẠM THỊ DUNG | 2025-12-18 | 66 | 660 | 594 |
| NOEL25 | 37 | Đỗ Văn Giang | 2025-12-22 | 15 | 150 | 135 |
| VIP15 | 38 | Vũ Thị Em | 2025-12-28 | 115 | 770 | 655 |

Ba lần dùng, tổng cộng 196 được giảm. Mỗi phép tính chỉ có một định nghĩa, nằm trong view; mọi báo cáo phía sau đọc từ đây, như bạn đã làm ở chương Views. Để ý cách tính tổng trước giảm: nó chỉ đúng vì quy trình của Bài 3 luôn trừ đúng số tiền đã ghi, trong cùng một transaction.

### Bài 6. Báo cáo hiệu quả từng voucher

Với **mọi** voucher, kể cả voucher chưa ai dùng, cho biết số lượt đã dùng và tổng tiền đã giảm, kèm một dòng tổng cộng có nhãn `'Tổng cộng'`. Voucher xếp theo mã, dòng tổng ở cuối.

Gợi ý: đi từ `voucher` và `LEFT JOIN` sang view; `ROLLUP` một cột; `GROUPING()` cho nhãn và cho thứ tự.

**Lời giải**

```sql
SELECT CASE WHEN GROUPING(v.ma_voucher) = 1 THEN 'Tổng cộng'
            ELSE v.ma_voucher
       END AS voucher,
       COUNT(s.order_id) AS so_luot,
       COALESCE(SUM(s.so_tien_giam), 0) AS tong_giam
FROM voucher v
LEFT JOIN v_su_dung_voucher s ON s.ma_voucher = v.ma_voucher
GROUP BY ROLLUP (v.ma_voucher)
ORDER BY GROUPING(v.ma_voucher), v.ma_voucher;
```

**Kết quả:**

| voucher | so_luot | tong_giam |
|---|---|---|
| NOEL25 | 2 | 81 |
| TANNIEN | 0 | 0 |
| VIP15 | 1 | 115 |
| Tổng cộng | 3 | 196 |

`NOEL25` được dùng 2 lần với 81 được giảm, `VIP15` 1 lần với 115, và `TANNIEN` chưa lần nào, nhưng vẫn có mặt trong báo cáo nhờ `LEFT JOIN`, với 0 thay vì `NULL` nhờ `COALESCE` và `COUNT(s.order_id)`. Một báo cáo chỉ đi từ view sẽ không bao giờ cho thấy voucher không ai dùng, trong khi đó lại là thông tin bộ phận marketing cần nhất.

### Bài 7. Doanh thu lũy kế của tháng 12

Bộ phận kinh doanh theo dõi doanh thu **lũy kế** trong tháng 12 năm 2025, sau khi đã trừ giảm giá: với mỗi đơn không bị hủy của tháng, tổng tiền của đơn và tổng cộng dồn từ đầu tháng tới đơn đó.

Gợi ý: `SUM(…) OVER (ORDER BY …)` của bài I40; thêm `order_id` vào thứ tự để hai đơn cùng ngày không bị cộng gộp.

**Lời giải**

```sql
SELECT order_id, order_date, total_amount,
       SUM(total_amount) OVER (ORDER BY order_date, order_id) AS luy_ke
FROM orders
WHERE status <> 'cancelled'
  AND order_date >= DATE '2025-12-01' AND order_date < DATE '2026-01-01'
ORDER BY order_date, order_id;
```

**Kết quả:**

| order_id | order_date | total_amount | luy_ke |
|---|---|---|---|
| 35 | 2025-12-05 | 5990 | 5990 |
| 36 | 2025-12-18 | 594 | 6584 |
| 37 | 2025-12-22 | 135 | 6719 |
| 38 | 2025-12-28 | 655 | 7374 |

Tháng 12 khép lại với 7374, đã trừ 196 được giảm qua voucher. Ba đơn cuối là ba đơn dùng voucher, và tổng tiền của chúng đã là tổng sau giảm, vì đó là con số được lưu trong `orders`. Khóa phụ `order_id` trong `ORDER BY` của cửa sổ là thói quen bạn đã gặp ở bài I40: với khung mặc định, những dòng cùng ngày sẽ nhận cùng một giá trị lũy kế.

## Học gì tiếp

Bạn đã đi hết 150 bài: từ câu `SELECT` đầu tiên tới transaction, view, metadata, truy vấn tham số hóa, CTE đệ quy và báo cáo nhiều cấp. Với nền tảng đó, bạn có thể chọn đi sâu theo một trong hai hướng, hoặc cả hai.

**Nếu bạn thích phía ứng dụng**, những chủ đề tiếp theo là:

- **index và tối ưu sâu hơn**: các loại index, cách bộ tối ưu chọn kế hoạch, thống kê dữ liệu, trên một hệ cho ứng dụng như PostgreSQL;
- **đồng thời**: các mức cô lập trong thực tế, khóa, xử lý xung đột và khóa chết khi ứng dụng có nhiều người dùng;
- **ứng dụng gọi database**: thư viện kết nối, truy vấn tham số hóa, quản lý transaction và kết nối trong mã nguồn, các công cụ ORM;
- **thay đổi cấu trúc an toàn**: quản lý phiên bản schema bằng các công cụ migration, thay đổi bảng lớn mà không làm gián đoạn ứng dụng.

**Nếu bạn thích phía phân tích**, những chủ đề tiếp theo là:

- **kho dữ liệu**: các hệ lưu theo cột, mô hình hóa dữ liệu cho phân tích như mô hình hình sao với bảng sự kiện và bảng chiều;
- **công cụ báo cáo**: kết nối các công cụ trực quan hóa với database, biến những câu truy vấn của bạn thành bảng điều khiển;
- **quy trình dữ liệu**: chuyển và biến đổi dữ liệu từ hệ cho ứng dụng sang hệ cho phân tích, kiểm thử chất lượng dữ liệu tự động;
- **phân tích nâng cao**: kết hợp SQL với một ngôn ngữ như Python cho thống kê và mô hình hóa.

Dù chọn hướng nào, ba thói quen của khóa học này vẫn đi theo bạn: đọc tài liệu của chính hệ quản trị mình đang dùng, vì mỗi hệ có những khác biệt riêng; kiểm tra từng bước và đối chiếu các con số; và luôn tự hỏi một câu truy vấn đang làm gì với những dòng không khớp, những giá trị `NULL`, và những lần thất bại giữa chừng. Chúc mừng bạn đã hoàn thành khóa học.
