# Chuỗi liên tiếp và khoảng trống

*3 phút đọc*

Ứng dụng thành viên của cửa hàng có tính năng **điểm danh mỗi ngày**: khách mở ứng dụng và bấm điểm danh để nhận điểm thưởng, và ai điểm danh nhiều ngày liền sẽ nhận thêm quà. Bộ phận marketing hỏi: mỗi khách đã có những **chuỗi** ngày điểm danh liên tiếp nào, chuỗi nào dài nhất, và họ đã bỏ lỡ những ngày nào?

Câu hỏi nghe đơn giản, nhưng mỗi dòng dữ liệu chỉ là một ngày, còn "chuỗi" là một khái niệm trải dài trên nhiều dòng. Bài toán này có một cái tên trong giới làm dữ liệu: **gaps and islands**, những hòn đảo là các chuỗi liên tiếp, và khoảng trống là phần biển ở giữa. Bài này giới thiệu một kỹ thuật ngắn gọn để giải nó, dựa trên `ROW_NUMBER` của bài I39.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE diem_danh (
    ma_khach  INTEGER,
    ngay      DATE,
    PRIMARY KEY (ma_khach, ngay)
);

INSERT INTO diem_danh VALUES
    (1, DATE '2026-01-01'), (1, DATE '2026-01-02'), (1, DATE '2026-01-03'),
    (1, DATE '2026-01-04'), (1, DATE '2026-01-06'), (1, DATE '2026-01-07'),
    (1, DATE '2026-01-10'),
    (4, DATE '2026-01-02'), (4, DATE '2026-01-03'), (4, DATE '2026-01-04'),
    (4, DATE '2026-01-05'), (4, DATE '2026-01-06'),
    (8, DATE '2026-01-01'), (8, DATE '2026-01-03'), (8, DATE '2026-01-05');
```

Ba khách điểm danh trong mười ngày đầu tháng 1 năm 2026. Nhìn bằng mắt, khách 1 có một chuỗi bốn ngày, một chuỗi hai ngày và một ngày lẻ; nhưng với hàng nghìn khách trong cả năm, bạn cần một câu truy vấn.

## Ý tưởng: ngày trừ số thứ tự

![Các ngày 01, 02, 03, 05, 06, 09 tháng 12 với số thứ tự 1 đến 6; ngày trừ số thứ tự ra 0, 0, 0, 1, 1, 3, nên gom được chuỗi 3 ngày, chuỗi 2 ngày và 1 ngày lẻ](images/advanced-45/chuoi-lien-tiep.svg)

Hãy đánh số các ngày điểm danh của mỗi khách theo thứ tự thời gian, rồi lấy **ngày trừ đi số thứ tự**. Trong một chuỗi liên tiếp, ngày tăng 1 và số thứ tự cũng tăng 1, nên hiệu của chúng **không đổi**. Mỗi khi chuỗi bị đứt, ngày nhảy xa hơn số thứ tự, và hiệu nhảy sang một giá trị mới. Hiệu đó trở thành một **mã nhóm**: các ngày cùng mã nhóm thuộc cùng một chuỗi.

## Câu lệnh được xử lý như thế nào?

Hãy làm từng bước với khách 1.

**Bước 1 – Đánh số.** `ROW_NUMBER` đánh số các ngày điểm danh của khách, theo thứ tự ngày:

**Kết quả:**

| ma_khach | ngay | stt |
|---|---|---|
| 1 | 2026-01-01 | 1 |
| 1 | 2026-01-02 | 2 |
| 1 | 2026-01-03 | 3 |
| 1 | 2026-01-04 | 4 |
| 1 | 2026-01-06 | 5 |
| 1 | 2026-01-07 | 6 |
| 1 | 2026-01-10 | 7 |

**Bước 2 – Ngày trừ số thứ tự.** Bốn ngày đầu cho cùng một kết quả, 31/12/2025; hai ngày tiếp theo cho 01/01/2026; ngày cuối cho 03/01/2026. Giá trị của mã nhóm không có ý nghĩa gì, chỉ cần nó giống nhau trong một chuỗi và khác nhau giữa các chuỗi:

**Kết quả:**

| ma_khach | ngay | stt | ma_nhom |
|---|---|---|---|
| 1 | 2026-01-01 | 1 | 2025-12-31 |
| 1 | 2026-01-02 | 2 | 2025-12-31 |
| 1 | 2026-01-03 | 3 | 2025-12-31 |
| 1 | 2026-01-04 | 4 | 2025-12-31 |
| 1 | 2026-01-06 | 5 | 2026-01-01 |
| 1 | 2026-01-07 | 6 | 2026-01-01 |
| 1 | 2026-01-10 | 7 | 2026-01-03 |

**Bước 3 – Gộp theo mã nhóm.** Mỗi nhóm là một chuỗi: ngày nhỏ nhất là ngày bắt đầu, ngày lớn nhất là ngày kết thúc, số dòng là độ dài:

**Kết quả:**

| ma_khach | bat_dau | ket_thuc | so_ngay |
|---|---|---|---|
| 1 | 2026-01-01 | 2026-01-04 | 4 |
| 1 | 2026-01-06 | 2026-01-07 | 2 |
| 1 | 2026-01-10 | 2026-01-10 | 1 |

Ba chuỗi: 4 ngày, 2 ngày, 1 ngày, đúng như nhìn bằng mắt.

## Áp dụng cho mọi khách

Viết thành một câu truy vấn hoàn chỉnh, cho mọi khách cùng lúc nhờ `PARTITION BY ma_khach`:

```sql
WITH danh_so AS (
    SELECT ma_khach, ngay,
           ngay - CAST(ROW_NUMBER() OVER (PARTITION BY ma_khach ORDER BY ngay)
                       AS INTEGER) AS ma_nhom
    FROM diem_danh
)
SELECT ma_khach,
       MIN(ngay) AS bat_dau,
       MAX(ngay) AS ket_thuc,
       COUNT(*) AS so_ngay
