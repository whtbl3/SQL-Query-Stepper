# Kết hợp các kỹ năng: từ câu hỏi đến câu lệnh

*4 phút đọc*

Trong các bài học, mỗi câu hỏi đều đến kèm một gợi ý ngầm: bài về `LEFT JOIN` thì cần `LEFT JOIN`, bài về window function thì cần window function. Ngoài đời thì không như vậy. Một buổi sáng, trưởng phòng kinh doanh nhắn bạn: "Ở mỗi thành phố, năm 2025 khách nào chi nhiều nhất, và một mình khách đó chiếm bao nhiêu phần trăm doanh thu của thành phố?" Không ai nói với bạn nên dùng `JOIN`, CTE hay `RANK`.

Đây là lúc mọi kỹ năng của khóa học được dùng cùng lúc. Bài này không giới thiệu cú pháp mới nào. Thay vào đó, nó đưa ra một quy trình bốn bước để đi từ một câu hỏi bằng lời đến một câu lệnh đúng, và áp dụng quy trình đó vào chính câu hỏi của trưởng phòng.

## Bước 1: Hiểu câu hỏi

Trước khi viết bất kỳ dòng SQL nào, hãy trả lời hai câu hỏi.

**Mỗi dòng của kết quả là gì?** Đây là câu hỏi quan trọng nhất, và nó có một cái tên: **độ chi tiết** (grain) của kết quả. Ở đây, câu trả lời là "mỗi thành phố một dòng", với các cột: tên thành phố, tên khách chi nhiều nhất, số tiền khách đó chi, doanh thu của thành phố, và tỷ trọng.

**Những chữ nào còn mơ hồ?** "Năm 2025" tính theo ngày đặt hay ngày giao? "Chi" có tính đơn bị hủy không? Đơn đang giao có tính không? Nếu hai khách bằng tiền nhau thì sao? Trong ví dụ này, ta chọn: tính theo ngày đặt, chỉ loại đơn bị hủy, và nếu đồng hạng thì hiện cả hai. Trong công việc thật, những lựa chọn như vậy nên được hỏi lại người yêu cầu, hoặc ít nhất là ghi rõ cùng với kết quả.

## Bước 2: Tìm dữ liệu

Tiếp theo, xác định những bảng cần dùng và đường đi giữa chúng. Tiền nằm ở `orders`, cùng với trạng thái và ngày đặt; thành phố và tên nằm ở `customers`; hai bảng nối với nhau qua `customer_id`. Không cần `order_items`, vì tổng tiền của đơn đã có sẵn ở `orders`, và như bạn đã thấy ở bài I09, nối thêm một bảng không cần thiết chỉ tạo ra nguy cơ nhân dòng.

## Bước 3: Xây từng bước bằng CTE

Đừng cố viết cả câu lệnh một lần. Hãy đi từ độ chi tiết **nhỏ nhất** mà bạn cần, rồi tổng hợp dần lên, mỗi bước một CTE:

1. `chi_tieu`: mỗi khách một dòng, với thành phố và tổng tiền năm 2025;
2. `xep_hang`: vẫn mỗi khách một dòng, thêm hạng của khách trong thành phố và doanh thu của cả thành phố, bằng hai window function;
3. câu lệnh chính: giữ khách hạng 1 và tính tỷ trọng.

```sql
WITH chi_tieu AS (
    SELECT c.customer_id, c.full_name, c.city,
           SUM(o.total_amount) AS tong_tien
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
      AND o.order_date < DATE '2026-01-01'
    GROUP BY c.customer_id, c.full_name, c.city
),
xep_hang AS (
    SELECT customer_id, full_name, city, tong_tien,
           RANK() OVER (PARTITION BY city ORDER BY tong_tien DESC) AS hang,
           SUM(tong_tien) OVER (PARTITION BY city) AS dt_thanh_pho
    FROM chi_tieu
)
SELECT city, full_name, tong_tien, dt_thanh_pho,
       ROUND(100.0 * tong_tien / NULLIF(dt_thanh_pho, 0), 1) AS ty_trong
FROM xep_hang
WHERE hang = 1
ORDER BY dt_thanh_pho DESC;
```

**Kết quả:**

| city | full_name | tong_tien | dt_thanh_pho | ty_trong |
|---|---|---|---|---|
| Đà Nẵng | Ngô Quốc Khánh | 10580 | 11820 | 89.5 |
| Nha Trang | Dương Thị Lan | 6800 | 10870 | 62.6 |
| TP. Hồ Chí Minh | Vũ Thị Em | 6760 | 8070 | 83.8 |
| Hà Nội | Nguyễn Văn An | 3830 | 5730 | 66.8 |
| Hải Phòng | Đỗ Văn Giang | 150 | 150 | 100.0 |

