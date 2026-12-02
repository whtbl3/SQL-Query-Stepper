# Spec 067: System Interview (thiết kế hệ thống dữ liệu, theo công cụ và pattern)
Trạng thái: Bản nháp · Yêu cầu: chủ dự án, trao đổi ngày 2026-12-02 · Tác giả: chủ dự án + trợ lý

<!-- Chỉ ghi CÁI GÌ và VÌ SAO. Phạm vi nội dung (công cụ, pattern, roadmap) nằm ở scope.md. -->

## Vấn đề
Phỏng vấn Data Engineer luôn có câu hỏi thiết kế kiểu "pipeline đang bị X, bạn xử lý thế
nào?". Câu hỏi trải rộng qua công cụ (dbt, Airflow, Spark, Kafka, Flink, Iceberg,
Snowflake...), pattern (idempotency, late data, CDC...), modeling (3NF → star → Data Vault →
OBT/OLAP), streaming và batch, rồi governance. Các trang hiện có hoặc liệt kê công cụ mà
không có bài luyện (roadmap.sh), hoặc mỗi mảng chỉ dạy một công cụ qua project (DE Zoomcamp),
hoặc chỉ làm system design cho backend (HelloInterview). Chưa trang nào có tình huống luyện
theo từng công cụ kèm giải thích cho từng đáp án sai, và chưa có bằng tiếng Việt.
Bộ Data Engineer cũ (spec 066) chất lượng kém: chỉ là một danh sách phẳng theo cấp độ, không
có roadmap, không giải thích từng đáp án và không có câu hỏi đào sâu.

## Kết quả mong muốn
Một khu **System Interview** mới, **thay hẳn** bộ 066. Mỗi công cụ và mỗi nhóm pattern có
một roadmap. Mỗi node gồm một bài đọc ngắn và 3–5 câu hỏi tình huống, và câu trả lời nào
cũng dạy cách suy nghĩ. Không có bài viết code: mọi câu đều chấm bằng lựa chọn, thứ tự,
vị trí hoặc con số.

## Người dùng và tình huống sử dụng
- Một bạn Junior mở roadmap tổng, làm bài kiểm tra đầu vào 10 câu, rồi được gợi ý nên bắt
  đầu từ node nào.
- Một bạn Middle chọn roadmap dbt, học hết phần Intermediate và xem thanh tiến độ của từng node.
- Một bạn Senior chọn lộ trình "Phỏng vấn trong 2 tuần", mỗi ngày làm một case mock có
  giới hạn thời gian.
- Ai trả lời sai cũng đọc được: vì sao lựa chọn của mình không ổn ở đây, khi nào nó mới đúng,
  và người phỏng vấn sẽ hỏi tiếp câu gì.

## Điều hướng (chốt 2026-12-03)
Thanh bên trái có một nhóm **System Design** riêng, nằm dưới nhóm Practice:
- Roadmap
- Patterns ▸ (mở ra 9 nhóm pattern)
- Công cụ ▸ (dbt, Airflow, Spark, Kafka, Flink, CDC, Iceberg/Delta, Snowflake/BigQuery,
  Data Quality, Governance)
- Case tổng hợp
- Mock interview

Đường dẫn: `#/system/<roadmap|pattern|tool|cases|mock>[/<id>]`. Mục có con thì bấm mũi tên để
mở hoặc thu lại, và nhớ trạng thái lần trước. Trên điện thoại, nhóm này thành một hàng tab.
Một tình huống dùng chung giữa Patterns và Công cụ qua tag, không nhân bản nội dung. Khung
điều hướng và các trang tạm "Sắp ra mắt" đã chạy từ 2026-12-03.

## Tiêu chuẩn nội dung (chốt 2026-12-03, sau nhận xét của chủ dự án)
Đây là bộ câu hỏi cho ứng viên, không phải khóa học. Phần có giá trị nhất là câu hỏi, tình
huống thực tế, câu hỏi đào sâu và tiêu chí chấm. Bài đọc chỉ vài gạch đầu dòng.

