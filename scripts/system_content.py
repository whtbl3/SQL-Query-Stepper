"""System Design content (spec 067): node readings and scenario questions.

Vietnamese first (owner, 2026-12-02); `en` is filled in later. Every scenario is written in
Chalkline's own words with its own names and data: pattern names are general ideas, no
text is taken from a book or a site.

Kinds:
    single    one right option
    multi     several right options; partial credit
    ordering  steps; `must` lists the (before, after) pairs that must hold, others may swap
    matching  left items each paired with one right item

Every question needs: level, skill, minutes, tags, prompt, options or steps or pairs, a
`why` for every option (or pair), explain and tradeoff. Optional: changes_when, follow_up,
spoken, pitfalls. scripts/build_system.py refuses an item that misses a required field.
"""

J, M, S = "Junior", "Middle", "Senior"


def vi(text: str) -> dict:
    return {"vi": text.strip()}


NODES = [
    {
        "id": "pattern:idempotency",
        "title": vi("Idempotency"),
        "summary": vi("Chạy lại bao nhiêu lần, kết quả vẫn như nhau."),
        "reading": vi(
            """
Một job dữ liệu sớm muộn gì cũng chạy lại: scheduler retry khi gặp lỗi mạng, người vận hành
chạy lại một ngày bị lỗi, hay cả một đợt backfill vài tháng. Job **idempotent** khi chạy một
lần hay năm lần thì bảng đích vẫn y như nhau.

Ba câu cần trả lời trước khi chọn cách ghi:

- **Phạm vi của một lần chạy là gì?** Một partition ngày, một tập khóa, hay cả bảng. Lần chạy
  lại phải thay đúng phạm vi đó, không thừa, không thiếu.
- **Dữ liệu có thay đổi theo khóa không?** Nếu một bản ghi có thể được cập nhật hoặc xóa ở
  ngày sau, ghi đè theo ngày là chưa đủ; cần gộp theo khóa (merge).
- **Kết quả có đi ra ngoài hệ thống không?** Gửi email, gọi API, cộng dồn số dư: những việc
  này không thể "ghi đè", nên cần một khóa để nhận ra việc đã làm rồi.

Các pattern trong nhóm này trả lời từng tình huống:

| Pattern | Ý chính |
|---|---|
| Fast Metadata Cleaner | Xóa phạm vi cũ bằng thao tác metadata (drop partition, truncate) rồi ghi lại |
| Data Overwrite | Ghi đè đúng phạm vi của lần chạy |
| Merger | Gộp theo khóa: có thì cập nhật, chưa có thì thêm |
| Stateful Merger | Merger có nhớ trạng thái để xử lý cả xóa và thứ tự thay đổi |
| Keyed Idempotency | Mỗi sự kiện mang một khóa; khóa đã thấy thì bỏ qua |
| Transactional Writer | Mọi thứ của một lần chạy hiện ra cùng lúc, hoặc không gì cả |
| Proxy | Người đọc đi qua một lớp trỏ tới bản dữ liệu hoàn chỉnh gần nhất |

Cái giá chung: idempotency thường đổi lấy việc tính lại nhiều hơn (ghi đè cả partition) hoặc
lưu thêm thông tin (khóa, trạng thái, phiên bản).
"""
        ),
    },
]


