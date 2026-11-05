# Duyệt cây phân cấp

*4 phút đọc*

Phòng nhân sự cần in **sơ đồ tổ chức** của công ty: giám đốc ở trên cùng, rồi các trưởng phòng, rồi nhân viên của từng người, thụt lề theo cấp, như một cây thư mục. Dữ liệu đã có sẵn: mỗi nhân viên ghi mã người quản lý trực tiếp của mình trong cột `manager_id`. Bài A43 đã dùng cột đó để đi **lên**, từ một nhân viên tới giám đốc. Bài này đi theo chiều ngược lại: từ **gốc** của cây đi **xuống**, tới từng chiếc lá.

Dữ liệu dạng cây có mặt ở khắp nơi: sơ đồ tổ chức, nhóm sản phẩm và nhóm con, thư mục và tệp, bình luận và các câu trả lời của nó. Kỹ thuật trong bài này áp dụng cho tất cả.

## Từ gốc xuống lá

Gốc của cây tổ chức là người không có quản lý. Phần mỏ neo bắt đầu từ đó; phần đệ quy tìm những người mà **người quản lý** là một trong những người vừa tìm được ở vòng trước:

```sql
WITH RECURSIVE cay AS (
    SELECT employee_id, full_name, manager_id, 1 AS cap
    FROM employees
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, e.manager_id, c.cap + 1
    FROM employees e
    JOIN cay c ON e.manager_id = c.employee_id
)
SELECT employee_id, full_name, manager_id, cap
FROM cay
ORDER BY cap, employee_id;
```

**Kết quả:**

| employee_id | full_name | manager_id | cap |
|---|---|---|---|
| 1 | Nguyễn Minh Quân | NULL | 1 |
| 2 | Trần Thu Hà | 1 | 2 |
| 3 | Lê Hoàng Nam | 1 | 2 |
| 4 | Phạm Ngọc Lan | 1 | 2 |
| 5 | Võ Đức Thịnh | 1 | 2 |
| 6 | Đặng Thị Mai | 2 | 3 |

*… và 11 dòng nữa*

So với bài A43, chỉ có điều kiện nối là đảo chiều: `e.manager_id = c.employee_id`, "nhân viên có người quản lý là người vừa tìm được", thay cho `e.employee_id = c.manager_id`. Cả 17 nhân viên đều có mặt, mỗi người với cấp của mình trong cây.

## Câu lệnh được xử lý như thế nào?

Mỗi vòng đệ quy đi xuống đúng **một tầng** của cây. Hãy đếm số người tìm được ở mỗi vòng.

**Bước 1 – Phần mỏ neo: cấp 1.** Chỉ có giám đốc điều hành.

**Kết quả:**

| cap | employee_id | full_name |
|---|---|---|
| 1 | 1 | Nguyễn Minh Quân |

**Bước 2 – Vòng 1: cấp 2.** Những người báo cáo trực tiếp cho giám đốc: bốn trưởng phòng.

**Kết quả:**

| cap | employee_id | full_name |
|---|---|---|
| 2 | 2 | Trần Thu Hà |
| 2 | 3 | Lê Hoàng Nam |
| 2 | 4 | Phạm Ngọc Lan |
| 2 | 5 | Võ Đức Thịnh |

**Bước 3 – Vòng 2 và vòng 3: cấp 3 và cấp 4.** Vòng 2 tìm ra 10 nhân viên của bốn trưởng phòng; vòng 3 chỉ tìm ra 2 người, những người có quản lý ở cấp 3:

**Kết quả:**

| cap | so_nguoi |
|---|---|
| 4 | 2 |
| 3 | 10 |

**Bước 4 – Vòng 4: chạm tới lá.** Không ai có người quản lý là Ngô Thị Hương hay Trịnh Bảo Ngọc, hai người ở cấp 4. Phần đệ quy trả về 0 dòng, và quá trình dừng. Tổng cộng 1 + 4 + 10 + 2 = 17 người.

## Đường dẫn và thứ tự hiển thị

Sắp theo cấp cho bạn biết ai ở tầng nào, nhưng không giống một sơ đồ tổ chức: các nhân viên của một trưởng phòng phải nằm ngay dưới trưởng phòng đó. Mẹo là xây thêm một cột **đường dẫn**, nối tên của mọi người từ gốc tới dòng hiện tại. Đường dẫn của một người luôn bắt đầu bằng đường dẫn của người quản lý họ, nên khi sắp theo đường dẫn, mỗi người đứng ngay sau người quản lý của mình, và cả nhóm của họ đứng liền nhau.

