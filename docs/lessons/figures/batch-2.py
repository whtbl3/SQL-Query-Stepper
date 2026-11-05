"""The second figures of the three courses (spec 047): B10 three-valued logic, B19 paging,
I01 one-to-many and many-to-many, I07 the manager tree, I15 JOIN beside UNION, I16 set
operations, A01 one flat table split, A18 deleting a referenced row, A27 an index, A32 a
view, A38 SQL injection, A43 a recursive CTE, A45 gaps and islands.

    python3 docs/lessons/figures/batch-2.py

The manager tree (I07) shows DuckDB's employees, for the query its lesson file names.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import C, Fig, K  # noqa: E402

W = 640
TRUTH = {"TRUE": "success", "FALSE": "error", "NULL": "faint"}


def cell(f, x, y, w, h, value, size=12):
    tone = TRUTH.get(value)
    if tone:
        soft = {"success": "success-soft", "error": "error-soft", "faint": "surface"}[tone]
        f.rect(x, y, w, h, C(soft), C(tone), 5, dash="3 3" if value == "NULL" else None)
        f.text(x + w / 2, y + h / 2 + 4, value, size, C(tone), "middle", 700, code=True)
    else:
        f.rect(x, y, w, h, C("surface-3"), None, 5)
        f.text(x + w / 2, y + h / 2 + 4, value, size, C("text"), "middle", 700, code=True)


# B10 · AND and OR with NULL; WHERE keeps only TRUE.
def three_valued() -> None:
    f = Fig(W, 300)
    vals = ["TRUE", "FALSE", "NULL"]
    AND = {
        ("TRUE", "TRUE"): "TRUE",
        ("TRUE", "FALSE"): "FALSE",
        ("TRUE", "NULL"): "NULL",
        ("FALSE", "TRUE"): "FALSE",
        ("FALSE", "FALSE"): "FALSE",
        ("FALSE", "NULL"): "FALSE",
        ("NULL", "TRUE"): "NULL",
        ("NULL", "FALSE"): "FALSE",
        ("NULL", "NULL"): "NULL",
    }
    OR = {
        ("TRUE", "TRUE"): "TRUE",
        ("TRUE", "FALSE"): "TRUE",
        ("TRUE", "NULL"): "TRUE",
        ("FALSE", "TRUE"): "TRUE",
        ("FALSE", "FALSE"): "FALSE",
        ("FALSE", "NULL"): "NULL",
        ("NULL", "TRUE"): "TRUE",
        ("NULL", "FALSE"): "NULL",
        ("NULL", "NULL"): "NULL",
    }
    for t, (name, table) in enumerate((("AND", AND), ("OR", OR))):
        x0 = 24 + t * 312
        cw, ch = 64, 32
        cell(f, x0, 20, cw, ch, name)
        for j, v in enumerate(vals):
            cell(f, x0 + (j + 1) * (cw + 6), 20, cw, ch, v, 11)
            cell(f, x0, 20 + (j + 1) * (ch + 6), cw, ch, v, 11)
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                cell(f, x0 + (j + 1) * (cw + 6), 20 + (i + 1) * (ch + 6), cw, ch, table[(a, b)], 11)
    f.text(
        24,
        200,
        "NULL là “không biết”: FALSE AND NULL vẫn là FALSE, TRUE OR NULL vẫn là TRUE;",
        12,
        C("text-2"),
    )
    f.text(24, 220, "còn lại, có NULL thì kết quả cũng không biết.", 12, C("text-2"))
    f.rect(24, 240, W - 48, 44, C("surface-2"), C("line-2"), 8)
    f.text(40, 267, "WHERE chỉ giữ dòng có điều kiện là", 12, C("text-2"))
    cell(f, 284, 250, 56, 24, "TRUE", 11)
    f.text(352, 267, "; dòng FALSE và dòng NULL đều bị loại.", 12, C("text-2"))
    f.save("basic-10", "logic-ba-gia-tri")


# B19 · twelve rows in order, cut into pages of five by OFFSET and LIMIT.
def paging() -> None:
    f = Fig(W, 290)
    pages = [
        (0, 5, "trang 1", "OFFSET 0"),
        (5, 5, "trang 2", "OFFSET 5"),
        (10, 2, "trang 3", "OFFSET 10"),
    ]
    tones = [K("from"), K("select"), K("order")]
    f.text(24, 24, "12 dòng đã sắp xếp (ORDER BY … có thứ tự duy nhất)", 12, C("muted"))
    for k in range(12):
        p = 0 if k < 5 else 1 if k < 10 else 2
        x = 24 + k * 49
        f.rect(x, 36, 43, 34, C("surface-2"), tones[p], 6)
        f.text(x + 21, 58, str(k + 1), 13, C("text"), "middle", 700, code=True)
    for p, (start, n, name, off) in enumerate(pages):
        x1 = 24 + start * 49
        x2 = 24 + (start + n) * 49 - 6
        f.path(f"M{x1} 80 v8 H{x2} v-8", tones[p])
        f.text((x1 + x2) / 2, 108, name, 12, tones[p], "middle", 700)
        f.text((x1 + x2) / 2, 128, f"{off} LIMIT 5", 11, C("text-2"), "middle", code=True)
    f.text(24 + 10 * 49 + 40, 150, "chỉ còn 2 dòng", 11, C("muted"), "middle")
    f.rect(24, 176, W - 48, 50, C("surface-2"), C("line-2"), 8)
    f.text(40, 206, "Trang n:  OFFSET (n − 1) × 5  LIMIT 5", 13, C("text"), code=True)
    f.text(
        24,
        256,
        "Thứ tự không duy nhất thì giữa hai lần chạy, một dòng có thể nhảy sang trang khác.",
        12,
        C("muted"),
    )
    f.save("basic-19", "phan-trang")


# I01 · one customer has many orders; an order has many products and a product is in many
# orders, through order_items.
def relations() -> None:
    f = Fig(W, 300)
    f.text(24, 24, "Một – nhiều", 13, C("text"), weight=700)
    f.box(24, 52, 120, 40, ["khách hàng"], C("surface-2"), K("from"), C("text"), 12)
    for k in range(3):
        f.box(220, 36 + k * 30, 100, 24, [f"đơn {k + 1}"], C("surface-2"), K("join"), C("text"), 11)
        f.line(144, 72, 220, 48 + k * 30, K("join"), sw=1.2)
    f.text(24, 140, "orders.customer_id trỏ về một khách;", 12, C("text-2"))
    f.text(24, 158, "một khách có nhiều đơn.", 12, C("text-2"))
    f.line(350, 20, 350, 280, C("line"), sw=1)
    x = 370
    f.text(x, 24, "Nhiều – nhiều, qua bảng nối", 13, C("text"), weight=700)
    orders = ["đơn 5", "đơn 26"]
    prods = ["sản phẩm 13", "sản phẩm 14", "sản phẩm 8"]
    for k, o in enumerate(orders):
        f.box(x, 50 + k * 90, 72, 30, [o], C("surface-2"), K("from"), C("text"), 11)
    for k, p in enumerate(prods):
        f.box(x + 168, 40 + k * 60, 78, 30, [p], C("surface-2"), K("join"), C("text"), 10)
    links = [(0, 2), (1, 0), (1, 1)]
    for o, p in links:
        f.line(x + 72, 65 + o * 90, x + 168, 55 + p * 60, C("accent"), sw=1.2)
    f.rect(x + 86, 210, 140, 30, C("accent-soft"), C("accent"), 6)
    f.text(x + 156, 230, "order_items", 12, C("accent"), "middle", 700, code=True)
    f.text(x, 268, "mỗi dòng order_items là một đường nối", 12, C("text-2"))
    f.save("intermediate-01", "mot-nhieu-nhieu-nhieu")


# I07 · the manager tree of the course's employees: each employee's manager_id points at
# the row of their manager in the same table.
def tree() -> None:
    f = Fig(W, 330)
    names = {
        1: "Quân",
        2: "Hà",
        3: "Nam",
        4: "Lan",
        5: "Thịnh",
        6: "Mai",
        7: "Long",
        8: "Tuấn",
        9: "Hương",
        10: "Huy",
        11: "Tâm",
        12: "Ngọc",
        13: "Bảo",
        14: "Linh",
        15: "Phúc",
        16: "Ánh",
        17: "Khoa",
    }
    kids = {
        1: [2, 3, 4, 5],
        2: [6, 7, 8],
        3: [10, 11, 17],
        4: [13, 14],
        5: [15, 16],
        8: [9],
        10: [12],
    }
    pos = {1: (320, 40)}
    for i, m in enumerate(kids[1]):
        pos[m] = (80 + i * 160, 120)
    for m in kids[1]:
        cx = pos[m][0]
        children = kids.get(m, [])
        for j, c in enumerate(children):
            pos[c] = (cx + (j - (len(children) - 1) / 2) * 52, 200)
    pos[9] = (pos[8][0], 280)
    pos[12] = (pos[10][0], 280)
    for m, cs in kids.items():
        for c in cs:
            (x1, y1), (x2, y2) = pos[m], pos[c]
            f.path(f"M{x1} {y1 + 20} V{(y1 + y2) / 2 + 10} H{x2} V{y2 - 20}", C("line-2"), sw=1.2)
    for e, (x, y) in pos.items():
        level = 0 if e == 1 else 1 if e in kids[1] else 3 if e in (9, 12) else 2
        tone = [K("from"), K("join"), K("group"), K("order")][level]
        f.rect(x - 23, y - 20, 46, 40, C("surface-2"), tone, 7)
        f.text(x, y - 3, str(e), 13, C("text"), "middle", 700, code=True)
        f.text(x, y + 13, names[e], 9, C("text-2"), "middle")
    f.text(368, 36, "manager_id:", 11, C("muted"), code=True)
    f.text(454, 36, "NULL", 11, C("muted"), code=True)
    f.text(368, 52, "người đứng đầu", 11, C("muted"))
    f.text(
        24,
        322,
        "Mỗi nhân viên: manager_id là employee_id của người quản lý, trong chính bảng employees.",
        11,
        C("muted"),
    )
    f.save("intermediate-07", "cay-quan-ly")


# I15 · JOIN puts columns side by side; UNION stacks rows of the same columns.
def join_union() -> None:
    f = Fig(W, 270)

    def grid(x, y, cols, rows, tone, label=None):
        cw, rh = 52, 24
        if label:
            f.text(x, y - 8, label, 11, C("muted"))
        for j in range(cols):
            for i in range(rows):
                f.rect(x + j * cw, y + i * rh, cw - 4, rh - 4, C("surface-2"), tone, 4)
        return x + cols * cw, y + rows * rh

    f.text(24, 24, "JOIN: ghép ngang", 13, C("text"), weight=700)
    grid(24, 50, 2, 3, K("from"), "A")
    grid(144, 50, 2, 3, K("join"), "B")
    f.arrow(252, 84, 286, 84, C("line-2"))
    grid(296, 50, 2, 3, K("from"))
    grid(400, 50, 2, 3, K("join"))
    f.text(516, 84, "thêm cột", 12, C("text-2"))
    f.line(24, 136, W - 24, 136, C("line"), sw=1)
    f.text(24, 162, "UNION: xếp dọc", 13, C("text"), weight=700)
    grid(24, 186, 2, 2, K("from"), "A")
    grid(144, 186, 2, 2, K("setop"), "B")
    f.arrow(252, 210, 286, 210, C("line-2"))
    grid(296, 176, 2, 2, K("from"))
    grid(296, 224, 2, 2, K("setop"))
    f.text(416, 214, "thêm dòng; cùng số cột,", 12, C("text-2"))
    f.text(416, 232, "cột tương ứng cùng kiểu", 12, C("text-2"))
    f.save("intermediate-15", "join-va-union")


# I16 · two sets: UNION, INTERSECT and EXCEPT.
def set_ops() -> None:
    f = Fig(W, 230)
    a, b = ["1", "2", "3", "4"], ["3", "4", "5"]
    f.text(24, 24, "A", 12, C("muted"))
    f.text(24, 74, "B", 12, C("muted"))
    for k, v in enumerate(a):
        f.box(44 + k * 40, 8, 34, 26, [v], C("surface-2"), K("from"), C("text"), 12, code=True)
    for k, v in enumerate(b):
        f.box(
            44 + (k + 2) * 40, 58, 34, 26, [v], C("surface-2"), K("join"), C("text"), 12, code=True
        )
    results = [
        ("UNION", ["1", "2", "3", "4", "5"], "có ở A hoặc B"),
        ("INTERSECT", ["3", "4"], "có ở cả hai"),
        ("EXCEPT", ["1", "2"], "có ở A, không có ở B"),
    ]
    for i, (op, vals, what) in enumerate(results):
        y = 112 + i * 38
        f.text(24, y + 18, f"A {op} B", 12, C("text"), weight=700, code=True)
        for k, v in enumerate(vals):
            f.box(
                170 + k * 40,
                y,
                34,
                26,
                [v],
                C("accent-soft"),
                C("accent"),
                C("accent"),
                12,
                700,
                code=True,
            )
        f.text(380, y + 18, what, 12, C("text-2"))
    f.save("intermediate-16", "phep-toan-tap-hop")


# A01 · one flat sheet repeats the customer on every line; split into entities, each fact
# is kept once.
def split() -> None:
    f = Fig(W, 330)
    f.text(24, 22, "Một bảng phẳng", 13, C("text"), weight=700)
    cols = ["đơn", "khách", "điện thoại", "sản phẩm", "giá"]
    rows = [
        ["5", "Dung", "0987…", "Nova 5", "5990"],
        ["5", "Dung", "0987…", "Tai nghe Q2", "650"],
        ["25", "Dung", "0987…", "Tai nghe Q2", "650"],
    ]
    cw = [50, 70, 90, 110, 60]
    x = 24
    for j, c in enumerate(cols):
        f.text(x + 8, 46, c, 11, C("muted"))
        for i, r in enumerate(rows):
            rep = j in (1, 2) or (j in (3, 4) and r[3] == "Tai nghe Q2")
            f.rect(
                x,
                54 + i * 28,
                cw[j] - 4,
                24,
                C("trace") if False else (C("surface-2")),
                C("trace") if rep else C("line-2"),
                4,
            )
            f.text(x + 8, 70 + i * 28, r[j], 11, C("text"))
        x += cw[j]
    f.text(x + 10, 74, "khách, điện thoại", 11, C("trace"))
    f.text(x + 10, 90, "và sản phẩm lặp lại:", 11, C("trace"))
    f.text(x + 10, 106, "sửa một chỗ, sót chỗ khác", 11, C("trace"))
    f.arrow(320, 150, 320, 176, C("line-2"))
    f.text(24, 200, "Tách thành thực thể: mỗi điều ghi một lần", 13, C("text"), weight=700)
    ents = [
        ("customers", ["Dung, 0987…"], K("from")),
        ("orders", ["5 → Dung", "25 → Dung"], K("join")),
        ("products", ["Nova 5: 5990", "Tai nghe Q2: 650"], K("group")),
        ("order_items", ["5: Nova 5", "5: Tai nghe Q2", "25: Tai nghe Q2"], K("select")),
    ]
    for i, (name, lines, tone) in enumerate(ents):
        x = 24 + i * 150
        f.rect(x, 214, 140, 104, C("surface-2"), tone, 8)
        f.text(x + 10, 234, name, 12, tone, weight=700, code=True)
        for k, s in enumerate(lines):
            f.text(x + 10, 256 + k * 18, s, 11, C("text-2"))
    f.save("advanced-01", "tach-thuc-the")


# A18 · deleting a customer who still has orders: blocked, CASCADE, or SET NULL.
def on_delete() -> None:
    f = Fig(W, 280)
    f.text(24, 24, "DELETE dòng cha 1, còn 2 dòng con trỏ tới nó qua cha_id", 13, C("text"), weight=700)
    opts = [
        (
            "Mặc định: chặn",
            "error",
            ["lệnh bị từ chối", "cha và 2 con còn nguyên"],
            ["7", "đơn", "đơn"],
            [True, True, True],
        ),
        (
            "ON DELETE CASCADE",
            "trace",
            ["dòng cha bị xóa", "2 dòng con cũng bị xóa theo"],
            ["7", "đơn", "đơn"],
            [False, False, False],
        ),
        (
            "ON DELETE SET NULL",
            "accent",
            ["dòng cha bị xóa", "2 dòng con còn, cha_id = NULL"],
            ["7", "NULL", "NULL"],
            [False, True, True],
        ),
    ]
    for i, (title, tone, notes, labels, kept) in enumerate(opts):
        x = 24 + i * 204
        f.rect(x, 44, 192, 220, C("surface-2"), C(tone), 10)
        f.text(x + 12, 68, title, 12, C(tone), weight=700, code="ON" in title)
        # The customer and its two orders, kept or gone.
        f.rect(
            x + 66,
            84,
            60,
            28,
            C("surface-3") if kept[0] else "none",
            C(tone) if kept[0] else C("line-2"),
            6,
            dash=None if kept[0] else "4 4",
        )
        f.text(x + 96, 103, "cha 1", 11, C("text") if kept[0] else C("faint"), "middle")
        for k in range(2):
            ox = x + 24 + k * 84
            f.line(
                x + 96,
                112,
                ox + 30,
                140,
                C("line-2") if kept[0] else C("line"),
                sw=1,
                dash=None if kept[0] else "3 3",
            )
            ok = kept[k + 1]
            f.rect(
                ox,
                140,
                60,
                40,
                C("surface-3") if ok else "none",
                C(tone) if ok else C("line-2"),
                6,
                dash=None if ok else "4 4",
            )
            f.text(ox + 30, 157, "con", 11, C("text") if ok else C("faint"), "middle")
            f.text(
                ox + 30,
                172,
                "cha_id 1" if labels[k + 1] == "đơn" else "NULL",
                10,
                C("muted") if ok else C("faint"),
                "middle",
                code=True,
            )
        for k, s in enumerate(notes):
            f.text(x + 12, 214 + k * 20, s, 11, C("text-2"))
    f.save("advanced-18", "khi-xoa-dong-cha")


# A27 · without an index every row is read; an index is a sorted copy of one column, with
# where each value's row is.
def index() -> None:
    f = Fig(W, 300)
    f.text(24, 24, "Không index: đọc cả 20 dòng", 13, C("text"), weight=700)
    for k in range(20):
        x = 24 + (k % 10) * 30
        y = 40 + (k // 10) * 30
        hit = k == 13
        f.rect(
            x,
            y,
            26,
            26,
            C("accent-soft") if hit else C("surface-2"),
            C("accent") if hit else C("line-2"),
            4,
        )
    f.text(24, 120, "WHERE price = 650: kiểm tra từng dòng", 12, C("text-2"))
    f.line(340, 20, 340, 280, C("line"), sw=1)
    x = 360
    f.text(x, 24, "Có index trên price", 13, C("text"), weight=700)
    vals = ["90", "120", "150", "250", "320", "650", "…"]
    for k, v in enumerate(vals):
        y = 40 + k * 30
        hit = v == "650"
        f.rect(
            x,
            y,
            70,
            26,
            C("accent-soft") if hit else C("surface-2"),
            C("accent") if hit else C("line-2"),
            4,
        )
        f.text(
            x + 35,
            y + 18,
            v,
            12,
            C("accent") if hit else C("text-2"),
            "middle",
            700 if hit else None,
            code=True,
        )
    f.text(x, 268, "giá đã sắp xếp: tìm thẳng tới 650", 12, C("text-2"))
    f.arrow(x + 76, 40 + 5 * 30 + 13, x + 170, 40 + 5 * 30 + 13, C("accent"))
    f.rect(x + 176, 40 + 5 * 30, 80, 26, C("accent-soft"), C("accent"), 4)
    f.text(x + 216, 40 + 5 * 30 + 18, "dòng đó", 11, C("accent"), "middle")
    f.text(24, 170, "Cái giá: mỗi INSERT, UPDATE,", 12, C("muted"))
    f.text(24, 188, "DELETE phải sửa cả index.", 12, C("muted"))
    f.save("advanced-27", "index")


# A32 · a view keeps a query, not rows: each time it is read, the query runs on the tables.
def view() -> None:
    f = Fig(W, 250)
    f.rect(24, 40, 250, 120, C("surface-2"), K("select"), 10, dash="6 4")
    f.text(40, 64, "VIEW doanh_thu_thang", 12, K("select"), weight=700, code=True)
    f.text(40, 90, "SELECT tháng, SUM(…)", 11, C("text-2"), code=True)
    f.text(40, 108, "FROM orders JOIN …", 11, C("text-2"), code=True)
    f.text(40, 140, "lưu câu truy vấn, không lưu dòng", 11, C("muted"))
    for k, t in enumerate(["orders", "order_items"]):
        f.box(420, 40 + k * 64, 150, 40, [t], C("surface-2"), K("from"), C("text"), 12, code=True)
        f.arrow(278, 100, 416, 60 + k * 64, K("from"))
    f.text(
        330, 196, "mỗi lần đọc view, câu truy vấn chạy lại trên bảng gốc", 12, C("text-2"), "middle"
    )
    f.text(330, 220, "dữ liệu bảng đổi thì kết quả view đổi theo", 12, C("muted"), "middle")
    f.save("advanced-32", "view")


# A38 · glued into the SQL, what the user typed becomes code; as a parameter it stays data.
def injection() -> None:
    f = Fig(W, 290)
    f.text(24, 24, "Người dùng nhập vào ô email:", 12, C("muted"))
    f.rect(220, 8, 200, 26, C("surface-2"), C("trace"), 6)
    f.text(230, 26, "x' OR '1'='1", 12, C("trace"), code=True)
    f.text(24, 70, "Ghép chuỗi", 13, C("error"), weight=700)
    f.rect(24, 82, W - 48, 50, C("error-soft"), C("error"), 8)
    f.text(40, 104, "... WHERE email = '", 12, C("text"), code=True)
    f.text(186, 104, "x' OR '1'='1", 12, C("trace"), weight=700, code=True)
    f.text(282, 104, "'", 12, C("text"), code=True)
    f.text(
        40,
        122,
        "dấu nháy đóng chuỗi sớm: OR '1'='1' thành điều kiện, đúng với mọi dòng",
        11,
        C("error"),
    )
    f.text(24, 170, "Tham số", 13, C("success"), weight=700)
    f.rect(24, 182, W - 48, 70, C("success-soft"), C("success"), 8)
    f.text(40, 204, "... WHERE email = ?", 12, C("text"), code=True)
    f.text(40, 224, "?  =  ", 12, C("text-2"), code=True)
    f.rect(84, 210, 132, 20, C("surface-2"), C("trace"), 4)
    f.text(92, 224, "x' OR '1'='1", 12, C("trace"), code=True)
    f.text(228, 224, "cả chuỗi chỉ là một giá trị để so sánh", 11, C("success"))
    f.text(40, 244, "không khách nào có email như vậy: 0 dòng", 11, C("text-2"))
    f.save("advanced-38", "sql-injection")


# A43 · a recursive CTE: the anchor gives the first rows, each round adds rows from the
# last, and it stops when a round adds none.
def recursive() -> None:
    f = Fig(W, 250)
    rounds = [
        ("neo", ["1"]),
        ("vòng 1", ["2"]),
        ("vòng 2", ["3"]),
        ("vòng 3", ["4"]),
        ("vòng 4", ["5"]),
        ("vòng 5", []),
    ]
    for i, (name, rows) in enumerate(rounds):
        x = 24 + i * 102
        tone = K("from") if i == 0 else K("setop")
        f.text(x + 42, 28, name, 11, C("muted"), "middle")
        if rows:
            f.box(x, 40, 84, 40, rows, C("surface-2"), tone, C("text"), 14, 700, code=True)
        else:
            f.rect(x, 40, 84, 40, "none", C("line-2"), 8, dash="4 4")
            f.text(x + 42, 65, "không có", 11, C("faint"), "middle")
        if i:
            f.arrow(x - 16, 60, x - 2, 60, C("line-2"), sw=1.2)
    f.text(24, 112, "neo:  SELECT 1 AS n", 12, C("text-2"), code=True)
    f.text(24, 134, "lặp:  SELECT n + 1 FROM day WHERE n < 5", 12, C("text-2"), code=True)
    f.text(
        24,
        166,
        "Mỗi vòng chỉ đọc các dòng vòng trước vừa thêm. Điểm dừng: WHERE n < 5",
        12,
        C("text-2"),
    )
    f.text(24, 186, "làm vòng 5 không thêm dòng nào, nên đệ quy dừng.", 12, C("text-2"))
    f.rect(24, 204, W - 48, 32, C("accent-soft"), None, 6)
    f.text(36, 225, "Kết quả: gộp mọi vòng = 1, 2, 3, 4, 5", 12, C("accent"), weight=700)
    f.save("advanced-43", "cte-de-quy")


# A45 · consecutive days: a date minus its row number is the same for every day of a run.
def islands() -> None:
    f = Fig(W, 270)
    days = [1, 2, 3, 5, 6, 9]
    heads = ["ngày", "số thứ tự", "ngày − số thứ tự"]
    for j, h in enumerate(heads):
        f.text(24, 40 + j * 44, h, 11, C("muted"))
    tones = {0: K("from"), 1: K("select"), 3: K("order")}
    for k, d in enumerate(days):
        x = 150 + k * 76
        g = d - (k + 1)
        f.box(x, 22, 60, 28, [f"{d:02d}/12"], C("surface-2"), C("line-2"), C("text"), 11, code=True)
        f.box(x, 66, 60, 28, [str(k + 1)], C("surface-2"), C("line-2"), C("text-2"), 11, code=True)
        f.box(x, 110, 60, 28, [str(g)], C("surface-2"), tones[g], tones[g], 12, 700, code=True)
    groups = [(0, 3, 0, "chuỗi 3 ngày"), (3, 5, 1, "chuỗi 2 ngày"), (5, 6, 3, "1 ngày")]
    for a, b, g, name in groups:
        x1, x2 = 150 + a * 76, 150 + (b - 1) * 76 + 60
        f.path(f"M{x1} 148 v8 H{x2} v-8", tones[g])
        f.text((x1 + x2) / 2, 174, name, 12, tones[g], "middle", 700)
    f.text(
        24,
        210,
        "Ngày liên tiếp tăng cùng nhịp với số thứ tự, nên hiệu không đổi trong một chuỗi.",
        12,
        C("text-2"),
    )
    f.text(
        24,
        232,
        "GROUP BY hiệu này: mỗi nhóm là một chuỗi; chỗ hiệu nhảy là khoảng trống "
        "(04/12, 07–08/12).",
        12,
        C("muted"),
    )
    f.save("advanced-45", "chuoi-lien-tiep")


for draw in (
    three_valued,
    paging,
    relations,
    tree,
    join_union,
    set_ops,
    split,
    on_delete,
    index,
    view,
    injection,
    recursive,
    islands,
):
    draw()
