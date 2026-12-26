"""Audit the saved design without importing the board generator."""

import pcbnew as k

board = k.LoadBoard("logic-patch.kicad_pcb")
assert board.GetCopperLayerCount() == 2
edges = [d for d in board.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
corners = [(0, 0), (100, 0), (100, 100), (0, 100)]
assert len(edges) == 4
assert {(tuple(k.ToMM(d.GetStart())), tuple(k.ToMM(d.GetEnd()))) for d in edges} == set(
    zip(corners, corners[1:] + corners[:1])
)
parts = {f.GetReference(): f for f in board.GetFootprints()}
assert len(parts) == len(list(board.GetFootprints())) == 185
checked = set()


def check(ref, value, *nets):
    f = parts[ref]
    assert f.GetValue() == value, ref
    got = {int(p.GetNumber()): p.GetNetname() for p in f.Pads() if p.GetNumber()}
    assert got == dict(enumerate(("/" + net for net in nets), 1)), (ref, got, nets)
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
        "ADP_V" if i == 20 else "VCC",
        *[f"D{n}" for n in range(8)],
        "CLK",
        "RST",
    )
check("J21", "Battery", "GND", "BAT")
check("J22", "Select", "BAT", "VCC", "EXT")
check("J23", "External", "EXT", "GND")
check("J24", "Ground", *["GND"] * 4)
check("J25", "Clock in", "GND", "CLK_IN")
check("J26", "Clock out", "CLK", "CLK")
check("JP1", "Open", "VCC", "ADP_V")
check("R1", "1k", "CLK_IN", "CLK")
check("R2", "100k", "CLK_IN", "GND")

# Guard physical orientation as well as net names. The old female two-row
# footprint put even pins to the left of the odd ones.
for i in range(1, 27):
    f = parts[f"J{i}"]
    if i == 21:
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
for ref, f in parts.items():
    if not ref.startswith("JP"):
        assert all(p.GetDrillSize().x > 0 for p in f.Pads()), ref
    if ref.startswith("RN"):
        count = 9 if ref == "RN9" else 11
        assert f.GetFPIDAsString() == f"Resistor_THT:R_Array_SIP{count}"
        pins = {int(p.GetNumber()): p.GetPosition() for p in f.Pads()}
        assert pins[1].y < pins[2].y if ref == "RN9" else pins[1].x > pins[2].x, ref
print(f"Validated {len(checked)} footprints and all numbered pad assignments")
