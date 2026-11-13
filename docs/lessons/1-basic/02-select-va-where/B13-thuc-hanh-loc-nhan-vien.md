# Thực hành: Lọc nhân viên

Phòng nhân sự đang chuẩn bị kỳ xét tăng lương và cần một loạt danh sách từ bảng `employees`. Mỗi danh sách đòi hỏi một kiểu điều kiện lọc khác nhau: danh sách giá trị, khoảng giá trị, tìm theo mẫu chuỗi, và cả những dòng có `NULL`.

Nhắc lại mã phòng ban: 1 là Management, 2 là Sales, 3 là Engineering, 4 là Legal (chưa có ai). Thực tập sinh hiện chưa được phân vào phòng ban nào.

## Bài 1. Nhân viên phòng Sales và Engineering

Liệt kê nhân viên thuộc phòng Sales hoặc Engineering: `full_name`, `department_id`, `job_title`. Dùng `IN`.

Gợi ý: hai phòng có mã 2 và 3.

**Lời giải**

```sql
SELECT full_name, department_id, job_title
FROM employees
WHERE department_id IN (2, 3);
```

Có 6 nhân viên. Một nhầm lẫn hay gặp là viết `IN ('Sales', 'Engineering')`: bảng `employees` chỉ lưu **mã** phòng ban (một con số), còn tên phòng nằm ở bảng `departments`, nên câu lệnh đó báo lỗi chuyển kiểu.

## Bài 2. Diện xét tăng lương

Diện xét tăng lương năm nay gồm những người có lương từ 3000 đến 5000 (tính cả hai mức) **và** vào làm từ ngày 01/01/2019 trở đi. Hiển thị `full_name`, `salary`, `hire_date`.

Gợi ý: điều kiện lương là một khoảng tính cả hai đầu, rất hợp với `BETWEEN`.

**Lời giải**

```sql
SELECT full_name, salary, hire_date
FROM employees
WHERE salary BETWEEN 3000 AND 5000
  AND hire_date >= DATE '2019-01-01';
```

Có 3 người. Câu lệnh có hai từ `AND`, nhưng hệ thống hiểu đúng: `BETWEEN 3000 AND 5000` là một khối, còn `AND` thứ hai nối hai điều kiện. Xuống dòng trước `AND` thứ hai giúp người đọc thấy rõ điều đó. Nếu bạn dùng `salary > 3000 AND salary < 5000`, cả ba người sẽ bị loại: hai người lương đúng 3000 và một người lương đúng 5000.

## Bài 3. Nhân sự bán hàng theo chức danh

Tìm mọi nhân viên có chức danh chứa chữ "sales", **không phân biệt hoa thường** (có người là "Sales Rep", có người là "Head of Sales"). Hiển thị `full_name`, `job_title`.

Gợi ý: đưa `job_title` về chữ thường bằng `LOWER`, rồi so với một mẫu có `%` ở hai bên.

**Lời giải**

```sql
SELECT full_name, job_title
FROM employees
WHERE LOWER(job_title) LIKE '%sales%';
```

Có 3 người. Nếu bỏ `LOWER`, bạn sẽ không tìm thấy ai, vì trong mọi chức danh chữ "S" của "Sales" đều viết hoa.

## Bài 4. Nhân viên ngoài phòng Sales

Liệt kê mọi nhân viên **không** thuộc phòng Sales, **bao gồm cả** người chưa được phân phòng ban. Hiển thị `full_name`, `department_id`.

Gợi ý: `department_id <> 2` có giữ được người có `department_id` là `NULL` không? Nhớ lại bài B10.

**Lời giải**

```sql
SELECT full_name, department_id
FROM employees
WHERE department_id <> 2 OR department_id IS NULL;
```

Có 5 người: 8 nhân viên trừ đi 3 người phòng Sales. Nếu chỉ viết `department_id <> 2`, bạn sẽ nhận 4 dòng, thiếu thực tập sinh, vì `NULL <> 2` là "không biết" và dòng đó bị `WHERE` loại. Đây là tình huống `NULL` quan trọng nhất của chương, và bạn sẽ còn gặp lại nó nhiều lần.