FROM danh_so
GROUP BY ma_khach, ma_nhom
ORDER BY ma_khach, bat_dau;
```

**Kết quả:**

| ma_khach | bat_dau | ket_thuc | so_ngay |
|---|---|---|---|
| 1 | 2026-01-01 | 2026-01-04 | 4 |
| 1 | 2026-01-06 | 2026-01-07 | 2 |
| 1 | 2026-01-10 | 2026-01-10 | 1 |
| 4 | 2026-01-02 | 2026-01-06 | 5 |
| 8 | 2026-01-01 | 2026-01-01 | 1 |
| 8 | 2026-01-03 | 2026-01-03 | 1 |
| 8 | 2026-01-05 | 2026-01-05 | 1 |

Khách 4 có một chuỗi trọn vẹn 5 ngày; khách 8 điểm danh cách ngày, nên có ba "chuỗi" chỉ dài một ngày. Kỹ thuật này đòi hỏi mỗi ngày chỉ xuất hiện **một lần** cho mỗi khách, điều mà khóa chính `(ma_khach, ngay)` bảo đảm. Nếu dữ liệu có thể trùng, chẳng hạn bảng đơn hàng với nhiều đơn trong một ngày, hãy lấy `DISTINCT` các ngày trước khi đánh số.

> **Lưu ý.** `ROW_NUMBER` trả về một số nguyên lớn (`BIGINT`), mà môi trường học chỉ cho phép lấy ngày trừ đi một số nguyên thường. `CAST(… AS INTEGER)` giải quyết điều đó. Trên các hệ khác, cách trừ ngày cũng khác: PostgreSQL viết như môi trường học, MySQL viết `DATE_SUB(ngay, INTERVAL stt DAY)`, SQL Server viết `DATEADD(day, -stt, ngay)`.

## Khoảng trống: những ngày bị bỏ lỡ

Mặt kia của các hòn đảo là khoảng trống giữa chúng. `LAG` của bài I41 lấy ngày điểm danh **trước đó** của cùng khách; nếu hai ngày cách nhau hơn 1, giữa chúng là một khoảng trống:

```sql
WITH lien_ke AS (
    SELECT ma_khach, ngay,
           LAG(ngay) OVER (PARTITION BY ma_khach ORDER BY ngay) AS ngay_truoc
    FROM diem_danh
)
SELECT ma_khach,
       ngay_truoc + 1 AS bo_lo_tu,
       ngay - 1 AS bo_lo_den,
       ngay - ngay_truoc - 1 AS so_ngay_bo_lo
