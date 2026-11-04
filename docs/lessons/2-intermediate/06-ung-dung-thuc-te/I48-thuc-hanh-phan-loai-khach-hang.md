# Thực hành: Phân loại khách hàng

Đội marketing muốn thôi gửi cùng một thông điệp cho mọi khách hàng. Họ cần chia khách thành các nhóm, mỗi nhóm một cách chăm sóc riêng: khách chi tiêu lớn nhận ưu đãi đặc biệt, khách mới nhận lời chào mừng, khách lâu không quay lại nhận lời nhắc. Để làm được điều đó, trước hết cần một **hồ sơ** cho mỗi khách, rồi mới đến các quy tắc phân nhóm.

Ba con số thường được dùng để mô tả một khách hàng là: khách mua **gần đây** đến mức nào, mua **thường xuyên** đến mức nào, và chi **bao nhiêu** tiền. Cả bài dưới đây xoay quanh ba con số đó. Trong cả bài, chỉ tính những đơn không bị hủy, và lấy ngày 31/12/2025 làm "hôm nay".

## Bài 1. Hồ sơ khách hàng

Với **mọi** khách hàng, hiển thị `customer_id`, `full_name`, số đơn (`so_don`), tổng tiền (`tong_tien`, là 0 nếu chưa mua), ngày mua gần nhất (`lan_mua_cuoi`) và số ngày kể từ lần mua đó đến 31/12/2025 (`so_ngay`). Sắp `tong_tien` giảm dần, rồi theo `customer_id`.

Gợi ý: độ chi tiết là mỗi khách một dòng, kể cả khách chưa mua. Điều kiện về trạng thái đặt ở đâu để không mất ai?

**Lời giải**

```sql
WITH ho_so AS (
    SELECT c.customer_id, c.full_name,
           COUNT(o.order_id) AS so_don,
           COALESCE(SUM(o.total_amount), 0) AS tong_tien,
           MAX(o.order_date) AS lan_mua_cuoi
    FROM customers c
    LEFT JOIN orders o
           ON o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
    GROUP BY c.customer_id, c.full_name
)
SELECT customer_id, full_name, so_don, tong_tien, lan_mua_cuoi,
       DATE_DIFF('day', lan_mua_cuoi, DATE '2025-12-31') AS so_ngay
FROM ho_so
ORDER BY tong_tien DESC, customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | tong_tien | lan_mua_cuoi | so_ngay |
|---|---|---|---|---|---|
| 6 | Vũ Thị Em | 4 | 14310 | 2025-12-28 | 3 |
| 9 | Ngô Quốc Khánh | 2 | 10580 | 2025-10-10 | 82 |
| 4 | PHẠM THỊ DUNG  | 4 | 10570 | 2025-12-18 | 13 |
| 8 | Bùi Thị Hạnh | 3 | 10290 | 2025-08-19 | 134 |
| 10 | Dương Thị Lan | 3 | 8910 | 2025-12-05 | 26 |
| 2 | trần thị bình | 4 | 7870 | 2025-09-02 | 120 |
| 1 | Nguyễn Văn An | 5 | 5890 | 2025-11-11 | 50 |
| 3 |   Lê Văn Cường | 4 | 4220 | 2025-11-28 | 33 |

*… và 7 dòng nữa*

Đủ 15 khách. Bốn khách chưa mua có `so_don` và `tong_tien` bằng 0, nhưng `lan_mua_cuoi` và `so_ngay` vẫn là `NULL`: một khách chưa từng mua thì không có "lần mua gần nhất", và thay `NULL` này bằng một con số nào đó sẽ là sai. Bảng hồ sơ này là nền tảng cho cả ba bài tiếp theo.

## Bài 2. Phân nhóm theo giá trị

Chia khách thành bốn nhóm theo tổng tiền: `'VIP'` từ 9000 trở lên, `'Thân thiết'` từ 4000 đến dưới 9000, `'Thường'` dưới 4000 nhưng đã mua, và `'Chưa mua'`. Với mỗi nhóm, hiển thị số khách (`so_khach`) và tổng tiền của cả nhóm (`tong`). Sắp các nhóm từ giá trị cao xuống thấp.

Gợi ý: dùng lại CTE hồ sơ của Bài 1 (chỉ cần cột tổng tiền), rồi nhóm theo một biểu thức `CASE`. Để sắp đúng thứ tự giá trị, hãy sắp theo tổng tiền nhỏ nhất của mỗi nhóm.

**Lời giải**

```sql
WITH ho_so AS (
    SELECT c.customer_id, COALESCE(SUM(o.total_amount), 0) AS tong_tien
    FROM customers c
    LEFT JOIN orders o
           ON o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
    GROUP BY c.customer_id
)
SELECT CASE
           WHEN tong_tien >= 9000 THEN 'VIP'
           WHEN tong_tien >= 4000 THEN 'Thân thiết'
           WHEN tong_tien > 0 THEN 'Thường'
           ELSE 'Chưa mua'
       END AS nhom,
       COUNT(*) AS so_khach,
       SUM(tong_tien) AS tong
