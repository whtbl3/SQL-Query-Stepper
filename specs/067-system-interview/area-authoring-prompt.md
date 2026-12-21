Bạn viết nội dung System Design cho Chalkline, một trang học SQL và data engineering để ôn
phỏng vấn Data Engineer. Mỗi lượt viết **một đơn vị** (một mảng hoặc một công cụ) trong bảng ở
mục 0.
Đơn vị lần này: **<MÃ ĐƠN VỊ>** · **<TÊN>** · các chủ đề: **<DANH SÁCH CHỦ ĐỀ>**.

Đọc hết spec này trước khi bắt đầu. Làm đúng thứ tự ở mục 3. Nếu bạn không mở được trang web
(không có công cụ duyệt web), **dừng lại và nói rõ**. Không viết từ trí nhớ.

## 0. Các đơn vị cần viết

Có hai loại đơn vị, làm khác nhau:
- **Mảng** (`area:`): viết đầy đủ. Một nhóm (`group`) có 5–7 chủ đề, mỗi chủ đề có bài đọc và câu
  hỏi. Làm theo mục 1–8.
- **Công cụ** (`tool:`): **không viết bài, không viết câu hỏi.** Chỉ tổng hợp link tài liệu tốt
  nhất theo mục 9.

Danh sách chủ đề của mảng dưới đây là gợi ý. Bạn được gộp, tách hoặc đổi tên nếu tài liệu cho thấy cách
chia khác hợp lý hơn, nhưng phải ghi lý do trong báo cáo.

**Mảng** (id dạng `area:<id>`; chia chủ đề theo nội dung):

| Mã | Tên | Chủ đề gợi ý |
|---|---|---|
| `area:modeling` | Modeling | normalization (1NF–3NF), star schema, fact và dimension, grain, slowly changing dimension (SCD type 1/2), OLTP và OLAP |
| `area:foundations` | Nền tảng | SQL cho DE (window function, CTE, join), Python cho DE, Git workflow, Docker cơ bản, Linux/Bash cho DE |
| `area:batch` | Batch | batch và streaming khác gì, MapReduce → Spark, shuffle và partition, file format (Parquet, ORC, Avro), Trino/DuckDB khi nào dùng |
| `area:serving` | Serving | semantic layer, metric định nghĩa một lần, BI tool, reverse ETL, cache và pre-aggregation |
| `area:platform` | Platform & Cost | CI/CD cho data (dbt Slim CI, GitHub Actions), infrastructure as code (Terraform), môi trường dev/staging/prod, FinOps (chi phí warehouse, chi phí lưu trữ) |
| `area:cases` | Case tổng hợp | 4–5 case end-to-end (ví dụ: pipeline đơn hàng thương mại điện tử, clickstream, CDC từ PostgreSQL lên lakehouse); mỗi chủ đề là một case |

**Công cụ** (id dạng `tool:<id>`; chỉ tổng hợp link theo mục 9, các chủ đề dưới đây là những
gì danh sách link cần phủ):

| Mã | Tên | Link cần phủ |
|---|---|---|
| `tool:dbt` | dbt | model và ref, materialization, incremental model, test, snapshot, Slim CI |
| `tool:airflow` | Airflow | DAG và task, scheduling và data interval, backfill và catchup, sensor và deferrable operator, retry và SLA, XCom |
| `tool:spark` | Spark | lazy evaluation và DAG, partition và shuffle, join strategy (broadcast, sort-merge), skew và AQE, caching, đọc query plan |
| `tool:kafka` | Kafka | topic, partition, offset, consumer group, delivery semantics, retention và compaction, schema registry |
| `tool:flink` | Flink | event time và watermark, window, state và checkpoint, exactly-once sink |
| `tool:cdc` | CDC (Debezium) | log-based CDC, snapshot ban đầu, thứ tự và key, schema change, outbox pattern |
| `tool:lakehouse` | Iceberg / Delta | table format là gì, snapshot và time travel, ACID trên object storage, partition evolution, compaction và vacuum |
| `tool:warehouse` | Snowflake / BigQuery | tách storage và compute, clustering và partitioning, pricing model, materialized view |
| `tool:quality` | Data Quality | dbt tests, Great Expectations, data contract, freshness và volume check |
| `tool:governance` | Governance | catalog, lineage, phân quyền (RBAC, row-level security, masking), PII và GDPR / Nghị định 13/2023 |

