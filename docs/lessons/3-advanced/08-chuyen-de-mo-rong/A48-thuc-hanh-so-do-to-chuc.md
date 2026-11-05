# Thực hành: Sơ đồ tổ chức

Công ty chuẩn bị kỳ đánh giá cơ cấu tổ chức cuối năm. Phòng nhân sự cần bốn thứ: một sơ đồ tổ chức đầy đủ để in ra, quỹ lương của từng khối, một lần kiểm tra xem cây tổ chức có chỗ nào bất thường không, và một công cụ nhỏ trả lời câu hỏi thường gặp nhất khi có tranh chấp giữa hai nhân viên: "chuyện này phải lên tới ai mới được giải quyết?".

Mọi thông tin đều nằm trong cột `manager_id` của bảng `employees`, và mọi câu trả lời đều cần đến CTE đệ quy của bài A43 và A44.

## Bài 1. Sơ đồ tổ chức đầy đủ

In sơ đồ tổ chức của toàn công ty: mỗi người thụt lề theo cấp, đứng ngay dưới người quản lý của mình, kèm tên phòng ban (hoặc `'(Chưa phân phòng)'`) và số người báo cáo **trực tiếp** cho người đó.

Gợi ý: duyệt cây với cột đường dẫn như ở bài A44; số người báo cáo trực tiếp là một phép gộp nhóm thông thường trên `manager_id`, đặt trong một CTE riêng rồi nối vào bằng `LEFT JOIN`.

**Lời giải**

```sql
WITH RECURSIVE cay AS (
    SELECT employee_id, full_name, department_id, 1 AS cap,
           CAST(full_name AS VARCHAR) AS duong_dan
    FROM employees
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, e.department_id, c.cap + 1,
           c.duong_dan || ' > ' || e.full_name
    FROM employees e
    JOIN cay c ON e.manager_id = c.employee_id
),
truc_tiep AS (
    SELECT manager_id, COUNT(*) AS so_bao_cao
    FROM employees
    WHERE manager_id IS NOT NULL
    GROUP BY manager_id
)
SELECT REPEAT('— ', c.cap - 1) || c.full_name AS so_do,
       COALESCE(d.department_name, '(Chưa phân phòng)') AS phong_ban,
       COALESCE(t.so_bao_cao, 0) AS bao_cao_truc_tiep
FROM cay c
LEFT JOIN departments d ON d.department_id = c.department_id
LEFT JOIN truc_tiep t ON t.manager_id = c.employee_id
ORDER BY c.duong_dan;
```

**Kết quả:**

| so_do | phong_ban | bao_cao_truc_tiep |
|---|---|---|
| Nguyễn Minh Quân | Ban Giám đốc | 4 |
| — Lê Hoàng Nam | Kỹ thuật | 3 |
| — — Lý Thanh Tâm | Kỹ thuật | 0 |
| — — Tạ Minh Khoa | (Chưa phân phòng) | 0 |
| — — Đỗ Quang Huy | Kỹ thuật | 1 |
| — — — Trịnh Bảo Ngọc | Kỹ thuật | 0 |
| — Phạm Ngọc Lan | Marketing | 2 |
| — — Mai Thùy Linh | Marketing | 0 |
| — — Phan Gia Bảo | Marketing | 0 |
| — Trần Thu Hà | Kinh doanh | 3 |
| — — Bùi Văn Long | Kinh doanh | 0 |
| — — Hoàng Anh Tuấn | Kinh doanh | 1 |
| — — — Ngô Thị Hương | Kinh doanh | 0 |
| — — Đặng Thị Mai | Kinh doanh | 0 |
| — Võ Đức Thịnh | Kho vận | 2 |
| — — Châu Ngọc Ánh | Kho vận | 0 |
| — — Huỳnh Văn Phúc | Kho vận | 0 |

Giám đốc có 4 người báo cáo trực tiếp; Lê Hoàng Nam và Trần Thu Hà mỗi người 3, kể cả trưởng nhóm của mình; mười người ở cuối các nhánh không quản lý ai. Hai `LEFT JOIN` đều cần thiết: thiếu cái thứ nhất, thực tập sinh biến mất khỏi sơ đồ vì không có phòng ban; thiếu cái thứ hai, mọi người không quản lý ai cũng biến mất.

## Bài 2. Quỹ lương theo khối

Mỗi trưởng phòng báo cáo trực tiếp cho giám đốc phụ trách một **khối**, gồm chính người đó và mọi cấp dưới, trực tiếp hay gián tiếp. Với mỗi khối, hãy cho biết số người, quỹ lương và lương trung bình, khối có quỹ lương lớn nhất đứng đầu.

