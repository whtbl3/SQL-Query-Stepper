# CTE đệ quy và điểm dừng

*5 phút đọc*

Trịnh Bảo Ngọc, kỹ sư kiểm thử, cần trình một đề xuất lên tới giám đốc điều hành, qua từng cấp quản lý. Ai là người quản lý trực tiếp? Ở bài I07, bạn đã trả lời câu hỏi đó bằng một phép tự nối. Người quản lý của người quản lý? Thêm một phép tự nối nữa. Nhưng chuỗi quản lý dài bao nhiêu cấp? Với người này là 3 cấp, với người khác là 1 hay 2, và nếu công ty tổ chức lại, con số đó sẽ thay đổi. Bạn không thể viết trước một số phép nối cố định cho một chuỗi mà không ai biết trước độ dài.

Bài toán này cần một câu truy vấn có thể **tự gọi lại chính nó**, mỗi lần đi thêm một bước, cho tới khi không còn bước nào để đi. Đó là **CTE đệ quy**. Bài này cho bạn thấy cấu trúc của nó, cách nó được thực hiện từng vòng, và điều quan trọng nhất: làm sao để nó dừng.

## Cấu trúc của một CTE đệ quy

![CTE đệ quy sinh dãy số: phần neo cho 1, mỗi vòng thêm n + 1 từ dòng vòng trước: 2, 3, 4, 5; vòng 5 không thêm dòng nào vì WHERE n < 5 nên dừng; kết quả gộp là 1 đến 5](images/advanced-43/cte-de-quy.svg)

Một CTE đệ quy được khai báo bằng `WITH RECURSIVE`, và gồm hai phần nối với nhau bằng `UNION ALL`:

- **phần mỏ neo** (*anchor*): một câu `SELECT` bình thường, tạo ra những dòng khởi đầu;
- **phần đệ quy**: một câu `SELECT` có nhắc tới **chính tên của CTE**, tạo ra những dòng mới từ những dòng vừa có ở vòng trước.

Ví dụ đơn giản nhất là đếm từ 1 tới 5:

```sql
WITH RECURSIVE so AS (
    SELECT 1 AS n
    UNION ALL
    SELECT n + 1 FROM so WHERE n < 5
)
SELECT n FROM so ORDER BY n;
```

**Kết quả:**

| n |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |

Phần mỏ neo tạo ra số 1. Phần đệ quy lấy những dòng của vòng trước và tạo ra `n + 1`, nhưng chỉ khi `n < 5`. Khi `n` đạt tới 5, phần đệ quy không tạo ra dòng nào nữa, và quá trình dừng lại.

## Câu lệnh được xử lý như thế nào?

Giờ là chuỗi quản lý của Trịnh Bảo Ngọc (mã 12). Phần mỏ neo là chính người này; phần đệ quy nối `employees` với dòng của vòng trước để tìm **người quản lý** của dòng đó:

```sql
WITH RECURSIVE chuoi AS (
    SELECT employee_id, full_name, manager_id, 1 AS cap
    FROM employees
    WHERE employee_id = 12
    UNION ALL
    SELECT e.employee_id, e.full_name, e.manager_id, c.cap + 1
    FROM employees e
    JOIN chuoi c ON e.employee_id = c.manager_id
)
SELECT employee_id, full_name, manager_id, cap
FROM chuoi
ORDER BY cap;
```

**Kết quả:**

| employee_id | full_name | manager_id | cap |
|---|---|---|---|
| 12 | Trịnh Bảo Ngọc | 10 | 1 |
| 10 | Đỗ Quang Huy | 3 | 2 |
| 3 | Lê Hoàng Nam | 1 | 3 |
| 1 | Nguyễn Minh Quân | NULL | 4 |

Hệ quản trị thực hiện câu lệnh này theo từng **vòng**. Ở mỗi vòng, phần đệ quy chỉ nhìn thấy những dòng **mới** của vòng ngay trước, không phải toàn bộ kết quả.

**Bước 1 – Phần mỏ neo.** Chạy một lần, tạo ra dòng khởi đầu:

**Kết quả:**

| employee_id | full_name | manager_id | cap |
|---|---|---|---|
| 12 | Trịnh Bảo Ngọc | 10 | 1 |

**Bước 2 – Vòng 1.** Phần đệ quy nối với dòng của Trịnh Bảo Ngọc, có `manager_id` là 10, và tìm ra Đỗ Quang Huy:

