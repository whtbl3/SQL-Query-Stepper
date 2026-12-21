# Spec 068: Tạo đề SQL phỏng vấn

Status: Approved · Chọn trong hội thoại, 2026-12-05: (1) đề lưu trong file JSON trong git;
(2) tác giả là tài khoản admin và hai email owner; (3) làm SQL trước.

## Vấn đề

Thêm một đề SQL hiện nay phải tự viết hai mục trong `datasets/interview_cases/` (`catalog.json`
và `briefs.json`), rồi chạy `interviews-init` và kiểm tra bằng `check_interview_briefs.py`.
Không có chỗ nào trong ứng dụng để làm việc này.

## Mục tiêu

Tác giả soạn đề trên trang `#/author/sql`, bấm **Kiểm tra** để chạy lời giải mẫu và xem
kết quả, rồi bấm **Lưu** để ghi vào hai file JSON trên máy local. Việc commit do tác giả làm.

## Quyết định

- **Đề viết bằng file YAML, một file cho mỗi đề** (2026-12-05, sau khi form nhập tay bị đánh
  giá là khó dùng): `datasets/interview_cases/authoring/sql/<id>.yaml`, mẫu là `TEMPLATE.yaml`.
  File YAML là nguồn; `scripts/author_sql.py check <file>` kiểm tra đúng như trang tác giả, và
  `save` (chỉ local, tên file phải là `<id>.yaml`) thêm vào `catalog.json` và `briefs.json`.
  Khóa lạ bị báo lỗi thay vì bỏ qua. `returns` là danh sách `{column, description}`.
- **Trang gồm hai phần** (2026-12-06, bạn yêu cầu): bên trái là nội dung file YAML (mở file hoặc
  dán, sửa trực tiếp); bên phải là đề như học viên thấy, có ô SQL và nút Chạy thử (`POST
  /api/authoring/sql/run`) chạy câu SQL trên dữ liệu mẫu. Không còn form. Kiểm tra lời giải và
  Lưu đều nhận YAML thô; lưu ghi đúng văn bản tác giả viết.
- **Không dùng terminal** (2026-12-06, bạn duyệt): kéo file YAML vào trang tác giả, trang điền
  form qua `POST /api/authoring/sql/parse`, bấm Kiểm tra rồi Lưu. Lưu trên máy local ghi file
  YAML (từ nháp, không từ bản gốc), ghi hai file JSON, rồi chạy `interviews-init`.

- **YAML thiết kế lại** (2026-12-05): `TEMPLATE.yaml` chia 5 nhóm có comment (thông tin chung,
  đề bài, dữ liệu, chấm điểm, trợ giúp) và tự nó là một đề chạy được. `hints` và `explanation`
  (danh sách câu, vi+en) thành bắt buộc vì trang Interviews đọc `hints[lang]` và API lời giải đọc
  `explanation`. Thêm khóa không bắt buộc: `reference` (mặc định Chalkline), `tests` (test ẩn
  `{name, data}`, data đủ mọi bảng, cho phép `rows: []`; Kiểm tra chạy lời giải trên từng test,
  Lưu ghi `hidden_tests` kèm kết quả DuckDB, interviews-init tính lại trên PostgreSQL), `forbid`
  (regex câu SQL không được chứa).
- **Lời giải theo engine** (2026-12-07): một đề giữ `solution` làm lời giải SQL chuẩn để
  sinh kết quả trên DuckDB. Khóa tùy chọn `solutions` chứa mã cho `postgres`, `sqlite`,
  `pandas` hoặc `pyspark`. Khi kiểm tra và xuất bản, mỗi bản đã khai báo phải trả kết quả
  đúng trên cùng dữ liệu mẫu và test ẩn bằng engine tương ứng. pandas và PySpark dùng tên
  hàm hiển thị trong Studio. SQL Practice hiện **Show answer** theo engine học viên chọn.
  Danh mục công khai chỉ trả danh sách engine có lời giải. Quyền mở đáp án áp dụng cho cả đề.
- **Tác giả** là tài khoản dùng chung (đăng nhập `admin`) hoặc tài khoản Google có email trong
  `CHALKLINE_OWNER_EMAILS`. Cùng quy tắc với `premium.always()`. Mọi API ghi kiểm tra quyền ở
  server; giao diện chỉ ẩn trang.
- **Kiểm tra** (`POST /api/authoring/sql/check`) không ghi gì. Nó:
  - kiểm tra đủ trường, id chưa dùng, mỗi bảng được chọn có trong bộ dữ liệu, tiêu đề, đề bài,
    brief và gợi ý có cả tiếng Việt lẫn tiếng Anh;
  - chạy lời giải mẫu trên dữ liệu mẫu của các bảng đã chọn (DuckDB, cùng bộ chạy với trang
    luyện tập), bắt lỗi cú pháp và lỗi tham chiếu bảng ngoài danh sách;
  - so tên cột kết quả với danh sách `returns` của brief, đúng thứ tự.
- **Lưu** (`POST /api/authoring/sql/save`) chỉ hoạt động khi `CHALKLINE_AUTHORING_WRITE=1`, tức
  trên máy local có git. Trên server, endpoint này trả 403. Lưu chạy lại toàn bộ kiểm tra rồi
  thêm một mục vào `catalog.json` và một mục vào `briefs.json`. Mục `expected` không ghi tay:
  tác giả chạy `datasets/sales_orders_v1/manage.sh interviews-init` để tính lại.
- **Đề chưa lưu** không được giữ trên server. Bản nháp của form nằm trong trình duyệt.

## Ngoài phạm vi (đợt này)

- Đề Python và modeling (làm sau, theo cùng khuôn).
- Sửa hoặc xóa đề đã có.
- Xuất bản tự động lên server: việc đẩy code vẫn qua `deploy/push.sh`.

## Acceptance criteria

- [ ] Tài khoản không phải tác giả nhận 403 trên mọi endpoint `/api/authoring/*`.
- [ ] Đề thiếu trường, trùng id, hoặc chọn bảng ngoài bộ dữ liệu bị từ chối với lý do cụ thể.
- [ ] Lời giải lỗi cú pháp hoặc tham chiếu bảng ngoài danh sách báo đúng dòng.
- [ ] Cột kết quả sai thứ tự so với brief bị báo, không lưu được.
- [ ] Lưu trên server (không bật cờ) trả 403 và không ghi file.
- [ ] Lưu trên local ghi đúng hai file, JSON hợp lệ, và `check_interview_briefs.py` không báo lỗi
      cho đề mới sau khi `interviews-init` chạy.
