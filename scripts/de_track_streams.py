"""The Data Engineer track's streaming problems (spec 066, phase 2), in English and Vietnamese.

A streaming problem is made deterministic so a server can grade it: the input arrives as a
list of micro-batches in arrival order, and the learner's function returns what the job's
output table holds after each batch. Written for Chalkline from the owner's crawl of common
interview ideas: own wording, own names, own data.

    STREAM(id, level, topic, title, prompt, function, cases, first, hints, explain)

`function` is the reference answer; its `def` line is the learner's starter. `cases` are the
argument lists, the first three shown; `first` is the output the first case must give (the
build checks the reference against it). Times are "HH:MM" (or "HH:MM:SS") on one day unless a
date is given; output rows are lists, sorted as the prompt says.
"""

STREAMS: list[dict] = []
J, M, S = "Junior", "Middle", "Senior"

TIME_HELP = (
    "Times are \"HH:MM\" strings on one day; `int(t[:2]) * 60 + int(t[3:5])` gives minutes.",
    "Thời gian là chuỗi \"HH:MM\" trong cùng một ngày; `int(t[:2]) * 60 + int(t[3:5])` cho ra "
    "số phút.",
)


def STREAM(id, level, topic, title, prompt, function, cases, first, hints, explain):
    STREAMS.append(
        {
            "id": id,
            "kind": "streaming",
            "level": level,
            "topic": topic,
            "title": title,
            "prompt": prompt,
            "function": function,
            "cases": cases,
            "first": first,
            "hints": hints,
            "explain": explain,
        }
    )


# ---------------------------------------------------------------------------------- Junior

STREAM(
    "de-stream-event-day", J, "Event time",
    ("Count by the day it happened", "Đếm theo ngày sự kiện xảy ra"),
    (
        "Parcel scans arrive in micro-batches, some of them late. Each row is "
        "`[event_id, event_at]`, where `event_at` is an ISO time such as \"2026-01-11T23:59Z\".\n\n"
        "Count scans by the **day they happened** (the date part of `event_at`), not by the batch "
        "that delivered them. Return, for each batch, the whole count table after that batch: "
        "`[[day, count], ...]` sorted by day. Every row counts; there is no deduplication.",
        "Các lượt quét kiện hàng đến theo từng micro-batch, có lượt đến trễ. Mỗi dòng là "
        "`[event_id, event_at]`, trong đó `event_at` là thời điểm ISO như \"2026-01-11T23:59Z\".\n\n"
        "Đếm số lượt quét theo **ngày chúng xảy ra** (phần ngày của `event_at`), không theo batch "
        "đã mang chúng tới. Với mỗi batch, trả về toàn bộ bảng đếm sau batch đó: "
        "`[[day, count], ...]` sắp theo ngày. Dòng nào cũng được đếm; không loại trùng.",
    ),
    '''
def count_by_event_day(batches: list[list[list[str]]]) -> list[list[list]]:
    counts: dict[str, int] = {}
    out = []
    for batch in batches:
        for _event_id, event_at in batch:
            day = event_at[:10]
            counts[day] = counts.get(day, 0) + 1
        out.append([[day, counts[day]] for day in sorted(counts)])
    return out
''',
    [
        [[[["p1", "2026-01-11T23:59Z"], ["p2", "2026-01-12T00:01Z"]], [["p3", "2026-01-11T23:58Z"]]]],
        [[[["a", "2026-03-01T10:00Z"]], [], [["b", "2026-03-01T12:00Z"]]]],
        [[[["a", "2026-03-02T08:00Z"], ["b", "2026-02-28T23:59Z"]], [["c", "2026-03-01T00:00Z"]]]],
        [[[]]],
        [[[["x", "2026-05-01T00:00Z"], ["x", "2026-05-01T00:00Z"]], [["y", "2026-04-30T23:59Z"]]]],
        [[[["a", "2025-12-31T23:59Z"]], [["b", "2026-01-01T00:00Z"], ["c", "2025-12-31T00:00Z"]]]],
    ],
    [[["2026-01-11", 1], ["2026-01-12", 1]], [["2026-01-11", 2], ["2026-01-12", 1]]],
    (
        ["The day comes from the event itself: `event_at[:10]`.", "Keep one running count per day across batches."],
        ["Ngày lấy từ chính sự kiện: `event_at[:10]`.", "Giữ một bộ đếm cho mỗi ngày, tích lũy qua các batch."],
    ),
    (
        "A late scan still belongs to the day it happened, so it updates an earlier day's count. "
        "Counting by arrival would move it to the wrong day.",
        "Lượt quét đến trễ vẫn thuộc về ngày nó xảy ra, nên nó cập nhật số đếm của ngày trước đó. "
        "Đếm theo lúc đến sẽ xếp nó vào nhầm ngày.",
    ),
)

STREAM(
    "de-stream-tumbling", J, "Windowing",
    ("Five-minute tumbling windows", "Cửa sổ trượt rời năm phút"),
    (
        "Each row is `[event_id, event_at, value]` with `event_at` as \"HH:MM:SS\". Sum the values "
        "in five-minute tumbling windows anchored at midnight: a window covers `[start, start + "
        "5 min)`, so 10:04:59 belongs to 10:00 and 10:05:00 to 10:05.\n\n"
        "Return, after each batch, every window seen so far: `[[start, end, total], ...]` with "
        "start and end as \"HH:MM\", sorted by start. Windows never close here.",
        "Mỗi dòng là `[event_id, event_at, value]` với `event_at` dạng \"HH:MM:SS\". Cộng giá trị "
        "theo các cửa sổ năm phút không chồng nhau, tính từ nửa đêm: một cửa sổ là `[start, "
        "start + 5 phút)`, nên 10:04:59 thuộc 10:00 còn 10:05:00 thuộc 10:05.\n\n"
        "Sau mỗi batch, trả về mọi cửa sổ đã thấy: `[[start, end, total], ...]` với start và end "
        "dạng \"HH:MM\", sắp theo start. Ở bài này cửa sổ không bao giờ đóng.",
    ),
    '''
def tumbling_totals(batches: list[list[list]]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    sums: dict[int, int] = {}
    out = []
    for batch in batches:
        for _event_id, event_at, value in batch:
            start = minutes(event_at) // 5 * 5
            sums[start] = sums.get(start, 0) + value
        out.append([[clock(s), clock(s + 5), sums[s]] for s in sorted(sums)])
    return out
''',
    [
        [[[["s1", "10:04:59", 2], ["s2", "10:05:00", 7]], [["s3", "10:00:00", 3]]]],
        [[[["a", "09:59:59", 1], ["b", "10:00:00", 1]]]],
        [[[["a", "10:14:00", 5]], [["b", "10:10:30", -2], ["c", "10:15:00", 4]]]],
        [[[], []]],
        [[[["a", "00:00:00", 3]], [["b", "00:04:59", 4], ["c", "23:54:59", 1]]]],
        [[[["a", "12:00:00", 0], ["b", "12:01:00", 0]]]],
    ],
    [[["10:00", "10:05", 2], ["10:05", "10:10", 7]], [["10:00", "10:05", 5], ["10:05", "10:10", 7]]],
    (
        ["The window's start is the minute of day rounded down to a multiple of 5.", "Seconds never move a row into the next window; only the minute counts."],
        ["Điểm bắt đầu cửa sổ là số phút trong ngày làm tròn xuống bội của 5.", "Giây không bao giờ đẩy một dòng sang cửa sổ sau; chỉ phút mới quyết định."],
    ),
    (
        "Half-open windows give every instant exactly one window. A late row (s3) simply adds to the "
        "window it belongs to, because nothing has closed it.",
        "Cửa sổ nửa mở cho mỗi thời điểm đúng một cửa sổ. Dòng đến trễ (s3) chỉ cộng vào cửa sổ của "
        "nó, vì chưa có gì đóng cửa sổ đó lại.",
    ),
)

STREAM(
    "de-stream-sliding", J, "Windowing",
    ("Sliding windows: one row, two windows", "Cửa sổ trượt: một dòng, hai cửa sổ"),
    (
        "Each row is `[event_id, event_at, value]` with `event_at` as \"HH:MM\". Windows are ten "
        "minutes long and start every five minutes from midnight: `[00:00, 00:10)`, `[00:05, "
        "00:15)`, and so on. A row adds its value to **every** window that contains it.\n\n"
        "Return, after each batch, `[[start, total], ...]` for every window that has received a "
        "row, sorted by start (\"HH:MM\").",
        "Mỗi dòng là `[event_id, event_at, value]` với `event_at` dạng \"HH:MM\". Cửa sổ dài mười "
        "phút và cứ năm phút lại bắt đầu một cửa sổ mới, tính từ nửa đêm: `[00:00, 00:10)`, "
        "`[00:05, 00:15)`, v.v. Một dòng cộng giá trị vào **mọi** cửa sổ chứa nó.\n\n"
        "Sau mỗi batch, trả về `[[start, total], ...]` cho mọi cửa sổ đã nhận ít nhất một dòng, sắp "
        "theo start (\"HH:MM\").",
    ),
    '''
def sliding_totals(batches: list[list[list]]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    sums: dict[int, int] = {}
    out = []
    for batch in batches:
        for _event_id, event_at, value in batch:
            t = minutes(event_at)
            last = t // 5 * 5
            for start in (last - 5, last):
                if start >= 0 and start <= t < start + 10:
                    sums[start] = sums.get(start, 0) + value
        out.append([[clock(s), sums[s]] for s in sorted(sums)])
    return out
''',
    [
        [[[["r1", "10:07", 4]], [["r2", "10:10", 6]]]],
        [[[["a", "00:02", 3]]]],
        [[[["a", "10:05", 1], ["b", "10:09", 2]], [["c", "10:14", 5]]]],
        [[[]]],
        [[[["a", "00:00", 1]], [["b", "00:05", 1], ["c", "00:10", 1]]]],
        [[[["a", "23:58", 2], ["b", "23:50", 3]]]],
    ],
    [[["10:00", 4], ["10:05", 4]], [["10:00", 4], ["10:05", 10], ["10:10", 6]]],
    (
        ["A time t is in the window starting at s when s <= t < s + 10.", "Only two starts can qualify: t rounded down to a multiple of 5, and five minutes before that (if not before midnight)."],
        ["Thời điểm t nằm trong cửa sổ bắt đầu ở s khi s <= t < s + 10.", "Chỉ có hai điểm bắt đầu thỏa: t làm tròn xuống bội của 5, và năm phút trước đó (nếu không trước nửa đêm)."],
    ),
    (
        "With a slide smaller than the window, windows overlap and one row is counted in several of "
        "them. That is why a sliding total is not the same as a tumbling one.",
        "Khi bước trượt nhỏ hơn độ dài cửa sổ, các cửa sổ chồng lên nhau và một dòng được tính ở "
        "nhiều cửa sổ. Vì vậy tổng theo cửa sổ trượt khác với tổng theo cửa sổ rời.",
    ),
)

STREAM(
    "de-stream-first-wins", J, "Deduplication",
    ("The first copy wins", "Bản đầu tiên được giữ"),
    (
        "A producer retries, so the same `event_id` can arrive again, even with a different value. "
        "Each row is `[event_id, event_at, value]`. Keep the **first** row that arrived for each "
        "id and ignore every later one, in this batch or any later batch.\n\n"
        "Return, after each batch, `[[event_id, value], ...]` sorted by event_id.",
        "Bên gửi có retry, nên cùng một `event_id` có thể đến lại, thậm chí với giá trị khác. Mỗi "
        "dòng là `[event_id, event_at, value]`. Giữ dòng **đầu tiên** đến của mỗi id và bỏ qua mọi "
        "dòng sau, dù trong cùng batch hay ở batch sau.\n\n"
        "Sau mỗi batch, trả về `[[event_id, value], ...]` sắp theo event_id.",
    ),
    '''
def first_copy_wins(batches: list[list[list]]) -> list[list[list]]:
    kept: dict[str, int] = {}
    out = []
    for batch in batches:
        for event_id, _event_at, value in batch:
            if event_id not in kept:
                kept[event_id] = value
        out.append([[e, kept[e]] for e in sorted(kept)])
    return out
''',
    [
        [[[["n1", "10:01", 8], ["n1", "10:01", 80]], [["n2", "10:02", 5], ["n1", "10:01", 8]]]],
        [[[["a", "10:00", 1]], [["a", "10:00", 2]], [["a", "10:00", 3]]]],
        [[[["b", "10:00", 2], ["a", "10:01", 1]]]],
        [[[], [["z", "11:00", 0]]]],
        [[[["k", "09:00", 5], ["k", "09:30", 6], ["j", "09:00", 7]]]],
    ],
    [[["n1", 8]], [["n1", 8], ["n2", 5]]],
    (
        ["Remember every id you have accepted; check before you accept.", "The state lives across batches, not only within one."],
        ["Ghi nhớ mọi id đã nhận; kiểm tra trước khi nhận.", "State tồn tại xuyên suốt các batch, không chỉ trong một batch."],
    ),
    (
        "A stable event id is what makes retries harmless. Here the state never forgets, which is "
        "fine for a small exercise; real jobs bound it with a time-to-live.",
        "Event id ổn định là thứ giúp retry vô hại. Ở đây state không bao giờ quên, ổn cho bài tập "
        "nhỏ; job thật sẽ giới hạn nó bằng thời hạn sống (TTL).",
    ),
)