Ở Đà Nẵng, một khách chiếm gần 90% doanh thu năm 2025 của cả thành phố: một rủi ro kinh doanh đáng để trưởng phòng biết. Hãy để ý rằng mỗi CTE chỉ làm **một** việc, và có thể được kiểm tra riêng, như bạn đã học ở bài I26.

## Bước 4: Kiểm tra

Một câu lệnh chạy được chưa chắc đã đúng. Trước khi gửi kết quả đi, hãy kiểm tra ít nhất ba điều.

**Số dòng có hợp lý không?** Có 6 thành phố có khách hàng, nhưng kết quả chỉ có 5. Thành phố nào bị thiếu, và vì sao? Đó là Cần Thơ: hai khách ở đây không có đơn không bị hủy nào trong năm 2025. Kết quả này đúng với định nghĩa đã chọn, nhưng đáng được nêu rõ trong báo cáo, thay vì để người đọc tự thắc mắc.

**Các con số tổng có khớp không?** Doanh thu của 5 thành phố cộng lại phải bằng doanh thu năm 2025 của cả cửa hàng, tức 36640. Hãy kiểm tra bằng cách thay câu lệnh chính bằng một phép cộng trên CTE `chi_tieu`:

```sql
WITH chi_tieu AS (
    SELECT c.customer_id, c.city, SUM(o.total_amount) AS tong_tien
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
      AND o.order_date < DATE '2026-01-01'
    GROUP BY c.customer_id, c.city
)
SELECT COUNT(*) AS so_khach, SUM(tong_tien) AS tong_doanh_thu
FROM chi_tieu;
```

**Kết quả:**

| so_khach | tong_doanh_thu |
|---|---|
| 10 | 36640 |

10 khách, 36640: khớp với doanh thu năm 2025 mà bạn đã tính ở nhiều bài trước. Không có nhân dòng, và không có đơn nào bị bỏ sót.

**Các trường hợp đặc biệt đã được xử lý chưa?** Hải Phòng chỉ có một khách mua hàng, nên khách đó chiếm 100%: đúng, nhưng con số 100% từ một khách với 150 nghìn đồng không có nhiều ý nghĩa. Nếu có hai khách đồng hạng, `RANK` sẽ giữ cả hai, đúng như lựa chọn ở Bước 1. Và `NULLIF` đảm bảo câu lệnh không hỏng nếu một thành phố có doanh thu bằng 0.

## Câu lệnh được xử lý như thế nào?

Hãy theo dõi Đà Nẵng qua từng CTE.

**Bước 1 – CTE chi_tieu.** Đà Nẵng có hai khách có đơn không bị hủy trong năm 2025: khách 9 với 10580, và khách 3 với 1240.

**Kết quả:**

| customer_id | full_name | city | tong_tien |
|---|---|---|---|
| 9 | Ngô Quốc Khánh | Đà Nẵng | 10580 |
| 3 |   Lê Văn Cường | Đà Nẵng | 1240 |

**Bước 2 – CTE xep_hang.** Hai window function cùng dùng phân vùng `city`: `RANK` xếp khách 9 hạng 1 và khách 3 hạng 2; `SUM` đặt doanh thu của cả thành phố, 11820, lên cả hai dòng.

**Kết quả:**

| customer_id | full_name | city | tong_tien | hang | dt_thanh_pho |
|---|---|---|---|---|---|
| 9 | Ngô Quốc Khánh | Đà Nẵng | 10580 | 1 | 11820 |
| 3 |   Lê Văn Cường | Đà Nẵng | 1240 | 2 | 11820 |

**Bước 3 – Câu lệnh chính.** Giữ khách hạng 1, và tính tỷ trọng 10580 / 11820, khoảng 89,5%.

## Danh sách tự kiểm tra

Mỗi khi viết một câu lệnh báo cáo, hãy lướt qua những câu hỏi sau. Mỗi câu ứng với một cái bẫy bạn đã gặp trong khóa học:

| Câu hỏi | Bẫy liên quan |
|---|---|
| Mỗi dòng của kết quả, và của từng bước trung gian, là gì? | Nhân dòng khi nối sang phía "nhiều" (I09) |
| Có cần giữ những dòng không khớp không? | `JOIN` làm mất dòng; điều kiện ở `WHERE` thay vì `ON` (I05) |
| Cột nào có thể là `NULL`? | `NOT IN` gặp `NULL` (I21); `ELSE` hứng cả `NULL` (I31) |
| Có nhóm nào rỗng, có mẫu số nào bằng 0 không? | `SUM` rỗng là `NULL` (I33); chia cho 0 (I33) |
| Có thiếu tháng, thiếu ngày nào không? | `LAG` so với tháng không liền kề (I41) |
| Nếu có đồng hạng thì sao? | Chọn `ROW_NUMBER`, `RANK` hay `DENSE_RANK` (I39) |
| Các con số tổng có khớp với nguồn không? | Kiểm tra chéo bằng một câu lệnh độc lập |