- **Junior:** nhận diện vấn đề và giải pháp.
- **Middle:** triển khai giải pháp và xử lý tình huống lỗi.
- **Senior:** thiết kế dưới ràng buộc, phân tích trade-off, bảo vệ quyết định. Câu Senior là
  **case thiết kế**:
  - một bảng yêu cầu (khối lượng, delivery semantics, dữ liệu trễ, SLA...);
  - 3–8 quyết định, mỗi quyết định chấm theo một tiêu chí rubric;
  - tổng 100 điểm, đạt từ 80 điểm trở lên;
  - rubric ẩn cho tới khi nộp.

**Cấu trúc:**
- Mỗi nhóm pattern có các nhóm nhỏ (ví dụ Idempotency gồm Ghi đè, Cập nhật, Dựa vào database,
  Dữ liệu bất biến).
- Mỗi pattern có trang riêng: `#/system/pattern/<nhóm>/<pattern>`. Trang gồm phần tóm tắt ngắn
  và câu hỏi chia theo Junior, Middle, Senior.
- Trang nhóm có thêm "câu hỏi tổng hợp", dành cho câu và case kết hợp nhiều pattern.

**Độ chính xác kỹ thuật phải nêu đúng điều kiện:**
- Idempotent là xét với cùng đầu vào logic và cùng phạm vi.
- MERGE không tự động idempotent: còn phụ thuộc biểu thức cập nhật, khóa duy nhất trong nguồn
  và thứ tự sự kiện.
- Nguyên tử (atomic) không có nghĩa là idempotent.
- Cách ghi phụ thuộc table format: Iceberg/Delta khác Parquet/Hive.

## Tiêu chí nghiệm thu
- [ ] Khi mở khu này, roadmap tổng hiện các mảng (Nền tảng, Modeling, Ingestion,
  Processing, Orchestration, Batch, Streaming, Lakehouse, Quality & Observability,
  Governance & Security, Serving, Platform & Cost, Case tổng hợp), mỗi mảng có % hoàn thành.
- [ ] Roadmap của từng công cụ hoặc nhóm pattern: các node chia theo Basic / Intermediate /
  Advanced, có mũi tên chỉ điều kiện tiên quyết, có dấu 🔥 cho chủ đề hay bị hỏi, và có
  trạng thái (chưa học / đang học / đã nắm khi đúng từ 80% trở lên). Không khóa node nào.
- [ ] Mở một node sẽ thấy bài đọc ngắn (khoảng 5 phút) và các câu hỏi của node. Các tag liên
  kết hai chiều tới node công cụ, pattern và khái niệm liên quan.
- [ ] Các dạng câu hỏi:
  - **Chọn 1 đáp án.**
  - **Chọn nhiều đáp án:** chấm điểm từng phần.
  - **Sắp xếp thứ tự:** đánh dấu cặp bước bắt buộc đúng thứ tự, cặp còn lại được đổi chỗ.
  - **Nối cặp.**
  - **Phân loại:** kéo từng mục vào nhóm.
  - **Điền vào sơ đồ:** kéo thành phần vào ô trống.
  - **Tìm lỗi trên sơ đồ:** bấm vào thành phần gây lỗi.
  - **Case rẽ nhánh:** mỗi lựa chọn có hệ quả rồi dẫn sang câu tiếp.
  - **Ước lượng:** nhập số, chấp nhận trong khoảng sai số.
- [ ] Câu nào cũng bắt buộc có:
  - đáp án;
  - vì sao đúng;
  - vì sao **từng** đáp án sai thì sai;
  - trade-off;
  - tag;
  - cấp độ (Junior/Middle/Senior);
  - kỹ năng được đo;
  - thời gian gợi ý.

  Câu nào phù hợp thì thêm: khi nào đáp án thay đổi; câu hỏi đào sâu của người phỏng vấn (có
  thể dẫn sang câu kế tiếp); câu trả lời mẫu dạng nói khoảng 30 giây; lỗi thường gặp. Script
  kiểm tra làm build thất bại nếu câu nào thiếu trường bắt buộc.