STREAM(
    "de-stream-running-count", J, "Stateful aggregation",
    ("A count that carries over", "Bộ đếm được mang sang batch sau"),
    (
        "Each row is `[event_id, route_id, event_at]`. Count pings per route. Every batch adds to "
        "the counts so far; it never replaces them.\n\n"
        "Return, after each batch, `[[route_id, count], ...]` sorted by route_id.",
        "Mỗi dòng là `[event_id, route_id, event_at]`. Đếm số ping theo từng tuyến. Mỗi batch cộng "
        "thêm vào số đếm hiện có, không bao giờ thay thế chúng.\n\n"
        "Sau mỗi batch, trả về `[[route_id, count], ...]` sắp theo route_id.",
    ),
    '''
def route_counts(batches: list[list[list[str]]]) -> list[list[list]]:
    counts: dict[str, int] = {}
    out = []
    for batch in batches:
        for _event_id, route_id, _event_at in batch:
            counts[route_id] = counts.get(route_id, 0) + 1
        out.append([[r, counts[r]] for r in sorted(counts)])
    return out
''',
    [
        [[[["x1", "R", "10:01"], ["x2", "R", "10:02"]], [["x3", "S", "10:03"], ["x4", "R", "10:04"]]]],
        [[[], [["a", "Q", "10:00"]]]],
        [[[["a", "B", "10:00"], ["b", "A", "10:00"]]]],
        [[[]]],
        [[[["a", "R", "10:00"]], [], [["b", "R", "10:01"]]]],
    ],
    [[["R", 2]], [["R", 3], ["S", 1]]],
    (
        ["Keep the dictionary outside the batch loop.", "An empty batch still returns the table as it is."],
        ["Đặt dictionary bên ngoài vòng lặp batch.", "Batch rỗng vẫn trả về bảng như hiện có."],
    ),
    (
        "A streaming aggregation keeps state between micro-batches; resetting it per batch would "
        "report only the latest batch's counts.",
        "Phép gộp streaming giữ state giữa các micro-batch; đặt lại state mỗi batch sẽ chỉ báo số "
        "đếm của batch mới nhất.",
    ),
)

STREAM(
    "de-stream-lookup-enrich", J, "Stream-table joins",
    ("Enriching with a fixed lookup", "Bổ sung thông tin từ bảng tra cố định"),
    (
        "`depots` maps depot_id to region and never changes. Each scan row is `[event_id, "
        "depot_id, event_at]`. Attach each scan's region; a scan whose depot is unknown keeps "
        "`None` (a left join, not an inner one).\n\n"
        "Return, after each batch, every scan so far as `[[event_id, region], ...]` sorted by "
        "event_id.",
        "`depots` ánh xạ depot_id sang vùng và không bao giờ thay đổi. Mỗi dòng quét là "
        "`[event_id, depot_id, event_at]`. Gắn vùng cho từng lượt quét; lượt quét có kho không xác "
        "định thì giữ `None` (left join, không phải inner join).\n\n"
        "Sau mỗi batch, trả về mọi lượt quét đến lúc đó dạng `[[event_id, region], ...]` sắp theo "
        "event_id.",
    ),
    '''
def enrich_scans(depots: dict[str, str], batches: list[list[list[str]]]) -> list[list[list]]:
    seen: dict[str, str | None] = {}
    out = []
    for batch in batches:
        for event_id, depot_id, _event_at in batch:
            seen[event_id] = depots.get(depot_id)
        out.append([[e, seen[e]] for e in sorted(seen)])
    return out
''',
    [
        [{"d1": "North"}, [[["a", "d1", "10:01"], ["b", "d9", "10:02"]], [["c", "d1", "10:03"]]]],
        [{}, [[["a", "d1", "10:00"]]]],
        [{"d1": "North", "d2": "South"}, [[["b", "d2", "10:00"]], [["a", "d1", "10:01"]]]],
        [{"d1": "North"}, [[]]],
        [{"d1": "East"}, [[["z", "d1", "09:00"], ["y", "d3", "09:01"]], [], [["x", "d1", "09:02"]]]],
    ],
    [[["a", "North"], ["b", None]], [["a", "North"], ["b", None], ["c", "North"]]],
    (
        ["`dict.get` returns None for a missing key.", "The output is every scan so far, not only the new ones."],
        ["`dict.get` trả về None khi không có khóa.", "Kết quả là mọi lượt quét đến lúc đó, không chỉ lượt mới."],
    ),
    (
        "An inner join would silently drop scans from unknown depots; keeping them with a missing "
        "region makes the gap visible so it can be fixed upstream.",
        "Inner join sẽ âm thầm bỏ các lượt quét của kho không xác định; giữ chúng với vùng trống "
        "làm lộ ra chỗ thiếu để sửa ở phía nguồn.",
    ),
)

STREAM(
    "de-stream-processing-time", J, "Processing time",
    ("Windows by processing time", "Cửa sổ theo thời điểm xử lý"),
    (
        "Each row is `[event_id, event_at, processed_at]` (both \"HH:MM\"). Count rows in five-minute "
        "windows by **processed_at**, anchored at midnight, ignoring event_at.\n\n"
        "Return, after each batch, `[[window_start, count], ...]` sorted by window_start "
        "(\"HH:MM\"). (Compare with event-time windows: a replay would land in different windows "
        "here.)",
        "Mỗi dòng là `[event_id, event_at, processed_at]` (đều dạng \"HH:MM\"). Đếm số dòng theo "
        "cửa sổ năm phút của **processed_at**, tính từ nửa đêm, bỏ qua event_at.\n\n"
        "Sau mỗi batch, trả về `[[window_start, count], ...]` sắp theo window_start (\"HH:MM\"). "
        "(So với cửa sổ theo event time: chạy lại dữ liệu sẽ rơi vào cửa sổ khác ở đây.)",
    ),
    '''
def processing_time_counts(batches: list[list[list[str]]]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    counts: dict[int, int] = {}
    out = []
    for batch in batches:
        for _event_id, _event_at, processed_at in batch:
            start = minutes(processed_at) // 5 * 5
            counts[start] = counts.get(start, 0) + 1
        out.append([[clock(s), counts[s]] for s in sorted(counts)])
    return out
''',
    [
        [[[["a", "10:01", "10:06"], ["b", "10:06", "10:06"]], [["c", "10:02", "10:11"]]]],
        [[[["a", "09:00", "10:04"]]]],
        [[[["a", "10:00", "10:00"]], [["a", "10:00", "10:20"]]]],
        [[[]]],
        [[[["a", "23:59", "00:01"], ["b", "00:00", "00:04"]]]],
    ],
    [[["10:05", 2]], [["10:05", 2], ["10:10", 1]]],
    (
        ["Use processed_at for the window; event_at plays no part.", "The window start is the minute rounded down to a multiple of 5."],
        ["Dùng processed_at để chọn cửa sổ; event_at không tham gia.", "Điểm bắt đầu cửa sổ là phút làm tròn xuống bội của 5."],
    ),
    (
        "Processing-time results depend on when the job ran: the same event replayed later counts "
        "in a later window. Event time gives the same answer however often you replay.",
        "Kết quả theo processing time phụ thuộc lúc job chạy: cùng một sự kiện chạy lại sau sẽ được "
        "đếm ở cửa sổ muộn hơn. Event time cho cùng một kết quả dù chạy lại bao nhiêu lần.",
    ),
)

STREAM(
    "de-stream-apply-cdc", J, "CDC",
    ("Applying inserts, updates and deletes", "Áp dụng insert, update và delete"),
    (
        "Each change is `[entity_id, op, label]`, where op is \"I\" (insert), \"U\" (update) or "
        "\"D\" (delete; its label is `None`). Each I or U carries the full new label. Apply changes "
        "in arrival order to a target that starts empty.\n\n"
        "Return, after each batch, the target as `[[entity_id, label], ...]` sorted by entity_id.",
        "Mỗi thay đổi là `[entity_id, op, label]`, với op là \"I\" (insert), \"U\" (update) hoặc "
        "\"D\" (delete; label là `None`). Mỗi I hoặc U mang nhãn mới đầy đủ. Áp dụng thay đổi theo "
        "thứ tự đến vào một bảng đích ban đầu rỗng.\n\n"
        "Sau mỗi batch, trả về bảng đích dạng `[[entity_id, label], ...]` sắp theo entity_id.",
    ),
    '''
def apply_changes(batches: list[list[list]]) -> list[list[list]]:
    target: dict[str, str] = {}
    out = []
    for batch in batches:
        for entity_id, op, label in batch:
            if op == "D":
                target.pop(entity_id, None)
            else:
                target[entity_id] = label
        out.append([[e, target[e]] for e in sorted(target)])
    return out
''',
    [
        [[[["v1", "I", "blue"], ["v2", "I", "green"]], [["v1", "U", "red"], ["v2", "D", None]]]],
        [[[["a", "I", "x"], ["a", "D", None], ["a", "I", "y"]]]],
        [[[["a", "D", None]], [["b", "I", "z"]]]],
        [[[]]],
        [[[["a", "I", "1"]], [["a", "U", "2"]], [["a", "U", "3"], ["b", "I", "4"]]]],
    ],
    [[["v1", "blue"], ["v2", "green"]], [["v1", "red"]]],
    (
        ["A delete removes the key; deleting a missing key is not an error.", "Order matters: apply each change in the order it arrived."],
        ["Delete xóa khóa; xóa một khóa không tồn tại không phải lỗi.", "Thứ tự quan trọng: áp dụng từng thay đổi theo thứ tự đến."],
    ),
    (
        "Full images make updates simple: the latest change for a key is its state. Deletes must "
        "remove the row, or the target keeps entities the source no longer has.",
        "Ảnh đầy đủ làm update đơn giản: thay đổi mới nhất của một khóa chính là trạng thái của nó. "
        "Delete phải xóa dòng, nếu không bảng đích giữ những thực thể mà nguồn không còn.",
    ),
)

STREAM(
    "de-stream-update-mode", J, "Output modes",
    ("Only the rows that changed", "Chỉ những dòng đã thay đổi"),
    (
        "Each row is `[event_id, lane, event_at]`. Keep a running count per lane, but after each "
        "batch return **only the lanes this batch touched**, with their new totals (update output "
        "mode): `[[lane, count], ...]` sorted by lane. A batch with no rows returns `[]`.",
        "Mỗi dòng là `[event_id, lane, event_at]`. Giữ số đếm tích lũy cho từng làn, nhưng sau mỗi "
        "batch chỉ trả về **những làn mà batch đó chạm tới**, với tổng mới của chúng (output mode "
        "update): `[[lane, count], ...]` sắp theo lane. Batch không có dòng nào trả về `[]`.",
    ),
    '''
def changed_lanes(batches: list[list[list[str]]]) -> list[list[list]]:
    counts: dict[str, int] = {}
    out = []
    for batch in batches:
        touched = set()
        for _event_id, lane, _event_at in batch:
            counts[lane] = counts.get(lane, 0) + 1
            touched.add(lane)
        out.append([[lane, counts[lane]] for lane in sorted(touched)])
    return out
''',
    [
        [[[["a", "L1", "10:01"], ["b", "L2", "10:01"]], [["c", "L1", "10:02"]]]],
        [[[], [["a", "L3", "10:00"]], []]],
        [[[["a", "L1", "10:00"], ["b", "L1", "10:01"]]]],
        [[[["a", "Z", "09:00"]], [["b", "A", "09:00"], ["c", "Z", "09:01"]]]],
    ],
    [[["L1", 1], ["L2", 1]], [["L1", 2]]],
    (
        ["The totals are cumulative; the list of lanes is per batch.", "Collect the lanes a batch touched in a set."],
        ["Tổng là tích lũy; danh sách làn thì tính theo từng batch.", "Gom các làn mà batch chạm tới vào một set."],
    ),
    (
        "Update mode sends only changed keys; a consumer rebuilds the full table by upserting them. "
        "Complete mode would resend every key each time.",
        "Update mode chỉ gửi các khóa thay đổi; bên nhận dựng lại cả bảng bằng cách upsert chúng. "
        "Complete mode sẽ gửi lại mọi khóa mỗi lần.",
    ),
)

STREAM(
    "de-stream-offset-replay", J, "Replay",
    ("Skipping replayed offsets", "Bỏ qua offset đã xử lý"),
    (
        "After a restart a source resends records. Each row is `[partition, offset, event_id]`. "
        "Per partition, apply a record only if its offset is **greater** than the largest offset "
        "already applied for that partition; offsets of different partitions are unrelated.\n\n"
        "Return, after each batch, the applied event ids so far, sorted: `[event_id, ...]`.",
        "Sau khi khởi động lại, nguồn gửi lại các bản ghi. Mỗi dòng là `[partition, offset, "
        "event_id]`. Với mỗi partition, chỉ áp dụng bản ghi nếu offset **lớn hơn** offset lớn nhất "
        "đã áp dụng của partition đó; offset của các partition khác nhau không liên quan nhau.\n\n"
        "Sau mỗi batch, trả về các event id đã áp dụng, sắp xếp: `[event_id, ...]`.",
    ),
    '''
def skip_replayed(batches: list[list[list]]) -> list[list[str]]:
    applied: dict[int, int] = {}
    accepted: list[str] = []
    out = []
    for batch in batches:
        for partition, offset, event_id in batch:
            if offset > applied.get(partition, -1):
                applied[partition] = offset
                accepted.append(event_id)
        out.append(sorted(accepted))
    return out
''',
    [
        [[[[0, 0, "a"], [1, 0, "b"]], [[0, 0, "a"], [0, 1, "c"]]]],
        [[[[0, 5, "x"]], [[0, 5, "x"], [0, 4, "w"], [0, 6, "y"]]]],
        [[[[2, 0, "a"], [3, 0, "b"]]]],
        [[[]]],
        [[[[0, 0, "m"], [0, 1, "n"]], [[1, 0, "o"], [0, 1, "n"], [1, 0, "o"], [0, 0, "m"]]]],
    ],
    [["a", "b"], ["a", "b", "c"]],
    (
        ["Keep the highest applied offset per partition, starting below 0.", "A replay has an offset you already passed."],
        ["Giữ offset lớn nhất đã áp dụng cho mỗi partition, bắt đầu dưới 0.", "Bản gửi lại có offset bạn đã đi qua."],
    ),
    (
        "Offsets are only comparable inside one partition, so progress is kept per partition. A "
        "record at or below that progress was already applied.",
        "Offset chỉ so sánh được trong một partition, nên tiến độ được giữ riêng cho từng partition. "
        "Bản ghi có offset không vượt quá tiến độ đó là đã được áp dụng.",
    ),
)


