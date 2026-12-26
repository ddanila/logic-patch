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
assert len(parts) == len(list(board.GetFootprints())) == 255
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
        check(f"R{(i + 4) * 100 + p}", "100k", raw, "GND")
        if p in (7, 8, 9, 10, 20):
            check(f"JP{i * 100 + p}", "Open", raw, "VCC" if p == 20 else "GND")
    for j, seq in ((2 * i - 1, range(1, 11)), (2 * i, range(20, 10, -1))):
        check(f"J{j}", "Patch", *[f"{u}.P{p}" for p in seq for _ in range(2)])
for i in range(1, 7):
    check(f"C{i}", "10u" if i == 6 else "100n", "GND", "VCC")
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
    check(f"R{901 + 10 * i}", "100k", f"SENSE{i}", "GND")
    check(f"R{902 + 10 * i}", "2k2", f"DRIVE{i}", f"LED{i}")
    check(f"D{i + 1}", "Red", "GND", f"LED{i}")
for i in (18, 19, 20):
    check(
        f"J{i}",
        "Bus",
        *["GND", "VCC", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "CLK", "RST"],
    )
assert checked == parts.keys()
print(f"Validated {len(checked)} footprints and all numbered pad assignments")