**Đã có, không viết lại:** 9 nhóm pattern (Idempotency, Error Management, Ingestion, Data Value,
Data Flow, Security, Storage, Data Quality, Observability). Khi chủ đề của bạn chạm tới một
pattern, nhắc tên pattern và gắn tag `pattern:<tên>`, không giải thích lại pattern đó.

## 1. Giọng văn (quan trọng nhất)

Người đọc là người Việt đang ôn phỏng vấn. Văn phải **đọc một lần là hiểu**. Văn AI hay viết
khó hiểu: câu dài, nhiều danh từ trừu tượng, nói chung chung. Đừng viết như vậy.

**Quy tắc:**
1. **Kể lại, không dịch.** Đọc tài liệu, hiểu, rồi giải thích lại như đang giảng cho một đồng
   nghiệp mới vào nghề. Không dịch từng câu của tài liệu gốc.
2. **Câu ngắn.** Mỗi câu một ý, thường dưới 25 từ. Câu dài thì tách ra.
3. **Khái niệm mới: định nghĩa một câu, rồi ví dụ ngay.** "Grain là mức chi tiết của một dòng
   trong bảng fact. Ví dụ: mỗi dòng là một sản phẩm trong một đơn hàng."
4. **Vào thẳng chuyện.** Không mở đoạn bằng câu chung chung kiểu "Trong thế giới dữ liệu ngày
   nay…".
5. **Dùng động từ, tránh chuỗi danh từ.** Viết "Spark chia dữ liệu thành nhiều phần để chạy song
   song", không viết "Việc phân chia dữ liệu nhằm mục đích tối ưu hóa khả năng xử lý song song".
6. **Cấm các cụm rỗng:** "tối ưu hóa", "đảm bảo tính nhất quán", "đóng vai trò quan trọng",
   "giải pháp toàn diện", "trong bối cảnh", "nhìn chung", "điều này cho thấy", "mạnh mẽ",
   "linh hoạt", "liền mạch", "hiệu quả cao", "một cách". Nếu muốn nói "nhanh hơn" thì nói nhanh
   hơn bao nhiêu và vì sao.
7. **Giữ nguyên thuật ngữ chuyên ngành tiếng Anh**, không dịch: pipeline, partition, shuffle,
   schema, commit, offset, watermark, backfill, snapshot, idempotent, join, fact, dimension, grain,
   materialization, DAG, task, operator, consumer group, retention, compaction, time travel,
   catalog, lineage… Lần đầu xuất hiện thì giải thích một câu. Không viết "đường ống dữ liệu".
8. **Con số cụ thể** thay cho tính từ: "bảng 2 tỷ dòng, job chạy 40 phút" chứ không viết "bảng
   rất lớn, job chạy lâu".
9. **Tự kiểm:** đọc to từng đoạn. Đoạn nào phải đọc hai lần mới hiểu thì viết lại.

**Ví dụ:**

> ❌ Việc áp dụng slowly changing dimension type 2 đóng vai trò quan trọng trong việc đảm bảo tính
> toàn vẹn của dữ liệu lịch sử, đồng thời mang lại khả năng phân tích linh hoạt theo thời gian.
>
> ✅ Khách hàng chuyển từ Hà Nội vào Sài Gòn. Nếu ghi đè cột `city`, mọi đơn hàng cũ của họ bỗng
> thành "đơn ở Sài Gòn", và báo cáo doanh thu theo tỉnh năm ngoái bị sai. SCD type 2 không ghi đè.
> Nó đóng dòng cũ lại (điền `valid_to`) và thêm một dòng mới. Đơn cũ vẫn trỏ vào dòng Hà Nội.

Bản tiếng Anh theo cùng quy tắc: plain English, câu ngắn, không dùng các cụm rỗng tương đương
("leverage", "robust", "seamless", "plays a crucial role", "in today's landscape").

## 2. Nguồn: chỉ tổng hợp từ tài liệu thật

1. **Mỗi chủ đề đọc ít nhất 2 nguồn**, ưu tiên theo thứ tự: tài liệu chính thức của công cụ → spec
   hoặc issue tracker của dự án → bài kỹ thuật của chính đội phát triển → sách hoặc bài có tác giả
   rõ ràng.
2. **Chỉ ghi URL bạn đã thật sự mở được** ở lượt này. Không bịa tiêu đề, URL, số phiên bản, giá
   trị mặc định hay trích dẫn.
