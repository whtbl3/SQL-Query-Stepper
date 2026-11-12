# Chalkline — PostgreSQL Read-Only Runner / Phase 4

Runner thật dành cho lessons Content System, tách khỏi Visualizer/DuckDB đang có.
Không có DDL/DML workspace, automatic grading hoặc migration toàn bộ legacy lessons.
Content Contract v1, IDs và Hybrid V8 layout/colors/typography/navigation giữ nguyên.
Chỉ notice mock trong pilot SELECT được cập nhật cho đúng runtime; SQL và metadata không đổi.

## Kiến trúc đã kiểm tra và thay đổi

- FastAPI hiện có `/api/steps`, `/api/check`, `/api/tables` dùng Engine/DuckDB và lock
  riêng. Chúng vẫn hoạt động như cũ. Route mới `/api/sql/execute` thuộc pg_api.py;
  không tái sử dụng API grading nhận reference SQL từ browser.
- CodeMirror SqlEditor và SqlCode highlighting được tái sử dụng. LessonRenderer gọi
  postgresRunner mặc định; nút chạy và Ctrl+Enter trong exercise gọi API thật.
  Execution state idle/running/success/error; kết quả/error/truncation render tại vị trí cũ.
- QueryRequest thêm optional lessonId/exerciseId ở adapter, **không đổi Content Contract**.
  Browser không gửi DSN/credentials hoặc quyết định quyền qua allowedTables.
- Backend resolve published lesson/exercise stable ID và dataset rồi lấy tables_used/
  allowed_tables từ file content. Advanced/Intermediate yêu cầu session đăng nhập.
  Backend cache invalidates theo mtime/size content files khi tác giả thêm/sửa lesson.
- Grading vẫn unavailable; chạy thành công không đánh dấu exercise đúng hoặc cấp điểm.
  Mock runner chỉ còn dành cho test/injection rõ ràng; không fallback ngầm khi PostgreSQL lỗi.

## Cài và cấp role trên host PostgreSQL native

Từ app, dùng PostgreSQL16+ native và Python3.12 của backend:

```bash
make install
make dataset-init
make runner-init
make runner-test
make dev
```

`runner-init` là thao tác admin explicit; API/build không tự tạo role hoặc sửa HBA.
Nó chạy runner/roles.sql bằng kết nối admin PG* của manage.sh, tạo/chuẩn hóa role
`chalkline_reader`, cấp CONNECT/USAGE/SELECT đúng 10 bảng, không quyền ghi/sequence/role
membership/superuser/ownership. Role có CONNECTION LIMIT4, không grant quyền tự động
cho bảng mới. Thiết lập lại không xóa dữ liệu. Role cùng tên nhưng không có marker
Chalkline bị từ chối thay vì chiếm dụng.

**Phạm vi quyền:** chỉ chạy provisioning trong database học tập riêng
`chalkline_sales_orders`. Script thu hồi PUBLIC TEMP/CREATE trong database này,
CREATE trên public/dataset schema và PUBLIC quyền đối với dataset objects để không
nhận quyền ghi gián tiếp. Nó không thay database khác hoặc toàn bộ cluster defaults.
Cần quyền administrator để đặt temp_file_limit. Không dùng database owner/superuser
thực thi learner SQL: runtime kiểm tra current_user **và session_user** cùng là reader,
flags, membership, ownership, effective object privileges và transaction mode trước query.
Schema có function tự định nghĩa hoặc relation không an toàn mà reader truy cập được
sẽ fail closed; không dùng role audit làm “cảnh báo rồi vẫn chạy”.

Native cluster do manage.sh sở hữu: helper thêm đúng một local SCRAM rule cho reader
trước peer rule, reload cấu hình, xác minh login thật. Password sinh ngẫu nhiên nằm
trong `.local/sales-orders-postgres/reader.pgpass` (0600); config kết nối
`.local/sales-orders-postgres/runner.json` (0600). Cả thư mục đã gitignore và không vào
ZIP. Backend đọc config đó, không lấy PGUSER owner từ môi trường admin làm fallback.
Dừng server bằng manage.sh down vẫn giữ data/config.

PostgreSQL bên ngoài: đặt PGHOST/PGPORT/PGUSER/PGDATABASE cho **admin** khi provisioning.
Helper không sửa HBA hệ thống; administrator phải thiết lập local SCRAM rule cho
chalkline_reader trước. Với TCP, cấu hình auth/TLS theo server được quản lý.
Có thể đặt `CHALKLINE_RUNNER_DSN` trong env backend dùng reader và passfile ngoài repo.
Ví dụ giá trị cấu hình không có password literal:

```text
host=/path/to/socket dbname=chalkline_sales_orders user=chalkline_reader passfile=/private/path/reader.pgpass
```

Không ghi credentials vào source, frontend, report hoặc shell history. Driver psycopg2
đã được thêm vào backend dependencies; frontend không thêm dependency runtime.

## API

```http
POST /api/sql/execute
Content-Type: application/json
```

```json
{
  "sql": "SELECT customer_id, name FROM customers ORDER BY customer_id",
  "dataset_id": "sales_orders_v1",
  "lesson_id": "sql-pilot-select",
  "exercise_id": null
}
```

