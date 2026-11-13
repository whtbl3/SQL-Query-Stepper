# Thực hành: Thống kê nhân viên

Ban Giám đốc chuẩn bị họp tổng kết cuối năm và cần một trang "sức khỏe nhân sự" gồm các chỉ số quan trọng về đội ngũ. Mỗi bài dưới đây là một ô số liệu trên trang đó. Hãy chọn đúng hàm tổng hợp, và đúng cách đếm, cho từng chỉ số. Lương tính bằng nghìn đồng.

## Bài 1. Tổng quan nhân sự

Trong một câu lệnh, tính số nhân viên (`so_nv`), quỹ lương tháng (`quy_luong`), lương trung bình làm tròn đến hàng đơn vị (`luong_tb`), lương cao nhất (`luong_cao_nhat`) và lương thấp nhất (`luong_thap_nhat`).

Gợi ý: năm hàm tổng hợp trong cùng một `SELECT`, không cần `WHERE`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_nv,
       SUM(salary) AS quy_luong,
       ROUND(AVG(salary), 0) AS luong_tb,
       MAX(salary) AS luong_cao_nhat,
       MIN(salary) AS luong_thap_nhat
FROM employees;
```

**Kết quả:**

| so_nv | quy_luong | luong_tb | luong_cao_nhat | luong_thap_nhat |
|---|---|---|---|---|
| 17 | 394000 | 23176.0 | 60000 | 6000 |

Công ty có 17 người với quỹ lương 394 triệu đồng mỗi tháng. Nếu bạn dùng `COUNT(phone)` cho số nhân viên, bạn sẽ nhận 13, là số người **có số điện thoại**.

## Bài 2. Chỉ số phòng Kinh doanh

Với phòng Kinh doanh (2), tính số nhân viên (`so_nv`), lương trung bình làm tròn 1 chữ số (`luong_tb`), và số người đã có số điện thoại (`co_sdt`).

Gợi ý: lọc `department_id = 2`; số người có số điện thoại là `COUNT(phone)`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_nv,
       ROUND(AVG(salary), 1) AS luong_tb,
       COUNT(phone) AS co_sdt
FROM employees
WHERE department_id = 2;
```

**Kết quả:**

| so_nv | luong_tb | co_sdt |
|---|---|---|
| 5 | 20000.0 | 4 |

Phòng có 5 người, lương trung bình 20 triệu, 4 người đã có số điện thoại. Một cách làm sai hay gặp là thêm `phone IS NOT NULL` vào `WHERE` để tính cột `co_sdt`: điều kiện đó loại người không có số điện thoại khỏi **mọi** cột, kể cả `so_nv` và `luong_tb`. `COUNT(phone)` giải quyết gọn trong một câu.

## Bài 3. Độ phủ phòng ban

Trong một câu lệnh, tính số phòng ban đang có nhân viên (`so_phong_co_nv`) và số nhân viên **chưa** được phân phòng ban (`chua_co_phong`).

Gợi ý: số phòng khác nhau là `COUNT(DISTINCT department_id)`; số người chưa có phòng bằng tổng số người trừ đi số người đã có phòng.

**Lời giải**

```sql
SELECT COUNT(DISTINCT department_id) AS so_phong_co_nv,
       COUNT(*) - COUNT(department_id) AS chua_co_phong
FROM employees;
```

**Kết quả:**

| so_phong_co_nv | chua_co_phong |
|---|---|
| 5 | 1 |

Có 5 phòng ban đang có người, và 1 nhân viên chưa có phòng. Nếu bạn đếm trên bảng `departments`, bạn sẽ nhận 6, là số phòng ban của công ty, kể cả phòng Pháp chế chưa có ai.

## Bài 4. Nhân viên mới từ năm 2020

Với những nhân viên vào làm từ ngày 01/01/2020 trở đi, tính số người (`so_nv_moi`), lương trung bình làm tròn 1 chữ số (`luong_tb`), và ngày vào làm gần nhất (`vao_lam_gan_nhat`).

Gợi ý: lọc theo `hire_date`; ngày gần nhất là ngày lớn nhất.

**Lời giải**

```sql
SELECT COUNT(*) AS so_nv_moi,
       ROUND(AVG(salary), 1) AS luong_tb,
       MAX(hire_date) AS vao_lam_gan_nhat
FROM employees
WHERE hire_date >= DATE '2020-01-01';
```

**Kết quả:**

| so_nv_moi | luong_tb | vao_lam_gan_nhat |
|---|---|---|
| 9 | 15444.4 | 2024-07-01 |

Có 9 nhân viên mới, lương trung bình khoảng 15,4 triệu, thấp hơn mức trung bình toàn công ty. Nhưng đừng vội kết luận "nhân viên mới bị trả lương thấp": nhóm này chủ yếu là các vị trí cấp dưới. Một so sánh công bằng cần đặt những người cùng chức danh cạnh nhau, và bạn sẽ làm được điều đó với `GROUP BY` ở chương sau.