3. Hành vi phụ thuộc phiên bản hoặc cấu hình thì ghi rõ phiên bản và tên cấu hình.
4. Không kiểm chứng được thì **bỏ khẳng định đó**, hoặc viết rõ là suy luận. Ghi vào báo cáo.
5. **Không chép.** Ví dụ, số liệu và kịch bản phải là của Chalkline. Kịch bản minh họa phải đọc
   ra được là minh họa ("Xét một bảng…"). Dùng năm 2026.

## 3. Thứ tự làm

1. Đọc nguồn cho từng chủ đề. Ghi chú: khẳng định → URL.
2. Viết bài đọc của nhóm, rồi bài đọc của từng chủ đề.
3. Viết câu hỏi, dùng lại đúng kịch bản của bài đọc.
4. Viết spec hình.
5. Tự kiểm theo mục 8, sửa, rồi viết báo cáo.

## 4. Bài đọc

**Bài của nhóm** (300–500 từ mỗi ngôn ngữ): mở bằng một tình huống cụ thể cho thấy vì sao mảng
hoặc công cụ này quan trọng khi đi làm. Rồi nói các chủ đề nối với nhau thế nào và nên học theo
thứ tự nào. Chia chủ đề thành 2–4 subgroup có nhãn vi/en.

**Bài của mỗi chủ đề** (500–900 từ mỗi ngôn ngữ), văn xuôi liền mạch, có tiêu đề `##` theo nội
dung. Dùng **một kịch bản xuyên suốt** (cùng bảng, cùng số liệu). Gợi ý thứ tự:
1. **Vấn đề:** một tình huống có số liệu, cho thấy vì sao cần biết chủ đề này.
2. **Cách hoạt động:** nó làm gì và vì sao làm vậy thì đúng.
3. **Điều kiện và giới hạn:** khi nào nó không còn đúng.
4. **Sai ở đâu:** một bảng thời gian hoặc trạng thái cho thấy làm sai thì người dùng thấy gì.
5. **Trade-off** và **khi nào chọn cách khác**.
6. **Phỏng vấn hay hỏi gì:** 2–3 câu hỏi hay gặp và ý chính để trả lời (văn xuôi, không phải đáp
   án trắc nghiệm).

Markdown được dùng: code inline trong backtick; khối code có ngôn ngữ (```sql, ```python,
```yaml, ```bash) ngắn và đúng cú pháp; bảng; một dòng `::fig <tên-hình>` ở chỗ cần hình.
Không chèn ký hiệu trích dẫn kiểu `[1]` vào bài, vì nguồn đã nằm trong `sources`.

## 5. Ngôn ngữ

- Bài đọc có **cả tiếng Việt và tiếng Anh**. Bản tiếng Anh viết lại tự nhiên, không dịch máy.
- Câu hỏi viết bằng tiếng Việt.
- **Tên bảng, tên cột, code, comment trong code và nhãn hình luôn bằng tiếng Anh**, kể cả trong
  bản tiếng Việt (`orders`, `customer_id`).
- Bảng trong bài tiếng Việt: tiêu đề cột và nội dung bằng tiếng Việt; chỉ identifier và giá trị
  dữ liệu giữ tiếng Anh.

## 6. Câu hỏi

Mỗi chủ đề có **3–4 câu** và phủ đủ ba cấp:
- **Junior:** nhận ra vấn đề và khái niệm.
- **Middle:** triển khai, xử lý lỗi.
- **Senior:** thiết kế trong ràng buộc, cân nhắc trade-off.

Mỗi nhóm có thêm **1 câu `multi`** và **1 case Senior** (riêng `area:cases` thì mỗi chủ đề là một
case).

Chất lượng:
- `prompt` (70–120 từ): một tình huống production có ràng buộc thật (SLA, chưa đổi được hệ thống,
  ngân sách). Ràng buộc đủ để loại các đáp án "cũng đúng trong hoàn cảnh khác". Câu cuối là một câu
  hỏi thật ("Bạn chọn cách nào?").
- **Không lộ đáp án:** prompt không nêu tên khái niệm đúng. Tags không xuất hiện trong đề.
- **Distractor** là lỗi một kỹ sư thật sẽ mắc. Các option dài và chi tiết tương đương nhau.
  Distractor mạnh nhất là một thiết kế hợp lý, chỉ sai ở đúng một ràng buộc của đề.
- `why` của từng option: vì sao đúng hoặc sai *trong tình huống này*. Không mở đầu bằng "Đúng:"
  hay "Sai:".
