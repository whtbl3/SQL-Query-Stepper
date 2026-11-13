# Chalkline — Pilot Migration Plan v1

> **Phase 3 implementation:** schema.sql/seed.sql đã được thêm. Trạng thái thực thi và
> giới hạn kiểm thử hiện tại ở [ENFORCEMENT.md](ENFORCEMENT.md) và
> [TEST_RESULTS.md](TEST_RESULTS.md). Phần thiết kế/kiểm kê bên dưới ghi lại quyết định
> và snapshot Phase 2; các câu “chưa triển khai” trong snapshot không thay thế báo cáo
> Phase 3. Các transaction guards phức tạp vẫn chưa triển khai.

Chỉ kiểm kê và thiết kế migration. **Không viết lại, đổi status, đổi manifest, sửa SQL,
đổi registry hoặc đưa pilot thành nội dung chính thức trong phase này.** Chưa có database
hoặc seed thật để thực thi/chấm các bài sau.

## 1. Snapshot đã đọc tại Database Design v1 (Phase 2)

Chapter `sql-select-where-pilot`, đường dẫn `content/sql/basic/02-select-where/`;
manifest references `01-select`, `02-where`, order 2. Curriculum course_id sql / Basic.
Cả hai lesson hiện có `schema_version: 1`, `dataset_id: sales_orders_v1`, status published
để chứng minh Content System hoạt động. **Published về kỹ thuật không có nghĩa được
phê duyệt như nội dung khóa học chính thức.** Giữ nguyên trạng thái trong phase này.

| Stable ID | File / tham chiếu đang dùng | Nhận xét |
| --- | --- | --- |
| sql-pilot-select | 01-select/lesson.md; order1, 5 phút; tables_used customers,orders; prerequisites [] | SELECT customer_id,name FROM customers; schema marker customers,orders; mô tả rõ pilot |
| sql-ex-select | 01-select/exercises.json; sql_read_only, easy, result; allowed_tables customers | Yêu cầu customer_id,name; starter cố ý chưa hoàn chỉnh, không phải SQL example runnable |
| sql-quiz-select | 01-select/quizzes.json; multiple_choice | Prompt SELECT dùng để làm gì; options columns/delete; feedback server/pending, không đáp án public |
| sql-pilot-where | 02-where/lesson.md; order2, 6 phút; tables_used orders; prerequisite sql-pilot-select | SELECT order_id,total FROM orders WHERE total > 100; schema marker orders |
| sql-ex-where | 02-where/exercises.json; sql_read_only, easy, result; allowed_tables orders | Yêu cầu order_id,total với >100; starter WHERE trống cố ý để người học hoàn thiện |
| sql-quiz-where | 02-where/quizzes.json; true_false | Prompt về total=100 trong điều kiện >100; option IDs true/false; không đáp án public |

Inline exercise/quiz IDs hiện khớp file JSON cùng lesson. Dataset ID trong cả lesson
và exercise là sales_orders_v1; quiz không có dataset_id riêng theo contract hiện tại.
`content/datasets.json` chỉ có customers(customer_id integer,name text,city text) và
orders(order_id integer,customer_id integer,total numeric), một relation customer–order.
Đây là registry schema công khai để hiển thị/validate tên bảng, **không phải database**.
Adapter hiện trả fixture mock, chưa thực thi SQL hoặc grading bằng PostgreSQL.

Private grading pilot hiện được giữ ở thư mục server-only đã quy định bởi Content
System. Giai đoạn này không đọc/sao chép đáp án đó vào tài liệu hay ZIP; chỉ ghi nhận
rằng sau này maintainer phải rà và cập nhật oracle private theo seed thật.

## 2. So với schema đích đề xuất

| Tham chiếu hiện tại | Schema đích | Việc cần làm sau schema/seed |
| --- | --- | --- |
| customers.customer_id | integer identity PK >0 | Giữ tên/type; seed ID cố định, không giả liên tục |
| customers.name | text NN nonblank, tên không unique | Giữ tên; output có thể trùng tên nhưng customer_id khác |
| customers.city | text nullable | Giữ tên; NULL thật dùng cho các bài sau |
| orders.order_id | integer identity PK >0 | Giữ tên; không giả thứ tự row theo PK nếu không ORDER BY |
| orders.customer_id | integer FK nullable | Registry tương lai cần mô tả guest order/optional relation nếu UI cần; không đổi contract bây giờ |
| orders.total | numeric(18,2) NN, cached SUM(line_total) | Giữ tên; giải thích order value, không gọi mặc định là revenue hoặc cash |
| sales_orders_v1 | ID logic giữ nguyên, schema đích 10 bảng | Chỉ thay registry khi schema/seed đã được kiểm chứng; theo dõi seed revision riêng tooling |

Mở rộng registry **không** làm lesson tự dùng đủ 10 bảng. Contextual SchemaViewer phải
tiếp tục chỉ hiện tables_used + marker. SELECT pilot có thể thu hẹp còn customers nếu
không dạy relation; đó là quyết định biên tập sau này, không làm ở phase này.

## 3. Những thay đổi cần làm sau khi schema và seed hoàn chỉnh

1. Khóa schema/seed revision và PostgreSQL test environment; chạy smoke query kiểm tra
   bảng/cột/type thật. Fixture bắt buộc có order total99.99/100/100.01 để kiểm tra biên,
   zero-total và nhiều dòng; không viết expected rows trước khi seed tồn tại.
