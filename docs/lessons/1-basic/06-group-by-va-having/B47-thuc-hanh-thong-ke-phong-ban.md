# Thực hành: Thống kê phòng ban

Phòng nhân sự cần một bảng số liệu theo từng phòng ban cho buổi họp tổng kết. Ở khóa Basic, bạn làm việc với **mã** phòng ban (`department_id`); tên phòng nằm ở bảng `departments` và sẽ được nối vào ở khóa Intermediate. Nhắc lại: 1 là Ban Giám đốc, 2 là Kinh doanh, 3 là Kỹ thuật, 4 là Marketing, 5 là Kho vận, và `NULL` là nhóm chưa được phân phòng.

Bài số 3 trong phần này có một "bất ngờ" nho nhỏ về con số trung bình. Hãy làm đến cuối nhé.

## Bài 1. Bảng tổng hợp theo phòng ban

Với mỗi phòng ban, kể cả nhóm chưa phân phòng, hiển thị `department_id`, số nhân viên (`so_nv`), lương trung bình làm tròn đến hàng đơn vị (`luong_tb`), lương cao nhất (`luong_max`) và lương thấp nhất (`luong_min`). Sắp theo `department_id`, nhóm chưa phân phòng ở cuối.

Gợi ý: nhóm theo `department_id`; nhóm `NULL` sẽ tự xuất hiện. Dùng bốn hàm tổng hợp và `NULLS LAST`.

**Lời giải**

```sql
SELECT department_id,
       COUNT(*) AS so_nv,
       ROUND(AVG(salary), 0) AS luong_tb,
       MAX(salary) AS luong_max,
       MIN(salary) AS luong_min
FROM employees
GROUP BY department_id
ORDER BY department_id NULLS LAST;
```

**Kết quả:**

| department_id | so_nv | luong_tb | luong_max | luong_min |
|---|---|---|---|---|
| 1 | 1 | 60000.0 | 60000 | 60000 |
| 2 | 5 | 20000.0 | 35000 | 13000 |
| 3 | 4 | 28500.0 | 38000 | 20000 |
| 4 | 3 | 22333.0 | 32000 | 17000 |
| 5 | 3 | 15667.0 | 25000 | 11000 |
| NULL | 1 | 6000.0 | 6000 | 6000 |

Bảng có 6 dòng: 5 phòng ban và nhóm chưa phân phòng. Nếu thêm `full_name` vào `SELECT`, câu lệnh sẽ báo lỗi, vì mỗi phòng có nhiều nhân viên.

## Bài 2. Ba phòng có quỹ lương lớn nhất

Hiển thị 3 phòng ban (không tính nhóm chưa phân phòng) có tổng quỹ lương tháng lớn nhất: `department_id`, `quy_luong`, `so_nv`.

Gợi ý: loại nhóm `NULL` bằng `WHERE`; quỹ lương là `SUM(salary)`; sắp giảm dần rồi `LIMIT 3`.

**Lời giải**

```sql
SELECT department_id, SUM(salary) AS quy_luong, COUNT(*) AS so_nv
FROM employees
WHERE department_id IS NOT NULL
GROUP BY department_id
ORDER BY quy_luong DESC
LIMIT 3;
```

**Kết quả:**

| department_id | quy_luong | so_nv |
|---|---|---|
| 3 | 114000 | 4 |
| 2 | 100000 | 5 |
| 4 | 67000 | 3 |

Phòng Kỹ thuật có quỹ lương lớn nhất, rồi đến phòng Kinh doanh và phòng Marketing. Hãy để ý: phòng 1 có lương **trung bình** cao nhất nhưng không lọt vào top quỹ lương, vì phòng chỉ có một người.

## Bài 3. Trung bình của trung bình

Không tính nhóm chưa phân phòng. (a) Tính lương trung bình của **từng phòng**. (b) Tính lương trung bình của **toàn bộ** nhân viên đã có phòng. (c) Lấy trung bình cộng 5 con số ở câu (a) bằng tay, rồi so với kết quả câu (b). Vì sao hai con số khác nhau?

Ở câu (a), hiển thị `department_id`, số nhân viên (`so_nv`) và lương trung bình (`luong_tb`) làm tròn đến một chữ số thập phân.

Gợi ý: (a) dùng `GROUP BY`; (b) không dùng `GROUP BY`. Ở câu (c), mỗi phòng được tính "một phiếu", dù phòng đó có 1 người hay 5 người.

**Câu hỏi về kết quả**

Vì sao trung bình cộng các lương trung bình của từng phòng lại khác lương trung bình của toàn bộ nhân viên?

- A. Vì lương trung bình từng phòng đã bị làm tròn
- B. Vì mỗi phòng được tính nặng như nhau, dù số người khác nhau
- C. Vì có nhân viên chưa có phòng ban

**Đáp án: B.**

**Lời giải**

(a)

```sql
SELECT department_id, COUNT(*) AS so_nv, ROUND(AVG(salary), 1) AS luong_tb
FROM employees
WHERE department_id IS NOT NULL
GROUP BY department_id
ORDER BY department_id;
```

**Kết quả:**

| department_id | so_nv | luong_tb |
|---|---|---|
| 1 | 1 | 60000.0 |
| 2 | 5 | 20000.0 |
| 3 | 4 | 28500.0 |
| 4 | 3 | 22333.3 |
| 5 | 3 | 15666.7 |

(b)

```sql
SELECT AVG(salary) AS luong_tb_toan_bo
FROM employees
WHERE department_id IS NOT NULL;
```

**Kết quả:**

| luong_tb_toan_bo |
|---|
| 24250.0 |

(c) (60000 + 20000 + 28500 + 22333,3 + 15666,7) / 5 = 29300, cao hơn hẳn con số 24250 ở câu (b).

Sự khác biệt đến từ **trọng số**. Lấy trung bình của các trung bình là coi mỗi phòng nặng như nhau: phòng 1 chỉ có một người lương 60000, nhưng "kéo" con số lên mạnh ngang với phòng 2 có tới 5 người. Lương trung bình thật của công ty phải bằng tổng lương chia cho tổng số người, đúng như câu (b). Bài học: đừng bao giờ lấy trung bình của các con số trung bình khi các nhóm có kích thước khác nhau.

## Bài 4. Phòng ban có nhiều chức danh

Những phòng ban nào có từ 3 chức danh khác nhau trở lên? Hiển thị `department_id`, `so_chuc_danh` và `so_nv`.

Gợi ý: đếm số chức danh khác nhau bằng `COUNT(DISTINCT job_title)`, và đặt điều kiện trên số đếm ở `HAVING`.

**Lời giải**

```sql
SELECT department_id, COUNT(DISTINCT job_title) AS so_chuc_danh, COUNT(*) AS so_nv
FROM employees
GROUP BY department_id
HAVING COUNT(DISTINCT job_title) >= 3
ORDER BY department_id;
```

**Kết quả:**

| department_id | so_chuc_danh | so_nv |
|---|---|---|
| 2 | 3 | 5 |
| 3 | 3 | 4 |

Hai phòng Kinh doanh và Kỹ thuật có 3 chức danh khác nhau. Nếu bạn viết `HAVING COUNT(job_title) >= 3`, bạn sẽ nhận 4 dòng, vì đó là điều kiện trên số **người** có chức danh, không phải số chức danh **khác nhau**.
