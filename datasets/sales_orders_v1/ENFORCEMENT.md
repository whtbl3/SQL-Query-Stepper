# Chalkline — Phase 3: enforcement thực tế

Phase 4 bổ sung [read-only SQL Runner](runner/README.md) bằng role riêng; không bổ sung
các mutation guards trong ma trận Phase 3 bên dưới.

Schema revision 1 / seed revision 1. Đây là trạng thái implementation, bổ sung cho
bản thiết kế v1. Không suy từ “seed hợp lệ” thành “mọi cách ghi dữ liệu đều an toàn”.

## Database đã thực thi

| Thành phần | Implementation / bằng chứng |
| --- | --- |
| 10 bảng, 78 cột, types/scale/nullability | schema.sql; test catalog đối chiếu từng cột với Data Dictionary |
| 8 BY DEFAULT identity PK, 2 composite PK | Catalog + duplicate PK/default identity test |
| 13 FK, immediate/NOT DEFERRABLE, đúng delete/update actions | Catalog đối chiếu child/parent columns và action; FK negative, cross-order refund, DELETE tests |
| UNIQUE email/codes/provider reference/vendor SKU | DDL; duplicate email, replay collision tests; NULL vẫn là NULL-distinct theo PostgreSQL |
| CODE/email normalization và nonblank text | Row CHECK, test normalized email/nonblank |
| Nonnegative finite money, quantity/stock limits | Row CHECK; NaN, negative stock, quantity, discount/amount tests |
| isfinite ngày/thời điểm; chronology nội bộ row | Row CHECK; infinity date và payment/order timestamp tests |
| Order/payment enum và tổ hợp timestamp/failure_reason | Row CHECK; mutation negative tests |
| Không self-loop trực tiếp ở manager/category/refund | Row CHECK; manager/category self test; refund có CHECK và composite FK |
| Cùng order cho refund/source | Composite FK; test trỏ payment của order khác bị chặn |
| Tối đa một preferred vendor/product | Partial unique index + mutation negative test |
| Generated STORED line_total, không được assign trực tiếp | Insert/update recalculation và expected SQLSTATE 428C9 |
| Index PK/UNIQUE + 12 indexes cho FK/reporting | schema.sql; không hứa planner sẽ chọn index với seed nhỏ |
| Init/seed atomic và không overwrite | Explicit transaction, namespace marker, advisory lock, preflight canonical-row comparison; replay/conflict tests |

