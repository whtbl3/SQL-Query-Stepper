# Chalkline — sales_orders_v1 Coverage & Consistency v1

> **Phase 3 implementation:** schema.sql/seed.sql đã được thêm. Trạng thái thực thi và
> giới hạn kiểm thử hiện tại ở [ENFORCEMENT.md](ENFORCEMENT.md) và
> [TEST_RESULTS.md](TEST_RESULTS.md). Phần thiết kế/kiểm kê bên dưới ghi lại quyết định
> và snapshot Phase 2; các câu “chưa triển khai” trong snapshot không thay thế báo cáo
> Phase 3. Các transaction guards phức tạp vẫn chưa triển khai.

Nguồn đối chiếu: `docs/syllabus.md` và `frontend/src/learn/curriculum.ts` hiện tại,
Content Contract `content/README.md`/`backend/sqlstepper/content_contract.py`, hai pilot.
Syllabus hiện còn ghi chú runtime cũ; ở thiết kế dataset này PostgreSQL là dialect đích
đúng theo yêu cầu mới. Chưa sửa syllabus hoặc tuyên bố mọi SQL cũ chạy trên PostgreSQL.

Các bảng/cột trong tài liệu là mô hình **đề xuất**, không phải dữ liệu đã seed. Coverage
là khả năng thiết kế + seed obligations, không phải kết quả thực thi lesson/SQL.

## 1. Basic

| Bài/chương | Bảng/cột dùng trong mô hình đích | Kịch bản / điều chỉnh sau này |
| --- | --- | --- |
| B01–B03 · Dữ liệu & database | customers.customer_id/name/city, products.unit_price, orders.ordered_at | PK, NULL, text/numeric/date/timestamp; phân biệt bảng với row/column |
| B04–B15 · SELECT & WHERE | customers, employees.salary/store_id, products.unit_price/stock_quantity/is_active, orders.total/status | Alias/biểu thức, AND/OR/NOT, IN/BETWEEN/LIKE/IS NULL; NULL thật ở city/email/salary, total không NULL |
| B16–B24 · Sắp xếp & giới hạn | products.unit_price/product_id, customers.city/customer_id, employees.salary | Ties, ORDER BY nhiều khóa, NULLS FIRST/LAST tường minh, DISTINCT, LIMIT/OFFSET với PK làm tie-breaker |
| B25–B31 · Hàm xử lý | customers.name/city/email, products.unit_price, orders.ordered_at/shipped_at/delivered_at | Tên thừa khoảng trắng/case; số thập phân, CAST hợp lệ/lỗi; ngày nhuận/tháng, delivery interval |
| B32–B40 · Hàm tổng hợp | employees.salary/store_id, products.unit_price/stock_quantity/category_id, customers.city | COUNT(*) khác COUNT(nullable), DISTINCT, nhóm toàn NULL, nhóm lương 0; định giá tồn theo giá bán catalog |
| B41–B50 · GROUP BY & HAVING | orders.total/status/ordered_at/store_id, employees.salary/store_id | WHERE trước HAVING, nhiều khóa/biểu thức, doanh thu theo định nghĩa rõ; B47/B49 không có departments |

**Điểm phải đổi khi viết nội dung thật:** B47/B49 từ “phòng ban” sang “cửa hàng” nếu
chốt mô hình 10 bảng. Không gọi stores là departments. B50 có thể dùng tổng giá trị đặt
hàng theo ordered_at (chỉ một bảng); phải đặt tên chỉ số đúng. Doanh thu ghi nhận đầy đủ
có refund theo tháng cần UNION/tổng hợp payments, để Intermediate. B31 nêu rõ dùng
elapsed time UTC hoặc số ngày lịch; không dùng tên hàm DATE_DIFF cũ trên PostgreSQL.
B26 cần dạy phép chia integer và cast numeric có chủ ý, không lấy hành vi runtime cũ.

## 2. Intermediate

