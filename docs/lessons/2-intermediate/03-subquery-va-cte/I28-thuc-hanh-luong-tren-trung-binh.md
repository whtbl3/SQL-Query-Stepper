# Thực hành: Lương trên trung bình

Kỳ đánh giá lương cuối năm đang đến gần. Phòng nhân sự muốn nhìn bức tranh lương từ nhiều góc: ai đang hưởng lương cao so với cả công ty, ai cao hay thấp so với chính phòng mình, và nếu muốn nâng lương cho những người đang bị trả thấp hẳn so với đồng nghiệp cùng phòng thì cần bao nhiêu tiền.

Mỗi câu hỏi so sánh lương của từng người với một mức "chuẩn". Trước khi viết, hãy tự hỏi: mức chuẩn đó là **một con số chung** cho cả công ty, hay **thay đổi theo từng phòng**? Câu trả lời quyết định bạn cần loại truy vấn con nào.

## Bài 1. Cao hơn mức trung bình của công ty

Liệt kê những người có lương cao hơn mức trung bình của công ty, kèm khoảng chênh lệch (`chenh_lech`, làm tròn đến hàng đơn vị): `full_name`, `salary`, `chenh_lech`. Sắp `chenh_lech` giảm dần.

Gợi ý: mức trung bình của công ty là một giá trị duy nhất, dùng ở cả `WHERE` lẫn `SELECT`.

**Lời giải**

```sql
SELECT full_name, salary,
       ROUND(salary - (SELECT AVG(salary) FROM employees), 0) AS chenh_lech
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY chenh_lech DESC;
```

**Kết quả:**

| full_name | salary | chenh_lech |
|---|---|---|
| Nguyễn Minh Quân | 60000 | 36824.0 |
| Lê Hoàng Nam | 38000 | 14824.0 |
| Trần Thu Hà | 35000 | 11824.0 |
| Phạm Ngọc Lan | 32000 | 8824.0 |
| Đỗ Quang Huy | 28000 | 4824.0 |
| Lý Thanh Tâm | 28000 | 4824.0 |
| Võ Đức Thịnh | 25000 | 1824.0 |

Bảy người, đứng đầu là giám đốc. Truy vấn con xuất hiện hai lần; nếu thấy khó chịu vì phải viết lặp, bạn có thể đưa mức trung bình vào một CTE một dòng và `CROSS JOIN`, như ở bài I26.

## Bài 2. So với mức trung bình của phòng

Với mọi nhân viên **đã có phòng ban**, hiển thị `full_name`, `department_id`, `salary`, lương trung bình của phòng (`luong_tb_phong`) và chênh lệch so với mức đó (`chenh_lech`), cả hai làm tròn đến hàng đơn vị. Sắp theo phòng, rồi lương giảm dần, rồi tên.

Gợi ý: tính lương trung bình theo phòng trong một CTE, rồi nối nó với `employees`.

**Lời giải**

```sql
WITH luong_phong AS (
    SELECT department_id, AVG(salary) AS luong_tb_phong
    FROM employees
    WHERE department_id IS NOT NULL
    GROUP BY department_id
)
SELECT e.full_name, e.department_id, e.salary,
       ROUND(lp.luong_tb_phong, 0) AS luong_tb_phong,
       ROUND(e.salary - lp.luong_tb_phong, 0) AS chenh_lech
FROM employees e
JOIN luong_phong lp ON lp.department_id = e.department_id
ORDER BY e.department_id, e.salary DESC, e.full_name;
```

**Kết quả:**

| full_name | department_id | salary | luong_tb_phong | chenh_lech |
|---|---|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 | 60000.0 | 0.0 |
| Trần Thu Hà | 2 | 35000 | 20000.0 | 15000.0 |
| Hoàng Anh Tuấn | 2 | 22000 | 20000.0 | 2000.0 |
| Bùi Văn Long | 2 | 15000 | 20000.0 | -5000.0 |
| Đặng Thị Mai | 2 | 15000 | 20000.0 | -5000.0 |
| Ngô Thị Hương | 2 | 13000 | 20000.0 | -7000.0 |
| Lê Hoàng Nam | 3 | 38000 | 28500.0 | 9500.0 |
| Lý Thanh Tâm | 3 | 28000 | 28500.0 | -500.0 |

*… và 8 dòng nữa*