FROM ho_so
GROUP BY CASE
             WHEN tong_tien >= 9000 THEN 'VIP'
             WHEN tong_tien >= 4000 THEN 'Thân thiết'
             WHEN tong_tien > 0 THEN 'Thường'
             ELSE 'Chưa mua'
         END
ORDER BY MIN(tong_tien) DESC;
```

**Kết quả:**

| nhom | so_khach | tong |
|---|---|---|
| VIP | 4 | 45750 |
| Thân thiết | 5 | 30960 |
| Thường | 2 | 1880 |
| Chưa mua | 4 | 0 |

Bốn khách VIP mang lại 45750, gần 60% doanh thu của cả cửa hàng. Nhờ `COALESCE` trong CTE, khách chưa mua có tổng tiền là 0 và rơi đúng vào nhánh `ELSE`; nếu thiếu nó, tổng tiền của họ là `NULL`, mọi điều kiện đều là "không biết", và kết quả vẫn tình cờ đúng, nhưng chỉ vì `ELSE` hứng được `NULL`. Viết `COALESCE` rõ ràng giúp câu lệnh không phụ thuộc vào sự tình cờ đó.

## Bài 3. Phân nhóm theo vòng đời

Chia khách thành bốn nhóm theo thời điểm mua hàng: `'Quay lại'` nếu mua ở cả năm 2024 và 2025; `'Mới'` nếu chỉ mua năm 2025; `'Rời bỏ'` nếu chỉ mua năm 2024; `'Chưa mua'` nếu chưa từng mua. Hiển thị `customer_id`, `full_name`, `vong_doi`, sắp theo `vong_doi`, rồi `customer_id`. Đối chiếu với kết quả của bài I16.

Gợi ý: trong một CTE, đếm số đơn của mỗi khách trong từng năm bằng hai `SUM(CASE …)`, như ở bài I32. Câu lệnh chính gắn nhãn bằng `CASE`; nhánh nào cần đứng đầu?

**Lời giải**

```sql
WITH theo_nam AS (
    SELECT c.customer_id, c.full_name,
           SUM(CASE WHEN o.order_date < DATE '2025-01-01' THEN 1 ELSE 0 END) AS don_2024,
           SUM(CASE WHEN o.order_date >= DATE '2025-01-01' THEN 1 ELSE 0 END) AS don_2025
    FROM customers c
    LEFT JOIN orders o
           ON o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
    GROUP BY c.customer_id, c.full_name
)
SELECT customer_id, full_name,
       CASE
           WHEN don_2024 > 0 AND don_2025 > 0 THEN 'Quay lại'
           WHEN don_2025 > 0 THEN 'Mới'
           WHEN don_2024 > 0 THEN 'Rời bỏ'
           ELSE 'Chưa mua'
       END AS vong_doi
