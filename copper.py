"""Reusable KiCad measurements for rectangular through-hole boards with one zone per rail.
Coordinates are in mm. Pass a Path to a saved board and keep the returned board
alive while using its footprint handles. No reference designators are required
apart from the conventional H prefix for mechanical holes.
"""

import hashlib
import json
from collections import Counter
from itertools import combinations
from math import hypot

import pcbnew as k

mm = k.ToMM


def point(p):
    return tuple(mm(p))


def plane(zone, board, pads, area):
    layer = zone.GetLayer()
    fill = zone.GetFilledPolysList(layer)
    if not fill.OutlineCount():
        raise ValueError("Refill and save zones before auditing")

    def same(p):
        return p.IsOnLayer(layer) and p.GetNetname() == zone.GetNetname()

    terminals = [p for p in pads if same(p)]
    copper = k.SHAPE_POLY_SET()
    for part in [*terminals, *filter(same, board.GetTracks())]:
        part.TransformShapeToPolygon(copper, layer, 0, 5000, k.ERROR_INSIDE)
    copper.BooleanAdd(fill)

    def missed(geometry):
        largest = max(
            range(geometry.OutlineCount()),
            key=lambda i: abs(geometry.Outline(i).Area()),
        )
        return sorted(
            f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}"
            for p in terminals
            if not geometry.Contains(p.GetPosition(), largest)
        )

    narrow = k.SHAPE_POLY_SET()
    narrow.Append(copper)
    narrow.Inflate(-135000, k.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000, True)

    def origin(region):
        # GetPosition borrows storage from the SWIG bounding box.
        box = region.BBox()
        return point(box.GetPosition())

    regions = [fill.Outline(i) for i in range(fill.OutlineCount())]
    # Screen the middle of traces on the other side for large reference-plane gaps.
    opposite = [
        t
        for t in board.GetTracks()
        if not isinstance(t, k.PCB_VIA)
        and t.GetLayer() != layer
        and t.GetWidth() <= k.FromMM(0.25)
        and t.GetLength() >= k.FromMM(3)
    ]
    unbacked = Counter(
        t.GetNetname() for t in opposite if not copper.Contains(t.GetCenter())
    )
    return {
        "opposite_midpoints": len(opposite),
        "unbacked_midpoints": dict(unbacked),
        "layer": board.GetLayerName(layer),
        "fill_pct": round(100 * fill.Area() / area, 3),
        "regions": len(regions),
        "small_regions": [
            {
                "area_mm2": round(abs(r.Area()) / 1e12, 4),
                "origin": origin(r),
            }
            for r in regions
            if abs(r.Area()) < 1e12
        ],
        "copper_components": copper.OutlineCount(),
        "terminals": len(terminals),
        "outside_main": missed(copper),
        "lost_at_027mm": missed(narrow),
        "thermal_gap": mm(zone.GetThermalReliefGap()),
        "spoke": mm(zone.GetThermalReliefSpokeWidth()),
        "zone_gap": mm(zone.GetLocalClearance()),
    }


def measure(path):
    b = k.LoadBoard(str(path))
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    pads = [p for f in fp.values() for p in f.Pads()]
    tracks = [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    # Rectangular outline, measured at edge centerlines.
    xy = [
        point(p)
        for line in b.GetDrawings()
        if line.GetLayer() == k.Edge_Cuts
        for p in (line.GetStart(), line.GetEnd())
    ]
    x, y = zip(*xy)
    area = (max(x) - min(x)) * (max(y) - min(y)) * 1e12
    planes = {
        z.GetNetname(): plane(z, b, pads, area)
        for z in b.Zones()
        if not z.GetIsRuleArea()
    }
    lengths = Counter()
    for t in tracks:
        lengths[f"{b.GetLayerName(t.GetLayer())} {mm(t.GetWidth())} mm"] += mm(
            t.GetLength()
        )
    duplicates = len(tracks) - len(
        {
            (t.GetLayer(), tuple(sorted([point(t.GetStart()), point(t.GetEnd())])))
            for t in tracks
        }
    )
    by_type = Counter()
    gaps = []
    mask = []
    for p in pads:
        drill = mm(p.GetDrillSize().x)
        if (
            not drill
            or not p.GetNetname()
            and p.GetParentFootprint().GetReference().startswith("H")
        ):
            continue
        w, h = point(p.GetSize())
        ring = round((min(w, h) - drill) / 2, 4)
        by_type[(p.GetParentFootprint().GetFPIDAsString(), drill, w, h, ring)] += 1
        box = p.GetBoundingBox()
        a, c = point(box.GetPosition())
        dx, dy = point(box.GetSize())
        mask.append((a, c, a + dx, c + dy))
    for (a, c, d, e), (j, l, m, n) in combinations(mask, 2):
        gaps.append(hypot(max(0, a - m, j - d), max(0, c - n, l - e)))
    text = [
        mm(t.GetTextHeight())
        for t in b.GetDrawings()
        if isinstance(t, k.PCB_TEXT) and t.GetLayer() in (k.F_SilkS, k.B_SilkS)
    ]
    clearance = json.loads(path.with_suffix(".kicad_pro").read_text())["net_settings"][
        "classes"
    ]
    centers = [
        point(f.GetPosition())
        for ref, f in fp.items()
        if ref.startswith("H") and f.GetValue() == "M3"
    ]
    post_gap = min(
        (
            hypot(max(0, a - x, x - d), max(0, c - y, y - e)) - 3.3
            for x, y in centers
            for a, c, d, e in mask
        ),
        default=None,
    )
    stats = {
        "post_gap": round(post_gap, 3) if post_gap is not None else None,
        "via_nets": dict(
            Counter(t.GetNetname() for t in b.GetTracks() if isinstance(t, k.PCB_VIA))
        ),
        "small_text": sum(h < 1 for h in text),
        "footprints": len(fp),
        "populated": sum(
            not f.IsExcludedFromBOM() and not f.IsDNP() for f in fp.values()
        ),
        "dnp": sorted(r for r, f in fp.items() if f.IsDNP()),
        "segments": len(tracks),
        "vias": len(b.GetTracks()) - len(tracks),
        "track_mm": round(sum(lengths.values()), 2),
        "by_layer_width": {key: round(v, 2) for key, v in lengths.items()},
        "duplicates": duplicates,
        "pad_types": [
            {"type": name, "drill": d, "w": w, "h": h, "ring": r, "count": count}
            for (name, d, w, h, r), count in sorted(by_type.items())
        ],
        "min_pad_box_gap": round(min(gaps), 3),
        "min_ring": min(r[-1] for r in by_type),
        "planes": planes,
        "min_track": min(mm(t.GetWidth()) for t in tracks),
        "netclass_gap": min(c["clearance"] for c in clearance),
        "edge_rule": mm(b.GetDesignSettings().m_CopperEdgeClearance),
        "silk_mm": dict(Counter(text)),
        "min_silk": min(text),
        "board_hash": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    return b, fp, stats