| Bài/chương | Bảng/cột dùng trong mô hình đích | Kịch bản / điều chỉnh sau này |
| --- | --- | --- |
| I01–I14 · JOIN | customers→orders, stores→employees/orders, products→categories, products↔vendors, employees.manager_id | 1:N/N:N, LEFT/RIGHT, ON vs WHERE, nhiều bảng, manager self JOIN; order hai lines và nhiều payments gây fan-out |
| I15–I19 · Toán tử tập hợp | customers.name/city và vendors.name/city; các tập order/payment đã tổng hợp | UNION/ALL/INTERSECT/EXCEPT với trùng/NULL; FULL OUTER JOIN các tập có non-match thật, không phá FK |
| I20–I30 · Subquery & CTE | employees.salary/store_id, orders.customer_id, products/order_items/product_vendors, payments | Scalar/correlated/IN/ANY/ALL/EXISTS; guest customer_id NULL cho bẫy NOT IN; pre-aggregate chống nhân dòng |
| I31–I37 · CASE & NULL | orders.status, employees.salary, order_items.unit_cost, payments.type/status/amount | Phân loại order, conditional aggregate, quarter pivot, COALESCE/NULLIF; denominator 0/NULL có thật |
| I38–I44 · Window functions | products.category_id/unit_price/product_id, orders.ordered_at/total/store_id, revenue events | Ties ROW_NUMBER/RANK/DENSE_RANK; timestamps đồng hạng cho ROWS/RANGE; LAG/LEAD, tháng trống/0 revenue |
| I45–I50 · Ứng dụng | orders + items + payments và các dimension | Top SKU theo quantity/net merchandise sales, phân khúc khách, báo cáo tháng, dashboard/final; mỗi metric ghi grain và ngày ghi nhận |

**Ngoại lệ minh bạch:**

- I08/I44/I49: chưa có bảng tháng trong 10 core tables. Sau này bài cung cấp CTE VALUES
  chứa 24 month_start cố định (2024-01 đến 2025-12) để CROSS/LEFT JOIN. Không thêm core
  table, không dùng generate_series khi mục tiêu bài chưa dạy hàm đó. Đây là điều chỉnh
  so với syllabus hiện ghi “bảng tháng”, phải được duyệt trước khi viết lại lesson.
- I29 “sản phẩm chưa có đánh giá”: không có reviews, không thể trả lời từ mô hình này.
  Đề xuất đổi thành “sản phẩm chưa có đơn bán” (NOT EXISTS order_items) hoặc “chưa có
  nhà cung cấp” (NOT EXISTS product_vendors). Nếu giữ review domain, phải dùng fixture
  riêng có khai báo dataset riêng sau này, không giả reviews tồn tại ở sales_orders_v1.
- I17: FULL JOIN order summaries hai giai đoạn hoặc customer/vendor city sets; không
  thêm order.customer_id không tồn tại để tạo orphan.
- I33: chia 0 trên PostgreSQL là lỗi; ví dụ dùng NULLIF, không giảng rằng backend trả inf.
- I43: chọn ROW_NUMBER hay RANK theo yêu cầu có/không nhận đồng hạng; ORDER BY PK để
  oracle deterministic, không dùng DISTINCT để che fan-out.

## 3. Advanced

