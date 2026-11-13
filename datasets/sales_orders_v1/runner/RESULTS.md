# Chalkline — Phase 4 verification / 2026-11-10

## Host được người dùng xác nhận

PostgreSQL16 native; make dataset-init và make dataset-test thành công với 68 SQL
assertions. Đây là attestation từ người dùng trong phiên làm việc. Chưa nhận raw
multi-user report từ host nên không tự khẳng định patch version, timing hoặc chi tiết
F20 của lần chạy host. TEST_RESULTS.json ở thư mục cha vẫn là bằng chứng single-user
Phase3 lịch sử, không bị thay bằng dữ liệu giả.

## Đã chạy trong agent

| Kiểm tra | Kết quả thực tế |
| --- | --- |
| Backend mới + Content System + DuckDB engine regression | 125 passed, 33 skipped; tests/test_pg_*.py, test_content_system.py, test_engine.py |
| SQL AST policy | SELECT/JOIN/nonrecursive CTE/aggregate/window hợp lệ; DDL/DML, writable CTE, catalog, unsafe function, type/statement/context escapes bị từ chối |
| API wiring | In-process FastAPI/ASGI, resolve IDs/context/auth, body limits, errors; service stub là unit test, không gọi giả là query PostgreSQL thật |
| Driver lifecycle unit | Fake connection cho row/byte/column budget, precision, rollback/close, connection failure cleanup; không phải login proof |
| Existing Visualizer | Một API regression thật load Markdown vào DuckDB rồi /api/steps cho kết quả id2; engine tests cũng qua |
| PostgreSQL16.15 engine thật | Single-user cluster riêng; roles.sql chạy hai lần; SET SESSION AUTHORIZATION thành reader, không flags elevated |
| ACL thực tế | UPDATE/DELETE/TRUNCATE, CREATE dataset/public/temp, nextval, SET ROLE pg_read_server_files đều bị permission denied, kể cả READ WRITE transaction |
| Backend audit SQL | Chính SQL kiểm quyền trong verify_reader chạy trên engine thật và đạt trạng thái reader hạn chế |
| Truy vấn thật | 6 compiled SELECT/JOIN/CTE/window thực thi **dưới reader authorization** trong READ ONLY transaction; kết quả count đúng và baseline fingerprint giữ nguyên |
| Frontend | 237 tests / 38 files passed, gồm fetch adapter, error/abort/context và Learning regression |
| Build | TypeScript strict + Vite production build pass; warning chunk lớn còn như trước |
| Credentials/grading leakage | Production artifact audit pass; ZIP allowlist loại local config/passfile, private grading và dependency/build folders |

Báo cáo machine-readable: [OFFLINE_RESULTS.json](OFFLINE_RESULTS.json).
Có 18 notices PASS cho role/audit/compiled-query checks; không gọi single-user
SESSION AUTHORIZATION là real password login hoặc multi-user testing.
API contract tests dùng heartbeat timer để tránh event-loop thread wakeup bị sandbox
chặn; không thay service thật trong production hoặc bypass socket permissions.

## Chưa chạy được từ agent

- **33 live API/driver/login tests** được skip mặc định, không tính vào PASS.
- Provisioning/HBA/password login của make runner-init chưa được thực thi trên host
  từ agent; socket /var/run/postgresql cũng trả Operation not permitted.
- Timeout/cancel/resource/cursor behavior qua psycopg connection và multi-user role
  connection limits cần được xác minh bằng target host bên dưới. Single-user ACL test
  không chứng minh được các hành vi đó.
- Browser regression có fixture đã cập nhật, chưa chạy ở sandbox socket-restricted.

Không tuyên bố Phase4 đã end-to-end verified trên host hoặc mọi transaction guards
đã có. Source role/API/frontend đã tích hợp, host verification còn là bước bắt buộc.

## Lệnh tạo bằng chứng host mới nhất

```bash
make runner-init
make runner-test
make dataset-review
```

runner-test dùng login chalkline_reader thật, không owner hoặc SET ROLE; mọi connection
failure khi opt-in là FAIL, không skip. Nó chạy lại dataset tests bằng admin environment
chỉ cho test fixtures và API suite bằng reader; ghi HOST_DATASET_RESULTS.json cùng
HOST_RESULTS.json để reviewer phân biệt hai loại quyền và hai nhóm bằng chứng.
Không đưa credentials hoặc raw connection DSN vào report. Các gap F20 vẫn là thiếu
mutation guards có chủ ý, không liên quan quyền ghi của read-only runner.
