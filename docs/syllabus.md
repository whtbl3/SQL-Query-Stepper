# Đề cương SQL từ A–Z · Basic → Intermediate → Advanced

<!-- The author's outline (2026-11-04, spec 045), kept as written: the source of every
     course's units (frontend/src/learn/curriculum.ts is checked against it) and the notes
     for whoever writes a lesson. Learners never see this file. A unit's code (B17, I05,
     A23) is its draft and lesson id (basic-17, intermediate-05, advanced-23). -->

**Ký hiệu:** ✅ giữ bài có sẵn · ↪️ chuyển/chỉnh bài có sẵn · 🆕 viết mới · *(khái niệm)* bài không có bài tập chạy · *(có phần khái niệm)* bài có phần chạy được và phần chỉ giải thích · *(ChX)* liên hệ chương trong *Learning SQL, 3rd Edition*.

**Người học:** người mới, chưa chọn hướng backend hay phân tích dữ liệu. Basic và Intermediate là nền chung. Advanced là nền chung mở rộng, cân bằng hai phía: phía ứng dụng (schema, ghi dữ liệu, ràng buộc, transaction, SQL an toàn) và phía báo cáo (view, tổng nhiều cấp, đệ quy, window). Dự án cuối gồm cả hai nửa.

---

## Nguyên tắc triển khai

1. **Một runtime duy nhất.** Mọi bài thực hành chạy trên runtime SQL của app (DuckDB; không nêu tên hệ này trong lời giảng, gọi là "môi trường học"). Sách là tài liệu tham chiếu về khái niệm, không chép cú pháp MySQL nguyên xi.
2. **Dạy chuẩn, chấp nhận chuẩn.** Lời giảng và đáp án dùng cú pháp chạy được trên phần lớn hệ SQL. Nếu người học dùng cú pháp chỉ môi trường học chấp nhận (alias trong WHERE, QUALIFY, GROUP BY ALL, ILIKE, `//`…), bài vẫn được chấm đúng nhưng hiện ghi chú "cú pháp này không chạy trên nhiều hệ SQL khác". Cú pháp riêng chỉ xuất hiện trong ghi chú.
3. **Trung thực về môi trường.** Tính năng runtime không hỗ trợ được dạy ở dạng *(khái niệm)* với khung "Trong môi trường học… / Trên hệ cơ sở dữ liệu dùng cho ứng dụng…". Không giao bài chạy mà runtime không hỗ trợ.
4. **Kiểm thử trước khi sản xuất.** Mỗi câu SQL trong bài được chạy trên đúng phiên bản runtime của app; kết quả mong đợi lấy từ lần chạy đó, không tính tay. Khóa phiên bản runtime; khi nâng cấp, chạy lại bộ kiểm thử tính năng ở cuối tài liệu.

## Query Stepper

- Mỗi bài lý thuyết có một ví dụ chạy từng bước trên bảng nhỏ (khoảng ≤ 8 dòng), làm nổi bật bảng trung gian theo thứ tự FROM/JOIN → WHERE → GROUP BY → HAVING → WINDOW → SELECT → DISTINCT → ORDER BY → LIMIT/OFFSET, chỉ gồm các bước truy vấn có.
- Subquery và CTE có bước riêng cho kết quả bên trong trước khi dùng ở truy vấn ngoài. Window function có bước riêng cho partition, thứ tự trong partition và frame.
- Stepper mô tả **thứ tự xử lý logic để học**, không khẳng định đó là kế hoạch thực thi vật lý.
- Môi trường học cho phép dùng alias của SELECT trong WHERE/GROUP BY/HAVING. Stepper phải giải thích điểm này (bài B44) để người học không thấy mâu thuẫn với thứ tự xử lý.
- Quiz hỏi người học *dự đoán kết quả trước khi chạy*; thực hành yêu cầu viết truy vấn rồi đối chiếu kết quả.

## Dữ liệu khóa học

Giữ các bảng hiện có (bài B02). Rà và bổ sung để dữ liệu chứa sẵn các tình huống bài học cần:

