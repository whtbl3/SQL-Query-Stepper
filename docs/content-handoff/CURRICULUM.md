# CURRICULUM — Bài 01–11 đã có và lộ trình Bài 12+

Số liệu lấy từ nội dung đang published trong repo (`content/sql/`), tại thời điểm bàn giao. Mọi bài dùng dataset `sales_orders_v1` (Chalkline Store, PostgreSQL 16).

## 1. Bài 01–11 (published, file-based)

| Bài | Lesson ID | Thay legacy | Thư mục | Quiz | Thực hành | Bảng dùng |
| --- | --- | --- | --- | ---: | ---: | --- |
| 01 | `sql-basic-database-la-gi` | `basic-01` | `01-du-lieu-database/01-database-la-gi` | 2 | 0 | customers, orders |
| 02 | `sql-basic-bang-khoa-quan-he` | `basic-02` | `01-du-lieu-database/02-bang-khoa-quan-he` | 5 | 0 | customers, orders, products, order_items |
| 03 | `sql-basic-kieu-du-lieu-null` | `basic-03` | `01-du-lieu-database/03-kieu-du-lieu-null` | 4 | 0 | customers, products, orders |
| 04 | `sql-basic-select-from` | `basic-04` | `03-sql-co-ban-cot-loi/04-select-from` | 4 | 4 SQL | customers, products, stores |
| 05 | `sql-basic-where` | `basic-06` | `03-sql-co-ban-cot-loi/05-where` | 5 | 5 SQL | customers, products, orders |
| 06 | `sql-basic-order-limit-offset` | `basic-16` | `03-sql-co-ban-cot-loi/06-order-by-limit-offset` | 4 | 5 SQL | customers, products |
| 07 | `sql-basic-distinct` | `basic-20` | `03-sql-co-ban-cot-loi/07-distinct` | 4 | 4 SQL | customers, products |
| 08 | `sql-basic-in-between-like` | `basic-09` | `03-sql-co-ban-cot-loi/08-in-between-like` | 5 | 6 SQL | customers, products |
| 09 | `sql-basic-ham-sql-co-ban` | `basic-25` | `03-sql-co-ban-cot-loi/09-ham-sql-co-ban` | 5 | 5 SQL | customers, products |
| 10 | `sql-basic-ham-tong-hop` | `basic-32` | `03-sql-co-ban-cot-loi/10-ham-tong-hop` | 5 | 5 SQL | customers, products, orders |
| 11 | `sql-basic-group-by-having` | `basic-41` | `03-sql-co-ban-cot-loi/11-group-by-having` | 5 | 5 SQL | customers, products, orders |

Đặc điểm của Bài 01–11:
- Mọi câu Quiz đều là single choice (`multiple_choice`).
- Mọi bài Thực hành đều là SQL.
- Multiple select và matching chỉ dùng trong Quiz, xem `EXERCISE_SCHEMA.md`.
- Chưa bài nào dùng JOIN.

`order` trong chương: Bài 01–03 là 1–3 của chương `sql-du-lieu-database`; Bài 04–11 là 1–8 của chương `sql-co-ban-cot-loi` (`03-sql-co-ban-cot-loi`). Chương `02-select-where` chỉ chứa hai bài pilot (`sql-pilot-select`, `sql-pilot-where`); không dùng nó cho bài mới.

## 2. Kiến thức học viên đã có sau Bài 11