| Bài/chương | Mô hình / fixture cần thiết | Phạm vi có thể bao phủ |
| --- | --- | --- |
| A01–A06 · Thiết kế & tạo bảng | 10 bảng, keys, snapshot, N:N, self-FK | Chuẩn hóa, CREATE/ALTER/DROP trong workspace, đọc ERD; không gọi tổng cache là chuẩn hóa tuyệt đối |
| A07–A16 · Ghi dữ liệu | orders/items, products, customers, product_vendors | INSERT/UPDATE/DELETE, UPDATE FROM/DELETE USING, UPSERT qua sku/code/email; snapshot line và lỗi kiểu/PK/FK/CHECK |
| A17–A21 · Chất lượng | Nullable/unique/FK rules, email/codes; staging khách bẩn riêng | NOT NULL/UNIQUE/DEFAULT/CHECK; RESTRICT/CASCADE/SET NULL; ROW_NUMBER dedup không phá constraints baseline |
| A22–A26 · Transactions | Đặt order + trừ products.stock_quantity và payments giả lập | ACID/rollback/savepoint, failure giữa transaction, lock theo thứ tự, test nhiều phiên; chuyển tiền ngân hàng cần fixture riêng |
| A27–A31 · Hiệu năng & index | FK indexes, orders(customer_id,ordered_at,order_id), seed mở rộng biệt lập | EXPLAIN/ANALYZE, estimated/actual rows, selective predicates, chi phí ghi; không khẳng định seed nhỏ sẽ dùng index |
| A32–A35 · Views | Projection đơn/line và các tập revenue/refund | CREATE VIEW, giới hạn update với aggregate, roles/GRANT minh họa trong môi trường được kiểm soát sau này |
| A36–A40 · Metadata & SQL an toàn | 10 bảng + composite keys/FKs + generated column | information_schema và catalog khi cần, tham số hóa, quyền tối thiểu; không phụ thuộc wording lỗi/mapping NOT NULL của runtime cũ |
| A41–A50 · Mở rộng / final | stores/category/customer.city, employees/categories trees, orders dates và revenue events | ROLLUP/GROUPING SETS/CUBE, GROUPING phân biệt NULL thật, recursive CTE, gaps/islands, final ứng dụng+báo cáo |

**Ngoại lệ minh bạch:** A26 chuyển tiền cần accounts/balance, không có trong 10 bảng.
Có thể giữ bài với bảng temporary trong isolated workspace và quy trình setup riêng,
hoặc đổi bài sang giữ tồn/ghi order nguyên tử; không gọi payments là tài khoản có số dư.
Tương tự, staging/raw customers và large performance fixture không phải core tables.
Thiết kế này chỉ ghi nhận nhu cầu fixture; chưa tạo chúng hay đổi lesson/Content Contract.

Recursive cycle đối với employees/categories là **dữ liệu lỗi** bị cấm trong baseline.
Bài dạy phát hiện cycle cần temp fixture riêng; không seed cycle trái BR-11. Khi dạy
điểm dừng, có thể dùng cây hợp lệ nhiều tầng trước khi giới thiệu dữ liệu lỗi.

## 4. Seed acceptance plan — chưa tạo seed

Quy mô gợi ý: 30 customers, 4 stores, 16 employees, 10 categories, 30 products,
8 vendors, khoảng 45 product_vendors, 120 orders, 240 order_items, khoảng 160 payments.
Đây là target sizing để tác giả seed cân đối; **không phải count đã cam kết hoặc dữ liệu
đã tồn tại**. Edge cases sau là yêu cầu bắt buộc; khi xung đột, tăng số row thay vì bỏ case.

