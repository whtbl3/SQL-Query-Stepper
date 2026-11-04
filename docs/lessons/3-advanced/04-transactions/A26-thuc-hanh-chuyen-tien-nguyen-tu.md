# Thực hành: Chuyển tiền nguyên tử

Cửa hàng ra mắt **ví điện tử** cho khách hàng: khách nạp tiền vào ví để thanh toán, và có thể chuyển tiền cho nhau, chẳng hạn khi trả lại phần tiền mua chung. Không có tính năng nào đòi hỏi sự chính xác tuyệt đối như chuyển tiền: tiền không được tự sinh ra, không được biến mất, và mọi lần chuyển đều phải để lại dấu vết.

Trong bài này, bạn sẽ viết quy trình chuyển tiền dưới dạng một transaction, rồi thử nó với từng trường hợp có thể xảy ra: thành công, không đủ tiền, chuyển tới một ví không tồn tại, và một số tiền âm do lỗi của ứng dụng. Sau mỗi trường hợp, một câu truy vấn kiểm tra số dư sẽ cho biết dữ liệu có còn đúng hay không. Như mọi nơi trong khóa học, tiền được tính bằng nghìn đồng.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE tai_khoan (
    ma_tk   INTEGER PRIMARY KEY,
    chu_tk  VARCHAR NOT NULL,
    so_du   INTEGER NOT NULL CHECK (so_du >= 0)
);

CREATE TABLE lich_su_chuyen (
    ma_gd    INTEGER PRIMARY KEY,
    tu_tk    INTEGER NOT NULL REFERENCES tai_khoan (ma_tk),
    den_tk   INTEGER NOT NULL REFERENCES tai_khoan (ma_tk),
    so_tien  INTEGER NOT NULL CHECK (so_tien > 0),
    ngay     DATE NOT NULL,
    CHECK (tu_tk <> den_tk)
);

INSERT INTO tai_khoan VALUES
    (1, 'Nguyễn Văn An', 5000),
    (2, 'Trần Thị Bình', 1200),
    (3, 'Lê Văn Cường',  300);

CREATE TABLE so_du_ban_dau AS
SELECT ma_tk, so_du FROM tai_khoan;
```

`CHECK (so_du >= 0)` bảo đảm không ví nào bị âm tiền. Bảng `lich_su_chuyen` ghi lại mọi lần chuyển, với các ràng buộc riêng: hai ví phải có thật, số tiền phải dương, và không ai tự chuyển cho chính mình. Bảng `so_du_ban_dau` chụp lại số dư lúc bắt đầu, để đối soát ở bài cuối.

Câu truy vấn kiểm tra mà bạn sẽ chạy sau mỗi bài là:

```sql
SELECT ma_tk, chu_tk, so_du,
       SUM(so_du) OVER () AS tong_he_thong
FROM tai_khoan
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du | tong_he_thong |
|---|---|---|---|
| 1 | Nguyễn Văn An | 5000 | 6500 |
| 2 | Trần Thị Bình | 1200 | 6500 |
| 3 | Lê Văn Cường | 300 | 6500 |

Cột `tong_he_thong` là tổng số tiền trong cả hệ thống, 6500, lặp lại ở mọi dòng nhờ `SUM(…) OVER ()` của bài I38. Chuyển tiền giữa các ví không bao giờ được làm thay đổi con số này.

## Bài 1. Một lần chuyển thành công

Ngày 05/01/2026, Nguyễn Văn An chuyển 700 cho Trần Thị Bình. Trong một transaction, hãy trừ tiền ở ví gửi, cộng tiền ở ví nhận, và ghi giao dịch số 1 vào lịch sử. Kiểm tra số dư trước khi `COMMIT`.

Gợi ý: ba câu lệnh giữa `BEGIN TRANSACTION` và `COMMIT`. Bên trong transaction, câu truy vấn kiểm tra đã thấy được các thay đổi.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE tai_khoan SET so_du = so_du - 700 WHERE ma_tk = 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE tai_khoan SET so_du = so_du + 700 WHERE ma_tk = 2;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO lich_su_chuyen VALUES (1, 1, 2, 700, DATE '2026-01-05');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tk, chu_tk, so_du,
       SUM(so_du) OVER () AS tong_he_thong
FROM tai_khoan
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du | tong_he_thong |
|---|---|---|---|
| 1 | Nguyễn Văn An | 4300 | 6500 |
| 2 | Trần Thị Bình | 1900 | 6500 |
| 3 | Lê Văn Cường | 300 | 6500 |

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

An còn 4300, Bình có 1900, và tổng vẫn là 6500. Cả hai câu `UPDATE` đều ảnh hưởng đúng 1 dòng: một chi tiết nhỏ, nhưng như bạn sẽ thấy ở Bài 3, nó quan trọng không kém việc có lỗi hay không.

## Bài 2. Không đủ tiền

Lê Văn Cường muốn chuyển 500 cho Nguyễn Văn An, nhưng ví chỉ có 300. Viết transaction giống Bài 1 (giao dịch số 2, ngày 06/01/2026), quan sát điều gì xảy ra, kết thúc transaction đúng cách, và kiểm tra rằng không có gì thay đổi: cả số dư lẫn lịch sử.