| Bài | Nội dung (theo các mục `##` của bài) |
| --- | --- |
| 01 | Dữ liệu và database; cách tổ chức thành bảng; DBMS (PostgreSQL); làm việc với database bằng SQL |
| 02 | Bảng biểu diễn gì; Primary Key; Foreign Key; quan hệ một–nhiều, nhiều–nhiều; vì sao tách bảng; cấu trúc Chalkline Store |
| 03 | Kiểu dữ liệu: số nguyên, số thập phân, TEXT/VARCHAR, ngày giờ, boolean; NULL; vì sao không so sánh NULL bằng `=`; kiểu ≠ quy tắc hợp lệ |
| 04 | `SELECT … FROM`; chọn nhiều cột; đổi bảng; `SELECT *`; alias `AS`; đọc kết quả; lỗi tên cột không tồn tại |
| 05 | `WHERE`; toán tử so sánh; `AND`, `OR`, dấu ngoặc, `NOT`; `IS NULL`; không có dòng nào không phải lỗi |
| 06 | `ORDER BY` một cột, hai cột (phá hòa); `LIMIT`; `OFFSET`; vị trí NULL khi sắp xếp (`NULLS FIRST/LAST`) |
| 07 | Giá trị trùng; `DISTINCT` một và nhiều cột; DISTINCT và NULL; khác nhau giữa WHERE và DISTINCT; khi nào không nên dùng |
| 08 | `IN`; `BETWEEN`; `LIKE` (`%`, `_`); `ILIKE`; kết hợp điều kiện |
| 09 | Hàm: `LOWER`, `UPPER`, `TRIM`, `LENGTH`, `ROUND`, `COALESCE`; lồng hàm |
| 10 | `COUNT(*)`, `COUNT(cột)`, `SUM`, `AVG`, `MIN`, `MAX`; WHERE trước khi tổng hợp; tổng hợp trên tập rỗng |
| 11 | `GROUP BY`; nhóm NULL; WHERE trước, HAVING sau; vì sao không lấy tùy ý cột chi tiết; GROUP BY nhiều cột; GROUP BY + HAVING + ORDER BY; nhóm theo mức giá |

Bài 12+ chỉ nên đòi hỏi những gì đã học ở trên, cùng với nội dung mới của chính bài đó.

## 3. ID legacy của level Basic còn trống (chưa có bài file-based thay)

Đã được thay: `basic-01 02 03 04 06 09 16 20 25 32 41`.

Còn lại, theo đúng thứ tự trong mục lục hiện tại:

| Legacy | Loại | Chủ đề cũ | Ghi chú |
| --- | --- | --- | --- |
| basic-05 | bài | Biểu thức và alias trong SELECT | alias đã dạy ở Bài 04; biểu thức số học thì chưa |
| basic-07 | bài | AND, OR, NOT | đã gộp vào Bài 05 |
| basic-08 | bài | Thứ tự ưu tiên và dấu ngoặc | đã gộp vào Bài 05 |
| basic-10 | bài | NULL và logic ba giá trị | một phần ở Bài 03, 05 |
| basic-11 | quiz chương | Quiz: SELECT & WHERE | |
| basic-12…15 | thực hành chương | Truy vấn đầu tiên; Lọc nhân viên; Tìm sản phẩm; Tìm dữ liệu NULL | |
| basic-17 | bài | Sắp xếp nhiều cột, theo biểu thức; vị trí NULL | phần lớn ở Bài 06 |
| basic-18, 19 | bài | LIMIT; OFFSET và phân trang ổn định | đã gộp vào Bài 06 |
| basic-21 | quiz chương | Quiz: Sắp xếp & giới hạn | |
| basic-22…24 | thực hành chương | Top sản phẩm đắt nhất; Danh sách thành phố; Tìm kiếm sản phẩm | |
| basic-26 | bài | Hàm số: phép chia, ROUND, ABS | |
| basic-27 | bài | Hàm ngày tháng: EXTRACT, DATE_TRUNC, INTERVAL | |
| basic-28 | bài | CAST và lỗi chuyển kiểu | |
| basic-29 | quiz chương | Quiz: Hàm xử lý dữ liệu | |
| basic-30, 31 | thực hành chương | Chuẩn hóa tên khách hàng; Tính số ngày giao hàng | |
| basic-33…36 | bài | COUNT các dạng; SUM, AVG; MIN, MAX; hàm tổng hợp và NULL | phần lớn ở Bài 10 |
| basic-37 | quiz chương | Quiz: Hàm tổng hợp | |
| basic-38…40 | thực hành chương | Thống kê nhân viên; Đếm sản phẩm; Giá trị tồn kho | |
| basic-42 | bài | Nhóm theo nhiều cột và biểu thức | một phần ở Bài 11 |
| basic-43, 44 | bài | HAVING; WHERE so với HAVING, thứ tự xử lý logic | phần lớn ở Bài 11 |
| basic-45 | bài | Câu SELECT hoàn chỉnh | |
| basic-46 | quiz chương | Quiz: GROUP BY & HAVING | |
| basic-47…50 | thực hành chương | Thống kê phòng ban; Đơn theo trạng thái; Phòng ban lương cao; Doanh thu theo tháng | |

