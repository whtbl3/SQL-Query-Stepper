"""System Design content (spec 067): pattern groups, patterns and scenario questions.

Vietnamese first (owner, 2026-12-02); `en` is filled in later. Every scenario is written in
Chalkline's own words with its own names and data: pattern names are general ideas, no
text is taken from a book or a site.

Levels (owner review, 2026-12-03):
    Junior  recognise the problem and the solution
    Middle  implement it and handle failure scenarios
    Senior  design under constraints, weigh trade-offs, defend the decision

Readings stay short: the questions, follow-ups and rubrics carry the value.

Kinds:
    single    one right option
    multi     several right options; partial credit
    ordering  steps; `must` lists the (before, after) pairs that must hold, others may swap
    matching  left items each paired with one right item
    case      a Senior design case: requirements, then decision steps (single or multi), each
              scored against a rubric criterion; the points add up to 100 and stay hidden
              until the case is submitted

Every question needs: level, skill, minutes, tags, prompt, a `why` for every option (or pair,
or step), explain and tradeoff. Optional: changes_when, follow_up, spoken, pitfalls.
scripts/build_system.py refuses an item that misses a required field.
"""

J, M, S = "Junior", "Middle", "Senior"


def vi(text: str) -> dict:
    return {"vi": text.strip()}


def opt(text: str, why: str) -> dict:
    return {"text": vi(text), "why": vi(why)}


G = "pattern:idempotency"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Idempotency"),
        "summary": vi("Chạy lại với cùng đầu vào và cùng phạm vi, bảng đích vẫn y như cũ."),
        "reading": vi(
            """
Job dữ liệu nào cũng sẽ bị chạy lại: scheduler retry, người vận hành chạy lại một ngày lỗi,
hay một đợt backfill. Một lần ghi là **idempotent** khi chạy lại với **cùng đầu vào logic** và
**cùng phạm vi xử lý** cho ra đúng trạng thái đích như lần chạy đầu. Hai điều kiện này quan
trọng: chạy lại với dữ liệu nguồn đã thay đổi, hay với phạm vi khác, thì kết quả khác là đúng.

Trước khi chọn cách ghi, hãy trả lời:

- **Phạm vi của một lần chạy là gì?** Một partition, một tập khóa, hay cả bảng. Lần chạy lại
  phải tái tạo **trọn vẹn** phạm vi đó.
- **Dữ liệu có thay đổi theo khóa không?** Có update hay delete vẫn có thể ghi đè, miễn là
  tái tạo đầy đủ mọi phạm vi bị ảnh hưởng. Khi không làm được điều đó thì mới cần merge.
- **Có tác động ra ngoài không?** Gửi email, gọi API thanh toán, cộng dồn số dư: không ghi
  đè được, nên phải có khóa để nhận ra việc đã làm.
- **Người đọc có thấy trạng thái dở dang không?** Đây là chuyện nguyên tử (atomic), khác với
  idempotent: một lần ghi atomic vẫn có thể nhân đôi dữ liệu khi bị chạy lại.
"""
        ),
        "subgroups": [
            {"label": vi("Ghi đè (Overwriting)"), "items": ["fast-metadata-cleaner", "data-overwrite"]},
            {"label": vi("Cập nhật (Updates)"), "items": ["merger", "stateful-merger"]},
            {"label": vi("Dựa vào database (Database)"), "items": ["keyed-idempotency", "transactional-writer"]},
            {"label": vi("Dữ liệu bất biến (Immutable dataset)"), "items": ["proxy"]},
        ],
    },
    {
        "id": P("fast-metadata-cleaner"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fast Metadata Cleaner"),
        "summary": vi("Bỏ dữ liệu cũ của cả một phạm vi bằng thao tác trên metadata, không xử lý từng dòng."),
        "reading": vi(
            """
Mỗi đêm, một job Spark tính lại toàn bộ ngày hôm trước của bảng `su_kien_click`, partition theo
`ngay`, khoảng 1,2 tỷ dòng nằm trong 9.000 file Parquet mỗi ngày. Để lần chạy lại cho ra đúng một
bản dữ liệu của ngày `2026-11-15`, dữ liệu cũ của ngày đó phải biến mất trước khi dữ liệu mới thay
vào. Câu hỏi là xóa nó bằng cách nào.

Với bảng lưu dưới dạng file như Parquet, file không được sửa tại chỗ. Một lệnh `DELETE` theo điều
kiện dòng buộc engine đọc từng file có thể chứa dòng bị xóa, rồi viết lại file đó (copy-on-write)
hoặc ghi thêm delete file đánh dấu các dòng đã xóa (merge-on-read). Khi điều kiện xóa trùng khít
với cả một partition, toàn bộ việc đọc và viết lại này là thừa: mọi dòng trong các file đó đều bị
bỏ.

Fast Metadata Cleaner tận dụng điều đó. Thay vì xử lý dòng, nó thay đổi metadata để bảng không còn
tham chiếu tới các file của phạm vi cần bỏ. Chi phí khi đó phụ thuộc vào số partition và số file,
không phụ thuộc vào số dòng. Cách thực hiện khác nhau theo hệ thống, và mỗi cách đi kèm một đảm bảo
khác nhau:

| Hệ thống | Thao tác | Điều thực sự xảy ra |
|---|---|---|
| Iceberg | `DELETE FROM su_kien_click WHERE ngay = DATE '2026-11-15'` | Khi điều kiện phủ trọn partition, Iceberg tạo snapshot mới không còn tham chiếu các data file đó, không viết lại file nào. File vật lý chỉ bị xóa khi snapshot cũ hết hạn. |
| Hive, bảng managed | `ALTER TABLE ... DROP PARTITION (ngay='2026-11-15')` | Xóa partition khỏi metastore và xóa thư mục của nó (vào Trash nếu không có `PURGE`). Trên S3, xóa thư mục là xóa từng object, nên chi phí tăng theo số file. |
| Hive, bảng external | Cùng lệnh | Chỉ xóa metadata. File vẫn nằm trong thư mục: nếu lần chạy sau ghi vào cùng thư mục rồi thêm lại partition, file cũ được đọc lẫn với file mới. |
| PostgreSQL | `TRUNCATE` partition con | Bỏ toàn bộ dữ liệu của partition mà không quét dòng, và có thể nằm trong cùng transaction với lệnh ghi. |

Dù thực hiện bằng cách nào, pattern này chỉ lo phần xóa. Lần chạy lại vẫn còn bước thứ hai là ghi
dữ liệu mới, và rủi ro chính nằm ở khoảng giữa hai bước. Nếu lệnh xóa đã commit còn lệnh ghi chưa,
người đọc thấy một partition trống. Ví dụ với bảng Hive:

| Thời điểm | Thao tác | Người đọc thấy ngày 15/11 |
|---|---|---|
| 02:00 | `DROP PARTITION` commit | Không còn partition |
| 02:01 | Spark bắt đầu ghi lại | 0 dòng |
| 02:17 | Executor bị thu hồi nhiều lần, task hết số lần thử lại, job fail | 0 dòng |
| 09:00 | Dashboard được mở | Số click ngày 15/11 bằng 0 |

Nguyên nhân không nằm ở tốc độ xóa mà ở **ranh giới commit**: xóa và ghi là hai lần commit tách
rời. Cách khắc phục là đưa cả hai vào cùng một ranh giới. Trên Iceberg hoặc Delta, `INSERT
OVERWRITE` hay `overwritePartitions()` thay partition trong một snapshot commit. Trong PostgreSQL,
`TRUNCATE` và `INSERT` đặt trong cùng một transaction. Với bảng Hive, có thể ghi ra một thư mục mới,
kiểm tra, rồi đổi location của partition sang thư mục đó bằng một lần cập nhật metastore. Ba cách
này không cho cùng một đảm bảo: snapshot của table format cho phép truy vấn đang chạy tiếp tục đọc
bản cũ, còn đổi location trên Hive buộc bạn tự quyết định khi nào xóa thư mục cũ mà không làm hỏng
truy vấn đang đọc dở.

Pattern này chỉ đúng khi phạm vi chạy lại trùng với một đơn vị metadata. Nếu lần chạy chỉ tính lại
một phần của ngày, chẳng hạn vài event đến trễ, xóa cả partition sẽ bỏ luôn phần không được tính
lại. Partition chia quá mịn (theo giờ, theo khách hàng) làm số partition và số file tăng lên, và
chi phí metadata bắt đầu đáng kể. Cuối cùng, xóa bằng metadata thường chưa giải phóng dung lượng
ngay: file cũ còn đó cho tới khi snapshot hết hạn hoặc Trash được dọn.
"""
        ),
        "sources": [
            {
                "title": "Apache Iceberg: Spark writes, DELETE FROM",
                "url": "https://iceberg.apache.org/docs/nightly/spark-writes/",
                "note": "Điều kiện phủ trọn partition dẫn tới metadata-only delete.",
            },
            {
                "title": "Apache Hive: LanguageManual DDL, Drop Partitions",
                "url": "https://hive.apache.org/docs/latest/language/languagemanual-ddl/",
                "note": "DROP PARTITION, Trash và PURGE. Hành vi với bảng external cần kiểm tra theo phiên bản.",
            },
            {
                "title": "HIVE-9086: skip trash khi drop partition (PURGE)",
                "url": "https://issues.apache.org/jira/browse/HIVE-9086",
                "note": "PURGE ở mức partition.",
            },
            {
                "title": "PostgreSQL: TRUNCATE",
                "url": "https://www.postgresql.org/docs/current/sql-truncate.html",
                "note": "TRUNCATE an toàn về transaction: rollback được nếu transaction không commit.",
            },
            {
                "title": "SPARK-24194: overwrite xóa dữ liệu partition trước khi job commit",
                "url": "https://issues.apache.org/jira/browse/SPARK-24194",
                "note": "Overwrite trên bảng Hadoop-FS không nguyên tử với người đọc.",
            },
        ],
    },
    {
        "id": P("data-overwrite"),
        "kind": "pattern",
        "group": G,
        "title": vi("Data Overwrite"),
        "summary": vi("Ghi đè đúng phạm vi mà lần chạy tái tạo trọn vẹn."),
        "reading": vi(
            """
- **Ý chính:** lần chạy thay toàn bộ dữ liệu của phạm vi nó sở hữu (thường là partition ngày),
  nên chạy lại bao nhiêu lần cũng ra cùng kết quả.
- **Điều kiện:** lần chạy phải tính lại **toàn bộ** phạm vi đó từ nguồn. Ghi đè một partition
  bằng một phần dữ liệu là xóa mất phần còn lại.
- **Phụ thuộc cách ghi:** Iceberg và Delta thay partition trong một commit nguyên tử. Bảng
  Parquet/Hive thông thường không có commit như vậy: người đọc có thể thấy partition trống hoặc
  lẫn trong lúc thay.
- **Bẫy cấu hình:** với Spark, `overwrite` ở chế độ partition tĩnh (mặc định) thay cả bảng;
  cần `partitionOverwriteMode=dynamic` hoặc `overwritePartitions()`.
"""
        ),
    },
    {
        "id": P("merger"),
        "kind": "pattern",
        "group": G,
        "title": vi("Merger"),
        "summary": vi("Gộp theo khóa: có thì cập nhật, chưa có thì thêm."),
        "reading": vi(
            """
- **Ý chính:** `MERGE` theo business key, khi thay đổi rải rác theo khóa chứ không gói trong một
  partition để ghi đè.
- **Không tự động idempotent.** Còn phụ thuộc vào:
  - biểu thức cập nhật: `SET so_du = nguon.so_du` an toàn, `SET so_du = dich.so_du + nguon.tien` thì không;
  - khóa trong nguồn phải duy nhất: hai dòng cùng khóa trong một lô làm `MERGE` báo lỗi hoặc ra
    kết quả không xác định;
  - thứ tự sự kiện: bản cập nhật cũ đến sau có thể đè bản mới (xem Stateful Merger).
- **Delete:** cần cờ xóa trong nguồn (`WHEN MATCHED AND nguon.da_xoa THEN DELETE`), vì `MERGE`
  không biết một khóa đã biến mất khỏi nguồn.
"""
        ),
    },
    {
        "id": P("stateful-merger"),
        "kind": "pattern",
        "group": G,
        "title": vi("Stateful Merger"),
        "summary": vi("Merger có nhớ phiên bản, để thứ tự đến không làm sai kết quả."),
        "reading": vi(
            """
- **Ý chính:** mỗi dòng đích giữ một phiên bản (LSN của CDC, số thứ tự, `updated_at` tin cậy).
  Chỉ áp thay đổi khi phiên bản nguồn **mới hơn** phiên bản đang có.
- **Delete:** giữ một dòng đánh dấu đã xóa (tombstone) kèm phiên bản, để một update cũ đến trễ
  không "hồi sinh" bản ghi.
- **Cái giá:** thêm cột trạng thái, và tombstone phải được dọn sau một khoảng an toàn dài hơn
  độ trễ tối đa của dữ liệu.
"""
        ),
    },
    {
        "id": P("keyed-idempotency"),
        "kind": "pattern",
        "group": G,
        "title": vi("Keyed Idempotency"),
        "summary": vi("Mỗi sự kiện mang một khóa ổn định; khóa đã xử lý thì bỏ qua."),
        "reading": vi(
            """
- **Ý chính:** dùng cho việc không ghi đè được (gọi API, gửi email, cộng dồn). Khóa phải do nơi
  tạo sự kiện sinh ra **một lần** và giữ nguyên qua mọi lần gửi lại.
- **Nguyên tử:** ghi nhận khóa và thực hiện tác động phải thành công hoặc thất bại **cùng nhau**.
  Ghi khóa trước thì crash làm mất việc; làm việc trước thì crash làm việc bị lặp.
- **Cách đạt được:** cùng một giao dịch database, hoặc chuyển khóa sang hệ thống đích (idempotency
  key của API thanh toán) để phía đó tự bỏ trùng.
- **Thời gian giữ khóa:** lâu hơn khoảng thời gian một sự kiện có thể bị giao lại (replay).
"""
        ),
    },
    {
        "id": P("transactional-writer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Transactional Writer"),
        "summary": vi("Mọi thứ của một lần ghi hiện ra cùng lúc, hoặc không gì cả."),
        "reading": vi(
            """
- **Ý chính:** gom mọi file hay mọi dòng của một lần ghi vào một commit (giao dịch database,
  commit của Iceberg/Delta). Người đọc không bao giờ thấy kết quả dở dang.
- **Nguyên tử không phải là idempotent:** một append nguyên tử chạy lại hai lần vẫn thêm dữ liệu
  hai lần. Phải ghép với ghi đè, merge, hoặc định danh giao dịch (ví dụ `txnAppId`/`txnVersion`
  của Delta) để commit trùng bị bỏ qua.
"""
        ),
    },
    {
        "id": P("proxy"),
        "kind": "pattern",
        "group": G,
        "title": vi("Proxy"),
        "summary": vi("Người đọc đi qua một lớp trỏ tới bản dữ liệu hoàn chỉnh gần nhất."),
        "reading": vi(
            """
- **Ý chính:** mỗi lần chạy tạo một bản dữ liệu mới, không sửa bản cũ (bất biến). Người đọc đi
  qua view, alias hay tag; đổi chỗ nó trỏ tới là chuyển xong trong một bước.
- **Lợi ích:** chạy lại chỉ tạo thêm một bản mới; lỗi thì trỏ về bản cũ.
- **Cái giá:** lưu nhiều bản cùng lúc, cần chính sách dọn bản cũ.
"""
        ),
    },
]