2. Quyết định hai bài tiếp tục là architecture fixtures hay trở thành bản cập nhật
   chính thức của cùng bài. Nếu cùng bài, giữ đủ **6 stable IDs** trong bảng kiểm kê,
   chapter ID, prerequisite và link/progress. Đổi title/text/order không tạo ID mới.
   Không nhân bản bài với ID khác để cùng xuất hiện trong Learning. Nếu chuyển chỗ
   folder, cập nhật manifest và loại reference cũ trong cùng migration.
3. SELECT: ví dụ phải chỉ dùng customer_id/name có thật. Nếu cần output ổn định, thêm
   ORDER BY customer_id. SELECT chọn biểu thức chứ không chỉ cột: quiz hiện tại đúng
   ở mức nhập môn, nhưng lời giải chính thức nên nêu nuance đó, không tuyên bố SELECT
   luôn trả tất cả rows hoặc không dùng được với biểu thức.
4. WHERE: total là giá trị đơn mọi trạng thái, không phải doanh thu. Chọn đề rõ “mọi
   trạng thái” hoặc thêm status filter minh bạch và đồng bộ example/exercise/oracle.
   Điều kiện >100 loại total=100.00; total NN nên không tạo quiz NULL giả trên cột này.
   SQL ví dụ có thể thêm ORDER BY order_id để output xác định; nếu chưa dạy ORDER BY,
   chấm multiset và không hứa row order trong bảng minh họa.
5. Starter SQL là bài điền còn thiếu, có thể cố ý không parse được trước khi hoàn thiện;
   runnable examples và private reference SQL bắt buộc parse/thực thi được trên
   PostgreSQL. Không chạy starter thiếu SELECT-list/WHERE như một ví dụ hoàn chỉnh.
6. Exercises: giữ allowed_tables tối thiểu customers/orders và dataset_id thống nhất;
   private reference SQL/expected output/types/column names/nullability căn theo seed.
   Chấm exact numeric và duplicate-preserving multiset, hoặc explicit ordered output.
   Không bổ sung reference_sql, correct flags hay expected rows vào public JSON.
7. Quizzes: kiểm chứng prompt/options với PostgreSQL và ngữ nghĩa đề. Giữ option IDs
   nếu ý nghĩa lựa chọn không đổi; nếu sửa nghĩa phải cập nhật oracle private tương ứng.
   Không đưa giải thích tiết lộ đáp án vào pending feedback trước chấm server.
8. Khi có runner/grader thật và được phê duyệt ở task riêng: nối adapters, hiện kết quả
   thực; chỉ bỏ thông báo mock khi request thực sự đi PostgreSQL. Không tuyên bố đánh
   giá hiện tại đã đúng/sai. Không thay Content Contract v1 để giải quyết việc này.
9. Chỉ sau đó review trạng thái xuất bản/nội dung chính thức. Không tự đổi branding,
   navigation Learning/Practice/Sandbox hoặc bố cục Hybrid V8.

## 4. Acceptance checklist cho migration tương lai

- Existing Content Contract validators qua, không sửa schema_version/contract để nhận
  các trường ngoài hợp đồng. Lesson prerequisites, activity markers, dataset/table
  references hợp lệ; publication policy giữ nguyên.
- Mỗi stable lesson ID xuất hiện đúng một lần trong Learning; không còn manifest cũ
  nếu di chuyển; progress key sql-pilot-select/learn và sql-pilot-where/learn được giữ.
- Examples/reference SQL thực thi thật trên PostgreSQL, kết quả lặp lại với cùng seed;
  test biên total=100.00 và duplicate tên/row ordering đúng thiết kế bài.
- Hai exercise và hai quiz được test bằng private oracle server-side; đáp án không
  vào frontend bundle/public assets. Build leakage guards vẫn qua.
- SchemaViewer chỉ hiện context của bài, không tự mở toàn bộ 10 bảng.
- Regression Content System và Learning, Practice Data Modeling/Interviews, Sandbox
  trên trình duyệt thật qua; UI Hybrid V8 giữ nguyên.

Checklist này là kế hoạch sau này. Không có mục nào được tuyên bố đã thực thi trên
PostgreSQL ở Database Design v1; Content System đang qua test không chứng minh data
schema hoặc quiz SQL đã chạy trên backend thật.

## 5. Cập nhật Phase 3

Chỉ content/datasets.json được mở rộng thành 10 bảng/78 cột/13 relations. Hai lesson,
exercise/quiz files, chapter/curriculum manifests và stable IDs giữ nguyên. PostgreSQL
schema/seed đã được test độc lập, nhưng adapter vẫn mock và pilot chưa thành nội dung
chính thức. Checklist viết lại bài ở trên vẫn để phase được yêu cầu riêng sau này.

## 6. Tích hợp runtime Phase 4

LessonRenderer mặc định dùng PostgreSQL adapter; stable lesson/exercise/quiz IDs,
SQL ví dụ, frontmatter và curriculum references giữ nguyên. Chỉ notice runtime ở
SELECT pilot bỏ khẳng định mock khi backend thật đã được cấu hình. Chưa biên tập lại
lesson như nội dung khóa chính thức, chưa thêm grading và không tạo bài trùng.