# ---------------------------------------------------------------------------------- Middle

STREAM(
    "de-stream-watermark-admit", M, "Watermarks",
    ("A watermark from the previous batch", "Watermark của batch trước"),
    (
        "Each row is `[event_id, event_at]` (\"HH:MM\"). The watermark W starts unset. For each "
        "batch: accept a row only if W is unset or `event_at > W`, using the W the batch started "
        "with; then, after the batch, set W to (the latest accepted event_at so far) minus 2 "
        "minutes.\n\n"
        "Return, after each batch, all accepted event ids so far, sorted: `[event_id, ...]`.",
        "Mỗi dòng là `[event_id, event_at]` (\"HH:MM\"). Watermark W ban đầu chưa có. Với mỗi "
        "batch: chỉ nhận dòng nếu W chưa có hoặc `event_at > W`, dùng W lúc batch bắt đầu; sau "
        "batch, đặt W bằng (event_at lớn nhất đã nhận đến lúc đó) trừ 2 phút.\n\n"
        "Sau mỗi batch, trả về mọi event id đã nhận, sắp xếp: `[event_id, ...]`.",
    ),
    '''
def admit_by_watermark(batches: list[list[list[str]]]) -> list[list[str]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    watermark = None
    latest = None
    accepted: list[str] = []
    out = []
    for batch in batches:
        for event_id, event_at in batch:
            t = minutes(event_at)
            if watermark is None or t > watermark:
                accepted.append(event_id)
                latest = t if latest is None else max(latest, t)
        if latest is not None:
            watermark = latest - 2
        out.append(sorted(accepted))
    return out
''',
    [
        [[[["a", "10:04"], ["b", "10:08"]], [["c", "10:05"], ["d", "10:06"], ["e", "10:12"]], [["f", "10:09"]]]],
        [[[["a", "10:00"]], [["b", "09:58"], ["c", "09:59"]]]],
        [[[], [["a", "08:00"]], [["b", "07:59"]]]],
        [[[["a", "10:10"], ["b", "10:00"]], [["c", "10:08"], ["d", "10:09"]]]],
        [[[["z", "12:00"]], [["y", "11:58"]], [["x", "11:59"]]]],
    ],
    [["a", "b"], ["a", "b", "e"], ["a", "b", "e"]],
    (
        ["Use the watermark the batch started with for every row of that batch.", "A row at exactly the watermark is not later than it, so it is dropped."],
        ["Dùng watermark lúc batch bắt đầu cho mọi dòng của batch đó.", "Dòng đúng bằng watermark không muộn hơn nó, nên bị bỏ."],
    ),
    (
        "Advancing the watermark only between batches makes the result independent of row order "
        "inside a batch. This exact cutoff is this exercise's policy; engines differ in how strictly "
        "they drop late rows.",
        "Chỉ dịch watermark giữa các batch làm kết quả không phụ thuộc thứ tự dòng trong batch. "
        "Ngưỡng chính xác này là quy ước của bài; các engine khác nhau ở mức độ chặt khi bỏ dòng trễ.",
    ),
)

STREAM(
    "de-stream-finalized-windows", M, "Window finalization",
    ("Emit a window once it is final", "Chỉ phát cửa sổ khi đã chốt"),
    (
        "Each batch is `{\"rows\": [[event_id, event_at, value], ...], \"watermark\": \"HH:MM\"}`. Sum "
        "values in five-minute windows `[start, start + 5)`. A row for a window that is already "
        "closed is discarded. After a batch's rows, close every open window whose end is at or "
        "before the batch's watermark; a closed window's total is final.\n\n"
        "Return, after each batch, all final windows so far: `[[start, total], ...]` sorted by "
        "start (\"HH:MM\"). Open windows are not shown (append mode).",
        "Mỗi batch là `{\"rows\": [[event_id, event_at, value], ...], \"watermark\": \"HH:MM\"}`. Cộng "
        "giá trị theo cửa sổ năm phút `[start, start + 5)`. Dòng thuộc cửa sổ đã đóng thì bị bỏ. Sau "
        "các dòng của batch, đóng mọi cửa sổ đang mở có điểm kết thúc không muộn hơn watermark của "
        "batch; tổng của cửa sổ đã đóng là kết quả cuối.\n\n"
        "Sau mỗi batch, trả về mọi cửa sổ đã chốt: `[[start, total], ...]` sắp theo start "
        "(\"HH:MM\"). Cửa sổ đang mở không hiện ra (append mode).",
    ),
    '''
def finalized_windows(batches: list[dict]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    open_sums: dict[int, int] = {}
    final: dict[int, int] = {}
    out = []
    for batch in batches:
        for _event_id, event_at, value in batch["rows"]:
            start = minutes(event_at) // 5 * 5
            if start in final:
                continue
            open_sums[start] = open_sums.get(start, 0) + value
        watermark = minutes(batch["watermark"])
        for start in sorted(open_sums):
            if start + 5 <= watermark:
                final[start] = open_sums.pop(start)
        out.append([[clock(s), final[s]] for s in sorted(final)])
    return out
''',
    [
        [[{"rows": [["a", "10:01", 4], ["b", "10:04", 6]], "watermark": "10:04"}, {"rows": [["c", "10:03", 2]], "watermark": "10:05"}, {"rows": [["d", "10:02", 9]], "watermark": "10:10"}]],
        [[{"rows": [["a", "10:00", 1], ["b", "10:06", 2]], "watermark": "10:20"}]],
        [[{"rows": [["a", "10:07", 3]], "watermark": "10:09"}, {"rows": [["b", "10:08", 4]], "watermark": "10:10"}]],
        [[{"rows": [], "watermark": "10:00"}]],
        [[{"rows": [["a", "09:59", 5]], "watermark": "10:00"}, {"rows": [["b", "09:56", 1], ["c", "10:01", 1]], "watermark": "10:04"}, {"rows": [], "watermark": "10:05"}]],
    ],
    [[], [["10:00", 12]], [["10:00", 12]]],
    (
        ["Keep open sums and final totals apart.", "Close a window when start + 5 <= watermark, after the batch's rows."],
        ["Giữ riêng tổng đang mở và tổng đã chốt.", "Đóng cửa sổ khi start + 5 <= watermark, sau các dòng của batch."],
    ),
    (
        "Append mode only emits results that will never change, so a window waits for the "
        "watermark. A row that arrives after its window closed cannot change the published total.",
        "Append mode chỉ phát kết quả không bao giờ thay đổi, nên cửa sổ phải đợi watermark. Dòng "
        "đến sau khi cửa sổ đã đóng không thể làm thay đổi tổng đã phát.",
    ),
)

STREAM(
    "de-stream-session-merge", M, "Sessions",
    ("A late event joins two sessions", "Sự kiện trễ nối hai phiên"),
    (
        "Each row is `[event_id, user_id, event_at]` (\"HH:MM\"). Every event opens an interval "
        "`[event_at, event_at + 5 min)`. A user's sessions are their intervals merged where they "
        "overlap **or touch**; a session counts its events.\n\n"
        "Return, after each batch, `[[user_id, start, end, count], ...]` sorted by user_id, then "
        "start (times as \"HH:MM\").",
        "Mỗi dòng là `[event_id, user_id, event_at]` (\"HH:MM\"). Mỗi sự kiện mở một khoảng "
        "`[event_at, event_at + 5 phút)`. Các phiên của một người dùng là các khoảng của họ được "
        "gộp khi chồng lên nhau **hoặc chạm nhau**; mỗi phiên đếm số sự kiện của nó.\n\n"
        "Sau mỗi batch, trả về `[[user_id, start, end, count], ...]` sắp theo user_id rồi start "
        "(thời gian dạng \"HH:MM\").",
    ),
    '''
def sessions(batches: list[list[list[str]]]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    times: dict[str, list[int]] = {}
    out = []
    for batch in batches:
        for _event_id, user, event_at in batch:
            times.setdefault(user, []).append(minutes(event_at))
        table = []
        for user in sorted(times):
            merged: list[list[int]] = []
            for t in sorted(times[user]):
                if merged and t <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], t + 5)
                    merged[-1][2] += 1
                else:
                    merged.append([t, t + 5, 1])
            table += [[user, clock(s), clock(e), n] for s, e, n in merged]
        out.append(table)
    return out
''',
    [
        [[[["a", "u", "10:00"], ["b", "u", "10:08"]], [["c", "u", "10:04"]]]],
        [[[["a", "u", "10:00"], ["b", "u", "10:05"]]]],
        [[[["a", "v", "10:00"], ["b", "u", "10:00"]], [["c", "v", "10:20"]]]],
        [[[]]],
        [[[["a", "u", "10:00"], ["b", "u", "10:06"]], [["c", "u", "10:02"], ["d", "w", "09:00"]]]],
        [[[["a", "u", "10:00"], ["b", "u", "10:00"]]]],
    ],
    [[["u", "10:00", "10:05", 1], ["u", "10:08", "10:13", 1]], [["u", "10:00", "10:13", 3]]],
    (
        ["Keep every event time per user and rebuild the sessions after each batch.", "Sorted by time, an interval joins the last session when it starts at or before that session's end."],
        ["Giữ mọi thời điểm sự kiện của từng người và dựng lại các phiên sau mỗi batch.", "Khi đã sắp theo thời gian, một khoảng nhập vào phiên cuối nếu nó bắt đầu không muộn hơn điểm kết thúc của phiên đó."],
    ),
    (
        "Sessions are not fixed windows: a late event in the gap can merge two sessions that "
        "were reported apart, so session results must be allowed to change until they close.",
        "Phiên không phải cửa sổ cố định: một sự kiện trễ rơi vào khoảng trống có thể gộp hai phiên "
        "đã được báo riêng, nên kết quả theo phiên phải được phép thay đổi cho tới khi đóng.",
    ),
)

STREAM(
    "de-stream-ttl-dedupe", M, "Deduplication",
    ("Dedupe state that expires", "State loại trùng có hạn sống"),
    (
        "Each batch is `{\"rows\": [[event_id, event_at], ...], \"watermark\": \"HH:MM\"}`. Accept a "
        "row if its id is not in the dedupe state, and store the id with its event_at. After a "
        "batch's rows, forget every stored id whose `event_at + 5 min <= watermark`. A forgotten id "
        "that comes back is accepted again.\n\n"
        "Return, after each batch, `[[event_id, times_accepted], ...]` sorted by event_id.",
        "Mỗi batch là `{\"rows\": [[event_id, event_at], ...], \"watermark\": \"HH:MM\"}`. Nhận một "
        "dòng nếu id của nó chưa có trong state loại trùng, và lưu id cùng event_at. Sau các dòng "
        "của batch, quên mọi id đã lưu có `event_at + 5 phút <= watermark`. Id đã bị quên mà quay "
        "lại thì được nhận lần nữa.\n\n"
        "Sau mỗi batch, trả về `[[event_id, times_accepted], ...]` sắp theo event_id.",
    ),
    '''
def ttl_dedupe(batches: list[dict]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    stored: dict[str, int] = {}
    accepted: dict[str, int] = {}
    out = []
    for batch in batches:
        for event_id, event_at in batch["rows"]:
            if event_id not in stored:
                stored[event_id] = minutes(event_at)
                accepted[event_id] = accepted.get(event_id, 0) + 1
        watermark = minutes(batch["watermark"])
        stored = {e: t for e, t in stored.items() if t + 5 > watermark}
        out.append([[e, accepted[e]] for e in sorted(accepted)])
    return out
''',
    [
        [[{"rows": [["a", "10:00"]], "watermark": "10:02"}, {"rows": [["b", "10:04"]], "watermark": "10:06"}, {"rows": [["a", "10:07"]], "watermark": "10:07"}]],
        [[{"rows": [["a", "10:00"], ["a", "10:00"]], "watermark": "10:01"}]],
        [[{"rows": [["a", "10:00"]], "watermark": "10:04"}, {"rows": [["a", "10:01"]], "watermark": "10:05"}, {"rows": [["a", "10:02"]], "watermark": "10:05"}]],
        [[{"rows": [], "watermark": "10:00"}]],
        [[{"rows": [["x", "09:00"], ["y", "09:10"]], "watermark": "09:15"}, {"rows": [["x", "09:01"], ["y", "09:11"]], "watermark": "09:15"}]],
    ],
    [[["a", 1]], [["a", 1], ["b", 1]], [["a", 2], ["b", 1]]],
    (
        ["Count acceptances separately from the dedupe state; the state forgets, the count does not.", "Evict after the batch's rows, never before."],
        ["Đếm số lần nhận tách riêng khỏi state loại trùng; state thì quên, số đếm thì không.", "Xóa khỏi state sau các dòng của batch, không bao giờ trước."],
    ),
    (
        "Bounded state is the price of running forever. Once an id expires, a very late duplicate "
        "is accepted again, so the TTL must be longer than any retry you expect.",
        "State có giới hạn là cái giá để chạy mãi mãi. Khi một id hết hạn, bản trùng đến rất muộn sẽ "
        "được nhận lại, nên TTL phải dài hơn mọi lần retry bạn dự kiến.",
    ),
)

