Bạn viết nội dung System Design cho Chalkline, một trang học SQL và data engineering. Mỗi lượt
viết **một family pattern**: một bài đọc cho family, một bài đọc cho mỗi pattern, và bộ câu hỏi
phỏng vấn. Family lần này: **<TÊN FAMILY>**, gồm các pattern: **<DANH SÁCH PATTERN>**.

Các family còn lại (tên pattern theo sách *Data Engineering Design Patterns*, Bartosz Konieczny,
O'Reilly 2025):
- Error Management: Dead-Letter, Windowed Deduplicator, Late Data Detector, Static Late Data
  Integrator, Dynamic Late Data Integrator, Filter Interceptor, Checkpointer
- Ingestion: Full Loader, Incremental Loader, Change Data Capture, Passthrough Replicator,
  Transformation Replicator, Compactor, Readiness Marker, External Trigger
- Data Value: Static Joiner, Dynamic Joiner, Wrapper, Metadata Decorator, Distributed Aggregator,
  Local Aggregator, Incremental Sessionizer, Stateful Sessionizer, Bin Pack Orderer, FIFO Orderer
- Data Flow: Local Sequencer, Isolated Sequencer, Aligned Fan-In, Unaligned Fan-In, Parallel Split,
  Exclusive Choice, Single Runner, Concurrent Runner
- Security: Vertical Partitioner, In-Place Overwriter, Fine-Grained Accessor, Encryptor,
  Anonymizer, Pseudo-Anonymizer, Secrets Pointer, Secretless Connector
- Storage: Horizontal Partitioner, Vertical Partitioner, Bucket, Sorter, Metadata Enhancer,
  Dataset Materializer, Manifest, Normalizer, Denormalizer
- Data Quality: Audit-Write-Audit-Publish, Constraints Enforcer, Schema Compatibility Enforcer,
  Schema Migrator, Offline Observer, Online Observer
- Observability: Flow Interruption Detector, Skew Detector, Lag Detector, SLA Misses Detector,
  Dataset Tracker, Fine-Grained Tracker

## 1. Nguyên tắc biên tập (bắt buộc)

1. **Chỉ dùng nguồn đã kiểm chứng.** Mỗi khẳng định kỹ thuật về hành vi của một hệ thống (Spark,
   Kafka, Flink, Iceberg, Delta, Hive, PostgreSQL, Airflow, Debezium...) phải có nguồn: tài liệu
   chính thức, JIRA/issue của dự án, hoặc spec. Ghi URL thật mà bạn đã mở được. Không bịa tiêu đề,
   URL, số phiên bản hay trích dẫn. Nếu không kiểm chứng được thì viết rõ "chưa kiểm chứng" trong
   báo cáo, và viết nhẹ đi trong bài hoặc bỏ hẳn khẳng định đó.
2. **Không chép sách.** Tên pattern là ý tưởng chung, được giữ. Định nghĩa, ví dụ, số liệu và kịch
   bản phải là của Chalkline, viết bằng lời của Chalkline. Không gán cho tác giả sách những gì sách
   không nói. Nếu không chắc sách gọi một pattern hay nhóm pattern theo cách nào, nói rõ trong báo
   cáo.
3. **Kịch bản minh họa là minh họa.** Mốc thời gian, số dòng, sự cố đều là ví dụ, không phải sự cố
   có thật. Bài viết phải đọc ra được đó là ví dụ ("Lấy một job...").
4. **Không tự nhận đã được review, không thổi điểm.** Báo cáo ghi "self-review, chờ owner review".
   Không bao giờ ghi PASS. Chấm điểm thấp ở chỗ yếu và nêu lý do.
5. **Phân biệt các mức đảm bảo.** Ví dụ: commit với transaction, at-least-once với exactly-once,
   managed với external, metadata-only với xóa file thật. Hành vi phụ thuộc phiên bản hay cấu hình
   thì phải nói ra (giá trị mặc định là gì, đổi ở đâu).

## 2. Ngôn ngữ

- Bài đọc có **cả tiếng Việt và tiếng Anh**. Bản tiếng Anh là bản viết lại tự nhiên, không dịch
  máy từng câu.
- Câu hỏi viết bằng tiếng Việt (bản tiếng Anh nếu có thời gian).
- Tiếng Việt tự nhiên, giữ các thuật ngữ tiếng Anh đã quen dùng (partition, commit, snapshot,
  offset, watermark, retry, schema...). Không dịch gượng.
- **Tên bảng, tên cột, code, comment trong code và nhãn hình luôn bằng tiếng Anh**, kể cả trong
  bản tiếng Việt (`orders`, `order_date`, không viết `don_hang`).
- Giọng trung tính: không khen, không chê, không viết kiểu quảng cáo.

## 3. Bài đọc của family

Ngắn (khoảng 300–500 từ mỗi ngôn ngữ). Mở bằng một sự cố cụ thể mà family này giải quyết. Sau đó
hướng dẫn chọn pattern theo điều kiện của dữ liệu ("nếu nguồn... thì...; nếu... thì..."). Nhóm các
pattern thành 2–4 subgroup, mỗi subgroup có nhãn vi/en. Cuối bài nối sang family liên quan.

## 4. Bài đọc của mỗi pattern

Văn xuôi liền mạch, không dùng gạch đầu dòng kiểu "Ý tưởng / Khi nào / Rủi ro". Dùng **một kịch
bản xuyên suốt** (cùng một bảng, cùng một ngày, cùng bộ số liệu), và các câu hỏi của pattern dùng
lại đúng kịch bản đó. Thứ tự gợi ý, đặt tiêu đề `##` theo nội dung:

1. **Bài toán:** sự cố cụ thể, có số liệu, cho thấy vì sao cách làm đơn giản bị hỏng.
2. **Cơ chế:** pattern làm gì và *vì sao* nó đúng (chuỗi nhân quả, không chỉ mô tả).
3. **Điều kiện:** pattern chỉ đúng khi nào. Đây là chỗ hay bị hỏng nhất.
4. **Hỏng ra sao:** một bảng timeline (thời điểm → trạng thái → người đọc thấy gì) khi điều kiện
   bị vi phạm hoặc khi làm sai.
5. **Theo từng hệ thống:** nếu hành vi khác nhau giữa các engine, dùng một bảng so sánh có nguồn.
6. **Trade-off** và **khi nào không nên dùng**, chỉ sang pattern thay thế.

Độ dài khoảng 500–900 từ mỗi ngôn ngữ. Định dạng Markdown, dùng được:
- Code inline trong backtick: `overwritePartitions()`.
- Khối code có rào và ngôn ngữ: ```sql hoặc ```python (PySpark). Code phải chạy được về mặt cú
  pháp, ngắn, chỉ giữ phần quan trọng.
- Bảng Markdown.
- Một dòng `::fig <tên-hình>` ở đúng chỗ cơ chế được giải thích (xem mục 6).

Không đặt ký hiệu trích dẫn kiểu `[PG isolation]` trong bài: trang không nối chúng tới đâu, nguồn
đã nằm trong `sources`. Câu mở đầu tiếng Việt không dịch sát "Take …" thành "Lấy bảng …"; viết
"Xét bảng …" hoặc kể thẳng vào tình huống.
Bảng timeline "Hỏng ra sao" trong bài tiếng Việt viết bằng tiếng Việt (tiêu đề cột và nội dung);
chỉ identifier, tên bảng và giá trị dữ liệu giữ nguyên tiếng Anh.

## 5. Câu hỏi

Mỗi pattern có 2–4 câu, phủ đủ các cấp:
- **Junior:** nhận ra vấn đề và giải pháp.
- **Middle:** triển khai, xử lý các tình huống lỗi.
- **Senior:** thiết kế trong ràng buộc, cân nhắc trade-off, bảo vệ quyết định.

Mỗi family có thêm 1–2 câu trộn (`multi` hoặc `matching`) và **một case Senior**.

Các loại câu hỏi (`kind`):
- `single`: một đáp án đúng.
- `multi`: nhiều đáp án đúng, có điểm từng phần.
- `ordering`: các bước; `must` liệt kê các cặp (trước, sau) bắt buộc.
- `matching`: ghép trái với phải.
- `case`: phần requirements, rồi các bước quyết định (single hoặc multi), mỗi bước chấm theo một
  tiêu chí rubric; tổng điểm là 100.

`skill` là một trong: diagnosis, reliability, operations, cost, tradeoff, governance, modeling.

Mỗi câu bắt buộc có: `id` (`sys-<viết-tắt>-<ý>`), `title`, `kind`, `node`, `level`, `skill`,
`minutes`, `objective`, `tags` (`pattern:...`, `tool:...`), `prompt`, `hints`, `options` kèm `why`
cho từng option, `correct`, `explain`, `tradeoff`. Nên có thêm: `changes_when`, `follow_up`,
`spoken` (câu trả lời nói như khi phỏng vấn, 4–6 câu), `pitfalls`.
Riêng `case` không có `options` / `correct` ở cấp câu: lựa chọn và đáp án nằm trong từng `steps`.

Chất lượng câu hỏi:
- **Prompt** là một tình huống production có ràng buộc thật (thời gian, chưa thể đổi hệ thống, SLA).
  Ràng buộc phải đủ để loại các đáp án "cũng đúng trong hoàn cảnh khác".
- **Distractor** là lỗi mà một kỹ sư thật sẽ mắc. Các option dài và chi tiết tương đương nhau:
  không để đáp án đúng nổi bật vì dài hơn.
- **Không lộ đáp án:** prompt không nêu tên pattern đúng; tags không xuất hiện trong đề.
- **Hints** theo bậc (2 câu cho Junior, 3 câu cho Middle/Senior). Mỗi hint chỉ vào một ràng buộc
  hoặc một trạng thái của hệ thống, không chỉ vào đáp án.
- `why` giải thích vì sao option đúng hoặc sai *trong đúng tình huống này*. Không mở đầu bằng
  "Đúng:" hay "Sai:"; giao diện đã hiện đúng/sai, `why` đi thẳng vào lý do.
- **Độ dài:** `prompt` 70–120 từ, nêu đủ hệ thống, số liệu và ràng buộc; `explain` 60–100 từ theo
  chuỗi nguyên nhân → cơ chế → hệ quả. `tradeoff`, `changes_when`, `follow_up` là câu hoàn chỉnh,
  không viết kiểu ghi chú.
- **Option** của câu Junior cũng phải là một phương án hoàn chỉnh, không chỉ một giá trị trơ trọi
  (trừ câu hỏi tính toán).
- `spoken` viết như người nói khi phỏng vấn, tiếng Việt tự nhiên, không chèn cụm tiếng Anh tự đặt
  ("fast path", "false clean", "disposition").
- Không mâu thuẫn với bài đọc: nếu bài đọc nói watermark không phải giờ hệ thống, đề không được
  dùng mốc giờ hệ thống như một quy tắc.
- Kịch bản dùng năm 2026.
- **Đáp án đúng không được là phương án duy nhất "kể đủ mọi bước an toàn".** Distractor mạnh nhất
  cũng phải là một thiết kế đầy đủ, hợp lý, chỉ sai ở đúng một ràng buộc của đề (một điều kiện bị
  vi phạm, một giả định không còn đúng). Người đọc lướt không được đoán ra đáp án nhờ độ "cẩn
  thận" của câu chữ.
- Mỗi bước của case có 4 lựa chọn, dài tương đương các câu `single`.
- Các câu cùng pattern dùng chung kịch bản nhưng **không chép lại nguyên văn đoạn mở đầu**: mỗi
  prompt chỉ nhắc lại phần số liệu nó cần rồi đi vào tình huống riêng. Câu hỏi đặt ở cuối prompt,
  không thêm ràng buộc sau câu hỏi. Câu cuối là một câu hỏi thật ("Bạn chọn … nào?"), không viết
  câu mệnh lệnh rồi gắn dấu hỏi ("Hãy chọn … ?").

## 6. Hình minh họa

Mỗi pattern có **một hình**, chỉ khi hình nói được điều mà văn xuôi nói kém (trạng thái trước/sau,
phạm vi bị thay, thứ tự sự kiện, ranh giới commit). Bạn không vẽ hình, chỉ mô tả spec để dev dựng
component:
- tên (`kebab-case`, ví dụ `dlq-flow`);
- loại (trước/sau, timeline, luồng, bảng trạng thái);
- các ô/hàng/cột với **nhãn tiếng Anh ngắn** (1–4 từ), dữ liệu mẫu nếu có;
- một câu nói hình này cho thấy điều gì.

Hình không được thêm khẳng định mới so với bài đọc.

## 7. Định dạng trả về

Trả về đúng ba phần theo thứ tự:

**A. Một file Python** tên `system_content_<family-id>.py` (ví dụ `system_content_ingestion.py`),
đúng schema dưới đây. Build sẽ từ chối file sai schema, nên làm đúng từng khóa:

```python
"""System Design content (spec 067): the <Family> family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:<family-id>"          # ví dụ "pattern:ingestion"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",           # không phải "family"
        "title": vi("Ingestion"),
        "summary": bilingual("...", "..."),
        "reading": bilingual("""...""", """..."""),
        "subgroups": [            # mỗi pattern nằm trong đúng một subgroup
            {"label": bilingual("Nạp toàn bộ", "Full loads"), "items": ["full-loader", "incremental-loader"]},
        ],
        "sources": [{"title": "...", "url": "https://...", "note": "..."}],
    },
    {
        "id": P("full-loader"),
        "kind": "pattern",
        "group": G,
        "title": vi("Full Loader"),
        "summary": bilingual("...", "..."),
        "reading": bilingual("""...""", """..."""),   # có một dòng "::fig <tên>"
        "sources": [...],
    },
]

QUESTIONS = [                      # không phải ITEMS
    {
        "id": "sys-fl-...", "title": vi("..."), "kind": "single",
        "node": P("full-loader"), "level": J, "skill": "reliability", "minutes": 3,
        "objective": vi("..."), "tags": ["pattern:full-loader", "tool:spark"],
        "prompt": vi("..."),
        "hints": [vi("..."), vi("...")],             # tối đa 3
        "options": [opt("text", "why"), ...],         # 3 đến 6 option
        "correct": [1],                              # LUÔN là list, index từ 0
        "explain": vi("..."), "tradeoff": vi("..."),
        "changes_when": vi("..."), "follow_up": vi("..."),
        "spoken": vi("..."), "pitfalls": [vi("...")],
    },
    {
        "id": "sys-in-case", "kind": "case", "level": S, "node": G, ...,
        "requirements": [                              # cặp (nhãn ngắn, giá trị)
            [vi("Khối lượng"), vi("500 GB/ngày")],
        ],
        "steps": [                                     # 3 đến 8 bước, tổng points = 100
            {
                "kind": "single",
                "criterion": vi("Chọn cách nạp"),      # nhãn ngắn của bước
                "points": 20,
                "prompt": vi("..."),
                "options": [opt("...", "..."), ...],
                "correct": [2],
            },
        ],
    },
]
```

- `multi` dùng điểm từng phần sẵn có; không thêm trường `scoring`.
- `ordering`: `steps` (list `vi`), `why` (một `vi` cho mỗi bước), `must` (cặp index trước/sau).
- `matching`: `pairs`, mỗi phần tử `{"left": vi, "right": vi, "why": vi}`.
- Không thêm khóa nào khác ngoài các khóa trên.

**B. Spec hình** cho từng `::fig` đã dùng.

**C. Báo cáo self-review** (tự kiểm: chạy file với helper giả lập, đếm từ, kiểm tra không còn tiếng Việt trong bản EN và ngược lại) (Markdown), theo mẫu `reviews/fast-metadata-cleaner.md`:
- Bảng **Accuracy**: mỗi khẳng định kỹ thuật → nguồn → "Verified" / "Chưa kiểm chứng" /
  "Minh họa" / "Suy luận, đã nói rõ trong bài".
- **Competency objectives** của từng câu hỏi.
- **Rubric 1–5** có cột bằng chứng: Academic 35% (độ chính xác khái niệm, độ sâu, lập luận cơ chế,
  tính chặt chẽ kỹ thuật, tính thực tế production, trade-off, khả năng chuyển giao, bằng chứng),
  Editorial 30%, Assessment 25%, Learning 10%. Ghi điểm có trọng số.
- **Câu hỏi mở cho owner**: chỗ chưa chắc, chỗ có thể đang khác với sách.

Ngưỡng để owner duyệt: có trọng số ≥ 4.2, độ chính xác khái niệm = 5, không tiêu chí nào dưới 3. Nếu
chưa đạt thì ghi đúng điểm thực tế và nêu cần sửa gì; không nâng điểm để qua ngưỡng.
