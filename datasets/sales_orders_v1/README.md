# Chalkline — Sales Orders Database v1 / Phase 3

PostgreSQL schema/seed cho 10 bảng đã thiết kế. Phase 4 đã nối Content System với PostgreSQL read-only runner riêng; xem
[runner/README.md](runner/README.md) và chạy `make runner-init`, `make runner-test` trên host.
Automatic grading và writable workspace chưa triển khai.
Hai lesson pilot và stable IDs giữ nguyên; registry giờ mô tả đủ 10 bảng nhưng
SchemaViewer vẫn chỉ hiển thị context bài học.

Đọc [ENFORCEMENT.md](ENFORCEMENT.md) trước khi coi dataset là writable sandbox:
row constraints đã có; cross-row transaction guards chưa triển khai.
[TEST_RESULTS.md](TEST_RESULTS.md) ghi kết quả engine thật và giới hạn môi trường.
Thiết kế gốc: [DESIGN.md](DESIGN.md), [DATA_DICTIONARY.md](DATA_DICTIONARY.md),
[ERD.md](ERD.md), [COVERAGE.md](COVERAGE.md), [PILOT_MIGRATION.md](PILOT_MIGRATION.md).

## Files

- schema.sql: namespace sales_orders_v1, 10 tables, 78 columns, 13 FK và indexes.
- seed.sql: seed revision1, SQL thuần deterministic, không random/clock cho canonical data.
- SEED_MANIFEST.json: counts, fingerprint, currency/timezone, opening-stock assumption.
  Là facts của dataset giả lập công khai, không phải đáp án exercise/quiz.
- tests/assertions.sql, tests/test_dataset.sql: SQL assertions, F01–F20 fixtures/probes.
- run_tests.py: Python stdlib; chạy psql trực tiếp hoặc real PostgreSQL single-user.
- manage.sh: PostgreSQL native, cluster riêng và Unix socket riêng theo workspace.
  Không cần container, không mở listener TCP, không thay cấu hình server khác.

## PostgreSQL native (luồng mặc định)

Cài PostgreSQL 16+ và đặt CHALKLINE_PG_BIN đến thư mục có pg_ctl/initdb/psql/createdb,
hoặc đưa các binaries đó vào PATH. Ví dụ trên Linux nếu cài qua package PostgreSQL:

```bash
export CHALKLINE_PG_BIN=/usr/lib/postgresql/16/bin
make dataset-init
make dataset-test
./datasets/sales_orders_v1/manage.sh psql -c 'TABLE sales_orders_v1.customers'
./datasets/sales_orders_v1/manage.sh down
```

Cluster của riêng project được giữ tại `app/.local/sales-orders-postgres/data` (gitignored).
Socket nằm trong `/tmp/chalkline-<uid>-<workspace-hash>-socket`, quyền 0700, tách khỏi
socket PostgreSQL hệ thống; listen_addresses rỗng nên không chiếm cổng TCP 5432.
Auth dùng peer cho user hệ điều hành hiện tại, không sinh password hoặc secret file.
Lệnh down chỉ dừng cluster do script tạo, không xóa data. Init chạy lại giữ nguyên dữ liệu.
Dùng `manage.sh status` để kiểm tra process. Up/down không quản lý PostgreSQL bên ngoài.

## Kết nối PostgreSQL có sẵn

Nếu PGHOST được đặt, manage.sh dùng server đó thay vì tạo local cluster. Cấu hình
PGHOST (socket directory hoặc hostname), PGPORT, PGUSER, PGDATABASE và PGPASSFILE bên
ngoài repo; PGDATABASE phải được đặt rõ và database học tập phải đã tồn tại.
Không ghi mật khẩu vào CLI, report hoặc shell history.

```bash
export PGHOST=/var/run/postgresql
export PGDATABASE=chalkline_sales_orders
make dataset-init
make dataset-test
```

Có thể gọi trực tiếp psql hoặc test runner:

```bash
psql -X -v ON_ERROR_STOP=1 -f datasets/sales_orders_v1/schema.sql
psql -X -v ON_ERROR_STOP=1 -f datasets/sales_orders_v1/seed.sql
python3 datasets/sales_orders_v1/run_tests.py --psql --report /tmp/chalkline-db-results.json
```