- [ ] Chấm điểm trên server: trình duyệt không bao giờ nhận được đáp án trước khi nộp bài.
- [ ] Các lộ trình theo mục tiêu (Junior DE, Analytics Engineer, Streaming, Platform/Senior,
  Phỏng vấn trong 2 tuần) chỉ lọc và sắp xếp lại các node có sẵn, không nhân bản nội dung.
- [ ] Chế độ Luyện tập: hiện giải thích ngay sau mỗi câu. Chế độ Mock: có giới hạn thời
  gian, chỉ chấm ở cuối, điểm chia theo kỹ năng (chẩn đoán, độ tin cậy, chi phí, trade-off,
  governance).
- [ ] Bộ 066 bị gỡ hẳn (trang `#/practice/data-engineer`, 65 câu hỏi, 35 bài streaming, API
  và file chấm), thay bằng link tới khu mới. Ngày gỡ trùng ngày ra mắt phase 1.
- [ ] **Nội dung viết bằng tiếng Việt trước.** Bản tiếng Anh bổ sung sau, khi tiếng Việt đã
  ổn định. Trong lúc chưa có bản tiếng Anh, giao diện tiếng Anh hiện bản tiếng Việt kèm nhãn
  "Vietnamese only".

## Các phase
1. Khung roadmap, trang node và cấu trúc câu trả lời đầy đủ. Gỡ 066. Nhóm pattern
   Idempotency và Error Management, sau đó là roadmap dbt, Airflow và Spark.
2. Kafka, Flink và streaming, CDC, Lakehouse (Iceberg/Delta), Warehouse, Modeling 3NF → OLAP.
3. Quality & Observability, Governance & Security, Data Contracts, FinOps, CI/CD.
4. Các dạng câu hỏi mới: phân loại, điền sơ đồ, tìm lỗi trên sơ đồ, ước lượng. Thêm case rẽ
   nhánh và chế độ Mock.
5. Lộ trình theo mục tiêu, bài kiểm tra đầu vào, biểu đồ kỹ năng, bản tiếng Anh. Để sau nữa:
   bảng tương đương giữa các cloud và mảng ML/AI data.

## Ngoài phạm vi
- Viết code hoặc trả lời tự do.
- AI đóng vai người phỏng vấn, hoặc chấm câu trả lời tự do.
- Chép câu hỏi hay nội dung từ sách hoặc trang khác. Tên chủ đề và tên pattern là ý tưởng
  chung; mọi tình huống viết bằng lời của Chalkline, với tên và dữ liệu riêng.

## Quyết định thay đổi
- Bỏ spec 066 (Data Engineer track): gỡ nội dung và code, không chuyển câu cũ sang. Tiến độ
  và XP người học đã nhận được giữ nguyên trong lịch sử, chỉ không còn bài để làm lại.
- Quy tắc song ngữ của spec 060 (luôn có đủ vi và en) được nới cho khu này: tiếng Việt trước.
- Bài đọc của node vẫn không có phần hỏi đáp. Trắc nghiệm và nối cặp chỉ nằm trong quiz.

## Câu hỏi mở
1. 35 bài streaming viết code của 066 cũng gỡ luôn? **Đề xuất:** gỡ, vì khu mới không có bài
   viết code.
2. Có ghi tên sách nguồn trên giao diện không? **Đề xuất:** không. Spec được ghi; giao diện
   chỉ gọi là "pattern".
3. Miễn phí hay premium? **Đề xuất:** miễn phí, giống mọi thứ từ 2026-11-28.
4. Đường dẫn: dùng lại `#/practice/data-engineer` hay đặt mới (`#/system-interview`)?
   **Đề xuất:** đặt mới, đường cũ tự chuyển hướng sang.
