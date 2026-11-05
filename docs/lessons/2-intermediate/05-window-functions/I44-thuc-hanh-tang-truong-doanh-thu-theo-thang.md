# Thực hành: Tăng trưởng doanh thu theo tháng

"Tháng này doanh thu tăng bao nhiêu phần trăm so với tháng trước?" là câu hỏi xuất hiện trong gần như mọi buổi họp kinh doanh. Công thức nghe rất đơn giản: (tháng này − tháng trước) / tháng trước × 100. Nhưng để tính đúng nó bằng SQL, bạn cần ghép ba kỹ năng của hai chương gần đây: bảng lịch để không thiếu tháng nào, `LAG` để lấy doanh thu tháng trước, và `NULLIF` để tránh chia cho 0.

Trong các bài dưới đây, doanh thu là tổng tiền các đơn không bị hủy. Bạn sẽ dùng đi dùng lại CTE `dt_thang`: doanh thu của từng tháng trong hai năm, đủ 24 tháng nhờ bảng `months`.

## Bài 1. Tăng trưởng so với tháng trước

Với mọi tháng từ 01/2024 đến 12/2025, hiển thị `year`, `month`, `doanh_thu`, doanh thu tháng trước (`thang_truoc`) và tỷ lệ tăng trưởng (`tang_truong`, phần trăm, một chữ số thập phân). Sắp theo thời gian.

Gợi ý: CTE thứ nhất là `dt_thang`; CTE thứ hai thêm cột `LAG(doanh_thu)`; câu lệnh chính tính tỷ lệ, với mẫu số được bọc trong `NULLIF`.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.year, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month_start, m.year, m.month
),
co_thang_truoc AS (
    SELECT month_start, year, month, doanh_thu,
           LAG(doanh_thu) OVER (ORDER BY month_start) AS thang_truoc
    FROM dt_thang
)
SELECT year, month, doanh_thu, thang_truoc,
       ROUND(100.0 * (doanh_thu - thang_truoc) / NULLIF(thang_truoc, 0), 1) AS tang_truong
FROM co_thang_truoc
ORDER BY month_start;
```

**Kết quả:**

| year | month | doanh_thu | thang_truoc | tang_truong |
|---|---|---|---|---|
| 2024 | 1 | 6590 | NULL | NULL |
| 2024 | 2 | 2630 | 6590 | -60.1 |
| 2024 | 3 | 8050 | 2630 | 206.1 |
| 2024 | 4 | 1310 | 8050 | -83.7 |
| 2024 | 5 | 1190 | 1310 | -9.2 |
| 2024 | 6 | 8990 | 1190 | 655.5 |
| 2024 | 7 | 1090 | 8990 | -87.9 |
| 2024 | 8 | 0 | 1090 | -100.0 |
| 2024 | 9 | 2950 | 0 | NULL |
| 2024 | 10 | 1090 | 2950 | -63.1 |
| 2024 | 11 | 7070 | 1090 | 548.6 |
| 2024 | 12 | 990 | 7070 | -86.0 |

*… và 12 dòng nữa*

Có ba loại ô `NULL` trong cột `tang_truong`, mỗi loại một lý do. Tháng 1/2024 không có tháng trước trong dữ liệu. Tháng 9/2024 và tháng 4/2025 đứng ngay sau một tháng **không có doanh thu**, nên mẫu số bằng 0, và `NULLIF` biến phép chia thành `NULL` thay vì `inf`. Còn tháng 8/2024 và tháng 3/2025 thì có tăng trưởng hẳn hoi: −100%.

## Bài 2. Tìm lỗi: báo cáo tăng trưởng "đẹp" một cách đáng ngờ

Một đồng nghiệp làm báo cáo tăng trưởng bằng cách nhóm thẳng từ bảng `orders`, không dùng bảng lịch:

```sql
WITH dt AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
),
co_thang_truoc AS (
    SELECT nam, thang, doanh_thu,
           LAG(doanh_thu) OVER (ORDER BY nam, thang) AS thang_truoc
    FROM dt
)
SELECT nam, thang, doanh_thu, thang_truoc,
       ROUND(100.0 * (doanh_thu - thang_truoc) / NULLIF(thang_truoc, 0), 1) AS tang_truong