Để thụt lề, hàm `REPEAT(chuỗi, n)` lặp lại một chuỗi n lần: ở cấp 1 không lặp lần nào, ở cấp 2 một lần, và cứ thế.

```sql
WITH RECURSIVE cay AS (
    SELECT employee_id, full_name, job_title, 1 AS cap,
           CAST(full_name AS VARCHAR) AS duong_dan
    FROM employees
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, e.job_title, c.cap + 1,
           c.duong_dan || ' > ' || e.full_name
    FROM employees e
    JOIN cay c ON e.manager_id = c.employee_id
)
SELECT REPEAT('— ', cap - 1) || full_name AS so_do_to_chuc,
       job_title
FROM cay
ORDER BY duong_dan;
```

**Kết quả:**

| so_do_to_chuc | job_title |
|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành |
| — Lê Hoàng Nam | Trưởng phòng Kỹ thuật |
| — — Lý Thanh Tâm | Kỹ sư phần mềm |
| — — Tạ Minh Khoa | Thực tập sinh |
| — — Đỗ Quang Huy | Kỹ sư phần mềm |
| — — — Trịnh Bảo Ngọc | Kỹ sư kiểm thử |
| — Phạm Ngọc Lan | Trưởng phòng Marketing |
| — — Mai Thùy Linh | Chuyên viên marketing |
| — — Phan Gia Bảo | Chuyên viên marketing |
| — Trần Thu Hà | Trưởng phòng Kinh doanh |
| — — Bùi Văn Long | Nhân viên kinh doanh |
| — — Hoàng Anh Tuấn | Trưởng nhóm kinh doanh |
| — — — Ngô Thị Hương | Nhân viên kinh doanh |
| — — Đặng Thị Mai | Nhân viên kinh doanh |
| — Võ Đức Thịnh | Trưởng kho |
| — — Châu Ngọc Ánh | Nhân viên kho |
| — — Huỳnh Văn Phúc | Nhân viên kho |

Đây chính là sơ đồ tổ chức mà phòng nhân sự cần. `CAST(full_name AS VARCHAR)` ở phần mỏ neo nói rõ rằng cột đường dẫn là một chuỗi có thể dài ra ở các vòng sau. Một số hệ khắt khe hơn môi trường học: kiểu của mỗi cột được quyết định bởi phần mỏ neo, và chuỗi nối dài ra ở phần đệ quy phải vừa với kiểu đó. Trên PostgreSQL, hãy ép kiểu thành `TEXT`; trên MySQL, thành một `CHAR` đủ dài, chẳng hạn `CAST(full_name AS CHAR(500))`.

## Cây con của một người

Bắt đầu phần mỏ neo từ một người bất kỳ, thay vì từ gốc, bạn có **cây con** của người đó: chính họ cùng mọi cấp dưới, trực tiếp hay gián tiếp. Chẳng hạn, toàn bộ khối của Trần Thu Hà, trưởng phòng Kinh doanh:

```sql
WITH RECURSIVE cay_con AS (
    SELECT employee_id, salary
    FROM employees
    WHERE employee_id = 2
    UNION ALL
    SELECT e.employee_id, e.salary
    FROM employees e
    JOIN cay_con c ON e.manager_id = c.employee_id
)
SELECT COUNT(*) AS so_nguoi, SUM(salary) AS tong_luong
FROM cay_con;
```

**Kết quả:**

| so_nguoi | tong_luong |
|---|---|
| 5 | 100000 |

Năm người, tổng lương 100000: Trần Thu Hà, ba người báo cáo trực tiếp, và Ngô Thị Hương, người báo cáo cho trưởng nhóm Hoàng Anh Tuấn. Phép nối một cấp của bài I07 chỉ tìm được 4 trong 5 người này.

> **Trên các hệ khác.** `REPEAT` có trên PostgreSQL, MySQL và môi trường học; SQL Server dùng `REPLICATE`. Oracle, ngoài CTE đệ quy, còn có cú pháp riêng `CONNECT BY` dành cho cây, rất phổ biến trong những hệ thống cũ. Một số hệ có kiểu dữ liệu riêng cho đường dẫn trong cây, như `hierarchyid` của SQL Server hay phần mở rộng `ltree` của PostgreSQL. CTE đệ quy là cách chạy được ở hầu hết mọi nơi.

## Kết luận

Duyệt cây từ gốc xuống là một CTE đệ quy với điều kiện nối "con của những gì vừa tìm được":

