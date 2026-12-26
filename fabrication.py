"""Preflight KiCad 10 metric absolute exports for a rectangular two-layer board."""

import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rectangle(edges):
    vertices = {p for edge in edges for p in edge}
    xs, ys = map(sorted, zip(*vertices))
    a, b, c, d = (xs[0], ys[0]), (xs[-1], ys[0]), (xs[-1], ys[-1]), (xs[0], ys[-1])
    require(
        len(edges) == 4
        and {frozenset(e) for e in edges}
        == {frozenset(e) for e in [(a, b), (b, c), (c, d), (d, a)]}
        and len({a, b, c, d}) == 4,
        "Expected one rectangle without separation cuts",
    )
    return (c[0] - a[0], c[1] - a[1])


def profile(data):
    require("%FSLAX46Y46*%" in data and "%MOMM*%" in data, "Expected metric 4.6 Gerber")
    edges = []
    start = None
    for line in data.splitlines():
        if line.startswith(("G04", "%", "D10*", "G01*", "M02*")):
            continue
        match = re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([12])\*", line)
        require(match, f"Unknown outline command {line}")
        x, y, op = match.groups()
        end = (int(x), -int(y))
        if op == "1":
            edges.append((start, end))
        start = end
    return edges


def drills(data):
    require("METRIC" in data and "G90" in data, "Expected absolute metric drills")
    tools = {}
    hits = Counter()
    tool = None
    for line in data.splitlines():
        if line.startswith((";", "M48", "METRIC", "FMAT", "%", "G90", "G05", "M30")):
            continue
        if line.startswith("T"):
            tool, _, diameter = line.partition("C")
            if diameter:
                tools[tool] = int(Decimal(diameter) * 1000000)
        else:
            match = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
            require(match, f"Unsupported drill or slot {line}")
            x, y = (int(Decimal(v) * 1000000) for v in match.groups())
            hits[x, -y, tools[tool]] += 1
    return hits


def limits(config, size, holes, diameter, track, gap):
    require(list(size) == config["size_mm"], f"Unexpected outline {size}")
    density = holes * 1e6 / (size[0] * size[1])
    report = [f"Outline {size[0]} × {size[1]} mm, {holes} drills"]
    for name, value, threshold, sign in [
        ("Holes/m²", density, config["max_holes_m2"], -1),
        ("Smallest hole (mm)", diameter, config["min_drill_mm"], 1),
        ("Narrowest trace (mm)", track, config["min_track_mm"], 1),
        ("Net class clearance (mm)", gap, config["min_clearance_mm"], 1),
    ]:
        margin = (value - threshold) * sign
        line = f"{name} {value:g}, limit {threshold:g}, margin {margin:g}"
        require(margin >= 0, line)
        report.append(line)
    return report


def check(path, folder, config):
    board = k.LoadBoard(str(path))
    edges = []
    for item in [
        *board.GetDrawings(),
        *(g for fp in board.GetFootprints() for g in fp.GraphicalItems()),
    ]:
        if item.GetLayer() == k.Edge_Cuts:
            require(
                isinstance(item, k.PCB_SHAPE) and item.GetShape() == k.SHAPE_T_SEGMENT,
                "Unsupported edge",
            )
            edges.append((tuple(item.GetStart()), tuple(item.GetEnd())))
    size = [k.ToMM(v) for v in rectangle(edges)]
    holes = Counter()
    for pad in board.GetPads():
        drill = pad.GetDrillSize()
        require(drill.x == drill.y, "Slotted pad")
        if drill.x:
            holes[(*pad.GetPosition(), drill.x)] += 1
    widths = []
    for t in board.GetTracks():
        if isinstance(t, k.PCB_VIA):
            holes[(*t.GetPosition(), t.GetDrillValue())] += 1
        else:
            widths.append(t.GetWidth())
    classes = json.loads(path.with_suffix(".kicad_pro").read_text())["net_settings"][
        "classes"
    ]
    report = limits(
        config,
        size,
        holes.total(),
        k.ToMM(min(d for x, y, d in holes)),
        k.ToMM(min(widths)),
        min(c["clearance"] for c in classes),
    )
    job = json.loads((folder / f"{path.stem}-job.gbrjob").read_text())
    spec = job["GeneralSpecs"]
    require(
        spec["LayerNumber"] == board.GetCopperLayerCount() == config["layers"],
        "Layer count mismatch",
    )
    require(
        spec["BoardThickness"]
        == k.ToMM(board.GetDesignSettings().GetBoardThickness())
        == config["thickness_mm"],
        "Thickness mismatch",
    )
    stack = job["MaterialStackup"]
    require(
        [l["Thickness"] for l in stack if l["Type"] == "Copper"]
        == [config["copper_mm"]] * config["layers"],
        "Copper mismatch",
    )
    require(
        [l["Material"] for l in stack if l["Type"] == "Dielectric"]
        == [config["material"]],
        "Material mismatch",
    )
    files = [
        folder / f"{path.stem}{suffix}"
        for suffix in (
            "-F_Cu.gtl",
            "-B_Cu.gbl",
            "-F_Mask.gts",
            "-B_Mask.gbs",
            "-F_Silkscreen.gto",
            "-B_Silkscreen.gbo",
            "-Edge_Cuts.gm1",
            ".drl",
        )
    ]
    require(
        {f.name for f in files[:-1]} == {f["Path"] for f in job["FilesAttributes"]},
        "Unexpected Gerber set",
    )
    for f in files[:-1]:
        require(f.read_text().rstrip().endswith("M02*"), f"Incomplete {f}")
    exported = profile(files[-2].read_text())
    rectangle(exported)
    require(
        set(map(frozenset, edges)) == set(map(frozenset, exported)),
        "Gerber outline mismatch",
    )
    require(
        holes == drills(files[-1].read_text()),
        "Drill coordinates or diameters differ from PCB",
    )
    report.append(
        f"{config['layers']} copper layers, {config['copper_mm'] * 1000:g} µm each, {config['thickness_mm']} mm {config['material']}"
    )
    return files, "\n".join(report) + "\n"


if __name__ == "__main__":
    import sys

    pcb, folder, rules = map(Path, sys.argv[1:])
    files, report = check(pcb, folder, json.loads(rules.read_text()))
    print(report, end="")
    (folder.parent / "jlc-check.txt").write_text(report)
    with ZipFile(folder.parent / f"{pcb.stem}.zip", "w", ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