| Fixture ID | Seed nghĩa vụ / đối soát | Bài tiêu biểu |
| --- | --- | --- |
| F01 | Khách chưa mua, mua nhiều lần, guest order; ít nhất 2 NULL email và 2 NULL city | B09–10, I03/I13/I21 |
| F02 | Tên trùng, tên có khoảng trắng/case khác; email có giá trị vẫn normalized UNIQUE | B25/B30, I15–19 |
| F03 | Lương NULL, lương 0, lương ties, store có nhóm lương toàn NULL, nhiều managers/root | B32–36, I07/I28/I39, A44 |
| F04 | Category không product, product không vendor, vendor không product, product nhiều vendor; preferred 0 hoặc 1 | I01/I12/I29 |
| F05 | Product không bán; unit_price bằng 0; stock=0; cùng giá nhiều products trong một category | B22/B40, I24/I43 |
| F06 | Category forest >=3 levels, employees forest >=3 levels; không cycle hoặc self-loop | A43–44/A48 |
| F07 | Tổng đơn có 99.99, 100.00, 100.01; zero-total order hợp lệ; draft rỗng | Pilot WHERE, B09/B26 |
| F08 | Mỗi status có ví dụ đúng timestamp; placed/shipped/completed có lines; cancelled không ship | B14/B48, I35 |
| F09 | Hai order cùng total; một order có >=2 lines và >=3 payment attempts; một SKU lặp trên hai lines | I09/I30, B33 |
| F10 | Charge split nhiều lần, pending, failed rồi retry, unpaid placed; cap C<=total | I03/I32, A23 |
| F11 | Completed partial refund, full refund, nhiều refunds một charge; cancelled trả đủ trước ship; không refund vượt nguồn | I30/I49, A50 |
| F12 | Unit cost NULL và cost>sale price; có giảm giá toàn dòng và free line | B36/I33, I47 |
| F13 | Khoảng 2024–2025, 29/02/2024, ranh năm/quý/tháng UTC, nhiều order đồng timestamp | B27/I37/I40 |
| F14 | Ít nhất một tháng không order; một tháng không revenue; một tháng revenue dương rồi tháng refund; tháng trước revenue=0 | I08/I44/I49 |
| F15 | Một khách mua 3 ngày liên tiếp rồi gap >=2 ngày; ngày có nhiều orders; dedup ngày trước islands | A45 |
| F16 | Tập customer/vendor names có giao, phần chỉ bên trái/phải, trùng nội bộ và NULL city | I15–19 |
| F17 | Đơn giao chậm, chưa giao, cùng ngày; delivered_at>=shipped_at>=ordered_at | B31 |
| F18 | Product catalog đã đổi giá nhưng historical item.unit_price khác giá hiện tại; employee chuyển store không đổi order.store_id | I06/A50 |
| F19 | Mutation tests biệt lập: PK/FK/NOT NULL/UNIQUE/CHECK/NaN vi phạm, xóa cha, generated không được ghi trực tiếp, rollback/reset | A03/A13/A18/A23 |
| F20 | Case tranh chấp biệt lập: hai charge vượt cap, hai đặt đơn tranh tồn, hierarchy cycle concurrent, total cache lệch | A24/A31/A50 |

Baseline luôn hợp lệ. Các case lỗi F19/F20 chỉ xuất hiện qua transaction thử nghiệm
trong workspace được reset; không lưu row sai vào seed chuẩn. Retry payment references
phải khác nhau; số tiền không là binary floats. Fixture tổng hợp phải giữ đúng grain.

## 5. Quy tắc oracle và kiểm thử trong phase triển khai sau

1. Khóa seed revision/checksum, row IDs, timezone UTC, định dạng numeric/date và expected
   schemas. sales_orders_v1 là ID logic; seed revision nằm trong tài liệu/fixture tooling
   sau này, không tự thêm trường vào Content Contract strict hiện tại.
2. Mỗi exercise ghi ordered hay unordered. Unordered so multiset (giữ duplicate rows),
   không so set. Ordered phải ORDER BY đủ khóa phân biệt; NULL placement tường minh.
3. Đối soát total bằng tổng line_total cho mọi order; đặt C/R/N theo DESIGN;
   đối soát refunds với source, lifetime vs event revenue, timestamp và trạng thái.
4. Query expected SQL được chạy trên PostgreSQL thật khi runtime tồn tại. Query đúng cú
   pháp chỉ là điều kiện cần; phải kiểm tra output và mutation hậu điều kiện.
5. Tránh SELECT * trong oracle nếu bài chấm column schema cố định. Numeric so exact;
   NULL không tự đổi thành empty string/0. Timestamp so instants; display UTC.
6. Bài DML kiểm tra trạng thái sau cả success/failure, rollback và reset workspace;
   không dựa regex SQL để bảo vệ isolation. Private expected rows/reference/grading
   chỉ server-side, không trong public content hoặc gói review này.
