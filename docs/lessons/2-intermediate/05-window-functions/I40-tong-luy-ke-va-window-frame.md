# Tổng lũy kế và window frame: ROWS so với RANGE

*5 phút đọc*

Giám đốc tài chính theo dõi một con số mỗi tháng: "Từ đầu năm đến hết tháng này, cửa hàng đã thu được bao nhiêu?" Con số đó gọi là **doanh thu lũy kế**. Tháng 1 là doanh thu của tháng 1; tháng 2 là tháng 1 cộng tháng 2; tháng 3 là ba tháng cộng lại; và cứ thế. Số dư tài khoản ngân hàng, số khách hàng tích lũy, tiến độ hoàn thành chỉ tiêu: rất nhiều con số quan trọng đều là tổng lũy kế.

Ở bài I38, bạn đã thấy một gợi ý: khi có `ORDER BY` trong `OVER`, hàm tổng hợp tính từ dòng đầu đến dòng hiện tại. Bài này đi sâu vào cơ chế đó, gọi là **window frame** (khung cửa sổ), cùng một cái bẫy tinh tế mà nhiều người làm SQL lâu năm vẫn mắc phải.

## Tổng lũy kế

Đây là doanh thu từng tháng của năm 2025 (đơn không bị hủy, đủ 12 tháng nhờ bảng `months`), kèm doanh thu lũy kế:

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.month
)
SELECT month, doanh_thu,
       SUM(doanh_thu) OVER (ORDER BY month_start
                            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS luy_ke
FROM dt_thang
ORDER BY month_start;
```

**Kết quả:**

| month | doanh_thu | luy_ke |
|---|---|---|
| 1 | 2190 | 2190 |
| 2 | 640 | 2830 |
| 3 | 0 | 2830 |
| 4 | 1890 | 4720 |
| 5 | 1580 | 6300 |
| 6 | 1190 | 7490 |
| 7 | 5990 | 13480 |
| 8 | 470 | 13950 |
| 9 | 590 | 14540 |
| 10 | 9110 | 23650 |
| 11 | 5420 | 29070 |
| 12 | 7570 | 36640 |

Cột `luy_ke` tăng dần và dừng ở 36640 vào tháng 12, đúng bằng doanh thu cả năm. Tháng 3 không có doanh thu, nên lũy kế đứng yên. Cụm `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` nói chính xác cửa sổ của mỗi dòng gồm những dòng nào: "mọi dòng từ đầu, đến dòng hiện tại". Cụm này chính là **window frame**.

## Window frame là gì?

Với mỗi dòng, window function tính trên một tập hợp các dòng. Bạn đã biết hai cách thu hẹp tập hợp đó: `PARTITION BY` chọn những dòng **cùng nhóm**, còn `ORDER BY` sắp chúng theo thứ tự. Window frame là bước thứ ba: trong phân vùng đã sắp xếp, chọn **đoạn nào** để tính, tính từ vị trí của dòng hiện tại.

```sql
ROWS BETWEEN điểm_đầu AND điểm_cuối
```

Mỗi điểm có thể là:

- `UNBOUNDED PRECEDING`: dòng đầu tiên của phân vùng;
- `n PRECEDING`: n dòng trước dòng hiện tại;
- `CURRENT ROW`: chính dòng hiện tại;
- `n FOLLOWING`: n dòng sau dòng hiện tại;
- `UNBOUNDED FOLLOWING`: dòng cuối cùng của phân vùng.

Tổng lũy kế dùng frame từ `UNBOUNDED PRECEDING` đến `CURRENT ROW`. Một frame khác rất hay dùng là **trung bình trượt**: trung bình của dòng hiện tại và vài dòng ngay trước nó, giúp làm mượt những biến động thất thường từ tháng này qua tháng khác.

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.month
)
SELECT month, doanh_thu,
       ROUND(AVG(doanh_thu) OVER (ORDER BY month_start
                                  ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS tb_3_thang
FROM dt_thang
ORDER BY month_start;
```

**Kết quả:**

| month | doanh_thu | tb_3_thang |
|---|---|---|
| 1 | 2190 | 2190.0 |
| 2 | 640 | 1415.0 |
| 3 | 0 | 943.0 |
| 4 | 1890 | 843.0 |
| 5 | 1580 | 1157.0 |
| 6 | 1190 | 1553.0 |
| 7 | 5990 | 2920.0 |
| 8 | 470 | 2550.0 |
| 9 | 590 | 2350.0 |
| 10 | 9110 | 3390.0 |
| 11 | 5420 | 5040.0 |
| 12 | 7570 | 7367.0 |

Mỗi dòng lấy trung bình của tháng đó và hai tháng trước. Doanh thu từng tháng nhảy lên xuống thất thường, nhưng cột `tb_3_thang` cho thấy rõ một xu hướng tăng vào cuối năm. Hãy để ý hai dòng đầu: tháng 1 chưa có tháng nào trước nó, nên chỉ lấy trung bình của chính nó; tháng 2 lấy trung bình của hai tháng. Frame chỉ lấy những dòng **có thật**.

## Bẫy: frame mặc định là RANGE

![Bốn dòng tiền 10, 20, 5, 30, hai dòng giữa cùng ngày 02/12. Lũy kế với ROWS: 10, 30, 35, 65. Với RANGE mặc định, hai dòng cùng ngày được tính chung nên đều là 35: 10, 35, 35, 65](images/intermediate-40/khung-rows-range.svg)

Nếu bạn viết `SUM(…) OVER (ORDER BY …)` mà **không** ghi frame, như ở bài I38, hệ thống dùng một frame mặc định. Bạn có thể đoán đó là `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, nhưng không phải. Theo chuẩn SQL, frame mặc định là:

```sql
RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
```

Khác biệt giữa `ROWS` và `RANGE` chỉ lộ ra khi có những dòng **trùng giá trị** sắp xếp. `ROWS` đếm theo **từng dòng**; `RANGE` đếm theo **giá trị**: mọi dòng có cùng giá trị sắp xếp với dòng hiện tại đều được coi là "đến dòng hiện tại". Hãy xem tổng tiền lũy kế của các đơn đặt từ tháng 11/2025, nơi có hai đơn cùng ngày 11/11:

```sql
SELECT order_id, order_date, total_amount,
       SUM(total_amount) OVER (ORDER BY order_date) AS luy_ke_mac_dinh,
       SUM(total_amount) OVER (ORDER BY order_date, order_id
                               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS luy_ke_rows
FROM orders
WHERE order_date >= DATE '2025-11-01'
ORDER BY order_date, order_id;
```

**Kết quả:**

| order_id | order_date | total_amount | luy_ke_mac_dinh | luy_ke_rows |
|---|---|---|---|---|
| 32 | 2025-11-11 | 1940 | 4820 | 1940 |
| 33 | 2025-11-11 | 2880 | 4820 | 4820 |
| 34 | 2025-11-28 | 600 | 5420 | 5420 |
| 35 | 2025-12-05 | 5990 | 11410 | 11410 |
| 36 | 2025-12-18 | 660 | 12070 | 12070 |
| 37 | 2025-12-22 | 150 | 12220 | 12220 |
| 38 | 2025-12-28 | 770 | 12990 | 12990 |

Ở cột `luy_ke_mac_dinh`, đơn 32 và đơn 33 **cùng** có lũy kế 4820: với frame `RANGE`, khi tính cho đơn 32, hệ thống đã cộng luôn cả đơn 33, vì hai đơn có cùng ngày đặt. Ở cột `luy_ke_rows`, lũy kế tăng từng bước 1940 rồi 4820, đúng như một bảng sao kê.

Kết quả nào đúng? Nếu câu hỏi là "đến hết **ngày** 11/11, tổng tiền là bao nhiêu", thì `RANGE` cho đáp án đúng. Nhưng nếu bạn đang làm một bảng sao kê từng giao dịch, thì một dòng mà con số lũy kế đã "nhìn thấy trước" giao dịch tiếp theo là sai. Lời khuyên: **luôn ghi rõ frame** khi tính lũy kế, và khi dùng `ROWS`, hãy thêm một khóa sắp xếp phụ không trùng, như `order_id`, để thứ tự giữa các dòng cùng ngày luôn cố định.

## Câu lệnh được xử lý như thế nào?

Hãy xem kỹ hai đơn cùng ngày trong câu lệnh trên.

**Bước 1 – FROM, WHERE.** Giữ 7 đơn đặt từ ngày 01/11/2025.

**Bước 2 – Sắp xếp trong cửa sổ.** Cả hai cửa sổ sắp theo ngày đặt; cửa sổ thứ hai còn sắp thêm theo `order_id`. Đơn 32 và 33 đứng ở vị trí 1 và 2.

**Bước 3 – Xác định frame cho từng dòng.** Với đơn 32, frame `RANGE` gồm mọi đơn có ngày đặt **không muộn hơn** 11/11, tức cả đơn 32 lẫn đơn 33; frame `ROWS` chỉ gồm những dòng từ đầu đến **đúng vị trí** của đơn 32, tức chỉ mình đơn 32.

**Kết quả:**

| order_id | order_date | total_amount | so_dong_trong_frame_range | so_dong_trong_frame_rows |
|---|---|---|---|---|
| 32 | 2025-11-11 | 1940 | 2 | 1 |
| 33 | 2025-11-11 | 2880 | 2 | 2 |

**Bước 4 – Tính SUM trên frame.** Frame `RANGE` của đơn 32 có hai dòng, nên tổng là 1940 + 2880 = 4820; frame `ROWS` chỉ có một dòng, nên tổng là 1940.

**Bước 5 – SELECT, ORDER BY.**

> **Trên các hệ khác.** Frame mặc định `RANGE` là quy định của chuẩn SQL, nên PostgreSQL, SQL Server, Oracle và MySQL đều cư xử giống môi trường học. Cái bẫy này không phải là "lỗi của một hệ quản trị", mà là một quy tắc chung mà bạn cần nhớ ở mọi nơi.

## Lũy kế theo từng nhóm

Thêm `PARTITION BY`, tổng lũy kế bắt đầu lại từ đầu ở mỗi phân vùng. Với mỗi khách, đây là lần mua thứ mấy, và tổng chi tiêu tính đến lần mua đó là bao nhiêu?

```sql
SELECT customer_id, order_id, order_date, total_amount,
       COUNT(*) OVER (PARTITION BY customer_id ORDER BY order_date, order_id
                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS lan_mua,
       SUM(total_amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id
                               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS chi_tieu_luy_ke
FROM orders
WHERE status <> 'cancelled'
  AND customer_id IN (1, 6)
ORDER BY customer_id, order_date, order_id;
```

**Kết quả:**

| customer_id | order_id | order_date | total_amount | lan_mua | chi_tieu_luy_ke |
|---|---|---|---|---|---|
| 1 | 1 | 2024-01-05 | 480 | 1 | 480 |
| 1 | 4 | 2024-02-14 | 740 | 2 | 1220 |
| 1 | 13 | 2024-09-06 | 840 | 3 | 2060 |
| 1 | 23 | 2025-04-18 | 1890 | 4 | 3950 |
| 1 | 32 | 2025-11-11 | 1940 | 5 | 5890 |
| 6 | 7 | 2024-04-09 | 1310 | 1 | 1310 |
| 6 | 16 | 2024-11-11 | 6240 | 2 | 7550 |
| 6 | 27 | 2025-07-07 | 5990 | 3 | 13540 |
| 6 | 38 | 2025-12-28 | 770 | 4 | 14310 |

Lũy kế của khách 6 bắt đầu lại từ 1310, không cộng tiếp từ khách 1. Với khách 6, chi tiêu vượt mốc 7 triệu ngay từ lần mua thứ hai, một thông tin hữu ích nếu cửa hàng muốn tặng thẻ thành viên khi khách đạt một mốc chi tiêu.

## Kết luận

Window frame cho bạn kiểm soát chính xác những dòng nào tham gia vào phép tính của mỗi dòng:

- `SUM(…) OVER (ORDER BY …)` cho tổng lũy kế; thêm `PARTITION BY` để tính lại từ đầu trong mỗi nhóm;
- frame `ROWS BETWEEN điểm_đầu AND điểm_cuối` chọn một đoạn dòng, tính từ vị trí dòng hiện tại;
- `UNBOUNDED PRECEDING … CURRENT ROW` cho lũy kế; `2 PRECEDING … CURRENT ROW` cho trung bình trượt 3 dòng;
- nếu có `ORDER BY` mà không ghi frame, frame mặc định là `RANGE`, và những dòng trùng giá trị sắp xếp nhận cùng một giá trị lũy kế;
- hãy luôn ghi rõ `ROWS BETWEEN …` khi tính lũy kế, và thêm khóa sắp xếp phụ để thứ tự luôn cố định.

## Quiz

### Câu 1

Ba dòng có giá trị `x` lần lượt là 10, 20, 20 và được sắp theo `x`. `SUM(x) OVER (ORDER BY x)`, không ghi frame, cho ra gì?

- A. 10, 30, 50
- B. 10, 50, 50
- C. 50, 50, 50
- D. 10, 20, 20

**Đáp án: B.** Frame mặc định là `RANGE`: hai dòng có `x = 20` có cùng giá trị sắp xếp, nên cùng được tính "đến dòng hiện tại", và cùng nhận tổng 10 + 20 + 20 = 50.

### Câu 2

Với cùng dữ liệu ở Câu 1, `SUM(x) OVER (ORDER BY x ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` cho ra gì?

- A. 10, 30, 50
- B. 10, 50, 50
- C. 50, 50, 50
- D. 10, 20, 40

**Đáp án: A.** `ROWS` đếm theo từng dòng, nên lũy kế tăng từng bước.

### Câu 3

Frame nào cho **trung bình trượt 3 tháng** (tháng hiện tại và hai tháng trước)?

- A. `ROWS BETWEEN 3 PRECEDING AND CURRENT ROW`
- B. `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`
- C. `ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING`
- D. `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

**Đáp án: B.** Hai dòng trước cộng dòng hiện tại là ba dòng. A lấy bốn dòng; C lấy tháng trước, tháng này và tháng sau; D là lũy kế từ đầu.

### Câu 4

Với frame `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`, dòng **đầu tiên** của phân vùng được tính trên bao nhiêu dòng?

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: B.** Trước dòng đầu tiên không có dòng nào, nên frame chỉ gồm chính nó. Frame không tạo ra những dòng không tồn tại.

### Câu 5

Bạn tính tổng lũy kế theo từng khách. Thành phần nào trong `OVER` khiến lũy kế bắt đầu lại từ đầu với mỗi khách?

- A. `ORDER BY order_date`
- B. `PARTITION BY customer_id`
- C. `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`
- D. `ORDER BY` ở cuối câu lệnh

**Đáp án: B.** `PARTITION BY` chia các dòng thành từng nhóm, và frame `UNBOUNDED PRECEDING` chỉ đi ngược về tới dòng đầu tiên **của phân vùng**.

## Thực hành

### Bài 1. Lũy kế qua hai năm, tính lại mỗi năm

Với mọi tháng của năm 2024 và 2025, hiển thị `year`, `month`, doanh thu tháng (`doanh_thu`, đơn không bị hủy, 0 nếu không có đơn) và doanh thu lũy kế **từ đầu năm đó** (`luy_ke_nam`). Sắp theo tháng.

Gợi ý: dựng doanh thu theo tháng từ bảng `months` trong một CTE, như trong bài, nhưng không lọc năm. Lũy kế cần bắt đầu lại vào tháng 1 của mỗi năm.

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
)
SELECT year, month, doanh_thu,
       SUM(doanh_thu) OVER (PARTITION BY year ORDER BY month_start
                            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS luy_ke_nam
FROM dt_thang
ORDER BY month_start;
```

**Kết quả:**

| year | month | doanh_thu | luy_ke_nam |
|---|---|---|---|
| 2024 | 1 | 6590 | 6590 |
| 2024 | 2 | 2630 | 9220 |
| 2024 | 3 | 8050 | 17270 |
| 2024 | 4 | 1310 | 18580 |
| 2024 | 5 | 1190 | 19770 |
| 2024 | 6 | 8990 | 28760 |
| 2024 | 7 | 1090 | 29850 |
| 2024 | 8 | 0 | 29850 |
| 2024 | 9 | 2950 | 32800 |
| 2024 | 10 | 1090 | 33890 |
| 2024 | 11 | 7070 | 40960 |
| 2024 | 12 | 990 | 41950 |
| 2025 | 1 | 2190 | 2190 |
| 2025 | 2 | 640 | 2830 |

*… và 10 dòng nữa*

Lũy kế của tháng 12/2024 là 41950, và tháng 1/2025 bắt đầu lại từ 2190. Đặt hai năm cạnh nhau, bạn thấy lũy kế của năm 2025 đi sau năm 2024 suốt cả năm; khoảng cách được thu hẹp mạnh trong quý 4, nhưng chưa đủ để vượt lên.

### Bài 2. Tiến độ chỉ tiêu năm 2025

Chỉ tiêu doanh thu năm 2025 là 40000 (nghìn đồng). Với mỗi tháng của năm 2025, hiển thị `month`, doanh thu lũy kế (`luy_ke`) và phần trăm hoàn thành chỉ tiêu (`phan_tram`, một chữ số thập phân). Sắp theo tháng.

Gợi ý: tính lũy kế trong một CTE thứ hai, rồi chia cho 40000 ở câu lệnh chính. Nhớ nhân với `100.0`.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.month
),
luy_ke AS (
    SELECT month_start, month,
           SUM(doanh_thu) OVER (ORDER BY month_start
                                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS luy_ke
    FROM dt_thang
)
SELECT month, luy_ke, ROUND(100.0 * luy_ke / 40000, 1) AS phan_tram
FROM luy_ke
ORDER BY month_start;
```

**Kết quả:**

| month | luy_ke | phan_tram |
|---|---|---|
| 1 | 2190 | 5.5 |
| 2 | 2830 | 7.1 |
| 3 | 2830 | 7.1 |
| 4 | 4720 | 11.8 |
| 5 | 6300 | 15.8 |
| 6 | 7490 | 18.7 |
| 7 | 13480 | 33.7 |
| 8 | 13950 | 34.9 |
| 9 | 14540 | 36.4 |
| 10 | 23650 | 59.1 |
| 11 | 29070 | 72.7 |
| 12 | 36640 | 91.6 |

Đến hết tháng 12, cửa hàng hoàn thành 91,6% chỉ tiêu. Điều đáng chú ý là đến hết tháng 9, con số mới chỉ khoảng 36%: hơn một nửa chỉ tiêu được hoàn thành chỉ trong ba tháng cuối năm. Đây là kiểu thông tin mà bảng lũy kế giúp ban lãnh đạo nhìn thấy sớm.

### Bài 3. Sổ cái tồn kho giả lập

Bộ phận kho muốn xem lượng hàng "Tai nghe Bluetooth Q2" (sản phẩm 8) đã xuất qua từng đơn **không bị hủy**: `order_id`, `order_date`, số lượng của đơn (`quantity`) và tổng số đã xuất tính đến đơn đó (`da_xuat`). Hai đơn cùng ngày được xếp theo `order_id`. Sắp theo ngày, rồi `order_id`.

Gợi ý: nối `order_items` với `orders` để có ngày đặt và trạng thái. Đây là một bảng kiểu sổ cái, nên mỗi dòng phải có lũy kế riêng.

**Lời giải**

```sql
SELECT o.order_id, o.order_date, oi.quantity,
       SUM(oi.quantity) OVER (ORDER BY o.order_date, o.order_id
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS da_xuat
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE oi.product_id = 8
  AND o.status <> 'cancelled'
ORDER BY o.order_date, o.order_id;
```

**Kết quả:**

| order_id | order_date | quantity | da_xuat |
|---|---|---|---|
| 5 | 2024-03-03 | 2 | 2 |
| 9 | 2024-05-28 | 1 | 3 |
| 17 | 2024-11-11 | 1 | 4 |
| 25 | 2025-05-30 | 1 | 5 |
| 32 | 2025-11-11 | 1 | 6 |

Tổng cộng 6 chiếc đã xuất qua 5 đơn, khớp với số liệu bạn đã kiểm tra ở bài I09. Bảng sổ cái là trường hợp điển hình phải dùng `ROWS` thay vì frame mặc định: mỗi dòng là một lần xuất kho, và con số lũy kế của nó không được phép "nhìn thấy trước" những lần xuất sau, kể cả khi chúng diễn ra cùng ngày.