CHECK nullable không thay NOT NULL. Có CHECK loại NaN riêng vì chỉ `>=0` là không đủ.
Giới hạn precision của numeric không phải validator từ chối mọi input có hơn 2 decimals.
Các quan hệ tự tham chiếu trong metadata/ERD có thể hiển thị, không đồng nghĩa đã có
cycle guard nhiều node. Tham khảo [PostgreSQL constraints](https://www.postgresql.org/docs/16/ddl-constraints.html).

## Business rules chỉ kiểm chứng trên seed, chưa có mutation guards

| Quy tắc thiết kế | Seed / tests hiện tại | DB có chặn mọi mutation không? |
| --- | --- | --- |
| orders.total = SUM(line_total), order đặt có ít nhất một line | Đối soát toàn seed, draft rỗng hợp lệ | **Chưa**. Sửa header/line có thể làm lệch tổng |
| C/R/N cap, refund source là charge succeeded, cùng method, per-charge refund cap | Whole-seed invariants + partial/full refund fixtures | **Chưa**, ngoại trừ cùng order và shape của row |
| Shipment/cancel funding, refund trước hủy phải hoàn đủ | Seed invariant, order13 cancellation fixture | **Chưa** có cross-table/status-transition guard |
| Payment final bất biến, retry/recapture/lifecycle hợp lệ | Seed phù hợp và retry/pending/failed fixtures | **Chưa** có transition/immutability guard |
| Employee/category không cycle nhiều node | Recursive traversal seed, depth/coverage tests | **Chưa**. Chỉ self-loop một node bị CHECK chặn |
| Active flags, ngày tham gia/thuê/mở cửa hàng, phân công tại lúc đặt | Seed ngày cố định; order1 lưu historical transfer | **Chưa** có workflow kiểm tra tại thời điểm chuyển trạng thái |
| Trừ/hoàn tồn nguyên tử đúng một lần, inventory opening | SEED_MANIFEST ghi số dư đầu kỳ giả định, reconciliation toàn seed | **Chưa** có stock reservation workflow/locking |
| Retention: chỉ xóa draft chưa payment, không sửa historical lines | FK chặn một số trường hợp; tests rollback | **Chưa** chặn hết theo trạng thái. FK CASCADE không thay authorization |
| Doanh thu delivery/refund event time | Query reconciliation event vs lifetime, order1 net120 | Chỉ là quy tắc báo cáo, chưa có reporting API/view production |

Không cài bất kỳ user-defined transaction trigger, deferred constraint trigger, mutation
routine hoặc SQL Runner/Grading nào trong Phase 3. Ghi trực tiếp bằng owner có thể phá
các bất biến cross-row; baseline dành cho đọc và kiểm thử biệt lập. PostgreSQL container
chưa phải sandbox an toàn để cho learner chạy SQL tùy ý.

## F19/F20: fixtures lỗi không nằm trong seed hợp lệ

F19 chạy các mutation mong đợi lỗi với SQLSTATE cụ thể, test CASCADE/SET NULL/RESTRICT,
SAVEPOINT và rollback; không dùng “bất kỳ exception nào cũng là pass”.

F20 trong tests/test_dataset.sql **cố ý xác nhận các lỗ hổng hiện tại**: header lệch tổng,
cycle nhiều node, hai quyết định charge vượt cap, stale assignment tồn kho. Tất cả ở
SAVEPOINT rồi rollback. Việc test gap qua nghĩa là phát hiện được thiếu guard,
**không** nghĩa race đã được ngăn chặn.

run_tests.py còn có 3 probe hai phiên PostgreSQL với read barrier, schema probe riêng:

1. Hai transaction cùng đọc chưa thu tiền rồi mỗi transaction thu80 của order total120.
2. Hai transaction cùng nhìn manager2/7 là root rồi nối 2→7 và 7→2.
3. Hai transaction cùng thấy stock1 rồi cùng gán stock0 (mất ý định reservation thứ hai).

Đây là tái hiện lỗi với hai phiên có thời điểm đọc chồng lấp, không có random sleep.
Writes được sắp thứ tự sau read barrier; không tuyên bố kiểm thử mọi interleaving.
Các probe không triển khai reservation protocol hoàn chỉnh hay kiểm thử production isolation.
Single-user không chạy được phần này. Kết quả thực tế và các mục NOT RUN ở TEST_RESULTS.md.

## An toàn khi chạy lại

- schema.sql chỉ nhận namespace có marker đúng, tạo mới hoặc chạy lại object IF NOT EXISTS.
  Không DROP/TRUNCATE, không ALTER để sửa drift; đây không phải migration framework.
  Có marker không chứng minh schema còn nguyên: chạy run_tests.py để đối chiếu catalog.
- seed.sql stage toàn bộ expected rows trong TEMP tables, so sánh row có cùng PK trước
  mọi insert; seed ID bị đổi nội dung sẽ fail rõ, không khôi phục đè dữ liệu learner.
  Natural-key collision cũng fail/rollback. Extra rows được giữ nguyên, không bị dọn.
- Identity chỉ tiến lên (GREATEST last_value/max_id), không rewind; sequence không có
  tính rollback như table data. Seed lặp lại không gọi nextval và không đổi canonical rows.
- Test init/canonical fingerprint yêu cầu baseline nguyên vẹn; không dùng suite để
  “sửa” workspace learner. Nếu có mutation làm sai seed, suite dừng thay vì reset ngầm.
- SQL tests rollback mọi table mutation. Replay/concurrency tests tạo schema probe UUID
  của chính lần chạy rồi DROP schema probe đó trong finally; không DROP namespace baseline.
- Atomic rollback không bảo đảm khôi phục identity counters; gaps identity được chấp nhận.
- Schema/seed là nhiều transaction riêng: schema có thể đã tạo thành công khi seed fail.
  Chạy lại sau khi xử lý xung đột hoặc dùng một workspace mới; không có reset phá dữ liệu.
