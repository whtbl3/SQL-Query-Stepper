# Thực hành: Ai quản lý ai

Phòng nhân sự đang cập nhật sơ đồ tổ chức của công ty, và cần bạn chuẩn bị vài bảng từ dữ liệu `employees`. Mọi bài dưới đây đều cần self join, đôi khi kết hợp thêm bảng `departments`.

Nhắc lại khóa nối quan trọng nhất: quản lý của nhân viên `e` là dòng `m` có `m.employee_id = e.manager_id`. Trước khi viết mỗi câu lệnh, hãy đọc to điều kiện nối để chắc chắn bạn không viết ngược chiều.

## Bài 1. Danh bạ đầy đủ

Hiển thị **mọi** nhân viên: `nhan_vien`, `phong_ban` (tên phòng) và `quan_ly` (tên quản lý). Người chưa có phòng ban hoặc không có quản lý vẫn phải có mặt. Sắp theo tên phòng, đưa người chưa có phòng xuống cuối, rồi theo tên nhân viên.

Gợi ý: `employees e` là bảng chính; nối thêm `departments` và một bản sao thứ hai của `employees`, mỗi bảng với một khóa nối riêng.

**Lời giải**

```sql
SELECT e.full_name AS nhan_vien,
       d.department_name AS phong_ban,
       m.full_name AS quan_ly
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
LEFT JOIN employees m   ON e.manager_id = m.employee_id
ORDER BY phong_ban NULLS LAST, nhan_vien;
```

**Kết quả:**

| nhan_vien | phong_ban | quan_ly |
|---|---|---|
| Nguyễn Minh Quân | Ban Giám đốc | NULL |
| Châu Ngọc Ánh | Kho vận | Võ Đức Thịnh |
| Huỳnh Văn Phúc | Kho vận | Võ Đức Thịnh |
| Võ Đức Thịnh | Kho vận | Nguyễn Minh Quân |
| Bùi Văn Long | Kinh doanh | Trần Thu Hà |
| Hoàng Anh Tuấn | Kinh doanh | Trần Thu Hà |
| Ngô Thị Hương | Kinh doanh | Hoàng Anh Tuấn |
| Trần Thu Hà | Kinh doanh | Nguyễn Minh Quân |

*… và 9 dòng nữa*

Đủ 17 người. Cả hai phép nối đều phải là `LEFT JOIN`, vì mỗi phép nối có một người không khớp: thực tập sinh chưa có phòng ban, và giám đốc không có quản lý. Chỉ cần một trong hai là `JOIN`, bạn sẽ mất một người và còn 16 dòng.

## Bài 2. Người có đội lớn nhất

Ai có nhiều người báo cáo **trực tiếp** nhất? Hiển thị `quan_ly` và `so_nguoi`, chỉ lấy một dòng.

Gợi ý: nhóm theo người quản lý, sắp giảm dần rồi lấy dòng đầu. Nếu có đồng hạng, một khóa sắp xếp phụ sẽ giúp kết quả luôn cố định.

**Lời giải**

```sql
SELECT m.full_name AS quan_ly, COUNT(*) AS so_nguoi
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
GROUP BY m.employee_id, m.full_name
ORDER BY so_nguoi DESC, quan_ly
LIMIT 1;
```

**Kết quả:**

| quan_ly | so_nguoi |
|---|---|
| Nguyễn Minh Quân | 4 |

Giám đốc có 4 người báo cáo trực tiếp, là bốn trưởng phòng. Nếu bạn nhóm theo `e.employee_id`, mỗi nhóm sẽ chỉ có đúng 1 người, vì mỗi nhân viên chỉ có một quản lý; câu hỏi cần nhóm theo **người quản lý**.

## Bài 3. Ba cấp trong một dòng

Với **mọi** nhân viên, hiển thị `nhan_vien`, `quan_ly` và `quan_ly_cap_tren` (quản lý của quản lý). Ai không có thì để `NULL`. Sắp theo `employee_id` của nhân viên.

Gợi ý: cần ba bản sao của `employees`. Quản lý cấp trên là quản lý **của `m`**, không phải của `e`.

**Lời giải**

```sql
SELECT e.full_name AS nhan_vien,
       m.full_name AS quan_ly,
       mm.full_name AS quan_ly_cap_tren
FROM employees e
LEFT JOIN employees m  ON e.manager_id = m.employee_id
LEFT JOIN employees mm ON m.manager_id = mm.employee_id
ORDER BY e.employee_id;
```