QUESTIONS = [
    {
        "id": "sys-idem-partition-retry",
        "kind": "single",
        "node": "pattern:idempotency",
        "level": M,
        "skill": "reliability",
        "minutes": 2,
        "tags": ["pattern:data-overwrite", "tool:spark", "tool:airflow"],
        "prompt": vi(
            """
Job Spark mỗi đêm **append** đơn hàng của ngày hôm trước vào bảng `don_hang`, partition theo
`ngay_dat`. Đêm 15/11 job lỗi ở 70% và Airflow tự retry. Sáng ra, doanh thu ngày 15/11 cao gần
gấp đôi. Cách sửa nào phù hợp nhất cho lần chạy sau?
"""
        ),
        "options": [
            {
                "text": vi("Thêm `DISTINCT` vào các view và dashboard đọc bảng `don_hang`."),
                "why": vi(
                    "Chỉ che triệu chứng: bản trùng vẫn nằm trong bảng, mọi người đọc khác phải "
                    "tự lọc, và mỗi truy vấn tốn thêm công tính toán."
                ),
            },
            {
                "text": vi(
                    "Ghi đè đúng partition `ngay_dat` của lần chạy (dynamic partition overwrite) "
                    "thay cho append."
                ),
                "why": vi(
                    "Lần chạy lại thay toàn bộ dữ liệu của ngày đó: chạy 1 lần hay 5 lần đều cho "
                    "cùng kết quả, và chỉ đụng tới một partition nên rẻ."
                ),
            },
            {
                "text": vi("Đặt `retries=0` cho task để không bao giờ chạy hai lần."),
                "why": vi(
                    "Mất khả năng tự phục hồi khi lỗi tạm thời (mạng, executor bị thu hồi), và "
                    "lần chạy lại bằng tay vẫn nhân đôi dữ liệu."
                ),
            },
            {
                "text": vi("Chuyển sang `MERGE` theo `ma_don` trên toàn bộ bảng mỗi đêm."),
                "why": vi(
                    "Đúng về kết quả, nhưng quét và gộp cả bảng mỗi đêm rất tốn khi bảng lớn. "
                    "Hợp hơn khi đơn hàng có thể đổi trạng thái ở những ngày sau."
                ),
            },
        ],
        "correct": [1],
        "explain": vi(
            "Nguyên nhân là cách ghi không idempotent: append cộng thêm mỗi lần chạy. Khi mỗi lần "
            "chạy sở hữu trọn một partition, ghi đè partition đó là cách đơn giản và rẻ nhất để "
            "chạy lại an toàn."
        ),
        "tradeoff": vi(
            "Mỗi lần chạy phải tính lại toàn bộ partition, kể cả khi chỉ vài dòng thay đổi."
        ),
        "changes_when": vi(
            "Nếu đơn của ngày cũ còn đến trễ hoặc bị sửa sau đó, cần ghi đè thêm các partition bị "
            "ảnh hưởng, hoặc dùng MERGE theo `ma_don` trong một khoảng lookback vài ngày."
        ),
        "follow_up": vi("Nếu đơn hàng có thể đến trễ tới 3 ngày, bạn đổi thiết kế thế nào?"),
        "spoken": vi(
            "Lỗi nằm ở chỗ ghi append không idempotent nên retry ghi thêm một lần. Tôi đổi sang "
            "ghi đè đúng partition của lần chạy, để chạy lại bao nhiêu lần kết quả vẫn vậy. Cái "
            "giá là phải tính lại cả partition; nếu có dữ liệu trễ thì tôi mở rộng phạm vi ghi đè "
            "hoặc chuyển sang MERGE trong khoảng lookback."
        ),
        "pitfalls": [
            vi(
                "Quên `spark.sql.sources.partitionOverwriteMode=dynamic`: ở chế độ mặc định "
                "(static), `overwrite` xóa mọi partition của bảng chứ không chỉ ngày đang ghi."
            ),
        ],
    },
    {
        "id": "sys-idem-not-idempotent",
        "kind": "multi",
        "node": "pattern:idempotency",
        "level": J,
        "skill": "reliability",
        "minutes": 2,
        "tags": ["pattern:keyed-idempotency", "pattern:merger"],
        "prompt": vi(
            """
Một task có thể bị scheduler chạy lại bất kỳ lúc nào. Những thao tác nào sau đây **sẽ cho kết
quả sai** nếu task chạy hai lần? Chọn tất cả đáp án đúng.
"""
        ),
        "options": [
            {
                "text": vi("`INSERT INTO giao_dich SELECT ... FROM nguon_hom_nay` (không có khóa)."),
                "why": vi("Mỗi lần chạy thêm một bản sao của cùng dữ liệu: đây là append thuần."),
            },
            {
                "text": vi("`MERGE INTO khach_hang USING moi ON ma_kh` (có thì cập nhật, chưa có thì thêm)."),
                "why": vi("Lần chạy thứ hai gặp cùng khóa nên chỉ cập nhật lại cùng giá trị: an toàn."),
            },
            {
                "text": vi("`UPDATE vi_tien SET so_du = so_du + 50000 WHERE ma_kh = 7`."),
                "why": vi(
                    "Cộng dồn phụ thuộc trạng thái trước đó: chạy hai lần là cộng hai lần. Cần ghi "
                    "lại mã giao dịch đã áp dụng (Keyed Idempotency)."
                ),
            },
            {
                "text": vi("Ghi đè partition `ngay = '2026-11-15'` bằng kết quả tính lại."),
                "why": vi("Lần chạy sau thay đúng partition đó bằng cùng kết quả: an toàn."),
            },
            {
                "text": vi("Gửi email \"Đơn hàng đã giao\" cho mỗi đơn có trạng thái `da_giao` hôm nay."),
                "why": vi(
                    "Email đã gửi không thu hồi được: khách nhận hai email. Cần lưu mã đơn đã "
                    "gửi và bỏ qua mã đã có."
                ),
            },
        ],
        "correct": [0, 2, 4],
        "explain": vi(
            "Một thao tác an toàn khi chạy lại nếu kết quả chỉ phụ thuộc dữ liệu đầu vào, không phụ "
            "thuộc việc nó đã chạy bao nhiêu lần. Append, cộng dồn và tác động ra bên ngoài đều "
            "phụ thuộc số lần chạy."
        ),
        "tradeoff": vi(
            "Làm cho cộng dồn hay gửi email an toàn cần lưu thêm một bảng khóa đã xử lý, và phải "
            "kiểm tra bảng đó trong cùng giao dịch với thao tác chính."
        ),
        "pitfalls": [
            vi(
                "Kiểm tra khóa rồi mới ghi ở hai bước tách rời: hai lần chạy song song cùng thấy "
                "\"chưa có\" và cùng ghi."
            ),
        ],
    },
    {
        "id": "sys-idem-rerun-steps",
        "kind": "ordering",
        "node": "pattern:idempotency",
        "level": M,
        "skill": "operations",
        "minutes": 3,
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
        # Steps by index: (before, after) that must hold. 0 and 1 may swap; so may 1 and 2.
        "must": [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5]],
        "why": [
            vi("Biết phạm vi trước thì mới chạy lại đúng và báo đúng người."),
            vi("Nếu DAG vẫn chạy, lần chạy đêm có thể ghi đè giữa chừng bằng logic cũ."),
            vi("Chạy lại hàng loạt với logic chưa kiểm tra chỉ nhân lỗi lên 30 lần."),
            vi("Ghi đè theo partition nên chạy lại không trùng; giới hạn song song để không làm nghẽn warehouse."),
            vi("Đối soát trước khi mở lại, để không ai đọc phải số chưa được kiểm chứng."),
            vi("Mở lại cuối cùng, khi dữ liệu đã đúng."),
        ],
        "explain": vi(
            "Thứ tự cốt lõi: dừng nguồn ghi đè, sửa và kiểm tra logic, chạy lại, đối soát, rồi mới "
            "mở lại. Xác định phạm vi và tạm dừng DAG có thể làm theo thứ tự nào cũng được, miễn là "
            "trước khi chạy lại."
        ),
        "tradeoff": vi(
            "Tạm dừng DAG làm dữ liệu hôm nay đến trễ; đổi lại không có hai luồng ghi chồng lên "
            "nhau trong lúc sửa."
        ),
        "follow_up": vi(
            "Nếu không được dừng DAG (bảng phải có số mỗi sáng), bạn sửa 30 ngày cũ thế nào?"
        ),
    },
    {
        "id": "sys-idem-match-patterns",
        "kind": "matching",
        "node": "pattern:idempotency",
        "level": S,
        "skill": "tradeoff",
        "minutes": 3,
        "tags": [
            "pattern:fast-metadata-cleaner",
            "pattern:merger",
            "pattern:keyed-idempotency",
            "pattern:transactional-writer",
            "pattern:proxy",
        ],
        "prompt": vi("Nối mỗi tình huống với pattern idempotency phù hợp nhất."),
        "pairs": [
            {
                "left": vi("Bảng partition theo ngày rất lớn; lần chạy lại cần xóa ngày cũ thật nhanh trước khi ghi."),
                "right": vi("Fast Metadata Cleaner"),
                "why": vi("Drop/truncate partition chỉ đổi metadata, nhanh hơn nhiều so với DELETE từng dòng."),
            },
            {
                "left": vi("Khách hàng có thể đổi địa chỉ bất kỳ lúc nào; bảng đích phải giữ bản mới nhất theo mã khách."),
                "right": vi("Merger"),
                "why": vi("Thay đổi rải rác theo khóa, không theo ngày: gộp theo khóa là cách đúng."),
            },
            {
                "left": vi("Consumer stream gọi API trừ tiền; cùng một event có thể được giao hai lần."),
                "right": vi("Keyed Idempotency"),
                "why": vi("Không thể ghi đè một lần trừ tiền: lưu mã event đã xử lý và bỏ qua mã đã thấy."),
            },
            {
                "left": vi("Một lần chạy ghi 200 file; người đọc không được thấy khi mới có 120 file."),
                "right": vi("Transactional Writer"),
                "why": vi("Commit một lần cho cả lần chạy (như table format Iceberg/Delta) nên không ai thấy kết quả dở dang."),
            },
            {
                "left": vi("Mỗi lần chạy dựng bảng mới hoàn chỉnh; báo cáo phải chuyển sang bảng mới trong một bước."),
                "right": vi("Proxy"),
                "why": vi("Người đọc đi qua một view hay alias; đổi chỗ nó trỏ tới là chuyển xong, lỗi thì trỏ về bản cũ."),
            },
        ],
        "explain": vi(
            "Chọn pattern theo phạm vi thay đổi: theo partition thì ghi đè hoặc xóa nhanh bằng "
            "metadata; theo khóa thì merge; tác động ra ngoài thì cần khóa; còn nhiều phần phải hiện "
            "cùng lúc thì cần giao dịch hoặc một lớp trỏ."
        ),
        "tradeoff": vi(
            "Transactional Writer và Proxy cần chỗ lưu cho cả bản cũ lẫn bản mới trong lúc chuyển; "
            "Keyed Idempotency cần một kho khóa sống lâu hơn khoảng thời gian event có thể bị giao lại."
        ),
    },
]