## Kết luận

Một câu lệnh tốt bắt đầu từ trước khi bạn gõ chữ `SELECT` đầu tiên:

- hiểu câu hỏi: xác định mỗi dòng của kết quả là gì, và làm rõ những chữ còn mơ hồ;
- tìm dữ liệu: chọn đúng những bảng cần thiết và đường đi giữa chúng, không nối thừa;
- xây từng bước bằng CTE, đi từ độ chi tiết nhỏ nhất lên dần, mỗi CTE một việc;
- kiểm tra số dòng, đối chiếu các con số tổng với nguồn, và xem lại các trường hợp đặc biệt;
- ghi rõ những lựa chọn bạn đã đưa ra, như cách xử lý đơn hủy hay đồng hạng, cùng với kết quả.

## Quiz

### Câu 1

Câu hỏi "Mỗi tháng của năm 2025, doanh thu theo từng phương thức thanh toán là bao nhiêu?" có độ chi tiết (mỗi dòng của kết quả) là gì, nếu kết quả được trình bày dạng dài, không pivot?

- A. Mỗi đơn hàng một dòng
- B. Mỗi tháng một dòng
- C. Mỗi cặp (tháng, phương thức thanh toán) một dòng
- D. Mỗi phương thức thanh toán một dòng

**Đáp án: C.** Mỗi con số doanh thu ứng với một tháng **và** một phương thức. Nếu trình bày dạng pivot, mỗi tháng sẽ là một dòng, với mỗi phương thức là một cột.

### Câu 2

Bạn cần tổng tiền theo khách hàng. Vì sao **không** nên nối thêm `order_items` "cho đủ thông tin"?

- A. Vì `order_items` không có cột `customer_id`
- B. Vì mỗi đơn sẽ bị lặp lại theo số dòng hàng, làm `SUM(o.total_amount)` bị thổi phồng
- C. Vì câu lệnh sẽ báo lỗi
- D. Vì `JOIN` chỉ dùng được với hai bảng

**Đáp án: B.** Đây là bẫy nhân dòng của bài I09: chỉ nối những bảng thật sự cần cho câu hỏi.

### Câu 3

Báo cáo "khách chi nhiều nhất mỗi thành phố" chỉ có 5 dòng, trong khi có 6 thành phố có khách hàng. Bạn nên làm gì?

- A. Thêm `DISTINCT` cho đủ 6 dòng
- B. Tìm xem thành phố nào bị thiếu và vì sao, rồi nêu rõ điều đó trong báo cáo hoặc điều chỉnh câu lệnh nếu định nghĩa chưa đúng ý
- C. Đổi `RANK` thành `ROW_NUMBER`
- D. Bỏ qua, vì câu lệnh không báo lỗi

**Đáp án: B.** Số dòng bất thường là một tín hiệu cần kiểm tra. Ở đây, Cần Thơ không có đơn hợp lệ nào trong năm 2025: kết quả đúng với định nghĩa, nhưng người đọc cần được biết.

### Câu 4

Cách nào là kiểm tra chéo tốt cho báo cáo doanh thu theo thành phố của năm 2025?

- A. Chạy lại câu lệnh thêm một lần nữa
- B. So sánh tổng doanh thu các thành phố với tổng tiền các đơn không bị hủy của năm 2025, tính bằng một câu lệnh độc lập
- C. Đếm số cột của kết quả
- D. Sắp xếp kết quả theo tên thành phố

**Đáp án: B.** Hai cách tính độc lập cho cùng một con số là cách đơn giản nhất để phát hiện nhân dòng hay dữ liệu bị bỏ sót.

### Câu 5

Trong ví dụ của bài, vì sao CTE `xep_hang` có thể tính cả hạng lẫn doanh thu thành phố mà không cần `GROUP BY`?

- A. Vì window function tính trên một nhóm dòng mà không gộp các dòng lại
- B. Vì `RANK` tự nhóm dữ liệu
- C. Vì CTE không cho phép `GROUP BY`
- D. Vì dữ liệu đã được sắp xếp

**Đáp án: A.** Mỗi khách vẫn là một dòng, và hai window function với `PARTITION BY city` đặt thêm thông tin của thành phố lên từng dòng đó.

## Thực hành

### Bài 1. Nhân viên dẫn đầu mỗi quý