## Phân biệt lỗi socket

- `No such file or directory`: kiểm tra server đã chạy, PGHOST đúng thư mục socket và
  PGPORT khớp server. Với local cluster, chạy manage.sh up/status.
- `Permission denied` khi kết nối: kiểm tra quyền thư mục và peer auth/user; không
  chmod/chown socket hệ thống để dùng chung thiếu kiểm soát.
- `could not bind Unix address ... Operation not permitted` khi khởi động trong sandbox:
  host đang chặn bind, kể cả socket ở thư mục private 0700. Đổi SQL/chmod không gỡ được
  hạn chế này. Chạy make dataset-init/dataset-test trên terminal host có quyền socket,
  hoặc dùng một PostgreSQL có sẵn mà môi trường được phép kết nối.

Script báo lỗi và dừng khi bind thất bại; không chuyển ngầm sang single-user rồi gọi
concurrency là PASS. Chế độ --single dưới đây chỉ là kiểm thử offline được chọn rõ ràng.

`ON_ERROR_STOP` là bắt buộc khi chạy SQL file để không tiếp tục sau lỗi.
SQL scripts không có psql-specific meta commands.
[PostgreSQL psql](https://www.postgresql.org/docs/16/app-psql.html).
Schema names được qualify; câu SQL dạy sau này có thể SET search_path=sales_orders_v1
trong phiên PostgreSQL được kiểm soát. Phase này không cấu hình adapter của sản phẩm.

## Chạy engine thật khi không được mở socket

Cần PostgreSQL 16+ binaries (postgres và initdb), không phải DuckDB hoặc emulator.
Đặt CHALKLINE_PG_BIN đến thư mục binaries đã cài, rồi:

```bash
python3 datasets/sales_orders_v1/run_tests.py --single --report /tmp/chalkline-db-results.json
```

Runner tạo cluster tạm mới, chạy postgres --single và xóa cluster của chính nó khi xong;
không nhận đường dẫn data directory của server đang chạy. Không dùng -j để tự nối tới
cluster production. Single-user có quyền superuser nội bộ và không có đa phiên/locking
thực tế, nên concurrency luôn được ghi NOT RUN. Đây là engine PostgreSQL thật để kiểm
tra DDL, constraints và SQL; không thay thế test multi-user.
[PostgreSQL single-user mode](https://www.postgresql.org/docs/16/app-postgres.html#APP-POSTGRES-SINGLE-USER).

## Dataset / replay policy

Có 577 canonical rows: customers30, stores4, employees16, categories10, products30,
vendors8, product_vendors46, orders120, order_items238, payments75. Master records từ
2020 để có trước giao dịch; order/payment timeline cố định 2024–2025, UTC, USD.
Số lượng khác sizing gợi ý trong thiết kế (không ràng buộc); tất cả edge cases bắt buộc
F01–F18 có assertions riêng. F19/F20 là mutations thử nghiệm, không corrupt seed.

Generated line_total là nguồn truth cấp line. orders.total được tính từ lines trong
seed; sửa dòng ngoài seed **chưa tự cập nhật** header. Stock là available snapshot;
SEED_MANIFEST có opening balance để đối soát quantities placed/shipped/completed,
không giả có purchase ledger. Chưa có trigger trừ/hoàn stock.

Chạy schema/seed lại không xóa hay overwrite rows. Nếu canonical PK đã bị sửa, seed
fail; nếu extra row chiếm natural key của seed, seed fail/rollback. Giữ extra rows và
sequence cao hơn. Không dùng INSERT ON CONFLICT UPDATE để âm thầm xóa công sức learner.
Đọc thêm chính sách namespace/drift/sequence trong ENFORCEMENT.md.

## Content System regression và package

Từ app:

```bash
make content-validate content-test
npm --prefix frontend run build
make content-audit
python3 datasets/sales_orders_v1/package_review.py
```

Script packaging dùng allowlist, không thu .env, secret files, private grading,
node_modules, .venv, pgdata, dist, auth state, archive cũ hoặc test logs. File JSON
TEST_RESULTS.json là báo cáo kiểm thử đã biên tập không có credentials, không build artifact.
ZIP chứa source/test/schema/seed/docs và manifest SHA-256 để gửi review, không phải
bản deployment hoặc xác nhận production security.
