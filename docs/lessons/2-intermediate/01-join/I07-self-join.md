# SELF JOIN: nhân viên và quản lý

*5 phút đọc*

Mở bảng `employees`, bạn thấy dòng của Ngô Thị Hương có `manager_id` bằng 8. Vậy quản lý của người này là ai? Để trả lời, bạn phải dò lại **chính bảng này**, tìm dòng có `employee_id` bằng 8, và thấy đó là Hoàng Anh Tuấn.

Lần này, thông tin bạn cần không nằm ở bảng khác, mà nằm ở một **dòng khác** của cùng bảng. Muốn đặt tên nhân viên và tên quản lý cạnh nhau trên cùng một dòng kết quả, bạn nối bảng với chính nó. Kỹ thuật này gọi là **self join**.

Self join không phải là cú pháp mới. Nó vẫn là `JOIN` hay `LEFT JOIN` quen thuộc, chỉ có điều hai phía của phép nối là cùng một bảng.

## Hai vai, một bảng

![Cây quản lý của 17 nhân viên: nhân viên 1 đứng đầu với manager_id NULL; dưới là 2, 3, 4, 5; dưới 2 là 6, 7, 8, dưới 3 là 10, 11, 17, dưới 4 là 13, 14, dưới 5 là 15, 16; 9 dưới 8 và 12 dưới 10](images/intermediate-07/cay-quan-ly.svg)

Hãy tưởng tượng bạn có hai bản sao của bảng `employees`. Một bản đóng vai **nhân viên**, đặt alias là `e`; bản kia đóng vai **quản lý**, đặt alias là `m`. Quản lý của một nhân viên là người có mã bằng `manager_id` của nhân viên đó, nên khóa nối là `e.manager_id = m.employee_id`.

```sql
SELECT e.employee_id, e.full_name AS nhan_vien, m.full_name AS quan_ly
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.employee_id
ORDER BY e.employee_id;
```

**Kết quả:**

| employee_id | nhan_vien | quan_ly |
|---|---|---|
| 1 | Nguyễn Minh Quân | NULL |
| 2 | Trần Thu Hà | Nguyễn Minh Quân |
| 3 | Lê Hoàng Nam | Nguyễn Minh Quân |
| 4 | Phạm Ngọc Lan | Nguyễn Minh Quân |
| 5 | Võ Đức Thịnh | Nguyễn Minh Quân |
| 6 | Đặng Thị Mai | Trần Thu Hà |
| 7 | Bùi Văn Long | Trần Thu Hà |
| 8 | Hoàng Anh Tuấn | Trần Thu Hà |

*… và 9 dòng nữa*

Có hai điều cần để ý trong câu lệnh này:

- **Hai alias là bắt buộc.** Cả hai bản sao đều có cột `full_name`, nên bạn phải viết `e.full_name` hay `m.full_name` để chỉ rõ tên của vai nào. Tương tự, cần đặt alias cột (`nhan_vien`, `quan_ly`) để hai cột tên không trùng nhau trong kết quả.
- **`LEFT JOIN` giữ lại giám đốc.** Nguyễn Minh Quân không có quản lý (`manager_id` là `NULL`), nên không ghép được với ai. Với `JOIN`, giám đốc sẽ biến mất khỏi danh sách.

> **Lưu ý.** Rất dễ viết ngược khóa nối thành `e.employee_id = m.manager_id`. Câu lệnh vẫn chạy, nhưng lúc đó `m` lại là **cấp dưới** của `e`, và kết quả có nghĩa hoàn toàn khác. Hãy đọc to điều kiện để kiểm tra: "quản lý của `e` là người `m` có mã bằng `e.manager_id`".

## Đếm số người dưới quyền

Mỗi dòng ghép là một cặp (nhân viên, quản lý). Nếu nhóm theo **người quản lý**, số dòng trong mỗi nhóm chính là số người dưới quyền trực tiếp của người đó:

```sql
SELECT m.employee_id, m.full_name AS quan_ly, COUNT(*) AS so_nguoi_duoi_quyen
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
GROUP BY m.employee_id, m.full_name
ORDER BY so_nguoi_duoi_quyen DESC, m.employee_id;
```