- `hints`: 2 câu cho Junior, 3 câu cho Middle/Senior. Mỗi hint chỉ vào một ràng buộc, không chỉ vào
  đáp án.
- `explain` (60–100 từ): nguyên nhân → cơ chế → hệ quả.
- `spoken`: câu trả lời nói như khi phỏng vấn, 4–6 câu, tiếng Việt tự nhiên.
- Đáp án đúng rải đều các vị trí A/B/C/D trong cả nhóm.
- Câu hỏi không được mâu thuẫn với bài đọc.

## 7. Định dạng trả về

Trả về đúng **ba phần**, theo thứ tự.

**A. Một file Python** tên `system_content_<id>.py`, ví dụ `system_content_modeling.py`. Build sẽ từ chối file sai schema:

```python
"""System Design content (spec 067): <Tên đơn vị>."""

from system_content import J, M, S, bilingual, opt, vi

G = "area:modeling"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Modeling"),
        "summary": bilingual("...", "..."),
        "reading": bilingual("""...""", """..."""),
        "subgroups": [             # mỗi chủ đề nằm trong đúng một subgroup
            {"label": bilingual("Nền móng", "Foundations"), "items": ["normalization", "grain"]},
        ],
        "sources": [{"title": "...", "url": "https://...", "note": "..."}],
    },
    {
        "id": P("grain"),
        "kind": "pattern",         # giữ chữ "pattern": đây là tên kind của trang chủ đề
        "group": G,
        "title": vi("Grain"),
        "summary": bilingual("...", "..."),
        "reading": bilingual("""...""", """..."""),
        "sources": [...],
    },
]

QUESTIONS = [
    {
        "id": "sys-mo-grain-1", "title": vi("..."), "kind": "single",
        "node": P("grain"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("..."), "tags": ["topic:grain", "tool:dbt"],
        "prompt": vi("..."),
        "hints": [vi("..."), vi("...")],
        "options": [opt("text", "why"), ...],         # 4 option
        "correct": [1],                              # LUÔN là list, index từ 0
        "explain": vi("..."), "tradeoff": vi("..."),
        "changes_when": vi("..."), "follow_up": vi("..."),
        "spoken": vi("..."),
    },
    {
        "id": "sys-mo-case", "kind": "case", "level": S, "node": G,
        "title": vi("..."), "skill": "tradeoff", "minutes": 25,
        "objective": vi("..."), "tags": [...], "prompt": vi("..."),
        "requirements": [[vi("Khối lượng"), vi("50 triệu đơn/năm")]],
        "steps": [                                   # 3–8 bước, tổng points = 100
            {"kind": "single", "criterion": vi("Chọn grain"), "points": 20,
             "prompt": vi("..."), "options": [opt("...", "..."), ...], "correct": [2]},
        ],
        "explain": vi("..."), "tradeoff": vi("..."),
    },
]
```

- `level`: `J`, `M`, `S`. `skill`: diagnosis, reliability, operations, cost, tradeoff,
  governance, modeling.
- `kind`: `single` (đúng 1 đáp án), `multi` (≥2 đáp án đúng, chấm điểm từng phần), `case`.
- `case` **không có** `options` / `correct` ở cấp câu; lựa chọn nằm trong `steps`. Mỗi bước có
  4 lựa chọn.
- Id câu hỏi: `sys-<2 chữ viết tắt của đơn vị>-<chủ đề>-<số>`, không trùng nhau.
- Không thêm khóa nào ngoài các khóa trên.

**B. Spec hình** cho mỗi `::fig` (tối đa một hình mỗi chủ đề, chỉ khi hình nói rõ hơn chữ):
tên `kebab-case`; loại (trước/sau, timeline, luồng, bảng trạng thái); các ô/hàng/cột với nhãn
tiếng Anh ngắn (1–4 từ) và dữ liệu mẫu; một câu nói hình cho thấy điều gì. Hình không được thêm
khẳng định mới so với bài đọc.

**C. Báo cáo self-review** (Markdown):
- **Bảng nguồn:** mỗi khẳng định kỹ thuật → URL → "Đã kiểm chứng" / "Chưa kiểm chứng" /
  "Minh họa" / "Suy luận, đã nói rõ trong bài".
- **Giọng văn:** dán 2 đoạn bạn thấy khó hiểu nhất trước khi sửa và bản đã sửa.
- **Điểm 1–5** cho: độ chính xác, độ dễ hiểu, chất lượng câu hỏi, độ thực tế. Chấm thật, kèm lý
  do. Ghi "self-review, chờ owner review". Không bao giờ ghi PASS.
