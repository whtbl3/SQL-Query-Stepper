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


# 1. Three copies of one file: order 105 says three different things.
f = Fig(212)
copies = [("Bản của chị Hà", "Đang đóng gói", "0901 234 567"),
          ("Bản của Lan", "Đã giao", "0901 234 576"),
          ("Bản của Minh", "Chưa giao", "0908 111 222")]
for i, (owner, status, phone) in enumerate(copies):
    x = 12 + i * 156
    f.text(x + 72, 22, owner, 12, C("text-2"), "middle", 500)
    f.file(x, 34, 144, 130, "don-hang.xlsx")
    f.text(x + 10, 74, "Đơn 105", 12, C("muted"))
    f.rect(x + 8, 84, 128, 26, C("error-soft"), C("error"), 6)
    f.text(x + 72, 101, status, 12, C("error"), "middle", 600)
    f.text(x + 10, 132, "SĐT khách", 10, C("muted"))
    f.text(x + 10, 150, phone, 12, C("text-2"), code=True)
f.text(240, 196, "Đơn 105 đã giao chưa? Bản nào mới là thật?", 13, C("accent"), "middle")
f.save("basic-01-ba-ban-file")

# 2. Roles: four askers, one DBMS, one database; every arrow goes through the DBMS.
f = Fig(250)
askers = ["Chị Hà", "Lan", "Minh", "Trang web"]
for i, who in enumerate(askers):
    y = 44 + i * 52
    if who == "Trang web":
        f.rect(26, y - 26, 34, 26, C("surface-2"), C("text-2"), 4)
        f.line(26, y - 19, 60, y - 19, C("text-2"), sw=1)
    else:
        f.add(f'<circle cx="43" cy="{y - 20}" r="6" fill="{C("text-2")}"/>')
        f.add(f'<path d="M32 {y} v-5 a11 9 0 0 1 22 0 v5 z" fill="{C("text-2")}"/>')
    f.text(70, y - 8, who, 12, C("text-2"))
    f.arrow(140, y - 12, 222, 125 - 12 + i * 8)
f.rect(228, 92, 104, 66, C("surface-2"), C("accent"), 12, sw=1.5)
f.text(280, 131, "DBMS", 15, C("text"), "middle", 600)
f.arrow(338, 116, 372, 116)
f.arrow(372, 134, 338, 134, C("lime"))
f.cylinder(378, 86, 86, 78, "Database")
f.text(421, 186, "một bản duy nhất", 11, C("muted"), "middle")
f.text(280, 186, "mọi yêu cầu đi qua đây", 11, C("accent"), "middle")
f.save("basic-01-vai-tro-dbms")

# 3. Two writes at once: the DBMS takes them in turn, everyone sees one result.
f = Fig(360)
for x, who, value in ((24, "Lan", "Đã giao"), (264, "Minh", "Đã hủy")):
    f.rect(x, 16, 192, 54, C("surface-2"), C("line-2"), 10)
    f.text(x + 12, 36, who + " gửi", 11, C("muted"))
    f.text(x + 12, 57, "Đơn 105: " + value, 13, C("text"), weight=500)
f.text(240, 96, "cùng lúc", 11, C("accent"), "middle")
f.arrow(120, 74, 196, 108)
f.arrow(360, 74, 284, 108)
f.rect(96, 112, 288, 104, C("surface-2"), C("accent"), 12, sw=1.5)
f.text(240, 134, "DBMS xếp lượt", 13, C("text"), "middle", 600)
for i, (n, value, who) in enumerate((("1", "Đã giao", "Lan"), ("2", "Đã hủy", "Minh"))):
    y = 148 + i * 30
    f.add(f'<circle cx="126" cy="{y + 11}" r="10" fill="{C("surface-3")}" stroke="{C("accent")}"/>')
    f.text(126, y + 15, n, 11, C("accent"), "middle", 600)
    f.text(146, y + 15, f"Đơn 105: {value}", 12, C("text-2"))
    f.text(368, y + 15, who, 11, C("muted"), "end")
f.arrow(240, 220, 240, 250)
f.rect(120, 254, 240, 50, C("accent-soft"), C("accent"), 10)
f.text(136, 276, "Database", 11, C("muted"))
f.text(136, 294, "Đơn 105", 12, C("text-2"))
f.rect(250, 278, 96, 22, C("lime-soft"), C("lime"), 6)
f.text(298, 293, "Đã hủy", 12, C("lime"), "middle", 600)
f.text(240, 334, "Lan và Minh đều thấy: Đơn 105 Đã hủy", 12, C("text"), "middle")
f.save("basic-01-xep-luot")
