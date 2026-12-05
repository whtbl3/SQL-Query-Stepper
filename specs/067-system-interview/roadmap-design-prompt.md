Bạn thiết kế **trang Roadmap** cho khu System Design của Chalkline, một trang học SQL và data
engineering để luyện phỏng vấn Data Engineer. Hãy đưa ra **4 hướng thiết kế khác hẳn nhau**,
mỗi hướng là một mockup tĩnh của cả trang ở màn hình desktop 1440px. Mình xem rồi chọn một
hướng, hoặc ghép các hướng lại.

## Trang này để làm gì

Roadmap là bản đồ lộ trình của cả khu System Design. Người học mở trang này để trả lời ba câu:

1. **Cần học những gì?** Trang có 13 mảng kiến thức.
2. **Học theo thứ tự nào?** Mảng trước là nền cho mảng sau, nhưng không khóa mảng nào.
3. **Mình đang ở đâu?** Mỗi mảng có % câu đã làm đúng.

Trang **Patterns** là kho bài, còn Roadmap là mục lục có thứ tự và tiến độ. Bấm vào một mảng là
đi tới nội dung của mảng đó. Đừng chép lại nội dung bài đọc vào trang này.

## Dữ liệu thật để đưa vào mockup

Lộ trình (thứ tự gợi ý; Batch, Streaming và Lakehouse là ba nhánh song song):

```
Nền tảng → Modeling → Ingestion → Processing → Orchestration
        → { Batch, Streaming, Lakehouse } → Quality & Observability
        → Governance & Security → Serving → Platform & Cost → Case tổng hợp
```

Các mảng đã có nội dung, gồm nhóm pattern, số pattern và số câu hỏi:

| Mảng | Nhóm pattern | Pattern | Câu hỏi |
|---|---|---|---|
| Ingestion | Ingestion | 8 | 26 |
| Processing | Idempotency; Data Value | 7; 10 | 21; 32 |
| Orchestration | Data Flow | 8 | 26 |
| Streaming | Error Management | 7 | 23 |
| Lakehouse | Storage | 9 | 29 |
| Quality & Observability | Data Quality; Observability | 6; 6 | 20; 20 |
| Governance & Security | Security | 8 | 26 |

Sáu mảng còn lại chưa có nội dung và hiện "Sắp ra mắt": Nền tảng, Modeling, Batch, Serving,
Platform & Cost, Case tổng hợp.

Tiến độ mẫu cho mockup: Ingestion 62%, Processing 18%, Streaming 100%, các mảng khác 0%. Một
mảng có ba trạng thái: chưa học (0%), đang học, đã nắm (đúng từ 80% trở lên).

Sau này mỗi công cụ (dbt, Airflow, Spark, Kafka...) sẽ gắn vào mảng của nó. Thiết kế phải
còn chỗ cho việc đó, nhưng mockup chưa cần vẽ công cụ.

## Khung trang hiện có (giữ nguyên)

- **Sidebar bên trái** rộng khoảng 240px. Nhóm "SYSTEM DESIGN" có Roadmap (đang chọn),
  Patterns ▸, Tools ▸, Cases, Mock interview. Chỉ vẽ phần nội dung bên phải và một mép
  sidebar để thấy bối cảnh.
- **Giao diện tối:**
  - Nền xanh navy rất đậm (`#070d19`); thẻ và bảng có nền nhạt hơn một chút, viền mảnh
    `oklch(38% 0.04 258)`.
  - Màu nhấn xanh da trời (`#3bc8ff`).
  - Xanh lá cho trạng thái tốt, đỏ hồng nhạt cho trạng thái cảnh báo.
  - Chữ chính trắng ngà, chữ phụ xám xanh.
- **Font:**
  - Font sans cho nội dung.
  - Font monospace cho nhãn nhỏ, viết hoa, giãn chữ (kiểu "SYSTEM DESIGN").
  - Font monospace cho số liệu.
- **Phong cách:** gọn, nhiều khoảng thở, giống công cụ kỹ thuật hơn là trang marketing.
  Không gradient sặc sỡ, không hình minh họa 3D, không emoji trang trí. Riêng 🔥 được dùng
  để đánh dấu chủ đề hay bị hỏi.

## Ràng buộc bắt buộc

- **Chỉ desktop.** Không cần bản mobile.
- **Không dùng nút có viền** (bordered button). Link là chữ kèm mũi tên (→, ›, ↗) và đổi màu
  khi rê chuột. Thẻ hoặc hàng bấm được thì cả khối là một vùng bấm.
- **Mỗi mục chỉ có một vùng bấm.** Không tách chữ và mũi tên thành hai nút riêng.
- **Chữ giao diện có hai bản, tiếng Việt và tiếng Anh.** Mockup dùng tiếng Việt. Tên mảng và
  tên pattern giữ tiếng Anh (Ingestion, Data Quality...).
- **Không khóa mảng nào.** Thứ tự chỉ là gợi ý; mũi tên tiên quyết chỉ để định hướng.
- **Mảng "Sắp ra mắt" vẫn hiện trên lộ trình,** nhưng nhìn lùi rõ ràng và không giả vờ bấm được.
- **Trang có một dòng tóm tắt tổng:** ví dụ "Đã làm đúng 41/223 câu · 1/13 mảng đã nắm" và
  một gợi ý "Học tiếp: Processing →".

## Bốn hướng cần khám phá (mỗi hướng một ý tưởng bố cục chính)

1. **Tuyến metro.** Lộ trình là một đường ray ngang hoặc dọc, mỗi mảng là một ga. Ba nhánh
   Batch, Streaming và Lakehouse tách ra rồi nhập lại. Tiến độ là vòng tròn quanh ga.
2. **Lưới thẻ theo tầng.** Các tầng xếp từ trên xuống: Nền tảng, Thu nạp & xử lý, Lưu trữ,
   Chất lượng & quản trị, Phục vụ & vận hành. Mỗi mảng là một thẻ có thanh tiến độ và danh
   sách nhóm pattern bên trong.
3. **Bảng kiểu checklist.** Mỗi mảng là một hàng, các cột là: thứ tự, tên mảng, nhóm pattern,
   số câu, thanh tiến độ, trạng thái. Hàng mở ra được để xem các nhóm pattern. Hướng này dày
   thông tin nhất.
4. **Sơ đồ phụ thuộc.** Đây là đồ thị node có mũi tên tiên quyết. Node lớn nhỏ theo số câu
   hỏi, màu theo trạng thái. Bên cạnh có một panel chi tiết của mảng đang chọn.

## Mỗi hướng trả về

- Mockup cả trang ở 1440px với dữ liệu thật như trên.
- Một ảnh phóng to trạng thái rê chuột vào một mảng và một mảng "Sắp ra mắt".
- Ba đến năm dòng nói hướng này mạnh ở đâu, yếu ở đâu: dễ quét, dễ biết học gì tiếp, chỗ
  để thêm công cụ sau này, và rủi ro khi có 13 mảng cộng nhiều công cụ.

Đừng viết code. Chỉ cần mockup và nhận xét để chọn hướng.