- **Câu hỏi mở cho owner:** chỗ chưa chắc, chỗ đã đổi danh sách chủ đề và lý do.

## 8. Tự kiểm trước khi nộp

- [ ] Mọi URL trong `sources` đều đã mở được ở lượt này.
- [ ] Không còn cụm nào trong danh sách cấm ở mục 1.6 (tìm bằng Ctrl+F).
- [ ] Không câu nào dài quá 35 từ.
- [ ] Mỗi khái niệm mới có định nghĩa một câu và một ví dụ.
- [ ] Bản EN không còn chữ Việt; bản VI chỉ có tiếng Anh ở thuật ngữ và identifier.
- [ ] Mỗi chủ đề có 3–4 câu, đủ J/M/S; nhóm có 1 `multi` và 1 case; `correct` luôn là list.
- [ ] Đáp án đúng rải đều A/B/C/D; option dài tương đương nhau.
- [ ] File Python chạy được: `python3 -c "import ast; ast.parse(open('system_content_<id>.py').read())"`.
- [ ] Mỗi `::fig` trong bài có spec ở phần B.

## 9. Công cụ: mục lục kèm link

Với đơn vị `tool:`, bỏ qua mục 3–8. Trang công cụ là **một roadmap dạng mục lục**, không phải bài
học. Nó liệt kê các chủ đề cần biết theo thứ tự, mỗi chủ đề **nói sơ qua 1–2 câu**, rồi đưa
**link để đi sâu**. Người học bấm link để học, trang Chalkline không giảng lại.

**Cấu trúc:**
- **8–15 chủ đề**, chia theo cấp độ `Basic` → `Intermediate` → `Advanced`, xếp theo thứ tự nên
  học. Phủ đủ cột "Link cần phủ" ở mục 0.
- Mỗi chủ đề có:
  - `name`: tên chủ đề, giữ thuật ngữ tiếng Anh (ví dụ "Incremental models");
  - `summary`: **1–2 câu** tiếng Việt và bản tiếng Anh tương đương, nói chủ đề này là gì và vì sao
    cần biết, theo giọng văn ở mục 1. Không giảng chi tiết;
  - `links`: **1–3 link**, link tốt nhất đặt đầu. Mỗi link có `title` (tiêu đề thật của trang),
    `url` và `type` (`docs`, `tutorial`, `blog`, `talk`, `book` hoặc `course`).
- `reading` của nhóm: **50–100 từ** mỗi ngôn ngữ. Nói công cụ dùng để làm gì trong một pipeline và
  nó gần với mảng hay pattern nào trên Chalkline.

**Chọn link:**
- Ưu tiên tài liệu chính thức, rồi tới hướng dẫn hoặc khóa học của chính đội phát triển, bài
  engineering blog của đội phát triển hoặc công ty dùng thật, talk hội nghị, sách.
- Mỗi link phải **mở được ở lượt này** và còn đúng với phiên bản hiện tại.
- Không dùng link affiliate, trang chép lại tài liệu, hay video không rõ tác giả. Chủ đề nào không
  có link tốt thì ghi vào báo cáo, đừng chèn link kém cho đủ.

**Trả về** (thay cho mục 7): file `system_content_<id>.py` và một báo cáo ngắn
`<id>-self-review.md`, gồm link đã loại và lý do, chủ đề còn thiếu link tốt, và URL không mở được.

```python
"""System Design content (spec 067): <Tên công cụ>, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:dbt"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("dbt"),
        "summary": bilingual("Một câu: dbt làm gì.", "One sentence: what dbt does."),
        "reading": bilingual("""50–100 từ...""", """50–100 words..."""),
        "topics": [
            {
                "level": "Intermediate",
                "name": "Incremental models",
                "summary": bilingual(
                    "Chỉ xử lý dòng mới thay vì dựng lại cả bảng mỗi lần chạy. Cần hiểu để bảng lớn không chạy hàng giờ.",
                    "Process only new rows instead of rebuilding the whole table on every run.",
                ),
                "links": [
                    {"title": "Configure incremental models", "url": "https://docs.getdbt.com/...", "type": "docs"},
                ],
            },
        ],
    },
]

QUESTIONS = []
```

Kiểm tra bằng `python3 scripts/check_system_unit.py <file>`: phải in "ok".