| Tình huống trong dữ liệu | Bài dùng |
|---|---|
| NULL ở nhiều cột (số điện thoại, ngày giao, quản lý, giá) | B10, B15, B17, B36, I21, I33 |
| Giá hoặc doanh số trùng nhau (đồng hạng) | B19, I39, I40, I43 |
| Khách hàng chưa mua; sản phẩm chưa có đánh giá | I03, I13, I24, I29 |
| Nhân viên không có quản lý; cây quản lý ≥ 3 cấp | I07, I14, A43, A44, A48 |
| Một đơn hàng có nhiều dòng hàng | I09, I30 |
| Tên khách lẫn hoa thường, khoảng trắng thừa, có dấu | B24, B25, B30 |
| Khách hàng và nhà cung cấp trùng tên hoặc thành phố | I15–I19 |
| Đơn hàng trải ≥ 2 năm, có tháng không có đơn | B50, I36, I37, I44, I49 |
| Bảng tháng (lịch) bao trọn khoảng thời gian đơn hàng | I08, I44, I49 |
| `orders` có cột tổng tiền; `products` có cột tồn kho | B40, B50 (chưa học JOIN) |

Khóa Advanced tự tạo bảng trong phần setup của từng bài (kể cả dữ liệu trùng lặp cho A19, A21 và bảng lớn cho A31). Mỗi bài có database riêng và nút reset.

## Chấm bài

- So sánh kết quả theo tập, không theo thứ tự, trừ khi đề yêu cầu ORDER BY. Khi đề có ORDER BY, so cả thứ tự, và đề phải có cột phân biệt để thứ tự là duy nhất.
- Số thực: so với sai số cho phép, hoặc đề yêu cầu ROUND.
- Tên cột: đề nêu rõ alias bắt buộc, hoặc bộ chấm bỏ qua tên cột.
- Bài DML/DDL: chấm bằng truy vấn kiểm tra trạng thái bảng sau khi chạy, không bằng output của lệnh.
- Mỗi bài thực hành có danh sách lỗi thường gặp và phản hồi tương ứng.

---

## KHÓA 1 · BASIC (50 bài)

### 1. Dữ liệu & database *(Ch1–2)*
01 ✅ Database là gì? · 02 ✅ Các bảng dữ liệu trong khóa học · 03 🆕 Kiểu dữ liệu: chuỗi, số, ngày giờ.

### 2. SELECT & WHERE *(Ch3–4)*
04 ✅ SELECT lấy cột và dòng · 05 ↪️ Biểu thức và alias trong SELECT · 06 ✅ WHERE lọc dữ liệu · 07 ✅ AND, OR, NOT · 08 🆕 Thứ tự ưu tiên và dấu ngoặc · 09 ✅ IN, BETWEEN, LIKE, IS NULL · 10 🆕 NULL và logic ba giá trị: vì sao `= NULL` không đúng · 11 ✅ Quiz: SELECT & WHERE · 12 ✅ Thực hành: Truy vấn đầu tiên · 13 ✅ Thực hành: Lọc nhân viên · 14 ✅ Thực hành: Tìm sản phẩm · 15 ✅ Thực hành: Tìm dữ liệu NULL.

### 3. Sắp xếp & giới hạn *(Ch3)*
16 ✅ ORDER BY · 17 🆕 Sắp xếp nhiều cột, theo biểu thức; vị trí của NULL · 18 ✅ LIMIT · 19 🆕 OFFSET và phân trang ổn định bằng ORDER BY · 20 ✅ DISTINCT · 21 ✅ Quiz: Sắp xếp & giới hạn · 22 ✅ Thực hành: Top sản phẩm đắt nhất · 23 ✅ Thực hành: Danh sách thành phố · 24 ✅ Thực hành: Tìm kiếm sản phẩm.

### 4. Hàm xử lý dữ liệu *(Ch7)*
25 ↪️ Hàm chuỗi: CONCAT, `||`, UPPER, LOWER, SUBSTRING, TRIM, REPLACE · 26 🆕 Hàm số: phép chia, ROUND, ABS · 27 ↪️ Hàm ngày tháng: EXTRACT, DATE_TRUNC, INTERVAL, DATE_DIFF · 28 🆕 CAST và lỗi chuyển kiểu · 29 🆕 Quiz: Hàm xử lý dữ liệu · 30 🆕 Thực hành: Chuẩn hóa tên khách hàng · 31 🆕 Thực hành: Tính số ngày giao hàng.