Gợi ý: câu trừ tiền sẽ vi phạm `CHECK`. Sau lỗi đó, transaction chỉ còn một lối ra.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE tai_khoan SET so_du = so_du - 500 WHERE ma_tk = 3;
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "tai_khoan" with expression CHECK((so_du >= 0))
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT ma_tk, chu_tk, so_du,
       SUM(so_du) OVER () AS tong_he_thong
FROM tai_khoan
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du | tong_he_thong |
|---|---|---|---|
| 1 | Nguyễn Văn An | 4300 | 6500 |
| 2 | Trần Thị Bình | 1900 | 6500 |
| 3 | Lê Văn Cường | 300 | 6500 |

```sql
SELECT COUNT(*) AS so_giao_dich FROM lich_su_chuyen;
```

**Kết quả:**

| so_giao_dich |
|---|
| 1 |

Số dư giống hệt sau Bài 1, và lịch sử vẫn chỉ có một giao dịch. Ở đây, `CHECK` làm hai việc cùng lúc: chặn số dư âm, và làm hỏng transaction để không câu lệnh nào sau đó có thể chạy. Vì câu trừ tiền đứng đầu, lỗi lộ ra trước khi đồng nào được cộng cho An.

## Bài 3. Ví nhận không tồn tại

Trần Thị Bình chuyển 200 vào ví số 7, nhưng hệ thống không có ví nào mang số đó: Bình đã gõ nhầm. Chạy hai câu `UPDATE` của transaction, đọc thật kỹ kết quả của từng câu, rồi quyết định nên `COMMIT` hay `ROLLBACK`.

Gợi ý: không câu lệnh nào báo lỗi. Hãy nhìn vào số dòng bị ảnh hưởng.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE tai_khoan SET so_du = so_du - 200 WHERE ma_tk = 2;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE tai_khoan SET so_du = so_du + 200 WHERE ma_tk = 7;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

Câu thứ hai "thành công" với **0 dòng** bị ảnh hưởng: 200 đã rời ví của Bình nhưng không đến được đâu cả. Nếu `COMMIT` lúc này, số tiền đó biến mất vĩnh viễn. Câu trả lời đúng là:

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT ma_tk, chu_tk, so_du,
       SUM(so_du) OVER () AS tong_he_thong
FROM tai_khoan
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du | tong_he_thong |
|---|---|---|---|
| 1 | Nguyễn Văn An | 4300 | 6500 |
| 2 | Trần Thị Bình | 1900 | 6500 |
| 3 | Lê Văn Cường | 300 | 6500 |

Bình vẫn có 1900, tổng vẫn là 6500. Transaction không tự phát hiện được tình huống này, vì về mặt kỹ thuật không có gì sai: chỉ người viết transaction biết rằng mỗi câu `UPDATE` ở đây **phải** ảnh hưởng đúng 1 dòng. Có một lớp bảo vệ khác: nếu bạn bỏ qua con số 0 và chạy tiếp câu ghi lịch sử, khóa ngoại của `lich_su_chuyen` sẽ từ chối ví số 7 và làm hỏng transaction. Bài tiếp theo sẽ tận dụng điều đó.

## Bài 4. Một số tiền âm, và quy trình chuẩn

Một lỗi trong ứng dụng gửi yêu cầu "An chuyển **-500** cho Bình". Trước hết, hãy chạy transaction theo đúng thứ tự của Bài 1 và xem điều gì xảy ra sau hai câu `UPDATE`. Sau đó, hãy viết lại quy trình chuyển tiền sao cho mọi yêu cầu sai bị chặn **trước khi** tiền di chuyển, và dùng nó cho một lần chuyển hợp lệ: Bình chuyển 400 cho Cường ngày 06/01/2026, giao dịch số 2.

Gợi ý: trừ đi một số âm là cộng thêm. Ràng buộc nào trong bảng `lich_su_chuyen` sẽ chặn yêu cầu này, và nó nên được kiểm tra ở bước nào?

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE tai_khoan SET so_du = so_du - (-500) WHERE ma_tk = 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE tai_khoan SET so_du = so_du + (-500) WHERE ma_tk = 2;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tk, chu_tk, so_du
FROM tai_khoan
WHERE ma_tk IN (1, 2)
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du |
|---|---|---|
| 1 | Nguyễn Văn An | 4800 |
| 2 | Trần Thị Bình | 1400 |

Cả hai câu đều ảnh hưởng 1 dòng, không vi phạm `CHECK` nào, và tổng vẫn là 6500; nhưng tiền đã chảy **ngược** từ Bình sang An. Chỉ khi ghi lịch sử, ràng buộc `so_tien > 0` mới phát hiện ra:

```sql
INSERT INTO lich_su_chuyen VALUES (2, 1, 2, -500, DATE '2026-01-06');
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "lich_su_chuyen" with expression CHECK((so_tien > 0))
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

Lần này lịch sử đã cứu bạn, nhưng chỉ vì nó được ghi trong cùng transaction. Hãy rút ra quy trình chuẩn: **ghi lịch sử trước tiên**. Câu `INSERT` đầu tiên kiểm tra toàn bộ yêu cầu bằng các ràng buộc của `lich_su_chuyen`: hai ví có thật, số tiền dương, hai ví khác nhau. Chỉ khi yêu cầu hợp lệ, tiền mới di chuyển:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO lich_su_chuyen VALUES (2, 2, 3, 400, DATE '2026-01-06');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE tai_khoan SET so_du = so_du - 400 WHERE ma_tk = 2;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE tai_khoan SET so_du = so_du + 400 WHERE ma_tk = 3;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT ma_tk, chu_tk, so_du,
       SUM(so_du) OVER () AS tong_he_thong
FROM tai_khoan
ORDER BY ma_tk;
```

**Kết quả:**

| ma_tk | chu_tk | so_du | tong_he_thong |
|---|---|---|---|
| 1 | Nguyễn Văn An | 4300 | 6500 |
| 2 | Trần Thị Bình | 1500 | 6500 |
| 3 | Lê Văn Cường | 700 | 6500 |

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Bình còn 1500, Cường có 700, tổng vẫn là 6500. Với thứ tự mới, mỗi bước có một người gác riêng:

| Bước | Câu lệnh | Chặn được |
|---|---|---|
| 1 | Ghi lịch sử | ví không tồn tại, số tiền không dương, tự chuyển cho mình |
| 2 | Trừ tiền ví gửi | không đủ số dư (`CHECK`) |
| 3 | Cộng tiền ví nhận | luôn ảnh hưởng đúng 1 dòng, vì bước 1 đã kiểm tra ví nhận |
| 4 | Kiểm tra, rồi `COMMIT` | mọi sai sót còn lại mà bạn nhìn thấy |

Bước 2 cũng có thể viết bằng cập nhật có điều kiện của bài A24, `WHERE ma_tk = 2 AND so_du >= 400`, để ứng dụng nhận được "0 dòng" thay vì một lỗi khi khách không đủ tiền; `CHECK` khi đó là lớp bảo vệ cuối cùng.

## Bài 5. Đối soát

Cuối ngày, bộ phận kế toán đối soát từng ví: số dư ban đầu, cộng tiền nhận, trừ tiền gửi, theo đúng lịch sử, phải bằng số dư hiện tại. Viết câu truy vấn hiển thị, cho mỗi ví: `ma_tk`, `ban_dau`, `bien_dong` (tổng tiền nhận trừ tổng tiền gửi), `hien_tai`, và `khop` cho biết `ban_dau + bien_dong` có bằng `hien_tai` hay không.

Gợi ý: nối `tai_khoan` với `so_du_ban_dau`, rồi `LEFT JOIN` với `lich_su_chuyen` qua điều kiện "ví này là ví gửi **hoặc** ví nhận". Một biểu thức `CASE` cho biết mỗi giao dịch làm số dư tăng hay giảm.

**Lời giải**

```sql
SELECT t.ma_tk,
       b.so_du AS ban_dau,
       COALESCE(SUM(CASE WHEN l.den_tk = t.ma_tk THEN l.so_tien
                         WHEN l.tu_tk = t.ma_tk THEN -l.so_tien
                    END), 0) AS bien_dong,
       t.so_du AS hien_tai,
       b.so_du + COALESCE(SUM(CASE WHEN l.den_tk = t.ma_tk THEN l.so_tien
                                   WHEN l.tu_tk = t.ma_tk THEN -l.so_tien
                              END), 0) = t.so_du AS khop
FROM tai_khoan t
JOIN so_du_ban_dau b ON b.ma_tk = t.ma_tk
LEFT JOIN lich_su_chuyen l ON l.tu_tk = t.ma_tk OR l.den_tk = t.ma_tk
GROUP BY t.ma_tk, b.so_du, t.so_du
ORDER BY t.ma_tk;
```

**Kết quả:**

| ma_tk | ban_dau | bien_dong | hien_tai | khop |
|---|---|---|---|---|
| 1 | 5000 | -700 | 4300 | true |
| 2 | 1200 | 300 | 1500 | true |
| 3 | 300 | 400 | 700 | true |

Cả ba ví đều khớp: mọi đồng tiền đã di chuyển đều có trong lịch sử, và mọi dòng lịch sử đều tương ứng với tiền đã di chuyển. Đó là kết quả trực tiếp của tính nguyên tử: trong năm bài, ba lần chuyển thất bại đã không để lại bất kỳ dấu vết nào, kể cả lần chuyển ngược tiền ở Bài 4. Nếu một ngày cột `khop` hiện `false`, bạn biết chắc rằng đã có một thay đổi nằm ngoài quy trình, và biết ngay ví nào cần điều tra.

Năm bài, một quy trình chuyển tiền có thể tin cậy được: kiểm tra yêu cầu bằng ràng buộc, đặt mọi bước vào một transaction, đọc số dòng bị ảnh hưởng, kiểm tra trước khi `COMMIT`, và đối soát sau đó. Chương tiếp theo chuyển sang một câu hỏi khác: khi dữ liệu lớn dần, làm sao để các câu truy vấn vẫn chạy nhanh.