**Kết quả:**

| employee_id | full_name | manager_id | cap |
|---|---|---|---|
| 10 | Đỗ Quang Huy | 3 | 2 |

**Bước 3 – Vòng 2 và vòng 3.** Từ Đỗ Quang Huy tìm ra Lê Hoàng Nam, rồi từ Lê Hoàng Nam tìm ra Nguyễn Minh Quân:

**Kết quả:**

| employee_id | full_name | manager_id | cap |
|---|---|---|---|
| 3 | Lê Hoàng Nam | 1 | 3 |
| 1 | Nguyễn Minh Quân | NULL | 4 |

**Bước 4 – Vòng 4: không còn gì để tìm.** Nguyễn Minh Quân có `manager_id` là `NULL`, và không nhân viên nào khớp với `NULL` trong phép nối. Phần đệ quy trả về 0 dòng, nên quá trình dừng lại. Kết quả là mọi dòng của mọi vòng, ghép lại bằng `UNION ALL`: bốn người, bốn cấp.

## Điểm dừng

Một CTE đệ quy dừng lại khi **phần đệ quy không tạo ra dòng mới nào**. Có hai cách điểm dừng thường xuất hiện:

- một **điều kiện** trong phần đệ quy, như `WHERE n < 5`;
- dữ liệu **tự hết**, như khi chuỗi quản lý chạm tới người không có quản lý.

Nếu thiếu cả hai, chẳng hạn bạn quên `WHERE n < 5`, câu truy vấn sẽ tạo ra dòng mới mãi mãi. Một số hệ tự bảo vệ bằng một giới hạn số vòng: MySQL báo lỗi sau 1000 vòng, SQL Server sau 100 vòng, và cả hai cho phép điều chỉnh giới hạn này. Những hệ khác, như PostgreSQL, sẽ chạy cho tới khi bạn hủy câu lệnh hay hết bộ nhớ. Đừng thử điều đó trong môi trường học; thay vào đó, hãy tập thói quen viết điểm dừng **trước tiên**, ngay khi viết phần đệ quy.

## Sinh ra một dãy giá trị

Không phải CTE đệ quy nào cũng đi theo dữ liệu có sẵn. Phần đệ quy có thể chỉ là một phép tính, như ví dụ đếm số ở trên, và đó là cách sinh ra một dãy giá trị mà không cần bảng nào. Chẳng hạn, mọi ngày của tháng 12 năm 2025:

```sql
WITH RECURSIVE ngay AS (
    SELECT DATE '2025-12-01' AS ngay
    UNION ALL
    SELECT ngay + 1 FROM ngay WHERE ngay < DATE '2025-12-31'
)
SELECT COUNT(*) AS so_ngay, MIN(ngay) AS ngay_dau, MAX(ngay) AS ngay_cuoi
FROM ngay;
```

**Kết quả:**

| so_ngay | ngay_dau | ngay_cuoi |
|---|---|---|
| 31 | 2025-12-01 | 2025-12-31 |

Một ngày cộng 1 là ngày hôm sau, và điều kiện `ngay < DATE '2025-12-31'` dừng dãy ở ngày cuối tháng. Một dãy ngày như vậy đóng vai trò của bảng lịch `months` ở bài I36, nhưng ở mức từng ngày, và bạn sẽ dùng nó ở Bài 1.

## Dữ liệu có chu trình

Điểm dừng "dữ liệu tự hết" chỉ đúng khi dữ liệu không có **chu trình**: không có cách nào đi một vòng rồi quay về chỗ cũ. Một chuỗi quản lý không bao giờ nên có chu trình, nhưng một mạng đường vận chuyển giữa các kho thì hoàn toàn có thể:

```sql
CREATE TABLE duong_di (tu VARCHAR, den VARCHAR);

INSERT INTO duong_di VALUES ('A', 'B'), ('B', 'C'), ('C', 'A'), ('C', 'D');
```

Từ kho A có thể tới những kho nào? A tới B, B tới C, C tới D, nhưng C cũng quay về A, và từ A lại tới B… Với `UNION ALL`, các vòng lặp sẽ không bao giờ dừng. Hãy thêm một cột đếm số bước và giới hạn nó ở 6, để thấy điều gì xảy ra:

