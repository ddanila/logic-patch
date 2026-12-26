"""Audit the saved design without importing the board generator."""

import pcbnew as k

from layout import BATTERY, MOUNTS, PITCH, ROW, SOCKETS

board = k.LoadBoard("logic-patch.kicad_pcb")
assert board.GetCopperLayerCount() == 2
edges = [d for d in board.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
corners = [(0, 0), (100, 0), (100, 100), (0, 100)]
assert len(edges) == 4
assert {(tuple(k.ToMM(d.GetStart())), tuple(k.ToMM(d.GetEnd()))) for d in edges} == set(
    zip(corners, corners[1:] + corners[:1])
)
parts = {f.GetReference(): f for f in board.GetFootprints()}
assert len(parts) == len(list(board.GetFootprints())) == 194
checked = set()


def check(ref, value, *nets):
    f = parts[ref]
    assert f.GetValue() == value, ref
    got = {int(p.GetNumber()): p.GetNetname() for p in f.Pads() if p.GetNumber()}
    assert got == dict(
        enumerate(
            (net if net.startswith("unconnected-") else "/" + net for net in nets), 1
        )
    ), (ref, got, nets)
    checked.add(ref)


for i in range(1, 5):
    check(f"H{i}", "M3")
    u = f"U{i}"
    check(u, "Universal", *[f"{u}.{p}" for p in range(1, 21)])
    for p in range(1, 21):
        raw = f"{u}.{p}"
        patch = f"{u}.P{p}"
        check(f"R{i * 100 + p}", "1k", raw, patch)

        if p in (7, 8, 9, 10, 20):
            check(f"JP{i * 100 + p}", "Open", raw, "VCC" if p == 20 else "GND")
    for j, seq in ((2 * i - 1, range(1, 11)), (2 * i, range(20, 10, -1))):
        check(f"RN{j}", "100k bussed", "GND", *[f"{u}.{p}" for p in seq])
        check(f"J{j}", "Patch", *[f"{u}.P{p}" for p in seq for _ in range(2)])
for i in range(1, 6):
    check(f"C{i}", "100n", "GND", "VCC")
check("C6", "10u", "VCC", "GND")
check("RN9", "100k bussed", "GND", *[f"SENSE{i}" for i in range(8)])
check(
    "U5",
    "74HC541",
    *[
        "GND",
        "SENSE0",
        "SENSE1",
        "SENSE2",
        "SENSE3",
        "SENSE4",
        "SENSE5",
        "SENSE6",
        "SENSE7",
        "GND",
        "DRIVE7",
        "DRIVE6",
        "DRIVE5",
        "DRIVE4",
        "DRIVE3",
        "DRIVE2",
        "DRIVE1",
        "DRIVE0",
        "GND",
        "VCC",
    ],
)
check("J9", "Monitor", *[f"SENSE{i}" for i in range(8)])
for i in range(8):
    check(f"SW{i + 1}", "OS102011MS2Q", "VCC", f"SW{i}", "GND")
    check(f"J{i + 10}", "Source", f"BIT{i}", f"BIT{i}")
    check(f"R{903 + 10 * i}", "1k", f"BIT{i}", f"SW{i}")
    check(f"R{902 + 10 * i}", "2k2", f"DRIVE{i}", f"LED{i}")
    check(f"D{i + 1}", "Red", "GND", f"LED{i}")
for i in (18, 19, 20):
    check(
        f"J{i}",
        "Adapter" if i == 20 else "Bus",
        "GND",
        {18: "BUS_A", 19: "BUS_B", 20: "ADP_V"}[i],
        *[f"D{n}" for n in range(8)],
        "CLK",
        "RST",
    )
check("J21", "BAT", "GND", "BAT")
check("J23", "EXT", "GND", "EXT")
check("F1", "MF-R010", "BAT", "BAT_F")
check("F2", "MF-R010", "EXT", "EXT_F")
check("D9", "1N5817", "BAT_OK", "BAT_F")
check("D10", "1N5817", "EXT_OK", "EXT_F")
check("SW9", "OS102011MS2Q", "BAT_OK", "SELECTED", "EXT_OK")
check("SW10", "OS102011MS2Q", "SELECTED", "VCC", "unconnected-(SW10-Pad3)")
check("D11", "Power", "GND", "PILOT")
check("R4", "2k2", "PILOT", "VCC")
check("JP2", "Open", "VCC", "BUS_A")
check("JP3", "Open", "VCC", "BUS_B")
check("J24", "Ground", *["GND"] * 4)
check("J25", "Clock in", "GND", "CLK_IN")
check("J26", "Clock out", "CLK", "CLK")
check("JP1", "Open", "VCC", "ADP_V")
check("R1", "1k", "CLK_IN", "CLK")
check("R2", "100k", "CLK_IN", "GND")

# Guard physical orientation as well as net names. The old female two-row
# footprint put even pins to the left of the odd ones.
for i in sorted(set(range(1, 27)) - {22}):
    f = parts[f"J{i}"]
    if i in (21, 23):
        assert (
            f.GetFPIDAsString() == "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical"
        )
    else:
        assert f.GetFPIDAsString().startswith("Connector_PinHeader_2.54mm:PinHeader_")
    pads = {int(p.GetNumber()): p.GetPosition() for p in f.Pads()}
    if i <= 8:
        assert pads[1].y < pads[2].y and pads[1].x > pads[3].x
    elif 21 <= i <= 24:
        assert pads[1].x < pads[2].x and pads[1].y == pads[2].y
    else:
        assert pads[1].y < pads[2].y and pads[1].x == pads[2].x
assert checked == parts.keys()
# Confirm physical header positions used by the printed overlays.

for i, xy in enumerate(MOUNTS, 1):
    assert tuple(k.ToMM(parts[f"H{i}"].GetPosition())) == xy
assert tuple(k.ToMM(parts["J21"].GetPosition())) == BATTERY
for i, (x, y) in enumerate(SOCKETS, 1):
    for side in (-1, 1):
        for p in parts[f"J{2 * i - (side < 0)}"].Pads():
            row, offset = divmod(int(p.GetNumber()) - 1, 2)
            assert tuple(k.ToMM(p.GetPosition())) == (
                round(x - row * PITCH, 3),
                round(y + side * ROW + (offset - 0.5) * PITCH, 3),
            )


# Exhaustively model both SPDT connections with the rear links open.
def net(ref, pin):
    return parts[ref].FindPadByNumber(str(pin)).GetNetname()


for selected in (1, 3):
    for state in (1, 3):
        edges = [
            (net("SW9", selected), net("SW9", 2)),
            (net("SW10", state), net("SW10", 2)),
        ]
        for n in (1, 2):
            edges.extend(
                [
                    (net(f"F{n}", 1), net(f"F{n}", 2)),
                    (net(f"D{8 + n}", 2), net(f"D{8 + n}", 1)),
                ]
            )
        for source in ("/BAT", "/EXT"):
            live = {source}
            for _ in edges:
                live.update(b for a, b in edges if a in live)
            assert ("/VCC" in live) == (
                state == 1 and source == ("/BAT" if selected == 1 else "/EXT")
            )
            assert not live & {"/BUS_A", "/BUS_B", "/ADP_V", "/GND"}
            assert live & {"/BAT", "/EXT"} == {source}

for ref, f in parts.items():
    if not ref.startswith("JP"):
        assert all(p.GetDrillSize().x > 0 for p in f.Pads()), ref
    if ref.startswith("RN"):
        count = 9 if ref == "RN9" else 11
        assert f.GetFPIDAsString() == f"Resistor_THT:R_Array_SIP{count}"
        pins = {int(p.GetNumber()): p.GetPosition() for p in f.Pads()}
        assert pins[1].y < pins[2].y if ref == "RN9" else pins[1].x > pins[2].x, ref
print(f"Validated {len(checked)} footprints and all numbered pad assignments")

# Compare post discs with all non-mounting pad envelopes, including switch tabs.
for ref, footprint in parts.items():
    if ref.startswith("H"):
        continue
    for p in footprint.Pads():
        rect = p.GetBoundingBox()
        x, y = k.ToMM(rect.GetPosition())
        w, h = k.ToMM(rect.GetSize())
        for cx, cy in MOUNTS:
            dx = max(x - cx, cx - x - w, 0)
            dy = max(y - cy, cy - y - h, 0)
            assert dx * dx + dy * dy > 3.4**2, (ref, cx, cy)
print("All solder pads clear the four 6.6 mm support posts")
