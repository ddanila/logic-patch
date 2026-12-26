"""One physical coordinate system for the printable cards and SVGs."""

import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from layout import PITCH, ROW

out = Path("overlays")
out.mkdir(exist_ok=True)
chips = json.loads(Path("chips.json").read_text())
assert len(chips) == 15
W = 10 * PITCH + 1
H = 2 * ROW - 2 * PITCH - 1
assert H > 26
navy = "#17324a"
blue = "#165998"
green = "#006654"
tones = {
    "in": blue,
    "out": green,
    "io": "#733995",
    "rail": "#ac3b18",
    "empty": "#88949d",
}
pdf = out / "logic-patch.pdf"
c = Canvas(str(pdf), pagesize=A4, invariant=True)
c.setTitle("Logic Patch   /   DIP pin overlays")


def text(x, y, t, size, color=navy, angle=0, center=False):
    c.saveState()
    c.translate(x * mm, A4[1] - y * mm)
    c.rotate(-angle)
    c.setFont("Helvetica-Bold", size * mm)
    c.setFillColor(HexColor(color))
    (c.drawCentredString if center else c.drawString)(0, 0, t)
    c.restoreState()


def box(x, y, w, h, fill=None):
    c.setStrokeColor(HexColor("#79909c"))
    if fill:
        c.setFillColor(HexColor(fill))
    c.setLineWidth(0.12 * mm)
    c.rect(
        x * mm, A4[1] - (y + h) * mm, w * mm, h * mm, stroke=not fill, fill=bool(fill)
    )


text(14, 18, "Logic Patch", 7)
text(158, 17, "REV E    /    74HC", 3, blue)
text(
    14,
    27,
    "Print A4 at 100%. Cut along each border. Align pin 1 at the upper right with the switches below.",
    3,
)
for i, (k, v) in enumerate(tones.items()):
    x = 14 + 36 * i
    box(x, 33, 3, 3, v)
    text(
        x + 5,
        35.6,
        dict(zip(tones, ["Input", "Output", "Bidirectional", "Power", "Unused"]))[k],
        2.65,
        v,
    )
refs = [
    "# Pin references",
    "",
    "Numbered in package order. A slash means active low or complemented. Output pins start with `>`, bidirectional pins with `=`. All other signals are inputs. Each array in `chips.json` holds the function, block legend and ordered pins. GND is halfway and VCC is last. Pin labels are abbreviated to fit. The small numbers on cards are IC pin numbers.",
    "",
    "| Device | TI package diagram | DIP |",
    "|---|---|---|",
]
for index, (suffix, (name, symbol, raw)) in enumerate(chips.items()):
    pins = raw.split()
    N = len(pins)
    assert N in (14, 16, 20) and pins[N // 2 - 1] == "GND" and pins[-1] == "VCC"
    chip = "74HC" + suffix
    part = ("CD" if suffix == "283" else "SN") + chip
    pg = 1 if suffix == "161" else 3
    refs.append(
        f"| {part} | [Page {pg}](https://www.ti.com/lit/ds/symlink/{part.lower()}.pdf#page={pg}) | {N} |"
    )
    x = 14 + (index % 3) * 62
    y = 48 + (index // 3) * 41
    box(x, y, W, H)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white" stroke="#79909c" stroke-width=".2"/>'
    ]

    def mark(u, v, t, size, col, angle=0, x=x, y=y, svg=svg):
        text(x + u, y + v, t, size, col, angle, True)
        svg.append(
            f'<text transform="translate({u:.3f} {v:.3f}) rotate({angle})" text-anchor="middle" fill="{col}" font-family="Helvetica,Arial,sans-serif" font-weight="bold" font-size="{size}">{escape(t)}</text>'
        )

    seen = []
    for slot in range(1, 21):
        upper = slot <= 10
        col = slot - 1 if upper else 20 - slot
        u = W / 2 + (4.5 - col) * PITCH
        pin = slot if upper else slot - 20 + N
        token = pins[pin - 1] if col < N // 2 else "-"
        kind = (
            "empty"
            if token == "-"
            else "rail"
            if token in {"VCC", "GND"}
            else {">": "out", "=": "io"}.get(token[0], "in")
        )
        color = tones[kind]
        if token != "-":
            seen.append(pin)
            mark(u, 1.8 if upper else H - 0.65, str(pin), 1.33, color)
        mark(u - 0.54, 5.55 if upper else H - 5.55, token.lstrip(">="), 1.68, color, 90)
    assert seen == list(range(1, N + 1))
    mark(W / 2, 11.9, chip, 2.95, navy)
    # IEC-style function block between the pin rows.
    glyph = {"00": "&", "04": "1", "08": "&", "32": ">=1", "86": "=1"}.get(suffix)
    if glyph:
        box(x + W / 2 - 3, y + 12.6, 6, 3.2)
        svg.append(
            f'<rect x="{W / 2 - 3}" y="12.6" width="6" height="3.2" stroke="{blue}" stroke-width=".15" fill="none"/>'
        )
        mark(W / 2, 14.95, glyph, 1.9, blue)
        if suffix in ("00", "04"):
            c.setStrokeColor(HexColor(blue))
            c.circle((x + W / 2 + 3.45) * mm, A4[1] - (y + 14.2) * mm, 0.45 * mm)
            svg.append(
                f'<circle cx="{W / 2 + 3.45}" cy="14.2" r=".45" stroke="{blue}" stroke-width=".15" fill="none"/>'
            )
    else:
        mark(W / 2, 15.2, symbol, 2, blue)
    mark(W / 2, 17.7, f"V   +   {N}     |     PIN 1  ^", 1.33, navy)
    text(x + 29, y + 9, chip, 3.55)
    text(x + 29, y + 14, name, 2.48, blue)
    text(x + 29, y + 19, f"Links   V + {N}", 2.45)
    svg.append("</svg>")
    path = out / (chip + ".svg")
    path.write_text("\n".join(svg) + "\n")
    ElementTree.parse(path)
text(
    14,
    259,
    "The small numbers show IC pins. Use the aligned columns to patch. A slash marks active low or inverted.",
    2.85,
)
text(
    14,
    266,
    "Fit the card on the IC with removable tape. Configure both rear links with power disconnected.",
    2.85,
)
box(14, 278, 50, 0.25, navy)
for x in [14, 64]:
    box(x - 0.1, 276.6, 0.2, 3, navy)
text(69, 279, "50 mm calibration", 2.8)
text(154, 279, "2.54 mm pin pitch", 2.8, blue)
c.save()
page = PdfReader(str(pdf)).pages[0]
assert (
    abs(float(page.mediabox.width) / mm - 210) < 0.01
    and abs(float(page.mediabox.height) / mm - 297) < 0.01
)
assert all("74HC" + n in page.extract_text() for n in chips)
(out / "README.md").write_text("\n".join(refs) + "\n")