```sql
WITH RECURSIVE den_duoc AS (
    SELECT 'A' AS kho, 0 AS buoc
    UNION ALL
    SELECT d.den, x.buoc + 1
    FROM duong_di d
    JOIN den_duoc x ON d.tu = x.kho
    WHERE x.buoc < 6
)
SELECT kho, buoc FROM den_duoc ORDER BY buoc, kho;
```

**Kết quả:**

| kho | buoc |
|---|---|
| A | 0 |
| B | 1 |
| C | 2 |
| A | 3 |
| D | 3 |
| B | 4 |
| C | 5 |
| A | 6 |
| D | 6 |

Các kho A, B, C, D cứ lặp lại theo chu kỳ; chỉ giới hạn số bước mới dừng được câu truy vấn. Giới hạn độ sâu là một tấm lưới an toàn nên có với mọi dữ liệu mà bạn không chắc là không có chu trình.

Có một cách khác, khi bạn chỉ cần biết **những kho nào** tới được: dùng `UNION` thay cho `UNION ALL`, và không giữ cột số bước. Với `UNION`, những dòng đã có trong kết quả bị loại khỏi vòng tiếp theo, nên khi mọi kho tới được đều đã được tìm thấy, phần đệ quy không còn dòng mới, và câu truy vấn tự dừng:

```sql
WITH RECURSIVE den_duoc AS (
    SELECT 'A' AS kho
    UNION
    SELECT d.den
    FROM duong_di d
    JOIN den_duoc x ON d.tu = x.kho
)
SELECT kho FROM den_duoc ORDER BY kho;
```

**Kết quả:**

| kho |
|---|
| A |
| B |
| C |
| D |

Bốn kho, mỗi kho một lần. Lưu ý rằng mẹo này chỉ hoạt động khi các dòng thật sự trùng nhau: nếu bạn giữ lại cột `buoc`, mỗi lần quay lại A sẽ là một dòng **mới** (A, 3), (A, 6)…, và `UNION` không còn chặn được vòng lặp.

> **Trên các hệ khác.** PostgreSQL, MySQL 8 và SQLite viết `WITH RECURSIVE` như môi trường học; SQL Server và Oracle chỉ viết `WITH`, không có từ khóa `RECURSIVE`, và nhận ra phần đệ quy qua việc CTE nhắc tới chính nó. Phép cộng ngày cũng khác nhau: `ngay + 1` chạy được trên PostgreSQL và môi trường học, còn MySQL viết `DATE_ADD(ngay, INTERVAL 1 DAY)`, SQL Server viết `DATEADD(day, 1, ngay)`. Một số hệ, như PostgreSQL 14 trở lên, còn có cú pháp `CYCLE` chuyên để phát hiện chu trình.

## Kết luận

CTE đệ quy giải quyết những bài toán có độ sâu không biết trước:

- `WITH RECURSIVE tên AS (phần mỏ neo UNION ALL phần đệ quy)`; phần đệ quy nhắc tới chính tên của CTE;
- phần mỏ neo chạy một lần; phần đệ quy chạy theo từng vòng, mỗi vòng chỉ nhìn thấy những dòng mới của vòng trước;
- quá trình dừng khi phần đệ quy không tạo ra dòng mới: nhờ một điều kiện, hoặc vì dữ liệu tự hết;
- luôn viết điểm dừng trước tiên; khi dữ liệu có thể có chu trình, hãy giới hạn độ sâu;
- `UNION` thay cho `UNION ALL` chặn được chu trình khi các dòng lặp lại là trùng nhau hoàn toàn;
- CTE đệ quy cũng sinh được dãy giá trị, như mọi ngày trong một tháng.

## Quiz

### Câu 1

Trong một CTE đệ quy, phần mỏ neo chạy bao nhiêu lần?

- A. Một lần, ở đầu
- B. Mỗi vòng một lần
- C. Hai lần
- D. Cho tới khi phần đệ quy dừng

**Đáp án: A.** Phần mỏ neo tạo ra những dòng khởi đầu; mọi vòng sau đó chỉ chạy phần đệ quy.

### Câu 2

Câu truy vấn sau trả về bao nhiêu dòng?

```sql
WITH RECURSIVE so AS (
    SELECT 1 AS n
    UNION ALL
    SELECT n + 2 FROM so WHERE n < 10
)
SELECT n FROM so;
```

- A. 5
- B. 6
- C. 10
- D. Không dừng

