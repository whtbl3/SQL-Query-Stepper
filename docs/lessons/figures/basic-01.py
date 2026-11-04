"""Draws the basic-01 figures (spec 044) in the page's tokens, from the draft's [Vẽ] blocks.

    python3 docs/lessons/figures/basic-01.py frontend/src/learn/figures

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


# 1. The same order, edited two ways: straight into the sheet, or through an app that checks.
f = Fig(372)
f.line(240, 14, 240, 356, C("line"), sw=1)
# Left: straight into the cell.
f.text(120, 24, "Sửa trực tiếp trong Sheet", 13, C("text"), "middle", 600)
small_person(f, 40, 84)
f.text(58, 70, "Người dùng", 11, C("muted"))
f.rect(16, 112, 208, 84, C("surface-2"), C("line-2"), 6)
f.line(16, 138, 224, 138, C("line-2"), sw=1)
f.line(96, 112, 96, 196, C("line-2"), sw=1)
f.text(28, 130, "Đơn", 11, C("muted"))
f.text(108, 130, "Trạng thái", 11, C("muted"))
f.text(28, 160, "Đơn 6", 12, C("text-2"))
f.text(108, 160, "Đang giao", 12, C("text-2"))
f.line(16, 168, 224, 168, C("line"), sw=1)
f.text(28, 188, "Đơn 7", 12, C("text"))
f.rect(100, 172, 120, 22, C("error-soft"), C("error"), 4)
f.text(108, 188, "Đã giao", 12, C("error"), weight=600)
# Straight to the cell: round the table's edge, into order 7's status.
f.add(f'<path d="M58 76 H232 V183 H226" fill="none" stroke="{C("error")}" stroke-width="1.6" stroke-linecap="round"/>')
f.add(f'<polygon points="221,183 229,178.5 229,187.5" fill="{C("error")}"/>')
f.add(f'<path d="M24 222 l9 16 h-18 z" fill="none" stroke="{C("error")}" stroke-width="1.6" stroke-linejoin="round"/>')
f.text(24, 235, "!", 10, C("error"), "middle", 700)
f.text(42, 236, "Kho: chưa xác nhận giao", 12, C("error"))
f.text(16, 266, "Ô đổi ngay, không ai hỏi kho.", 11, C("muted"))
# Right: through the app, which asks first.
f.text(360, 24, "Sửa qua ứng dụng", 13, C("text"), "middle", 600)
small_person(f, 360, 64)
f.arrow(360, 70, 360, 84)
box(f, 310, 86, 100, 28, ["Ứng dụng"], weight=500)
f.arrow(360, 116, 360, 130)
diamond(f, 360, 160, 82, 28, "Kho đã xác nhận?")
f.arrow(296, 174, 300, 214)
f.text(280, 200, "Chưa", 11, C("error"), "end")
box(f, 252, 216, 104, 52, ["Dừng lại,", "giữ nguyên", "trạng thái"], C("error-soft"), C("error"), C("error"), 11)
f.arrow(424, 174, 420, 214)
f.text(440, 200, "Rồi", 11, C("success"))
box(f, 372, 216, 96, 30, ["DBMS"], C("surface-2"), C("accent"), weight=600)
f.arrow(420, 248, 420, 266)
f.cylinder(380, 268, 80, 60, "Database")
f.save("basic-01-ba-ban-file")

# 2. Reading order 7: Lan's app asks the DBMS, the DBMS reads the database, the answer returns.
f = Fig(270)
small_person(f, 62, 52)
f.text(62, 70, "Lan", 11, C("text-2"), "middle")
f.arrow(62, 76, 62, 100)
f.text(70, 92, "Xem đơn 7", 10, C("accent"))
box(f, 12, 104, 100, 44, ["Ứng dụng", "bán hàng"], size=11, weight=500)
f.arrow(114, 126, 166, 126)
f.text(140, 106, "Yêu cầu", 10, C("accent"), "middle")
f.text(140, 118, "đọc dữ liệu", 10, C("accent"), "middle")
box(f, 170, 100, 92, 52, ["DBMS"], C("surface-2"), C("accent"), size=15, weight=600)
f.arrow(264, 126, 318, 126)
f.text(291, 106, "Đọc bảng", 10, C("accent"), "middle")
f.text(291, 118, "orders", 10, C("accent"), "middle", code=True)
f.cylinder(322, 90, 146, 72, "Database")
for k, name in enumerate(("orders", "products")):
    x = 326 + k * 72
    f.rect(x, 176, 66, 44, C("surface-2"), C("line-2"), 4)
    f.line(x, 190, x + 66, 190, C("line-2"), sw=1)
    f.text(x + 33, 187, name, 10, C("text-2"), "middle", code=True)
    for r in range(2):
        f.line(x + 6, 200 + r * 9, x + 60, 200 + r * 9, C("line"), sw=1)
f.line(395, 162, 395, 176, C("line-2"), sw=1)
f.add(f'<path d="M216 154 V236 H62 V154" fill="none" stroke="{C("lime")}" stroke-width="1.6"/>')
f.add(f'<polygon points="62,150 57,159 67,159" fill="{C("lime")}"/>')
f.text(139, 254, "Trạng thái đơn 7", 11, C("lime"), "middle")
f.save("basic-01-vai-tro-dbms")

# 3. A transaction: both steps are saved, or neither; never half.
f = Fig(470)
box(f, 160, 12, 160, 30, ["Bắt đầu giao dịch"], C("accent-soft"), C("accent"), weight=600)
f.arrow(240, 44, 240, 58)
box(f, 150, 60, 180, 30, ["Tạo đơn 7"])
f.arrow(240, 92, 240, 106)
box(f, 130, 108, 220, 30, ["Trừ 1 sản phẩm khỏi tồn kho"])
f.arrow(240, 140, 240, 154)
diamond(f, 240, 188, 112, 32, "Cả hai bước thành công?")
f.arrow(140, 204, 112, 240)
f.text(116, 222, "Có", 12, C("success"), "end", 600)
f.arrow(340, 204, 368, 240)
f.text(364, 222, "Không", 12, C("error"), weight=600)
box(f, 24, 244, 176, 30, ["Lưu cả hai thay đổi"], C("surface-2"), C("success"))
f.arrow(112, 276, 112, 292)
box(f, 24, 294, 176, 50, ["Có đơn 7;", "tồn kho giảm 1"], C("success-soft"), C("success"), C("success"), weight=600)
box(f, 280, 244, 176, 30, ["Hủy cả hai thay đổi"], C("surface-2"), C("error"))
f.arrow(368, 276, 368, 292)
box(f, 280, 294, 176, 50, ["Không có đơn 7 mới;", "tồn kho giữ nguyên"], C("error-soft"), C("error"), C("error"), weight=600)
f.rect(110, 380, 260, 56, "none", C("faint"), 8, "4 5")
f.text(240, 403, "Đã tạo đơn, tồn kho chưa giảm", 12, C("faint"), "middle")
f.line(132, 399, 348, 399, C("faint"), sw=1.2)
f.text(240, 424, "kết quả này không thể xảy ra", 11, C("muted"), "middle")
f.add(f'<path d="M352 372 l12 12 M364 372 l-12 12" stroke="{C("error")}" stroke-width="2" stroke-linecap="round"/>')
f.save("basic-01-xep-luot")