Một chủ đề đã được gộp vào bài trước thì **không** cần bài riêng. Có hai cách:
- để legacy đó nguyên trạng;
- hoặc viết một bài ôn tập, thực hành có `replaces_legacy_id` trỏ tới nó.

Mỗi `basic-XX` chỉ được thay một lần.

## 4. Lộ trình đề xuất cho Bài 12+

Thứ tự đề xuất để đi tiếp từ kiến thức ở mục 2, mỗi dòng là một bài. Cột “Thay legacy” là gợi ý, chọn theo chủ đề:

| Bài | Chủ đề | Thay legacy (gợi ý) | Gợi ý dạng bài tập |
| --- | --- | --- | --- |
| 12 | Biểu thức số học trong SELECT (`+ - * /`, chia số nguyên, `%`), kết hợp alias | `basic-05` | Thực hành SQL; Quiz có multiple select (biểu thức hợp lệ) |
| 13 | Hàm số: phép chia, `ROUND`, `ABS`, `CEIL`, `FLOOR` | `basic-26` | Thực hành SQL; Quiz có dự đoán kết quả |
| 14 | Ngày giờ: `EXTRACT`, `DATE_TRUNC`, `INTERVAL`, so sánh ngày | `basic-27` | Thực hành SQL; Quiz có matching (part → ý nghĩa) |
| 15 | `CAST` / `::` và lỗi chuyển kiểu | `basic-28` | Thực hành SQL; Quiz có find_sql_error |
| 16 | `CASE WHEN` (đọc trước cho Intermediate) | (không: bài mới) | Thực hành SQL; Quiz có matching |
| 17 | Câu SELECT hoàn chỉnh; thứ tự xử lý logic | `basic-45` (hoặc `basic-44`) | Thực hành SQL; Quiz có matching (mệnh đề → thứ tự chạy) |
| 18 | Thực hành tổng hợp Basic (chỉ bài tập) | `basic-50` hoặc một thực hành chương | nhiều bài SQL |

Sau Basic là level Intermediate. Nó đã có chỗ trong `curriculum.yaml` nhưng chưa có chương file-based nào. Legacy hiện tại theo thứ tự:
1. Quan hệ và JOIN: INNER, LEFT, RIGHT, bẫy ON so với WHERE, nhiều bảng, SELF JOIN (`employees.manager_id`), CROSS JOIN, bẫy nhân dòng.
2. `UNION`/`INTERSECT`/`EXCEPT`, `FULL OUTER JOIN`.
3. Subquery: một giá trị, IN/ANY/ALL, trong FROM, correlated, EXISTS.
4. CTE.
5. `CASE`, `COALESCE`/`NULLIF`.
6. Window: OVER, PARTITION BY, ROW_NUMBER/RANK/DENSE_RANK, tổng lũy kế, LAG/LEAD.

Runner hỗ trợ đủ các phần này (xem `DATASET.md`), trừ CTE đệ quy. Level Advanced (DDL, INSERT/UPDATE/DELETE, transaction) **không chạy được** trên runner chỉ đọc hiện tại, nên chỉ ra được câu hỏi Quiz, chưa ra được bài Thực hành SQL.

## 5. Quy ước khi viết tiếp

- Ngôn ngữ: tiếng Việt cho người mới, giọng giống Bài 03–11.
  - Mỗi ý đều có ví dụ `sql runnable`, kèm đoạn đọc kết quả.
  - Đề bài viết theo dạng “Bối cảnh: … / Nhiệm vụ: …”.
- Mỗi bài nên có:
  - 4–5 câu Quiz, trộn các dạng;
  - 4–6 bài Thực hành, **chỉ SQL**: câu chọn/ghép thuộc Quiz, không chép câu Quiz sang Thực hành;
  - mỗi bài tập 1–2 gợi ý.
- Không yêu cầu SQL chưa dạy. Ví dụ: Bài 05 không đòi ORDER BY, LIMIT hay DISTINCT; test tự động trong repo có kiểm tra điều này cho một số bài.
- Ví dụ và đáp án phải đúng trên dữ liệu thật (`DATASET.md`). Kiểm tra bằng cách chạy `reference_sql`.
