# Thực hành: Phân tích theo tháng

Ở bài B50 của khóa Basic, bạn đã lập bảng doanh thu theo tháng và phát hiện một vấn đề: tháng 8/2024 và tháng 3/2025 không có đơn nào, nên không có nhóm, và biến mất khỏi bảng. Một biểu đồ vẽ từ bảng đó sẽ nối thẳng từ tháng 7 sang tháng 9 như thể không có chuyện gì xảy ra. Giờ bạn đã có đủ công cụ để sửa điều đó.

Ý tưởng là bắt đầu từ bảng lịch `months`, nơi **mọi** tháng đều có mặt, rồi `LEFT JOIN` các đơn hàng vào từng tháng, như cách bạn dựng lưới ở bài I08. Những tháng không có đơn sẽ có các cột đơn hàng là `NULL`, và `COALESCE` sẽ biến chúng thành 0. Trong các bài dưới đây, nhớ rằng mọi điều kiện trên `orders` đều phải nằm ở `ON`, để không làm mất những tháng trống.

## Bài 1. Doanh thu đủ 12 tháng

Lập bảng doanh thu (đơn không bị hủy) của **từng tháng trong năm 2024**, kể cả tháng không có đơn: `month`, số đơn (`so_don`) và doanh thu (`doanh_thu`, là 0 nếu không có đơn). Sắp theo tháng.

Gợi ý: `months LEFT JOIN orders`, ghép mỗi đơn vào tháng chứa ngày đặt của nó. Lọc năm 2024 trên bảng `months`, ở `WHERE`.

**Lời giải**

```sql
SELECT m.month,
       COUNT(o.order_id) AS so_don,
       COALESCE(SUM(o.total_amount), 0) AS doanh_thu
FROM months m
LEFT JOIN orders o
       ON o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
      AND o.status <> 'cancelled'
WHERE m.year = 2024
GROUP BY m.month
ORDER BY m.month;
```

**Kết quả:**

| month | so_don | doanh_thu |
|---|---|---|
| 1 | 2 | 6590 |
| 2 | 2 | 2630 |
| 3 | 1 | 8050 |
| 4 | 1 | 1310 |
| 5 | 2 | 1190 |
| 6 | 1 | 8990 |
| 7 | 1 | 1090 |
| 8 | 0 | 0 |
| 9 | 2 | 2950 |
| 10 | 1 | 1090 |
| 11 | 2 | 7070 |
| 12 | 1 | 990 |

Đủ 12 tháng, và tháng 8 hiện rõ với 0 đơn, 0 đồng. Bài này dùng gần như mọi thứ của hai chương vừa qua: bảng lịch, `LEFT JOIN` với điều kiện trong `ON`, `COUNT` một cột của bảng phải để đếm đúng số 0, và `COALESCE` để biến tổng `NULL` thành 0.

## Bài 2. Tình trạng đơn hàng từng tháng

Với **từng tháng của năm 2025**, đếm số đơn đã giao (`da_giao`), đã hủy (`da_huy`), còn đang mở, tức `pending` hoặc `shipping` (`dang_mo`), và tổng số đơn (`tong`). Sắp theo tháng.

Gợi ý: lần này mọi trạng thái đều được tính, nên điều kiện trạng thái không nằm ở `ON`, mà nằm trong các biểu thức `CASE` của từng cột.

**Lời giải**

```sql
SELECT m.month,
       SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END) AS da_giao,
       SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS da_huy,
       SUM(CASE WHEN o.status IN ('pending', 'shipping') THEN 1 ELSE 0 END) AS dang_mo,
       COUNT(o.order_id) AS tong
FROM months m
LEFT JOIN orders o
       ON o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
WHERE m.year = 2025
GROUP BY m.month
ORDER BY m.month;
```

**Kết quả:**

| month | da_giao | da_huy | dang_mo | tong |
|---|---|---|---|---|
| 1 | 2 | 0 | 0 | 2 |
| 2 | 1 | 0 | 0 | 1 |
| 3 | 0 | 0 | 0 | 0 |
| 4 | 1 | 1 | 0 | 2 |
| 5 | 2 | 0 | 0 | 2 |
| 6 | 1 | 0 | 0 | 1 |
| 7 | 1 | 0 | 0 | 1 |
| 8 | 1 | 0 | 0 | 1 |
| 9 | 1 | 1 | 0 | 2 |
| 10 | 1 | 0 | 0 | 1 |
| 11 | 2 | 0 | 1 | 3 |
| 12 | 0 | 0 | 4 | 4 |

Tháng 3 có mọi cột bằng 0; tháng 12 có 4 đơn, tất cả vẫn đang mở. Với tháng trống, dòng ghép duy nhất có `o.status` là `NULL`, nên mọi `CASE` đều đi tới `ELSE 0`, và các cột tự động bằng 0 mà không cần `COALESCE`.

## Bài 3. Doanh thu trung bình mỗi tháng

