"""Draws the basic-01 figures (spec 044) in the page's tokens.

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


# 1. Scattered: three places, one person who must remember them all.
f = Fig(250)
f.rect(24, 24, 120, 76, C("lime-soft"), C("lime"), 4)
f.text(36, 52, "Họp lúc 9h", 14, C("text"), weight=500)
f.text(36, 74, "giấy ghi chú", 11, C("muted"))
f.rect(176, 16, 128, 112, C("surface-2"), C("line-2"), 12)
f.text(188, 38, "Ghi chú", 12, C("muted"))
for i, s in enumerate(["Gửi báo giá", "Gọi khách", "Gọi khách"]):
    f.rect(188, 48 + i * 24, 10, 10, "none", C("muted"), 2)
    f.text(206, 57 + i * 24, s, 12, C("text-2"))
f.text(292, 105, "lặp", 10, C("error"), "end")
f.file(336, 30, 124, 92, "khach-hang.txt", ["An", "Bình", "Chi", "Dũng"])
# Another note dropped on top of the file hides its last names: covered, not labelled.
f.rect(340, 88, 108, 40, C("surface"), None, 4)
f.rect(340, 88, 108, 40, C("lime-soft"), C("lime"), 4)
f.text(352, 112, "Gọi lại Bình", 12, C("text"), weight=500)
f.person(240, 228)
for x2, y2 in ((90, 108), (240, 136), (396, 130)):
    f.line(240, 182, x2, y2, C("accent"), "3 5", 1.2)
f.text(240, 160, "?", 16, C("accent"), "middle", 600)
f.save("basic-01-1")

# 2. Growing: a few notes become many look-alike files, one fact in three versions.
f = Fig(300)
f.text(24, 24, "Ít dữ liệu", 12, C("muted"))
f.rect(24, 40, 110, 52, C("lime-soft"), C("lime"), 4)
f.text(34, 62, "Bình", 12, C("text"))
f.text(34, 80, "0901 234 567", 11, C("text-2"), code=True)
f.rect(24, 104, 110, 40, C("surface-2"), C("line-2"), 4)
f.text(34, 128, "Họp lúc 9h", 12, C("text-2"))
f.line(158, 30, 158, 284, C("line"), sw=1)
f.text(180, 24, "Nhiều dữ liệu", 12, C("muted"))
grid = [("khach_hang.xlsx", "0901 234 567", False), ("KH_moi.xlsx", "0901 234 567", False),
        ("KH_final.txt", "0908 111 222", True), ("ghi chu.txt", None, None),
        ("KH_final (2).txt", None, None), ("don-hang.xlsx", None, None)]
for i, (name, num, old) in enumerate(grid):
    x = 180 + (i % 2) * 144 + (i // 2 % 2) * 6
    y = 38 + (i // 2) * 66
    f.file(x, y, 134, 56, name)
    if num:
        ink = C("error") if old else C("text")
        f.rect(x + 6, y + 28, 122, 20, C("error-soft") if old else C("accent-soft"), C("error") if old else C("accent"), 4)
        f.text(x + 12, y + 42, "Bình " + num, 10, ink, code=True)
    else:
        f.line(x + 10, y + 36, x + 100, y + 36, C("line-2"), sw=1)
        f.line(x + 10, y + 46, x + 80, y + 46, C("line-2"), sw=1)
f.rect(186 + 94, 104 + 7, 26, 16, C("error-soft"), C("error"), 8)
f.text(186 + 107, 104 + 19, "cũ", 10, C("error"), "middle")
f.person(60, 276, C("muted"))
f.text(84, 236, "Số nào đúng?", 12, C("accent"))
f.save("basic-01-2")

# 3. Organise: the same scraps, sorted into one database.
f = Fig(220)
for i, (x, y) in enumerate(((20, 40), (70, 26), (30, 100), (84, 120), (40, 160))):
    f.rect(x, y, 56, 40, C("surface-2"), C("line-2"), 4)
    f.line(x + 8, y + 15, x + 44, y + 15, C("muted"), sw=1)
    f.line(x + 8, y + 26, x + 34, y + 26, C("muted"), sw=1)
f.arrow(160, 110, 236, 110)
f.text(198, 96, "Tổ chức dữ liệu", 11, C("accent"), "middle")
f.rect(256, 24, 204, 172, C("accent-soft"), C("accent"), 14)
f.text(358, 50, "Database", 14, C("text"), "middle", 600)
for i, s in enumerate(["Khách hàng", "Đơn hàng", "Sản phẩm", "Thanh toán"]):
    x = 272 + (i % 2) * 92
    y = 66 + (i // 2) * 62
    f.rect(x, y, 82, 50, C("surface-2"), C("line-2"), 8)
    f.text(x + 41, y + 22, s, 12, C("text"), "middle", 500)
    for j in range(2):
        f.line(x + 12, y + 33 + j * 7, x + 70, y + 33 + j * 7, C("line-2"), sw=1)
f.save("basic-01-3")

# 4. A free file against a structured table: the same four tasks.
f = Fig(320)
f.file(24, 16, 432, 118, "Việc cần làm.txt", [])
for i, s in enumerate(["gửi báo giá cho An - thứ 6", "gọi lại Bình", "Họp nhóm 3/11 ??", "nộp báo cáo (Chi làm)"]):
    f.text(40 + (i % 2) * 18, 56 + i * 19, s, 12, C("text-2"), italic=True)
f.text(456, 150, "ghi tự do", 11, C("muted"), "end")
f.rect(24, 164, 432, 140, C("accent-soft"), C("accent"), 12)
f.text(40, 188, "Database", 13, C("text"), weight=600)
cols = [("Tên việc", 40), ("Hạn hoàn thành", 150), ("Trạng thái", 256), ("Người phụ trách", 348)]
for s, x in cols:
    f.text(x, 212, s, 11, C("muted"))
f.line(40, 220, 440, 220, C("line-2"), sw=1)
rows = [("Gửi báo giá", "08/11", "Chưa xong", "An"), ("Gọi lại khách", "05/11", "Xong", "Bình"),
        ("Họp nhóm", "03/11", "Xong", "Chi"), ("Nộp báo cáo", "10/11", "Chưa xong", "Chi")]
for i, r in enumerate(rows):
    for (s, x), v in zip(cols, r):
        f.text(x, 238 + i * 18, v, 12, C("text"))
f.save("basic-01-4")

# 5. Roles: the learner asks the DBMS; only the DBMS touches the database.
f = Fig(210)
f.person(52, 138)
f.text(52, 160, "Người dùng", 12, C("text-2"), "middle")
f.rect(164, 80, 118, 60, C("surface-2"), C("accent"), 12, sw=1.5)
f.text(223, 116, "DBMS", 15, C("text"), "middle", 600)
f.cylinder(376, 74, 84, 76, "Database")
f.arrow(80, 98, 158, 98)
f.text(119, 90, "yêu cầu", 11, C("accent"), "middle")
f.arrow(158, 124, 80, 124, C("lime"))
f.text(119, 140, "kết quả", 11, C("lime"), "middle")
f.arrow(290, 102, 368, 102)
f.arrow(368, 120, 290, 120, C("lime"))
f.text(329, 140, "đọc, cập nhật", 10, C("muted"), "middle")
f.add(f'<path d="M60 74 C 150 12, 330 12, 412 66" fill="none" stroke="{C("faint")}" stroke-width="1.2" stroke-dasharray="3 5"/>')
f.add(f'<path d="M230 22 l12 12 M242 22 l-12 12" stroke="{C("error")}" stroke-width="2" stroke-linecap="round"/>')
f.text(236, 54, "không làm việc trực tiếp", 10, C("muted"), "middle")
f.save("basic-01-5")

# 6. A rule checked: an order for a customer who does not exist is refused.
f = Fig(240)
f.rect(24, 24, 140, 132, C("surface-2"), C("line-2"), 12)
f.text(38, 48, "Khách hàng", 12, C("muted"))
for i, (k, n) in enumerate([("1", "An"), ("2", "Bình"), ("3", "Chi")]):
    f.text(38, 76 + i * 24, k, 12, C("muted"), code=True)
    f.text(62, 76 + i * 24, n, 13, C("text"))
f.rect(200, 24, 256, 74, C("success-soft"), C("success"), 10)
f.text(216, 48, "Đơn hàng #101", 12, C("text"), weight=500)
f.text(216, 68, "Mã khách hàng: 2", 12, C("text-2"), code=True)
f.text(216, 87, "Khách 2 có thật: được lưu", 11, C("success"))
f.add(f'<path d="M426 54 l6 6 l12 -14" fill="none" stroke="{C("success")}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
f.rect(200, 118, 256, 96, C("error-soft"), C("error"), 10)
f.text(216, 142, "Đơn hàng #102", 12, C("text"), weight=500)
f.text(216, 162, "Mã khách hàng: 999", 12, C("text-2"), code=True)
f.text(216, 184, "Không có khách 999:", 11, C("error"))
f.text(216, 200, "DBMS không cho lưu", 11, C("error"), weight=600)
f.add(f'<path d="M436 136 l10 18 h-20 z" fill="none" stroke="{C("error")}" stroke-width="1.8" stroke-linejoin="round"/>')
f.text(436, 151, "!", 11, C("error"), "middle", 700)
f.line(164, 92, 200, 62, C("success"), "3 4", 1.2)
f.line(164, 140, 200, 164, C("error"), "3 4", 1.2)
f.save("basic-01-6")

# 7. From a question to an answer, in four steps.
f = Fig(300)
steps = [("1", "Người dùng hỏi", "“Cho tôi tên khách hàng”", False, C("text-2")),
         ("2", "SQL viết ra yêu cầu", "SELECT name FROM customers", True, C("text")),
         ("3", "DBMS tìm trong database", "đọc bảng customers, lấy cột name", False, C("text-2")),
         ("4", "Kết quả trả về", "An, Binh, Chi, Dung, Em, Giang", False, C("text"))]
for i, (n, head, body, code, ink) in enumerate(steps):
    y = 14 + i * 72
    f.rect(24, y, 432, 54, C("accent-soft") if code else C("surface-2"), C("accent") if code else C("line-2"), 10)
    f.add(f'<circle cx="52" cy="{y + 27}" r="13" fill="{C("surface-3")}" stroke="{C("accent")}"/>')
    f.text(52, y + 32, n, 12, C("accent"), "middle", 600)
    f.text(78, y + 22, head, 11, C("muted"))
    if n == "4":
        names = body.split(", ")
        pieces = '<tspan fill="var(--color-muted)">, </tspan>'.join(f"<tspan>{escape(x)}</tspan>" for x in names)
        f.add(f'<text x="78" y="{y + 41}" font-size="13" fill="{ink}">{pieces}</text>')
    else:
        f.text(78, y + 41, body, 13, ink, code=code)
    if i < 3:
        f.arrow(52, y + 56, 52, y + 70)
f.save("basic-01-7")
