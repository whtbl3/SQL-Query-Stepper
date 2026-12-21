"""Build standalone SVG teaching diagrams for the courses.

Run from app/: backend/.venv/bin/python scripts/build_lesson_diagrams.py
The drawings are vectors: text, tables and arrows stay sharp when zoomed.
"""

import json
import textwrap
from html import escape
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "frontend/public/images/lessons"
INK = "#25382f"
MUTED = "#596b61"
GREEN = "#22694f"
PURPLE = "#665091"
ORANGE = "#a8582b"
LINE = "#d6dfd5"

SQL_COLORS = {
    INK: "ink",
    MUTED: "muted",
    GREEN: "kept",
    PURPLE: "related",
    ORANGE: "removed",
    LINE: "line",
    "#ffffff": "surface",
    "#e9f1e9": "header",
    "#e2eddf": "kept-surface",
    "#e7eee0": "kept-surface",
    "#edf3e9": "kept-surface",
    "#f0edf6": "related-surface",
    "#f3eef8": "related-surface",
    "#f8efe5": "removed-surface",
    "#d0e7d8": "kept-surface",
    "#92c3ad": "overlap",
    "#597d6c": "outline",
}

# Match the reading surfaces in frontend/src/learn/theme.css. Accent colours separate
# paths and outcomes while ordinary rows use the same muted surfaces as lesson tables.
SQL_PALETTE = {
    "ink": ("#292519", "#ecf2f1"),
    "muted": ("#5d5642", "#a2b9bc"),
    "kept": ("#236548", "#a7d5bf"),
    "related": ("#635080", "#c9b7e7"),
    "removed": ("#924940", "#e9a6a7"),
    "line": ("#e0d6bd", "#3b5f69"),
    "surface": ("#fcf9f0", "#264149"),
    "header": ("#efe8d6", "#2e4c55"),
    "kept-surface": ("#e6eadc", "#304c46"),
    "related-surface": ("#ede7f1", "#3d4358"),
    "removed-surface": ("#f5e6df", "#4e4046"),
    "overlap": ("#b3c9b6", "#638779"),
    "outline": ("#637d70", "#91b3ad"),
}


def sql_palette_css():
    light = "".join(f"--diagram-{role}:{values[0]};" for role, values in SQL_PALETTE.items())
    dark = "".join(f"--diagram-{role}:{values[1]};" for role, values in SQL_PALETTE.items())
    return f":root{{{light}}}@media (prefers-color-scheme:dark){{:root{{{dark}}}}}"


class Drawing:
    def __init__(self, name, title, description, height=720, category="SQL", *, visible_title=True):
        self.name = name
        self.themed = category == "SQL"
        top = 40 if self.themed else 0
        self.labels = 0
        self.parts = [
            (
                '<svg xmlns="http://www.w3.org/2000/svg" width="640" '
                f'height="{height - top}" viewBox="0 {top} 640 {height - top}" '
                'role="img" aria-labelledby="title description">'
            ),
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="description">{escape(description)}</desc>',
            (
                "<defs>"
                '<marker id="arrow" markerWidth="9" markerHeight="9" refX="8" '
                'refY="4.5" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
                f'<path d="M0 0 L9 4.5 L0 9" fill="{self.paint(GREEN)}"/></marker>'
                "</defs>"
            ),
            (
                "<style>text{font-family:system-ui,-apple-system,Segoe UI,sans-serif;"
                f"fill:{self.paint(INK)};font-size:21px}}"
                ".mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;"
                "font-size:19px;font-variant-numeric:tabular-nums}"
                f"{sql_palette_css() if self.themed else ''}</style>"
            ),
        ]
        if self.themed and visible_title:
            self.paragraph(28, 72, title, width=38, size=24, line_height=30, weight=650)
        elif not self.themed:
            self.parts.append(
                f'<rect x="1" y="1" width="638" height="{height - 2}" rx="20" '
                'fill="#fafbf6" stroke="#d6dfd5"/>'
            )
            self.text(28, 36, f"CHALKLINE / {category}", 14, MUTED, weight=650)
            self.paragraph(28, 72, title, width=33, size=27, line_height=34, weight=700)

    def paint(self, color):
        role = SQL_COLORS.get(color) if self.themed else None
        return f"var(--diagram-{role})" if role else color

    def text(self, x, y, value, size=21, color=INK, weight=400, mono=False):
        self.labels += 1
        css = ' class="mono"' if mono else ""
        self.parts.append(
            f'<text id="label-{self.labels}" x="{x}" y="{y}"{css} '
            f'style="font-size:{size}px;fill:{self.paint(color)};font-weight:{weight}">'
            f"{escape(str(value))}</text>"
        )

    def paragraph(self, x, y, value, width=48, size=20, color=MUTED, line_height=28, weight=400):
        lines = textwrap.wrap(value, width=width, break_long_words=False)
        for i, line in enumerate(lines):
            self.text(x, y + i * line_height, line, size, color, weight)
        return y + len(lines) * line_height

    def rect(self, x, y, w, h, fill="#ffffff", stroke=LINE, radius=12):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{self.paint(fill)}" stroke="{self.paint(stroke)}" stroke-width="1.5"/>'
        )

    def arrow(self, x1, y1, x2, y2, bend=False, dashed=False):
        route = f"M{x1} {y1} C{x1} {y2} {x2} {y1} {x2} {y2}" if bend else f"M{x1} {y1} L{x2} {y2}"
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        self.parts.append(
            f'<path d="{route}" fill="none" stroke="{self.paint(GREEN)}" '
            f'stroke-width="2" marker-end="url(#arrow)"{dash}/>'
        )

    def card(self, x, y, w, title, lines, fill="#ffffff", accent=GREEN):
        h = 54 + len(lines) * 29
        self.rect(x, y, w, h, fill)
        self.text(x + 16, y + 32, title, 21, accent, 650)
        for i, line in enumerate(lines):
            self.text(x + 16, y + 65 + i * 29, line, 19, mono=True)
        return h

    def table(self, x, y, widths, headers, rows, highlights=()):
        w = sum(widths)
        self.rect(x, y, w, 44 + len(rows) * 38, radius=10)
        self.rect(x, y, w, 44, fill="#e9f1e9", stroke="none", radius=9)
        for i, row in enumerate(rows):
            if i in highlights:
                self.rect(x + 1, y + 45 + i * 38, w - 2, 37, "#e7eee0", "none", 0)
            xx = x
            for width, cell in zip(widths, row, strict=True):
                self.text(xx + 12, y + 71 + i * 38, cell, 19, mono=True)
                xx += width
        xx = x
        for width, label in zip(widths, headers, strict=True):
            self.text(xx + 12, y + 29, label, 18, GREEN, 650)
            xx += width
        return y + 44 + len(rows) * 38

    def note(self, y, title, body, color=GREEN):
        self.rect(28, y, 584, 116, "#edf3e9", "none")
        self.text(46, y + 31, title, 21, color, 650)
        self.paragraph(46, y + 61, body, width=48, size=20, line_height=27)

    def save(self):
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / f"{self.name}.svg").write_text("\n".join(self.parts + ["</svg>\n"]))


def animate_paths(d, paths, *, vertical=False):
    d.parts.append(
        "<style>"
        ".sql-trace {opacity:0;stroke-dasharray:16 100;stroke-linecap:round}"
        "@media (prefers-reduced-motion: no-preference) {"
        ".sql-trace {animation:sql-flow 1s ease-out}"
        "@keyframes sql-flow {"
        "0% {stroke-dashoffset:16;opacity:0}"
        "15% {opacity:1}"
        "80% {opacity:1}"
        "100% {stroke-dashoffset:-100;opacity:0}"
        "}}"
        "</style>"
    )
    for x1, y1, x2, y2, color, delay in paths:
        stroke = d.paint(color)
        if vertical or x1 == x2:
            middle = (y1 + y2) // 2
            route = f"M{x1} {y1} C{x1} {middle} {x2} {middle} {x2} {y2}"
            tip = f"M{x2 - 5} {y2 - 7} L{x2} {y2} L{x2 + 5} {y2 - 7}"
        else:
            middle = (x1 + x2) // 2
            route = f"M{x1} {y1} C{middle} {y1} {middle} {y2} {x2} {y2}"
            tip = f"M{x2 - 7} {y2 - 5} L{x2} {y2} L{x2 - 7} {y2 + 5}"
        d.parts.append(
            f'<path d="{route}" fill="none" stroke="{stroke}" stroke-width="2"/>'
            f'<path class="sql-trace" d="{route}" pathLength="100" '
            f'fill="none" stroke="{stroke}" stroke-width="6" style="animation-delay:{delay}s"/>'
            f'<path d="{tip}" fill="none" stroke="{stroke}" stroke-width="2"/>'
        )