FROM co_thang_truoc
ORDER BY nam, thang;
```

Theo báo cáo này, tháng 9/2024 tăng 170,6% và tháng 4/2025 tăng 195,3%. Hai con số này sai ở đâu? So sánh với kết quả của Bài 1.

Gợi ý: báo cáo có bao nhiêu dòng? Với dòng của tháng 9/2024, "dòng trước" là tháng nào?

**Câu hỏi về kết quả**

Hai tỷ lệ tăng trưởng đó sai ở đâu?

- A. `LAG` lấy dòng đứng trước; tháng 8/2024 và 3/2025 không có đơn nên không có dòng, và tháng 9 bị so với tháng 7, tháng 4 bị so với tháng 2
- B. Báo cáo tính cả các đơn bị hủy
- C. `SUM` cộng trùng một số đơn hàng

**Đáp án: A.**

**Lời giải**

Báo cáo chỉ có 22 dòng, vì tháng 8/2024 và tháng 3/2025 không có đơn nào nên không có nhóm. `LAG` lấy dòng đứng trước theo thứ tự, nên tháng 9/2024 bị so với **tháng 7/2024**, và tháng 4/2025 bị so với **tháng 2/2025**. Bạn có thể kiểm tra trực tiếp "dòng trước" của hai tháng này:

```sql
WITH dt AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
),
co_dong_truoc AS (
    SELECT nam, thang,
           LAG(thang) OVER (ORDER BY nam, thang) AS thang_cua_dong_truoc
    FROM dt
)
SELECT nam, thang, thang_cua_dong_truoc
FROM co_dong_truoc
WHERE (nam = 2024 AND thang = 9) OR (nam = 2025 AND thang = 4)
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | thang_cua_dong_truoc |
|---|---|---|
| 2024 | 9 | 7 |
| 2025 | 4 | 2 |

Để ý rằng điều kiện chọn hai tháng cần kiểm tra nằm ở câu lệnh chính, **sau** khi `LAG` đã được tính trên đủ 22 dòng. Nếu đặt nó vào `WHERE` của cùng câu lệnh có `LAG`, cửa sổ sẽ chỉ còn hai dòng, và bạn sẽ nhận được một kết quả kiểm tra sai, như bạn đã biết từ bài I41.

Giờ bạn thấy rõ: dòng trước của tháng 9 là tháng 7, dòng trước của tháng 4 là tháng 2. Hai tỷ lệ "tăng trưởng" kia thực ra so sánh hai tháng cách nhau hai tháng. Cách sửa là cách của Bài 1: bắt đầu từ bảng `months`, để mọi tháng đều có một dòng, kể cả tháng có doanh thu bằng 0.

## Bài 3. Tăng trưởng so với cùng kỳ năm trước

So sánh tháng với tháng liền trước dễ bị nhiễu bởi mùa vụ: tháng sau Tết thường giảm, tháng có ngày mua sắm lớn thường tăng. Vì vậy, nhiều báo cáo dùng **tăng trưởng so với cùng kỳ**. Với mỗi tháng của năm 2025, hiển thị `month`, `doanh_thu`, doanh thu cùng tháng năm 2024 (`cung_ky`) và tỷ lệ tăng trưởng (`tang_truong_nam`, phần trăm, một chữ số thập phân). Sắp theo tháng.

Gợi ý: `LAG(doanh_thu, 12)` trên chuỗi 24 tháng. Chỉ lọc năm 2025 **sau** khi đã tính `LAG`.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.year, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month_start, m.year, m.month
),
so_sanh AS (
    SELECT month_start, year, month, doanh_thu,
           LAG(doanh_thu, 12) OVER (ORDER BY month_start) AS cung_ky
    FROM dt_thang
)
SELECT month, doanh_thu, cung_ky,
       ROUND(100.0 * (doanh_thu - cung_ky) / NULLIF(cung_ky, 0), 1) AS tang_truong_nam