### 5. Hàm tổng hợp *(Ch8)*
32 ✅ COUNT · 33 🆕 COUNT(*), COUNT(cột), COUNT(DISTINCT cột) · 34 ✅ SUM, AVG · 35 ✅ MIN, MAX · 36 🆕 Hàm tổng hợp và NULL · 37 ✅ Quiz: Hàm tổng hợp · 38 ✅ Thực hành: Thống kê nhân viên · 39 ✅ Thực hành: Đếm sản phẩm · 40 ✅ Thực hành: Giá trị tồn kho.

### 6. GROUP BY & HAVING *(Ch8)*
41 ✅ GROUP BY · 42 🆕 Nhóm theo nhiều cột và biểu thức · 43 ✅ HAVING · 44 🆕 WHERE so với HAVING; thứ tự xử lý logic của SELECT · 45 ✅ Câu SELECT hoàn chỉnh · 46 ✅ Quiz: GROUP BY & HAVING · 47 ✅ Thực hành: Thống kê phòng ban · 48 ✅ Thực hành: Đơn hàng theo trạng thái · 49 ✅ Thực hành: Phòng ban lương cao · 50 ✅ Thực hành: Doanh thu theo tháng.

---

## KHÓA 2 · INTERMEDIATE (50 bài)

### 1. JOIN *(Ch5, Ch10)*
01 ✅ Quan hệ một–nhiều, nhiều–nhiều; khóa nối · 02 ✅ INNER JOIN · 03 ✅ LEFT JOIN · 04 🆕 RIGHT JOIN và khi nào đổi chiều thành LEFT JOIN · 05 🆕 Bẫy LEFT JOIN: ON so với WHERE · 06 ✅ JOIN nhiều bảng · 07 🆕 SELF JOIN: nhân viên–quản lý · 08 🆕 CROSS JOIN: tháng × sản phẩm · 09 🆕 Bẫy nhân dòng khi JOIN một–nhiều rồi SUM · 10 ✅ Quiz: JOIN · 11 ✅ Thực hành: Đơn hàng và khách hàng · 12 ✅ Thực hành: Sản phẩm theo danh mục · 13 ✅ Thực hành: Khách hàng chưa mua · 14 🆕 Thực hành: Ai quản lý ai.

### 2. Toán tử tập hợp *(Ch6)*
15 🆕 UNION so với UNION ALL · 16 🆕 INTERSECT và EXCEPT · 17 🆕 FULL OUTER JOIN: hàng không khớp hai phía, phân biệt với UNION · 18 🆕 Quiz: Toán tử tập hợp · 19 🆕 Thực hành: Gộp danh sách khách hàng và nhà cung cấp.

### 3. Subquery & CTE *(Ch9; CTE mở rộng)*
20 ↪️ Subquery trả về một giá trị · 21 🆕 Subquery nhiều dòng: IN, ANY, ALL; bẫy NOT IN gặp NULL · 22 🆕 Subquery trong FROM · 23 🆕 Correlated subquery · 24 ✅ EXISTS và NOT EXISTS · 25 🆕 CTE với WITH · 26 🆕 Nhiều CTE nối tiếp · 27 ✅ Quiz: Subquery & CTE · 28 ✅ Thực hành: Lương trên trung bình · 29 ✅ Thực hành: Sản phẩm chưa có đánh giá · 30 🆕 Thực hành: Viết lại subquery bằng CTE và sửa bẫy nhân dòng.

### 4. CASE & NULL *(Ch11)*
31 ✅ CASE WHEN · 32 🆕 CASE trong hàm tổng hợp: đếm có điều kiện và pivot · 33 🆕 COALESCE, NULLIF; tránh chia cho 0 · 34 ✅ Quiz: CASE & NULL · 35 ✅ Thực hành: Phân loại đơn hàng · 36 ✅ Thực hành: Phân tích theo tháng · 37 🆕 Thực hành: Pivot doanh thu theo quý.