STREAM(
    "de-stream-latest-position", M, "Out-of-order events",
    ("The latest position wins, by event time", "Vị trí mới nhất thắng, theo event time"),
    (
        "Each row is `[device_id, event_id, event_at, location]` (\"HH:MM\"). Keep one current "
        "location per device: the row with the latest event_at; on equal event_at, the larger "
        "event_id wins. A row that arrives late must not overwrite a newer one.\n\n"
        "Return, after each batch, `[[device_id, event_id, location], ...]` sorted by device_id.",
        "Mỗi dòng là `[device_id, event_id, event_at, location]` (\"HH:MM\"). Giữ một vị trí hiện "
        "tại cho mỗi thiết bị: dòng có event_at muộn nhất; nếu event_at bằng nhau thì event_id lớn "
        "hơn thắng. Dòng đến trễ không được ghi đè dòng mới hơn.\n\n"
        "Sau mỗi batch, trả về `[[device_id, event_id, location], ...]` sắp theo device_id.",
    ),
    '''
def latest_positions(batches: list[list[list[str]]]) -> list[list[list[str]]]:
    best: dict[str, tuple[str, str, str]] = {}
    out = []
    for batch in batches:
        for device, event_id, event_at, location in batch:
            current = best.get(device)
            if current is None or (event_at, event_id) > (current[0], current[1]):
                best[device] = (event_at, event_id, location)
        out.append([[d, best[d][1], best[d][2]] for d in sorted(best)])
    return out
''',
    [
        [[[["d", "e2", "10:05", "B"]], [["d", "e1", "10:02", "A"], ["d", "e3", "10:05", "C"]]]],
        [[[["d", "e9", "10:00", "X"], ["d", "e1", "10:01", "Y"]]]],
        [[[["a", "e1", "10:00", "P"], ["b", "e2", "09:00", "Q"]], [["b", "e3", "08:00", "R"]]]],
        [[[]]],
        [[[["d", "e5", "10:00", "A"]], [["d", "e4", "10:00", "B"]], [["d", "e6", "10:00", "C"]]]],
    ],
    [[["d", "e2", "B"]], [["d", "e3", "C"]]],
    (
        ["Compare (event_at, event_id) tuples; \"HH:MM\" strings compare in time order.", "Arrival order decides nothing here."],
        ["So sánh bộ (event_at, event_id); chuỗi \"HH:MM\" so sánh đúng theo thời gian.", "Thứ tự đến không quyết định gì ở đây."],
    ),
    (
        "Last-write-wins by arrival lets a delayed message move a device back in time. Ordering by "
        "event time, with a deterministic tie-break, gives the same answer on every replay.",
        "Ghi sau thắng theo thứ tự đến khiến một tin nhắn trễ kéo thiết bị lùi về quá khứ. Sắp theo "
        "event time, với quy tắc phân xử hòa rõ ràng, cho cùng kết quả mỗi lần chạy lại.",
    ),
)

STREAM(
    "de-stream-revision-upsert", M, "CDC",
    ("Upserts fenced by revision", "Upsert theo số revision"),
    (
        "Each change is `[entity_id, revision, op, label]` with op \"I\", \"U\" or \"D\" (label `None`). "
        "Changes can arrive out of order. Apply a change only if its revision is higher than the "
        "entity's current one; a delete keeps a tombstone (deleted = true) so an older update "
        "cannot bring the row back.\n\n"
        "Return, after each batch, `[[entity_id, revision, deleted, label], ...]` sorted by "
        "entity_id, tombstones included.",
        "Mỗi thay đổi là `[entity_id, revision, op, label]` với op \"I\", \"U\" hoặc \"D\" (label "
        "`None`). Thay đổi có thể đến sai thứ tự. Chỉ áp dụng nếu revision lớn hơn revision hiện "
        "tại của thực thể; delete để lại một dấu xóa (deleted = true) để bản update cũ hơn không "
        "làm dòng sống lại.\n\n"
        "Sau mỗi batch, trả về `[[entity_id, revision, deleted, label], ...]` sắp theo entity_id, "
        "kể cả dấu xóa.",
    ),
    '''
def revision_upserts(batches: list[list[list]]) -> list[list[list]]:
    state: dict[str, list] = {}
    out = []
    for batch in batches:
        for entity_id, revision, op, label in batch:
            current = state.get(entity_id)
            if current is not None and revision <= current[0]:
                continue
            if op == "D":
                state[entity_id] = [revision, True, None]
            else:
                state[entity_id] = [revision, False, label]
        out.append([[e, *state[e]] for e in sorted(state)])
    return out
''',
    [
        [[[["q", 3, "U", "C"], ["q", 1, "I", "A"]], [["q", 4, "D", None], ["q", 2, "U", "B"]]]],
        [[[["a", 1, "I", "x"]], [["a", 1, "U", "y"]]]],
        [[[["a", 2, "D", None], ["b", 1, "I", "z"]], [["a", 3, "I", "back"]]]],
        [[[]]],
        [[[["m", 5, "U", "five"], ["n", 1, "I", "one"]], [["m", 4, "U", "four"], ["n", 2, "D", None]]]],
    ],
    [[["q", 3, False, "C"]], [["q", 4, True, None]]],
    (
        ["Store the revision with each entity, including deleted ones.", "A change with a revision at or below the stored one is ignored."],
        ["Lưu revision cùng mỗi thực thể, kể cả thực thể đã xóa.", "Thay đổi có revision không lớn hơn revision đã lưu thì bị bỏ qua."],
    ),
    (
        "Transport order is not change order. A revision (or log position) is the fence; the "
        "tombstone keeps that fence alive after a delete.",
        "Thứ tự truyền không phải thứ tự thay đổi. Revision (hoặc vị trí log) là hàng rào; dấu xóa "
        "giữ hàng rào đó sau khi đã xóa.",
    ),
)

STREAM(
    "de-stream-batch-token", M, "Idempotency",
    ("A batch token makes retries harmless", "Token của batch làm retry vô hại"),
    (
        "Each batch is `{\"token\": str, \"rows\": [[event_id, event_at, cents], ...]}`. The sink "
        "commits a batch's rows together with its token. If the token was committed before (a "
        "retry), the whole batch is skipped.\n\n"
        "Return, after each batch, `[[\"cents\", total]]`.",
        "Mỗi batch là `{\"token\": str, \"rows\": [[event_id, event_at, cents], ...]}`. Đích ghi "
        "commit các dòng của batch cùng với token của nó. Nếu token đã được commit trước đó (một "
        "lần retry), cả batch bị bỏ qua.\n\n"
        "Sau mỗi batch, trả về `[[\"cents\", total]]`.",
    ),
    '''
def commit_with_token(batches: list[dict]) -> list[list[list]]:
    total = 0
    committed: set[str] = set()
    out = []
    for batch in batches:
        if batch["token"] not in committed:
            total += sum(cents for _event_id, _event_at, cents in batch["rows"])
            committed.add(batch["token"])
        out.append([["cents", total]])
    return out
''',
    [
        [[{"token": "t7", "rows": [["a", "10:01", 9], ["b", "10:02", 4]]}, {"token": "t7", "rows": [["a", "10:01", 9], ["b", "10:02", 4]]}, {"token": "t8", "rows": [["c", "10:03", 2]]}]],
        [[{"token": "x", "rows": []}, {"token": "x", "rows": [["a", "10:00", 5]]}]],
        [[{"token": "a", "rows": [["p", "10:00", 1]]}, {"token": "b", "rows": [["p", "10:00", 1]]}]],
        [[{"token": "t1", "rows": [["a", "09:00", 100]]}, {"token": "t2", "rows": [["b", "09:01", -30]]}, {"token": "t1", "rows": [["a", "09:00", 100]]}]],
    ],
    [[["cents", 13]], [["cents", 13]], [["cents", 15]]],
    (
        ["Remember committed tokens across batches.", "Skip the whole batch, not row by row: the token belongs to the batch."],
        ["Ghi nhớ các token đã commit qua các batch.", "Bỏ qua cả batch, không xét từng dòng: token thuộc về batch."],
    ),
    (
        "Committing the output and the token in one transaction means a replayed batch finds its "
        "token and changes nothing. Note case 3: the same row under a new token is a new batch.",
        "Commit kết quả và token trong cùng một giao dịch nghĩa là batch chạy lại sẽ thấy token của "
        "nó và không thay đổi gì. Xem case 3: cùng một dòng nhưng token mới là một batch mới.",
    ),
)

STREAM(
    "de-stream-retractions", M, "Stateful aggregation",
    ("Daily totals that take corrections", "Tổng theo ngày nhận bản sửa"),
    (
        "Each row is `[event_id, revision, event_at, cents]` with `event_at` as an ISO time. A "
        "higher revision of an event replaces the older one: retract the old row's contribution "
        "(it may sit in a different day) and add the new one. Lower or equal revisions are "
        "ignored. Keep days whose total falls to 0.\n\n"
        "Return, after each batch, `[[day, total], ...]` sorted by day (\"YYYY-MM-DD\").",
        "Mỗi dòng là `[event_id, revision, event_at, cents]` với `event_at` là thời điểm ISO. "
        "Revision cao hơn của một sự kiện thay thế bản cũ: rút lại phần đóng góp của dòng cũ (có "
        "thể nằm ở ngày khác) và cộng phần mới. Revision thấp hơn hoặc bằng thì bỏ qua. Giữ lại "
        "những ngày có tổng về 0.\n\n"
        "Sau mỗi batch, trả về `[[day, total], ...]` sắp theo ngày (\"YYYY-MM-DD\").",
    ),
    '''
def daily_totals(batches: list[list[list]]) -> list[list[list]]:
    latest: dict[str, tuple[int, str, int]] = {}
    totals: dict[str, int] = {}
    out = []
    for batch in batches:
        for event_id, revision, event_at, cents in batch:
            old = latest.get(event_id)
            if old is not None and revision <= old[0]:
                continue
            if old is not None:
                totals[old[1]] -= old[2]
            day = event_at[:10]
            totals[day] = totals.get(day, 0) + cents
            latest[event_id] = (revision, day, cents)
        out.append([[d, totals[d]] for d in sorted(totals)])
    return out
''',
    [
        [[[["a", 1, "2026-01-11T23:00Z", 10], ["b", 1, "2026-01-12T01:00Z", 5]], [["a", 2, "2026-01-12T00:30Z", 12]]]],
        [[[["a", 2, "2026-02-01T10:00Z", 7]], [["a", 1, "2026-02-01T10:00Z", 100]]]],
        [[[["a", 1, "2026-02-01T10:00Z", 7], ["a", 2, "2026-02-01T11:00Z", 9]]]],
        [[[]]],
        [[[["x", 1, "2026-03-01T00:00Z", 4]], [["x", 3, "2026-03-02T00:00Z", 4]], [["x", 2, "2026-03-01T00:00Z", 1]]]],
    ],
    [[["2026-01-11", 10], ["2026-01-12", 5]], [["2026-01-11", 0], ["2026-01-12", 17]]],
    (
        ["Remember each event's latest revision, day and amount.", "A correction is a retraction (minus the old) plus an addition (plus the new)."],
        ["Ghi nhớ revision, ngày và số tiền mới nhất của mỗi sự kiện.", "Một bản sửa là một lần rút (trừ bản cũ) cộng một lần thêm (cộng bản mới)."],
    ),
    (
        "Aggregates over mutable events need the previous image to retract. Without it a "
        "correction is counted twice, and a moved event stays in its old day.",
        "Gộp trên các sự kiện có thể sửa cần ảnh cũ để rút lại. Không có nó thì bản sửa bị đếm hai "
        "lần, và sự kiện bị dời ngày vẫn nằm ở ngày cũ.",
    ),
)

STREAM(
    "de-stream-snapshot-lookup", M, "Stream-table joins",
    ("Joining to the dimension of the moment", "Join với dimension tại thời điểm xử lý"),
    (
        "Each batch is `{\"dimension\": [[depot_id, label], ...], \"facts\": [[fact_id, depot_id], "
        "...]}`. First apply the batch's dimension updates (the latest label per depot), then "
        "enrich the batch's facts with the labels as they now are. An enriched fact never changes "
        "later; an unknown depot gives `None`.\n\n"
        "Return, after each batch, every fact so far: `[[fact_id, label], ...]` sorted by fact_id.",
        "Mỗi batch là `{\"dimension\": [[depot_id, label], ...], \"facts\": [[fact_id, depot_id], "
        "...]}`. Trước tiên áp dụng các cập nhật dimension của batch (nhãn mới nhất của mỗi kho), "
        "rồi bổ sung nhãn cho các fact của batch theo nhãn hiện tại. Fact đã bổ sung thì không bao "
        "giờ đổi nữa; kho không xác định cho `None`.\n\n"
        "Sau mỗi batch, trả về mọi fact đến lúc đó: `[[fact_id, label], ...]` sắp theo fact_id.",
    ),
    '''
def enrich_at_processing_time(batches: list[dict]) -> list[list[list]]:
    labels: dict[str, str] = {}
    facts: dict[str, str | None] = {}
    out = []
    for batch in batches:
        for depot_id, label in batch["dimension"]:
            labels[depot_id] = label
        for fact_id, depot_id in batch["facts"]:
            facts[fact_id] = labels.get(depot_id)
        out.append([[f, facts[f]] for f in sorted(facts)])
    return out
''',
    [
        [[{"dimension": [["d", "North"]], "facts": [["a", "d"]]}, {"dimension": [["d", "South"]], "facts": [["b", "d"]]}]],
        [[{"dimension": [], "facts": [["a", "d"]]}, {"dimension": [["d", "East"]], "facts": []}]],
        [[{"dimension": [["d", "A"], ["d", "B"]], "facts": [["x", "d"]]}]],
        [[{"dimension": [], "facts": []}]],
        [[{"dimension": [["d1", "One"]], "facts": [["f2", "d2"], ["f1", "d1"]]}, {"dimension": [["d2", "Two"]], "facts": [["f3", "d2"]]}]],
    ],
    [[["a", "North"]], [["a", "North"], ["b", "South"]]],
    (
        ["Within a batch, dimension updates come first.", "Store each fact's label when it is enriched; do not look it up again later."],
        ["Trong một batch, cập nhật dimension đi trước.", "Lưu nhãn của mỗi fact lúc bổ sung; đừng tra lại về sau."],
    ),
    (
        "A processing-time lookup joins to whatever the dimension says now, not what it said when "
        "the event happened (fact b at 09:30 gets South). That is cheap, but it is not a "
        "historical (temporal) join.",
        "Tra cứu theo processing time join với những gì dimension đang nói lúc này, không phải lúc "
        "sự kiện xảy ra (fact b lúc 09:30 nhận South). Cách này rẻ, nhưng không phải join theo lịch "
        "sử (temporal join).",
    ),
)