7. Kiểm thử portable PostgreSQL cho các khác biệt syllabus: integer division, date
   arithmetic, NULL ordering, alias visibility, division-by-zero, FK actions và catalog.

## 6. Báo cáo kiểm tra tính nhất quán thiết kế

Kiểm tra tĩnh trên năm tài liệu, không chạy PostgreSQL hoặc seed. Kết quả cần được đọc
với giới hạn này; Content System validation không kiểm chứng database schema thật.

| Hạng mục | Kết quả |
| --- | --- |
| Đủ đúng 10 bảng cốt lõi | Đạt; không thêm departments/reviews/accounts/calendar vào core |
| Dictionary ↔ ERD | Đạt; 78 columns, 8 identity PK, 2 composite PK, 13 FK roles, 3 self-reference; target FK có PK/UNIQUE phù hợp |
| Nullable ↔ cardinality ↔ ON DELETE | Đạt; guest/manager/category root/refund-source nullable; SET NULL chỉ ở nullable employee references |
| Giá/discount/line_total/header total | Đạt; discount toàn dòng, generated cùng row, header aggregate qua transaction guard |
| Orders/payment lifecycle | Đạt; enum và timestamp thống nhất, order status không lẫn payment status |
| Cash vs revenue vs refunds | Đạt; USD/UTC, nhận tại delivery, refund theo processed_at; không cộng tiền thu hai lần |
| Coverage syllabus | Đạt về phân loại; các gap B47/B49/I08/I29/I44/I49/A26 được ghi rõ, không khẳng định full legacy compatibility |
| Pilot/stable IDs | Đạt; kiểm kê hai lesson, hai exercise, hai quiz; registry hiện tại vẫn mock 2 bảng, chưa cập nhật |
| Branding/phạm vi | Đạt; tài liệu mới dùng Chalkline; không sửa UI/components/contract/pilot, không schema.sql/seed.sql |
| Gói review | Allowlist source/public content, không private grading/credentials/dependencies/build artifacts; manifest checksum trong ZIP |

Đã chạy kiểm tra tĩnh tự động: đúng 5 tài liệu, 10 entity ERD, 78 column dictionary,
13 cạnh FK, 3 self-reference; table.column references và liên kết Markdown nội bộ
hợp lệ. Đã parse 3 SQL examples (1 thiết kế + 2 pilot) bằng PostgreSQL dialect của
sqlglot; việc parse không thay thế execution PostgreSQL. Content Loader hiện tại vẫn
validate được hai pilot mà không sửa file. Kết quả máy đọc được được đóng gói trong
`REVIEW_CHECKS.json` bên trong ZIP để phân biệt với kết quả test database chưa có.

Các phép tính sanity bằng Decimal đã kiểm tra đúng: lines 100+50=150; C150−R30=N120;
doanh thu event +150−30=120; fan-out 2×3=6. Đây là kiểm tra công thức thiết kế, không
phải expected result của pilot hoặc chứng nhận schema đã được thực thi.

**Còn phải review:** Q01–Q10 ở DESIGN. Đặc biệt Q02/Q04 (doanh thu/refund), Q03
(total guards), Q06 (global stock) và Q08 (syllabus gaps) phải được chốt trước schema/seed.

## 7. Thực thi Phase 3

F01–F18 có assertions non-vacuous trên seed SQL thật; F19 kiểm tra negative mutations
và rollback; F20 kiểm tra các gap trên transaction biệt lập. Ba probe đa phiên có
source nhưng chưa chạy được trong sandbox hiện tại. Xem TEST_RESULTS.md/JSON để biết
chính xác kết quả, không đọc báo cáo tĩnh Phase 2 thành kết quả PostgreSQL.
Seed thực tế gồm 577 rows; counts và inventory opening ở SEED_MANIFEST.json.