**Đáp án: B.** 1, 3, 5, 7, 9, rồi 11: dòng 9 thỏa `9 < 10`, nên phần đệ quy vẫn tạo ra 11; tới dòng 11 thì `11 < 10` sai, nên dừng. Điều kiện được kiểm tra trên dòng **cũ**, trước khi cộng, nên dãy có thể vượt quá 10 một bước.

### Câu 3

Ở mỗi vòng, phần đệ quy nhìn thấy những dòng nào của CTE?

- A. Mọi dòng đã có từ trước tới giờ
- B. Chỉ những dòng mới được tạo ra ở vòng ngay trước
- C. Chỉ dòng của phần mỏ neo
- D. Không dòng nào

**Đáp án: B.** Vì vậy, mỗi vòng đi thêm đúng một bước, chứ không lặp lại những bước đã đi.

### Câu 4

Chuỗi quản lý được tìm bằng phép nối `e.employee_id = c.manager_id`. Vì sao câu truy vấn dừng lại ở giám đốc điều hành?

- A. Vì có một giới hạn 4 vòng
- B. Vì giám đốc có `manager_id` là `NULL`, nên phép nối ở vòng tiếp theo không tìm thấy ai
- C. Vì `UNION ALL` tự loại dòng trùng
- D. Vì bảng `employees` chỉ có 17 dòng

**Đáp án: B.** Đây là điểm dừng "dữ liệu tự hết". C sai: `UNION ALL` không loại dòng nào.

### Câu 5

Một bảng quan hệ giới thiệu giữa các khách hàng có thể có chu trình do lỗi nhập liệu. Bạn chỉ cần biết những khách nào nằm trong mạng lưới của khách 1. Cách nào an toàn?

- A. `UNION ALL`, không có điều kiện gì thêm
- B. `UNION`, và chỉ giữ cột mã khách trong CTE
- C. `UNION`, kèm một cột số tầng tăng dần, không có giới hạn
- D. Không thể dùng CTE đệ quy với dữ liệu có chu trình

**Đáp án: B.** Không có cột tăng dần, mọi dòng lặp lại đều trùng nhau và bị `UNION` loại bỏ. C vẫn chạy mãi, vì mỗi dòng có một số tầng khác nhau.

## Thực hành

### Bài 1. Những ngày không có đơn hàng

Dùng một CTE đệ quy sinh ra mọi ngày của tháng 12 năm 2025, rồi đếm xem trong tháng có bao nhiêu ngày có đơn hàng và bao nhiêu ngày không có đơn nào. Sau đó liệt kê những ngày có đơn.

Gợi ý: `LEFT JOIN` dãy ngày với `orders` theo `order_date`, rồi đếm số đơn của mỗi ngày; `SUM(CASE … END)` đếm số ngày theo điều kiện.

**Lời giải**

```sql
WITH RECURSIVE ngay AS (
    SELECT DATE '2025-12-01' AS ngay
    UNION ALL
    SELECT ngay + 1 FROM ngay WHERE ngay < DATE '2025-12-31'
),
don_theo_ngay AS (
    SELECT n.ngay, COUNT(o.order_id) AS so_don
    FROM ngay n
    LEFT JOIN orders o ON o.order_date = n.ngay
    GROUP BY n.ngay
)
SELECT SUM(CASE WHEN so_don > 0 THEN 1 ELSE 0 END) AS ngay_co_don,
       SUM(CASE WHEN so_don = 0 THEN 1 ELSE 0 END) AS ngay_khong_don
FROM don_theo_ngay;
```

**Kết quả:**

| ngay_co_don | ngay_khong_don |
|---|---|
| 4 | 27 |

```sql
WITH RECURSIVE ngay AS (
    SELECT DATE '2025-12-01' AS ngay
    UNION ALL
    SELECT ngay + 1 FROM ngay WHERE ngay < DATE '2025-12-31'
)
SELECT n.ngay, COUNT(o.order_id) AS so_don
FROM ngay n
LEFT JOIN orders o ON o.order_date = n.ngay
GROUP BY n.ngay
HAVING COUNT(o.order_id) > 0
ORDER BY n.ngay;
```

**Kết quả:**

| ngay | so_don |
|---|---|
| 2025-12-05 | 1 |
| 2025-12-18 | 1 |
| 2025-12-22 | 1 |
| 2025-12-28 | 1 |