STREAM(
    "de-stream-interval-join", M, "Stream joins",
    ("Matching requests to acknowledgements", "Ghép yêu cầu với xác nhận"),
    (
        "Each batch is `{\"requests\": [[request_id, at], ...], \"acks\": [[ack_id, request_id, at], "
        "...]}`. An ack matches its request when `request_at <= ack_at < request_at + 5 min`. Either "
        "side can arrive first, so keep both sides (nothing is evicted here).\n\n"
        "Return, after each batch, every match so far: `[[request_id, ack_id], ...]` sorted.",
        "Mỗi batch là `{\"requests\": [[request_id, at], ...], \"acks\": [[ack_id, request_id, at], "
        "...]}`. Một xác nhận khớp với yêu cầu của nó khi `request_at <= ack_at < request_at + 5 "
        "phút`. Bên nào cũng có thể đến trước, nên giữ cả hai bên (ở đây không xóa gì).\n\n"
        "Sau mỗi batch, trả về mọi cặp khớp đến lúc đó: `[[request_id, ack_id], ...]` đã sắp xếp.",
    ),
    '''
def interval_join(batches: list[dict]) -> list[list[list[str]]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    requests: dict[str, int] = {}
    acks: list[tuple[str, str, int]] = []
    out = []
    for batch in batches:
        for request_id, at in batch["requests"]:
            requests[request_id] = minutes(at)
        for ack_id, request_id, at in batch["acks"]:
            acks.append((ack_id, request_id, minutes(at)))
        pairs = [
            [request_id, ack_id]
            for ack_id, request_id, at in acks
            if request_id in requests and requests[request_id] <= at < requests[request_id] + 5
        ]
        out.append(sorted(pairs))
    return out
''',
    [
        [[{"requests": [["r1", "10:00"], ["r2", "10:02"]], "acks": []}, {"requests": [], "acks": [["k1", "r1", "10:04"], ["k2", "r2", "10:08"]]}]],
        [[{"requests": [], "acks": [["k9", "r9", "10:01"]]}, {"requests": [["r9", "10:00"]], "acks": []}]],
        [[{"requests": [["r1", "10:00"]], "acks": [["k1", "r1", "09:59"], ["k2", "r1", "10:05"], ["k3", "r1", "10:04"]]}]],
        [[{"requests": [], "acks": []}]],
        [[{"requests": [["a", "10:00"], ["b", "10:00"]], "acks": [["x", "a", "10:00"], ["y", "a", "10:03"]]}]],
    ],
    [[], [["r1", "k1"]]],
    (
        ["Keep both sides, since either can arrive first.", "The upper bound is exclusive: an ack at exactly +5 minutes does not match."],
        ["Giữ cả hai bên, vì bên nào cũng có thể đến trước.", "Cận trên là mở: xác nhận đúng +5 phút không khớp."],
    ),
    (
        "A stream-stream join must remember both sides until no future match is possible. Here "
        "nothing is evicted; a real job uses watermarks so the time bound lets it drop old rows.",
        "Join giữa hai luồng phải nhớ cả hai bên cho tới khi không còn khả năng khớp. Ở đây không xóa "
        "gì; job thật dùng watermark để điều kiện thời gian cho phép bỏ dòng cũ.",
    ),
)

STREAM(
    "de-stream-late-quarantine", M, "Late data",
    ("Late rows go to quarantine", "Dòng trễ vào vùng cách ly"),
    (
        "Each batch is `{\"rows\": [[event_id, event_at, value], ...], \"watermark\": \"HH:MM\"}`. Sum "
        "values in five-minute windows. After a batch's rows, close every window whose end is at "
        "or before the watermark. A row for an already closed window must not change it: record it "
        "as late instead.\n\n"
        "Return, after each batch, `[[kind, key, value], ...]`: `[\"closed\", start, total]` for each "
        "closed window and `[\"late\", event_id, value]` for each late row, sorted.",
        "Mỗi batch là `{\"rows\": [[event_id, event_at, value], ...], \"watermark\": \"HH:MM\"}`. Cộng "
        "giá trị theo cửa sổ năm phút. Sau các dòng của batch, đóng mọi cửa sổ có điểm kết thúc "
        "không muộn hơn watermark. Dòng thuộc cửa sổ đã đóng không được làm thay đổi nó: ghi nó "
        "lại là dòng trễ.\n\n"
        "Sau mỗi batch, trả về `[[kind, key, value], ...]`: `[\"closed\", start, total]` cho mỗi cửa sổ "
        "đã đóng và `[\"late\", event_id, value]` cho mỗi dòng trễ, đã sắp xếp.",
    ),
    '''
def quarantine_late(batches: list[dict]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    open_sums: dict[int, int] = {}
    closed: dict[int, int] = {}
    late: list[list] = []
    out = []
    for batch in batches:
        for event_id, event_at, value in batch["rows"]:
            start = minutes(event_at) // 5 * 5
            if start in closed:
                late.append(["late", event_id, value])
            else:
                open_sums[start] = open_sums.get(start, 0) + value
        watermark = minutes(batch["watermark"])
        for start in sorted(open_sums):
            if start + 5 <= watermark:
                closed[start] = open_sums.pop(start)
        out.append(sorted([["closed", clock(s), t] for s, t in closed.items()] + late))
    return out
''',
    [
        [[{"rows": [["a", "10:01", 6]], "watermark": "10:05"}, {"rows": [["b", "10:02", 4]], "watermark": "10:06"}]],
        [[{"rows": [["a", "10:00", 1], ["b", "10:05", 2]], "watermark": "10:05"}]],
        [[{"rows": [["a", "10:00", 1]], "watermark": "10:10"}, {"rows": [["b", "10:01", 3], ["c", "10:11", 5]], "watermark": "10:16"}]],
        [[{"rows": [], "watermark": "10:00"}]],
        [[{"rows": [["a", "09:58", 2]], "watermark": "10:00"}, {"rows": [["b", "09:59", 7], ["c", "09:57", 1]], "watermark": "10:00"}]],
    ],
    [[["closed", "10:00", 6]], [["closed", "10:00", 6], ["late", "b", 4]]],
    (
        ["Check whether a row's window is closed before adding it.", "Late rows are kept, not dropped: they are the input of a later repair."],
        ["Kiểm tra cửa sổ của dòng đã đóng chưa trước khi cộng.", "Dòng trễ được giữ lại, không bỏ: chúng là đầu vào cho lần sửa sau."],
    ),
    (
        "Published windows stay stable for consumers, and nothing is lost: the late rows are "
        "visible, so a batch job can restate the closed window (here to 10) later.",
        "Cửa sổ đã phát giữ ổn định cho bên dùng, và không mất gì: dòng trễ được ghi lại, nên một "
        "job batch có thể tính lại cửa sổ đã đóng (ở đây thành 10) về sau.",
    ),
)

STREAM(
    "de-stream-cdc-scd2", M, "SCD",
    ("A change feed into SCD2", "Luồng thay đổi thành SCD2"),
    (
        "Each change is `[entity_id, revision, event_at, tier]`, in time order per entity. Ignore a "
        "change whose revision is not higher than the last one seen. A higher revision with the "
        "same tier changes nothing visible. A different tier closes the current version at "
        "event_at and opens a new one there.\n\n"
        "Return, after each batch, `[[entity_id, tier, valid_from, valid_to], ...]` (valid_to "
        "`None` for the current version), sorted by entity_id, then valid_from.",
        "Mỗi thay đổi là `[entity_id, revision, event_at, tier]`, theo thứ tự thời gian trong từng "
        "thực thể. Bỏ qua thay đổi có revision không lớn hơn revision cuối đã thấy. Revision cao "
        "hơn mà cùng tier thì không thay đổi gì nhìn thấy được. Tier khác thì đóng phiên bản hiện "
        "tại tại event_at và mở phiên bản mới ở đó.\n\n"
        "Sau mỗi batch, trả về `[[entity_id, tier, valid_from, valid_to], ...]` (valid_to là `None` "
        "cho phiên bản hiện tại), sắp theo entity_id rồi valid_from.",
    ),
    '''
def to_scd2(batches: list[list[list]]) -> list[list[list]]:
    last_revision: dict[str, int] = {}
    versions: dict[str, list[list]] = {}
    out = []
    for batch in batches:
        for entity_id, revision, event_at, tier in batch:
            if revision <= last_revision.get(entity_id, -1):
                continue
            last_revision[entity_id] = revision
            history = versions.setdefault(entity_id, [])
            if history and history[-1][0] == tier:
                continue
            if history:
                history[-1][2] = event_at
            history.append([tier, event_at, None])
        out.append([[e, *v] for e in sorted(versions) for v in versions[e]])
    return out
''',
    [
        [[[["x", 1, "10:00", "basic"], ["x", 2, "10:03", "basic"]], [["x", 3, "10:08", "plus"]]]],
        [[[["x", 1, "10:00", "a"]], [["x", 1, "10:05", "b"]]]],
        [[[["y", 1, "09:00", "a"], ["x", 1, "09:30", "a"]], [["y", 2, "10:00", "b"], ["y", 3, "11:00", "a"]]]],
        [[[]]],
        [[[["z", 5, "10:00", "gold"]], [["z", 4, "10:30", "silver"], ["z", 6, "11:00", "silver"]]]],
    ],
    [[["x", "basic", "10:00", None]], [["x", "basic", "10:00", "10:08"], ["x", "plus", "10:08", None]]],
    (
        ["Track the last revision separately from the history.", "Close the current version by setting its valid_to to the new change's event_at."],
        ["Theo dõi revision cuối tách riêng khỏi lịch sử.", "Đóng phiên bản hiện tại bằng cách đặt valid_to của nó bằng event_at của thay đổi mới."],
    ),
    (
        "A no-op change (same tier) must not create a new version, or history fills with "
        "identical rows. Closing and opening at the same instant gives half-open intervals with no "
        "gap and no overlap.",
        "Thay đổi không đổi gì (cùng tier) không được tạo phiên bản mới, nếu không lịch sử đầy các "
        "dòng giống hệt nhau. Đóng và mở tại cùng một thời điểm cho khoảng nửa mở không hở và không "
        "chồng.",
    ),
)

STREAM(
    "de-stream-global-watermark", M, "Watermarks",
    ("A slow input holds the watermark", "Đầu vào chậm giữ watermark lại"),
    (
        "Each row is `[source_id, event_at]` (\"HH:MM\"). A source's watermark is its latest "
        "event_at minus 2 minutes. The global watermark is the minimum over all sources seen so "
        "far, so a fast source cannot close windows a slow one still feeds.\n\n"
        "Return, after each batch, `[[scope, watermark], ...]`: one row per source, then "
        "`[\"global\", ...]`, sorted by scope (\"HH:MM\" values). Before any row, return `[]`.",
        "Mỗi dòng là `[source_id, event_at]` (\"HH:MM\"). Watermark của một nguồn là event_at lớn "
        "nhất của nó trừ 2 phút. Watermark chung là giá trị nhỏ nhất trên mọi nguồn đã thấy, để một "
        "nguồn nhanh không đóng các cửa sổ mà nguồn chậm vẫn đang đổ dữ liệu vào.\n\n"
        "Sau mỗi batch, trả về `[[scope, watermark], ...]`: mỗi nguồn một dòng, cùng "
        "`[\"global\", ...]`, sắp theo scope (giá trị dạng \"HH:MM\"). Khi chưa có dòng nào, trả về "
        "`[]`.",
    ),
    '''
def global_watermark(batches: list[list[list[str]]]) -> list[list[list[str]]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    latest: dict[str, int] = {}
    out = []
    for batch in batches:
        for source, event_at in batch:
            latest[source] = max(latest.get(source, 0), minutes(event_at))
        if not latest:
            out.append([])
            continue
        rows = [[s, clock(t - 2)] for s, t in latest.items()]
        rows.append(["global", clock(min(latest.values()) - 2)])
        out.append(sorted(rows))
    return out
''',
    [
        [[[["A", "10:12"], ["B", "10:04"]], [["A", "10:15"], ["B", "10:09"]]]],
        [[[], [["A", "10:00"]]]],
        [[[["A", "10:10"], ["A", "10:05"]], [["B", "10:30"]]]],
        [[[["B", "11:00"], ["A", "11:01"], ["C", "10:50"]], [["C", "11:20"]]]],
    ],
    [[["A", "10:10"], ["B", "10:02"], ["global", "10:02"]], [["A", "10:13"], ["B", "10:07"], ["global", "10:07"]]],
    (
        ["A source's progress never goes back: keep its maximum.", "Sorting puts \"A\", \"B\" before \"global\" (capitals sort first)."],
        ["Tiến độ của một nguồn không bao giờ lùi: giữ giá trị lớn nhất.", "Khi sắp xếp, \"A\", \"B\" đứng trước \"global\" (chữ hoa đứng trước)."],
    ),
    (
        "With several inputs, progress is the slowest input's progress. That protects correctness, "
        "but one idle or lagging source stalls every window; Senior problems deal with that.",
        "Với nhiều đầu vào, tiến độ là tiến độ của đầu vào chậm nhất. Điều đó bảo vệ độ đúng, nhưng "
        "một nguồn ngừng gửi hoặc chậm sẽ làm mọi cửa sổ đứng lại; các bài Senior xử lý chuyện đó.",
    ),
)