### 5. Window functions *(Ch16)*
38 🆕 OVER, PARTITION BY, ORDER BY · 39 🆕 ROW_NUMBER, RANK, DENSE_RANK · 40 🆕 Tổng lũy kế và window frame: ROWS so với RANGE · 41 🆕 LAG, LEAD · 42 🆕 Quiz: Window functions · 43 🆕 Thực hành: Top 3 sản phẩm mỗi danh mục · 44 🆕 Thực hành: Tăng trưởng doanh thu theo tháng.

### 6. Ứng dụng thực tế
45 ✅ Kết hợp các kỹ năng · 46 ✅ Quiz tổng hợp · 47 ✅ Thực hành: Top sản phẩm bán chạy · 48 ✅ Thực hành: Phân loại khách hàng · 49 ✅ Thực hành: Dashboard doanh thu · 50 ✅ Bài tổng hợp cuối khóa.

---

## KHÓA 3 · ADVANCED (50 mục nền tảng và 13 bài áp dụng)

### 1. Thiết kế & tạo bảng *(Ch2)*
01 🆕 Từ yêu cầu đến schema: tách bảng, tránh lặp dữ liệu · 02 🆕 CREATE TABLE và kiểu dữ liệu · 03 🆕 PRIMARY KEY, FOREIGN KEY và quan hệ · 04 🆕 ALTER TABLE, DROP TABLE an toàn · 05 🆕 Quiz: Thiết kế bảng · 06 🆕 Thực hành: Thiết kế dữ liệu cửa hàng.

### 2. Ghi và thay đổi dữ liệu *(Ch2, Ch9, Ch11; UPSERT mở rộng)*
07 🆕 INSERT một/nhiều dòng, INSERT … SELECT · 08 🆕 UPDATE với WHERE · 09 🆕 DELETE và TRUNCATE · 10 🆕 UPDATE/DELETE dựa trên bảng khác · 11 🆕 UPDATE có điều kiện với CASE · 12 🆕 UPSERT: INSERT … ON CONFLICT · 13 🆕 Đọc lỗi dữ liệu: trùng khóa, sai kiểu, vi phạm CHECK và khóa ngoại · 14 🆕 Quiz: DML · 15 🆕 Thực hành: Nhập đơn hàng · 16 🆕 Thực hành: Cập nhật giá hàng loạt.

### 3. Chất lượng dữ liệu & ràng buộc *(Ch13; làm sạch dữ liệu mở rộng)*
17 🆕 NOT NULL, UNIQUE, DEFAULT, CHECK · 18 🆕 Xóa dữ liệu liên quan: hành vi chặn mặc định, CASCADE, SET NULL *(có phần khái niệm)* · 19 🆕 Tìm và khử trùng lặp bằng ROW_NUMBER · 20 🆕 Quiz: Ràng buộc & chất lượng dữ liệu · 21 🆕 Thực hành: Bảo vệ và làm sạch dữ liệu khách hàng.

### 4. Transactions *(Ch12)*
22 🆕 Transaction và ACID · 23 🆕 BEGIN TRANSACTION, COMMIT, ROLLBACK; chuyện gì xảy ra khi một lệnh lỗi · 24 🆕 SAVEPOINT, locking và giao dịch đồng thời *(khái niệm)* · 25 🆕 Quiz: Transactions · 26 🆕 Thực hành: Chuyển tiền nguyên tử, kiểm tra cả trường hợp lỗi.

### 5. Hiệu năng & index *(Ch13)*
27 🆕 Index là gì; hệ cho ứng dụng và hệ cho phân tích; chi phí của index *(khái niệm)* · 28 🆕 Đọc EXPLAIN và EXPLAIN ANALYZE · 29 🆕 Viết truy vấn hiệu quả: chỉ lấy cột cần, lọc sớm, tránh nhân dòng · 30 🆕 Quiz: Hiệu năng · 31 🆕 Thực hành: So sánh hai cách viết bằng EXPLAIN ANALYZE.