def relationships():
    d = Drawing(
        "sql-relationships",
        "PRIMARY KEY → FOREIGN KEY",
        "customer_id 1 → order_id 101, 102 → order_items (101,1), (101,2), (102,1).",
        382,
    )
    d.text(28, 129, "customers", 21, GREEN, 650, mono=True)
    d.text(225, 129, "orders", 21, GREEN, 650, mono=True)
    d.text(422, 129, "order_items", 21, GREEN, 650, mono=True)
    animate_paths(
        d,
        [
            (175, 211, 221, 211, GREEN, 0),
            (175, 211, 221, 268, GREEN, 0.2),
            (372, 211, 418, 211, GREEN, 0.95),
            (372, 211, 418, 268, GREEN, 1.1),
            (372, 268, 418, 325, PURPLE, 1.25),
        ],
    )
    d.text(28, 162, "customer_id", 18, MUTED, mono=True)
    d.text(225, 162, "order_id", 18, MUTED, mono=True)
    d.text(422, 154, "order_id,", 17, MUTED, mono=True)
    d.text(422, 177, "line_number", 17, MUTED, mono=True)
    for x, y, width, value in (
        (28, 211, 147, "1"),
        (225, 211, 147, "101"),
        (225, 268, 147, "102"),
        (422, 211, 190, "(101, 1)"),
        (422, 268, 190, "(101, 2)"),
        (422, 325, 190, "(102, 1)"),
    ):
        d.rect(x, y - 19, width, 38)
        d.text(x + 14, y + 7, value, 20, mono=True)
    d.save()


def query_flow():
    examples = [
        (
            "sql-query-flow",
            [
                ("FROM", "orders"),
                ("WHERE", "status <> 'draft'"),
                ("GROUP BY", "status"),
                ("HAVING", "COUNT(*) >= 27"),
                ("SELECT", "status, COUNT(*) AS order_count"),
                ("ORDER BY", "order_count DESC, status"),
                ("LIMIT", "2"),
            ],
        ),
        (
            "sql-inventory-flow",
            [
                ("FROM", "products"),
                ("WHERE", "stock_quantity > 0"),
                ("GROUP BY", "unit_price"),
                ("HAVING", "COUNT(*) >= 2"),
                ("SELECT", "SUM(unit_price * stock_quantity)"),
                ("ORDER BY", "inventory_value DESC, unit_price"),
            ],
        ),
    ]
    for slug, rows in examples:
        d = Drawing(
            slug,
            "FROM → WHERE → GROUP BY",
            " → ".join(f"{label} {value}" for label, value in rows),
            120 + 56 * len(rows),
        )
        animate_paths(
            d,
            [(320, 148 + 56 * i, 320, 167 + 56 * i, GREEN, i * 0.47) for i in range(len(rows) - 1)],
        )
        for i, (label, value) in enumerate(rows):
            y = 111 + 56 * i
            d.rect(28, y, 584, 37, "#e2eddf" if i == 2 else "#ffffff", radius=7)
            d.text(44, y + 26, label, 20, GREEN, 700, mono=True)
            d.text(204, y + 26, value, 19, mono=True)
        d.save()


def group_by():
    d = Drawing(
        "sql-group-by",
        "WHERE → GROUP BY → HAVING",
        "10, 11 → customer_id 1 → COUNT(*) = 2; 1 → customer_id 2 → COUNT(*) = 1.",
        336,
    )
    d.text(28, 115, "order_id", 22, GREEN, 700, mono=True)
    d.text(236, 115, "customer_id", 22, GREEN, 700, mono=True)
    d.text(452, 115, "COUNT(*) ≥ 2", 21, GREEN, 700, mono=True)
    animate_paths(
        d,
        [
            (174, 166, 232, 190, GREEN, 0.15),
            (174, 215, 232, 190, GREEN, 0.15),
            (174, 282, 232, 282, PURPLE, 0.45),
            (390, 190, 448, 190, GREEN, 1.35),
            (390, 282, 448, 282, ORANGE, 1.6),
        ],
    )
    for y, number in ((166, 10), (215, 11), (282, 1)):
        d.rect(28, y - 19, 146, 38)
        d.text(43, y + 7, number, 23, weight=600, mono=True)
    for y, customer, count, fill in (
        (190, 1, 2, "#e7eee0"),
        (282, 2, 1, "#f0edf6"),
    ):
        d.rect(236, y - 33, 154, 66, fill)
        d.text(250, y - 2, customer, 23, weight=650, mono=True)
        d.text(250, y + 23, f"COUNT(*) = {count}", 17, MUTED, mono=True)
    d.rect(452, 157, 160, 66, "#e7eee0")
    d.text(467, 198, "✓  2 ≥ 2", 23, GREEN, 650, mono=True)
    d.rect(452, 249, 160, 66, "#f8efe5")
    d.text(467, 290, "×  1 < 2", 23, ORANGE, 650, mono=True)
    d.save()


def joins():
    d = Drawing(
        "sql-join-rows",
        "ON o.customer_id = c.customer_id",
        "(101,1), (102,1) → (1,'Alex'); (103,NULL) → ∅.",
        555,
    )
    d.text(28, 129, "orders (o)", 22, GREEN, 650, mono=True)
    d.text(361, 129, "customers (c)", 22, GREEN, 650, mono=True)
    d.table(
        28,
        144,
        [120, 131],
        ["order_id", "customer_id"],
        [[101, 1], [102, 1], [103, "NULL"]],
    )
    d.table(361, 144, [139, 112], ["customer_id", "name"], [[1, "Alex"], [2, "Maya"]], [0])
    animate_paths(
        d,
        [
            (279, 207, 358, 207, GREEN, 0.1),
            (279, 245, 358, 210, GREEN, 0.5),
        ],
    )
    d.text(28, 355, "INNER JOIN", 23, GREEN, 700, mono=True)
    d.table(
        28,
        370,
        [171, 197, 216],
        ["order_id", "customer_id", "name"],
        [[101, 1, "Alex"], [102, 1, "Alex"]],
    )
    d.text(28, 531, "103 → ∅", 22, ORANGE, 650, mono=True)
    d.save()


def join_types():
    d = Drawing(
        "sql-join-types",
        "INNER / LEFT / RIGHT / FULL",
        "(101, Alex), (102, Alex); LEFT + (103, NULL); RIGHT + (NULL, Maya).",
        454,
    )
    d.parts.append(
        '<defs><clipPath id="join-left"><circle cx="0" cy="0" r="19"/></clipPath></defs>'
    )
    d.rect(28, 103, 584, 324)
    d.rect(28, 103, 584, 87, "#e9f1e9", "none", 9)
    d.text(205, 133, "order_id, name", 20, GREEN, 650, mono=True)
    d.text(205, 159, "(101, Alex)", 18, mono=True)
    d.text(205, 182, "(102, Alex)", 18, mono=True)
    d.text(350, 159, "(103, NULL)", 18, mono=True)
    d.text(475, 159, "(NULL, Maya)", 18, mono=True)
    cases = [
        ("INNER JOIN", False, False),
        ("LEFT JOIN", True, False),
        ("RIGHT JOIN", False, True),
        ("FULL JOIN", True, True),
    ]
    for i, (title, left, right) in enumerate(cases):
        y = 222 + i * 56
        d.text(43, y, title, 20, GREEN, 700, mono=True)
        left_fill = d.paint("#d0e7d8" if left else "#ffffff")
        right_fill = d.paint("#d0e7d8" if right else "#ffffff")
        overlap_fill = d.paint("#92c3ad")
        outline = d.paint("#597d6c")
        d.parts.append(
            f'<g transform="translate(56 {y + 17}) scale(.58)">'
            f'<circle cx="0" cy="0" r="19" fill="{left_fill}"/>'
            f'<circle cx="22" cy="0" r="19" fill="{right_fill}"/>'
            f'<circle cx="22" cy="0" r="19" fill="{overlap_fill}" clip-path="url(#join-left)"/>'
            f'<circle cx="0" cy="0" r="19" fill="none" stroke="{outline}" stroke-width="2"/>'
            f'<circle cx="22" cy="0" r="19" fill="none" stroke="{outline}" stroke-width="2"/>'
            "</g>"
        )
        for x, kept in ((250, True), (398, left), (535, right)):
            d.text(x, y + 5, "✓" if kept else "—", 25, GREEN if kept else MUTED, 700)
    d.save()


