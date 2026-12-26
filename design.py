"""Logic Patch revision F."""

from layout import BATTERY, DIODE, MOUNTS, PH, PITCH, ROW, SIZE, SLIDE, SOCKETS
from pcbkit import Board, k
from schematic import schematic

b = Board("logic-patch", SIZE, SIZE)
part, label, wire = b.part, b.label, b.wire
V, G = "VCC", "GND"
DIP = "Package_DIP:DIP-20_W7.62mm_Socket"
R = "Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical"
JP = "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm"


def header(cols, rows):
    return f"Connector_PinHeader_2.54mm:PinHeader_{cols}x{rows:02}_P2.54mm_Vertical"


def cap(i, x, y, angle=0):
    part(
        f"C{i}",
        "100n",
        "Capacitor_THT:C_Disc_D3.8mm_W2.6mm_P2.50mm",
        x,
        y,
        [G, V],
        angle,
    )


def bank(i, x, y, nets, angle):
    return part(
        f"RN{i}",
        "100k bussed",
        f"Resistor_THT:R_Array_SIP{len(nets) + 1}",
        x,
        y,
        [G, *nets],
        angle,
    )


def block(i, x, y):
    # Local +X runs down the board, local +Y runs toward the left.
    u = f"U{i}"
    nets = [f"{u}.{p}" for p in range(1, 21)]
    ic = part(u, "Universal", DIP, x, y - 3.81, nets, -90)
    cap(i, x + 3.65, y + 1.31, -90)
    label(u, x + 3.65, y - 2.6, 1.3)
    for side in (-1, 1):
        pins = list(range(1, 11) if side < 0 else range(20, 10, -1))
        signals = [f"{u}.P{p}" for p in pins]
        index = 2 * i - (side < 0)
        j = part(
            f"J{index}",
            "Patch",
            header(2, 10),
            x,
            y + side * ROW - 1.27,
            [n for n in signals for _ in range(2)],
            -90,
        )
        rn = bank(index, x + 2.54, y + side * 7.0, [nets[p - 1] for p in pins], 180)
        label("G", x + 2.54, y + side * 9.75, 0.85)
        for row, p in enumerate(pins):
            xx = x - PITCH * row
            label(p, xx, y + side * 19.95, 1.0)
            r = part(
                f"R{i}{p:02}",
                "1k",
                R,
                xx,
                y + side * 9.65,
                [nets[p - 1], signals[row]],
                -90 * side,
            )
            wire(ic[p], rn[row + 2])
            wire(rn[row + 2], r[1])
            first = 2 * row + 1
            wire(r[2], j[first + (side < 0)])
            wire(j[first], j[first + 1])
            if p in (7, 8, 9, 10, 20):
                rail = V if p == 20 else G
                link = part(
                    f"JP{i}{p:02}",
                    "Open",
                    JP,
                    xx,
                    y + side * 1.1,
                    [nets[p - 1], rail],
                    90 * side,
                    True,
                )
                wire(ic[p], link[1], True)
                if rail == V:
                    b.via(link[2], xx, y - 0.85, True)
                label("V" if p == 20 else str(2 * p), xx, y - side * 1.55, 0.8, True)
    label(u, x - 9, y, 1.5, True)


for i, (x, y) in enumerate(SOCKETS, 1):
    block(i, x, y)
for i, (x, y) in enumerate(MOUNTS, 1):
    part(f"H{i}", "M3", "MountingHole:MountingHole_3.2mm_M3", x, y, [])