FROM lien_ke
WHERE ngay - ngay_truoc > 1 AND ma_khach = 1
ORDER BY bo_lo_tu;
```

**Kết quả:**

| ma_khach | bo_lo_tu | bo_lo_den | so_ngay_bo_lo |
|---|---|---|---|
| 1 | 2026-01-05 | 2026-01-05 | 1 |
| 1 | 2026-01-08 | 2026-01-09 | 2 |

Khách 1 bỏ lỡ ngày 05/01, rồi hai ngày 08/01 và 09/01. Hiệu của hai ngày là số ngày giữa chúng, nên trừ thêm 1 là số ngày bị bỏ lỡ. Dòng đầu tiên của mỗi khách có `ngay_truoc` là `NULL`, và điều kiện `WHERE` tự loại nó, vì phép so sánh với `NULL` là "không biết".

## Kết luận

Bài toán chuỗi liên tiếp và khoảng trống có lời giải ngắn gọn bằng window function:

- đánh số các giá trị theo thứ tự bằng `ROW_NUMBER`, trong từng nhóm với `PARTITION BY`;
- giá trị trừ số thứ tự là hằng số trong một chuỗi liên tiếp, và đổi khi chuỗi bị đứt: dùng nó làm mã nhóm;
- `GROUP BY` mã nhóm cho mỗi chuỗi một dòng: `MIN` là bắt đầu, `MAX` là kết thúc, `COUNT(*)` là độ dài;
- mỗi giá trị chỉ được xuất hiện một lần trong mỗi nhóm; dùng `DISTINCT` nếu cần;
- `LAG` so sánh mỗi dòng với dòng trước, và tìm ra khoảng trống khi hai giá trị liền kề cách nhau quá một bước.

## Quiz

### Câu 1

Vì sao "ngày trừ số thứ tự" không đổi trong một chuỗi ngày liên tiếp?

- A. Vì `ROW_NUMBER` luôn bằng ngày
- B. Vì trong chuỗi, ngày tăng 1 và số thứ tự cũng tăng 1, nên hiệu của chúng giữ nguyên
- C. Vì `GROUP BY` làm cho hiệu không đổi
- D. Vì ngày được làm tròn

**Đáp án: B.** Khi chuỗi đứt, ngày tăng nhiều hơn số thứ tự, và hiệu đổi sang một giá trị mới.

### Câu 2

Một khách điểm danh các ngày 05, 06, 07, 09, 10 của một tháng. Kỹ thuật trong bài cho bao nhiêu chuỗi, và chuỗi dài nhất có mấy ngày?

- A. 1 chuỗi, 5 ngày
- B. 2 chuỗi, chuỗi dài nhất 3 ngày
- C. 3 chuỗi, chuỗi dài nhất 2 ngày
- D. 5 chuỗi, mỗi chuỗi 1 ngày

**Đáp án: B.** Ngày 05–07 là một chuỗi 3 ngày, ngày 09–10 là một chuỗi 2 ngày; ngày 08 là khoảng trống.

### Câu 3

Nếu một khách có **hai** dòng cùng ngày 06, kỹ thuật này sẽ ra sao?

- A. Vẫn đúng như thường
- B. Chuỗi bị cắt sai, vì hai dòng cùng ngày nhận hai số thứ tự khác nhau, làm hiệu thay đổi giữa chuỗi
- C. Câu truy vấn báo lỗi
- D. Dòng trùng tự bị bỏ qua

**Đáp án: B.** Hãy lấy `DISTINCT` các ngày trước khi đánh số, hoặc dùng `DENSE_RANK` thay cho `ROW_NUMBER`.

### Câu 4

Trong câu truy vấn tìm khoảng trống, vì sao dòng điểm danh đầu tiên của mỗi khách không xuất hiện trong kết quả?

- A. Vì `LAG` bỏ qua dòng đầu
- B. Vì `ngay_truoc` của nó là `NULL`, nên điều kiện `ngay - ngay_truoc > 1` là "không biết", và `WHERE` loại dòng đó
- C. Vì `ROW_NUMBER` bắt đầu từ 0
- D. Vì dòng đầu luôn là một khoảng trống

**Đáp án: B.** Đây là logic ba giá trị của bài B10, làm việc đúng như mong muốn.

### Câu 5

Hai ngày điểm danh liền kề là 07/01 và 10/01. Có bao nhiêu ngày bị bỏ lỡ giữa chúng?

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: B.** Ngày 08 và 09: hiệu của hai ngày là 3, trừ 1.

## Thực hành

### Bài 1. Chuỗi dài nhất của mỗi khách

Với mỗi khách trong bảng `diem_danh`, cho biết độ dài chuỗi điểm danh liên tiếp dài nhất, và số chuỗi đã có.

Gợi ý: tính các chuỗi như trong bài trong một CTE, rồi gộp tiếp theo `ma_khach`.

**Lời giải**

```sql
WITH danh_so AS (
    SELECT ma_khach, ngay,
           ngay - CAST(ROW_NUMBER() OVER (PARTITION BY ma_khach ORDER BY ngay)
                       AS INTEGER) AS ma_nhom
    FROM diem_danh
),
chuoi AS (
    SELECT ma_khach, ma_nhom, COUNT(*) AS so_ngay
    FROM danh_so
    GROUP BY ma_khach, ma_nhom
)
SELECT ma_khach,
       MAX(so_ngay) AS chuoi_dai_nhat,
       COUNT(*) AS so_chuoi