Với mỗi quý của năm 2025, ai là nhân viên có doanh số (tổng tiền các đơn không bị hủy mà họ phụ trách) cao nhất? Nếu đồng hạng, hiện cả hai. Hiển thị `quy`, `full_name`, `doanh_so`; sắp theo quý.

Gợi ý: hãy đi qua bốn bước. Mỗi dòng của kết quả là một quý (có thể nhiều hơn nếu đồng hạng). CTE thứ nhất có độ chi tiết là (quý, nhân viên); CTE thứ hai xếp hạng trong mỗi quý. Đơn online có cần không?

**Lời giải**

```sql
WITH doanh_so AS (
    SELECT EXTRACT(QUARTER FROM o.order_date) AS quy,
           e.employee_id, e.full_name,
           SUM(o.total_amount) AS doanh_so
    FROM orders o
    JOIN employees e ON e.employee_id = o.employee_id
    WHERE o.status <> 'cancelled'
      AND o.order_date >= DATE '2025-01-01'
      AND o.order_date < DATE '2026-01-01'
    GROUP BY EXTRACT(QUARTER FROM o.order_date), e.employee_id, e.full_name
),
xep_hang AS (
    SELECT quy, full_name, doanh_so,
           RANK() OVER (PARTITION BY quy ORDER BY doanh_so DESC) AS hang
    FROM doanh_so
)
SELECT quy, full_name, doanh_so
FROM xep_hang
WHERE hang = 1
ORDER BY quy;
```

**Kết quả:**

| quy | full_name | doanh_so |
|---|---|---|
| 1 | Hoàng Anh Tuấn | 1470 |
| 2 | Đặng Thị Mai | 1890 |
| 3 | Ngô Thị Hương | 5990 |
| 4 | Hoàng Anh Tuấn | 9770 |

Hoàng Anh Tuấn dẫn đầu hai quý, quý 1 và quý 4. `JOIN employees` tự loại các đơn online, đúng ý câu hỏi vì những đơn đó không thuộc về nhân viên nào. `employee_id` được đưa vào `GROUP BY` để hai nhân viên trùng tên, nếu có, không bị gộp làm một.

### Bài 2. Danh mục có tỷ lệ hủy đơn cao nhất

Với mỗi danh mục con, trong số các **đơn hàng** có chứa ít nhất một sản phẩm của danh mục đó, bao nhiêu phần trăm đã bị hủy? Hiển thị `category_name`, số đơn (`so_don`), số đơn bị hủy (`so_huy`) và tỷ lệ (`ty_le_huy`, phần trăm, một chữ số thập phân). Sắp `ty_le_huy` giảm dần, rồi theo `category_name`.

Gợi ý: cẩn thận với độ chi tiết. Một đơn có thể có **hai** sản phẩm cùng một danh mục, và nếu đếm theo dòng hàng, đơn đó sẽ bị đếm hai lần. Hãy tạo một CTE có độ chi tiết là (danh mục, đơn hàng), mỗi cặp đúng một dòng, rồi mới đếm.

**Lời giải**

```sql
WITH don_theo_danh_muc AS (
    SELECT p.category_id, o.order_id, o.status
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    GROUP BY p.category_id, o.order_id, o.status
)
SELECT cat.category_name,
       COUNT(*) AS so_don,
       SUM(CASE WHEN d.status = 'cancelled' THEN 1 ELSE 0 END) AS so_huy,
       ROUND(100.0 * SUM(CASE WHEN d.status = 'cancelled' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*), 0), 1) AS ty_le_huy
FROM don_theo_danh_muc d
JOIN categories cat ON cat.category_id = d.category_id
GROUP BY cat.category_name
ORDER BY ty_le_huy DESC, cat.category_name;
```

**Kết quả:**

| category_name | so_don | so_huy | ty_le_huy |
|---|---|---|---|
| Điện thoại | 8 | 1 | 12.5 |
| Áo | 10 | 1 | 10.0 |
| Nhà bếp | 11 | 1 | 9.1 |
| Phụ kiện điện tử | 11 | 1 | 9.1 |
| Quần | 6 | 0 | 0.0 |

Điện thoại có tỷ lệ hủy cao nhất, 1 trên 8 đơn. `GROUP BY` trong CTE đóng vai trò khử trùng lặp: mỗi cặp (danh mục, đơn) chỉ còn một dòng, dù đơn đó có bao nhiêu sản phẩm thuộc danh mục ấy. Nếu đếm thẳng trên các dòng hàng, danh mục Phụ kiện điện tử sẽ được đếm 20 "đơn" thay vì 11, vì có những đơn mua nhiều phụ kiện cùng lúc.
