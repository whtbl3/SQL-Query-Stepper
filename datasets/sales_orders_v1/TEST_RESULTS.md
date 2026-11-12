# Chalkline — Phase 3 test results

## Cập nhật host / Phase 4 — 2026-11-10

Người dùng xác nhận trên host: PostgreSQL16 native, `make dataset-init` và
`make dataset-test` đã thành công với **68 SQL assertions**. Đây là kết quả multi-user
được người dùng báo, không phải một lần chạy từ sandbox agent. Raw JSON host chưa có
trong repository nên không thay JSON single-user lịch sử bằng kết quả suy diễn.

Phase4: xem [runner/RESULTS.md](runner/RESULTS.md). `make runner-test` trên host sẽ tạo
runner/HOST_RESULTS.json và runner/HOST_DATASET_RESULTS.json từ login reader thật,
bao gồm kết quả API/timeout/ACL và các probe đa phiên mới nhất. Chúng mới là bằng
chứng xác minh Phase4 sau khi chạy; 68 assertions ở trên không tự chứng minh runner mới.

## Bằng chứng Phase 3 lịch sử

Ngày kiểm tra: 2026-11-10. Báo cáo máy đọc: [TEST_RESULTS.json](TEST_RESULTS.json).
Đây là kết quả PostgreSQL thật, không phải parser-only, DuckDB hoặc mock adapter.

## Môi trường đã chạy

- PostgreSQL **16.2** (Linux x86_64), binaries có sẵn trong môi trường.
- Cluster tạm riêng do test runner tạo bằng initdb, UTF8 / locale C / timezone UTC.
- Engine chạy ở chế độ **single-user** do sandbox không cho bind socket.
- Luồng vận hành đã chuyển sang PostgreSQL native qua manage.sh, không dùng container.
- Đã thử khởi động native với Unix socket riêng ở /tmp, thư mục quyền0700 và không
  listener TCP; host vẫn trả `could not bind Unix address ... Operation not permitted`.
  Đây là hạn chế bind của sandbox, không phải socket directory chưa tồn tại.
- Không thay quyền socket hệ thống. manage.sh qua bash -n; native multi-user startup
  chưa thành công trong sandbox này. Cần chạy make dataset-test trên host để kiểm chứng.

## Kết quả đã đạt

| Hạng mục | Kết quả |
| --- | --- |
| schema.sql thực thi trên PostgreSQL | PASS; đúng 10 bảng / 78 cột |
| Đối chiếu dictionary với catalog thật | PASS; column order, types/precision/scale, nullability, identity/generated |
| FK graph / ON DELETE / ON UPDATE / deferrability | PASS; đủ 13 roles, đúng composite refund FK |
| Metadata Content System ↔ dictionary/catalog | PASS; 10 bảng / 78 cột / 13 relations, giữ interface v1 |
| Seed insert và initialization replay | PASS; schema + seed chạy hai lần, fingerprint không đổi |
| SQL assertions | **68 PASS**, không có FAIL; số notice phải khớp số assertion được khai báo |
| F01–F18 | PASS trên seed, mỗi nhóm có assertion riêng không rỗng |
| F19 | PASS; SQLSTATE negative tests, delete actions, generated/default/identity và rollback |
| F20 sequential gap probes | PASS theo nghĩa phơi bày thiếu guard và rollback sạch; không phải chứng minh race được chặn |
| Toàn seed total/header | PASS; exact numeric sum generated lines cho mọi order |
| Refund/payment invariants trên baseline | PASS; source/method/time/caps, shipment/cancellation funding |
| Revenue event vs lifetime | PASS; delivery revenue trừ refund, order1 lifetime120 khác receipt150 |
| Inventory opening reconciliation | PASS; SEED_MANIFEST opening trừ committed quantities = available snapshot |
| Replay với extra row và identity đã tiến cao | PASS; không mất row, không rewind sequence |
| Canonical seed ID bị sửa | PASS; seed từ chối và rollback nguyên vẹn, không overwrite |
| Natural-key collision với extra row | PASS; UNIQUE error rõ, seed rollback nguyên vẹn |
| Baseline sau tất cả SQL tests | PASS; không còn mutation cố ý, cùng fingerprint ban đầu |
| Content validation / tests | 1 chapter / 2 published pilots hợp lệ; **50 backend content tests PASS** |
| Frontend regression | **234 tests PASS / 37 files**, gồm metadata mới và giữ contextual SchemaViewer |
| TypeScript / Vite production build | PASS; vẫn có cảnh báo chunk lớn của bundle hiện có |
| Build private-data audit | PASS; kiểm tra artifacts không có grading fields/canary |
| Pilot / contract / UI adapter không đổi | So byte với ZIP Phase 2: 19 file content/schema/contract/renderer/adapter giữ nguyên |

Baseline gồm **577 rows**:

| customers | stores | employees | categories | products | vendors | product_vendors | orders | order_items | payments |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | 4 | 16 | 10 | 30 | 8 | 46 | 120 | 238 | 75 |

Fingerprint revision1: `ef4eb16274a0f18f81b9d54c7775ab23`.
Schema/seed SHA-256 được ghi trong JSON report; manifest ZIP ghi SHA-256 từng file.

## Chưa được xác minh / chưa triển khai

**Ba probe PostgreSQL hai phiên chưa chạy**: overpayment, hierarchy cycle, stale stock
assignment. Source đã có trong run_tests.py; --psql chạy chúng trên namespace
probe riêng. Kết quả concurrency trong report hiện là **NOT RUN**, không gọi là PASS.
Single-user không có interprocess locking thực tế, không thể thay bằng nhiều lần
chạy sequential rồi tuyên bố kiểm thử concurrency.

Chưa có production cross-row guards, restricted mutation API, runner hoặc grading;
chưa có trigger tự cập nhật header/trừ stock, retention/immutability enforcement hoặc
cycle prevention nhiều node. Xem [ENFORCEMENT.md](ENFORCEMENT.md).

Không chạy browser regression trong Phase 3: không có UI component thay đổi; frontend
unit/SSR và build đã qua. Full legacy backend API suite không được tuyên bố đã chạy;
50 tests ở trên là bộ Content System cụ thể.

## Tái hiện

Single-user, đặt CHALKLINE_PG_BIN đến PostgreSQL16+ binaries đã cài:

```bash
python3 datasets/sales_orders_v1/run_tests.py --single --report /tmp/chalkline-db-results.json
```

PostgreSQL native trên host có quyền tạo Unix socket:

```bash
./datasets/sales_orders_v1/manage.sh test --report /tmp/chalkline-db-multiuser.json
```

Môi trường PostgreSQL hiện có, PGHOST/PGPORT/PGUSER/PGDATABASE/PGPASSFILE cấu hình ngoài repo:

```bash
python3 datasets/sales_orders_v1/run_tests.py --psql --report /tmp/chalkline-db-multiuser.json
```

Mọi probe lỗi trong báo cáo là regression tests nội bộ, không phải nội dung lesson
chính thức hoặc private grading answers. Chưa viết lại hai pilot và không chuyển phase.
