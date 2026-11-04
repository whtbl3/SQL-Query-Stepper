"""Draws the basic-01 figures (spec 044) in the page's tokens, from the pictures the draft
names (`![…](images/basic-01/<name>.svg)`) and their text.

    python3 docs/lessons/figures/basic-01.py docs/lessons/images/basic-01

The helpers (Fig: rect, text, line, arrow, person, file, cylinder) are the kit for the next
lesson's figures: copy them, keep the 480-wide viewBox and the token colours."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
W = 480
C = lambda n: f"var(--color-{n})"


class Fig:
    def __init__(self, h):
        self.h, self.parts = h, []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill="none", stroke=None, rx=8, dash=None, sw=1):
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        if dash:
            a += f' stroke-dasharray="{dash}"'
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{a}/>')

    def text(self, x, y, s, size=13, fill=C("text-2"), anchor="start", weight=None, code=False, italic=False):
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if weight:
            a += f' font-weight="{weight}"'
        if code:
            a += ' class="code"'
        if italic:
            a += ' font-style="italic"'
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a}>{escape(s)}</text>')

    def line(self, x1, y1, x2, y2, stroke=C("line-2"), dash=None, sw=1.5):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d}/>')

    def arrow(self, x1, y1, x2, y2, stroke=C("accent"), dash=None):
        import math
        self.line(x1, y1, x2, y2, stroke, dash, 1.6)
        a = math.atan2(y2 - y1, x2 - x1)
        p = [(x2, y2), (x2 - 8 * math.cos(a - 0.45), y2 - 8 * math.sin(a - 0.45)),
             (x2 - 8 * math.cos(a + 0.45), y2 - 8 * math.sin(a + 0.45))]
        pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in p)
        self.add(f'<polygon points="{pts}" fill="{stroke}"/>')

    def person(self, x, y, fill=C("text-2")):
        """A learner: a head over shoulders, standing at (x, y) for the feet line."""
        self.add(f'<circle cx="{x}" cy="{y - 34}" r="8" fill="{fill}"/>')
        self.add(f'<path d="M{x - 15} {y} v-8 a15 13 0 0 1 30 0 v8 z" fill="{fill}"/>')

    def file(self, x, y, w, h, name, lines=(), fill=C("surface-2"), stroke=C("line-2"), ink=C("muted")):
        """A document with a folded corner and its name."""
        f = 10
        self.add(f'<path d="M{x} {y} h{w - f} l{f} {f} v{h - f} h{-w} z" fill="{fill}" stroke="{stroke}"/>')
        self.add(f'<path d="M{x + w - f} {y} v{f} h{f}" fill="none" stroke="{stroke}"/>')
        self.text(x + 8, y + 18, name, 11, C("text-2"), code=True)
        for i, s in enumerate(lines):
            self.text(x + 8, y + 36 + i * 15, s, 11, ink)

    def cylinder(self, x, y, w, h, label):
        e = 9
        self.add(f'<path d="M{x} {y + e} v{h - 2 * e} a{w / 2} {e} 0 0 0 {w} 0 v{-(h - 2 * e)}" fill="{C("accent-soft")}" stroke="{C("accent")}"/>')
        self.add(f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="{C("surface-3")}" stroke="{C("accent")}"/>')
        self.text(x + w / 2, y + h / 2 + 10, label, 13, C("text"), "middle", 600)

    def save(self, name):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}">\n' + "\n".join(self.parts) + "\n</svg>\n"
        open(f"{OUT}/{name}.svg", "w").write(svg)


def diamond(f, cx, cy, hw, hh, label, size=11):
    f.add(f'<path d="M{cx} {cy - hh} L{cx + hw} {cy} L{cx} {cy + hh} L{cx - hw} {cy} Z" '
          f'fill="{C("surface-2")}" stroke="{C("accent")}" stroke-width="1.5"/>')
    f.text(cx, cy + 4, label, size, C("text"), "middle", 500)


def box(f, x, y, w, h, lines, fill=C("surface-2"), stroke=C("line-2"), ink=C("text"), size=12, weight=None):
    f.rect(x, y, w, h, fill, stroke, 8)
    top = y + h / 2 - (len(lines) - 1) * (size + 3) / 2 + size * 0.35
    for k, line in enumerate(lines):
        f.text(x + w / 2, top + k * (size + 3), line, size, ink, "middle", weight)


def small_person(f, x, y, fill=C("text-2")):
    f.add(f'<circle cx="{x}" cy="{y - 20}" r="6" fill="{fill}"/>')
    f.add(f'<path d="M{x - 11} {y} v-5 a11 9 0 0 1 22 0 v5 z" fill="{fill}"/>')


def check(f, x, y, ok=True):
    """A tick or a cross in a small circle, centred at (x, y)."""
    tone = C("success") if ok else C("error")
    f.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{C("success-soft") if ok else C("error-soft")}" stroke="{tone}"/>')
    if ok:
        f.add(f'<path d="M{x - 4} {y} l3 3 l5 -6" fill="none" stroke="{tone}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        f.add(f'<path d="M{x - 3.5} {y - 3.5} l7 7 M{x + 3.5} {y - 3.5} l-7 7" stroke="{tone}" stroke-width="1.8" stroke-linecap="round"/>')


# 1. From a notebook, to one spreadsheet, to many files kept each their own way.
f = Fig(300)
stages = [(16, "Cuốn sổ ghi tay"), (172, "Một file bảng tính"), (328, "Nhiều file, mỗi người một kiểu")]
for x, title in stages:
    f.text(x + 68, 24, title if len(title) < 22 else "Nhiều file,", 12, C("text"), "middle", 600)
f.text(396, 40, "mỗi người một kiểu", 12, C("text"), "middle", 600)
# A notebook: a cover, a spine of rings, ruled lines of handwriting.
f.rect(30, 56, 108, 136, C("surface-2"), C("line-2"), 6)
for k in range(6):
    f.add(f'<circle cx="38" cy="{70 + k * 22}" r="3" fill="none" stroke="{C("line-2")}"/>')
for k, s in enumerate(["12/3 An áo 150k", "12/3 Bình quần", "13/3 Chi váy…", "13/3 …"]):
    f.line(50, 84 + k * 24, 128, 84 + k * 24, C("line"), sw=1)
    f.text(52, 80 + k * 24, s, 10, C("muted"), italic=True)
f.arrow(146, 124, 166, 124, C("line-2"))
# One spreadsheet: a grid with a header row.
f.rect(178, 56, 124, 136, C("surface-2"), C("line-2"), 6)
f.rect(178, 56, 124, 22, C("surface-3"), None, 6)
for k, s in enumerate(["ngày", "khách", "tiền"]):
    f.text(186 + k * 40, 71, s, 10, C("text-2"), code=True)
for r in range(1, 6):
    f.line(178, 56 + 22 * r, 302, 56 + 22 * r, C("line"), sw=1)
for c in (218, 258):
    f.line(c, 56, c, 192, C("line"), sw=1)
f.arrow(306, 124, 326, 124, C("line-2"))
# Many files: names and columns that do not agree.
files = [
    (332, 60, "don_hang.xlsx", ["ngay | khach"]),
    (348, 102, "DH_T3 (2).xlsx", ["Ngày | Tên KH"]),
    (336, 144, "online-final.csv", ["date, customer"]),
]
for x, y, name, lines in files:
    f.file(x, y, 124, 40, name, lines, ink=C("faint"))
# The question nobody can answer quickly.
f.rect(16, 220, 448, 60, C("accent-soft"), C("accent"), 10)
f.text(240, 245, "“Tháng trước, khách nào mua nhiều nhất?”", 14, C("text"), "middle", 600)
f.text(240, 266, "Phải lục lại từng file, mỗi file một cách ghi.", 11, C("muted"), "middle")
f.save("fig-01-tu-so-den-file")


# 2. Every request goes through the DBMS: it checks, reads and writes, and answers.
f = Fig(312)
users = [(46, 78, "Cửa hàng"), (46, 160, "Kho"), (46, 242, "Nơi khác")]
for x, y, label in users:
    small_person(f, x, y)
    f.text(x, y + 16, label, 11, C("muted"), "middle")
    f.arrow(76, y - 12, 176, 150 + (y - 160) * 0.25, C("accent"))
f.text(124, 146, "SQL", 11, C("accent"), "middle", code=True)
# The DBMS, with what it checks.
f.rect(184, 96, 128, 104, C("surface-2"), C("accent"), 10, sw=1.5)
f.text(248, 122, "DBMS", 15, C("text"), "middle", 700)
for k, s in enumerate(["Có quyền xem?", "Dữ liệu hợp lệ?"]):
    check(f, 204, 146 + k * 26)
    f.text(220, 150 + k * 26, s, 11, C("text-2"))
# The stored data: binary, locked, reached only through the DBMS.
f.arrow(316, 146, 360, 146, C("accent"))
f.arrow(360, 170, 316, 170, C("line-2"))
f.cylinder(368, 104, 96, 104, "")
for k, s in enumerate(["0101 1100", "1001 0110", "0110 1010"]):
    f.text(416, 134 + k * 14, s, 10, C("muted"), "middle", code=True)
f.rect(406, 180, 20, 14, C("surface-3"), C("text-2"), 3)
f.add(f'<path d="M410 180 v-4 a6 6 0 0 1 12 0 v4" fill="none" stroke="{C("text-2")}" stroke-width="1.5"/>')
f.text(416, 228, "File dữ liệu", 11, C("muted"), "middle")
# The answer, as a table, back to the people who asked.
f.rect(196, 248, 104, 50, C("surface"), C("line-2"), 6)
f.rect(196, 248, 104, 16, C("surface-3"), None, 6)
for r in (264, 281):
    f.line(196, r, 300, r, C("line"), sw=1)
f.line(248, 248, 300 - 52, 298, C("line"), sw=1)
f.arrow(248, 204, 248, 244, C("line-2"))
f.arrow(192, 272, 82, 250, C("line-2"))
f.text(150, 288, "Kết quả", 11, C("muted"), "middle")
f.save("fig-02-dbms-trung-gian")


# 3. A table, a row, a column: the sample customers, as DuckDB has them.
f = Fig(268)
cols = [("customer_id", "INTEGER", 112), ("name", "TEXT", 112), ("city", "TEXT", 112)]
rows = [("1", "An", "Hanoi"), ("2", "Binh", "Hue"), ("3", "Chi", "Hanoi"), ("4", "Dung", "Da Nang")]
x0, y0, rh = 16, 44, 30
width = sum(w for *_, w in cols)
f.text(x0, 30, "customers", 13, C("accent"), code=True, weight=600)
# The column of names, then the row of Binh: drawn under the grid.
f.rect(x0 + 112, y0, 112, 52 + rh * 4, C("lime-soft"), None, 0)
f.rect(x0, y0 + 52 + rh, width, rh, C("accent-soft"), None, 0)
f.rect(x0, y0, width, 52 + rh * 4, "none", C("text-2"), 8, sw=1.5)
for k, (name, kind, w) in enumerate(cols):
    x = x0 + 112 * k
    f.text(x + 12, y0 + 20, name, 12, C("text"), code=True, weight=600)
    f.rect(x + 12, y0 + 28, len(kind) * 7 + 10, 16, C("surface-3"), None, 4)
    f.text(x + 17, y0 + 40, kind, 9, C("muted"), code=True)
    if k:
        f.line(x, y0, x, y0 + 52 + rh * 4, C("line-2"), sw=1)
f.line(x0, y0 + 52, x0 + width, y0 + 52, C("line-2"), sw=1)
for r, row in enumerate(rows):
    y = y0 + 52 + rh * r
    if r:
        f.line(x0, y, x0 + width, y, C("line"), sw=1)
    for k, cell in enumerate(row):
        f.text(x0 + 112 * k + 12, y + 20, cell, 12, C("text-2"))
# The labels, outside the grid.
f.text(x0 + width + 10, y0 + 52 + rh + 20, "← một dòng:", 11, C("accent"))
f.text(x0 + width + 10, y0 + 52 + rh + 34, "một khách hàng", 11, C("accent"))
f.text(x0 + 168, y0 + 52 + rh * 4 + 24, "↑ một cột: một thuộc tính", 11, C("lime"), "middle")
f.text(x0, y0 + 52 + rh * 4 + 44, "Viền ngoài là cả bảng; dưới tên cột là kiểu dữ liệu.", 11, C("muted"))
f.save("fig-03-bang-dong-cot")


# 4. Two people change the stock at once: with a file the last save wins, with a DBMS both count.
f = Fig(268)
def lane(y, title, steps, final, ok):
    f.text(16, y, title, 13, C("text"), weight=600)
    xs = [16, 136, 256]
    for k, (label, value) in enumerate(steps):
        x = xs[k]
        f.rect(x, y + 14, 96, 46, C("surface-2"), C("line-2"), 8)
        f.text(x + 48, y + 33, value, 15, C("text"), "middle", 600)
        f.text(x + 48, y + 50, label, 10, C("muted"), "middle")
        if k:
            f.arrow(xs[k - 1] + 100, y + 37, x - 4, y + 37, C("line-2"))
    f.arrow(356, y + 37, 372, y + 37, C("line-2"))
    tone = C("success") if ok else C("error")
    f.rect(376, y + 14, 88, 46, C("success-soft") if ok else C("error-soft"), tone, 8)
    f.text(420, y + 33, final, 15, tone, "middle", 700)
    f.text(420, y + 50, "đúng" if ok else "sai, phải là 148", 10, tone, "middle")
lane(28, "Với file", [("tồn kho", "100"), ("A bán 2", "98"), ("B nhập 50, lưu sau", "150")], "150", False)
f.text(16, 112, "B mở file khi còn 100, nên bản lưu của B đè lên thay đổi của A.", 11, C("muted"))
lane(156, "Với DBMS", [("tồn kho", "100"), ("A bán 2", "98"), ("B nhập 50", "148")], "148", True)
f.text(16, 240, "DBMS xử lý từng thay đổi trên số mới nhất: 100 − 2 + 50 = 148.", 11, C("muted"))
f.save("fig-04-hai-nguoi-cung-sua")