**Kết quả:**

| employee_id | quan_ly | so_nguoi_duoi_quyen |
|---|---|---|
| 1 | Nguyễn Minh Quân | 4 |
| 2 | Trần Thu Hà | 3 |
| 3 | Lê Hoàng Nam | 3 |
| 4 | Phạm Ngọc Lan | 2 |
| 5 | Võ Đức Thịnh | 2 |
| 8 | Hoàng Anh Tuấn | 1 |
| 10 | Đỗ Quang Huy | 1 |

Ở đây ta dùng `JOIN`, vì chỉ quan tâm đến những người **có** cấp dưới. Giám đốc có 4 người dưới quyền trực tiếp: bốn trưởng phòng. Mười người không quản lý ai thì không xuất hiện.

## Đi lên hai cấp

Còn quản lý **của quản lý** thì sao? Chỉ cần nối thêm một bản sao thứ ba, đóng vai quản lý cấp trên (`mm`), theo đúng cách cũ: quản lý cấp trên của `m` là người có mã bằng `m.manager_id`.

```sql
SELECT e.full_name AS nhan_vien,
       m.full_name AS quan_ly,
       mm.full_name AS quan_ly_cap_tren
FROM employees e
JOIN employees m  ON e.manager_id = m.employee_id
JOIN employees mm ON m.manager_id = mm.employee_id
WHERE e.department_id = 2
ORDER BY e.employee_id;
```

**Kết quả:**

| nhan_vien | quan_ly | quan_ly_cap_tren |
|---|---|---|
| Đặng Thị Mai | Trần Thu Hà | Nguyễn Minh Quân |
| Bùi Văn Long | Trần Thu Hà | Nguyễn Minh Quân |
| Hoàng Anh Tuấn | Trần Thu Hà | Nguyễn Minh Quân |
| Ngô Thị Hương | Hoàng Anh Tuấn | Trần Thu Hà |

Phòng Kinh doanh có 5 người, nhưng kết quả chỉ có 4. Trưởng phòng Trần Thu Hà vắng mặt: quản lý trực tiếp của trưởng phòng là giám đốc, người không có quản lý cấp trên, nên `JOIN employees mm` loại dòng đó. Nếu thay cả hai phép nối bằng `LEFT JOIN`, trưởng phòng sẽ xuất hiện với `quan_ly_cap_tren` là `NULL`.

> **Bạn có biết?** Mỗi cấp quản lý cần thêm một phép nối. Cách này ổn khi bạn biết trước số cấp, nhưng với một cây tổ chức không biết sâu bao nhiêu tầng, bạn sẽ cần một công cụ khác: CTE đệ quy, ở bài A43 của khóa Advanced.

## Câu lệnh được xử lý như thế nào?

Hãy xem lương của nhân viên phòng Kỹ thuật bên cạnh lương của quản lý họ:

```sql
SELECT e.full_name AS nhan_vien, e.salary,
       m.full_name AS quan_ly, m.salary AS luong_quan_ly
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
WHERE e.department_id = 3
ORDER BY e.employee_id;
```

**Bước 1 – FROM employees e.** Hệ thống lấy bảng `employees` trong vai nhân viên. Bảng dưới chỉ hiện các cột liên quan.

**Kết quả:**

| employee_id | full_name | manager_id | department_id | salary |
|---|---|---|---|---|
| 1 | Nguyễn Minh Quân | NULL | 1 | 60000 |
| 2 | Trần Thu Hà | 1 | 2 | 35000 |
| 3 | Lê Hoàng Nam | 1 | 3 | 38000 |
| 4 | Phạm Ngọc Lan | 1 | 4 | 32000 |
| 5 | Võ Đức Thịnh | 1 | 5 | 25000 |
| 6 | Đặng Thị Mai | 2 | 2 | 15000 |

*… và 11 dòng nữa*

**Bước 2 – JOIN employees m ON e.manager_id = m.employee_id.** Mỗi nhân viên được ghép với dòng có `employee_id` bằng `manager_id` của mình. Bảng ghép có 16 dòng: giám đốc bị loại vì không ghép được với ai.