Làm tròn lương trung bình đến hàng đơn vị.

Gợi ý: kỹ thuật "mỗi người là gốc của cây con của mình" ở bài A44, nhưng phần mỏ neo chỉ gồm những người có `manager_id = 1`.

**Lời giải**

```sql
WITH RECURSIVE khoi AS (
    SELECT employee_id AS truong_khoi, employee_id AS nhan_vien
    FROM employees
    WHERE manager_id = 1
    UNION ALL
    SELECT k.truong_khoi, e.employee_id
    FROM employees e
    JOIN khoi k ON e.manager_id = k.nhan_vien
)
SELECT t.full_name AS truong_khoi,
       COUNT(*) AS so_nguoi,
       SUM(e.salary) AS quy_luong,
       ROUND(AVG(e.salary), 0) AS luong_tb
FROM khoi k
JOIN employees t ON t.employee_id = k.truong_khoi
JOIN employees e ON e.employee_id = k.nhan_vien
GROUP BY t.full_name
ORDER BY quy_luong DESC;
```

**Kết quả:**

| truong_khoi | so_nguoi | quy_luong | luong_tb |
|---|---|---|---|
| Lê Hoàng Nam | 5 | 120000 | 24000.0 |
| Trần Thu Hà | 5 | 100000 | 20000.0 |
| Phạm Ngọc Lan | 3 | 67000 | 22333.0 |
| Võ Đức Thịnh | 3 | 47000 | 15667.0 |

Khối của Lê Hoàng Nam có quỹ lương lớn nhất, 120000, với 5 người, trong đó có thực tập sinh Tạ Minh Khoa. Đây là điểm khác biệt quan trọng so với một báo cáo theo phòng ban: thực tập sinh không thuộc phòng nào, nhưng thuộc khối của người quản lý mình, nên báo cáo theo khối tính đủ cả 16 nhân viên dưới quyền giám đốc. Cộng bốn khối với lương của giám đốc, bạn được đúng tổng quỹ lương của công ty.

## Bài 3. Kiểm tra sức khỏe của cây

Một cây tổ chức "khỏe" có hai tính chất: mọi nhân viên đều đi được từ giám đốc xuống, tức không ai bị lạc khỏi cây hay bị kẹt trong một vòng lặp; và nhân viên thường thuộc cùng phòng ban với người quản lý của mình. Hãy kiểm tra cả hai: so số người tìm thấy khi duyệt cây với tổng số nhân viên, rồi liệt kê những người mà người quản lý **không phải** giám đốc, nhưng lại thuộc phòng ban khác hoặc chưa có phòng ban.

Gợi ý: những người bị lạc khỏi cây, hay nằm trong một vòng lặp không chạm tới giám đốc, sẽ không bao giờ được tìm thấy khi duyệt từ gốc.

**Lời giải**

```sql
WITH RECURSIVE cay AS (
    SELECT employee_id FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id
    FROM employees e
    JOIN cay c ON e.manager_id = c.employee_id
)
SELECT (SELECT COUNT(*) FROM cay) AS tim_thay_tu_goc,
       (SELECT COUNT(*) FROM employees) AS tong_nhan_vien;
```

**Kết quả:**

| tim_thay_tu_goc | tong_nhan_vien |
|---|---|
| 17 | 17 |

```sql
SELECT e.employee_id, e.full_name, m.full_name AS quan_ly
FROM employees e
JOIN employees m ON m.employee_id = e.manager_id
WHERE m.manager_id IS NOT NULL
  AND (e.department_id <> m.department_id OR e.department_id IS NULL);
```

**Kết quả:**

| employee_id | full_name | quan_ly |
|---|---|---|
| 17 | Tạ Minh Khoa | Lê Hoàng Nam |

Cả 17 nhân viên đều được tìm thấy từ gốc: cây liền một khối, không có chu trình. Chỉ một trường hợp báo cáo chéo: thực tập sinh Tạ Minh Khoa báo cáo cho trưởng phòng Kỹ thuật nhưng chưa thuộc phòng nào. Đây không hẳn là lỗi, nhưng là một việc cần làm rõ trước kỳ đánh giá: thực tập sinh có nên được xếp vào phòng Kỹ thuật không? Điều kiện `e.department_id IS NULL` là bắt buộc: chỉ với `<>`, so sánh với `NULL` là "không biết", và trường hợp duy nhất đáng chú ý sẽ bị bỏ sót.

## Bài 4. Ai giải quyết được tranh chấp?

