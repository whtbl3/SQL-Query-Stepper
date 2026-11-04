"""The first figures of the three courses (spec 047), picked by the author from the list:
B02 the shop's tables, B44 the logical order, I03 the kinds of outer join, I09 rows that
multiply, I23 a correlated subquery, I40 the window frame, A22 a transaction, A24 a deadlock.

    python3 docs/lessons/figures/batch-1.py

Pictures of real rows (I09, I23) show DuckDB's values for the query their lesson file names.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import C, Fig, K  # noqa: E402

W = 640


# ---------------------------------------------------------------------------------------
# B02 · the shop's ten tables and the keys between them. Each box: the table, its rows, its
# key columns; an arrow goes from a foreign key to the key it points at.
def tables() -> None:
    f = Fig(W, 560)
    bw = 168

    def table(x, y, name, rows, keys):
        h = 36 + 20 * len(keys)
        f.rect(x, y, bw, h, C("surface-2"), C("line-2"), 8)
        f.text(x + 12, y + 22, name, 14, C("text"), weight=600, code=True)
        f.text(x + bw - 12, y + 22, f"{rows} dòng", 11, C("muted"), "end")
        f.line(x, y + 32, x + bw, y + 32, C("line"), sw=1)
        for k, (column, kind) in enumerate(keys):
            yy = y + 50 + 20 * k
            tone = C("accent") if kind == "PK" else C("text-2")
            f.rect(
                x + 10,
                yy - 11,
                24,
                15,
                C("accent-soft") if kind == "PK" else C("surface-3"),
                None,
                3,
            )
            f.text(x + 22, yy, kind, 9, tone, "middle", 600)
            f.text(x + 42, yy, column, 12, tone, code=True)
        return (x, y, bw, h)

    emp = table(
        24,
        24,
        "employees",
        17,
        [("employee_id", "PK"), ("department_id", "FK"), ("manager_id", "FK")],
    )
    ords = table(
        236, 24, "orders", 38, [("order_id", "PK"), ("customer_id", "FK"), ("employee_id", "FK")]
    )
    cus = table(448, 24, "customers", 15, [("customer_id", "PK")])
    dep = table(24, 216, "departments", 6, [("department_id", "PK")])
    items = table(236, 216, "order_items", 65, [("order_id", "FK"), ("product_id", "FK")])
    rev = table(
        448, 216, "reviews", 20, [("review_id", "PK"), ("product_id", "FK"), ("customer_id", "FK")]
    )
    sup = table(24, 392, "suppliers", 6, [("supplier_id", "PK")])
    pro = table(
        236,
        392,
        "products",
        20,
        [("product_id", "PK"), ("category_id", "FK"), ("supplier_id", "FK")],
    )
    cat = table(448, 392, "categories", 9, [("category_id", "PK"), ("parent_id", "FK")])

    def mid_y(b, row):
        return b[1] + 50 + 20 * row - 4

    # orders → customers, orders → employees (sideways, from the FK rows).
    f.arrow(ords[0] + bw, mid_y(ords, 1), cus[0] - 2, mid_y(cus, 0))
    f.arrow(ords[0], mid_y(ords, 2), emp[0] + bw + 2, mid_y(emp, 0))
    # employees → departments (down), employees → employees (a loop on the left).
    f.arrow(emp[0] + 40, emp[1] + emp[3], dep[0] + 40, dep[1] - 2)
    f.path(f"M{emp[0]} {mid_y(emp, 2)} h-14 V{mid_y(emp, 0)} h10", C("accent"))
    f.head(emp[0] - 2, mid_y(emp, 0), 0, C("accent"))
    # order_items → orders (up), → products (down).
    f.arrow(items[0] + 60, items[1], ords[0] + 60, ords[1] + ords[3] + 2)
    f.arrow(items[0] + 60, items[1] + items[3], pro[0] + 60, pro[1] - 2)
    # reviews → customers (up), → products (down and left).
    f.arrow(rev[0] + 60, rev[1], cus[0] + 60, cus[1] + cus[3] + 2)
    f.arrow(rev[0] + 30, rev[1] + rev[3], pro[0] + bw - 20, pro[1] - 2)
    # products → suppliers, → categories; categories → categories (a loop on the right).
    f.arrow(pro[0], mid_y(pro, 2), sup[0] + bw + 2, mid_y(sup, 0))
    f.arrow(pro[0] + bw, mid_y(pro, 1), cat[0] - 2, mid_y(cat, 0))
    f.path(f"M{cat[0] + bw} {mid_y(cat, 1)} h14 V{mid_y(cat, 0)} h-10", C("accent"))
    f.head(cat[0] + bw + 2, mid_y(cat, 0), 3.14159, C("accent"))
    # months stands apart: it is joined by a date, not by a key.
    f.rect(24, 508, W - 48, 36, "none", C("line-2"), 8, dash="4 4")
    f.text(36, 531, "months", 13, C("text"), weight=600, code=True)
    f.text(
        104,
        531,
        "24 dòng, mỗi tháng một dòng: nối với các bảng khác theo ngày, không theo khóa",
        12,
        C("muted"),
    )
    f.save("basic-02", "cac-bang-va-khoa")


# ---------------------------------------------------------------------------------------
# B44 · the order a SELECT is worked through, each clause in its own colour; where rows are
# filtered (WHERE), where groups are (HAVING), and from where an alias exists.
def order() -> None:
    f = Fig(W, 300)
    steps = [
        ("FROM", "from", "lấy bảng"),
        ("WHERE", "where", "lọc dòng"),
        ("GROUP BY", "group", "gộp nhóm"),
        ("HAVING", "having", "lọc nhóm"),
        ("SELECT", "select", "chọn cột"),
        ("ORDER BY", "order", "sắp xếp"),
        ("LIMIT", "limit", "cắt bớt"),
    ]
    x0, gap, bw, y = 16, 10, 78, 92
    for i, (kw, clause, what) in enumerate(steps):
        x = x0 + i * (bw + gap)
        f.rect(x, y, bw, 64, C("surface-2"), K(clause), 10, sw=1.6)
        f.text(x + bw / 2, y + 26, str(i + 1), 11, C("muted"), "middle")
        f.text(x + bw / 2, y + 46, kw, 13, K(clause), "middle", 700, code=True)
        f.text(x + bw / 2, y + 84, what, 12, C("text-2"), "middle")
        if i:
            f.arrow(x - gap + 1, y + 32, x - 1, y + 32, C("line-2"), sw=1.2)
    # The two filters: rows before grouping, groups after.
    wx = x0 + 1 * (bw + gap) + bw / 2
    hx = x0 + 3 * (bw + gap) + bw / 2
    f.path(f"M{wx} {y - 8} V{y - 34}", K("where"))
    f.text(wx, y - 42, "từng dòng, trước khi gộp", 12, K("where"), "middle")
    f.path(f"M{hx} {y - 8} V{y - 34}", K("having"))
    f.text(hx + 18, y - 58, "từng nhóm, sau khi gộp", 12, K("having"), "middle")
    f.path(f"M{hx} {y - 34} V{y - 52}", K("having"))
    # An alias is made at SELECT: only the clauses after it can use it.
    sx = x0 + 4 * (bw + gap)
    end = x0 + 7 * (bw + gap) - gap
    f.rect(sx, 210, end - sx, 30, C("accent-soft"), None, 6)
    f.text(sx + 10, 230, "alias dùng được ở ORDER BY", 12, C("accent"))
    f.rect(x0, 210, sx - x0 - 8, 30, "none", C("line-2"), 6, dash="4 4")
    f.text(x0 + 10, 230, "chưa có alias ở WHERE, GROUP BY, HAVING", 12, C("muted"))
    f.text(
        x0, 278, "Thứ tự viết: SELECT … FROM … WHERE … — thứ tự xử lý: như trên.", 12, C("muted")
    )
    f.save("basic-44", "thu-tu-xu-ly")


# ---------------------------------------------------------------------------------------
# I03 · INNER, LEFT, RIGHT and FULL JOIN on the same two little tables: which rows each one
# keeps, and where NULL fills a side with no match.
def joins() -> None:
    f = Fig(W, 430)
    left, right = ["1", "2", "3"], ["2", "3", "4"]

    def side(x, y, title, keys, tone):
        f.text(x, y, title, 12, C("muted"))
        for k, v in enumerate(keys):
            f.rect(x, y + 10 + 26 * k, 44, 22, C("surface-2"), tone, 5)
            f.text(x + 22, y + 26 + 26 * k, v, 12, C("text"), "middle", code=True)

    side(24, 30, "trái", left, K("from"))
    side(96, 30, "phải", right, K("join"))
    f.text(24, 140, "Khóa nối: cùng số.", 12, C("muted"))
    f.text(24, 158, "1 chỉ có bên trái,", 12, C("muted"))
    f.text(24, 176, "4 chỉ có bên phải.", 12, C("muted"))

    kinds = [
        ("INNER JOIN", [("2", "2"), ("3", "3")]),
        ("LEFT JOIN", [("1", None), ("2", "2"), ("3", "3")]),
        ("RIGHT JOIN", [("2", "2"), ("3", "3"), (None, "4")]),
        ("FULL JOIN", [("1", None), ("2", "2"), ("3", "3"), (None, "4")]),
    ]
    x0 = 190
    cw = 104
    for i, (name, rows) in enumerate(kinds):
        x = x0 + i * (cw + 8)
        f.text(x + cw / 2, 40, name, 12, C("text"), "middle", 700, code=True)
        for r, (a, b) in enumerate(rows):
            y = 52 + r * 30
            for j, v in enumerate((a, b)):
                cx = x + j * (cw / 2)
                tone = K("from") if j == 0 else K("join")
                if v is None:
                    f.rect(cx + 2, y, cw / 2 - 4, 24, C("surface"), C("line-2"), 5, dash="3 3")
                    f.text(cx + cw / 4, y + 16, "NULL", 10, C("faint"), "middle", code=True)
                else:
                    f.rect(cx + 2, y, cw / 2 - 4, 24, C("surface-2"), tone, 5)
                    f.text(cx + cw / 4, y + 16, v, 12, C("text"), "middle", code=True)
        f.text(x + cw / 2, 52 + 4 * 30 + 14, f"{len(rows)} dòng", 11, C("muted"), "middle")
    # What each keeps, in words under the columns.
    notes = [
        ("chỉ dòng khớp", 0),
        ("mọi dòng bên trái", 1),
        ("mọi dòng bên phải", 2),
        ("mọi dòng hai bên", 3),
    ]
    for text, i in notes:
        f.text(x0 + i * (cw + 8) + cw / 2, 208, text, 11, C("text-2"), "middle")
    f.line(24, 236, W - 24, 236, C("line"), sw=1)
    f.rect(24, 256, 24, 18, C("surface"), C("line-2"), 4, dash="3 3")
    f.text(
        56,
        270,
        "Không có dòng khớp: các cột của bên kia thành NULL, dòng vẫn được giữ.",
        12,
        C("text-2"),
    )
    f.text(
        24,
        304,
        "RIGHT JOIN là LEFT JOIN đổi chỗ hai bảng; FULL JOIN giữ cả hai phía.",
        12,
        C("muted"),
    )
    f.rect(24, 330, W - 48, 76, C("surface-2"), C("line-2"), 8)
    f.text(40, 356, "Đếm số đơn của mỗi khách, kể cả khách chưa mua:", 12, C("text-2"))
    f.text(
        40,
        384,
        "customers LEFT JOIN orders  →  COUNT(o.order_id) cho khách chưa mua là 0",
        12,
        C("text"),
        code=True,
    )
    f.save("intermediate-03", "cac-loai-join")


# ---------------------------------------------------------------------------------------
# I09 · one order, three items: after the join its total_amount comes three times, and SUM
# counts it three times. Real rows: order 26.
def fanout() -> None:
    f = Fig(W, 330)
    f.text(24, 28, "orders", 12, C("muted"), code=True)
    f.rect(24, 38, 200, 60, C("surface-2"), K("from"), 8)
    f.text(36, 60, "order_id", 11, C("muted"), code=True)
    f.text(110, 60, "total_amount", 11, C("muted"), code=True)
    f.text(36, 84, "26", 13, C("text"), code=True)
    f.text(110, 84, "1190", 13, C("text"), weight=700, code=True)
    f.text(24, 128, "order_items", 12, C("muted"), code=True)
    for k, pid in enumerate(["13", "14", "19"]):
        f.rect(24, 138 + k * 30, 200, 26, C("surface-2"), K("join"), 6)
        f.text(36, 156 + k * 30, "26", 12, C("text"), code=True)
        f.text(110, 156 + k * 30, f"product {pid}", 12, C("text-2"), code=True)
    f.arrow(232, 120, 266, 120, C("line-2"))
    f.text(249, 108, "JOIN", 11, K("join"), "middle", 700, code=True)
    # The joined rows: the one total, three times.
    x = 276
    f.text(x, 28, "sau khi nối: 3 dòng", 12, C("muted"))
    cols = ["order_id", "product_id", "total_amount"]
    for j, c in enumerate(cols):
        f.text(x + 12 + j * 112, 56, c, 11, C("muted"), code=True)
    f.line(x, 64, W - 24, 64, C("line-2"), sw=1)
    for k, pid in enumerate(["13", "14", "19"]):
        y = 90 + k * 32
        f.text(x + 12, y, "26", 13, C("text"), code=True)
        f.text(x + 124, y, pid, 13, C("text"), code=True)
        f.rect(x + 228, y - 18, 72, 26, C("error-soft"), C("error"), 5)
        f.text(x + 264, y, "1190", 13, C("error"), "middle", 700, code=True)
    f.path(f"M{x + 310} 74 h10 V178 h-10", C("error"))
    f.text(x + 326, 130, "×3", 14, C("error"), weight=700)
    # The two sums.
    f.rect(24, 246, 284, 60, C("error-soft"), C("error"), 8)
    f.text(40, 270, "SUM(total_amount) sau khi nối", 12, C("text-2"), code=True)
    f.text(40, 294, "3570: gấp ba", 15, C("error"), weight=700)
    f.rect(332, 246, 284, 60, C("success-soft"), C("success"), 8)
    f.text(348, 270, "Tiền thật của đơn 26", 12, C("text-2"))
    f.text(348, 294, "1190", 15, C("success"), weight=700)
    f.save("intermediate-09", "nhan-dong")


# ---------------------------------------------------------------------------------------
# I23 · a correlated subquery runs again for each outer row, with that row's value in it.
def correlated() -> None:
    f = Fig(W, 300)
    f.text(24, 28, "customers (truy vấn ngoài)", 12, C("muted"))
    rows = [("1", "5"), ("2", "4"), ("3", "4")]
    for k, (cid, n) in enumerate(rows):
        y = 44 + k * 72
        f.rect(24, y, 120, 44, C("surface-2"), K("from"), 8)
        f.text(36, y + 18, "customer_id", 10, C("muted"), code=True)
        f.text(36, y + 36, cid, 14, C("text"), weight=700, code=True)
        f.arrow(150, y + 22, 196, y + 22, K("subquery"))
        f.rect(202, y, 300, 44, C("surface"), K("subquery"), 8, dash="5 4")
        f.text(214, y + 18, "SELECT COUNT(*) FROM orders o", 11, C("text-2"), code=True)
        f.text(214, y + 36, "WHERE o.customer_id = ", 11, C("text-2"), code=True)
        f.text(364, y + 36, cid, 12, K("subquery"), weight=700, code=True)
        f.arrow(508, y + 22, 548, y + 22, C("line-2"))
        f.rect(554, y + 4, 62, 36, C("accent-soft"), C("accent"), 8)
        f.text(585, y + 28, n, 15, C("accent"), "middle", 700, code=True)
    f.text(585, 28, "so_don", 11, C("muted"), "middle", code=True)
    f.text(
        24,
        270,
        "Mỗi dòng ngoài chạy lại truy vấn con một lần, với giá trị của chính dòng đó.",
        12,
        C("text-2"),
    )
    f.save("intermediate-23", "truy-van-tuong-quan")


# ---------------------------------------------------------------------------------------
# I40 · a running total with two rows on the same date: ROWS adds one row at a time, RANGE
# (the default) takes every row with the same date at once.
def frame() -> None:
    f = Fig(W, 330)
    data = [("01/12", 10), ("02/12", 20), ("02/12", 5), ("03/12", 30)]
    rows_sum = [10, 30, 35, 65]
    range_sum = [10, 35, 35, 65]
    x = 24
    f.text(x, 30, "ngày", 11, C("muted"))
    f.text(x + 72, 30, "tiền", 11, C("muted"))
    f.text(x + 196, 30, "ROWS", 12, C("text"), "middle", 700, code=True)
    f.text(x + 392, 30, "RANGE (mặc định)", 12, C("text"), "middle", 700, code=True)
    for k, (d, v) in enumerate(data):
        y = 48 + k * 50
        tie = k in (1, 2)
        f.rect(x, y, 128, 38, C("surface-2"), C("trace") if tie else C("line-2"), 6)
        f.text(x + 12, y + 24, d, 13, C("text"), code=True)
        f.text(x + 84, y + 24, str(v), 13, C("text"), code=True)
        # ROWS: the frame ends at this row.
        f.rect(x + 152, y, 88, 38, C("accent-soft") if True else "none", C("accent"), 6)
        f.text(x + 196, y + 24, str(rows_sum[k]), 14, C("accent"), "middle", 700, code=True)
        # RANGE: the frame ends at the last row with this date.
        bad = k == 1
        tone = C("trace") if tie else C("accent")
        f.rect(x + 348, y, 88, 38, C("surface-2"), tone, 6)
        f.text(x + 392, y + 24, str(range_sum[k]), 14, tone, "middle", 700, code=True)
        if bad:
            f.text(x + 448, y + 24, "đã gồm cả dòng dưới", 11, C("trace"))
    f.path(f"M{x + 136} 98 h8 V186 h-8", C("trace"))
    f.text(x, 268, "Hai dòng cùng ngày 02/12. ROWS cộng dồn từng dòng: 30 rồi 35.", 12, C("text-2"))
    f.text(x, 290, "RANGE coi các dòng cùng ngày là một: cả hai đều 35.", 12, C("text-2"))
    f.text(
        x,
        312,
        "Muốn lũy kế từng dòng: ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW.",
        12,
        C("muted"),
        code=False,
    )
    f.save("intermediate-40", "khung-rows-range")


# ---------------------------------------------------------------------------------------
# A22 · a transaction: either every statement is kept (COMMIT), or, when one fails, none
# is (ROLLBACK), and the data is as it was before BEGIN.
def transaction() -> None:
    f = Fig(W, 300)
    steps = ["BEGIN", "INSERT đơn hàng", "INSERT dòng hàng", "UPDATE tồn kho"]
    y = 40
    xs = [24, 132, 282, 432]
    widths = [92, 134, 134, 134]
    for i, s in enumerate(steps):
        f.box(xs[i], y, widths[i], 40, [s], C("surface-2"), C("line-2"), C("text"), 12, 600)
        if i:
            f.arrow(xs[i - 1] + widths[i - 1] + 2, y + 20, xs[i] - 2, y + 20, C("line-2"), sw=1.2)
    # Every statement went through: COMMIT keeps them all.
    f.path(f"M566 {y + 20} h26 V{y + 82}", C("success"))
    f.head(592, y + 84, 1.5708, C("success"))
    f.rect(472, y + 88, 144, 52, C("success-soft"), C("success"), 8)
    f.text(484, y + 110, "COMMIT", 13, C("success"), weight=700, code=True)
    f.text(484, y + 129, "lưu cả ba thay đổi", 11, C("text-2"))
    # One fails: ROLLBACK undoes the two before it, back to how it was at BEGIN.
    f.tick(560, y - 2, ok=False)
    f.path(f"M470 {y + 42} V{y + 174} H70 V{y + 46}", C("error"), dash="5 4")
    f.head(70, y + 44, -1.5708, C("error"))
    f.text(86, y + 164, "UPDATE lỗi (hết hàng) → ROLLBACK: hai INSERT cũng bị hủy", 12, C("error"), weight=600)
    f.text(86, y + 120, "về lại như trước BEGIN", 11, C("muted"))
    f.text(24, y + 222, "Không có trạng thái nửa chừng: đơn đã tạo mà tồn kho chưa trừ", 12, C("text-2"))
    f.text(24, y + 242, "không bao giờ được lưu.", 12, C("text-2"))
    f.save("advanced-22", "tat-ca-hoac-khong")


# ---------------------------------------------------------------------------------------
# A24 · a deadlock: two sessions each hold one row and wait for the other's; the DBMS
# cancels one so the other can go on.
def deadlock() -> None:
    f = Fig(W, 360)
    la, lb = 70, 230
    f.text(24, la + 4, "Phiên A", 13, C("text"), weight=700)
    f.text(24, lb + 4, "Phiên B", 13, C("text"), weight=700)
    f.line(96, la, W - 24, la, C("line"), sw=1)
    f.line(96, lb, W - 24, lb, C("line"), sw=1)
    f.text(W - 24, 28, "thời gian →", 11, C("muted"), "end")

    def event(x, y, lines, tone, fill=None):
        w = 150
        f.box(
            x, y - 22, w, 44, lines, fill or C("surface-2"), tone, C("text"), 11, None, 6, code=True
        )

    event(110, la, ["UPDATE sản phẩm 6", "khóa dòng 6"], K("from"))
    event(150, lb, ["UPDATE sản phẩm 7", "khóa dòng 7"], K("join"))
    event(300, la, ["UPDATE sản phẩm 7", "chờ B nhả dòng 7"], C("trace"))
    event(340, lb, ["UPDATE sản phẩm 6", "chờ A nhả dòng 6"], C("trace"))
    # The two waits point at each other: a cycle.
    f.path(f"M375 {la + 24} C 375 {la + 70}, 415 {lb - 70}, 415 {lb - 24}", C("trace"), dash="4 4")
    f.head(415, lb - 24, 1.5708, C("trace"))
    f.path(f"M445 {lb - 24} C 445 {lb - 70}, 405 {la + 70}, 405 {la + 24}", C("trace"), dash="4 4")
    f.head(405, la + 24, -1.5708, C("trace"))
    f.text(455, 154, "chờ nhau mãi", 12, C("trace"), weight=700)
    # The way out.
    f.tick(530, la, ok=True)
    f.text(546, la + 4, "tiếp tục", 12, C("success"))
    f.tick(530, lb, ok=False)
    f.text(546, lb + 4, "bị hủy", 12, C("error"))
    f.rect(24, 288, W - 48, 50, C("surface-2"), C("line-2"), 8)
    f.text(
        40,
        310,
        "DBMS phát hiện vòng chờ và hủy một phiên (lỗi deadlock) để phiên kia chạy tiếp.",
        12,
        C("text-2"),
    )
    f.text(40, 328, "Cách tránh: mọi giao dịch khóa các dòng theo cùng một thứ tự.", 12, C("muted"))
    f.save("advanced-24", "khoa-chet")


for draw in (tables, order, joins, fanout, correlated, frame, transaction, deadlock):
    print(draw())