**Kết quả:**

| e_id | e_ten | manager_id | m_id | m_ten |
|---|---|---|---|---|
| 2 | Trần Thu Hà | 1 | 1 | Nguyễn Minh Quân |
| 3 | Lê Hoàng Nam | 1 | 1 | Nguyễn Minh Quân |
| 4 | Phạm Ngọc Lan | 1 | 1 | Nguyễn Minh Quân |
| 5 | Võ Đức Thịnh | 1 | 1 | Nguyễn Minh Quân |
| 6 | Đặng Thị Mai | 2 | 2 | Trần Thu Hà |
| 7 | Bùi Văn Long | 2 | 2 | Trần Thu Hà |

*… và 10 dòng nữa*

**Bước 3 – WHERE e.department_id = 3.** Chỉ giữ 4 nhân viên phòng Kỹ thuật. Để ý điều kiện viết trên `e`: ta lọc theo phòng của **nhân viên**, không phải của quản lý.

**Bước 4 – SELECT, ORDER BY.** Mỗi dòng giờ có cả lương của nhân viên lẫn lương của quản lý, nên bạn có thể so sánh chúng ngay trên cùng một dòng.

**Kết quả:**

| nhan_vien | salary | quan_ly | luong_quan_ly |
|---|---|---|---|
| Lê Hoàng Nam | 38000 | Nguyễn Minh Quân | 60000 |
| Đỗ Quang Huy | 28000 | Lê Hoàng Nam | 38000 |
| Lý Thanh Tâm | 28000 | Lê Hoàng Nam | 38000 |
| Trịnh Bảo Ngọc | 20000 | Đỗ Quang Huy | 28000 |

## So sánh hai vai trên cùng một dòng

Đây chính là sức mạnh của self join: hai dòng vốn nằm xa nhau trong bảng giờ đứng cạnh nhau, nên bạn có thể tính toán hoặc so sánh giữa chúng. Chẳng hạn, ai có lương gần với quản lý của mình nhất?

```sql
SELECT e.full_name AS nhan_vien, e.salary AS luong,
       m.full_name AS quan_ly, m.salary AS luong_quan_ly,
       m.salary - e.salary AS chenh_lech
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
ORDER BY chenh_lech, e.employee_id;
```

**Kết quả:**

| nhan_vien | luong | quan_ly | luong_quan_ly | chenh_lech |
|---|---|---|---|---|
| Trịnh Bảo Ngọc | 20000 | Đỗ Quang Huy | 28000 | 8000 |
| Ngô Thị Hương | 13000 | Hoàng Anh Tuấn | 22000 | 9000 |
| Đỗ Quang Huy | 28000 | Lê Hoàng Nam | 38000 | 10000 |
| Lý Thanh Tâm | 28000 | Lê Hoàng Nam | 38000 | 10000 |
| Hoàng Anh Tuấn | 22000 | Trần Thu Hà | 35000 | 13000 |

*… và 11 dòng nữa*

Khi so sánh hai vai, hãy nhớ đến `NULL`. Giả sử bạn muốn tìm những người làm **khác phòng** với quản lý của mình, và viết `WHERE e.department_id <> m.department_id`. Kết quả có 4 người: bốn trưởng phòng, vì quản lý của họ là giám đốc thuộc Ban Giám đốc. Nhưng thực tập sinh Tạ Minh Khoa, người chưa có phòng ban, cũng không cùng phòng với quản lý của mình, vậy mà lại vắng mặt. Lý do bạn đã biết từ bài B10: `NULL <> 3` là "không biết", và `WHERE` loại dòng đó.

## Kết luận

Self join giúp bạn đặt cạnh nhau những dòng có quan hệ với nhau trong cùng một bảng:

- self join là nối một bảng với chính nó, bằng hai alias khác nhau cho hai vai;
- với cây nhân viên–quản lý, khóa nối là `e.manager_id = m.employee_id`; viết ngược sẽ ra cặp (quản lý, cấp dưới);
- dùng `LEFT JOIN` nếu cần giữ những người không có quản lý;
- nhóm theo vai quản lý để đếm số người dưới quyền;
- mỗi cấp quản lý muốn đi lên cần thêm một phép nối;
- so sánh hai vai trên cùng một dòng rất tiện, nhưng cẩn thận với `NULL`.