### 6. Views *(Ch14)*
32 🆕 CREATE VIEW · 33 🆕 View để tái sử dụng truy vấn; phân quyền và updatable view *(có phần khái niệm)* · 34 🆕 Quiz: Views · 35 🆕 Thực hành: View báo cáo kinh doanh.

### 7. Metadata & SQL an toàn *(Ch15)*
36 🆕 information_schema và các bảng hệ thống · 37 🆕 Truy vấn cấu trúc bảng/cột · 38 🆕 Truy vấn tham số hóa và SQL injection · 39 🆕 Quiz: Metadata & SQL an toàn · 40 🆕 Thực hành: Kiểm kê bảng, cột và ràng buộc.

### 8. Chuyên đề mở rộng
41 🆕 Dòng tổng cộng với ROLLUP · 42 🆕 GROUPING SETS, CUBE và phân biệt dòng tổng với NULL dữ liệu · 43 🆕 CTE đệ quy và điểm dừng · 44 🆕 Duyệt cây phân cấp · 45 🆕 Chuỗi liên tiếp và khoảng trống (gaps & islands) · 46 🆕 Chọn kỹ thuật cho bài toán: CTE, subquery, window, bảng tạm · 47 🆕 Quiz: Chuyên đề mở rộng · 48 🆕 Thực hành: Sơ đồ tổ chức · 49 🆕 Thực hành: Báo cáo tổng nhiều cấp · 50 🆕 Dự án cuối: phía ứng dụng và phía báo cáo.

---

## Ghi chú triển khai theo bài

*Dành cho tác giả, không hiển thị cho người học. Mã bài: B = Basic, I = Intermediate, A = Advanced. Với bài ✅, rà bài có sẵn theo ghi chú; chỉ sửa khi bài chưa đáp ứng.*

### Hai chương áp dụng SQL Advanced

- **51–57. Phân tích hành vi và khách hàng**. Sessionization, lịch báo cáo và người dùng hoạt động, cohort retention, churn và LTV, RFM, funnel theo thứ tự, attribution và thí nghiệm.
- **58–63. Khoảng, trạng thái và đồ thị**. Khoảng thời gian, FIFO, duyệt đồ thị, trung vị và percentile có tần suất, lịch sử trạng thái và truy hồi.

Các bài này theo content contract PostgreSQL 16. Danh sách kiến thức tiền đề và đối chiếu với kho bài luyện nằm trong [kiểm kê lộ trình SQL](content-handoff/SQL_CURRICULUM_AUDIT.md).

### Basic
- **B05** Alias dùng được trong ORDER BY. Ở WHERE luôn viết lại biểu thức (MySQL, PostgreSQL báo lỗi). Ở GROUP BY/HAVING hành vi khác nhau giữa các hệ, nên cũng viết lại biểu thức. Môi trường học chấp nhận cả ba chỗ; giải thích kỹ ở B44.
- **B09, B24** LIKE phân biệt hoa thường trong môi trường học, còn collation mặc định của MySQL thì không (và không phân biệt cả dấu). Dạy `LOWER(cột) LIKE LOWER('%mẫu%')`; ILIKE chỉ ghi chú.
- **B10** Nối tới B25 (nối chuỗi với NULL) và B36 (hàm tổng hợp bỏ qua NULL).
- **B17** Môi trường học xếp NULL cuối cả khi ASC lẫn DESC; PostgreSQL đặt NULL đầu khi DESC, MySQL đặt NULL đầu khi ASC. Dạy `NULLS FIRST/LAST` tường minh khi vị trí NULL quan trọng.
- **B19** ORDER BY phải có cột phân biệt duy nhất (ví dụ id) thì phân trang mới ổn định; dùng dữ liệu có giá trùng để cho thấy lỗi.
- **B25** `CONCAT('a', NULL)` = `'a'`, còn `'a' || NULL` = NULL; MySQL CONCAT trả NULL.
- **B26** `5/2` = 2.5 trong môi trường học và MySQL; PostgreSQL, SQL Server cho 2. Muốn chắc ra số thập phân: CAST một vế hoặc nhân 1.0; muốn phần nguyên: FLOOR. `//` chỉ ghi chú. ROUND(2.5) = 3 (làm tròn .5 ra xa số 0).
- **B27** `DATE_DIFF('day', bắt_đầu, kết_thúc)`, thứ tự tham số ngược với `DATEDIFF(kết_thúc, bắt_đầu)` của MySQL. Môi trường học không có DATEDIFF hai tham số và DATE_FORMAT. `DATE '2024-01-31' + INTERVAL 1 MONTH` = 2024-02-29 và trả về TIMESTAMP (hiện 00:00:00), CAST về DATE nếu cần. Ghi chú tác giả đối chiếu YEAR, MONTH, DATE_FORMAT, DATEDIFF, DATE_ADD của MySQL.
- **B28** `CAST('abc' AS INTEGER)` báo lỗi chuyển kiểu; dạy cách đọc thông báo lỗi. TRY_CAST chỉ ghi chú (không chuẩn).
- **B34, B36** AVG trả số thực nhiều chữ số; đề và đáp án làm tròn. AVG, SUM, COUNT(cột) bỏ qua NULL.
- **B40, B50** Chỉ dùng một bảng vì chưa học JOIN: `products` (giá × tồn kho), `orders` (cột tổng tiền).
- **B44** Stepper: SELECT xử lý sau WHERE nên theo chuẩn alias chưa tồn tại ở WHERE. Môi trường học "nhìn trước" alias để tiện, nhưng nhiều hệ khác không làm vậy.