# Octal monitor
ins = [f"SENSE{i}" for i in range(8)]
outs = [f"DRIVE{i}" for i in range(8)]
buf = part("U5", "74HC541", DIP, 45, 17, [G, *ins, G, *outs[::-1], G, V])
cap(5, 50.12, 13.7)
j = part("J9", "Monitor", header(1, 8), 36, 19.54, ins)
monitor = bank(9, 40.5, 17, ins, -90)
label("G", 40.5, 14, 0.85)
for i in range(8):
    y = 19.54 + i * 2.54
    label(i, 33, y, 1)
    wire(j[i + 1], monitor[i + 2])
    wire(monitor[i + 2], buf[i + 2])
    r = part(f"R9{i}2", "2k2", R, 56, y, [outs[i], f"LED{i}"])
    led = part(
        f"D{i + 1}",
        "Red",
        "LED_THT:LED_Rectangular_W3.9mm_H1.8mm",
        64,
        y,
        [G, f"LED{i}"],
        180,
    )
    wire(buf[18 - i], r[1])
    wire(r[2], led[2])
    label(i, 67, y, 1)
# Independent sources
for i in range(8):
    x = 50 + (3.5 - i) * 4 * PITCH
    n = f"SW{i}"
    out = f"BIT{i}"
    sw = part(
        f"SW{i + 1}",
        "OS102011MS2Q",
        SLIDE,
        x,
        89,
        [V, n, G],
        -90,
    )
    j = part(f"J{10 + i}", "Source", header(1, 2), x - 2 * PITCH, 89, [out, out])
    r = part(f"R9{i}3", "1k", R, x - 2 * PITCH, 95, [out, n], -90)
    wire(j[1], j[2])
    wire(j[2], r[1])
    b.path(r[2], sw[2], [(x - 3, 95.46), (x - 3, 92), (x - 2, 91)], True)
    label(i, x - 2 * PITCH, 86, 1.15)
label("1", 90.5, 87)
label("0", 90.5, 95)


# A single plug makes the choice of battery or bench supply mechanical.
plug = part("J21", "B2B-PH-K", PH, *BATTERY, [G, "VIN"])
fuse = part("F1", "MF-R010", "Patch:MF-R010", 46.1, 3.3, ["VIN", "FUSED"])
diode = part("D9", "1N5817", DIODE, 58.42, 3.3, ["PROTECTED", "FUSED"], 180)
b.parts["D9"].Models()[0].m_Filename = "${KIPRJMOD}/Patch.pretty/DO41.wrl"
for mark in b.parts["D9"].GraphicalItems():
    if isinstance(mark, k.PCB_TEXT) and mark.GetLayer() == k.F_SilkS:
        mark.SetTextSize(k.VECTOR2I(820000, 820000))
        mark.SetTextThickness(120000)
power = part(
    "SW10",
    "OS102011MS2Q",
    SLIDE,
    58.42,
    10,
    ["PROTECTED", V, "unconnected-(SW10-Pad3)"],
)
for a, z in [(plug[2], fuse[1]), (fuse[2], diode[2]), (diode[1], power[1])]:
    wire(a, z, width=0.55)
label("-   +", 40.8, 7.8, 1)
label("3.3-5V", 40.8, 10, 1)
label("ON", 53.8, 10, 1)
label("OFF", 66.9, 10, 1)
indicator = part("D11", "Power", "LED_THT:LED_D3.0mm", 32.7, 10, [G, "PILOT"])
limit = part("R4", "2k2", R, 35.24, 13.4, ["PILOT", V])
wire(indicator[2], limit[1])
label("PWR", 33, 13.4, 0.85)
part("J24", "Ground", header(1, 4), 37, 79, [G] * 4, 90)
label("GND", 40.81, 82)
# Passive bus with a normally unpowered adapter port.

bus = [G, V, *[f"D{i}" for i in range(8)], "CLK", "RST"]
prev = None
for col, x in enumerate([44, 50, 56]):
    port = bus.copy()
    port[1] = ["BUS_A", "BUS_B", "ADP_V"][col]
    j = part(
        f"J{18 + col}", "Optional" if col == 2 else "Bus", header(1, 12), x, 47, port
    )
    if col == 2:
        b.parts["J20"].SetDNP(True)
    for i, n in enumerate(bus, 1):
        if col:
            if n != V:
                wire(prev[i], j[i])
        else:
            label("V*" if n == V else n, 39.6, 47 + (i - 1) * PITCH, 1)
    num = [2, 3, 1][col]
    link = part(f"JP{num}", "Open", JP, x - 2.95, 49.54, [V, port[1]], 0, True)
    wire(j[2], link[2], True)
    b.via(link[1], x - 3.6, 48.2, True)
    label(f"V{num}", x - 2.95, 52, 0.85, True)
    prev = j
