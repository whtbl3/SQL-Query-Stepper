# Thực hành: Phòng ban lương cao

Hội đồng lương đang rà soát chính sách đãi ngộ giữa các phòng ban, và họ đặt ra rất nhiều câu hỏi dạng "phòng nào…". Tin vui là tất cả đều trả lời được bằng cùng một khung: `GROUP BY department_id` cộng với một điều kiện nhóm phù hợp. Điểm khó là chọn đúng hàm tổng hợp cho từng câu hỏi.

## Bài 1. Phòng có lương trung bình trên 25 triệu

Những phòng ban nào có lương trung bình trên 25000? Hiển thị `department_id` và `luong_tb` (làm tròn 1 chữ số), sắp `luong_tb` giảm dần.

Gợi ý: `HAVING AVG(salary) > 25000`; chỉ làm tròn ở `SELECT`, còn điều kiện thì dùng giá trị gốc.

**Lời giải**

```sql
SELECT department_id, ROUND(AVG(salary), 1) AS luong_tb
FROM employees
GROUP BY department_id
HAVING AVG(salary) > 25000
ORDER BY luong_tb DESC;
```

**Kết quả:**

| department_id | luong_tb |
|---|---|
| 1 | 60000.0 |
| 3 | 28500.0 |

Hai phòng thỏa điều kiện: Ban Giám đốc và phòng Kỹ thuật. Một nhầm lẫn hay gặp là viết `WHERE salary > 25000 GROUP BY department_id`: câu đó giữ lại những **người** lương trên 25000 rồi tính trung bình của riêng họ, chứ không phải trung bình của **cả phòng**.

## Bài 2. Phòng đủ đông và lương khá

Tìm những phòng ban có **ít nhất 3 nhân viên** và **lương trung bình từ 20000 trở lên**. Hiển thị `department_id`, `so_nv` và `luong_tb` (làm tròn 0 chữ số).

Gợi ý: hai điều kiện nhóm, ghép bằng `AND` trong `HAVING`.

**Lời giải**

```sql
SELECT department_id, COUNT(*) AS so_nv, ROUND(AVG(salary), 0) AS luong_tb
FROM employees
GROUP BY department_id
HAVING COUNT(*) >= 3 AND AVG(salary) >= 20000
ORDER BY department_id;
```

**Kết quả:**

| department_id | so_nv | luong_tb |
|---|---|---|
| 2 | 5 | 20000.0 |
| 3 | 4 | 28500.0 |
| 4 | 3 | 22333.0 |

Ba phòng thỏa điều kiện: 2, 3 và 4. Nếu dùng `OR` thay vì `AND`, bạn sẽ nhận 5 dòng, vì phòng 1 (chỉ một người) và phòng 5 (lương thấp) cũng lọt vào.

## Bài 3. Phòng có người lương trên 30 triệu

Những phòng ban nào có **ít nhất một người** lương trên 30000? Hiển thị `department_id` và `luong_cao_nhat`.

Gợi ý: "có ít nhất một người lương trên 30000" tương đương với "lương cao nhất của phòng trên 30000".

**Lời giải**

```sql
SELECT department_id, MAX(salary) AS luong_cao_nhat
FROM employees
GROUP BY department_id
HAVING MAX(salary) > 30000
ORDER BY department_id;
```

**Kết quả:**

| department_id | luong_cao_nhat |
|---|---|
| 1 | 60000 |
| 2 | 35000 |
| 3 | 38000 |
| 4 | 32000 |

Bốn phòng có ít nhất một người lương trên 30 triệu, chính là các phòng có trưởng phòng lương cao. Viết `HAVING salary > 30000` sẽ báo lỗi, vì `salary` không phải cột nhóm; điều kiện trên nhóm phải được diễn đạt bằng một hàm tổng hợp.

## Bài 4. Phòng có chênh lệch lương lớn nhất

Trong những phòng có từ 2 nhân viên trở lên, phòng nào có chênh lệch giữa lương cao nhất và lương thấp nhất lớn nhất? Hiển thị `department_id` và `chenh_lech`.

Gợi ý: chênh lệch bằng `MAX(salary) - MIN(salary)`; loại phòng chỉ có một người bằng `HAVING COUNT(*) >= 2`; sắp giảm dần rồi lấy một dòng.

**Lời giải**

```sql
SELECT department_id, MAX(salary) - MIN(salary) AS chenh_lech
FROM employees
GROUP BY department_id
HAVING COUNT(*) >= 2
ORDER BY chenh_lech DESC
LIMIT 1;
```

**Kết quả:**

| department_id | chenh_lech |
|---|---|
| 2 | 22000 |

Phòng Kinh doanh có khoảng cách lương lớn nhất, 22 triệu đồng giữa trưởng phòng và nhân viên lương thấp nhất. Điều kiện `HAVING COUNT(*) >= 2` không làm thay đổi kết quả ở đây, nhưng nó giúp câu trả lời đúng với ý đề: một phòng chỉ có một người thì luôn có chênh lệch bằng 0.