FROM theo_nam
ORDER BY vong_doi, customer_id;
```

**Kết quả:**

| customer_id | full_name | vong_doi |
|---|---|---|
| 11 | Lý Văn Minh | Chưa mua |
| 12 | Trương Thị Ngân | Chưa mua |
| 13 | Hồ Văn Phát | Chưa mua |
| 15 | Lâm Văn Sơn | Chưa mua |
| 9 | Ngô Quốc Khánh | Mới |
| 14 | Kiều Thị Quyên | Mới |
| 1 | Nguyễn Văn An | Quay lại |
| 2 | trần thị bình | Quay lại |

*… và 7 dòng nữa*

8 khách quay lại, 2 khách mới (9 và 14), 1 khách rời bỏ (khách 5) và 4 khách chưa mua: khớp hoàn toàn với những gì bạn tìm được bằng `INTERSECT` và `EXCEPT` ở bài I16. Lần này, cả bốn nhóm nằm trong **một** câu lệnh, và mỗi khách có tên đi kèm. Nhánh "Quay lại" phải đứng đầu, vì một khách quay lại cũng thỏa điều kiện của nhánh "Mới" và nhánh "Rời bỏ".

## Bài 4. Khách giá trị đang có nguy cơ rời đi

Đội marketing đặc biệt lo về những khách **chi tiêu cao** nhưng đã **lâu không quay lại**. Trong số những khách đã từng mua, tìm những người có tổng tiền cao hơn mức trung bình của các khách đã mua, và lần mua gần nhất cách 31/12/2025 hơn 90 ngày. Hiển thị `customer_id`, `full_name`, `tong_tien`, `lan_mua_cuoi`, `so_ngay`; sắp `so_ngay` giảm dần.

Gợi ý: một CTE hồ sơ chỉ gồm khách đã mua; mức trung bình là một truy vấn con trên chính CTE đó. Hai điều kiện ghép bằng `AND`.

**Lời giải**

```sql
WITH ho_so AS (
    SELECT c.customer_id, c.full_name,
           SUM(o.total_amount) AS tong_tien,
           MAX(o.order_date) AS lan_mua_cuoi
    FROM customers c
    JOIN orders o
      ON o.customer_id = c.customer_id
     AND o.status <> 'cancelled'
    GROUP BY c.customer_id, c.full_name
)
SELECT customer_id, full_name, tong_tien, lan_mua_cuoi,
       DATE_DIFF('day', lan_mua_cuoi, DATE '2025-12-31') AS so_ngay
FROM ho_so
WHERE tong_tien > (SELECT AVG(tong_tien) FROM ho_so)
  AND DATE_DIFF('day', lan_mua_cuoi, DATE '2025-12-31') > 90
ORDER BY so_ngay DESC;
```

**Kết quả:**

| customer_id | full_name | tong_tien | lan_mua_cuoi | so_ngay |
|---|---|---|---|---|
| 8 | Bùi Thị Hạnh | 10290 | 2025-08-19 | 134 |
| 2 | trần thị bình | 7870 | 2025-09-02 | 120 |

Hai khách cần được gọi điện ngay: khách 8, một khách hàng VIP, đã hơn bốn tháng không quay lại, và khách 2 cũng đã bốn tháng. Lần này CTE dùng `JOIN` thay cho `LEFT JOIN`, vì câu hỏi chỉ xét những khách đã mua. Nếu giữ cả bốn khách chưa mua với tổng tiền 0, mức trung bình sẽ bị kéo xuống từ khoảng 7145 còn khoảng 5239. Với dữ liệu hiện tại, danh sách tình cờ không đổi, nhưng ngưỡng "giá trị cao" đã thấp hơn hẳn, và chỉ cần một khách chi khoảng 6 triệu lâu không quay lại là danh sách sẽ khác. Hai cách viết chỉ khác nhau một chữ, nhưng trả lời hai câu hỏi khác nhau.

Phân loại khách hàng không đòi hỏi kỹ thuật nào mới: một bảng hồ sơ dựng bằng `LEFT JOIN` và hàm tổng hợp, vài quy tắc viết bằng `CASE`, và sự cẩn thận với `NULL`. Phần khó nhất, và quan trọng nhất, là định nghĩa các nhóm sao cho thật rõ ràng.