- phần mỏ neo chọn gốc (`manager_id IS NULL`), hoặc bất kỳ người nào mà bạn muốn lấy cây con;
- phần đệ quy nối `e.manager_id = c.employee_id`; mỗi vòng đi xuống một tầng, và quá trình dừng khi chạm tới lá;
- một cột cấp, tăng 1 sau mỗi vòng, cho biết độ sâu của từng nút;
- một cột đường dẫn, nối dần từ gốc, cho phép sắp xếp cây theo đúng thứ tự hiển thị;
- `REPEAT` tạo thụt lề theo cấp; ép kiểu cột đường dẫn ở phần mỏ neo để nó chứa được những chuỗi dài dần ở phần đệ quy;
- bắt đầu từ một nút bất kỳ cho cây con của nút đó, gồm mọi cấp dưới trực tiếp và gián tiếp.

## Quiz

### Câu 1

Để duyệt cây tổ chức từ giám đốc **xuống**, phần đệ quy nên nối theo điều kiện nào?

- A. `e.employee_id = c.manager_id`
- B. `e.manager_id = c.employee_id`
- C. `e.manager_id = c.manager_id`
- D. `e.employee_id = c.employee_id`

**Đáp án: B.** "Những người có quản lý là người vừa tìm được". A là chiều đi lên, như ở bài A43.

### Câu 2

Phần mỏ neo của câu truy vấn sơ đồ tổ chức chọn những ai?

- A. Mọi nhân viên
- B. Những người không có quản lý, tức gốc của cây
- C. Những người không quản lý ai
- D. Nhân viên có mã nhỏ nhất

**Đáp án: B.** Cây được duyệt từ gốc. C là các lá: điểm kết thúc, không phải điểm khởi đầu.

### Câu 3

Vì sao sắp xếp theo cột đường dẫn lại cho đúng thứ tự của một sơ đồ tổ chức?

- A. Vì đường dẫn chứa số cấp
- B. Vì đường dẫn của mỗi người bắt đầu bằng đường dẫn của người quản lý, nên mỗi người đứng ngay sau quản lý của mình, và cả nhóm của một người đứng liền nhau
- C. Vì tên được sắp theo bảng chữ cái
- D. Vì `ORDER BY` luôn sắp theo cấp

**Đáp án: B.** Đường dẫn của cha là phần đầu của đường dẫn của mọi con cháu.

### Câu 4

Cây có 4 cấp. Phần đệ quy chạy bao nhiêu vòng, kể cả vòng cuối không tìm được ai?

- A. 3
- B. 4
- C. 5
- D. 17

**Đáp án: B.** Ba vòng tìm ra cấp 2, 3 và 4; vòng thứ tư trả về 0 dòng và kết thúc quá trình.

### Câu 5

Muốn biết tổng lương của toàn bộ khối do Lê Hoàng Nam phụ trách, bạn thay đổi gì trong câu truy vấn duyệt cây?

- A. Phần mỏ neo bắt đầu từ `employee_id = 3`
- B. Phần đệ quy thêm `WHERE manager_id = 3`
- C. Thêm `WHERE cap = 2` ở câu `SELECT` cuối
- D. Không thể làm được bằng một câu truy vấn

**Đáp án: A.** Bắt đầu từ một nút cho cây con của nút đó. B chỉ tìm được cấp dưới trực tiếp; C trả về các trưởng phòng.

## Thực hành

### Bài 1. Cây danh mục sản phẩm

In cây danh mục sản phẩm: mỗi nhóm cha, rồi các nhóm con của nó ngay bên dưới, thụt lề theo cấp.

Gợi ý: gốc của cây danh mục là những nhóm có `parent_id` là `NULL`.

**Lời giải**

```sql
WITH RECURSIVE cay AS (
    SELECT category_id, category_name, 1 AS cap,
           CAST(category_name AS VARCHAR) AS duong_dan
    FROM categories
    WHERE parent_id IS NULL
    UNION ALL
    SELECT c.category_id, c.category_name, p.cap + 1,
           p.duong_dan || ' > ' || c.category_name
    FROM categories c
    JOIN cay p ON c.parent_id = p.category_id
)
SELECT REPEAT('— ', cap - 1) || category_name AS cay_danh_muc, cap
FROM cay
ORDER BY duong_dan;
```

**Kết quả:**

| cay_danh_muc | cap |
|---|---|
| Gia dụng | 1 |
| — Nhà bếp | 2 |
| Sách | 1 |
| Thời trang | 1 |
| — Quần | 2 |
| — Áo | 2 |
| Điện tử | 1 |
| — Phụ kiện điện tử | 2 |
| — Điện thoại | 2 |