Success HTTP200: engine=postgresql, status=success, columns, rows, truncated,
elapsed_ms, request_id. Decimal trả string để giữ exact precision; BIGINT ngoài miền
JS safe integer cũng là string; NULL giữ null; dates/timestamps ISO với session UTC.
Lỗi trả engine=postgresql, status=error, columns/rows rỗng và error.code/message,
cùng HTTP400/401/403/404/408/413/422/429/503 phù hợp. Connection/credential errors bị
sanitize; lỗi SQL của người học trả SQLSTATE/message_primary giới hạn500 ký tự.
Không tuyên bố PostgreSQL đã thực thi khi API trả lỗi cấu hình/kết nối.

## Query policy và quyền database

SQL được parse PostgreSQL bằng sqlglot, kiểm tra **toàn AST** theo allowlist và render
lại AST đã kiểm tra. Không chạy raw input sau parse thất bại. Hỗ trợ một SELECT,
JOIN/GROUP BY/HAVING, subquery, UNION/INTERSECT/EXCEPT, **CTE không đệ quy**, window
functions, aggregates và một tập built-in scalar functions trong pg_policy.py.
Search path pg_catalog,sales_orders_v1; compiler qualify physical tables vào dataset,
CTE aliases giữ nguyên nên SQL ví dụ không cần schema prefix.

Không cho multi-statement, writable CTE, SELECT INTO, row locks, commands/DDL/DML,
COPY/DO/EXPLAIN, SET/RESET/ROLE, catalog/other-schema tables, table-valued functions,
user-defined/dangerous functions (pg_read_file/set_config/pg_notify/pg_sleep/advisory
locks/nextval/lo_import…), custom types/operators hoặc unresolved structures.
REPLACE chỉ nhận source column/literal và literal pattern/replacement<=256 ký tự,
không cho nested expansion. Array/string aggregation và recursive CTE chưa hỗ trợ ở
v1 để hạn chế accumulator/string expansion không kiểm soát. Query không được hỗ trợ
bị báo lỗi rõ, không chuyển sang DuckDB để “chạy cho được”.

Allowlist là defense in depth, **không phải regex security boundary**. Lớp bắt buộc
bên dưới là dedicated role ACL + READ ONLY transaction. Password/role không đi browser.
Không cấp quyền SELECT public/default cho mọi bảng tương lai. Grading files không nằm
trong PostgreSQL dataset hoặc nguồn đọc của API.

## Giới hạn thực thi và tài nguyên

| Giới hạn | Giá trị / cách thực thi |
| --- | --- |
| HTTP request | 32KiB, kiểm byte trong stream trước JSON parse |
| SQL | 16KiB UTF8; <=1000 AST nodes, depth<=64 |
| DB connect | connect_timeout3s |
| SQL statement / lock | statement_timeout2s, lock_timeout250ms |
| Tổng thao tác trên connection | Timer cancel3s sau connect + kiểm thời gian fetch; connect có budget riêng |
| Idle transaction | 2s |
| Result | 200 rows; FETCH thêm1 để biết truncated; tối đa64 columns |
| Data payload budget | 256KiB cho columns/row JSON, dừng trước row vượt budget; envelope nhỏ thêm ngoài budget |
| Concurrency | Semaphore4/process + CONNECTION LIMIT4 trên role toàn server |
| Memory/disk planning | work_mem4MB/operator, temp_file_limit16MB/backend, parallel workers0, JIT off |
| Session lifecycle | Connection riêng mỗi query, server-side cursor fetch1, rollback rồi close cả success/error |

Client abort/unmount hủy fetch và bỏ phản hồi stale; chưa hứa cancel PostgreSQL ngay khi
client disconnect, vì server timeout/cancel timer vẫn là budget bắt buộc. Không reuse
connection nên session/advisory state không thể rò sang learner khác.

work_mem **không phải hard RSS cap cho toàn backend**, timeout không phải CPU quota
của OS; native PostgreSQL chưa được tách bằng cgroup/MemoryMax riêng trong phase này.
Một cell lớn có thể được libpq nhận trước khi áp output budget. Dataset được quản lý,
function/recursive restrictions, timeout và disk/concurrency caps giảm phạm vi nhưng
không thay thế host-level resource isolation cho một dịch vụ public hostile quy mô lớn.
Không quảng bá read-only role là sandbox đầy đủ cho SQL tùy ý.
[PostgreSQL read-only transactions](https://www.postgresql.org/docs/16/sql-set-transaction.html),
[connection defaults](https://www.postgresql.org/docs/16/runtime-config-client.html).

## Kiểm thử và bằng chứng từ host

```bash
make runner-unit-test
make runner-test
```

runner-test chạy trên host qua manage.sh, dùng **login reader thật**, audit quyền, chạy
lại dataset multi-user tests và 33 tests API/driver/timeout/ACL trong test_pg_live.py.
Kết quả được lưu `runner/HOST_RESULTS.json` và `runner/HOST_DATASET_RESULTS.json` không
chứa credentials. Không skip connection failures khi target này được chọn.

Agent không truy cập socket host được; xem [RESULTS.md](RESULTS.md) để phân biệt unit
mocks, PostgreSQL single-user ACL/SQL thật và kết quả host người dùng đã báo. Offline
checker không phải bằng chứng password/HBA/login/ASGI→driver đã hoạt động trên host.

```bash
CHALKLINE_PG_BIN=/path/to/postgresql/bin make dataset-test-single
backend/.venv/bin/python datasets/sales_orders_v1/runner/test_offline.py --pg-bin /path/to/postgresql/bin
make dataset-review
```

Chưa có automatic grading, writable workspace, full legacy content migration, các
transaction mutation guards Phase3 hoặc bước triển khai phase tiếp theo.
