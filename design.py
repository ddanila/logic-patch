"""Logic Patch revision A."""

from pcbkit import Board, k
from schematic import schematic

b = Board("logic-patch", 100, 100)
part, label, wire = b.part, b.label, b.wire
V, G = "VCC", "GND"
DIP = "Package_DIP:DIP-20_W7.62mm_Socket"
R = "Resistor_SMD:R_0603_1608Metric"
JP = "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm"


def header(cols, rows, male=False):
    t = "PinHeader" if male else "PinSocket"
    return f"Connector_{t}_2.54mm:{t}_{cols}x{rows:02}_P2.54mm_Vertical"


def cap(i, x, y):
    c = part(f"C{i}", "100n", "Capacitor_SMD:C_0603_1608Metric", x, y, [G, V])
    b.via(c[1], x - 2, y)


def block(i, x, y):
    u = f"U{i}"
    nets = [f"{u}.{p}" for p in range(1, 21)]
    ic = part(u, "Universal", DIP, x - 3.81, y, nets)
    cap(i, x + 3.81, y - 3)
    label(u, x - 2, y - 3, 1.3)
    for s in [-1, 1]:
        pins = list(range(1, 11) if s < 0 else range(20, 10, -1))
        signals = [f"{u}.P{p}" for p in pins]
        j = part(
            f"J{2 * i - (s < 0)}",
            "Patch",
            header(2, 10),
            x + s * 11.7 + 1.27,
            y,
            [n for n in signals for _ in range(2)],
        )
        for row, p in enumerate(pins):
            yy = y + 2.54 * row
            label(p, x + s * 15.9, yy, 0.85)
            a = 180 if s < 0 else 0
            r = part(
                f"R{i}{p:02}", "1k", R, x + s * 7, yy, [nets[p - 1], signals[row]], a
            )
            pull = part(
                f"R{i + 4}{p:02}", "100k", R, x + s * 7, yy, [nets[p - 1], G], a, True
            )
            wire(ic[p], r[1])
            wire(ic[p], pull[1], True)
            l = 2 * row + 1
            wire(r[2], j[l + (s > 0)])
            wire(j[l], j[l + 1])
            if p in [7, 8, 9, 10, 20]:
                rail = V if p == 20 else G
                link = part(
                    f"JP{i}{p:02}",
                    "Open",
                    JP,
                    x + s * 1.1,
                    yy,
                    [nets[p - 1], rail],
                    180 - a,
                    True,
                )
                wire(ic[p], link[1], True)
                if rail == V:
                    b.via(link[2], x - 0.85, yy, True)
                label("V" if p == 20 else str(2 * p), x - s * 1.55, yy, 0.85, True)
    label(u, x, y + 9, 1.5, True)


for i, (x, y) in enumerate([(19, 10), (81, 10), (19, 44), (81, 44)], 1):
    block(i, x, y)
for i, (x, y) in enumerate([(4, 4), (96, 4), (4, 96), (96, 96)], 1):
    part(f"H{i}", "M3", "MountingHole:MountingHole_3.2mm_M3", x, y, [])
# Octal monitor
ins = [f"SENSE{i}" for i in range(8)]
outs = [f"DRIVE{i}" for i in range(8)]
buf = part("U5", "74HC541", DIP, 46.19, 10, [G, *ins, G, *outs[::-1], G, V])
cap(5, 53.81, 7)
j = part("J9", "Monitor", header(1, 8), 40, 12.54, ins)
for i, n in enumerate(ins):
    y = 12.54 + i * 2.54
    label(i, 37.4, y, 0.9)
    wire(j[i + 1], buf[i + 2])
    r = part(f"R9{i}1", "100k", R, 43, y, [n, G], 0, True)
    wire(j[i + 1], r[1], True)
    r = part(f"R9{i}2", "2k2", R, 57, y, [outs[i], f"LED{i}"])
    led = part(
        f"D{i + 1}", "Red", "LED_SMD:LED_0805_2012Metric", 60.6, y, [G, f"LED{i}"], 180
    )
    wire(buf[18 - i], r[1])
    wire(r[2], led[2])
    b.via(led[1], 62.9, y)
# Independent sources
for i in range(8):
    x = 85 - 10 * i
    n = f"SW{i}"
    out = f"BIT{i}"
    sw = part(
        f"SW{i + 1}",
        "OS102011MS2Q",
        "Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q",
        x,
        89,
        [V, n, G],
        -90,
    )
    j = part(f"J{10 + i}", "Source", header(1, 2), x, 76, [out, out])
    r = part(f"R9{i}3", "1k", R, x + 3, 84, [out, n], -90, True)
    wire(j[1], j[2])
    b.path(j[2], r[1], [(x + 3, 81.54)], True)
    b.path(r[2], sw[2], [(x + 3, 90), (x + 2, 91)], True)
    label(i, x, 72.7, 1.4)
    label("1", x - 3.8, 87)
    label("0", x - 3.8, 95)
# Passive bus
bus = [G, V, *[f"D{i}" for i in range(8)], "CLK", "RST"]
prev = None
for col, x in enumerate([44, 50, 56]):
    j = part(f"J{18 + col}", "Bus", header(1, 12, col != 1), x, 39, bus)
    for i, n in enumerate(bus, 1):
        if col:
            wire(prev[i], j[i])
        else:
            label(n, 39.6, 39 + (i - 1) * 2.54, 0.8)
    prev = j
label("LOGIC PATCH", 50, 3, 1.65)
label("IN", 40, 9)
label("LED", 60, 9)
label("BUS", 50, 36)
label("REV A", 50, 97, 0.9)
bulk = part("C6", "10u", "Capacitor_SMD:C_1206_3216Metric", 60.5, 40.5, [G, V], 90)
b.via(bulk[1], 60.5, 44)
for y in [38, 70]:
    for x in [2, 65]:
        b.line((x, y), (x + 33, y))
b.plane(G, k.B_Cu)
b.plane(V, k.F_Cu)
b.save()


groups = []
for i in range(1, 5):
    groups.append(
        (
            f"U{i}   /   Socket, patch rows, series resistors, pull-downs and rail links",
            25.4 + (i - 1) % 2 * 406.4,
            25.4 + (i - 1) // 2 * 177.8,
            [
                [f"U{i}", f"C{i}"],
                [f"J{2 * i - 1}", f"J{2 * i}"],
                *[
                    [f"R{bank}{p:02}" for p in range(start, start + 10)]
                    for bank in (i, i + 4)
                    for start in (1, 11)
                ],
                [f"JP{i}{p:02}" for p in (7, 8, 9, 10, 20)],
            ],
        )
    )
groups.extend(
    [
        (
            "LED monitor   /   K on pin 1",
            25.4,
            381,
            [
                ["U5", "C5", "J9"],
                *[[f"R9{i}{t}" for i in range(8)] for t in (1, 2)],
                [f"D{i + 1}" for i in range(8)],
            ],
        ),
        (
            "Switches   /   common on pin 2",
            203.2,
            381,
            [
                [f"SW{i + 1}" for i in range(8)],
                [f"R9{i}3" for i in range(8)],
                [f"J{i + 10}" for i in range(8)],
            ],
        ),
        (
            "Bus and mounting",
            431.8,
            381,
            [["J18", "J19", "J20"], ["C6", "H1", "H2", "H3", "H4"]],
        ),
    ]
)
schematic(b, groups)