Giám đốc hỏi: "Năm 2024, trung bình mỗi tháng cửa hàng có bao nhiêu doanh thu (đơn không bị hủy)?" Tính con số này, và giải thích vì sao bảng doanh thu theo tháng của bài B50 cho ra một đáp án khác.

Làm tròn đến một chữ số thập phân.

Gợi ý: lấy bảng của Bài 1 làm một CTE, rồi tính `AVG` trên cột doanh thu. Thử bỏ `COALESCE` trong CTE và so sánh hai kết quả.

**Câu hỏi về kết quả**

Lấy trung bình từ bảng doanh thu theo tháng của bài B50 cho ra con số lớn hơn. Vì sao?

- A. Vì bảng của B50 tính cả các đơn bị hủy
- B. Vì bảng của B50 không có dòng cho tháng không có đơn, nên chỉ chia cho 11 tháng
- C. Vì `AVG` làm tròn khác nhau

**Đáp án: B.**

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2024
    GROUP BY m.month_start
)
SELECT ROUND(AVG(doanh_thu), 1) AS dt_tb_thang
FROM dt_thang;
```

**Kết quả:**

| dt_tb_thang |
|---|
| 3495.8 |

Khoảng 3496 nghìn đồng mỗi tháng, tức tổng 41950 chia cho **12** tháng. Nếu bỏ `COALESCE`, tháng 8 có doanh thu là `NULL`, `AVG` bỏ qua nó, và bạn nhận được 3813.6, tức 41950 chia cho **11** tháng. Nếu lấy trung bình từ bảng của bài B50, bạn cũng sẽ nhận được 3813.6, vì bảng đó không có dòng nào cho tháng 8. Cả hai con số đều "đúng" về mặt tính toán, nhưng chỉ con số đầu trả lời đúng câu hỏi của giám đốc: một tháng không bán được gì vẫn là một tháng.

## Bài 4. So sánh cùng kỳ năm trước

Với mỗi tháng trong năm (1 đến 12), đặt doanh thu năm 2024 (`dt_2024`) và năm 2025 (`dt_2025`) cạnh nhau, kèm chênh lệch (`chenh_lech`) và tỷ lệ tăng trưởng phần trăm (`tang_truong`, một chữ số thập phân). Chỉ tính đơn không bị hủy; tháng không có doanh thu ghi 0. Sắp theo tháng.

Gợi ý: một CTE nhóm `months LEFT JOIN orders` theo `m.month`, với hai cột `SUM(CASE WHEN m.year = … THEN … ELSE 0 END)`. Tăng trưởng từ một tháng doanh thu bằng 0 là không xác định.

**Lời giải**

```sql
WITH dt AS (
    SELECT m.month AS thang,
           SUM(CASE WHEN m.year = 2024 THEN COALESCE(o.total_amount, 0) ELSE 0 END) AS dt_2024,
           SUM(CASE WHEN m.year = 2025 THEN COALESCE(o.total_amount, 0) ELSE 0 END) AS dt_2025
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month
)
SELECT thang, dt_2024, dt_2025,
       dt_2025 - dt_2024 AS chenh_lech,
       ROUND(100.0 * (dt_2025 - dt_2024) / NULLIF(dt_2024, 0), 1) AS tang_truong
FROM dt
ORDER BY thang;
```

**Kết quả:**

| thang | dt_2024 | dt_2025 | chenh_lech | tang_truong |
|---|---|---|---|---|
| 1 | 6590 | 2190 | -4400 | -66.8 |
| 2 | 2630 | 640 | -1990 | -75.7 |
| 3 | 8050 | 0 | -8050 | -100.0 |
| 4 | 1310 | 1890 | 580 | 44.3 |
| 5 | 1190 | 1580 | 390 | 32.8 |
| 6 | 8990 | 1190 | -7800 | -86.8 |
| 7 | 1090 | 5990 | 4900 | 449.5 |
| 8 | 0 | 470 | 470 | NULL |
| 9 | 2950 | 590 | -2360 | -80.0 |
| 10 | 1090 | 9110 | 8020 | 735.8 |
| 11 | 7070 | 5420 | -1650 | -23.3 |
| 12 | 990 | 7570 | 6580 | 664.6 |

Tháng 3/2025 giảm 100% vì không có đơn nào; tháng 8 có `tang_truong` là `NULL`, vì năm 2024 tháng này không có doanh thu để so sánh. Những tháng cuối năm 2025 tăng rất mạnh, có tháng hơn 700%. Bên trong `SUM`, `COALESCE(o.total_amount, 0)` đảm bảo tháng trống đóng góp 0 thay vì `NULL`. Thực ra `SUM` vốn đã bỏ qua `NULL`, nên kết quả ở đây vẫn giống nhau nếu thiếu nó; nhưng viết rõ ra giúp người đọc hiểu bạn đã nghĩ tới tháng trống.

Những tháng không có dữ liệu cũng là dữ liệu. Bắt đầu từ bảng lịch, giữ mọi tháng bằng `LEFT JOIN`, và quyết định một cách có ý thức khi nào `NULL` nên trở thành 0: đó là nền tảng của mọi báo cáo theo thời gian.