FROM chuoi
GROUP BY ma_khach
ORDER BY ma_khach;
```

**Kết quả:**

| ma_khach | chuoi_dai_nhat | so_chuoi |
|---|---|---|
| 1 | 4 | 3 |
| 4 | 5 | 1 |
| 8 | 1 | 3 |

Khách 4 dẫn đầu với chuỗi 5 ngày, khách 1 có chuỗi dài nhất 4 ngày trong 3 chuỗi, và khách 8, dù điểm danh 3 lần, chưa từng có hai ngày liền nhau. Nếu phần quà dành cho chuỗi từ 5 ngày, chỉ khách 4 đủ điều kiện.

### Bài 2. Những giai đoạn liên tục có đơn hàng

Trong 24 tháng của bảng lịch `months`, những tháng nào có ít nhất một đơn hàng? Hãy gom chúng thành các giai đoạn liên tục: mỗi giai đoạn một dòng, với tháng bắt đầu, tháng kết thúc và số tháng.

Gợi ý: tháng không thể "trừ 1" như ngày, nhưng bảng lịch cho bạn số thứ tự của mỗi tháng. Đánh số mọi tháng của bảng lịch, rồi đánh số riêng những tháng có đơn; hiệu của **hai** số thứ tự đóng vai trò mã nhóm.

**Lời giải**

```sql
WITH thang AS (
    SELECT m.month_start,
           ROW_NUMBER() OVER (ORDER BY m.month_start) AS stt_lich,
           COUNT(o.order_id) AS so_don
    FROM months m
    LEFT JOIN orders o
      ON EXTRACT(YEAR FROM o.order_date) = m.year
     AND EXTRACT(MONTH FROM o.order_date) = m.month
    GROUP BY m.month_start
),
co_don AS (
    SELECT month_start,
           stt_lich - ROW_NUMBER() OVER (ORDER BY month_start) AS ma_nhom
    FROM thang
    WHERE so_don > 0
)
SELECT MIN(month_start) AS tu_thang,
       MAX(month_start) AS den_thang,
       COUNT(*) AS so_thang
FROM co_don
GROUP BY ma_nhom
ORDER BY tu_thang;
```

**Kết quả:**

| tu_thang | den_thang | so_thang |
|---|---|---|
| 2024-01-01 | 2024-07-01 | 7 |
| 2024-09-01 | 2025-02-01 | 6 |
| 2025-04-01 | 2025-12-01 | 9 |

Ba giai đoạn: 7 tháng từ 01/2024, 6 tháng từ 09/2024, và 9 tháng từ 04/2025. Hai khoảng trống là tháng 8 năm 2024 và tháng 3 năm 2025. Đây là biến thể "hai số thứ tự" của kỹ thuật: thay vì trừ số thứ tự khỏi một giá trị có thể tính toán như ngày, bạn trừ nó khỏi vị trí của tháng trong bảng lịch. Cách này dùng được với mọi chuỗi có thứ tự, kể cả những chuỗi không phải ngày tháng. Để ý cả cách `ROW_NUMBER` trong CTE `thang` được tính **sau** `GROUP BY`: mỗi tháng là một dòng, nên mỗi tháng nhận đúng một số thứ tự.

### Bài 3. Những ngày bị bỏ lỡ của mọi khách

Liệt kê mọi khoảng trống trong lịch điểm danh của cả ba khách: mỗi khoảng trống một dòng, với ngày bắt đầu, ngày kết thúc và số ngày bị bỏ lỡ. Khách nào bỏ lỡ nhiều ngày nhất, tính trong khoảng từ lần điểm danh đầu tới lần cuối của mình?

Gợi ý: câu truy vấn khoảng trống trong bài, bỏ điều kiện `ma_khach = 1`; rồi gộp theo khách.

**Lời giải**

```sql
WITH lien_ke AS (
    SELECT ma_khach, ngay,
           LAG(ngay) OVER (PARTITION BY ma_khach ORDER BY ngay) AS ngay_truoc
    FROM diem_danh
)
SELECT ma_khach,
       ngay_truoc + 1 AS bo_lo_tu,
       ngay - 1 AS bo_lo_den,
       ngay - ngay_truoc - 1 AS so_ngay_bo_lo
FROM lien_ke
WHERE ngay - ngay_truoc > 1
ORDER BY ma_khach, bo_lo_tu;
```

**Kết quả:**

| ma_khach | bo_lo_tu | bo_lo_den | so_ngay_bo_lo |
|---|---|---|---|
| 1 | 2026-01-05 | 2026-01-05 | 1 |
| 1 | 2026-01-08 | 2026-01-09 | 2 |
| 8 | 2026-01-02 | 2026-01-02 | 1 |
| 8 | 2026-01-04 | 2026-01-04 | 1 |

Bốn khoảng trống: hai của khách 1, tổng cộng 3 ngày, và hai của khách 8, mỗi khoảng một ngày. Khách 1 bỏ lỡ nhiều ngày nhất, nhưng cũng là người có nhiều ngày điểm danh nhất; khách 4 không bỏ lỡ ngày nào. Hai câu truy vấn của bài này luôn đi cùng nhau trong báo cáo: hòn đảo cho biết khách gắn bó thế nào, khoảng trống cho biết khi nào họ bắt đầu rời đi.