QUESTIONS = [
    # ===================================================================== group: overview
    {
        "id": "sys-idem-not-idempotent",
        "kind": "multi",
        "node": G,
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Phân biệt thao tác cho cùng trạng thái đích khi chạy lại với thao tác phụ thuộc số lần chạy: append, cộng dồn, tác động ra ngoài."),
        "tags": ["pattern:keyed-idempotency", "pattern:merger"],
        "prompt": vi(
            """
Một task có thể bị scheduler chạy lại bất kỳ lúc nào, với cùng dữ liệu đầu vào. Những thao tác
nào sau đây **cho kết quả sai** nếu task chạy hai lần? Chọn tất cả đáp án đúng.
"""
        ),
        "options": [
            opt(
                "`INSERT INTO giao_dich SELECT ... FROM nguon_hom_nay` (không có khóa).",
                "Mỗi lần chạy thêm một bản sao của cùng dữ liệu: append thuần.",
            ),
            opt(
                "`MERGE INTO khach_hang USING moi ON ma_kh` với `SET dia_chi = moi.dia_chi`.",
                "Lần chạy thứ hai gặp cùng khóa và gán lại cùng giá trị: an toàn, miễn là `moi` không có hai dòng cùng `ma_kh`.",
            ),
            opt(
                "`UPDATE vi_tien SET so_du = so_du + 50000 WHERE ma_kh = 7`.",
                "Giá trị mới phụ thuộc giá trị cũ: chạy hai lần là cộng hai lần.",
            ),
            opt(
                "Ghi đè partition `ngay = '2026-11-15'` bằng kết quả tính lại toàn bộ ngày đó.",
                "Lần chạy sau thay đúng partition đó bằng cùng kết quả: an toàn.",
            ),
            opt(
                "Gửi email \"Đơn hàng đã giao\" cho mỗi đơn có trạng thái `da_giao` hôm nay.",
                "Email đã gửi không thu hồi được: khách nhận hai email. Cần lưu mã đơn đã gửi.",
            ),
        ],
        "correct": [0, 2, 4],
        "explain": vi(
            "Một thao tác an toàn khi chạy lại nếu trạng thái đích chỉ phụ thuộc đầu vào, không phụ "
            "thuộc nó đã chạy bao nhiêu lần. Append, cộng dồn và tác động ra ngoài đều phụ thuộc số "
            "lần chạy."
        ),
        "tradeoff": vi(
            "Làm cho cộng dồn hay gửi email an toàn cần lưu thêm khóa đã xử lý, và ghi khóa phải "
            "nguyên tử với chính thao tác đó."
        ),
        "pitfalls": [
            vi(
                "Kiểm tra khóa rồi mới ghi ở hai bước tách rời: hai lần chạy song song cùng thấy "
                "\"chưa có\" và cùng ghi."
            ),
        ],
    },
    {
        "id": "sys-idem-match-patterns",
        "kind": "matching",
        "node": G,
        "level": J,
        "skill": "tradeoff",
        "minutes": 3,
        "objective": vi("Chọn họ giải pháp theo phạm vi thay đổi (partition, khóa, tác động ngoài, công bố nhiều phần cùng lúc)."),
        "tags": [
            "pattern:fast-metadata-cleaner",
            "pattern:merger",
            "pattern:keyed-idempotency",
            "pattern:transactional-writer",
            "pattern:proxy",
        ],
        "prompt": vi("Nối mỗi tình huống với pattern phù hợp nhất."),
        "pairs": [
            {
                "left": vi("Bảng partition theo ngày rất lớn; lần chạy lại cần bỏ dữ liệu cũ của ngày đó thật nhanh."),
                "right": vi("Fast Metadata Cleaner"),
                "why": vi("Drop/truncate partition chỉ đổi metadata, nhanh hơn nhiều so với DELETE từng dòng."),
            },
            {
                "left": vi("Khách hàng đổi địa chỉ bất kỳ lúc nào; bảng đích giữ bản mới nhất theo mã khách."),
                "right": vi("Merger"),
                "why": vi("Thay đổi rải rác theo khóa, không gói trong một partition: gộp theo khóa."),
            },
            {
                "left": vi("Consumer gọi API trừ tiền; cùng một event có thể được giao hai lần."),
                "right": vi("Keyed Idempotency"),
                "why": vi("Không ghi đè được một lần trừ tiền: cần khóa ổn định để nhận ra việc đã làm."),
            },
            {
                "left": vi("Một lần ghi tạo 200 file; người đọc không được thấy khi mới có 120 file."),
                "right": vi("Transactional Writer"),
                "why": vi("Một commit cho cả lần ghi. Lưu ý: chỉ giải quyết đọc dở dang, không chống trùng khi chạy lại."),
            },
            {
                "left": vi("Mỗi lần chạy dựng một bảng mới hoàn chỉnh; báo cáo phải chuyển sang bảng mới trong một bước."),
                "right": vi("Proxy"),
                "why": vi("Người đọc đi qua view/alias; đổi chỗ trỏ là chuyển xong, lỗi thì trỏ về bản cũ."),
            },
        ],
        "explain": vi(
            "Chọn pattern theo phạm vi thay đổi và loại tác động: theo partition thì ghi đè hoặc xóa "
            "nhanh; theo khóa thì merge; ra ngoài hệ thống thì cần khóa; cần hiện ra cùng lúc thì "
            "cần giao dịch hoặc lớp trỏ."
        ),
        "tradeoff": vi(
            "Transactional Writer và Proxy cần chỗ lưu bản cũ lẫn bản mới trong lúc chuyển; Keyed "
            "Idempotency cần kho khóa sống lâu hơn khoảng replay."
        ),
    },
    {
        "id": "sys-idem-order-pipeline",
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi("Thiết kế cách ghi CDC chịu được replay, thứ tự đến sai, delete, xử lý lại sau crash và backfill song song, và nêu trade-off vận hành."),
        "tags": [
            "pattern:stateful-merger",
            "pattern:keyed-idempotency",
            "pattern:transactional-writer",
            "pattern:proxy",
            "tool:kafka",
            "tool:spark",
            "tool:iceberg",
        ],
        "prompt": vi(
            """
**Thiết kế pipeline đơn hàng idempotent.** Một sàn thương mại điện tử đưa thay đổi của bảng
`don_hang` (CDC từ PostgreSQL) qua Kafka, Spark Structured Streaming xử lý và ghi vào bảng
Iceberg `don_hang_hien_tai` (mỗi đơn một dòng, trạng thái mới nhất). Dashboard vận hành đọc bảng
này. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "requirements": [
            [vi("Khối lượng"), vi("500 GB/ngày")],
            [vi("Kafka"), vi("At-least-once: một event có thể đến nhiều lần")],
            [vi("Thao tác CDC"), vi("INSERT, UPDATE, DELETE")],
            [vi("Dữ liệu trễ"), vi("Tối đa 48 giờ")],
            [vi("Backfill"), vi("30 ngày, chạy khi pipeline vẫn hoạt động")],
            [vi("Độ tươi"), vi("5 phút")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Chọn cách ghi"),
                "points": 20,
                "prompt": vi("Bạn ghi vào `don_hang_hien_tai` bằng cách nào?"),
                "options": [
                    opt(
                        "Append mọi event, dashboard tự lấy dòng mới nhất.",
                        "Bảng phình mãi, mọi truy vấn phải dedupe, và DELETE không bao giờ được áp.",
                    ),
                    opt(
                        "Ghi đè cả bảng mỗi micro-batch.",
                        "Đúng về nguyên tắc nhưng mỗi 5 phút ghi lại toàn bộ bảng là không khả thi ở quy mô này.",
                    ),
                    opt(
                        "`MERGE` theo `ma_don`, có điều kiện phiên bản và xử lý delete.",
                        "Thay đổi rải rác theo khóa, có update và delete: merge theo business key là phù hợp; điều kiện phiên bản xử lý ở bước sau.",
                    ),
                    opt(
                        "Ghi đè partition theo ngày đặt hàng.",
                        "Một micro-batch chỉ chứa vài thay đổi của một ngày cũ; ghi đè partition bằng chúng sẽ xóa các đơn còn lại của ngày đó.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Chống trùng và business key"),
                "points": 15,
                "prompt": vi("Kafka replay làm cùng một event đến hai lần. Bạn dựa vào gì để nhận ra?"),
                "options": [
                    opt(
                        "Offset Kafka của message.",
                        "Producer retry có thể ghi cùng event ở hai offset khác nhau; offset không phải định danh của sự kiện.",
                    ),
                    opt(
                        "Thời điểm consumer nhận được message.",
                        "Mỗi lần giao lại có thời điểm khác: không nhận ra được trùng.",
                    ),
                    opt(
                        "`ma_don` kèm LSN (vị trí trong WAL) của thay đổi.",
                        "LSN do nguồn sinh một lần cho mỗi thay đổi và tăng dần: vừa định danh sự kiện, vừa cho biết thứ tự.",
                    ),
                    opt(
                        "Hash của toàn bộ payload.",
                        "Hai thay đổi hợp lệ giống hệt nhau sẽ bị gộp nhầm, còn trường metadata khác nhau lại làm event trùng thành khác.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Thứ tự CDC và delete"),
                "points": 20,
                "prompt": vi(
                    "Một UPDATE cũ của đơn 1042 đến sau UPDATE mới, và đôi khi sau cả DELETE. Những "
                    "điều nào cần có? Chọn tất cả."
                ),
                "options": [
                    opt(
                        "`WHEN MATCHED AND nguon.lsn > dich.lsn THEN UPDATE`.",
                        "Chỉ áp thay đổi mới hơn: update cũ đến trễ bị bỏ qua.",
                    ),
                    opt(
                        "Trong mỗi micro-batch, chỉ giữ thay đổi có LSN lớn nhất của mỗi `ma_don` trước khi merge.",
                        "Nguồn của MERGE phải duy nhất theo khóa, nếu không MERGE báo lỗi hoặc ra kết quả không xác định.",
                    ),
                    opt(
                        "DELETE được giữ thành tombstone (`da_xoa = true`, kèm LSN) ít nhất 48 giờ.",
                        "Không có tombstone, update cũ đến sau delete sẽ chèn lại đơn đã xóa.",
                    ),
                    opt(
                        "Sắp xếp theo thời điểm Spark nhận message.",
                        "Thời điểm nhận không phản ánh thứ tự thay đổi ở nguồn.",
                    ),
                ],
                "correct": [0, 1, 2],
            },
            {
                "kind": "single",
                "criterion": vi("Phục hồi khi lỗi"),
                "points": 20,
                "prompt": vi(
                    "Spark commit snapshot Iceberg thành công rồi chết trước khi checkpoint ghi nhận "
                    "batch đó. Khởi động lại sẽ xử lý lại batch. Chuyện gì xảy ra với thiết kế của bạn?"
                ),
                "options": [
                    opt(
                        "Dữ liệu bị nhân đôi; phải xóa tay.",
                        "Chỉ đúng với append. Với MERGE có điều kiện LSN, lần áp lại không thay đổi gì.",
                    ),
                    opt(
                        "Batch được áp lại nhưng không đổi kết quả, vì MERGE chỉ cập nhật khi LSN mới hơn.",
                        "Đúng: điều kiện phiên bản làm cho lần ghi lặp trở thành không làm gì. Đây là lý do idempotency phải nằm ở lần ghi, không chỉ ở checkpoint.",
                    ),
                    opt(
                        "Không thể xảy ra vì Spark đảm bảo exactly-once.",
                        "Exactly-once của Spark là đầu-cuối chỉ khi sink idempotent hoặc có giao dịch gắn với batch id; tự nó không ngăn được việc xử lý lại.",
                    ),
                    opt(
                        "Phải tắt checkpoint và tự quản lý offset.",
                        "Không giải quyết gì: offset tự quản lý cũng có cùng khoảng hở giữa ghi và ghi nhận.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Backfill và chạy song song"),
                "points": 15,
                "prompt": vi("Backfill 30 ngày chạy cùng lúc với stream. Làm sao để backfill không đè trạng thái mới hơn?"),
                "options": [
                    opt(
                        "Tạm dừng stream trong lúc backfill.",
                        "Vi phạm SLA 5 phút trong nhiều giờ.",
                    ),
                    opt(
                        "Backfill dùng chung MERGE có điều kiện LSN; Iceberg thử lại commit khi xung đột.",
                        "Dữ liệu backfill cũ hơn sẽ thua dữ liệu mới theo LSN, nên thứ tự chạy không còn quan trọng; xung đột commit được giải quyết bằng thử lại.",
                    ),
                    opt(
                        "Backfill ghi đè bảng bằng snapshot dựng lại từ đầu.",
                        "Mất các thay đổi stream đã ghi trong lúc dựng lại.",
                    ),
                    opt(
                        "Cho backfill ghi sau cùng để thắng.",
                        "Backfill chứa dữ liệu cũ; để nó thắng là quay ngược trạng thái đơn.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Trade-off khi đọc"),
                "points": 10,
                "prompt": vi("Làm sao để dashboard không đọc kết quả dở dang?"),
                "options": [
                    opt(
                        "Mỗi micro-batch là một commit Iceberg; dashboard chỉ thấy snapshot đã commit.",
                        "Commit nguyên tử của table format là đủ cho trường hợp này, không cần thêm lớp nào.",
                    ),
                    opt(
                        "Cho dashboard đọc lag 1 giờ để chắc chắn.",
                        "Vi phạm SLA 5 phút mà không thêm đảm bảo nào.",
                    ),
                    opt(
                        "Copy bảng sang bảng báo cáo mỗi 5 phút.",
                        "Tốn gấp đôi, và chính bước copy lại cần cơ chế chống đọc dở dang.",
                    ),
                    opt(
                        "Khóa bảng trong lúc ghi.",
                        "Iceberg không khóa người đọc; người đọc luôn đọc một snapshot đã commit.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Thiết kế đúng ghép ba thứ: MERGE theo business key (đúng phạm vi thay đổi), điều kiện "
            "phiên bản từ nguồn (LSN) để thứ tự đến và việc xử lý lại không làm sai kết quả, và commit "
            "nguyên tử của table format để người đọc không thấy trạng thái dở dang. Khi lần ghi đã "
            "idempotent theo phiên bản, replay, retry và backfill đều trở thành cùng một bài toán."
        ),
        "tradeoff": vi(
            "MERGE mỗi 5 phút trên bảng lớn tạo nhiều file nhỏ và delete file: cần compaction định kỳ. "
            "Tombstone làm bảng lớn hơn và phải dọn sau 48 giờ. Nếu cần độ tươi dưới 1 phút, MERGE "
            "trên Iceberg có thể không theo kịp và nên cân nhắc merge-on-read hoặc một kho phục vụ khác."
        ),
        "follow_up": vi(
            "Nếu nguồn không có LSN và `updated_at` có thể bị đồng hồ lệch giữa hai máy chủ, bạn lấy "
            "thứ tự ở đâu?"
        ),
        "spoken": vi(
            "Tôi merge theo mã đơn, chỉ áp thay đổi có LSN lớn hơn, dedupe trong từng batch, và giữ "
            "delete thành tombstone 48 giờ. Nhờ vậy replay của Kafka, việc Spark xử lý lại sau crash, "
            "và backfill chạy song song đều không làm sai bảng. Mỗi batch là một commit Iceberg nên "
            "dashboard không thấy dữ liệu dở. Cái giá là compaction định kỳ và chi phí giữ tombstone."
        ),
        "pitfalls": [
            vi("Tin vào exactly-once của Spark mà quên rằng sink vẫn phải idempotent."),
            vi("Dùng `updated_at` của ứng dụng làm phiên bản khi nhiều máy chủ ghi với đồng hồ lệch nhau."),
        ],
    },
    # ===================================================================== Fast Metadata Cleaner
    {
        "id": "sys-fmc-why-fast",
        "kind": "single",
        "node": P("fast-metadata-cleaner"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi(
            "Giải thích vì sao bỏ trọn một partition rẻ hơn nhiều so với xóa theo dòng trên bảng dạng file, "
            "và chi phí của mỗi cách phụ thuộc vào gì."
        ),
        "tags": ["pattern:fast-metadata-cleaner", "tool:iceberg"],
        "prompt": vi(
            """
Bảng Iceberg `su_kien_click` (Spark, format v2) partition theo `ngay`. Mỗi ngày có khoảng 1,2 tỷ
dòng trong 9.000 file Parquet. Trên cùng bảng và cùng ngày, hai lệnh sau có thời gian chạy rất khác
nhau:

- `DELETE FROM su_kien_click WHERE ngay = DATE '2026-11-15'` xong sau vài giây.
- `DELETE FROM su_kien_click WHERE ngay = DATE '2026-11-15' AND ma_nguoi_dung = 42` mất nhiều phút.

Điều gì giải thích khác biệt này?
"""
        ),
        "hints": [
            vi("So sánh điều kiện của mỗi lệnh với cách bảng được partition."),
            vi("Để xóa các dòng của người dùng 42, engine cần biết những gì về từng file? Lệnh thứ nhất có cần biết điều đó không?"),
        ],
        "options": [
            opt(
                "Điều kiện thứ nhất phủ trọn partition, nên Iceberg chỉ tạo snapshot mới bỏ tham chiếu tới các file của ngày đó.",
                "Đúng. Không file nào phải đọc hay viết lại; chi phí nằm ở việc ghi metadata cho 9.000 file, không phụ thuộc 1,2 tỷ dòng. Lệnh thứ hai phải tìm dòng của người dùng 42 trong từng file rồi viết lại file hoặc ghi delete file.",
            ),
            opt(
                "Điều kiện thứ hai không dùng được partition pruning, nên Iceberg phải quét file của mọi ngày trong bảng.",
                "Lệnh thứ hai vẫn có `ngay = ...` nên vẫn chỉ đọc partition 15/11. Nó chậm vì phải xử lý dòng trong 9.000 file của ngày đó, không phải vì quét các ngày khác.",
            ),
            opt(
                "Lệnh thứ nhất xóa song song 9.000 file vật lý trên S3, còn lệnh thứ hai phải xóa lần lượt từng dòng.",
                "Lệnh thứ nhất không xóa file vật lý nào: các file vẫn nằm trên S3 và còn được snapshot cũ tham chiếu, cho tới khi snapshot đó hết hạn.",
            ),
            opt(
                "Lệnh thứ nhất ghi một delete file đánh dấu 1,2 tỷ dòng (merge-on-read), nên không phải viết lại data file.",
                "Khi cả partition bị bỏ, Iceberg không cần delete file: nó bỏ tham chiếu tới chính các data file. Delete file chỉ cần khi một phần dòng trong file bị xóa.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Bảng dạng file không sửa file tại chỗ, nên xóa một phần dòng trong file luôn tốn công: đọc file, "
            "rồi viết lại nó hoặc ghi delete file. Khi điều kiện xóa trùng với ranh giới partition, mọi dòng "
            "trong các file đó đều bị bỏ, nên Iceberg chỉ cần một snapshot mới không còn liệt kê các file ấy. "
            "Chi phí khi đó tăng theo số file và số partition, không theo số dòng."
        ),
        "tradeoff": vi(
            "Cách xóa này chỉ áp dụng được khi phạm vi cần xóa trùng với ranh giới partition. Nó cũng không "
            "giải phóng dung lượng ngay: file cũ còn trên S3 cho tới khi snapshot hết hạn."
        ),
        "changes_when": vi(
            "Trên bảng Hive managed, `DROP PARTITION` xóa thật thư mục của partition. Trên S3 đó là xóa từng "
            "object, nên thời gian tăng theo số file thay vì gần như tức thì. Trên bảng Hive external, lệnh "
            "chỉ xóa metadata và file vẫn còn trong thư mục."
        ),
        "pitfalls": [
            vi(
                "Cho rằng lệnh xóa nhanh nghĩa là dung lượng lưu trữ đã giảm, trong khi file cũ còn nguyên cho tới "
                "khi chạy `expire_snapshots`."
            ),
        ],
    },
    {
        "id": "sys-fmc-gap",
        "kind": "single",
        "node": P("fast-metadata-cleaner"),
        "level": M,
        "skill": "reliability",
        "minutes": 4,
        "objective": vi(
            "Nhận ra lỗi do xóa và ghi nằm ở hai ranh giới commit khác nhau, và chọn cách thay một partition "
            "để người đọc không bao giờ thấy nó trống, trên một bảng không có transaction."
        ),
        "tags": ["pattern:fast-metadata-cleaner", "pattern:proxy", "tool:hive", "tool:spark"],
        "prompt": vi(
            """
Bảng `su_kien_click` vẫn là bảng Hive managed, lưu Parquet trên S3, không bật ACID. Job hằng đêm
chạy lại ngày hôm trước bằng hai lệnh:

1. `ALTER TABLE su_kien_click DROP PARTITION (ngay='2026-11-15')`
2. Spark `INSERT INTO su_kien_click PARTITION (ngay='2026-11-15') SELECT ...`

Đêm qua lệnh 1 chạy xong lúc 02:00. Lúc 02:17 job fail vì executor bị thu hồi nhiều lần và task hết số
lần thử lại. Đến 09:00,
dashboard vẫn báo số click ngày 15/11 bằng 0. Cụm Spark và metastore vẫn giữ nguyên, chưa thể
chuyển sang table format khác trong quý này. Bạn đổi cách chạy lại thế nào?
"""
        ),
        "hints": [
            vi("Từ 02:00 tới 09:00, metastore nói gì về partition 15/11?"),
            vi("Có bao nhiêu lần commit trong một lần chạy, và người đọc thấy gì giữa chúng?"),
            vi("Bảng này không có transaction. Thao tác nào trên Hive thay đổi partition chỉ bằng một lần cập nhật metastore?"),
        ],
        "options": [
            opt(
                "Bọc hai lệnh trong `BEGIN TRANSACTION ... COMMIT` để chúng được commit cùng một lúc.",
                "Bảng Hive không bật ACID không có transaction nhiều lệnh. Lệnh `DROP PARTITION` vẫn commit ngay khi chạy xong.",
            ),
            opt(
                "Ghi mỗi lần chạy vào một thư mục mới, kiểm tra số dòng, rồi `SET LOCATION` của partition sang thư mục đó.",
                "Đúng. Ví dụ thư mục `.../ngay=2026-11-15/lan_chay=20261116T0200/`. Partition cũ vẫn hiển thị trong suốt lúc ghi và kiểm tra; việc thay partition chỉ là một lần cập nhật metastore. Job fail lúc 02:17 chỉ để lại một thư mục dở mà không ai đọc tới.",
            ),
            opt(
                "Thay hai lệnh bằng một lệnh Spark `INSERT OVERWRITE ... PARTITION (ngay='2026-11-15')`.",
                "Gọn hơn nhưng không nguyên tử với người đọc: trên bảng dạng Hadoop-FS, Spark có thể xóa file cũ trước khi job commit (SPARK-24194). Khoảng trống ngắn hơn nhưng vẫn còn, và job fail vẫn có thể để lại partition trống.",
            ),
            opt(
                "Giữ hai lệnh, thêm retry có backoff cho bước `INSERT`, và cảnh báo khi vẫn lỗi.",
                "Lần chạy sẽ thành công thường xuyên hơn, nhưng partition vẫn trống trong suốt thời gian ghi và chờ retry. Lỗi thiết kế vẫn còn đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Lỗi nằm ở chỗ một lần chạy lại có hai lần commit: lệnh xóa làm partition biến mất ngay lúc 02:00, "
            "còn dữ liệu mới chỉ xuất hiện khi lệnh ghi xong. Mọi thứ xảy ra giữa hai lần commit, kể cả job "
            "fail, đều lộ ra cho người đọc. Ghi ra thư mục mới rồi đổi location gom việc \"bỏ bản cũ\" và \"hiện "
            "bản mới\" thành một lần cập nhật metastore. Bản cũ chỉ bị thay khi bản mới đã hoàn chỉnh và qua "
            "kiểm tra."
        ),
        "tradeoff": vi(
            "Trong lúc chuyển, cần dung lượng cho cả hai bản của ngày đó. Bạn phải tự dọn thư mục cũ, và không "
            "được dọn khi còn truy vấn đang đọc nó. Cách này cũng chỉ thay từng partition một: nếu một lần chạy "
            "chạm nhiều ngày, các ngày được thay lần lượt chứ không cùng lúc."
        ),
        "changes_when": vi(
            "Nếu chuyển được sang Iceberg hoặc Delta, `INSERT OVERWRITE` hay `overwritePartitions()` thay "
            "partition trong một snapshot commit, và truy vấn đang chạy vẫn đọc snapshot cũ. Khi đó không cần "
            "tự quản lý thư mục."
        ),
        "follow_up": vi(
            "Khi nào thì an toàn để xóa thư mục cũ của ngày 15/11, nếu có truy vấn kéo dài tới 2 giờ?"
        ),
        "spoken": vi(
            "Partition trống vì một lần chạy có hai lần commit: lệnh xóa commit trước, còn dữ liệu mới thì chưa. "
            "Bảng không có transaction, nên tôi ghi ra một thư mục mới cho mỗi lần chạy, kiểm tra số dòng, rồi "
            "đổi location của partition sang đó. Người đọc thấy bản cũ hoặc bản mới, không bao giờ thấy partition "
            "trống. Cái giá là dung lượng cho hai bản, và tôi phải dọn thư mục cũ sau khoảng thời gian dài hơn "
            "truy vấn lâu nhất."
        ),
        "pitfalls": [
            vi(
                "Ghi lại vào chính thư mục cũ của một bảng external rồi thêm lại partition: các file của lần chạy trước "
                "vẫn còn đó và được đọc lẫn với file mới."
            ),
        ],
    },
    # ===================================================================== Data Overwrite
    {
        "id": "sys-idem-partition-retry",
        "kind": "single",
        "node": P("data-overwrite"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Giải thích vì sao append bị nhân đôi khi scheduler chạy lại một lần đã commit, và chọn cách ghi thay thế."),
        "tags": ["pattern:data-overwrite", "tool:spark", "tool:airflow", "tool:iceberg"],
        "prompt": vi(
            """
Job Spark mỗi đêm `INSERT INTO` đơn hàng của ngày hôm trước vào bảng Iceberg `don_hang`,
partition theo `ngay_dat`. Đêm 15/11 job ghi và commit xong, nhưng task bị kill vì quá thời gian
trước khi kịp báo thành công. Airflow tự retry. Sáng ra, doanh thu ngày 15/11 gấp đôi. Vì sao, và
nên sửa thế nào?
"""
        ),
        "options": [
            opt(
                "Thêm `DISTINCT` vào các view và dashboard đọc bảng `don_hang`.",
                "Chỉ che triệu chứng: bản trùng vẫn nằm trong bảng, mọi người đọc khác phải tự lọc.",
            ),
            opt(
                "Lần chạy đầu đã commit, `INSERT INTO` lần hai thêm lại cùng dữ liệu; đổi sang ghi đè đúng partition của ngày đó.",
                "Ghi đè thay toàn bộ dữ liệu của ngày: chạy 1 lần hay 5 lần đều cho cùng kết quả, và chỉ đụng tới một partition.",
            ),
            opt(
                "Đặt `retries=0` cho task.",
                "Mất khả năng tự phục hồi khi lỗi tạm thời, và chạy lại bằng tay vẫn nhân đôi dữ liệu.",
            ),
            opt(
                "Iceberg bị lỗi commit; chuyển sang Parquet thường.",
                "Iceberg làm đúng: mỗi commit là nguyên tử. Lỗi nằm ở cách ghi append, không phải ở table format.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "`INSERT INTO` là append: mỗi lần chạy cộng thêm. Scheduler không biết lần đầu đã commit, nên "
            "lần chạy lại thêm dữ liệu lần nữa. Khi một lần chạy tính lại trọn một ngày, ghi đè partition "
            "của ngày đó là cách đơn giản nhất để chạy lại an toàn."
        ),
        "tradeoff": vi("Mỗi lần chạy phải tính lại cả partition, kể cả khi chỉ vài dòng thay đổi."),
        "changes_when": vi(
            "Nếu bảng là Parquet/Hive thông thường, ghi đè không có commit nguyên tử: người đọc có thể "
            "thấy partition trống hoặc lẫn trong lúc thay. Khi đó cần ghi ra chỗ tạm rồi đổi chỗ."
        ),
        "follow_up": vi("Nếu đơn hàng có thể đến trễ tới 3 ngày, bạn đổi thiết kế thế nào?"),
        "spoken": vi(
            "Append không idempotent nên retry ghi thêm một lần. Tôi đổi sang ghi đè đúng partition của "
            "ngày đang chạy; trên Iceberg đó là một commit nguyên tử nên người đọc không thấy dữ liệu dở. "
            "Cái giá là tính lại cả partition."
        ),
        "pitfalls": [
            vi(
                "Dùng `mode(\"overwrite\")` ở chế độ partition tĩnh (mặc định): Spark thay cả bảng chứ "
                "không chỉ ngày đang ghi."
            ),
        ],
    },
    {
        "id": "sys-ow-iceberg-write",
        "kind": "single",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Chọn API ghi trên Iceberg thay đúng một partition trong một commit, và nhận ra bẫy chế độ overwrite tĩnh."),
        "tags": ["pattern:data-overwrite", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
Spark xử lý khoảng 100 GB mỗi ngày và ghi vào bảng Iceberg `luot_xem`, partition theo `ngay`.
Mỗi lần chạy tính lại trọn vẹn **một** ngày từ dữ liệu thô. Yêu cầu: retry không tạo dữ liệu trùng,
không đụng partition khác, và người đọc không bao giờ thấy ngày đó trống. Bạn ghi thế nào?
"""
        ),
        "options": [
            opt(
                "`df.writeTo(\"luot_xem\").overwritePartitions()`.",
                "Thay đúng các partition có trong `df` (ở đây là một ngày) trong một commit: idempotent, không đụng ngày khác, người đọc thấy bản cũ hoặc bản mới.",
            ),
            opt(
                "`DELETE FROM luot_xem WHERE ngay = X` rồi `df.writeTo(\"luot_xem\").append()`.",
                "Hai commit riêng: job chết giữa hai lệnh thì ngày đó trống cho tới lần chạy sau.",
            ),
            opt(
                "`df.write.mode(\"overwrite\").saveAsTable(\"luot_xem\")` với cấu hình mặc định.",
                "Chế độ partition tĩnh mặc định: thay toàn bộ bảng bằng một ngày.",
            ),
            opt(
                "Append, rồi một job dedupe chạy mỗi giờ.",
                "Giữa hai lần dedupe người đọc thấy dữ liệu trùng; chi phí dedupe tăng theo kích thước bảng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ghi đè động theo partition trên Iceberg gộp \"bỏ dữ liệu cũ\" và \"ghi dữ liệu mới\" vào một "
            "commit, nên vừa idempotent vừa nguyên tử. Điều kiện là `df` chứa trọn vẹn mọi partition nó "
            "chạm vào."
        ),
        "tradeoff": vi(
            "Commit ghi đè có thể xung đột với một writer khác ghi cùng partition cùng lúc; Iceberg báo "
            "lỗi và writer phải thử lại."
        ),
        "follow_up": vi(
            "`df` lỡ chứa vài dòng của ngày hôm trước (dữ liệu đến trễ). `overwritePartitions()` sẽ làm "
            "gì với ngày hôm trước?"
        ),
        "pitfalls": [
            vi("Đếm sai phạm vi: `overwritePartitions()` thay mọi partition xuất hiện trong `df`, kể cả khi chỉ có một dòng."),
        ],
    },
    {
        "id": "sys-ow-late-rows-wipe",
        "kind": "single",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Chẩn đoán mất dữ liệu do phạm vi đọc (thời điểm nhận) lệch với phạm vi ghi đè (ngày xảy ra)."),
        "tags": ["pattern:data-overwrite", "pattern:merger", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
Job hằng giờ đọc các event **nhận được** trong giờ qua và ghi vào bảng Iceberg partition theo
**ngày xảy ra** (`ngay_su_kien`), bằng `overwritePartitions()`. Sáng nay, ngày 14/11 tụt từ 2,1
triệu dòng xuống còn 312 dòng. Không có lỗi nào trong log. Nguyên nhân là gì?
"""
        ),
        "options": [
            opt(
                "Lô giờ qua có 312 event của ngày 14/11 đến trễ; ghi đè động đã thay cả partition 14/11 bằng đúng 312 dòng đó.",
                "Phạm vi ghi đè là mọi partition có trong lô, nhưng lô chỉ chứa một phần của ngày 14/11: phần còn lại bị xóa.",
            ),
            opt(
                "Compaction của Iceberg làm mất file.",
                "Compaction viết lại file nhưng giữ nguyên dữ liệu; nó không làm mất dòng.",
            ),
            opt(
                "Airflow retry chạy job hai lần.",
                "Chạy lại một lần ghi đè chỉ cho lại cùng kết quả; không giải thích được việc mất dòng.",
            ),
            opt(
                "Snapshot cũ bị expire.",
                "Expire snapshot chỉ bỏ lịch sử, không đổi dữ liệu của snapshot hiện tại.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ghi đè chỉ an toàn khi lần chạy tái tạo trọn vẹn phạm vi nó ghi đè. Ở đây phạm vi đọc (giờ "
            "nhận) khác phạm vi ghi (ngày xảy ra), nên mỗi event trễ biến thành lệnh xóa cả một ngày."
        ),
        "tradeoff": vi(
            "Sửa bằng cách tính lại trọn các ngày bị chạm tới từ dữ liệu thô (tốn hơn), hoặc chuyển dữ "
            "liệu trễ sang MERGE theo khóa event (thêm chi phí merge và cần khóa ổn định)."
        ),
        "changes_when": vi(
            "Nếu partition theo ngày nhận thay vì ngày xảy ra, ghi đè lại an toàn, nhưng truy vấn theo "
            "ngày xảy ra phải quét nhiều partition hơn."
        ),
        "follow_up": vi("Khôi phục ngày 14/11 thế nào cho nhanh nhất?"),
        "spoken": vi(
            "Phạm vi đọc và phạm vi ghi đè lệch nhau: tôi đọc theo giờ nhận nhưng ghi đè theo ngày xảy "
            "ra, nên vài event trễ đã thay cả ngày 14/11. Trước mắt tôi rollback về snapshot trước đó. "
            "Lâu dài, hoặc tính lại trọn các ngày bị chạm tới, hoặc merge riêng phần đến trễ."
        ),
        "pitfalls": [
            vi("Kiểm thử chỉ với dữ liệu đúng giờ, nên lỗi chỉ lộ ra khi có dữ liệu trễ thật."),
        ],
    },
    {
        "id": "sys-idem-rerun-steps",
        "kind": "ordering",
        "node": P("data-overwrite"),
        "level": M,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Sắp xếp quy trình sửa dữ liệu lịch sử sao cho không có hai luồng ghi chồng nhau và không ai đọc số chưa kiểm chứng."),
        "tags": ["pattern:data-overwrite", "tool:airflow"],
        "prompt": vi(
            """
Bảng `doanh_thu_ngay` bị tính sai từ 01/09 đến 30/09 do một lỗi logic, và DAG vẫn đang chạy
hằng đêm. Job ghi đè theo partition ngày. Sắp xếp các bước để sửa dữ liệu an toàn.
"""
        ),
        "steps": [
            vi("Xác định các partition bị ảnh hưởng (01/09 → 30/09) và các bảng phía sau dùng chúng."),
            vi("Tạm dừng DAG để lần chạy đêm nay không ghi đè lên lúc đang sửa."),
            vi("Sửa logic và chạy thử trên staging với một vài ngày mẫu."),
            vi("Chạy lại từng partition bị ảnh hưởng, giới hạn số lần chạy song song."),
            vi("Đối soát số dòng và tổng tiền của các ngày đã chạy lại với hệ thống nguồn."),
            vi("Bật lại DAG và báo cho các bên đang dùng bảng."),
        ],
        "must": [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5]],
        "why": [
            vi("Biết phạm vi trước thì mới chạy lại đúng và báo đúng người."),
            vi("Nếu DAG vẫn chạy, lần chạy đêm có thể ghi đè giữa chừng bằng logic cũ."),
            vi("Chạy lại hàng loạt với logic chưa kiểm tra chỉ nhân lỗi lên 30 lần."),
            vi("Ghi đè theo partition nên chạy lại không trùng; giới hạn song song để không làm nghẽn warehouse."),
            vi("Đối soát trước khi mở lại, để không ai đọc phải số chưa kiểm chứng."),
            vi("Mở lại cuối cùng, khi dữ liệu đã đúng."),
        ],
        "explain": vi(
            "Thứ tự cốt lõi: dừng nguồn ghi đè, sửa và kiểm tra logic, chạy lại, đối soát, rồi mới mở "
            "lại. Xác định phạm vi, tạm dừng DAG và sửa logic có thể đổi chỗ cho nhau, miễn là đều "
            "trước khi chạy lại."
        ),
        "tradeoff": vi(
            "Tạm dừng DAG làm dữ liệu hôm nay đến trễ; đổi lại không có hai luồng ghi chồng lên nhau."
        ),
        "follow_up": vi("Nếu không được dừng DAG (bảng phải có số mỗi sáng), bạn sửa 30 ngày cũ thế nào?"),
    },
    {
        "id": "sys-ow-backfill-90d",
        "kind": "case",
        "node": P("data-overwrite"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 12,
        "objective": vi("Thiết kế backfill lớn chạy song song với pipeline: cô lập, ghi đồng thời, nhất quán khi đọc, phục hồi và giới hạn tài nguyên."),
        "tags": ["pattern:data-overwrite", "pattern:transactional-writer", "pattern:proxy", "tool:spark", "tool:iceberg"],
        "prompt": vi(
            """
**Backfill 90 ngày khi pipeline vẫn chạy.** Bảng Iceberg `phien_truy_cap` nhận khoảng 2 TB mỗi
ngày, partition theo ngày. Một lỗi logic buộc phải tính lại 90 ngày gần nhất. Pipeline hằng ngày
vẫn phải ghi ngày mới, và dashboard không được đọc dữ liệu chưa kiểm tra.
"""
        ),
        "requirements": [
            [vi("Khối lượng"), vi("2 TB/ngày, 90 ngày cần tính lại (khoảng 180 TB)")],
            [vi("Pipeline hằng ngày"), vi("Vẫn chạy, ghi partition của hôm nay")],
            [vi("Người đọc"), vi("Không thấy dữ liệu dở dang hay chưa kiểm tra")],
            [vi("Cụm tính toán"), vi("Dùng chung với pipeline hằng ngày")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Cô lập phần ghi backfill"),
                "points": 25,
                "prompt": vi("Backfill ghi vào đâu?"),
                "options": [
                    opt(
                        "Ghi đè thẳng từng partition của bảng production.",
                        "Mỗi partition thay xong là hiện ngay cho dashboard, trước khi được kiểm tra.",
                    ),
                    opt(
                        "Ghi vào một branch (hoặc snapshot chưa publish) của Iceberg, kiểm tra, rồi publish.",
                        "Write-Audit-Publish: dữ liệu mới nằm riêng cho tới khi qua kiểm tra, publish là một thao tác metadata.",
                    ),
                    opt(
                        "Dựng một bảng mới và yêu cầu các dashboard đổi sang bảng đó.",
                        "Chạy được, nhưng phải phối hợp mọi người đọc và không có cách quay lại nhanh; một view/alias trỏ tới bảng sẽ tốt hơn.",
                    ),
                    opt(
                        "Tạm dừng pipeline hằng ngày cho tới khi backfill xong.",
                        "Hàng ngày dữ liệu mới bị trễ, có thể nhiều ngày ở quy mô 180 TB.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Ghi đồng thời"),
                "points": 20,
                "prompt": vi("Pipeline hằng ngày và backfill cùng commit vào bảng. Iceberg xử lý thế nào?"),
                "options": [
                    opt(
                        "Iceberg khóa cả bảng, backfill chặn pipeline hằng ngày.",
                        "Iceberg không khóa bảng; nó dùng kiểm soát đồng thời lạc quan.",
                    ),
                    opt(
                        "Người commit sau âm thầm đè người commit trước.",
                        "Không: commit được kiểm tra với snapshot mới nhất trước khi được chấp nhận.",
                    ),
                    opt(
                        "Commit được kiểm tra với snapshot mới nhất; không xung đột (khác partition) thì thử lại và thành công, xung đột thì bị từ chối.",
                        "Đúng: ghi vào các partition khác nhau thường chỉ cần thử lại commit; nên tách phạm vi để tránh xung đột thật.",
                    ),
                    opt(
                        "Phải tắt pipeline vì Iceberg không hỗ trợ hai writer.",
                        "Iceberg hỗ trợ nhiều writer đồng thời.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Nhất quán khi đọc"),
                "points": 25,
                "prompt": vi("Những cơ chế nào giúp dashboard không đọc dữ liệu dở dang hay chưa kiểm tra? Chọn tất cả."),
                "options": [
                    opt(
                        "Mỗi lần ghi là một commit nguyên tử của Iceberg.",
                        "Người đọc thấy snapshot cũ hoặc mới, không bao giờ một nửa.",
                    ),
                    opt(
                        "Chỉ publish sau khi bước kiểm tra (số dòng, tổng, null) đạt.",
                        "Nguyên tử chưa đủ: dữ liệu hoàn chỉnh nhưng sai vẫn không được hiện ra.",
                    ),
                    opt(
                        "Dashboard đọc qua view trỏ tới snapshot/tag đã kiểm tra.",
                        "Lớp trỏ cho phép chuyển và quay lại trong một bước (Proxy).",
                    ),
                    opt(
                        "Chờ 10 phút sau mỗi lần ghi rồi mới cho đọc.",
                        "Thời gian chờ không bảo đảm gì về tính đúng.",
                    ),
                    opt(
                        "Ghi Parquet thẳng vào thư mục của bảng rồi refresh metadata.",
                        "Bỏ qua commit của Iceberg: người đọc có thể thấy trạng thái lẫn lộn.",
                    ),
                ],
                "correct": [0, 1, 2],
            },
            {
                "kind": "single",
                "criterion": vi("Phục hồi"),
                "points": 20,
                "prompt": vi("Backfill chết ở ngày thứ 47. Bạn làm gì?"),
                "options": [
                    opt(
                        "Chạy lại cả 90 ngày từ đầu.",
                        "Đúng về kết quả nhưng phí 46 ngày đã tính xong.",
                    ),
                    opt(
                        "Ghi nhận trạng thái từng ngày; chạy lại các ngày chưa hoàn tất, mỗi ngày là một lần ghi đè idempotent.",
                        "Vì mỗi ngày ghi đè trọn partition, chạy lại một ngày dở chỉ thay nó bằng bản đúng.",
                    ),
                    opt(
                        "Rollback cả bảng về snapshot trước backfill rồi làm lại.",
                        "Mất luôn các ngày mới mà pipeline hằng ngày đã ghi từ lúc đó.",
                    ),
                    opt(
                        "Publish 46 ngày đã xong và bỏ phần còn lại.",
                        "Để lại 44 ngày sai mà không ai biết ranh giới ở đâu.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Trade-off tài nguyên"),
                "points": 10,
                "prompt": vi("Chạy 90 ngày với độ song song thế nào?"),
                "options": [
                    opt(
                        "Một job lớn cho cả 90 ngày.",
                        "Shuffle khổng lồ, lỗi giữa chừng mất hết, và chiếm cụm của pipeline hằng ngày.",
                    ),
                    opt(
                        "Từng ngày một, tuần tự.",
                        "An toàn nhưng có thể mất nhiều tuần.",
                    ),
                    opt(
                        "Theo lô vài ngày, giới hạn số lô song song và ưu tiên tài nguyên cho pipeline hằng ngày.",
                        "Cân bằng giữa thời gian và rủi ro; lỗi chỉ ảnh hưởng một lô.",
                    ),
                    opt(
                        "Song song tối đa để xong nhanh nhất.",
                        "Tranh tài nguyên với pipeline hằng ngày và tăng xung đột commit.",
                    ),
                ],
                "correct": [2],
            },
        ],
        "explain": vi(
            "Backfill an toàn ghép ba lớp: mỗi ngày là một lần ghi đè idempotent (chạy lại được), dữ "
            "liệu mới được cô lập và kiểm tra trước khi publish (người đọc không thấy dữ liệu chưa kiểm "
            "tra), và độ song song được giới hạn để không làm hỏng pipeline đang chạy."
        ),
        "tradeoff": vi(
            "Write-Audit-Publish giữ hai bản dữ liệu của 90 ngày trong lúc chờ publish (khoảng 180 TB "
            "thêm) và cần dọn snapshot sau đó. Đổi lại có kiểm tra trước khi hiện ra và quay lại được "
            "trong một bước."
        ),
        "follow_up": vi("Bảng phía sau (tổng hợp theo tuần) đọc bảng này. Bạn backfill nó thế nào và khi nào?"),
        "spoken": vi(
            "Tôi tính lại từng ngày bằng ghi đè partition trên một branch Iceberg, kiểm tra rồi mới "
            "publish, chạy theo lô vài ngày với giới hạn song song để nhường tài nguyên cho pipeline "
            "hằng ngày, và ghi nhận trạng thái từng ngày để chạy tiếp khi lỗi."
        ),
    },
    # ===================================================================== Merger
    {
        "id": "sys-merge-or-overwrite",
        "kind": "single",
        "node": P("merger"),
        "level": J,
        "skill": "tradeoff",
        "minutes": 2,
        "objective": vi("Chọn giữa merge và ghi đè dựa trên tỷ lệ thay đổi và khả năng tái tạo đủ phạm vi."),
        "tags": ["pattern:merger", "pattern:data-overwrite"],
        "prompt": vi(
            "Bảng `khach_hang` có 50 triệu dòng, không partition theo thời gian. Mỗi ngày khoảng 20 "
            "nghìn khách đổi thông tin. Bạn cập nhật bảng hằng ngày thế nào?"
        ),
        "options": [
            opt(
                "`MERGE` 20 nghìn thay đổi theo `ma_kh`.",
                "Chỉ chạm vào các dòng đổi: phù hợp khi thay đổi rải rác theo khóa và ít so với kích thước bảng.",
            ),
            opt(
                "Ghi đè cả bảng mỗi ngày từ nguồn.",
                "Cũng idempotent và đúng nếu tái tạo đủ 50 triệu dòng từ nguồn; chỉ là tốn hơn nhiều. Hợp lý khi bảng nhỏ hoặc không lấy được phần thay đổi.",
            ),
            opt(
                "Append 20 nghìn dòng mới.",
                "Mỗi khách sẽ có nhiều dòng; người đọc phải tự chọn bản mới nhất.",
            ),
            opt(
                "Ghi đè partition của ngày hôm nay.",
                "Bảng không partition theo thời gian; thay đổi rơi vào khách bất kỳ.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Có update không có nghĩa bắt buộc phải merge: ghi đè vẫn đúng nếu tái tạo đủ phạm vi. Merge "
            "thắng ở đây vì phần thay đổi rất nhỏ so với bảng."
        ),
        "tradeoff": vi("Merge cần khóa duy nhất trong nguồn và để lại nhiều file nhỏ cần compaction."),
    },
    {
        "id": "sys-merge-balance-trap",
        "kind": "single",
        "node": P("merger"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Nhận ra MERGE không tự idempotent khi biểu thức cập nhật phụ thuộc giá trị cũ, và đề xuất cách sửa."),
        "tags": ["pattern:merger", "pattern:keyed-idempotency"],
        "prompt": vi(
            """
Job cộng tiền nạp vào ví bằng:

`MERGE INTO vi USING nap_tien n ON vi.ma_kh = n.ma_kh WHEN MATCHED THEN UPDATE SET so_du = vi.so_du + n.so_tien`

Job bị retry sau khi đã commit, và mọi ví được cộng hai lần. Đồng nghiệp nói "MERGE thì luôn
idempotent mà". Điều gì đúng?
"""
        ),
        "options": [
            opt(
                "MERGE luôn idempotent; lỗi phải nằm ở chỗ khác.",
                "MERGE chỉ idempotent khi kết quả không phụ thuộc trạng thái trước đó của dòng đích.",
            ),
            opt(
                "Biểu thức `vi.so_du + n.so_tien` phụ thuộc giá trị cũ; cần ghi nhận mã giao dịch nạp đã áp dụng, hoặc tính số dư tuyệt đối từ sổ giao dịch.",
                "Cộng dồn không thể chạy lại an toàn nếu không biết giao dịch nào đã được áp.",
            ),
            opt(
                "Thêm `DISTINCT` vào `nap_tien`.",
                "Nguồn không có dòng trùng; vấn đề là cả lô được áp hai lần.",
            ),
            opt(
                "Tăng mức isolation của giao dịch.",
                "Isolation bảo vệ các giao dịch chạy cùng lúc, không ngăn một lần chạy lại tuần tự.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "MERGE là cơ chế ghi, còn idempotency đến từ biểu thức cập nhật. Gán giá trị tuyệt đối thì "
            "an toàn; cộng dồn thì cần biết giao dịch đã áp hay chưa."
        ),
        "tradeoff": vi(
            "Ghi nhận mã giao dịch cần thêm một bảng và phải cập nhật nó cùng giao dịch với ví; tính lại "
            "từ sổ giao dịch thì đơn giản về logic nhưng tốn hơn khi sổ lớn."
        ),
        "spoken": vi(
            "MERGE không tự idempotent; ở đây biểu thức cộng dồn phụ thuộc số dư cũ. Tôi sẽ lưu mã giao "
            "dịch nạp đã áp trong cùng giao dịch, chỉ áp mã chưa có, hoặc tính số dư từ sổ giao dịch."
        ),
    },
    {
        "id": "sys-merge-dup-source",
        "kind": "single",
        "node": P("merger"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 2,
        "objective": vi("Xử lý lô nguồn có nhiều thay đổi cho cùng khóa trước khi MERGE."),
        "tags": ["pattern:merger", "tool:spark"],
        "prompt": vi(
            "Một lô CDC có hai dòng cho cùng `ma_kh = 88`: đổi email lúc 10:01 và đổi số điện thoại lúc "
            "10:03. `MERGE ... ON ma_kh` báo lỗi \"nhiều dòng nguồn khớp với một dòng đích\". Cách sửa "
            "nào đúng?"
        ),
        "options": [
            opt(
                "Trước khi merge, chỉ giữ dòng mới nhất của mỗi `ma_kh` theo phiên bản (LSN hoặc thời điểm thay đổi ở nguồn).",
                "Nguồn của MERGE phải duy nhất theo khóa. Nếu mỗi dòng CDC chứa đầy đủ bản ghi sau thay đổi, dòng mới nhất đã bao gồm cả email lẫn số điện thoại.",
            ),
            opt(
                "Tắt kiểm tra trùng của engine.",
                "Kết quả trở thành không xác định: dòng nào thắng tùy cách engine chạy.",
            ),
            opt(
                "Chạy merge hai lần, mỗi lần một dòng.",
                "Phải tự đảm bảo thứ tự giữa hai lần chạy, và vẫn vỡ khi có ba dòng.",
            ),
            opt(
                "Đổi sang append.",
                "Tránh được lỗi nhưng mất bảng \"trạng thái hiện tại\".",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Delta, Iceberg trên Spark và Snowflake mặc định từ chối MERGE khi nhiều dòng nguồn khớp một "
            "dòng đích, vì kết quả sẽ phụ thuộc thứ tự. Dedupe theo phiên bản trong lô là bước bắt buộc."
        ),
        "tradeoff": vi("Dedupe thêm một bước sắp xếp/cửa sổ trong lô, tốn thêm khi lô lớn."),
        "changes_when": vi(
            "Nếu dòng CDC chỉ chứa cột thay đổi (không phải cả bản ghi), lấy dòng mới nhất sẽ mất thay "
            "đổi email; khi đó phải gộp các thay đổi theo thứ tự trước khi merge."
        ),
    },
    # ===================================================================== Stateful Merger
    {
        "id": "sys-smerge-out-of-order",
        "kind": "single",
        "node": P("stateful-merger"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Dùng phiên bản do nguồn sinh để thay đổi đến sai thứ tự không làm lùi trạng thái."),
        "tags": ["pattern:stateful-merger", "tool:kafka"],
        "prompt": vi(
            """
Đơn 1042 đổi trạng thái `dang_giao` (LSN 500) rồi `da_giao` (LSN 520). Do retry của producer,
event LSN 500 đến **sau**. Pipeline `MERGE ... WHEN MATCHED THEN UPDATE SET trang_thai = nguon.trang_thai`
nên đơn quay về `dang_giao`. Sửa thế nào?
"""
        ),
        "options": [
            opt(
                "Lưu `lsn` trong bảng đích và chỉ cập nhật `WHEN MATCHED AND nguon.lsn > dich.lsn`.",
                "Thay đổi cũ đến trễ bị bỏ qua, nên thứ tự đến không còn quan trọng.",
            ),
            opt(
                "Sắp xếp các event theo thời điểm consumer nhận.",
                "Event trễ được nhận sau, nên sắp theo thời điểm nhận vẫn cho kết quả sai.",
            ),
            opt(
                "Dùng một partition Kafka cho toàn bộ topic.",
                "Giữ thứ tự trong partition nhưng không chống được producer gửi lại event cũ, và giới hạn thông lượng.",
            ),
            opt(
                "Bỏ qua event nếu `trang_thai` mới \"lùi\" so với cũ.",
                "Mã hóa luật nghiệp vụ vào pipeline; có trạng thái được phép lùi (hoàn hàng), nên sẽ sai ở chỗ khác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phiên bản do nguồn sinh (LSN) cho một thứ tự tin cậy, độc lập với đường đi của event. So "
            "sánh phiên bản biến merge thành idempotent và không phụ thuộc thứ tự đến."
        ),
        "tradeoff": vi("Thêm một cột phiên bản; delete phải giữ tombstone kèm phiên bản trong một khoảng an toàn."),
        "follow_up": vi("Đơn bị xóa (LSN 530) rồi event LSN 520 đến trễ. Thiết kế của bạn có hồi sinh đơn không?"),
        "pitfalls": [vi("Dùng `updated_at` của ứng dụng làm phiên bản khi nhiều máy chủ có đồng hồ lệch nhau.")],
    },
    # ===================================================================== Keyed Idempotency
    {
        "id": "sys-keyed-choose-key",
        "kind": "single",
        "node": P("keyed-idempotency"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Chọn khóa idempotency định danh sự kiện, ổn định qua mọi lần gửi lại."),
        "tags": ["pattern:keyed-idempotency", "tool:kafka"],
        "prompt": vi("Consumer gửi email xác nhận cho mỗi event `don_da_thanh_toan`. Chọn khóa idempotency nào?"),
        "options": [
            opt(
                "Thời điểm consumer nhận event.",
                "Mỗi lần giao lại có thời điểm khác: không nhận ra trùng.",
            ),
            opt(
                "Offset của message trong Kafka.",
                "Producer gửi lại cùng event sẽ có offset khác; offset định danh vị trí, không định danh sự kiện.",
            ),
            opt(
                "`event_id` do dịch vụ thanh toán sinh một lần khi tạo sự kiện.",
                "Sinh tại nguồn và giữ nguyên qua mọi lần gửi lại: đúng là định danh của sự kiện.",
            ),
            opt(
                "Hash của toàn bộ payload.",
                "Payload có thể chứa trường thay đổi giữa các lần gửi (thời điểm gửi), và hai sự kiện hợp lệ có thể giống hệt nhau.",
            ),
        ],
        "correct": [2],
        "explain": vi("Khóa idempotency phải định danh **sự kiện**, được sinh tại nơi tạo sự kiện và không đổi khi gửi lại."),
        "tradeoff": vi("Phải giữ danh sách khóa đã xử lý ít nhất bằng khoảng thời gian event có thể bị giao lại."),
    },
    {
        "id": "sys-keyed-atomic",
        "kind": "single",
        "node": P("keyed-idempotency"),
        "level": M,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Nhận ra khoảng hở giữa ghi nhận khóa và thực hiện tác động ngoài, và đặt chúng vào cùng một ranh giới nguyên tử."),
        "tags": ["pattern:keyed-idempotency", "tool:kafka"],
        "prompt": vi(
            """
Consumer xử lý event `tru_tien`: (1) gọi API thanh toán để trừ tiền, (2) ghi `event_id` vào bảng
`da_xu_ly`, (3) commit offset. Pod bị kill giữa bước 1 và 2, và sau khi khởi động lại khách bị trừ
tiền hai lần. Cách sửa nào đúng?
"""
        ),
        "options": [
            opt(
                "Đảo lại: ghi `event_id` trước, rồi mới gọi API.",
                "Crash sau khi ghi khóa mà trước khi gọi API thì giao dịch không bao giờ được thực hiện: đổi lặp thành mất.",
            ),
            opt(
                "Gửi `event_id` làm idempotency key cho API thanh toán, để phía thanh toán từ chối lần trừ thứ hai.",
                "Khóa và tác động nằm ở cùng một hệ thống, nên được ghi nhận nguyên tử ở đó.",
            ),
            opt(
                "Commit offset trước khi xử lý.",
                "Thành at-most-once: crash sau commit là mất event.",
            ),
            opt(
                "Tăng thời gian timeout của pod.",
                "Không loại bỏ khoảng hở; crash vẫn có thể xảy ra ở đó.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Ghi khóa và tác động phải thành công hoặc thất bại cùng nhau. Khi tác động nằm ở hệ thống "
            "ngoài, cách chắc chắn là chuyển khóa sang hệ thống đó để nó tự bỏ trùng."
        ),
        "tradeoff": vi("Phụ thuộc API đích có hỗ trợ idempotency key không, và giữ khóa trong bao lâu."),
        "changes_when": vi(
            "Nếu tác động là ghi vào database của chính bạn, ghi khóa và ghi dữ liệu trong cùng một giao "
            "dịch là đủ."
        ),
        "follow_up": vi("API thanh toán không hỗ trợ idempotency key. Bạn làm gì?"),
    },
    # ===================================================================== Transactional Writer
    {
        "id": "sys-tx-not-idempotent",
        "kind": "single",
        "node": P("transactional-writer"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Phân biệt tính nguyên tử của commit với tính idempotent của lần ghi."),
        "tags": ["pattern:transactional-writer", "tool:delta", "tool:airflow"],
        "prompt": vi(
            "Job append vào bảng Delta trong một commit nguyên tử. Commit thành công, nhưng task Airflow "
            "bị timeout trước khi nhận phản hồi và được retry: dữ liệu bị nhân đôi. Đồng nghiệp hỏi: "
            "\"Delta có giao dịch mà, sao vẫn trùng?\" Câu trả lời đúng?"
        ),
        "options": [
            opt(
                "Giao dịch đảm bảo không ai thấy kết quả dở dang, không đảm bảo một lần ghi không bị lặp; cần ghép với ghi đè, merge, hoặc định danh giao dịch (`txnAppId`/`txnVersion`).",
                "Nguyên tử và idempotent là hai tính chất khác nhau. Delta bỏ qua commit có cùng `txnAppId` và `txnVersion` đã thấy.",
            ),
            opt(
                "Delta bị lỗi; nên dùng Parquet thường.",
                "Parquet thường còn kém hơn: không có cả tính nguyên tử.",
            ),
            opt(
                "Tắt retry trong Airflow.",
                "Mất tự phục hồi, và chạy lại bằng tay vẫn trùng.",
            ),
            opt(
                "Tăng timeout của task.",
                "Giảm xác suất, không loại bỏ: timeout vẫn có thể xảy ra sau commit.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Transactional Writer giải bài toán đọc dở dang. Chống lặp cần một định danh cho lần ghi, "
            "hoặc cách ghi mà chạy lại cho cùng kết quả."
        ),
        "tradeoff": vi("Định danh giao dịch phải ổn định giữa các lần retry (ví dụ ngày chạy hoặc batch id), không phải số ngẫu nhiên mỗi lần."),
    },
    # ===================================================================== Proxy
    {
        "id": "sys-proxy-swap",
        "kind": "single",
        "node": P("proxy"),
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "objective": vi("Dùng dữ liệu bất biến cộng một lớp trỏ để người đọc luôn thấy một bản hoàn chỉnh."),
        "tags": ["pattern:proxy"],
        "prompt": vi(
            "Bảng `bang_xep_hang` được dựng lại từ đầu mỗi đêm, mất 40 phút. Trong lúc dựng, dashboard "
            "đọc phải bảng trống một nửa. Cách nào đơn giản nhất để người đọc luôn thấy bản hoàn chỉnh?"
        ),
        "options": [
            opt(
                "Dựng vào `bang_xep_hang_2026_11_15`, kiểm tra xong thì đổi view `bang_xep_hang` trỏ sang bảng đó.",
                "Người đọc luôn thấy một bản hoàn chỉnh; lỗi thì trỏ view về bản hôm trước.",
            ),
            opt(
                "Dựng lại nhanh hơn để rút xuống 10 phút.",
                "Thu hẹp cửa sổ, không loại bỏ nó.",
            ),
            opt(
                "Thông báo người dùng không xem dashboard lúc nửa đêm.",
                "Không phải giải pháp kỹ thuật, và job có thể chạy trễ sang giờ làm việc.",
            ),
            opt(
                "Thêm `DISTINCT` vào truy vấn của dashboard.",
                "Vấn đề là thiếu dữ liệu, không phải trùng.",
            ),
        ],
        "correct": [0],
        "explain": vi("Dữ liệu bất biến cộng một lớp trỏ: mỗi lần chạy tạo bản mới, chuyển và quay lại chỉ là đổi chỗ trỏ."),
        "tradeoff": vi("Giữ ít nhất hai bản cùng lúc, và cần job dọn các bản cũ."),
    },
]