## Quiz

### Câu 1

Khóa nối nào cho ra các cặp (nhân viên, quản lý của nhân viên đó)?

- A. `e.employee_id = m.employee_id`
- B. `e.manager_id = m.employee_id`
- C. `e.employee_id = m.manager_id`
- D. `e.manager_id = m.manager_id`

**Đáp án: B.** Quản lý của `e` là người có mã bằng `e.manager_id`. C cho ra cặp (quản lý, cấp dưới); D ghép những đồng nghiệp có cùng quản lý; A ghép mỗi người với chính mình.

### Câu 2

Có 17 nhân viên, và chỉ giám đốc không có quản lý. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT e.full_name, m.full_name AS quan_ly
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id;
```

- A. 17
- B. 16
- C. 7
- D. 289

**Đáp án: B.** `JOIN` loại giám đốc, vì giám đốc không ghép được với quản lý nào. Dùng `LEFT JOIN` thì có đủ 17 dòng.

**Kết quả:**

| full_name | quan_ly |
|---|---|
| Trần Thu Hà | Nguyễn Minh Quân |
| Lê Hoàng Nam | Nguyễn Minh Quân |
| Phạm Ngọc Lan | Nguyễn Minh Quân |

*… và 13 dòng nữa*

### Câu 3

Câu lệnh sau báo lỗi. Vì sao?

```sql
SELECT full_name
FROM employees
JOIN employees ON manager_id = employee_id;
```

- A. Vì không được nối một bảng với chính nó
- B. Vì hai bản sao của bảng không có tên riêng, nên hệ thống không biết mỗi cột thuộc bản nào
- C. Vì thiếu `WHERE`
- D. Vì `manager_id` có giá trị `NULL`

**Đáp án: B.** Self join hoàn toàn hợp lệ, nhưng mỗi bản sao cần một alias riêng, và mỗi cột cần ghi rõ thuộc alias nào.

**Lỗi**

```text
Binder Error: Ambiguous reference to column name "manager_id" (use: 'memory.main.employees.manager_id' or 'memory.main.employees.manager_id')
```

### Câu 4

Bốn trưởng phòng có quản lý là giám đốc, thuộc phòng khác; thực tập sinh chưa có phòng ban; những người còn lại cùng phòng với quản lý của mình. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT e.full_name
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
WHERE e.department_id <> m.department_id;
```

- A. 4
- B. 5
- C. 16
- D. 0

**Đáp án: A.** Thực tập sinh có `department_id` là `NULL`, nên điều kiện là "không biết" và dòng bị loại. Muốn tính cả người đó, cần thêm `OR e.department_id IS NULL`.

**Kết quả:**

| full_name |
|---|
| Trần Thu Hà |
| Lê Hoàng Nam |
| Phạm Ngọc Lan |
| Võ Đức Thịnh |

### Câu 5

Bạn muốn đếm số người dưới quyền trực tiếp của mỗi quản lý. Nên nhóm theo gì?

- A. `e.employee_id`
- B. `m.employee_id` (và `m.full_name` nếu hiển thị tên)
- C. `e.manager_id, e.employee_id`
- D. Không cần `GROUP BY`

**Đáp án: B.** Mỗi dòng ghép là một cặp (nhân viên, quản lý). Nhóm theo vai quản lý thì mỗi nhóm gồm đúng những cấp dưới của người đó. Nhóm theo `e.employee_id` thì mỗi nhóm chỉ có một dòng.

## Thực hành

### Bài 1. Danh bạ nhân viên kèm quản lý

Hiển thị **mọi** nhân viên: `nhan_vien`, `job_title`, `quan_ly` (tên quản lý, là `NULL` nếu không có). Sắp theo `employee_id` của nhân viên.

Gợi ý: hai alias `e` và `m`; danh sách cần đủ mọi nhân viên, kể cả người không có quản lý.