FROM so_sanh
WHERE year = 2025
ORDER BY month;
```

**Kết quả:**

| month | doanh_thu | cung_ky | tang_truong_nam |
|---|---|---|---|
| 1 | 2190 | 6590 | -66.8 |
| 2 | 640 | 2630 | -75.7 |
| 3 | 0 | 8050 | -100.0 |
| 4 | 1890 | 1310 | 44.3 |
| 5 | 1580 | 1190 | 32.8 |
| 6 | 1190 | 8990 | -86.8 |
| 7 | 5990 | 1090 | 449.5 |
| 8 | 470 | 0 | NULL |
| 9 | 590 | 2950 | -80.0 |
| 10 | 9110 | 1090 | 735.8 |
| 11 | 5420 | 7070 | -23.3 |
| 12 | 7570 | 990 | 664.6 |

Cùng những con số với bài thực hành I36, nhưng lần này được tính bằng `LAG` thay vì pivot. `LAG(…, 12)` chỉ đúng khi chuỗi tháng **không có lỗ hổng nào**: nếu thiếu một tháng, "12 dòng trước" sẽ không còn là "12 tháng trước". Bảng lịch, một lần nữa, là điều kiện tiên quyết.

## Bài 4. Ba tháng tăng trưởng mạnh nhất

Từ kết quả của Bài 1, tìm ba tháng có tỷ lệ tăng trưởng so với tháng trước cao nhất: `year`, `month`, `thang_truoc`, `doanh_thu`, `tang_truong`, `hang`. Những tháng có tăng trưởng không xác định không được xếp hạng cao. Sắp theo `hang`.

Làm tròn tăng trưởng (`tang_truong`, phần trăm) đến một chữ số thập phân.

Gợi ý: thêm một CTE xếp hạng bằng `RANK() OVER (ORDER BY tang_truong DESC NULLS LAST)`, rồi lọc `hang <= 3`.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.year, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month_start, m.year, m.month
),
co_thang_truoc AS (
    SELECT month_start, year, month, doanh_thu,
           LAG(doanh_thu) OVER (ORDER BY month_start) AS thang_truoc
    FROM dt_thang
),
tang_truong AS (
    SELECT year, month, thang_truoc, doanh_thu,
           ROUND(100.0 * (doanh_thu - thang_truoc) / NULLIF(thang_truoc, 0), 1) AS tang_truong
    FROM co_thang_truoc
),
xep_hang AS (
    SELECT year, month, thang_truoc, doanh_thu, tang_truong,
           RANK() OVER (ORDER BY tang_truong DESC NULLS LAST) AS hang
    FROM tang_truong
)
SELECT year, month, thang_truoc, doanh_thu, tang_truong, hang
FROM xep_hang
WHERE hang <= 3
ORDER BY hang;
```

**Kết quả:**

| year | month | thang_truoc | doanh_thu | tang_truong | hang |
|---|---|---|---|---|---|
| 2025 | 10 | 590 | 9110 | 1444.1 | 1 |
| 2024 | 6 | 1190 | 8990 | 655.5 | 2 |
| 2024 | 11 | 1090 | 7070 | 548.6 | 3 |

Tháng 10/2025 dẫn đầu với mức tăng hơn 1400%. Nhưng hãy nhìn cột `thang_truoc`: cả ba tháng "tăng mạnh nhất" đều đứng sau một tháng doanh thu rất thấp, chỉ khoảng 1 triệu đồng hoặc ít hơn. Tỷ lệ phần trăm rất dễ đánh lừa khi mẫu số nhỏ, nên một báo cáo tăng trưởng tốt luôn hiển thị cả con số tuyệt đối bên cạnh. Câu lệnh có bốn CTE nối tiếp, mỗi CTE một bước: tính doanh thu, lấy tháng trước, tính tỷ lệ, xếp hạng. Đọc từ trên xuống, bạn có thể theo dõi trọn vẹn quá trình.

Bạn đã hoàn thành chương Window functions. Với `OVER`, các hàm xếp hạng, window frame và `LAG`, `LEAD`, bạn có thể trả lời những câu hỏi về thứ hạng, xu hướng và sự thay đổi theo thời gian, những câu hỏi mà trước đây cần đến những câu lệnh phức tạp hơn nhiều.