STREAM(
    "de-stream-variable-gap", M, "Sessions",
    ("Sessions with their own timeout", "Phiên với thời gian chờ riêng"),
    (
        "Each row is `[event_id, actor_id, event_at, gap_minutes]`. Each event opens `[event_at, "
        "event_at + gap_minutes)`. An actor's sessions are those intervals merged where they "
        "overlap or touch, counting their events.\n\n"
        "Return, after each batch, `[[actor_id, start, end, count], ...]` sorted by actor_id, then "
        "start (\"HH:MM\").",
        "Mỗi dòng là `[event_id, actor_id, event_at, gap_minutes]`. Mỗi sự kiện mở khoảng "
        "`[event_at, event_at + gap_minutes)`. Các phiên của một người là các khoảng đó được gộp khi "
        "chồng hoặc chạm nhau, đếm số sự kiện.\n\n"
        "Sau mỗi batch, trả về `[[actor_id, start, end, count], ...]` sắp theo actor_id rồi start "
        "(\"HH:MM\").",
    ),
    '''
def gap_sessions(batches: list[list[list]]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    def clock(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}"

    spans: dict[str, list[tuple[int, int]]] = {}
    out = []
    for batch in batches:
        for _event_id, actor, event_at, gap in batch:
            t = minutes(event_at)
            spans.setdefault(actor, []).append((t, t + gap))
        table = []
        for actor in sorted(spans):
            merged: list[list[int]] = []
            for start, end in sorted(spans[actor]):
                if merged and start <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], end)
                    merged[-1][2] += 1
                else:
                    merged.append([start, end, 1])
            table += [[actor, clock(s), clock(e), n] for s, e, n in merged]
        out.append(table)
    return out
''',
    [
        [[[["a", "u", "10:00", 2], ["b", "u", "10:04", 5]], [["c", "u", "10:01", 4]]]],
        [[[["a", "u", "10:00", 30], ["b", "u", "10:10", 1]]]],
        [[[["a", "u", "10:00", 2], ["b", "u", "10:02", 2]], [["c", "v", "10:00", 1]]]],
        [[[]]],
        [[[["a", "u", "10:00", 1], ["b", "u", "10:05", 1]], [["c", "u", "10:01", 4]]]],
    ],
    [[["u", "10:00", "10:02", 1], ["u", "10:04", "10:09", 1]], [["u", "10:00", "10:09", 3]]],
    (
        ["An event with a long gap can swallow later ones: keep the larger end when merging.", "Sort intervals by start before merging."],
        ["Sự kiện có khoảng chờ dài có thể nuốt các sự kiện sau: giữ điểm kết thúc lớn hơn khi gộp.", "Sắp các khoảng theo điểm bắt đầu trước khi gộp."],
    ),
    (
        "Session windows depend on the data, not on the clock: one late event with a long timeout "
        "can bridge sessions already reported.",
        "Cửa sổ phiên phụ thuộc dữ liệu, không phụ thuộc đồng hồ: một sự kiện trễ có thời gian chờ "
        "dài có thể nối các phiên đã được báo.",
    ),
)

STREAM(
    "de-stream-validate-first", M, "Data quality",
    ("Validate before you deduplicate", "Kiểm tra hợp lệ trước khi loại trùng"),
    (
        "Each row is `[event_id, event_at, units]`. A row is invalid if units is `None` or "
        "negative; invalid rows are dropped **before** deduplication. Among valid rows, the first "
        "to arrive for each id wins.\n\n"
        "Return, after each batch, `[[event_id, units], ...]` sorted by event_id.",
        "Mỗi dòng là `[event_id, event_at, units]`. Dòng không hợp lệ khi units là `None` hoặc âm; "
        "dòng không hợp lệ bị bỏ **trước** khi loại trùng. Trong các dòng hợp lệ, dòng đến đầu tiên "
        "của mỗi id thắng.\n\n"
        "Sau mỗi batch, trả về `[[event_id, units], ...]` sắp theo event_id.",
    ),
    '''
def validate_then_dedupe(batches: list[list[list]]) -> list[list[list]]:
    kept: dict[str, int] = {}
    out = []
    for batch in batches:
        for event_id, _event_at, units in batch:
            if units is None or units < 0:
                continue
            if event_id not in kept:
                kept[event_id] = units
        out.append([[e, kept[e]] for e in sorted(kept)])
    return out
''',
    [
        [[[["a", "10:00", -3], ["b", "10:01", 2]], [["a", "10:00", 3], ["b", "10:01", 9]]]],
        [[[["a", "10:00", None], ["a", "10:00", 0]]]],
        [[[["a", "10:00", 5]], [["a", "10:00", -1], ["c", "10:02", None]]]],
        [[[]]],
        [[[["z", "09:00", -1]], [["z", "09:00", None]], [["z", "09:00", 7], ["z", "09:00", 8]]]],
    ],
    [[["b", 2]], [["a", 3], ["b", 2]]],
    (
        ["Zero units is valid; only None and negatives are not.", "Skip invalid rows before you look at the dedupe state."],
        ["0 đơn vị là hợp lệ; chỉ None và số âm là không.", "Bỏ dòng không hợp lệ trước khi xem state loại trùng."],
    ),
    (
        "If dedupe ran first, an invalid first attempt would claim the id and the corrected resend "
        "would be thrown away as a duplicate.",
        "Nếu loại trùng chạy trước, lần gửi đầu không hợp lệ sẽ chiếm id và bản gửi lại đã sửa sẽ bị "
        "vứt đi như một bản trùng.",
    ),
)

STREAM(
    "de-stream-key-change", M, "CDC",
    ("A key change is a delete and an insert", "Đổi khóa là một delete và một insert"),
    (
        "Each change is `[change_id, entity_id, op, label]` (op \"I\", \"U\" or \"D\"). A change whose "
        "change_id was already applied is a replay and is skipped. Apply the rest in arrival "
        "order; a business-key change arrives as a delete of the old key plus an insert of the "
        "new one.\n\n"
        "Return, after each batch, `[[entity_id, label], ...]` sorted by entity_id.",
        "Mỗi thay đổi là `[change_id, entity_id, op, label]` (op \"I\", \"U\" hoặc \"D\"). Thay đổi có "
        "change_id đã áp dụng là bản gửi lại và bị bỏ qua. Áp dụng phần còn lại theo thứ tự đến; "
        "việc đổi khóa nghiệp vụ đến dưới dạng delete khóa cũ cộng insert khóa mới.\n\n"
        "Sau mỗi batch, trả về `[[entity_id, label], ...]` sắp theo entity_id.",
    ),
    '''
def apply_key_changes(batches: list[list[list]]) -> list[list[list]]:
    seen: set[str] = set()
    target: dict[str, str] = {}
    out = []
    for batch in batches:
        for change_id, entity_id, op, label in batch:
            if change_id in seen:
                continue
            seen.add(change_id)
            if op == "D":
                target.pop(entity_id, None)
            else:
                target[entity_id] = label
        out.append([[e, target[e]] for e in sorted(target)])
    return out
''',
    [
        [[[["c1", "old", "I", "Oak"]], [["c2", "old", "D", None], ["c3", "new", "I", "Oak"]]]],
        [[[["c1", "a", "I", "x"]], [["c2", "a", "D", None]], [["c1", "a", "I", "x"]]]],
        [[[["c1", "a", "I", "x"], ["c2", "a", "U", "y"]]]],
        [[[]]],
        [[[["k1", "p", "I", "1"], ["k2", "q", "I", "2"]], [["k3", "p", "D", None], ["k4", "r", "I", "1"], ["k2", "q", "I", "2"]]]],
    ],
    [[["old", "Oak"]], [["new", "Oak"]]],
    (
        ["Remember applied change ids so a replayed insert cannot revive a deleted key.", "A delete of a key that is not there is not an error."],
        ["Ghi nhớ change id đã áp dụng để insert gửi lại không làm sống lại khóa đã xóa.", "Xóa một khóa không tồn tại không phải lỗi."],
    ),
    (
        "If the delete were skipped, the old key would live on beside the new one. Case 2 shows why "
        "replays need change ids: re-applying c1 would bring \"a\" back.",
        "Nếu bỏ qua delete, khóa cũ sẽ còn sống bên cạnh khóa mới. Case 2 cho thấy vì sao bản gửi "
        "lại cần change id: áp dụng lại c1 sẽ làm \"a\" sống lại.",
    ),
)


# ---------------------------------------------------------------------------------- Senior

STREAM(
    "de-stream-transactional-sink", S, "Exactly once",
    ("Offsets and totals in one transaction", "Offset và tổng trong một giao dịch"),
    (
        "A payment stream has one partition. Each row is `[offset, payment_id, cents]`. The sink "
        "stores `next_offset` (starting at 0) and `total_cents` in **one** transaction: a row with "
        "`offset < next_offset` was already applied and is skipped; otherwise add its cents and set "
        "`next_offset = offset + 1`. After a crash the source replays from its last acknowledged "
        "offset, so rows repeat.\n\n"
        "Return, after each batch, `[[\"next_offset\", n], [\"total_cents\", total]]`.",
        "Một luồng thanh toán có một partition. Mỗi dòng là `[offset, payment_id, cents]`. Đích ghi "
        "lưu `next_offset` (bắt đầu từ 0) và `total_cents` trong **một** giao dịch: dòng có `offset "
        "< next_offset` đã được áp dụng và bị bỏ qua; ngược lại cộng cents và đặt `next_offset = "
        "offset + 1`. Sau khi sập, nguồn gửi lại từ offset đã xác nhận cuối cùng, nên các dòng bị "
        "lặp.\n\n"
        "Sau mỗi batch, trả về `[[\"next_offset\", n], [\"total_cents\", total]]`.",
    ),
    '''
def transactional_sink(batches: list[list[list]]) -> list[list[list]]:
    next_offset = 0
    total = 0
    out = []
    for batch in batches:
        for offset, _payment_id, cents in batch:
            if offset < next_offset:
                continue
            total += cents
            next_offset = offset + 1
        out.append([["next_offset", next_offset], ["total_cents", total]])
    return out
''',
    [
        [[[[0, "p1", 7]], [[0, "p1", 7], [1, "p2", 5]]]],
        [[[[0, "a", 1], [1, "b", 2], [2, "c", 3]], [[1, "b", 2], [2, "c", 3], [3, "d", 4]]]],
        [[[], [[0, "a", 10]]]],
        [[[[0, "a", 5]], [[0, "a", 5]], [[0, "a", 5], [1, "b", -5]]]],
    ],
    [[["next_offset", 1], ["total_cents", 7]], [["next_offset", 2], ["total_cents", 12]]],
    (
        ["The sink's own next_offset is the source of truth, not the source's acknowledgement.", "Update the total and the offset together."],
        ["next_offset của chính đích ghi là nguồn sự thật, không phải xác nhận của nguồn.", "Cập nhật tổng và offset cùng lúc."],
    ),
    (
        "Exactly-once here comes from the sink: progress and effect commit together, so a replay "
        "finds the progress and adds nothing. Kafka alone could not give this for an outside "
        "store.",
        "Exactly-once ở đây đến từ đích ghi: tiến độ và tác động được commit cùng nhau, nên lần chạy "
        "lại thấy tiến độ và không cộng thêm gì. Riêng Kafka không làm được điều này cho một nơi lưu "
        "trữ bên ngoài.",
    ),
)

STREAM(
    "de-stream-outer-join-emit", S, "State cleanup",
    ("When to say a request was never answered", "Khi nào được nói yêu cầu không được trả lời"),
    (
        "Each batch is `{\"requests\": [[request_id, at], ...], \"acks\": [[ack_id, request_id, at], "
        "...], \"ack_watermark\": \"HH:MM\"}`. An ack matches when `request_at <= ack_at < request_at "
        "+ 5 min`; emit `[request_id, ack_id]` for each match. After a batch's rows, a pending "
        "request with no match whose `request_at + 5 min <= ack_watermark` can never be matched: "
        "emit `[request_id, None]` and forget it. Matched requests are also forgotten then.\n\n"
        "Return, after each batch, everything emitted so far, sorted by request_id (then ack_id, "
        "with None first).",
        "Mỗi batch là `{\"requests\": [[request_id, at], ...], \"acks\": [[ack_id, request_id, at], "
        "...], \"ack_watermark\": \"HH:MM\"}`. Xác nhận khớp khi `request_at <= ack_at < request_at + "
        "5 phút`; phát `[request_id, ack_id]` cho mỗi cặp khớp. Sau các dòng của batch, yêu cầu "
        "đang chờ chưa khớp mà `request_at + 5 phút <= ack_watermark` thì không bao giờ khớp được "
        "nữa: phát `[request_id, None]` và quên nó. Yêu cầu đã khớp cũng được quên lúc đó.\n\n"
        "Sau mỗi batch, trả về mọi thứ đã phát, sắp theo request_id (rồi ack_id, None đứng trước).",
    ),
    '''
def outer_join_with_watermark(batches: list[dict]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    pending: dict[str, int] = {}
    matched: set[str] = set()
    emitted: list[list] = []
    out = []
    for batch in batches:
        for request_id, at in batch["requests"]:
            pending[request_id] = minutes(at)
        for ack_id, request_id, at in batch["acks"]:
            start = pending.get(request_id)
            if start is not None and start <= minutes(at) < start + 5:
                emitted.append([request_id, ack_id])
                matched.add(request_id)
        watermark = minutes(batch["ack_watermark"])
        for request_id, start in list(pending.items()):
            if start + 5 <= watermark:
                if request_id not in matched:
                    emitted.append([request_id, None])
                del pending[request_id]
        out.append(sorted(emitted, key=lambda row: (row[0], row[1] or "")))
    return out
''',
    [
        [[{"requests": [["r1", "10:00"], ["r2", "10:01"]], "acks": [], "ack_watermark": "10:04"}, {"requests": [], "acks": [["a", "r2", "10:03"]], "ack_watermark": "10:05"}, {"requests": [], "acks": [], "ack_watermark": "10:06"}]],
        [[{"requests": [["r1", "10:00"]], "acks": [["a", "r1", "10:01"], ["b", "r1", "10:02"]], "ack_watermark": "10:10"}]],
        [[{"requests": [["r1", "10:00"]], "acks": [], "ack_watermark": "10:05"}, {"requests": [], "acks": [["late", "r1", "10:02"]], "ack_watermark": "10:06"}]],
        [[{"requests": [], "acks": [], "ack_watermark": "10:00"}]],
        [[{"requests": [["x", "10:00"], ["y", "10:03"]], "acks": [["k", "x", "10:05"]], "ack_watermark": "10:07"}, {"requests": [], "acks": [], "ack_watermark": "10:08"}]],
    ],
    [[], [["r1", None], ["r2", "a"]], [["r1", None], ["r2", "a"]]],
    (
        ["Emit the unmatched row only once the watermark proves no ack can still match.", "Sort with a key that puts None before strings: `(request_id, ack_id or \"\")`."],
        ["Chỉ phát dòng không khớp khi watermark chứng minh không còn xác nhận nào có thể khớp.", "Sắp xếp bằng khóa đặt None trước chuỗi: `(request_id, ack_id or \"\")`."],
    ),
    (
        "An outer join cannot emit \"no match\" early: a late ack could still arrive. The watermark "
        "is what makes the null side safe to emit and the state safe to drop (case 3: the late ack "
        "comes after r1 was retired and is ignored).",
        "Outer join không thể phát \"không khớp\" sớm: một xác nhận trễ vẫn có thể đến. Watermark là "
        "thứ làm cho việc phát phía null và bỏ state trở nên an toàn (case 3: xác nhận trễ đến sau "
        "khi r1 đã bị bỏ và bị phớt lờ).",
    ),
)

