"""Logic Patch revision C."""

from pcbkit import Board, k
from schematic import schematic

b = Board("logic-patch", 100, 100)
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
    cap(i, x + 3.3, y + 1.31, -90)
    label(u, x + 3.3, y - 2.6, 1.15)
    for side in (-1, 1):
        pins = list(range(1, 11) if side < 0 else range(20, 10, -1))
        signals = [f"{u}.P{p}" for p in pins]
        index = 2 * i - (side < 0)
        j = part(
            f"J{index}",
            "Patch",
            header(2, 10),
            x,
            y + side * 16.27 - 1.27,
            [n for n in signals for _ in range(2)],
            -90,
        )
        rn = bank(index, x + 2.54, y + side * 7.0, [nets[p - 1] for p in pins], 180)
        label("G", x + 2.54, y + side * 9.75, 0.85)
        for row, p in enumerate(pins):
            xx = x - 2.54 * row
            label(p, xx, y + side * 19.95, 0.85)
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


for i, (x, y) in enumerate([(25, 21.5), (94.5, 21.5), (25, 63.5), (94.5, 63.5)], 1):
    block(i, x, y)
for i, (x, y) in enumerate([(33, 4), (66.15, 4), (4, 96), (96, 96)], 1):
    part(f"H{i}", "M3", "MountingHole:MountingHole_3.2mm_M3", x, y, [])
# Octal monitor
ins = [f"SENSE{i}" for i in range(8)]
outs = [f"DRIVE{i}" for i in range(8)]
buf = part("U5", "74HC541", DIP, 45, 17, [G, *ins, G, *outs[::-1], G, V])
cap(5, 50.12, 13)
j = part("J9", "Monitor", header(1, 8), 36, 19.54, ins)
monitor = bank(9, 40.5, 17, ins, -90)
label("G", 40.5, 14, 0.85)
for i in range(8):
    y = 19.54 + i * 2.54
    label(i, 33, y, 0.9)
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
    label(i, 67, y, 0.9)
# Independent sources
for i in range(8):
    x = 87.5 - 10.5 * i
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
    j = part(f"J{10 + i}", "Source", header(1, 2), x - 5.25, 89, [out, out])
    r = part(f"R9{i}3", "1k", R, x - 5.25, 95, [out, n], -90)
    wire(j[1], j[2])
    wire(j[2], r[1])
    b.path(r[2], sw[2], [(x - 3, 95.29), (x - 3, 92), (x - 2, 91)], True)
    label(i, x - 5.25, 86, 1.15)
label("1", 92, 87)
label("0", 92, 95)
# Power and ground
bat = part(
    "J21",
    "Battery",
    "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical",
    39.5,
    3,
    [G, "BAT"],
)
sel = part("J22", "Select", header(1, 3), 47.46, 3, ["BAT", V, "EXT"], 90)
ext = part("J23", "External", header(1, 2), 58, 3, ["EXT", G], 90)
wire(bat[2], sel[1], width=0.6)
wire(ext[1], sel[3], width=0.6)
label("BAT", 40.5, 7, 0.8)
label("-", 37, 7)
label("+", 44, 7)
for i, n in enumerate("BVE"):
    label(n, 47.46 + 2.54 * i, 6, 0.9)
label("EXT", 59.27, 6, 0.9)
label("+", 55.6, 3)
label("-", 63, 3)
part("J24", "Ground", header(1, 4), 37, 79, [G] * 4, 90)
label("GND", 40.81, 82)
# Passive bus with a normally unpowered adapter port.

bus = [G, V, *[f"D{i}" for i in range(8)], "CLK", "RST"]
prev = None
for col, x in enumerate([44, 50, 56]):
    port = bus.copy()
    if col == 2:
        port[1] = "ADP_V"
    j = part(
        f"J{18 + col}", "Adapter" if col == 2 else "Bus", header(1, 12), x, 47, port
    )
    for i, n in enumerate(bus, 1):
        if col:
            if n != V:
                wire(prev[i], j[i])
        else:
            label(n, 39.6, 47 + (i - 1) * 2.54, 0.8)
    prev = j
adapter_link = part("JP1", "Open", JP, 53, 49.54, [V, "ADP_V"], 0, True)
wire(j[2], adapter_link[2], True)
b.via(adapter_link[1], 52.35, 48.2, True)
label("PWR", 53, 52, 0.8, True)
label("ADP", 56, 44, 0.85)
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
label("LOGIC PATCH", 50, 9.5, 1.45)
label("IN", 36, 16)
label("LED", 63, 16)
label("BUS", 50, 44)
label("REV C", 56, 80, 1)
part("C6", "10u", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", 62, 48, [V, G])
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
            "Power select and clock",
            558.8,
            381,
            [["J21", "J22", "J23", "J24"], ["JP1", "J25", "R1", "R2", "J26"]],
        ),
    ]
)
schematic(b, groups)
