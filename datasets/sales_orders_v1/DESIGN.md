# Chalkline — Sales Orders Learning Database Design v1

> **Phase 3 implementation:** schema.sql/seed.sql đã được thêm. Trạng thái thực thi và
> giới hạn kiểm thử hiện tại ở [ENFORCEMENT.md](ENFORCEMENT.md) và
> [TEST_RESULTS.md](TEST_RESULTS.md). Phần thiết kế/kiểm kê bên dưới ghi lại quyết định
> và snapshot Phase 2; các câu “chưa triển khai” trong snapshot không thay thế báo cáo
> Phase 3. Các transaction guards phức tạp vẫn chưa triển khai.

Dataset ID: `sales_orders_v1`. Trạng thái: thiết kế đề xuất để review; chưa có schema,
seed, PostgreSQL runtime hoặc grading thực thi. Ngày thiết kế: 2026-11-10.
Dialect tham chiếu: PostgreSQL 16; không suy diễn hành vi từ runtime SQL hiện tại.

## 1. Phạm vi và tài liệu có thẩm quyền

Mô hình bán lẻ giả lập cho Basic, Intermediate, Advanced gồm đúng 10 bảng:
`customers`, `stores`, `employees`, `categories`, `products`, `vendors`,
`product_vendors`, `orders`, `order_items`, `payments`.

- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): toàn bộ columns/types/defaults/constraints.
- [ERD.md](ERD.md): cardinality, FK, hành vi xóa/cập nhật.
- [COVERAGE.md](COVERAGE.md): syllabus, yêu cầu seed và báo cáo nhất quán.
- [PILOT_MIGRATION.md](PILOT_MIGRATION.md): kiểm tra pilot hiện tại, kế hoạch sau này.

Đây không phải hệ thống kế toán, quản trị kho hay thanh toán production. Không đổi
Content Contract v1, registry hiện tại, lesson, adapter, UI hoặc đường dẫn nội bộ.
Mười bảng dưới đây là **mô hình đích**, chưa phải schema đang chạy.

## 2. Grain và quan hệ

| Bảng | Một dòng biểu diễn |
| --- | --- |
| customers | Một hồ sơ khách hàng, không đồng nhất với một người ngoài đời |
| stores | Một cửa hàng/đơn vị ghi nhận bán hàng |
| employees | Một nhân viên cùng cửa hàng hiện tại và quản lý trực tiếp hiện tại |
| categories | Một danh mục trong cây phân cấp |
| products | Một SKU và trạng thái giá/tồn khả dụng hiện tại |
| vendors | Một nhà cung cấp |
| product_vendors | Một cặp sản phẩm–nhà cung cấp với báo giá hiện tại |
| orders | Một đơn hàng tại một cửa hàng, khách có thể là khách vãng lai |
| order_items | Một dòng hàng trong đơn; cùng SKU có thể xuất hiện trên nhiều dòng |
| payments | Một lần yêu cầu thu tiền hoặc hoàn tiền, kể cả pending/failed |

`product_vendors` là quan hệ N:N. `orders` và `products` có N:N qua `order_items`,
nhưng line number mới xác định grain, không phải cặp order/product.
Có self-reference ở employees, categories và payments; bảng cuối phục vụ hoàn tiền.
Không tạo orphan FK để minh họa FULL JOIN: dùng các tập tổng hợp/lọc không khớp.

## 3. Quy ước chung