**Kết quả:**

| nhan_vien | quan_ly | quan_ly_cap_tren |
|---|---|---|
| Nguyễn Minh Quân | NULL | NULL |
| Trần Thu Hà | Nguyễn Minh Quân | NULL |
| Lê Hoàng Nam | Nguyễn Minh Quân | NULL |
| Phạm Ngọc Lan | Nguyễn Minh Quân | NULL |
| Võ Đức Thịnh | Nguyễn Minh Quân | NULL |
| Đặng Thị Mai | Trần Thu Hà | Nguyễn Minh Quân |
| Bùi Văn Long | Trần Thu Hà | Nguyễn Minh Quân |
| Hoàng Anh Tuấn | Trần Thu Hà | Nguyễn Minh Quân |
| Ngô Thị Hương | Hoàng Anh Tuấn | Trần Thu Hà |
| Đỗ Quang Huy | Lê Hoàng Nam | Nguyễn Minh Quân |

*… và 7 dòng nữa*

Giám đốc có cả hai cột là `NULL`, bốn trưởng phòng có `quan_ly_cap_tren` là `NULL`, còn Ngô Thị Hương có quản lý cấp trên là Trần Thu Hà. Một lỗi hay gặp là viết `ON e.manager_id = mm.employee_id` cho phép nối thứ hai: khi đó `mm` lại chính là `m`, và hai cột cuối giống hệt nhau.

## Bài 4. Các cặp đồng nghiệp cùng quản lý

Phòng nhân sự muốn ghép những người **có cùng quản lý trực tiếp** thành từng cặp để học hỏi lẫn nhau. Liệt kê mọi cặp: `nguoi_1`, `nguoi_2` và `quan_ly` (tên người quản lý chung). Mỗi cặp chỉ xuất hiện một lần, và không ai được ghép với chính mình. Sắp theo mã quản lý, rồi theo mã của người thứ nhất và người thứ hai.

Gợi ý: hai bản sao `a` và `b` của `employees` khớp với nhau khi `a.manager_id = b.manager_id`. Nhưng điều kiện đó cũng ghép mỗi người với chính mình, và tạo ra mỗi cặp hai lần, (An, Bình) và (Bình, An). Một điều kiện so sánh `employee_id` của hai người sẽ loại được cả hai vấn đề.

**Lời giải**

```sql
SELECT a.full_name AS nguoi_1,
       b.full_name AS nguoi_2,
       m.full_name AS quan_ly
FROM employees a
JOIN employees b ON a.manager_id = b.manager_id
                AND a.employee_id < b.employee_id
JOIN employees m ON a.manager_id = m.employee_id
ORDER BY a.manager_id, a.employee_id, b.employee_id;
```

**Kết quả:**

| nguoi_1 | nguoi_2 | quan_ly |
|---|---|---|
| Trần Thu Hà | Lê Hoàng Nam | Nguyễn Minh Quân |
| Trần Thu Hà | Phạm Ngọc Lan | Nguyễn Minh Quân |
| Trần Thu Hà | Võ Đức Thịnh | Nguyễn Minh Quân |
| Lê Hoàng Nam | Phạm Ngọc Lan | Nguyễn Minh Quân |
| Lê Hoàng Nam | Võ Đức Thịnh | Nguyễn Minh Quân |
| Phạm Ngọc Lan | Võ Đức Thịnh | Nguyễn Minh Quân |
| Đặng Thị Mai | Bùi Văn Long | Trần Thu Hà |
| Đặng Thị Mai | Hoàng Anh Tuấn | Trần Thu Hà |

*… và 6 dòng nữa*

Có 14 cặp. Điều kiện `a.employee_id < b.employee_id` làm hai việc cùng lúc: một người không thể "nhỏ hơn" chính mình, và trong hai cách viết của một cặp, chỉ có một cách thỏa điều kiện. Nếu dùng `<>`, bạn sẽ nhận được 28 dòng, mỗi cặp hai lần; còn nếu không có điều kiện này, kết quả sẽ có 44 dòng, gồm cả những "cặp" một người với chính mình.

Bốn bài, một bảng `employees`, nhưng mỗi lần nó đóng những vai khác nhau. Khi gặp dữ liệu có quan hệ với chính nó, hãy bắt đầu bằng câu hỏi: "mỗi bản sao của bảng đóng vai gì?"