def left_filter():
    d = Drawing(
        "sql-left-filter",
        "LEFT JOIN: ON / WHERE",
        "Alex: completed; Maya: cancelled. ON → Maya 0. WHERE → Maya ∅.",
        510,
    )
    d.table(
        28,
        106,
        [252, 332],
        ["name", "status"],
        [["Alex", "completed"], ["Maya", "cancelled"]],
    )
    animate_paths(
        d,
        [(200, 236, 169, 274, GREEN, 0.2), (439, 236, 471, 274, PURPLE, 0.5)],
        vertical=True,
    )
    d.text(202, 260, "status = 'completed'", 18, MUTED, mono=True)
    d.text(28, 305, "ON + status", 21, GREEN, 650, mono=True)
    d.text(334, 305, "WHERE status", 21, PURPLE, 650, mono=True)
    d.table(
        28,
        320,
        [91, 187],
        ["name", "COUNT(order_id)"],
        [["Alex", 1], ["Maya", 0]],
        [1],
    )
    d.table(334, 320, [91, 187], ["name", "COUNT(order_id)"], [["Alex", 1]])
    d.text(334, 474, "Maya → ∅", 22, ORANGE, 650, mono=True)
    d.save()


def fanout():
    d = Drawing(
        "sql-join-fanout",
        "JOIN: 2 × 3 = 6",
        "40, 60 → (40,40,40,60,60,60); SUM = 300 ≠ 100.",
        430,
    )
    d.text(28, 120, "item_amount", 20, GREEN, 700, mono=True)
    d.text(248, 120, "payment_id", 20, GREEN, 700, mono=True)
    d.text(452, 120, "item_amount", 20, GREEN, 700, mono=True)
    paths = [
        (
            153,
            176 + 118 * (i // 3),
            244,
            156 + 40 * i,
            GREEN if i < 3 else PURPLE,
            0.14 * i,
        )
        for i in range(6)
    ]
    paths += [
        (
            372,
            156 + 40 * i,
            448,
            156 + 40 * i,
            GREEN if i < 3 else PURPLE,
            1.03 + 0.14 * i,
        )
        for i in range(6)
    ]
    animate_paths(d, paths)
    for y, value, color in ((176, 40, GREEN), (294, 60, PURPLE)):
        d.rect(28, y - 21, 125, 42)
        d.text(48, y + 8, value, 24, color, 650, mono=True)
    for i in range(6):
        y = 156 + 40 * i
        fill = "#e7eee0" if i < 3 else "#f0edf6"
        d.rect(248, y - 17, 124, 34, fill, radius=6)
        d.text(266, y + 7, 1 + i % 3, 20, mono=True)
        d.rect(452, y - 17, 160, 34, fill, radius=6)
        d.text(468, y + 7, 40 if i < 3 else 60, 20, mono=True)
    d.text(28, 406, "SUM = 100", 21, GREEN, 650, mono=True)
    d.text(452, 406, "SUM = 300", 21, ORANGE, 650, mono=True)
    d.save()


def ranking():
    d = Drawing(
        "sql-ranking",
        "ROW_NUMBER / RANK / DENSE_RANK",
        "90,90,75,60 → RANK: 1,1,3,4; DENSE_RANK: 1,1,2,3.",
        405,
    )
    d.text(28, 119, "ORDER BY score DESC", 20, GREEN, 650, mono=True)
    d.table(
        28,
        136,
        [120, 154, 130, 180],
        ["score", "ROW_NUMBER", "RANK", "DENSE_RANK"],
        [[90, 1, 1, 1], [90, 2, 1, 1], [75, 3, 3, 2], [60, 4, 4, 3]],
        [0, 1],
    )
    d.text(40, 371, "≤ 2   →", 20, GREEN, 650, mono=True)
    for x, total in ((160, 2), (314, 2), (444, 3)):
        d.text(x, 371, total, 21, PURPLE, 650, mono=True)
    d.save()


def window_frame():
    d = Drawing(
        "sql-window-frame",
        "AVG() OVER (…)",
        "10,20,30,40,50. CURRENT ROW 4 → (20 + 30 + 40) / 3 = 30.",
        337,
    )
    d.text(28, 118, "ROWS BETWEEN 2 PRECEDING AND CURRENT ROW", 20, GREEN, 650, mono=True)
    for i, value in enumerate([10, 20, 30, 40, 50], 1):
        x = 28 + (i - 1) * 118
        d.rect(x, 162, 104, 75, "#e2eddf" if 2 <= i <= 4 else "#ffffff")
        d.text(x + 30, 213, value, 29, GREEN if 2 <= i <= 4 else MUTED, 650)
        d.text(x + 46, 268, i, 20, MUTED, mono=True)
    d.parts.append(
        '<rect x="142" y="157" width="350" height="85" rx="13" fill="none" '
        f'stroke="{d.paint(GREEN)}" stroke-width="2" stroke-dasharray="5 4"/>'
        '<rect class="frame-cursor" x="24" y="155" width="112" height="89" rx="13" '
        f'fill="none" stroke="{d.paint(PURPLE)}" stroke-width="4"/>'
        "<style>.frame-cursor{opacity:0}"
        "@media (prefers-reduced-motion: no-preference){"
        ".frame-cursor{animation:frame-step 3s steps(1,end)}"
        "@keyframes frame-step{0%{opacity:1}25%{width:230px}"
        "50%{width:348px}75%{width:348px;transform:translateX(118px)}"
        "100%{opacity:0}}}</style>"
    )
    d.text(28, 311, "(20 + 30 + 40) / 3 = 30", 23, PURPLE, 650, mono=True)
    d.save()


def transaction():
    d = Drawing(
        "sql-transaction",
        "BEGIN → COMMIT / ROLLBACK",
        "A: 100 → 70, B: 20 → 50. COMMIT: (70,50); ROLLBACK: (100,20).",
        472,
    )
    animate_paths(
        d,
        [
            (320, 196, 320, 235, GREEN, 0.2),
            (250, 322, 168, 367, GREEN, 1.3),
            (390, 322, 473, 367, PURPLE, 1.3),
        ],
        vertical=True,
    )
    d.card(120, 110, 400, "BEGIN", ["A = 100     B = 20"])
    d.card(120, 239, 400, "UPDATE", ["A − 30 → 70;  B + 30 → 50"])
    d.card(28, 371, 276, "COMMIT", ["A = 70,  B = 50"], "#edf3e9")
    d.card(330, 371, 282, "ROLLBACK", ["A = 100, B = 20"], "#f3eef8", PURPLE)
    d.save()


def index_search():
    d = Drawing(
        "sql-index",
        "INDEX (customer_id, occurred_at)",
        "customer_id = 10, [2026-01-01, 2026-02-01).",
        472,
    )
    d.text(28, 119, "WHERE customer_id = 10", 22, GREEN, 650, mono=True)
    d.text(28, 151, "AND occurred_at >= '2026-01-01'", 20, mono=True)
    d.text(28, 179, "AND occurred_at <  '2026-02-01'", 20, mono=True)
    animate_paths(d, [(320, 191, 320, 231, GREEN, 0.15)])
    d.table(
        28,
        233,
        [197, 253, 134],
        ["customer_id", "occurred_at", "WHERE"],
        [
            [5, "2026-01-02", "×"],
            [10, "2026-01-01", "✓"],
            [10, "2026-01-20", "✓"],
            [10, "2026-02-01", "×"],
            [20, "2026-01-02", "×"],
        ],
        [1, 2],
    )
    d.save()


def recursion():
    d = Drawing(
        "sql-recursion",
        "WITH RECURSIVE",
        "1 → 2 → 3; path: [1] → [1,2] → [1,2,3].",
        276,
    )
    animate_paths(
        d,
        [
            (194, 173, 232, 173, GREEN, 0.2),
            (402, 173, 442, 173, GREEN, 1.25),
        ],
    )
    for x, title, depth, path in (
        (28, "1 / Maya", "depth = 0", "[1]"),
        (236, "2 / Leo", "depth = 1", "[1, 2]"),
        (446, "3 / Ava", "depth = 2", "[1, 2, 3]"),
    ):
        d.card(x, 120, 166, title, [depth, path], "#edf3e9" if x == 28 else "#ffffff")
    d.text(28, 251, "1 ∈ [1, 2, 3] → ×", 23, PURPLE, 650, mono=True)
    d.save()


def where_rows():
    d = Drawing(
        "sql-where-rows",
        "WHERE unit_price > 40",
        "30 → ×; 40 → ×; 50 → ✓.",
        303,
    )
    d.text(28, 120, "unit_price", 22, GREEN, 650, mono=True)
    d.text(236, 120, "> 40", 22, GREEN, 650, mono=True)
    d.text(452, 120, "SELECT", 22, GREEN, 650, mono=True)
    cases = [(30, "FALSE", "—"), (40, "FALSE", "—"), (50, "TRUE", "50")]
    animate_paths(
        d,
        [
            (174, 157 + 52 * i, 232, 157 + 52 * i, ORANGE if i < 2 else GREEN, i * 0.24)
            for i in range(3)
        ]
        + [(390, 261, 448, 261, GREEN, 1.5)],
    )
    for i, values in enumerate(cases):
        y = 157 + 52 * i
        for x, width, value in zip((28, 236, 452), (146, 154, 160), values, strict=True):
            d.rect(x, y - 19, width, 38, "#e7eee0" if x > 28 and i == 2 else "#ffffff")
            d.text(x + 14, y + 7, value, 23, mono=True)
    d.save()


def sort_slice():
    d = Drawing(
        "sql-sort-slice",
        "ORDER BY → OFFSET → LIMIT",
        "75, 30, 40, 50, 10 → 10, 30, 40, 50, 75 → 40, 50.",
        335,
    )
    d.text(28, 122, "unit_price", 21, GREEN, 650, mono=True)
    d.text(28, 212, "ORDER BY unit_price ASC", 21, GREEN, 650, mono=True)
    for y, values in ((137, [75, 30, 40, 50, 10]), (227, [10, 30, 40, 50, 75])):
        for i, value in enumerate(values):
            x = 28 + 118 * i
            d.rect(x, y, 104, 43, "#e7eee0" if y == 227 and i in (2, 3) else "#ffffff")
            d.text(x + 16, y + 29, value, 23, mono=True)
    d.text(28, 305, "OFFSET 2", 20, MUTED, 650, mono=True)
    d.text(265, 305, "LIMIT 2 → [40, 50]", 22, GREEN, 700, mono=True)
    d.save()


def case_routes():
    d = Drawing(
        "sql-case-routes",
        "CASE WHEN … THEN … ELSE",
        "unit_price 50 → 'High'; 40 → 'Low'.",
        271,
    )
    d.text(28, 119, "unit_price", 21, GREEN, 650, mono=True)
    d.text(225, 119, "WHEN >= 50", 21, GREEN, 650, mono=True)
    d.text(446, 119, "price_group", 21, GREEN, 650, mono=True)
    animate_paths(
        d,
        [
            (175, 160, 221, 160, GREEN, 0.15),
            (175, 219, 221, 219, PURPLE, 0.4),
            (395, 160, 442, 160, GREEN, 1.15),
            (395, 219, 442, 219, PURPLE, 1.4),
        ],
    )
    for row, values in enumerate(((50, "TRUE", "'High'"), (40, "FALSE", "'Low'"))):
        y = 160 + 59 * row
        branch_fill = "#e7eee0" if row == 0 else "#f0edf6"
        for x, width, value in zip((28, 225, 446), (147, 170, 166), values, strict=True):
            fill = branch_fill if x > 28 else "#ffffff"
            d.rect(x, y - 21, width, 42, fill)
            d.text(x + 14, y + 8, value, 23, mono=True)
    d.save()


def cross_join_pairs():
    d = Drawing(
        "sql-cross-join",
        "CROSS JOIN",
        "(1,1), (1,2), (2,1), (2,2).",
        372,
    )
    d.card(28, 108, 170, "store_id", ["1, 2"])
    d.card(442, 108, 170, "product_id", ["1, 2"])
    animate_paths(
        d,
        [(104, 192, 196, 230, GREEN, 0.15), (535, 192, 448, 230, PURPLE, 0.38)],
        vertical=True,
    )
    d.table(
        28,
        233,
        [194, 195, 195],
        ["store_id", "product_id = 1", "product_id = 2"],
        [[1, "(1,1)", "(1,2)"], [2, "(2,1)", "(2,2)"]],
    )
    d.save()


def set_operations():
    d = Drawing(
        "sql-set-operations",
        "UNION / INTERSECT / EXCEPT",
        "A={completed,shipped}; B={shipped,placed}.",
        380,
    )
    d.card(28, 109, 281, "A", ["completed, shipped"])
    d.card(331, 109, 281, "B", ["shipped, placed"])
    for i, (operator, result) in enumerate(
        (
            ("A UNION B", "completed, placed, shipped"),
            ("A INTERSECT B", "shipped"),
            ("A EXCEPT B", "completed"),
        )
    ):
        y = 213 + 48 * i
        d.rect(28, y, 584, 39, "#e7eee0" if i == 1 else "#ffffff")
        d.text(42, y + 27, operator, 19, GREEN, 650, mono=True)
        d.text(266, y + 27, result, 19, mono=True)
    d.save()


def cte_stages():
    d = Drawing(
        "sql-cte",
        "WITH status_counts AS (…)",
        "status_counts.order_count: 36,30,27,26,1 → WHERE order_count >= 30 → 36,30.",
        451,
    )
    d.card(28, 105, 584, "orders", ["GROUP BY status"])
    animate_paths(d, [(321, 188, 321, 219, GREEN, 0.2), (321, 302, 321, 332, GREEN, 1.2)])
    d.card(28, 220, 584, "status_counts", ["order_count: [36, 30, 27, 26, 1]"], "#edf3e9")
    d.card(28, 333, 584, "WHERE order_count >= 30", ["[36, 30]"])
    d.save()


def update_rows():
    d = Drawing(
        "sql-update",
        "UPDATE … SET … WHERE",
        "product_id 1: 100 → 90; product_id 2: 50 → 50.",
        310,
    )
    d.text(28, 115, "product_id", 21, GREEN, 650, mono=True)
    d.text(225, 115, "price", 21, GREEN, 650, mono=True)
    d.text(446, 115, "price", 21, GREEN, 650, mono=True)
    d.text(236, 161, "SET price = price * 0.90", 21, GREEN, 650, mono=True)
    animate_paths(d, [(347, 204, 442, 204, GREEN, 0.15)])
    for i, (product, before, after) in enumerate(((1, 100, 90), (2, 50, 50))):
        y = 204 + 57 * i
        for x, width, value in zip(
            (28, 225, 446), (147, 122, 166), (product, before, after), strict=True
        ):
            fill = "#e7eee0" if x == 446 and i == 0 else "#ffffff"
            d.rect(x, y - 21, width, 42, fill)
            d.text(x + 14, y + 8, value, 23, mono=True)
    d.save()


def rollup_levels():
    d = Drawing(
        "sql-rollup",
        "ROLLUP(region, channel)",
        "10,20 → North:30; 5 → South:5; 30,5 → 35.",
        415,
    )
    d.text(28, 122, "(region, channel)", 18, GREEN, 650, mono=True)
    d.text(267, 122, "(region)", 20, GREEN, 650, mono=True)
    d.text(482, 122, "()", 20, GREEN, 650, mono=True)
    animate_paths(
        d,
        [
            (233, 170, 263, 199, GREEN, 0.15),
            (233, 229, 263, 199, GREEN, 0.15),
            (233, 330, 263, 330, PURPLE, 0.4),
            (403, 199, 478, 252, GREEN, 1.25),
            (403, 330, 478, 252, PURPLE, 1.45),
        ],
    )
    for x, y, w, value in (
        (28, 170, 205, "North · web · 10"),
        (28, 229, 205, "North · store · 20"),
        (28, 330, 205, "South · web · 5"),
        (267, 199, 136, "North · 30"),
        (267, 330, 136, "South · 5"),
        (482, 252, 130, "SUM = 35"),
    ):
        d.rect(x, y - 21, w, 42, "#e7eee0" if x == 482 else "#ffffff")
        d.text(x + 10, y + 7, value, 18, mono=True)
    d.save()


def gaps_islands():
    d = Drawing(
        "sql-gaps-islands",
        "active_date − ROW_NUMBER()",
        "01,02 → 2025-12-31; 04,05 → 2026-01-01.",
        408,
    )
    d.table(
        28,
        107,
        [188, 181, 215],
        ["active_date", "ROW_NUMBER", "island_key"],
        [
            ["2026-01-01", 1, "2025-12-31"],
            ["2026-01-02", 2, "2025-12-31"],
            ["2026-01-04", 3, "2026-01-01"],
            ["2026-01-05", 4, "2026-01-01"],
        ],
        [0, 1],
    )
    animate_paths(d, [(174, 305, 174, 337, GREEN, 0.2), (466, 305, 466, 337, PURPLE, 0.6)])
    d.rect(28, 343, 276, 43, "#e7eee0")
    d.text(45, 373, "[01-01, 01-02]", 22, GREEN, 650, mono=True)
    d.rect(334, 343, 278, 43, "#f0edf6")
    d.text(351, 373, "[01-04, 01-05]", 22, PURPLE, 650, mono=True)
    d.save()


def rebinding():
    d = Drawing(
        "python-rebinding",
        "Gán lại name không sửa object cũ",
        "score trỏ 12. Sau previous=score cả hai trỏ 12. Sau score=15, "
        "score trỏ 15 còn previous vẫn trỏ12.",
        740,
        "PYTHON",
    )
    for i, (caption, names, values) in enumerate(
        [
            ("1 / score = 12", ["score"], ["12"]),
            ("2 / previous = score", ["score", "previous"], ["12", "12"]),
            ("3 / score = 15", ["score", "previous"], ["15", "12"]),
        ]
    ):
        y = 120 + i * 172
        d.rect(28, y, 584, 153)
        d.text(45, y + 31, caption, 21, GREEN, 650)
        for j, (name, value) in enumerate(zip(names, values, strict=True)):
            yy = y + 56 + j * 45
            d.rect(46, yy, 170, 34, "#f3eef8", "none", 7)
            d.text(58, yy + 24, name, 20, PURPLE, mono=True)
            object_y = y + 78 if i == 1 else yy + 19
            d.arrow(220, yy + 18, 410, object_y, bend=i == 1)
            if i != 1 or j == 0:
                if i == 1:
                    d.rect(416, y + 59, 135, 42, "#e7efdf", "none", 10)
                    d.text(465, y + 87, value, 23, GREEN, 650)
                else:
                    d.rect(416, yy, 135, 35, "#e7efdf", "none", 10)
                    d.text(465, yy + 25, value, 23, GREEN, 650)
    d.text(28, 689, "Name giữ tham chiếu, không phải công thức tự cập nhật.", 20, MUTED)
    d.save()


def copying():
    d = Drawing(
        "python-copying",
        "Shallow copy: mới lớp ngoài, chung lớp trong",
        "original và draft là hai list ngoài khác nhau nhưng cùng tham chiếu "
        "một list con. Append vào draft[0] thay list con nên original cũng thấy đổi.",
        810,
        "PYTHON",
    )
    d.paragraph(
        28,
        127,
        "original = [['pen']] rồi draft = original.copy()",
        width=48,
        color=GREEN,
    )
    d.card(28, 204, 272, "original", ["outer list A", "[ phần tử 0 ]"])
    d.card(340, 204, 272, "draft", ["outer list B", "[ phần tử 0 ]"])
    d.arrow(163, 321, 265, 400, bend=True)
    d.arrow(475, 321, 375, 400, bend=True)
    d.card(140, 410, 360, "Cùng một inner list", ["['pen']"], "#edf3e9")
    d.text(28, 558, "draft[0].append('book')", 23, PURPLE, 650, mono=True)
    d.arrow(320, 583, 320, 622)
    d.card(
        28,
        634,
        584,
        "Cả hai cùng nhìn thấy",
        ["original → [['pen', 'book']]", "draft    → [['pen', 'book']]"],
        "#f3eef8",
        PURPLE,
    )
    d.save()


def deep_copy():
    d = Drawing(
        "python-deep-copy",
        "Chọn phần dữ liệu cần độc lập",
        "Alias chung list ngoài và list con. Shallow copy khác list ngoài nhưng "
        "chung list con. Deep copy trong mô hình dữ liệu thuần tạo list con độc lập.",
        790,
        "PYTHON",
    )
    cases = [
        (
            "alias = original",
            "Một outer list",
            "Một inner list",
            "Sửa ở cả hai tầng đều được thấy chung.",
        ),
        (
            "draft = original.copy()",
            "Hai outer lists",
            "Một inner list",
            "Append list ngoài độc lập; sửa list con thì chung.",
        ),
        (
            "draft = deepcopy(original)",
            "Hai outer lists",
            "Hai inner lists",
            "Với mô hình này, sửa list con không lan sang bản gốc.",
        ),
    ]
    for i, (title, outer, inner, note) in enumerate(cases):
        y = 121 + i * 206
        d.rect(28, y, 584, 187, "#edf3e9" if i == 2 else "#ffffff")
        d.text(45, y + 32, title, 21, GREEN, 650, mono=True)
        d.rect(45, y + 51, 250, 48, "#f3eef8", "none")
        d.text(61, y + 82, outer, 21, PURPLE)
        d.arrow(300, y + 75, 326, y + 75)
        d.rect(334, y + 51, 260, 48, "#e7efdf", "none")
        d.text(349, y + 82, inner, 21, GREEN)
        d.paragraph(45, y + 132, note, width=45, size=20)
    d.save()


def control_flow():
    d = Drawing(
        "python-control-flow",
        "Một vòng lặp có ba đường đi",
        "Dòng trống: continue sang lượt mới. STOP: break kết thúc vòng. "
        "Dữ liệu khác: append rồi sang lượt mới. Không append STOP.",
        760,
        "PYTHON",
    )
    d.card(130, 120, 380, "Lấy line tiếp theo", ["pen / rỗng / STOP / book"], "#edf3e9")
    d.arrow(320, 212, 320, 260)
    rows = [
        ("line == ''", "continue", "bỏ lượt này", PURPLE),
        ("line == 'STOP'", "break", "kết thúc vòng", ORANGE),
        ("còn lại", "append(line)", "giữ dữ liệu", GREEN),
    ]
    for i, (condition, action, meaning, color) in enumerate(rows):
        y = 280 + i * 126
        d.rect(28, y, 270, 91)
        d.text(45, y + 36, condition, 21, color, 650, mono=True)
        d.text(45, y + 67, meaning, 20, MUTED)
        d.arrow(303, y + 46, 345, y + 46)
        d.rect(354, y, 258, 91, "#edf3e9" if i == 2 else "#f3eef8")
        d.text(370, y + 54, action, 22, color, 650, mono=True)
    d.paragraph(
        28,
        706,
        "Điều kiện phải được kiểm tra trước append nếu không muốn giữ cả dòng trống hoặc STOP.",
        width=51,
    )
    d.save()


def function_call():
    d = Drawing(
        "python-function-call",
        "Argument đi vào, return đi ra",
        "line_total(10,3) gắn price10 quantity3 trong lời gọi, tính30 rồi return "
        "để caller gán first. print chỉ hiển thị, không thay return.",
        680,
        "PYTHON",
    )
    d.card(28, 120, 584, "Ở caller", ["first = line_total(10, 3)"])
    d.arrow(320, 212, 320, 260)
    d.card(
        28,
        270,
        584,
        "Bên trong một lời gọi",
        ["price = 10     quantity = 3", "price * quantity → 30", "return 30"],
        "#edf3e9",
    )
    d.arrow(320, 419, 320, 465)
    d.card(
        28,
        475,
        584,
        "Quay về caller",
        ["first = 30", "print(first) hiển thị 30"],
        "#f3eef8",
        PURPLE,
    )
    d.text(28, 636, "Nếu chỉ print trong hàm, caller có thể nhận None.", 20, MUTED)
    d.save()


def class_attributes():
    d = Drawing(
        "python-class-attributes",
        "Đọc attribute: riêng trước, chung sau",
        "Badge.prefix là MEM. first có prefix VIP nên che class. second không có "
        "prefix riêng nên dùng MEM từ Badge. Phép gán first.prefix không sửa Badge.",
        770,
        "PYTHON",
    )
    d.card(158, 120, 324, "Badge · class", ["prefix = 'MEM'"], "#edf3e9")
    d.card(
        28,
        325,
        276,
        "first · instance",
        ["name = 'Ada'", "prefix = 'VIP'"],
        "#f3eef8",
        PURPLE,
    )
    d.card(330, 325, 282, "second · instance", ["name = 'Ben'", "không có prefix"])
    d.arrow(471, 321, 392, 214, bend=True, dashed=True)
    d.text(351, 271, "tìm trên class", 19, GREEN)
    d.text(28, 518, "first.prefix   → 'VIP'", 23, PURPLE, mono=True)
    d.text(28, 562, "second.prefix  → 'MEM'", 23, GREEN, mono=True)
    d.note(
        608,
        "Gán và sửa object là hai hành động khác nhau",
        "first.prefix = 'VIP' tạo value riêng; append vào một list chung lại sửa chính list chung.",
    )
    d.save()


def data_pipeline():
    d = Drawing(
        "python-data-pipeline",
        "Parse đúng format chưa đủ đúng dữ liệu",
        "Đọc text CSV, parse record, chuyển quantity sang int, validate miền "
        "giá trị rồi mới cộng tổng. -3 parse được nhưng bị validation từ chối.",
        850,
        "PYTHON",
    )
    rows = [
        ("1 / Đọc text", 'name,quantity → "Pen, blue",2'),
        ("2 / Parse CSV", "name: Pen, blue | quantity: '2'"),
        ("3 / Chuyển kiểu", "int('2') → 2"),
        ("4 / Validate", "quantity >= 0 → được chấp nhận"),
        ("5 / Aggregate", "Chỉ tính từ record hợp lệ"),
    ]
    for i, (title, code) in enumerate(rows):
        y = 120 + i * 122
        d.card(28, y, 584, title, [code], "#edf3e9" if i == 3 else "#ffffff")
        if i < 4:
            d.arrow(320, y + 89, 320, y + 117)
    d.paragraph(
        28,
        771,
        "'two' lỗi ở chuyển kiểu. '-3' chuyển được nhưng sai quy tắc. "
        "Không âm thầm tính cả hai như 0.",
        width=51,
    )
    d.save()


def iterator():
    d = Drawing(
        "python-iterator",
        "Iterator nhớ vị trí đã tiêu thụ",
        "Nguồn list1,2,3 không đổi. next(cursor) lấy1, list(cursor) lấy2,3, "
        "lần nữa rỗng. iter(values) tạo lượt duyệt mới.",
        780,
        "PYTHON",
    )
    d.card(
        28,
        120,
        584,
        "Nguồn vẫn là list",
        ["values = [1, 2, 3]", "cursor = iter(values)"],
        "#edf3e9",
    )
    rows = [
        ("next(cursor)", "1", [False, True, True]),
        ("list(cursor)", "[2, 3]", [False, False, False]),
        ("list(cursor) lần nữa", "[]", [False, False, False]),
    ]
    for i, (call, result, remaining) in enumerate(rows):
        y = 272 + i * 123
        d.text(28, y, f"{call} → {result}", 22, GREEN, 650, mono=True)
        for j, (value, available) in enumerate(zip([1, 2, 3], remaining, strict=True)):
            x = 28 + j * 118
            d.rect(x, y + 18, 100, 53, "#edf3e9" if available else "#edece7")
            d.text(x + 38, y + 54, value, 25, GREEN if available else "#8d968e", 650)
        d.text(403, y + 53, "phần còn lại", 19, MUTED)
    d.note(
        653,
        "Muốn đọc lại, cần nguồn cho phép tạo lượt mới",
        "iter(cursor) không tự quay về đầu. list(values) vẫn cho [1, 2, 3].",
    )
    d.save()


def async_timeline():
    d = Drawing(
        "python-async-timeline",
        "Hai await nối tiếp hay hai task?",
        "Tuần tự: chờA xong mới bắt đầuB. Tạo hai task trước: A và B có thể cùng "
        "chờ I/O. Biểu đồ chỉ minh họa lịch tiến triển, không phải benchmark.",
        720,
        "PYTHON",
    )
    d.text(28, 132, "A / await A, rồi await B", 22, PURPLE, 650)
    d.text(28, 190, "A", 21, GREEN, 650)
    d.rect(78, 162, 241, 54, "#dcebdc", "none")
    d.text(95, 196, "chạy / chờ I/O", 20, GREEN)
    d.text(28, 263, "B", 21, PURPLE, 650)
    d.rect(324, 235, 269, 54, "#e8e0f0", "none")
    d.text(341, 269, "chỉ bắt đầu sau A", 20, PURPLE)
    d.arrow(78, 321, 593, 321)
    d.text(440, 350, "thời gian →", 19, MUTED)
    d.text(28, 412, "B / Tạo A và B trước, rồi chờ cả nhóm", 22, GREEN, 650)
    for j, (name, color, fill) in enumerate([("A", GREEN, "#dcebdc"), ("B", PURPLE, "#e8e0f0")]):
        y = 446 + 72 * j
        d.text(28, y + 34, name, 21, color, 650)
        d.rect(78, y, 369, 54, fill, "none")
        d.text(95, y + 34, "tiến triển trong lúc việc kia chờ", 19, color)
    d.paragraph(
        28,
        638,
        "Có cơ hội chồng thời gian chờ, không có nghĩa code CPU tự chạy song song. "
        "Timeline là mô hình, không phải số đo.",
        width=52,
    )
    d.save()


def cancellation():
    d = Drawing(
        "python-cancellation",
        "Hủy task vẫn cần cleanup",
        "Trong TaskGroup, khi task B lỗi thông thường, nhóm yêu cầu hủy task A, "
        "chờ cleanup và báo ExceptionGroup. Hủy không hoàn tác request đã gửi.",
        790,
        "PYTHON",
    )
    d.card(
        28,
        120,
        584,
        "async with TaskGroup()",
        ["task A: đang chờ I/O", "task B: raise ValueError"],
        "#edf3e9",
    )
    d.arrow(320, 240, 320, 281)
    d.card(
        28,
        291,
        584,
        "Nhóm yêu cầu hủy task còn lại",
        ["A nhận cancellation tại điểm phù hợp", "finally: đóng tài nguyên của A"],
    )
    d.arrow(320, 412, 320, 453)
    d.card(
        28,
        463,
        584,
        "Chờ các task kết thúc, rồi báo lỗi",
        ["TaskGroup → ExceptionGroup", "Caller quyết định xử lý hay báo lỗi"],
        "#f3eef8",
        PURPLE,
    )
    d.note(
        619,
        "Cancellation không phải rollback bên ngoài",
        "Email đã gửi hoặc request đã được xử lý có thể vẫn tồn tại. Retry cần chính sách riêng.",
    )
    d.save()


def interfaces():
    d = Drawing(
        "python-interfaces",
        "Giữ hợp đồng nhỏ giữa các component",
        "Report tính total rồi gọi formatter.format(total) và nhận string. "
        "PlainFormatter và JsonFormatter cùng giữ hợp đồng, không đổi cách tính tổng.",
        730,
        "PYTHON",
    )
    d.card(28, 120, 584, "Report · phần tính toán", ["values → sum(values) → total = 30"])
    d.arrow(320, 212, 320, 261)
    d.card(
        28,
        271,
        584,
        "Hợp đồng cần dùng",
        ["formatter.format(total) → str", "Không cần biết formatter thuộc class nào."],
        "#edf3e9",
    )
    d.arrow(220, 392, 170, 455, bend=True)
    d.arrow(420, 392, 470, 455, bend=True)
    d.card(28, 465, 276, "PlainFormatter", ["'Total: 30'"], "#f3eef8", PURPLE)
    d.card(330, 465, 282, "JsonFormatter", ["'{\"total\": 30}'"])
    d.paragraph(
        28,
        624,
        "Cùng tên method chưa đủ. Cần giữ argument, kiểu trả về, ý nghĩa "
        "và quy tắc lỗi mà caller đang dựa vào.",
        width=51,
    )
    d.save()


def exceptions():
    d = Drawing(
        "python-exceptions",
        "Một đầu vào, ba đường xử lý",
        "Text3 chuyển integer rồi qua validation. Textthree lỗi ValueError ở parse. "
        "Text-3 parse thành công rồi bị từ chối vì quantity âm.",
        740,
        "PYTHON",
    )
    cases = [
        ("'3'", "int → 3", "quantity >= 0", "return 3", GREEN),
        ("'three'", "int → ValueError", "không tới validate", "báo lỗi format", ORANGE),
        ("'-3'", "int → -3", "quantity < 0", "báo lỗi miền", PURPLE),
    ]
    for i, (text, parse, validation, result, color) in enumerate(cases):
        y = 120 + i * 174
        d.rect(28, y, 584, 153)
        d.text(46, y + 35, f"Đầu vào: {text}", 22, color, 650, mono=True)
        d.text(46, y + 77, parse, 21, color, mono=True)
        d.arrow(300, y + 70, 333, y + 70)
        d.text(350, y + 77, validation, 19, MUTED)
        d.text(46, y + 121, result, 22, color, 650)
    d.text(28, 690, "Không đổi mọi lỗi thành số 0 để chương trình chạy tiếp.", 20, MUTED)
    d.save()


def write_join_preview(name, products, prices, product_rows, price_rows):
    d = Drawing(
        f"sql-advanced-{name}",
        f"{products} JOIN {prices} ON product_id",
        "product_id 1: old_price 10, new_price 12. product_id 2 has no match.",
        382,
        visible_title=False,
    )
    d.text(24, 69, f"{products} AS p", 19, GREEN, 650, mono=True)
    d.text(359, 69, f"{prices} AS s", 19, PURPLE, 650, mono=True)
    d.table(24, 84, (138, 119), ("product_id", "price"), product_rows, highlights=(0,))
    d.table(359, 84, (132, 125), ("product_id", "new_price"), price_rows, highlights=(0,))
    d.arrow(285, 148, 355, 148)
    d.text(315, 134, "=", 18, GREEN, 650, mono=True)
    d.arrow(320, 205, 320, 247)
    d.text(111, 272, "JOIN ON p.product_id = s.product_id", 17, MUTED, mono=True)
    d.table(
        88,
        287,
        (164, 148, 153),
        ("product_id", "old_price", "new_price"),
        [("1", "10", "12")],
        highlights=(0,),
    )
    d.save()


def advanced_examples():
    examples = json.loads(Path(__file__).with_name("advanced_diagram_rows.json").read_text())
    bespoke = {
        "cohort-retention": cohort_matrix,
        "graph-traversal": graph_paths,
        "intervals": overlapping_intervals,
        "sessions": session_timeline,
        "10-writes-from-joins": lambda: write_join_preview(
            "10-writes-from-joins",
            "demo_products",
            "demo_prices",
            [("1", "10"), ("2", "20")],
            [("1", "12")],
        ),
        "16-chapter-lab": lambda: write_join_preview(
            "16-chapter-lab",
            "lab_products",
            "lab_prices",
            [("1", "10"), ("2", "20")],
            [("1", "12"), ("3", "30")],
        ),
    }
    for name, example in examples.items():
        if render := bespoke.get(name):
            render()
            continue
        headers = example["headers"]
        rows = example["rows"]
        columns = (34, 238, 442)
        header_height = 32
        row_height = 40
        top = 45
        d = Drawing(
            f"sql-advanced-{name}",
            " → ".join(headers),
            " | ".join(" → ".join(row) for row in rows),
            top + header_height + row_height * len(rows) + 5,
            visible_title=False,
        )
        d.rect(18, top, 604, header_height, "#e9f1e9", "none", 7)
        for x, header in zip(columns, headers, strict=True):
            size = min(17, 285 // len(header))
            d.text(x, top + 22, header, size, GREEN, 650, mono=True)
        for i, row in enumerate(rows):
            y = top + header_height + i * row_height
            d.rect(18, y + row_height - 1, 604, 1, LINE, "none", 0)
            for at, (x, value) in enumerate(zip(columns, row, strict=True)):
                color = ORANGE if value in {"✕", "∅"} or "✕" in value else INK
                if at == 2 and color == INK:
                    color = GREEN
                size = min(20, 277 // max(len(value), 1))
                d.text(x, y + 26, value, size, color, 600 if at == 2 else 400, mono=True)
                if at < 2 and row[at] not in {"∅", "—"} and row[at + 1] not in {"∅", "—"}:
                    d.arrow(x + 172, y + 20, x + 191, y + 20)
        d.save()


def cohort_matrix():
    d = Drawing(
        "sql-advanced-cohort-retention",
        "cohort × month_offset",
        "2026-01: 2/3, 1/3. 2026-02: 1/1, ∅.",
        185,
        visible_title=False,
    )
    d.table(
        18,
        53,
        (182, 204, 218),
        ("cohort", "month_offset = 0", "month_offset = 1"),
        [("2026-01 · n=3", "2/3 · 66.7%", "1/3 · 33.3%"), ("2026-02 · n=1", "1/1 · 100%", "—")],
    )
    d.save()


def graph_paths():
    d = Drawing(
        "sql-advanced-graph-traversal",
        "A → (B, D) → C",
        "A→B→C; A→D→C; C→A ✕.",
        280,
        visible_title=False,
    )
    for x, depth in ((116, 0), (320, 1), (526, 2)):
        d.text(x - 36, 72, f"depth {depth}", 16, MUTED, mono=True)
    for x1, y1, x2, y2 in (
        (141, 150, 293, 110),
        (141, 170, 293, 207),
        (345, 110, 499, 149),
        (345, 208, 499, 171),
    ):
        d.arrow(x1, y1, x2, y2)
    for x, y, label in ((116, 159, "A"), (320, 109, "B"), (320, 208, "D"), (526, 159, "C")):
        d.rect(x - 23, y - 22, 46, 44, "#e7eee0", LINE, 22)
        d.text(x - 6, y + 7, label, 21, GREEN, 650, mono=True)
    d.text(281, 262, "C → A ✕", 18, ORANGE, mono=True)
    d.save()


def overlapping_intervals():
    d = Drawing(
        "sql-advanced-intervals",
        "[1,10) ∪ [2,3) ∪ [9,12)",
        "MAX(e) = 10 > 9. [1,12), 12 − 1 = 11.",
        277,
        visible_title=False,
    )
    origin, step = 171, 36
    for n in (1, 2, 3, 9, 10, 12):
        x = origin + (n - 1) * step
        d.rect(x, 74, 1, 151, LINE, "none", 0)
        d.text(x - 8, 66, n, 16, MUTED, mono=True)
    for y, start, end, fill in (
        (94, 1, 10, "#d0e7d8"),
        (128, 2, 3, "#f3eef8"),
        (162, 9, 12, "#d0e7d8"),
        (206, 1, 12, "#92c3ad"),
    ):
        x = origin + (start - 1) * step
        d.text(32, y + 14, f"[{start},{end})", 18, INK, mono=True)
        d.rect(x, y, (end - start) * step, 17, fill, "none", 3)
    d.text(446, 257, "12 − 1 = 11", 18, GREEN, mono=True)
    d.save()


def session_timeline():
    d = Drawing(
        "sql-advanced-sessions",
        "event_at → session_no",
        "A 09:00, 09:05 → 1; A 09:35 → 2; B 09:10 → 1.",
        255,
        visible_title=False,
    )
    start, scale = 128, 12
    for label, y in (("A", 115), ("B", 199)):
        d.text(33, y + 6, label, 21, INK, 650, mono=True)
        d.rect(101, y, 484, 1, LINE, "none", 0)
    for minute, y, color in ((0, 115, GREEN), (5, 115, GREEN), (35, 115, PURPLE), (10, 199, GREEN)):
        x = start + minute * scale
        d.rect(x - 5, y - 5, 11, 11, color, "none", 6)
        d.text(x - 25, y - 19, f"09:{minute:02}", 15, MUTED, mono=True)
    d.rect(start, 131, 5 * scale, 5, GREEN, "none", 2)
    d.rect(start + 35 * scale - 2, 131, 5, 5, PURPLE, "none", 2)
    d.text(start + 23, 159, "1", 18, GREEN, mono=True)
    d.text(start + 35 * scale - 5, 159, "2", 18, PURPLE, mono=True)
    d.text(start + 10 * scale - 5, 233, "1", 18, GREEN, mono=True)
    d.text(340, 108, "30m", 16, MUTED, mono=True)
    d.save()


def correlated_average():
    d = Drawing(
        "sql-correlated-average",
        "p.category_id → AVG(s.unit_price)",
        "Product 103 uses category 10 and receives 40. "
        "Product 202 uses category 20 and receives 20.",
        248,
        visible_title=False,
    )
    d.text(32, 68, "p.product_id", 17, GREEN, 650, mono=True)
    d.text(222, 68, "s.category_id = p.category_id", 17, GREEN, 650, mono=True)
    for y, product, category, terms, result, fill, color in (
        (85, "103", "10", "(20 + 40 + 60) / 3", "40", "#e7eee0", GREEN),
        (164, "202", "20", "(15 + 25) / 2", "20", "#f0edf6", PURPLE),
    ):
        d.rect(23, y, 134, 65, fill)
        d.text(39, y + 39, product, 20, color, 650, mono=True)
        d.arrow(165, y + 33, 209, y + 33)
        d.rect(218, y, 278, 65, fill)
        d.text(233, y + 26, f"category_id = {category}", 18, color, 650, mono=True)
        d.text(233, y + 52, terms, 18, INK, mono=True)
        d.arrow(503, y + 33, 544, y + 33)
        d.text(557, y + 39, result, 22, color, 650, mono=True)
    d.save()


def index_customer_month():
    d = Drawing(
        "sql-index-customer-month",
        "B-tree (customer_id, ordered_at)",
        "Rows for customer 27 on February 1 and 28 are within the search range.",
        372,
        visible_title=False,
    )
    d.table(
        42,
        62,
        (174, 230, 152),
        ("customer_id", "ordered_at (UTC)", "order_id"),
        [
            ("26", "2026-02-01 00:00", "6226"),
            ("27", "2026-01-31 00:00", "6027"),
            ("27", "2026-02-01 00:00", "6227"),
            ("27", "2026-02-28 00:00", "11627"),
            ("27", "2026-03-01 00:00", "11827"),
            ("28", "2026-02-01 00:00", "6228"),
        ],
        highlights=(2, 3),
    )
    d.text(42, 361, "customer_id = 27 · 02-01 ≤ ordered_at < 03-01", 16, GREEN, mono=True)
    d.save()


def model_table(d, x, y, width, table, fields):
    height = 42 + 26 * len(fields) + 9
    d.rect(x, y, width, height, "#ffffff")
    d.rect(x, y, width, 37, "#e9f1e9", "none", 8)
    d.text(x + 15, y + 25, table, 19, GREEN, 650, mono=True)
    for n, field in enumerate(fields):
        d.text(x + 15, y + 60 + 26 * n, field, 17, INK, mono=True)
    return y + height


def order_erd():
    d = Drawing(
        "sql-order-erd",
        "ERD · customers, orders, order_items, products, categories",
        "customers 1–0..N orders; orders 1–0..N order_items; "
        "categories 1–0..N products; products 1–0..N order_items.",
        566,
        visible_title=False,
    )
    model_table(d, 24, 62, 260, "customers", ["PK  customer_id", "    customer_name"])
    bottom_orders = model_table(
        d, 354, 62, 262, "orders", ["PK  order_id", "FK  customer_id", "    ordered_on"]
    )
    bottom_categories = model_table(
        d, 24, 240, 260, "categories", ["PK  category_id", "    category_name"]
    )
    model_table(
        d, 24, 401, 260, "products", ["PK  product_id", "FK  category_id", "    list_price"]
    )
    model_table(
        d,
        354,
        401,
        262,
        "order_items",
        ["PK  (order_id, line_no)", "FK  order_id, product_id", "    qty", "    sale_price"],
    )
    for x1, y1, x2, y2 in (
        (284, 130, 354, 130),
        (284, 474, 354, 474),
        (154, bottom_categories, 154, 401),
        (484, bottom_orders, 484, 401),
    ):
        d.arrow(x1, y1, x2, y2)
    for x, y, label in (
        (290, 118, "1"),
        (313, 151, "0..N"),
        (290, 462, "1"),
        (313, 495, "0..N"),
        (165, bottom_categories + 15, "1"),
        (165, 392, "0..N"),
        (497, bottom_orders + 22, "1"),
        (497, 392, "0..N"),
    ):
        d.text(x, y, label, 14, MUTED, mono=True)
    d.save()


def order_star():
    d = Drawing(
        "sql-order-star-schema",
        "fact_order_lines → dim_date / dim_product",
        "One row per sold line. The date supplies month and the product supplies category.",
        377,
        visible_title=False,
    )
    bottom = model_table(
        d,
        157,
        60,
        326,
        "fact_order_lines",
        ["PK  (order_id, line_no)", "FK  sale_date, product_id", "    qty, line_amount"],
    )
    model_table(d, 24, 262, 258, "dim_date", ["PK  sale_date", "    sale_month"])
    model_table(d, 358, 262, 258, "dim_product", ["PK  product_id", "    category_name"])
    d.arrow(230, bottom + 3, 152, 258)
    d.arrow(407, bottom + 3, 488, 258)
    d.text(29, 234, "sale_date", 15, MUTED, mono=True)
    d.text(499, 234, "product_id", 15, MUTED, mono=True)
    d.save()


if __name__ == "__main__":
    builders = [
        relationships,
        query_flow,
        group_by,
        joins,
        join_types,
        left_filter,
        fanout,
        ranking,
        window_frame,
        transaction,
        index_search,
        recursion,
        where_rows,
        sort_slice,
        case_routes,
        cross_join_pairs,
        set_operations,
        cte_stages,
        update_rows,
        rollup_levels,
        gaps_islands,
        rebinding,
        copying,
        deep_copy,
        control_flow,
        function_call,
        class_attributes,
        data_pipeline,
        iterator,
        async_timeline,
        cancellation,
        interfaces,
        exceptions,
        advanced_examples,
        correlated_average,
        index_customer_month,
        order_erd,
        order_star,
    ]
    for build in builders:
        build()
    print(f"Built lesson SVGs in {OUTPUT}")