**BR-01 — Tiền và thời gian.** Toàn dataset dùng USD, không có tỷ giá hoặc thuế/phí vận
chuyển; tiền có hai chữ số thập phân, dùng `numeric`, không dùng float/money. Mọi thời
điểm dùng `timestamptz`; báo cáo và fixtures cố định timezone UTC. Số liệu và con người
đều giả lập. Seed tương lai dùng mốc cố định trong 2024–2025, không phụ thuộc hôm nay.
`CURRENT_DATE`/`CURRENT_TIMESTAMP` chỉ là default khi thực hành INSERT; không dùng để
sinh đáp án seed. Lỗi nhập số quá nhiều chữ số thập phân cần được giải thích: typemod
numeric có thể làm tròn trước CHECK, không mặc nhiên từ chối mọi đầu vào đó.
[PostgreSQL numeric types](https://www.postgresql.org/docs/16/datatype-numeric.html).

**BR-02 — Định danh.** PK đơn là `integer` identity BY DEFAULT, có CHECK dương để seed
được gán ID cố định. Không hứa identity liên tục hay rollback sẽ lấy lại số. Natural
codes (store_code, category_code, sku, vendor_code) duy nhất, uppercase, trim, không
rỗng. Email nếu có thì lowercase/trim và duy nhất trong từng bảng; không UNIQUE xuyên
customers/employees/vendors. NULL email được phép ở customers/vendors. Tên không unique;
giữ khác biệt chữ hoa/khoảng trắng hợp lệ để học chuẩn hóa. Không lưu PII thực.

**BR-03 — Lịch sử.** Giá catalog, báo giá vendor, tồn và lương là snapshot hiện tại.
Giá/cost tại thời điểm bán được chụp trong order_items; không tính doanh thu lịch sử từ
products.unit_price. Nhân viên có thể chuyển cửa hàng; orders.store_id là nơi phát sinh
lịch sử. Không áp FK composite buộc nhân viên mãi thuộc cửa hàng đó. Khi đặt đơn mới,
workflow kiểm tra nhân viên đang active và thuộc đúng cửa hàng; chuyển nhân viên về sau
không làm đơn cũ mất hợp lệ. Không có bảng lịch sử nhân sự hoặc lịch sử giá ở v1.

## 4. Giá, giảm giá và tổng đơn

**BR-04 — Một nguồn sự thật cho giá trị đơn.**

- `order_items.unit_price`: giá **một đơn vị** trước giảm, snapshot, có thể bằng 0.
- `quantity`: số nguyên 1–10000. Không bán theo trọng lượng trong v1.
- `discount_amount`: giảm cho **toàn dòng**, không phải phần trăm hoặc giảm mỗi đơn vị;
  nằm trong [0, quantity × unit_price]. Không thêm giảm giá cấp đơn.
- `line_total = quantity::numeric * unit_price - discount_amount`, generated STORED.
  Đầu vào đều scale 2 nên không cần vòng làm tròn bổ sung cho phép tính này.
- `orders.total = COALESCE(SUM(order_items.line_total), 0)`: header cache để Basic có thể
  tổng hợp một bảng trước khi học JOIN. Không phải generated column vì phụ thuộc bảng
  khác. Mỗi transaction commit phải khớp tuyệt đối, không dùng epsilon.
- `unit_cost` của dòng nullable; không biết cost phải giữ NULL, không coi là 0.
  Lãi gộp dòng biết cost = line_total − quantity × unit_cost; có thể âm.
  Không gọi tổng lãi trên các dòng biết cost là lãi đầy đủ của đơn nếu còn NULL.

Ví dụ thiết kế (không phải seed): 2 × 60.00 − 20.00 = 100.00; dòng tiếp theo
1 × 50.00 − 0.00 = 50.00; total = 150.00. Thay giá catalog không thay các con số này.
Tổng/order/amount có `numeric(18,2)`; overflow bị từ chối, không cắt số hoặc đổi float.
NaN bị cấm bằng constraint tường minh. Giá và cost đơn vị dùng `numeric(12,2)`.

## 5. Vòng đời đơn hàng

**BR-05 — Trạng thái đơn độc lập trạng thái tiền.** `status` chỉ gồm:
`draft`, `placed`, `shipped`, `completed`, `cancelled`.

| Trạng thái | Dòng hàng / thời điểm | Chuyển tiếp cho phép |
| --- | --- | --- |
| draft | 0 hoặc nhiều dòng; chưa ship/deliver/cancel | placed hoặc cancelled |
| placed | Ít nhất một dòng; chưa ship/deliver/cancel | shipped hoặc cancelled |
| shipped | Ít nhất một dòng; có shipped_at, chưa delivered_at/cancelled_at | completed |
| completed | Có shipped_at và delivered_at, không cancelled_at | Terminal; có thể hoàn tiền |
| cancelled | Có cancelled_at; chưa ship/deliver; net collected = 0 | Terminal |

`ordered_at` là lúc tạo bản ghi đơn, kể cả draft, không phải lúc giao hàng.
Mọi thời điểm có giá trị phải >= ordered_at; delivered_at >= shipped_at.
Không hủy sau khi shipped; trả hàng vật lý không thuộc v1. Refund sau completed là
điều chỉnh tiền, không chuyển đơn thành cancelled. Không sửa/xóa dòng, customer/store,
ordered_at hoặc total sau khi placed. Cancelled từ draft có thể không có dòng.
Dòng historical giữ nguyên khi hủy. Chỉ được xóa đơn draft, chưa có payment, trong workflow.

**BR-06 — Khách và phân công.** customer_id nullable = khách vãng lai; không tạo khách
fake ID 0. employee_id nullable = online/chưa phân công, hoặc nhân viên đã được xóa theo
chính sách FK; không dùng NULL để diễn giải “không có nhân viên tồn tại”. Store bắt buộc. Khi chuyển draft → placed, store/customer (nếu có) phải active và
store đã mở, customer đã tham gia, employee (nếu có) đã được thuê trước hoặc trong ngày
ordered_at tính theo UTC. Đây là kiểm tra tại lúc đặt đơn; active flags hiện tại hoặc
việc chuyển cửa hàng về sau không được dùng để vô hiệu hóa lịch sử.

## 6. Thu tiền, hoàn tiền và trạng thái thanh toán

**BR-07 — Event tiền.** payments.type = charge hoặc refund; mọi amount > 0.
status = pending/succeeded/failed. Chỉ succeeded mới ảnh hưởng số tiền. Final succeeded/
failed bất biến; retry tạo payment mới với ID/provider_reference mới. Refund liên kết
một charge succeeded qua refund_of_payment_id, phải cùng order và method, không tham
chiếu refund. Có thể nhiều partial refunds cho một charge; tổng refund succeeded của
charge không vượt amount charge. Refund pending chưa trừ tiền và không được tính doanh thu.
Một pending có thể kết thúc succeeded/failed, không chuyển ngược trạng thái.
requested_at >= order.ordered_at; source charge processed_at <= refund.requested_at;
refund khởi tạo sau completed phải có requested_at >= delivered_at.

Đặt C = tổng charge succeeded, R = tổng refund succeeded, N = C − R, mặc định tổng rỗng
là 0. Khi commit phải có 0 <= R <= C <= orders.total; không cho overpayment, recapture
sau refund, charge trên draft/cancelled, hoặc payment trên đơn total=0. Charge pending/
failed có thể có amount vượt dư nợ nhưng không được chuyển succeeded nếu vượt giới hạn.
Refund chỉ khởi tạo ở placed (để hủy) hoặc completed; không hoàn khi shipped. Refund
của placed buộc đi cùng giao dịch hủy và hoàn đủ để N=0; đặt final refund succeeded và
cancel trong cùng transaction. Refund failed/pending ở placed chưa cho phép cancel khi
còn N>0. Hủy đơn không thu tiền có thể bỏ qua refund; các pending payment phải kết thúc
failed trước cancel. Cancelled không có payment pending, không phát sinh event mới.

**BR-08 — Trạng thái tiền là kết quả suy ra, không lưu payment_status vào orders.**
Đánh giá thứ tự từ trên xuống; pending/failed trong hai dòng cuối chỉ xét charge:

| Điều kiện | Nhãn suy ra |
| --- | --- |
| total = 0 | not_required |
| R > 0 và R = C | refunded |
| R > 0 và R < C | partially_refunded |
| C = total và total > 0 | paid |
| 0 < C < total | partially_paid |
| C = 0 và tồn tại charge pending | pending |
| C = 0 và không pending nhưng có charge failed | failed |
| C = R = 0 và không thuộc các trường hợp trên | unpaid |

Pending refund không đổi nhãn tiền; có thể hiển thị refund_pending như chỉ báo phụ sau
này. Nhãn failed không có nghĩa không thể retry. Được ship khi N=total và không có
payment pending; total=0 có thể ship không cần payment. Completed có thể partially_refunded/
refunded sau giao hàng, không bị diễn giải thành đơn chưa từng thanh toán.

## 7. Doanh thu và tránh nhân dòng

**BR-09 — Phân biệt chỉ số.**

| Chỉ số | Quy tắc / trục thời gian |
| --- | --- |
| Giá trị đơn / order value | orders.total, gồm cả draft/cancelled nếu chưa lọc |
| Giá trị đặt hàng còn hiệu lực | SUM(total) của placed/shipped/completed, nhóm ordered_at UTC; là snapshot theo trạng thái hiện tại |
| Tiền thu ròng | Charge succeeded trừ refund succeeded, theo processed_at UTC, mọi đơn |
| Doanh thu ghi nhận | +total tại delivered_at cho completed; −refund succeeded của completed tại processed_at |
| Doanh thu thuần vòng đời | total − R cho completed; đơn khác đóng góp 0 |

Refund trước giao để hủy là trả lại tiền khách, **không** là giảm doanh thu đã ghi nhận.
Không cộng charge vào doanh thu thêm lần nữa. Tháng giao và tháng refund có thể khác nhau:
đơn total150 giao tháng 1, hoàn30 tháng 2 → doanh thu tháng1 +150, tháng2 −30,
vòng đời120. Tiền thu có thể ở tháng trước giao. Đây là quy ước bài học giản lược,
không phải chuẩn báo cáo tài chính hoặc tư vấn kế toán.

Ví dụ query thiết kế, chưa được thực thi trên database thật:

```sql
SELECT date_trunc('month', ordered_at AT TIME ZONE 'UTC')::date AS month,
       SUM(total) AS booked_value
FROM orders
WHERE status IN ('placed', 'shipped', 'completed')
GROUP BY 1
ORDER BY 1;
```

Khi nối items và payments cùng order, cần tổng hợp **mỗi bảng con riêng** rồi JOIN.
Ví dụ 2 dòng hàng × 3 payments = 6 dòng; SUM(total) sau JOIN đó là sai. Không chữa bằng
SUM(DISTINCT total), vì hai đơn khác nhau có thể cùng total. Các view báo cáo tương lai
chỉ là projection, không phải bảng cốt lõi thứ 11.

## 8. Tồn kho, danh mục và nhân sự

**BR-10 — Kho.** products.stock_quantity là tồn **khả dụng toàn hệ thống** hiện tại,
không phải tồn từng store, không suy từ toàn bộ orders vì không có sổ nhập kho. Khi
triển khai workflow đầy đủ: placed trừ tồn theo tổng quantity mỗi SKU, hủy placed
hoàn tồn đúng một lần; shipped/completed không trừ thêm. Hoàn tiền sau completed không
tự tăng kho. Seed phải có số dư đầu kỳ giả định để đối soát kịch bản; không giả vờ có
bảng nhập hàng. Giá trị tồn kho Basic = unit_price × stock_quantity là giá trị theo
giá bán catalog, không phải giá vốn kế toán. Các bài DML không thay baseline chung.

**BR-11 — Cây và nhà cung cấp.** manager_id và parent_category_id không tự trỏ, không
chu trình, có nhiều root, độ sâu seed tối đa 5. FK và CHECK self != id không tự chặn
chu trình nhiều node. Preferred vendor tối đa một/product; có thể không có. Một vendor
không nhất thiết cung cấp mọi sản phẩm; products không có vendor vẫn hợp lệ. lead_time_days
NULL là chưa biết, 0 là giao ngay. Chỉ catalog active được dùng khi đặt đơn mới; không
ép lịch sử orders mất hợp lệ khi đổi active flag.

## 9. Ràng buộc cần triển khai ở phase sau

| Lớp | Trách nhiệm thiết kế |
| --- | --- |
| Row constraints | PK/FK/NOT NULL/UNIQUE/CHECK/default và generated line_total theo dictionary |
| Unique index | Partial UNIQUE(product_id) WHERE is_preferred cho vendor ưu tiên |
| Workflow/transaction + DB guard | Total bằng tổng dòng, số dòng khi placed, trạng thái bất biến, payment/refund cap và loại cha, cây không cycle, cùng cửa hàng tại thời điểm đặt đơn, tồn kho và trạng thái active |
| Seed acceptance | Dữ liệu giả lập, các edge cases, đối soát tiền, kết quả deterministic và coverage |

Cross-row rules không được quảng bá là CHECK đơn giản: PostgreSQL CHECK không bảo đảm
điều kiện trên các dòng/bảng khác. Dự kiến mutation routine giới hạn quyền, lock parent
order trước khi sửa lines/payments/status; lock products theo product_id tăng dần;
refund lock cả charge gốc. Cập nhật total trong cùng transaction; deferred constraint
trigger kiểm tra tổng và bất biến tại commit. Triggers phải bao phủ cả cập nhật header,
child inserts/updates/deletes và mutation đường trực tiếp; hierarchy changes phải được
serialize để tránh tạo cycle khi ghi đồng thời. Những cơ chế này **chưa tồn tại**.
[PostgreSQL constraints](https://www.postgresql.org/docs/16/ddl-constraints.html).

Generated line_total chỉ dùng cột cùng dòng; không tham chiếu SUM bảng con.
[PostgreSQL generated columns](https://www.postgresql.org/docs/16/ddl-generated-columns.html).
Nhóm tháng bằng UTC tường minh để không phụ thuộc session timezone.
[PostgreSQL date/time functions](https://www.postgresql.org/docs/16/functions-datetime.html).

Chỉ số được đề xuất ngoài index PK/UNIQUE: FK indexes trên child columns; orders
(customer_id, ordered_at, order_id), orders(store_id, ordered_at, order_id),
orders(status, delivered_at, order_id), payments(order_id, status, type),
products(category_id, unit_price, product_id). order_items PK đã có order_id làm prefix;
product_vendors PK có product_id prefix, cần index riêng vendor_id. Chưa tạo index hoặc
cam kết EXPLAIN sẽ chọn index khi seed nhỏ. Hiệu năng học trên fixture lớn biệt lập.

## 10. Quyết định nghiệp vụ cần review trước schema/seed

| ID | Đề xuất v1 cần chốt | Hệ quả nếu đổi |
| --- | --- | --- |
| Q01 | USD, 2 decimal, UTC; không thuế/phí/FX | Đổi currency/timezone làm đổi kết quả và rounding |
| Q02 | Revenue tại delivered_at, refund theo processed_at | Phải viết lại oracle báo cáo nếu dùng ngày đặt/thu tiền |
| Q03 | Giữ orders.total cache; generated line_total | Cần DB guards/locking, không chỉ DDL CHECK |
| Q04 | Không overpay/recapture; refund sau completed hoặc khi hủy placed | Chốt mức độ thực tế của bài payments, không có return/refund status trên orders |
| Q05 | Cho guest orders, salary/cost/city NULL; email normalized UNIQUE | Quyết định fixtures NULL, privacy và bài dedup |
| Q06 | Global available stock, không kho từng store, không purchase ledger | Không thể dạy tồn theo chi nhánh hoặc tính giá vốn nhập kho từ 10 bảng |
| Q07 | Lưu lịch sử store trên order, nhân viên có thể chuyển store | Báo cáo dùng orders.store_id; nhân sự hiện tại khác lịch sử |
| Q08 | Giữ 10 bảng; adaptation/fixture riêng cho departments, reviews, months, accounts | Coverage có ngoại lệ rõ ràng, cần review nội dung sau, chưa sửa syllabus |
| Q09 | FK actions theo ERD; final payment/order bất biến qua workflow | DDL FK một mình không bảo đảm retention nghiệp vụ |
| Q10 | Giữ stable IDs của hai pilot nếu nâng cấp cùng bài | Không mất progress hoặc tạo bài trùng; chưa quyết định publish chính thức |

Dừng ở thiết kế v1. Không tự tạo schema.sql, seed.sql, backend hoặc nội dung khóa học.