label("OPT", 56, 44, 1)
label("CLK", 63, 55, 0.9)
clk = part("J25", "Clock in", header(1, 2), 63, 58, [G, "CLK_IN"])
label("G", 66, 58, 0.8)
label("I", 66, 60.54, 0.8)
series = part("R1", "1k", R, 63, 64, ["CLK_IN", "CLK"], -90)
pull = part("R2", "100k", R, 66, 64, ["CLK_IN", G], -90)
wire(clk[2], series[1])
wire(series[1], pull[1])
tap = part("J26", "Clock out", header(1, 2), 63, 72.4, ["CLK", "CLK"])
wire(series[2], tap[1])
wire(tap[1], tap[2])
wire(j[11], tap[1])
label("O", 66, 72.4, 0.8)
label("O", 66, 74.94, 0.8)
label("LOGIC PATCH", 47, 42.1, 1)
label("IN", 36, 16)
label("LED", 63, 16)
label("BUS", 47, 44)
label("REV F", 56, 80, 1)
part("C6", "10u", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", 47, 9.5, [V, G])


# Rear legends are mirrored by Board.label. Align them with the component banks.
def rear(text, x, y, size=1):
    label(text, x, y, size, True)


for i, (x, y) in enumerate(SOCKETS, 1):
    for side in (-1, 1):
        rear(f"RN{2 * i - (side < 0)} 100k", x - 10, y + side * 5.42, 0.85)
        rear("1k", x + 2.55, y + side * 10.8, 0.9)
    rear(f"C{i}", x + 3.4, y - 2.6, 0.9)
for x, heading in [(40.7, "DIP"), (36.5, "GND"), (32.3, "V")]:
    rear(heading, x, 55)
for row, n in enumerate((14, 16, 18, 20)):
    for x, num in [(40.7, n), (36.5, n // 2), (32.3, 20)]:
        rear(str(num), x, 58 + row * 2.7)
rear("POWER OFF", 36.5, 70)
rear("V + ONE SIZE", 36.5, 72.7, 0.9)
rear("V1 J20   V2 J18   V3 J19", 55, 82.4, 1)
rear("BRIDGE FOR VCC", 55, 80)
rear("J21", 37, 6.1, 0.9)
rear("-", 39.8, 6.1)
rear("+", 41.8, 6.1)
rear("F1", 48, 6)
rear("C6 +", 47, 12)
rear("R4 2k2", 34, 16)
rear("D11", 34, 7.8, 0.85)
rear("D9", 55.1, 6)
rear("K", 58.42, 6)
rear("SW10", 59, 13.5, 0.9)
rear("RN9", 38.25, 15, 0.85)
rear("U5", 48.81, 27, 1.3)
rear("2k2", 60, 16)
rear("LED K", 64, 16)
rear("R1 1k", 60, 65, 0.85)
rear("R2 100k", 65, 69, 0.85)
rear("SWITCHES  1k", 17, 83.8, 1)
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
                    [f"R{i}{p:02}" for p in range(start, start + 10)]
                    for start in (1, 11)
                ],
                [f"RN{2 * i - 1}", f"RN{2 * i}"],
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
                ["RN9"],
                [f"R9{i}2" for i in range(8)],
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
        (
            "Power and clock",
            558.8,
            381,
            [
                ["J21", "F1", "D9", "SW10"],
                ["JP1", "JP2", "JP3", "J25", "R1", "R2", "J26"],
                ["R4", "D11", "J24"],
            ],
        ),
    ]
)
schematic(b, groups)