Bốn nhóm gốc và năm nhóm con. Nhóm Sách là một gốc không có nhóm con nào, và cũng chưa có sản phẩm nào: một lá ngay ở cấp 1. Cây danh mục của cửa hàng chỉ có hai cấp, nhưng câu truy vấn không cần biết điều đó: nếu mai kia có thêm nhóm "Ốp lưng" thuộc "Phụ kiện điện tử", nó sẽ tự xuất hiện ở cấp 3.

### Bài 2. Số cấp dưới của mỗi người quản lý

Với mỗi người có ít nhất một cấp dưới, hãy đếm **tổng số** cấp dưới, cả trực tiếp lẫn gián tiếp. Sắp theo số cấp dưới giảm dần.

Gợi ý: cho mỗi nhân viên làm phần mỏ neo của chính cây con của mình: CTE gồm các cặp `(goc, nhan_vien)`, với phần mỏ neo là `(employee_id, employee_id)` của mọi nhân viên. Mỗi người là một dòng trong cây con của chính mình, nên nhớ trừ 1 khi đếm.

**Lời giải**

```sql
WITH RECURSIVE cap_duoi AS (
    SELECT employee_id AS goc, employee_id AS nhan_vien
    FROM employees
    UNION ALL
    SELECT c.goc, e.employee_id
    FROM employees e
    JOIN cap_duoi c ON e.manager_id = c.nhan_vien
)
SELECT g.employee_id, g.full_name, COUNT(*) - 1 AS so_cap_duoi
FROM cap_duoi c
JOIN employees g ON g.employee_id = c.goc
GROUP BY g.employee_id, g.full_name
HAVING COUNT(*) > 1
ORDER BY so_cap_duoi DESC, g.employee_id;
```

**Kết quả:**

| employee_id | full_name | so_cap_duoi |
|---|---|---|
| 1 | Nguyễn Minh Quân | 16 |
| 2 | Trần Thu Hà | 4 |
| 3 | Lê Hoàng Nam | 4 |
| 4 | Phạm Ngọc Lan | 2 |
| 5 | Võ Đức Thịnh | 2 |
| 8 | Hoàng Anh Tuấn | 1 |
| 10 | Đỗ Quang Huy | 1 |

Bảy người quản lý. Giám đốc có 16 cấp dưới, tức mọi nhân viên còn lại; Trần Thu Hà và Lê Hoàng Nam mỗi người 4; hai trưởng nhóm Hoàng Anh Tuấn và Đỗ Quang Huy mỗi người 1. Kỹ thuật "mỗi người là gốc của cây con của mình" chạy 17 lần duyệt cây cùng lúc, trong một câu truy vấn. Với cây lớn, kết quả trung gian có thể rất nhiều dòng: mỗi người xuất hiện một lần cho mỗi cấp quản lý phía trên mình.

### Bài 3. Độ sâu của cây

Cây tổ chức sâu bao nhiêu cấp, và ai là những người ở cấp sâu nhất? Với mỗi người ở cấp sâu nhất, hiển thị cả đường dẫn từ giám đốc xuống người đó.

Hiển thị `cap`, `full_name` và đường dẫn (`duong_dan`).

Gợi ý: tính cấp và đường dẫn như trong bài, rồi so cấp của mỗi người với cấp lớn nhất bằng một truy vấn con.

**Câu hỏi về kết quả**

Cây tổ chức sâu bao nhiêu cấp?

**Đáp án:** 4

**Lời giải**

```sql
WITH RECURSIVE cay AS (
    SELECT employee_id, full_name, 1 AS cap,
           CAST(full_name AS VARCHAR) AS duong_dan
    FROM employees
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, c.cap + 1,
           c.duong_dan || ' > ' || e.full_name
    FROM employees e
    JOIN cay c ON e.manager_id = c.employee_id
)
SELECT cap, full_name, duong_dan
FROM cay
WHERE cap = (SELECT MAX(cap) FROM cay)
ORDER BY duong_dan;
```

**Kết quả:**

| cap | full_name | duong_dan |
|---|---|---|
| 4 | Trịnh Bảo Ngọc | Nguyễn Minh Quân > Lê Hoàng Nam > Đỗ Quang Huy > Trịnh Bảo Ngọc |
| 4 | Ngô Thị Hương | Nguyễn Minh Quân > Trần Thu Hà > Hoàng Anh Tuấn > Ngô Thị Hương |

Cây có 4 cấp, và hai người ở cấp sâu nhất: Trịnh Bảo Ngọc ở khối Kỹ thuật và Ngô Thị Hương ở khối Kinh doanh. Một CTE đệ quy dùng được nhiều lần trong cùng câu truy vấn, như ở đây trong cả `FROM` lẫn truy vấn con, giống mọi CTE khác.