Khi hai nhân viên có bất đồng mà không tự giải quyết được, vụ việc được chuyển lên **người quản lý chung gần nhất** của cả hai. Hãy tìm người đó cho Ngô Thị Hương (mã 9) và Trịnh Bảo Ngọc (mã 12), rồi cho Ngô Thị Hương và Đặng Thị Mai (mã 6). Hiển thị cả khoảng cách, tính bằng số cấp, từ mỗi người lên tới người quản lý chung.

Với cặp đầu tiên, hiển thị `employee_id` và `full_name` của người quản lý chung, cùng khoảng cách từ người thứ nhất (`tu_nguoi_thu_nhat`) và từ người thứ hai (`tu_nguoi_thu_hai`).

Gợi ý: hai CTE đệ quy đi **lên**, mỗi CTE cho một người, giữ cả chính người đó với khoảng cách 0. Người quản lý chung là người xuất hiện trong cả hai chuỗi; người gần nhất có tổng khoảng cách nhỏ nhất.

**Lời giải**

```sql
WITH RECURSIVE
tren_a AS (
    SELECT employee_id, manager_id, 0 AS khoang_cach
    FROM employees WHERE employee_id = 9
    UNION ALL
    SELECT e.employee_id, e.manager_id, t.khoang_cach + 1
    FROM employees e JOIN tren_a t ON e.employee_id = t.manager_id
),
tren_b AS (
    SELECT employee_id, manager_id, 0 AS khoang_cach
    FROM employees WHERE employee_id = 12
    UNION ALL
    SELECT e.employee_id, e.manager_id, t.khoang_cach + 1
    FROM employees e JOIN tren_b t ON e.employee_id = t.manager_id
)
SELECT a.employee_id, x.full_name,
       a.khoang_cach AS tu_nguoi_thu_nhat,
       b.khoang_cach AS tu_nguoi_thu_hai
FROM tren_a a
JOIN tren_b b ON b.employee_id = a.employee_id
JOIN employees x ON x.employee_id = a.employee_id
ORDER BY a.khoang_cach + b.khoang_cach
LIMIT 1;
```

**Kết quả:**

| employee_id | full_name | tu_nguoi_thu_nhat | tu_nguoi_thu_hai |
|---|---|---|---|
| 1 | Nguyễn Minh Quân | 3 | 3 |

Với hai người ở hai khối khác nhau, vụ việc phải lên tới tận giám đốc, cách mỗi người 3 cấp. Đổi mã 12 thành 6 ở phần mỏ neo của `tren_b`:

```sql
WITH RECURSIVE
tren_a AS (
    SELECT employee_id, manager_id, 0 AS khoang_cach
    FROM employees WHERE employee_id = 9
    UNION ALL
    SELECT e.employee_id, e.manager_id, t.khoang_cach + 1
    FROM employees e JOIN tren_a t ON e.employee_id = t.manager_id
),
tren_b AS (
    SELECT employee_id, manager_id, 0 AS khoang_cach
    FROM employees WHERE employee_id = 6
    UNION ALL
    SELECT e.employee_id, e.manager_id, t.khoang_cach + 1
    FROM employees e JOIN tren_b t ON e.employee_id = t.manager_id
)
SELECT a.employee_id, x.full_name,
       a.khoang_cach AS tu_nguoi_thu_nhat,
       b.khoang_cach AS tu_nguoi_thu_hai
FROM tren_a a
JOIN tren_b b ON b.employee_id = a.employee_id
JOIN employees x ON x.employee_id = a.employee_id
ORDER BY a.khoang_cach + b.khoang_cach
LIMIT 1;
```

**Kết quả:**

| employee_id | full_name | tu_nguoi_thu_nhat | tu_nguoi_thu_hai |
|---|---|---|---|
| 2 | Trần Thu Hà | 2 | 1 |

Cùng ở phòng Kinh doanh, vụ việc chỉ cần lên tới Trần Thu Hà: cách Ngô Thị Hương 2 cấp, qua trưởng nhóm Hoàng Anh Tuấn, và cách Đặng Thị Mai 1 cấp. Một `WITH RECURSIVE` có thể khai báo nhiều CTE, cách nhau bằng dấu phẩy, như mọi `WITH` khác. Giữ chính mỗi người với khoảng cách 0 là chi tiết quan trọng: nếu một người là quản lý của người kia, câu trả lời chính là người đó.

Bốn bài, bốn câu hỏi về cùng một cái cây: hình dáng của nó, trọng lượng của từng nhánh, sức khỏe của nó, và đường đi giữa hai chiếc lá. Bài thực hành tiếp theo chuyển sang một kiểu thứ bậc khác: các cấp tổng trong một báo cáo kinh doanh.