### Intermediate
- **I05** Điều kiện trên bảng phải đặt ở WHERE biến LEFT JOIN thành INNER JOIN; đặt ở ON thì giữ được dòng không khớp.
- **I08** Dùng bảng tháng của khóa học, không dùng generate_series. Bảng này được dùng lại ở I44, I49.
- **I09** Chỉ nhận diện vấn đề và cách kiểm tra (đếm dòng trước/sau JOIN). Cách sửa (tổng hợp trước rồi JOIN) ở I30.
- **I17** Dạy FULL OUTER JOIN trực tiếp; UNION chỉ dùng để so sánh.
- **I21** NOT IN với subquery chứa NULL trả 0 dòng; dạy NOT EXISTS hoặc lọc NULL trong subquery.
- **I30** Hai phần: viết lại subquery bằng CTE; sửa bẫy nhân dòng của I09 bằng CTE tổng hợp trước.
- **I32** Dạy `SUM(CASE WHEN … THEN … END)`. FILTER chỉ ghi chú (chuẩn SQL nhưng MySQL không có). Không dạy câu lệnh PIVOT riêng của môi trường học.
- **I33** Trong môi trường học `1/0` ra vô cực (inf), không lỗi, không NULL; PostgreSQL báo lỗi, MySQL trả NULL. Ví dụ phải cho thấy inf rồi sửa bằng `NULLIF(mẫu_số, 0)`. IFNULL chỉ ghi chú; COALESCE là chuẩn.
- **I38** Stepper thêm bước WINDOW sau HAVING, trước DISTINCT/ORDER BY; vì vậy không dùng window function trong WHERE.
- **I39** Dữ liệu ví dụ phải có đồng hạng để thấy khác biệt giữa ba hàm.
- **I40** Có ORDER BY mà không ghi frame thì frame mặc định là RANGE: các dòng đồng giá trị nhận cùng tổng lũy kế (ví dụ 10, 50, 50 thay vì 10, 30, 50). Dạy `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.
- **I43** ROW_NUMBER trong CTE rồi lọc bằng WHERE. Thảo luận chọn ROW_NUMBER hay RANK khi đồng hạng. QUALIFY chỉ ghi chú.
- **I44** LAG + NULLIF; nêu vấn đề tháng không có doanh thu (dẫn tới I49).
- **I49** Lấp tháng trống: bảng tháng LEFT JOIN doanh thu, COALESCE về 0.

### Advanced
- **A03** Khóa ngoại khai báo ngay trong CREATE TABLE. Tạo bảng cha trước, xóa bảng con trước.
- **A04** ADD COLUMN, RENAME, ADD PRIMARY KEY chạy được; `ADD FOREIGN KEY` không hỗ trợ (muốn thêm khóa ngoại phải tạo lại bảng). DROP bảng đang được tham chiếu bị chặn; dùng để dạy "DROP an toàn".
- **A09** TRUNCATE chạy được; so sánh với DELETE không WHERE.
- **A10** Dạy dạng subquery trước (chạy được ở mọi hệ), sau đó `UPDATE … FROM` và `DELETE … USING`. Ghi chú MySQL dùng `UPDATE … JOIN`.
- **A12** `ON CONFLICT (cột) DO UPDATE SET cột = excluded.cột` và `DO NOTHING`. Ghi chú: MySQL `ON DUPLICATE KEY UPDATE`; MERGE (chỉ nhắc nếu runtime của app hỗ trợ); không dạy INSERT OR REPLACE.
- **A13** Tái hiện được: trùng khóa chính, vi phạm CHECK, vi phạm khóa ngoại, sai kiểu, sai định dạng ngày. Mỗi lỗi: thông báo, nghĩa, cách sửa.
- **A18** Phần chạy được: xóa dòng cha đang được tham chiếu bị chặn. CASCADE, SET NULL là khái niệm (môi trường học báo lỗi khi khai báo).
- **A19, A21** Setup tạo dữ liệu trùng (khách đăng ký hai lần, khác hoa thường/khoảng trắng). Dạy `ROW_NUMBER() OVER (PARTITION BY khóa_nghiệp_vụ ORDER BY …) = 1`, rồi tạo bảng sạch hoặc DELETE theo id.
- **A23** Khi một lệnh lỗi trong transaction, cả transaction bị đánh dấu hỏng; lệnh sau báo "Current transaction is aborted (please ROLLBACK)"; COMMIT lúc đó thực chất là ROLLBACK và không báo lỗi. PostgreSQL xử lý tương tự; MySQL InnoDB chỉ rollback lệnh lỗi, COMMIT sẽ lưu phần còn lại. Giao diện phải hiện rõ trạng thái transaction.
- **A24** Khái niệm: SAVEPOINT (môi trường học báo lỗi cú pháp), khóa dòng/bảng, hai phiên cùng sửa một dòng. Có thể minh họa bằng sơ đồ thời gian hai phiên.
- **A26** Setup có `CHECK (balance >= 0)` để tạo lỗi thật. Chấm bằng truy vấn kiểm tra số dư sau cả trường hợp thành công lẫn lỗi.
- **A27** Không minh họa index làm nhanh truy vấn: trong môi trường học, EXPLAIN vẫn là Seq Scan kể cả khi tra cứu theo unique index. Giải thích hệ lưu theo dòng (cho ứng dụng) và hệ lưu theo cột (cho phân tích); chi phí ghi của index.
- **A28** Đọc plan dạng cây: thao tác, bảng, bộ lọc, số dòng ước tính/thực tế. Không khẳng định plan giống hệ khác.
- **A29** Nguyên tắc chung cho mọi hệ. Điều kiện "dùng được index" (không bọc cột trong hàm) chỉ ở mức khái niệm.
- **A31** Setup sinh bảng lớn (được dùng hàm riêng của môi trường như range). So sánh số dòng trung gian trong EXPLAIN ANALYZE thay vì số mili giây, vì thời gian dao động.
- **A33** Phần chạy được: dùng view để tái sử dụng truy vấn. Khái niệm: phân quyền (môi trường học không có CREATE USER/GRANT) và updatable view (môi trường học không cho INSERT/UPDATE qua view).
- **A36, A37** Dùng `information_schema.tables`, `columns`, `table_constraints`, `key_column_usage`, `referential_constraints`.
- **A38** Thực hành `PREPARE … $1` / `EXECUTE`. Demo injection bằng cách ghép chuỗi SQL trong sandbox. Ghi chú MySQL dùng `?`. Thông điệp chính: không ghép chuỗi SQL từ dữ liệu người dùng.
- **A40** Báo trước: NOT NULL hiện dưới dạng CHECK trong `table_constraints`.
- **A41, A42** Dùng `GROUPING()` để phân biệt dòng tổng với NULL có sẵn trong dữ liệu.
- **A43, A44** Điểm dừng bằng điều kiện WHERE và giới hạn độ sâu; UNION (không ALL) để chặn vòng lặp khi dữ liệu có chu trình.
- **A45** Kỹ thuật "ngày trừ ROW_NUMBER" để gom chuỗi ngày liên tiếp; ví dụ chuỗi ngày mua hàng liên tiếp.
- **A50** Phía ứng dụng: thiết kế schema có ràng buộc, nhập dữ liệu (INSERT/UPSERT), một giao dịch có thể lỗi. Phía báo cáo: view, ROLLUP, window function. Kết bài: đoạn ngắn "học gì tiếp" cho hướng ứng dụng (index, đồng thời, ứng dụng gọi database) và hướng phân tích (kho dữ liệu, công cụ báo cáo).

---

## Kiểm thử runtime

Đã chạy trên DuckDB 2.0.0 (bản Python). Chạy lại trên đúng phiên bản runtime của app trước khi sản xuất, nhất là các mục ON CONFLICT, PREPARE và hàm dựng SQL động.

| Tính năng | Kết quả | Bài |
|---|---|---|
| Alias của SELECT trong WHERE/GROUP BY/HAVING | Chạy được | B05, B44 |
| `5/2`, `5//2` | 2.5 và 2 | B26 |
| `ROUND(2.5)`, `ROUND(-2.5)` | 3 và −3 | B26 |
| Vị trí NULL khi ORDER BY | Cuối, cả ASC lẫn DESC | B17 |
| `CONCAT('a', NULL)`, `'a' \|\| NULL` | `'a'` và NULL | B25 |
| LIKE | Phân biệt hoa thường | B09, B24 |
| DATEDIFF hai tham số, DATE_FORMAT | Không có | B27 |
| `DATE + INTERVAL 1 MONTH` từ 31/01 | 29/02, kiểu TIMESTAMP | B27 |
| `CAST('abc' AS INTEGER)` | Lỗi chuyển kiểu | B28 |
| `1/0` | inf | I33 |
| NOT IN với subquery chứa NULL | 0 dòng | I21 |
| FULL OUTER JOIN, INTERSECT, EXCEPT, ANY/ALL | Chạy được | I16, I17, I21 |
| Frame mặc định khi có ORDER BY | RANGE (đồng giá trị cùng tổng) | I40 |
| Thứ tự kết quả GROUP BY không có ORDER BY | Thay đổi giữa các lần chạy | Chấm bài |
| PRIMARY KEY, UNIQUE, CHECK, DEFAULT, FOREIGN KEY | Chạy được, lỗi vi phạm rõ ràng | A03, A13, A17 |
| FOREIGN KEY … ON DELETE CASCADE / SET NULL | Lỗi parser | A18 |
| Xóa dòng cha đang được tham chiếu; DROP bảng cha | Bị chặn | A04, A18 |
| `ALTER TABLE … ADD FOREIGN KEY` | Không hỗ trợ (ADD PRIMARY KEY được) | A04 |
| `UPDATE … FROM`, `DELETE … USING`, TRUNCATE | Chạy được | A09, A10 |
| `INSERT … ON CONFLICT`, MERGE INTO | Chạy được | A12 |
| Lệnh lỗi trong transaction | Transaction hỏng; COMMIT sau đó thành rollback, không báo lỗi | A23, A26 |
| SAVEPOINT | Lỗi cú pháp | A24 |
| CREATE INDEX, CREATE UNIQUE INDEX | Tạo được, nhưng EXPLAIN vẫn Seq Scan | A27–A31 |
| INSERT/UPDATE qua view | Không được | A33 |
| CREATE USER, GRANT | Không có | A33 |
| `PREPARE … $1` / `EXECUTE`; hàm `query()` | Chạy được | A38 |
| information_schema | Đủ bảng cần dùng; NOT NULL hiện dạng CHECK | A36–A40 |
| ROLLUP, GROUPING SETS, CUBE, `GROUPING()` | Chạy được | A41, A42 |
| CTE đệ quy | Chạy được | A43, A44 |
