"""The drawing kit for lesson figures (spec 044): SVG in the page's tokens, no fonts or
colours of its own, a viewBox and no fixed size, so the figure scales with the text column.

Each course script (`figures/<name>.py`) imports this and writes its pictures where the
drafts point: `docs/lessons/images/<unit>/<name>.svg`."""

import math
from pathlib import Path
from xml.sax.saxutils import escape

IMAGES = Path(__file__).resolve().parents[1] / "images"


def C(name: str) -> str:
    """A colour token of the page."""
    return f"var(--color-{name})"


def K(clause: str) -> str:
    """A clause's colour (FROM, WHERE…), as the Stepper paints it."""
    return f"var(--clause-{clause})"


class Fig:
    def __init__(self, width: int, height: int):
        self.w, self.h, self.parts = width, height, []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill="none", stroke=None, rx=8, dash=None, sw=1):
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        if dash:
            a += f' stroke-dasharray="{dash}"'
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{a}/>')

    def text(
        self, x, y, s, size=13, fill=None, anchor="start", weight=None, code=False, italic=False
    ):
        fill = fill or C("text-2")
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if weight:
            a += f' font-weight="{weight}"'
        if code:
            a += ' class="code"'
        if italic:
            a += ' font-style="italic"'
        self.add(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a}>{escape(str(s))}</text>'
        )

    def line(self, x1, y1, x2, y2, stroke=None, dash=None, sw=1.5):
        stroke = stroke or C("line-2")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round"{d}/>'
        )

    def path(self, d, stroke=None, fill="none", sw=1.5, dash=None):
        stroke = stroke or C("line-2")
        a = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"{a}/>'
        )

    def head(self, x2, y2, angle, stroke):
        p = [
            (x2, y2),
            (x2 - 8 * math.cos(angle - 0.45), y2 - 8 * math.sin(angle - 0.45)),
            (x2 - 8 * math.cos(angle + 0.45), y2 - 8 * math.sin(angle + 0.45)),
        ]
        pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in p)
        self.add(f'<polygon points="{pts}" fill="{stroke}"/>')

    def arrow(self, x1, y1, x2, y2, stroke=None, dash=None, sw=1.6):
        stroke = stroke or C("accent")
        self.line(x1, y1, x2, y2, stroke, dash, sw)
        self.head(x2, y2, math.atan2(y2 - y1, x2 - x1), stroke)

    def box(
        self,
        x,
        y,
        w,
        h,
        lines,
        fill=None,
        stroke=None,
        ink=None,
        size=13,
        weight=None,
        rx=8,
        code=False,
    ):
        self.rect(x, y, w, h, fill or C("surface-2"), stroke or C("line-2"), rx)
        top = y + h / 2 - (len(lines) - 1) * (size + 4) / 2 + size * 0.35
        for k, line in enumerate(lines):
            self.text(
                x + w / 2,
                top + k * (size + 4),
                line,
                size,
                ink or C("text"),
                "middle",
                weight,
                code=code,
            )

    def tick(self, x, y, ok=True):
        """A tick or a cross in a small circle, centred at (x, y)."""
        tone = C("success") if ok else C("error")
        soft = C("success-soft") if ok else C("error-soft")
        self.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{soft}" stroke="{tone}"/>')
        if ok:
            self.path(f"M{x - 4} {y} l3 3 l5 -6", tone, sw=1.8)
        else:
            self.path(f"M{x - 3.5} {y - 3.5} l7 7 M{x + 3.5} {y - 3.5} l-7 7", tone, sw=1.8)

    def save(self, unit: str, name: str) -> Path:
        out = IMAGES / unit / f"{name}.svg"
        out.parent.mkdir(parents=True, exist_ok=True)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}">\n'
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )
        out.write_text(svg)
        return out