Chỉ 4 trên 31 ngày có đơn hàng, mỗi ngày một đơn; 27 ngày còn lại trống. Không có dãy ngày được sinh ra, câu truy vấn trên `orders` chỉ có thể cho bạn biết 4 ngày có đơn; những ngày trống, thứ mà bộ phận marketing thường quan tâm nhất, không bao giờ hiện ra.

### Bài 2. Chuỗi quản lý của một nhân viên

Liệt kê chuỗi quản lý của Ngô Thị Hương (mã 9), từ chính người này tới giám đốc điều hành, kèm cấp: 1 là chính người đó, 2 là quản lý trực tiếp, và cứ thế.

Hiển thị `cap`, `employee_id`, `full_name` và `job_title`.

Gợi ý: giống hệt ví dụ trong bài, chỉ đổi mã nhân viên ở phần mỏ neo.

**Lời giải**

```sql
WITH RECURSIVE chuoi AS (
    SELECT employee_id, full_name, job_title, manager_id, 1 AS cap
    FROM employees
    WHERE employee_id = 9
    UNION ALL
    SELECT e.employee_id, e.full_name, e.job_title, e.manager_id, c.cap + 1
    FROM employees e
    JOIN chuoi c ON e.employee_id = c.manager_id
)
SELECT cap, employee_id, full_name, job_title
FROM chuoi
ORDER BY cap;
```

**Kết quả:**

| cap | employee_id | full_name | job_title |
|---|---|---|---|
| 1 | 9 | Ngô Thị Hương | Nhân viên kinh doanh |
| 2 | 8 | Hoàng Anh Tuấn | Trưởng nhóm kinh doanh |
| 3 | 2 | Trần Thu Hà | Trưởng phòng Kinh doanh |
| 4 | 1 | Nguyễn Minh Quân | Giám đốc điều hành |

Bốn cấp: Ngô Thị Hương, nhân viên kinh doanh; Hoàng Anh Tuấn, trưởng nhóm; Trần Thu Hà, trưởng phòng; và Nguyễn Minh Quân, giám đốc. Cùng một câu truy vấn trả lời được cho mọi nhân viên, dù chuỗi của họ dài bao nhiêu cấp.

### Bài 3. Mạng lưới giới thiệu có chu trình

Chương trình "khách giới thiệu khách" ghi lại ai đã giới thiệu ai. Do một lỗi nhập liệu, khách 12 được ghi là đã giới thiệu khách 1, người thật ra đã giới thiệu gián tiếp khách 12, tạo thành một chu trình. Hãy tạo bảng, rồi tìm mọi khách nằm trong mạng lưới bắt đầu từ khách 1, mỗi khách một lần.

```sql
CREATE TABLE gioi_thieu (nguoi_gioi_thieu INTEGER, nguoi_duoc_gioi_thieu INTEGER);
INSERT INTO gioi_thieu VALUES (1, 4), (4, 8), (4, 12), (8, 15), (12, 1), (2, 6);
```

Gợi ý: chu trình 1 → 4 → 12 → 1 sẽ làm `UNION ALL` chạy mãi.

**Lời giải**

```sql
CREATE TABLE gioi_thieu (nguoi_gioi_thieu INTEGER, nguoi_duoc_gioi_thieu INTEGER);
INSERT INTO gioi_thieu VALUES (1, 4), (4, 8), (4, 12), (8, 15), (12, 1), (2, 6);
```

```sql
WITH RECURSIVE mang_luoi AS (
    SELECT 1 AS ma_khach
    UNION
    SELECT g.nguoi_duoc_gioi_thieu
    FROM gioi_thieu g
    JOIN mang_luoi m ON g.nguoi_gioi_thieu = m.ma_khach
)
SELECT ma_khach
FROM mang_luoi
ORDER BY ma_khach;
```

**Kết quả:**

| ma_khach |
|---|
| 1 |
| 4 |
| 8 |
| 12 |
| 15 |

Năm khách: 1, 4, 8, 12 và 15. Khi vòng đệ quy đi từ 12 quay về 1, dòng "1" đã có trong kết quả nên bị `UNION` loại bỏ, và mạng lưới không mở rộng thêm nữa. Khách 2 và 6 thuộc một mạng lưới khác, nên không xuất hiện. Câu truy vấn này cũng là một cách **phát hiện** lỗi dữ liệu: nếu thêm cột số tầng và giới hạn độ sâu, bạn sẽ thấy khách 1 xuất hiện lại ở tầng 3, dấu hiệu chắc chắn của một chu trình.