STREAM(
    "de-stream-idle-source", S, "Watermarks",
    ("An idle source and the global watermark", "Nguồn ngừng gửi và watermark chung"),
    (
        "Each batch is `{\"rows\": [[source_id, event_id, event_at], ...], \"idle\": [source_id, "
        "...]}`. The global watermark W starts unset. Accept a row if W is unset or `event_at > W` "
        "(W as the batch started). After the rows, take for every source seen so far that is not "
        "idle in this batch its latest accepted event_at minus 2 minutes; the candidate is the "
        "minimum of those. W becomes the larger of W and the candidate: it never goes back.\n\n"
        "Return, after each batch, the accepted event ids so far, sorted.",
        "Mỗi batch là `{\"rows\": [[source_id, event_id, event_at], ...], \"idle\": [source_id, "
        "...]}`. Watermark chung W ban đầu chưa có. Nhận một dòng nếu W chưa có hoặc `event_at > W` "
        "(W lúc batch bắt đầu). Sau các dòng, với mọi nguồn đã thấy mà không ngừng gửi trong batch "
        "này, lấy event_at lớn nhất đã nhận của nó trừ 2 phút; ứng viên là giá trị nhỏ nhất trong "
        "số đó. W trở thành giá trị lớn hơn giữa W và ứng viên: nó không bao giờ lùi.\n\n"
        "Sau mỗi batch, trả về các event id đã nhận, sắp xếp.",
    ),
    '''
def idle_aware_watermark(batches: list[dict]) -> list[list[str]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    watermark = None
    latest: dict[str, int] = {}
    accepted: list[str] = []
    out = []
    for batch in batches:
        idle = set(batch["idle"])
        for source, event_id, event_at in batch["rows"]:
            t = minutes(event_at)
            if watermark is None or t > watermark:
                accepted.append(event_id)
                latest[source] = max(latest.get(source, t), t)
        active = [t - 2 for s, t in latest.items() if s not in idle]
        if active:
            candidate = min(active)
            watermark = candidate if watermark is None else max(watermark, candidate)
        out.append(sorted(accepted))
    return out
''',
    [
        [[{"rows": [["A", "a", "10:10"], ["B", "b", "10:04"]], "idle": []}, {"rows": [["A", "c", "10:15"]], "idle": ["B"]}, {"rows": [["B", "d", "10:06"]], "idle": []}]],
        [[{"rows": [["A", "a", "10:10"], ["B", "b", "10:04"]], "idle": []}, {"rows": [["A", "c", "10:15"], ["B", "d", "10:03"]], "idle": []}]],
        [[{"rows": [["A", "a", "10:00"]], "idle": ["A"]}, {"rows": [["A", "b", "09:00"]], "idle": []}]],
        [[{"rows": [], "idle": []}]],
        [[{"rows": [["A", "a", "10:00"], ["B", "b", "10:20"]], "idle": []}, {"rows": [["B", "c", "10:30"]], "idle": ["A"]}, {"rows": [["A", "d", "10:01"], ["A", "e", "10:29"]], "idle": []}]],
    ],
    [["a", "b"], ["a", "b", "c"], ["a", "b", "c"]],
    (
        ["Leave idle sources out of the minimum only for that batch.", "W = max(W, candidate): a source coming back cannot pull it back."],
        ["Chỉ bỏ nguồn ngừng gửi ra khỏi phép lấy nhỏ nhất trong batch đó.", "W = max(W, ứng viên): nguồn quay lại không thể kéo nó lùi."],
    ),
    (
        "Marking a source idle lets the others make progress, at a price: when it returns, its old "
        "rows are already behind the watermark and are dropped (d in case 1).",
        "Đánh dấu một nguồn ngừng gửi cho phép các nguồn khác tiến lên, nhưng có giá: khi nó quay "
        "lại, các dòng cũ của nó đã nằm sau watermark và bị bỏ (d ở case 1).",
    ),
)

STREAM(
    "de-stream-temporal-lookup", S, "Temporal joins",
    ("Waiting for the dimension to settle", "Chờ dimension ổn định"),
    (
        "Each batch is `{\"dimension\": [[entity_id, effective_at, tier], ...], \"facts\": [[fact_id, "
        "entity_id, event_at], ...], \"watermark\": \"HH:MM\"}`. Keep every dimension version. Buffer "
        "facts; after a batch's rows, release each buffered fact with `event_at < watermark` (the "
        "dimension promises no earlier version will arrive after that) and give it the tier of the "
        "latest version with `effective_at <= event_at`, or `None`.\n\n"
        "Return, after each batch, every released fact so far: `[[fact_id, tier], ...]` sorted by "
        "fact_id.",
        "Mỗi batch là `{\"dimension\": [[entity_id, effective_at, tier], ...], \"facts\": [[fact_id, "
        "entity_id, event_at], ...], \"watermark\": \"HH:MM\"}`. Giữ mọi phiên bản dimension. Đưa "
        "fact vào hàng chờ; sau các dòng của batch, thả từng fact đang chờ có `event_at < "
        "watermark` (dimension cam kết không còn phiên bản sớm hơn đến sau đó) và gán cho nó tier "
        "của phiên bản muộn nhất có `effective_at <= event_at`, hoặc `None`.\n\n"
        "Sau mỗi batch, trả về mọi fact đã thả: `[[fact_id, tier], ...]` sắp theo fact_id.",
    ),
    '''
def temporal_lookup(batches: list[dict]) -> list[list[list]]:
    versions: dict[str, list[tuple[str, str]]] = {}
    waiting: list[tuple[str, str, str]] = []
    released: dict[str, str | None] = {}
    out = []
    for batch in batches:
        for entity_id, effective_at, tier in batch["dimension"]:
            versions.setdefault(entity_id, []).append((effective_at, tier))
        waiting += [tuple(f) for f in batch["facts"]]
        still = []
        for fact_id, entity_id, event_at in waiting:
            if event_at < batch["watermark"]:
                valid = [v for v in versions.get(entity_id, []) if v[0] <= event_at]
                released[fact_id] = max(valid)[1] if valid else None
            else:
                still.append((fact_id, entity_id, event_at))
        waiting = still
        out.append([[f, released[f]] for f in sorted(released)])
    return out
''',
    [
        [[{"dimension": [["x", "10:00", "basic"]], "facts": [["f", "x", "10:04"]], "watermark": "10:02"}, {"dimension": [["x", "10:03", "plus"]], "facts": [], "watermark": "10:05"}]],
        [[{"dimension": [], "facts": [["f", "y", "10:00"]], "watermark": "10:01"}]],
        [[{"dimension": [["x", "10:00", "a"], ["x", "10:10", "b"]], "facts": [["f1", "x", "10:05"], ["f2", "x", "10:10"]], "watermark": "10:11"}]],
        [[{"dimension": [], "facts": [], "watermark": "10:00"}]],
        [[{"dimension": [["x", "09:00", "a"]], "facts": [["f", "x", "10:00"]], "watermark": "10:00"}, {"dimension": [["x", "09:30", "b"]], "facts": [["g", "x", "09:15"]], "watermark": "10:30"}]],
    ],
    [[], [["f", "plus"]]],
    (
        ["Hold a fact while the watermark is at or before its event_at.", "Among versions effective at or before the event, take the latest."],
        ["Giữ fact lại khi watermark chưa vượt event_at của nó.", "Trong các phiên bản có hiệu lực không muộn hơn sự kiện, lấy phiên bản muộn nhất."],
    ),
    (
        "Joining immediately would have given f the tier \"basic\"; the version effective at 10:03 "
        "arrived later. Waiting for the dimension's watermark trades latency for a correct "
        "historical join.",
        "Join ngay sẽ cho f tier \"basic\"; phiên bản có hiệu lực lúc 10:03 đến sau đó. Chờ "
        "watermark của dimension đổi độ trễ lấy một phép join lịch sử đúng.",
    ),
)

STREAM(
    "de-stream-history-repair", S, "SCD",
    ("Repairing history with a late change", "Sửa lịch sử với một thay đổi đến trễ"),
    (
        "Each change is `[entity_id, change_id, revision, effective_at, tier]`. Changes can arrive "
        "out of time order; a repeated change_id is a replay and is ignored. Rebuild each entity's "
        "history from all its changes ordered by effective_at; when two changes share an "
        "effective_at, the higher revision wins. Each version is valid from its effective_at to "
        "the next version's (`None` for the last).\n\n"
        "Return, after each batch, `[[entity_id, tier, valid_from, valid_to], ...]` sorted by "
        "entity_id, then valid_from.",
        "Mỗi thay đổi là `[entity_id, change_id, revision, effective_at, tier]`. Thay đổi có thể đến "
        "sai thứ tự thời gian; change_id lặp lại là bản gửi lại và bị bỏ qua. Dựng lại lịch sử của "
        "mỗi thực thể từ mọi thay đổi của nó, sắp theo effective_at; khi hai thay đổi có cùng "
        "effective_at thì revision cao hơn thắng. Mỗi phiên bản có hiệu lực từ effective_at của nó "
        "tới effective_at của phiên bản sau (`None` cho phiên bản cuối).\n\n"
        "Sau mỗi batch, trả về `[[entity_id, tier, valid_from, valid_to], ...]` sắp theo entity_id "
        "rồi valid_from.",
    ),
    '''
def rebuild_history(batches: list[list[list]]) -> list[list[list]]:
    seen: set[str] = set()
    changes: dict[str, dict[str, tuple[int, str]]] = {}
    out = []
    for batch in batches:
        for entity_id, change_id, revision, effective_at, tier in batch:
            if change_id in seen:
                continue
            seen.add(change_id)
            at = changes.setdefault(entity_id, {})
            if effective_at not in at or revision > at[effective_at][0]:
                at[effective_at] = (revision, tier)
        table = []
        for entity_id in sorted(changes):
            times = sorted(changes[entity_id])
            for i, t in enumerate(times):
                until = times[i + 1] if i + 1 < len(times) else None
                table.append([entity_id, changes[entity_id][t][1], t, until])
        out.append(table)
    return out
''',
    [
        [[[["x", "c1", 1, "10:00", "bronze"], ["x", "c3", 3, "10:10", "gold"]], [["x", "c2", 2, "10:05", "silver"]]]],
        [[[["x", "c1", 1, "10:00", "a"]], [["x", "c1", 1, "10:00", "a"], ["x", "c2", 2, "10:00", "b"]]]],
        [[[["y", "c1", 1, "09:00", "a"], ["x", "c2", 1, "08:00", "z"]]]],
        [[[]]],
        [[[["x", "c1", 5, "10:00", "new"]], [["x", "c0", 4, "10:00", "old"], ["x", "c9", 1, "09:00", "first"]]]],
    ],
    [
        [["x", "bronze", "10:00", "10:10"], ["x", "gold", "10:10", None]],
        [["x", "bronze", "10:00", "10:05"], ["x", "silver", "10:05", "10:10"], ["x", "gold", "10:10", None]],
    ],
    (
        ["Keep every change and rebuild the intervals after each batch; do not patch them in place.", "Revision breaks ties at the same effective_at only; it never filters an earlier time."],
        ["Giữ mọi thay đổi và dựng lại các khoảng sau mỗi batch; đừng vá tại chỗ.", "Revision chỉ phân xử khi cùng effective_at; nó không bao giờ loại một thời điểm sớm hơn."],
    ),
    (
        "A late change inside known history splits an existing interval. Rebuilding from retained "
        "changes is simpler and safer than patching published rows, and gives the same answer on "
        "replay.",
        "Một thay đổi trễ rơi vào giữa lịch sử đã biết sẽ chia đôi một khoảng hiện có. Dựng lại từ "
        "các thay đổi đã giữ đơn giản và an toàn hơn vá các dòng đã phát, và cho cùng kết quả khi "
        "chạy lại.",
    ),
)

