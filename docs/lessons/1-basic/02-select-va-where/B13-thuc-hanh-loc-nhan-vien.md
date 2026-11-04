# Thực hành: Lọc nhân viên

Phòng nhân sự đang chuẩn bị kỳ xét tăng lương và cần một loạt danh sách từ bảng `employees`. Mỗi danh sách đòi hỏi một kiểu điều kiện lọc khác nhau: danh sách giá trị, khoảng giá trị, tìm theo mẫu chuỗi, và cả những dòng có `NULL`.

Nhắc lại mã phòng ban: 1 là Ban Giám đốc, 2 là Kinh doanh, 3 là Kỹ thuật, 4 là Marketing, 5 là Kho vận. Thực tập sinh hiện chưa được phân vào phòng ban nào.

## Bài 1. Nhân viên khối kinh doanh và kho vận

Liệt kê nhân viên thuộc phòng Kinh doanh hoặc Kho vận: `full_name`, `department_id`, `job_title`. Dùng `IN`.

Gợi ý: hai phòng có mã 2 và 5.

**Lời giải**

```sql
SELECT full_name, department_id, job_title
FROM employees
WHERE department_id IN (2, 5);
```

**Kết quả:**

| full_name | department_id | job_title |
|---|---|---|
| Trần Thu Hà | 2 | Trưởng phòng Kinh doanh |
| Võ Đức Thịnh | 5 | Trưởng kho |
| Đặng Thị Mai | 2 | Nhân viên kinh doanh |
| Bùi Văn Long | 2 | Nhân viên kinh doanh |
| Hoàng Anh Tuấn | 2 | Trưởng nhóm kinh doanh |
| Ngô Thị Hương | 2 | Nhân viên kinh doanh |
| Huỳnh Văn Phúc | 5 | Nhân viên kho |
| Châu Ngọc Ánh | 5 | Nhân viên kho |

Có 8 nhân viên. Một nhầm lẫn hay gặp là viết `IN ('Kinh doanh', 'Kho vận')`: bảng `employees` chỉ lưu **mã** phòng ban (một con số), còn tên phòng nằm ở bảng `departments`, nên câu lệnh đó báo lỗi chuyển kiểu.

## Bài 2. Diện xét tăng lương

Diện xét tăng lương năm nay gồm những người có lương từ 15000 đến 25000 (tính cả hai mức) **và** vào làm từ ngày 01/01/2019 trở đi. Hiển thị `full_name`, `salary`, `hire_date`.

Gợi ý: điều kiện lương là một khoảng tính cả hai đầu, rất hợp với `BETWEEN`.

**Lời giải**

```sql
SELECT full_name, salary, hire_date
FROM employees
WHERE salary BETWEEN 15000 AND 25000
  AND hire_date >= DATE '2019-01-01';
```

**Kết quả:**

| full_name | salary | hire_date |
|---|---|---|
| Đặng Thị Mai | 15000 | 2019-04-01 |
| Bùi Văn Long | 15000 | 2020-07-15 |
| Trịnh Bảo Ngọc | 20000 | 2022-09-05 |
| Phan Gia Bảo | 18000 | 2021-01-04 |
| Mai Thùy Linh | 17000 | 2023-06-19 |

Có 5 người. Câu lệnh có hai từ `AND`, nhưng hệ thống hiểu đúng: `BETWEEN 15000 AND 25000` là một khối, còn `AND` thứ hai nối hai điều kiện. Xuống dòng trước `AND` thứ hai giúp người đọc thấy rõ điều đó. Nếu bạn dùng `salary > 15000 AND salary < 25000`, hai người lương đúng 15000 sẽ bị loại.

## Bài 3. Nhân sự khối kinh doanh theo chức danh

Tìm mọi nhân viên có chức danh chứa cụm "kinh doanh", **không phân biệt hoa thường** (có người ghi "Kinh doanh", có người ghi "kinh doanh"). Hiển thị `full_name`, `job_title`.

Gợi ý: đưa `job_title` về chữ thường bằng `LOWER`, rồi so với một mẫu có `%` ở hai bên.

**Lời giải**

```sql
SELECT full_name, job_title
FROM employees
WHERE LOWER(job_title) LIKE '%kinh doanh%';
```

**Kết quả:**

| full_name | job_title |
|---|---|
| Trần Thu Hà | Trưởng phòng Kinh doanh |
| Đặng Thị Mai | Nhân viên kinh doanh |
| Bùi Văn Long | Nhân viên kinh doanh |
| Hoàng Anh Tuấn | Trưởng nhóm kinh doanh |
| Ngô Thị Hương | Nhân viên kinh doanh |

Có 5 người. Nếu bỏ `LOWER`, bạn sẽ mất "Trưởng phòng Kinh doanh" vì chữ K viết hoa.

## Bài 4. Nhân viên ngoài phòng Kinh doanh

Liệt kê mọi nhân viên **không** thuộc phòng Kinh doanh, **bao gồm cả** người chưa được phân phòng ban. Hiển thị `full_name`, `department_id`.

Gợi ý: `department_id <> 2` có giữ được người có `department_id` là `NULL` không? Nhớ lại bài B10.

**Lời giải**

```sql
SELECT full_name, department_id
FROM employees
WHERE department_id <> 2 OR department_id IS NULL;
```

**Kết quả:**

| full_name | department_id |
|---|---|
| Nguyễn Minh Quân | 1 |
| Lê Hoàng Nam | 3 |
| Phạm Ngọc Lan | 4 |
| Võ Đức Thịnh | 5 |
| Đỗ Quang Huy | 3 |
| Lý Thanh Tâm | 3 |
| Trịnh Bảo Ngọc | 3 |
| Phan Gia Bảo | 4 |
| Mai Thùy Linh | 4 |
| Huỳnh Văn Phúc | 5 |
| Châu Ngọc Ánh | 5 |
| Tạ Minh Khoa | NULL |

Có 12 người: 17 nhân viên trừ đi 5 người phòng Kinh doanh. Nếu chỉ viết `department_id <> 2`, bạn sẽ nhận 11 dòng, thiếu thực tập sinh, vì `NULL <> 2` là "không biết" và dòng đó bị `WHERE` loại. Đây là tình huống `NULL` quan trọng nhất của chương, và bạn sẽ còn gặp lại nó nhiều lần.