**Lời giải**

```sql
SELECT e.full_name AS nhan_vien, e.job_title, m.full_name AS quan_ly
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.employee_id
ORDER BY e.employee_id;
```

**Kết quả:**

| nhan_vien | job_title | quan_ly |
|---|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành | NULL |
| Trần Thu Hà | Trưởng phòng Kinh doanh | Nguyễn Minh Quân |
| Lê Hoàng Nam | Trưởng phòng Kỹ thuật | Nguyễn Minh Quân |
| Phạm Ngọc Lan | Trưởng phòng Marketing | Nguyễn Minh Quân |
| Võ Đức Thịnh | Trưởng kho | Nguyễn Minh Quân |
| Đặng Thị Mai | Nhân viên kinh doanh | Trần Thu Hà |

*… và 11 dòng nữa*

Đủ 17 dòng, giám đốc có `quan_ly` là `NULL`. Nếu dùng `JOIN`, bạn chỉ nhận được 16 dòng.

### Bài 2. Quy mô đội của từng quản lý

Với mỗi người có cấp dưới trực tiếp, hiển thị `quan_ly`, số người dưới quyền (`so_nguoi`) và tổng lương của đội (`tong_luong_doi`, không tính lương của người quản lý). Sắp `so_nguoi` giảm dần, rồi theo `quan_ly`.

Gợi ý: nhóm theo vai quản lý; lương của đội là lương của các nhân viên trong vai `e`.

**Lời giải**

```sql
SELECT m.full_name AS quan_ly,
       COUNT(*) AS so_nguoi,
       SUM(e.salary) AS tong_luong_doi
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
GROUP BY m.employee_id, m.full_name
ORDER BY so_nguoi DESC, quan_ly;
```

**Kết quả:**

| quan_ly | so_nguoi | tong_luong_doi |
|---|---|---|
| Nguyễn Minh Quân | 4 | 130000 |
| Lê Hoàng Nam | 3 | 62000 |
| Trần Thu Hà | 3 | 52000 |
| Phạm Ngọc Lan | 2 | 35000 |
| Võ Đức Thịnh | 2 | 22000 |
| Hoàng Anh Tuấn | 1 | 13000 |
| Đỗ Quang Huy | 1 | 20000 |

Một lỗi hay gặp là viết `SUM(m.salary)`: lương của quản lý được lặp lại trên mỗi dòng ghép, nên kết quả là lương quản lý nhân với số người trong đội, chứ không phải tổng lương của đội.

### Bài 3. Nhân viên khác phòng với quản lý

Liệt kê những nhân viên làm **khác phòng** với quản lý của mình, **kể cả** người chưa được phân phòng ban: `nhan_vien`, `phong_nv` (mã phòng của nhân viên), `quan_ly`, `phong_ql` (mã phòng của quản lý). Sắp theo `employee_id` của nhân viên.

Gợi ý: người không có quản lý không thuộc diện xét. Còn `<>` có giữ được dòng có `NULL` không?

**Lời giải**

```sql
SELECT e.full_name AS nhan_vien, e.department_id AS phong_nv,
       m.full_name AS quan_ly, m.department_id AS phong_ql
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
WHERE e.department_id <> m.department_id
   OR e.department_id IS NULL
ORDER BY e.employee_id;
```

**Kết quả:**

| nhan_vien | phong_nv | quan_ly | phong_ql |
|---|---|---|---|
| Trần Thu Hà | 2 | Nguyễn Minh Quân | 1 |
| Lê Hoàng Nam | 3 | Nguyễn Minh Quân | 1 |
| Phạm Ngọc Lan | 4 | Nguyễn Minh Quân | 1 |
| Võ Đức Thịnh | 5 | Nguyễn Minh Quân | 1 |
| Tạ Minh Khoa | NULL | Lê Hoàng Nam | 3 |

Có 5 người: bốn trưởng phòng và thực tập sinh Tạ Minh Khoa. Nếu chỉ dùng `<>`, bạn sẽ mất thực tập sinh, đúng như cái bẫy `NULL` mà bạn đã gặp ở khóa Basic.