STREAM(
    "de-stream-erasure-barrier", S, "Privacy",
    ("An erasure that replay cannot undo", "Lệnh xóa mà chạy lại không đảo ngược được"),
    (
        "Each batch is `{\"erasures\": [[tenant_id, person_id], ...], \"activity\": [[event_id, "
        "tenant_id, person_id, event_at], ...]}`. Apply erasures first: remove every visible "
        "activity of that tenant and person, and remember the pair for ever. Then add the batch's "
        "activity, except any for an erased pair, whatever its event time or id.\n\n"
        "Return, after each batch, the visible activity: `[[event_id, tenant_id], ...]` sorted by "
        "event_id.",
        "Mỗi batch là `{\"erasures\": [[tenant_id, person_id], ...], \"activity\": [[event_id, "
        "tenant_id, person_id, event_at], ...]}`. Áp dụng lệnh xóa trước: gỡ mọi hoạt động đang "
        "hiển thị của tenant và người đó, và ghi nhớ cặp này mãi mãi. Sau đó thêm hoạt động của "
        "batch, trừ mọi hoạt động của cặp đã bị xóa, bất kể event time hay id.\n\n"
        "Sau mỗi batch, trả về hoạt động đang hiển thị: `[[event_id, tenant_id], ...]` sắp theo "
        "event_id.",
    ),
    '''
def erasure_barrier(batches: list[dict]) -> list[list[list[str]]]:
    erased: set[tuple[str, str]] = set()
    visible: dict[str, tuple[str, str]] = {}
    out = []
    for batch in batches:
        for tenant_id, person_id in batch["erasures"]:
            erased.add((tenant_id, person_id))
            visible = {e: who for e, who in visible.items() if who != (tenant_id, person_id)}
        for event_id, tenant_id, person_id, _event_at in batch["activity"]:
            if (tenant_id, person_id) not in erased:
                visible[event_id] = (tenant_id, person_id)
        out.append([[e, visible[e][0]] for e in sorted(visible)])
    return out
''',
    [
        [[{"erasures": [], "activity": [["a", "t1", "p", "10:00"], ["b", "t2", "p", "10:00"]]}, {"erasures": [["t1", "p"]], "activity": [["a", "t1", "p", "10:00"], ["c", "t1", "p", "10:06"]]}]],
        [[{"erasures": [["t1", "q"]], "activity": [["a", "t1", "q", "09:00"], ["b", "t1", "r", "09:00"]]}]],
        [[{"erasures": [], "activity": [["a", "t1", "p", "10:00"]]}, {"erasures": [["t2", "p"]], "activity": []}]],
        [[{"erasures": [], "activity": []}]],
        [[{"erasures": [], "activity": [["x", "t", "p", "08:00"], ["y", "t", "q", "08:00"]]}, {"erasures": [["t", "p"], ["t", "q"]], "activity": [["z", "t", "r", "08:01"]]}]],
    ],
    [[["a", "t1"], ["b", "t2"]], [["b", "t2"]]],
    (
        ["The erased set is permanent; check it for every new row.", "Erase by tenant and person together: the same person id in another tenant is someone else."],
        ["Tập đã xóa là vĩnh viễn; kiểm tra nó với mọi dòng mới.", "Xóa theo cả tenant và người: cùng person id ở tenant khác là người khác."],
    ),
    (
        "Deleting today's rows is not enough: a replay or a late event would bring the person "
        "back. A durable barrier checked before rows enter the state keeps the erasure true.",
        "Xóa các dòng hiện có là chưa đủ: chạy lại dữ liệu hoặc sự kiện đến trễ sẽ đưa người đó "
        "quay lại. Một rào chắn lưu bền, được kiểm tra trước khi dòng vào state, giữ cho lệnh xóa "
        "luôn đúng.",
    ),
)

STREAM(
    "de-stream-snapshot-cutover", S, "CDC",
    ("From snapshot to log at the fence", "Từ snapshot sang log tại hàng rào"),
    (
        "`snapshot` is `[[entity_id, label], ...]`, taken consistently at log position `fence`. Each "
        "batch is a list of log changes `[position, entity_id, op, label]` (op \"I\", \"U\" or \"D\"). "
        "Start from the snapshot; apply only changes with a position greater than the last "
        "applied one (starting at `fence`), in order; a delete removes the key.\n\n"
        "Return the target first after loading the snapshot, then after each batch: "
        "`[[entity_id, label], ...]` sorted by entity_id.",
        "`snapshot` là `[[entity_id, label], ...]`, được chụp nhất quán tại vị trí log `fence`. Mỗi "
        "batch là danh sách thay đổi trong log `[position, entity_id, op, label]` (op \"I\", \"U\" "
        "hoặc \"D\"). Bắt đầu từ snapshot; chỉ áp dụng thay đổi có position lớn hơn vị trí đã áp "
        "dụng cuối cùng (bắt đầu bằng `fence`), theo thứ tự; delete xóa khóa.\n\n"
        "Trả về bảng đích đầu tiên sau khi nạp snapshot, rồi sau mỗi batch: `[[entity_id, label], "
        "...]` sắp theo entity_id.",
    ),
    '''
def snapshot_then_log(fence: int, snapshot: list[list[str]], batches: list[list[list]]) -> list[list[list]]:
    target = dict((e, label) for e, label in snapshot)
    applied = fence
    out = [[[e, target[e]] for e in sorted(target)]]
    for batch in batches:
        for position, entity_id, op, label in batch:
            if position <= applied:
                continue
            applied = position
            if op == "D":
                target.pop(entity_id, None)
            else:
                target[entity_id] = label
        out.append([[e, target[e]] for e in sorted(target)])
    return out
''',
    [
        [40, [["x", "B"]], [[[39, "x", "U", "B"], [41, "x", "U", "C"], [42, "y", "I", "D"]]]],
        [10, [], [[[5, "a", "I", "old"], [11, "a", "I", "new"]], [[11, "a", "I", "new"], [12, "a", "D", None]]]],
        [0, [["p", "1"], ["q", "2"]], [[[1, "q", "D", None]]]],
        [7, [["z", "z"]], [[]]],
        [100, [["k", "v1"]], [[[100, "k", "U", "v0"], [101, "k", "U", "v2"]], [[99, "k", "D", None], [102, "m", "I", "w"]]]],
    ],
    [[["x", "B"]], [["x", "C"], ["y", "D"]]],
    (
        ["The fence is the snapshot's position: changes at or before it are already in the snapshot.", "Track the last applied position so replayed log entries are skipped too."],
        ["Hàng rào là vị trí của snapshot: thay đổi tại hoặc trước nó đã nằm trong snapshot.", "Theo dõi vị trí đã áp dụng cuối để bỏ qua cả các mục log gửi lại."],
    ),
    (
        "Without the fence, change 39 would be applied on top of a snapshot that already contains "
        "it; with a non-idempotent change that corrupts the target. The fence ties the two halves "
        "together exactly once.",
        "Không có hàng rào, thay đổi 39 sẽ được áp dụng lên một snapshot đã chứa nó; với thay đổi "
        "không idempotent thì bảng đích bị hỏng. Hàng rào nối hai nửa với nhau đúng một lần.",
    ),
)

STREAM(
    "de-stream-rolling-state", S, "State sizing",
    ("Exactly what a rolling count keeps", "Chính xác những gì phép đếm cuộn giữ lại"),
    (
        "Each batch is `{\"rows\": [[event_id, key, event_at], ...], \"watermark\": \"HH:MM\"}`. Before "
        "the rows, drop any row with `event_at <=` the previous watermark (none before the first). "
        "Keep each accepted event once (a repeated id still in state is ignored). After the rows, "
        "evict events with `event_at <= watermark - 10 min`.\n\n"
        "Return, after each batch, the events still held per key: `[[key, active_count], ...]` "
        "sorted by key, leaving out keys at 0.",
        "Mỗi batch là `{\"rows\": [[event_id, key, event_at], ...], \"watermark\": \"HH:MM\"}`. Trước "
        "các dòng, bỏ mọi dòng có `event_at <=` watermark trước đó (batch đầu không có). Mỗi sự "
        "kiện đã nhận chỉ giữ một lần (id lặp lại khi còn trong state thì bị bỏ qua). Sau các dòng, "
        "xóa các sự kiện có `event_at <= watermark - 10 phút`.\n\n"
        "Sau mỗi batch, trả về số sự kiện còn giữ của mỗi khóa: `[[key, active_count], ...]` sắp "
        "theo key, bỏ các khóa bằng 0.",
    ),
    '''
def rolling_active(batches: list[dict]) -> list[list[list]]:
    def minutes(t: str) -> int:
        return int(t[:2]) * 60 + int(t[3:5])

    previous = None
    held: dict[str, tuple[str, int]] = {}
    out = []
    for batch in batches:
        for event_id, key, event_at in batch["rows"]:
            t = minutes(event_at)
            if previous is not None and t <= previous:
                continue
            if event_id not in held:
                held[event_id] = (key, t)
        watermark = minutes(batch["watermark"])
        held = {e: kt for e, kt in held.items() if kt[1] > watermark - 10}
        previous = watermark
        counts: dict[str, int] = {}
        for key, _t in held.values():
            counts[key] = counts.get(key, 0) + 1
        out.append([[k, counts[k]] for k in sorted(counts)])
    return out
''',
    [
        [[{"rows": [["a", "k", "10:00"], ["b", "k", "10:04"]], "watermark": "10:05"}, {"rows": [["c", "k", "10:11"]], "watermark": "10:12"}, {"rows": [], "watermark": "10:15"}]],
        [[{"rows": [["a", "k", "10:00"], ["a", "k", "10:01"]], "watermark": "10:02"}]],
        [[{"rows": [["a", "k", "10:00"]], "watermark": "10:05"}, {"rows": [["b", "k", "10:05"], ["c", "j", "10:06"]], "watermark": "10:06"}]],
        [[{"rows": [], "watermark": "10:00"}]],
        [[{"rows": [["a", "x", "09:00"], ["b", "y", "09:05"]], "watermark": "09:30"}, {"rows": [["c", "x", "09:31"]], "watermark": "09:31"}]],
    ],
    [[["k", 2]], [["k", 2]], [["k", 1]]],
    (
        ["Two different cutoffs: rows at or before the previous watermark are dropped on arrival; held events at or before watermark - 10 are evicted after the batch.", "Count from what is held, not from a running total."],
        ["Hai ngưỡng khác nhau: dòng không muộn hơn watermark trước bị bỏ khi đến; sự kiện đang giữ không muộn hơn watermark - 10 bị xóa sau batch.", "Đếm từ những gì đang giữ, không từ một tổng cộng dồn."],
    ),
    (
        "State size is what the watermark lets you keep: here at most ten minutes of events per "
        "key. Writing it out exactly is how you size state before production does it for you.",
        "Kích thước state là những gì watermark cho phép giữ: ở đây tối đa mười phút sự kiện cho mỗi "
        "khóa. Tính chính xác nó là cách ước lượng state trước khi production tự cho bạn biết.",
    ),
)

STREAM(
    "de-stream-transaction-buffer", S, "CDC",
    ("Applying a transaction only when complete", "Chỉ áp dụng giao dịch khi đã đủ"),
    (
        "Each batch is `{\"changes\": [[tx_id, seq, entity_id, label], ...], \"commits\": [[tx_id, "
        "expected_count], ...]}`. Buffer changes by transaction and sequence; record each commit's "
        "expected count. After each batch, apply every committed, not-yet-applied transaction "
        "whose changes 1..N are all buffered: apply them together, in seq order. A transaction "
        "is applied once; replays of it change nothing.\n\n"
        "Return, after each batch, the target: `[[entity_id, label], ...]` sorted by entity_id.",
        "Mỗi batch là `{\"changes\": [[tx_id, seq, entity_id, label], ...], \"commits\": [[tx_id, "
        "expected_count], ...]}`. Đưa thay đổi vào bộ đệm theo giao dịch và số thứ tự; ghi lại số "
        "lượng mong đợi của mỗi commit. Sau mỗi batch, áp dụng mọi giao dịch đã commit, chưa áp "
        "dụng, có đủ các thay đổi 1..N trong bộ đệm: áp dụng chúng cùng nhau, theo thứ tự seq. Mỗi "
        "giao dịch chỉ áp dụng một lần; gửi lại không thay đổi gì.\n\n"
        "Sau mỗi batch, trả về bảng đích: `[[entity_id, label], ...]` sắp theo entity_id.",
    ),
    '''
def apply_transactions(batches: list[dict]) -> list[list[list[str]]]:
    buffered: dict[str, dict[int, tuple[str, str]]] = {}
    expected: dict[str, int] = {}
    applied: set[str] = set()
    target: dict[str, str] = {}
    out = []
    for batch in batches:
        for tx_id, seq, entity_id, label in batch["changes"]:
            buffered.setdefault(tx_id, {})[seq] = (entity_id, label)
        for tx_id, count in batch["commits"]:
            expected[tx_id] = count
        for tx_id, count in expected.items():
            parts = buffered.get(tx_id, {})
            if tx_id in applied or any(s not in parts for s in range(1, count + 1)):
                continue
            for s in range(1, count + 1):
                entity_id, label = parts[s]
                target[entity_id] = label
            applied.add(tx_id)
        out.append([[e, target[e]] for e in sorted(target)])
    return out
''',
    [
        [[{"changes": [["t", 1, "x", "A"]], "commits": []}, {"changes": [["t", 2, "y", "B"]], "commits": [["t", 2]]}, {"changes": [["t", 1, "x", "A"]], "commits": [["t", 2]]}]],
        [[{"changes": [], "commits": [["t", 1]]}, {"changes": [["t", 1, "x", "late"]], "commits": []}]],
        [[{"changes": [["t", 1, "x", "first"], ["t", 2, "x", "second"]], "commits": [["t", 2]]}]],
        [[{"changes": [], "commits": []}]],
        [[{"changes": [["a", 1, "k", "1"], ["b", 1, "k", "2"]], "commits": [["b", 1]]}, {"changes": [], "commits": [["a", 1]]}]],
    ],
    [[], [["x", "A"], ["y", "B"]], [["x", "A"], ["y", "B"]]],
    (
        ["A commit can arrive before the changes it covers (case 2).", "Mark a transaction applied, so a replayed commit does not apply it again."],
        ["Commit có thể đến trước các thay đổi mà nó bao phủ (case 2).", "Đánh dấu giao dịch đã áp dụng, để commit gửi lại không áp dụng nó lần nữa."],
    ),
    (
        "Readers must never see half a transaction. Buffering until the commit and every change "
        "are present keeps source transactions atomic downstream; the order transactions commit "
        "in decides the result (case 5).",
        "Người đọc không bao giờ được thấy một nửa giao dịch. Đệm lại cho tới khi có commit và đủ "
        "mọi thay đổi giữ cho giao dịch của nguồn nguyên tử ở phía sau; thứ tự commit của các giao "
        "dịch quyết định kết quả (case 5).",
    ),
)