Có 16 người. Trong mỗi phòng, các con số `chenh_lech` (trước khi làm tròn) cộng lại đúng bằng 0, vì đó là tính chất của mức trung bình. Hãy để ý phòng Kỹ thuật: hai kỹ sư lương 28000 chỉ thấp hơn mức trung bình của phòng 500, nhưng lại cao hơn mức trung bình của **cả công ty** gần 5000. Một con số có thể "cao" hay "thấp" tùy vào việc bạn so sánh nó với cái gì.

## Bài 3. Khá ở công ty, thấp ở phòng

Ai có lương **cao hơn** mức trung bình của công ty, nhưng lại **thấp hơn** mức trung bình của phòng mình? Hiển thị `full_name`, `department_id`, `salary`, sắp theo `employee_id`.

Gợi ý: hai điều kiện, một so với một giá trị chung, một so với một giá trị thay đổi theo từng người.

**Lời giải**

```sql
SELECT e.full_name, e.department_id, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(salary) FROM employees)
  AND e.salary < (
        SELECT AVG(e2.salary)
        FROM employees e2
        WHERE e2.department_id = e.department_id
      )
ORDER BY e.employee_id;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Đỗ Quang Huy | 3 | 28000 |
| Lý Thanh Tâm | 3 | 28000 |

Đúng hai kỹ sư của phòng Kỹ thuật mà bạn vừa để ý ở Bài 2. Truy vấn con thứ nhất là truy vấn con thường, chỉ cần tính một lần; truy vấn con thứ hai là truy vấn con tương quan, tính theo phòng của từng người. Hai loại có thể đứng cạnh nhau trong cùng một `WHERE`.

## Bài 4. Đề xuất nâng lương

Phòng nhân sự đề xuất: ai đang có lương **thấp hơn 80%** mức trung bình của phòng mình thì được nâng lên đúng bằng 80% mức đó. Liệt kê những người được đề xuất: `full_name`, `department_id`, `salary`, mức lương đề xuất (`muc_de_xuat`) và số tiền cần tăng (`can_tang`), cả hai làm tròn đến hàng đơn vị. Sắp `can_tang` giảm dần, rồi theo tên.

Gợi ý: dùng lại CTE `luong_phong` của Bài 2; điều kiện lọc là `e.salary < 0.8 * lp.luong_tb_phong`.

**Lời giải**

```sql
WITH luong_phong AS (
    SELECT department_id, AVG(salary) AS luong_tb_phong
    FROM employees
    WHERE department_id IS NOT NULL
    GROUP BY department_id
)
SELECT e.full_name, e.department_id, e.salary,
       ROUND(0.8 * lp.luong_tb_phong, 0) AS muc_de_xuat,
       ROUND(0.8 * lp.luong_tb_phong - e.salary, 0) AS can_tang
FROM employees e
JOIN luong_phong lp ON lp.department_id = e.department_id
WHERE e.salary < 0.8 * lp.luong_tb_phong
ORDER BY can_tang DESC, e.full_name;
```

**Kết quả:**

| full_name | department_id | salary | muc_de_xuat | can_tang |
|---|---|---|---|---|
| Ngô Thị Hương | 2 | 13000 | 16000.0 | 3000.0 |
| Trịnh Bảo Ngọc | 3 | 20000 | 22800.0 | 2800.0 |
| Châu Ngọc Ánh | 5 | 11000 | 12533.0 | 1533.0 |
| Huỳnh Văn Phúc | 5 | 11000 | 12533.0 | 1533.0 |
| Bùi Văn Long | 2 | 15000 | 16000.0 | 1000.0 |
| Đặng Thị Mai | 2 | 15000 | 16000.0 | 1000.0 |
| Mai Thùy Linh | 4 | 17000 | 17867.0 | 867.0 |

Bảy người được đề xuất. Giám đốc tài chính chắc chắn sẽ hỏi tiếp: "Tổng cộng mỗi tháng tốn thêm bao nhiêu?" Câu trả lời chỉ cần thêm một bước: giữ nguyên CTE, và thay câu lệnh chính bằng `SELECT ROUND(SUM(0.8 * lp.luong_tb_phong - e.salary), 0) …` với cùng `FROM`, `JOIN` và `WHERE`. Kết quả là khoảng 11733 nghìn đồng mỗi tháng.

Bốn bài, bốn mức chuẩn khác nhau, nhưng cùng một kỹ thuật: tính mức chuẩn ở một nơi riêng, bằng truy vấn con hoặc CTE, rồi đặt nó cạnh từng dòng để so sánh.
