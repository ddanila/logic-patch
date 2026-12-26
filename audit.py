"""Measure saved KiCad 10 copper. No board generation or refill occurs here."""

import argparse
import json
from math import dist
from pathlib import Path

from copper import measure, mm, point


def logic_patch(fp, s):
    def pos(ref, pin=1):
        return point(fp[ref].FindPadByNumber(str(pin)).GetPosition())

    blocks = []
    for i in range(1, 5):
        x, y = pos(f"U{i}")
        refs = [
            f"C{i}",
            f"J{2 * i - 1}",
            f"J{2 * i}",
            f"RN{2 * i - 1}",
            f"RN{i * 2}",
            *[f"R{i}{j:02}" for j in range(1, 21)],
            *[f"JP{i}{j:02}" for j in (7, 8, 9, 10, 20)],
        ]
        blocks.append(
            [
                (
                    round(pos(r)[0] - x, 4),
                    round(pos(r)[1] - y, 4),
                    fp[r].GetOrientationDegrees(),
                )
                for r in refs
            ]
        )
    s["same_blocks"] = all(block == blocks[0] for block in blocks)
    s["bypass_mm"] = [
        round(dist(pos(f"C{i}", 2), pos(f"U{i}", 20)), 3) for i in range(1, 6)
    ]
    s["switch_pitch_error"] = round(
        max(abs(dist(pos(f"SW{i}"), pos(f"SW{i + 1}")) - 10.16) for i in range(1, 8)), 3
    )
    s["ph_ring"] = round(
        (
            min(point(fp["J21"].FindPadByNumber("1").GetSize()))
            - mm(fp["J21"].FindPadByNumber("1").GetDrillSize().x)
        )
        / 2,
        4,
    )
    feed = {
        "/BAT",
        "/BAT_F",
        "/BAT_OK",
        "/EXT",
        "/EXT_F",
        "/EXT_OK",
        "/SELECTED",
        "/VIN",
        "/FUSED",
        "/PROTECTED",
    }
    return feed


def report(s, old=None):
    rows = {
        "footprints": "PCB footprints",
        "populated": "Default fitted parts",
        "segments": "Trace segments",
        "track_mm": "Total trace length (mm)",
        "vias": "Vias",
        "duplicates": "Duplicate segments",
        "min_track": "Minimum trace (mm)",
        "feed_width": "Minimum supply trace (mm)",
        "edge_rule": "Copper edge rule (mm)",
        "netclass_gap": "Net class clearance (mm)",
        "min_ring": "Minimum annular ring (mm)",
        "ph_ring": "JST annular ring (mm)",
        "min_pad_box_gap": "Minimum through-hole pad box gap (mm)",
        "post_gap": "Through-hole pad to mounting post gap (mm)",
        "small_text": "Board labels below 1 mm",
        "min_silk": "Minimum board text (mm)",
        "same_blocks": "Matching socket placement",
        "switch_pitch_error": "Switch pitch deviation from 4 × 2.54 mm",
        "bypass_mm": "Bypass distances U1–U5 (mm)",
    }
    result = [
        "# Board audit",
        "",
        "Measurements are informational unless listed as findings. Generated from saved copper, including optional footprints.",
        "",
    ]
    if old:
        result += ["| Metric | Rev D | Current |", "|---|---:|---:|"]
    else:
        result += ["| Metric | Current |", "|---|---:|"]
    for key, label in rows.items():
        result.append(
            f"| {label} | " + (f"{old[key]} | " if old else "") + f"{s[key]} |"
        )
    result += [
        "",
        "## Plane review",
        "",
        "| Revision | Rail | Fill | Fill regions | Joined regions | Pads outside main | Pads lost after inset | Spoke / gap (mm) |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for name, data in [("Rev D", old), ("Current", s)]:
        if data:
            for rail, p in sorted(data["planes"].items()):
                result.append(
                    f"| {name} | {rail} | {p['fill_pct']}% | {p['regions']} | {p['copper_components']} | {len(p['outside_main'])} | {len(p['lost_at_027mm'])} | {p['spoke']} / {p['thermal_gap']} |"
                )
    result += [
        "",
        "Each plane is joined with same-net pads and traces on its layer. The inset test removes 0.135 mm from every boundary and checks which pad centers lose contact with the largest region. This screens for necks below approximately 0.27 mm. It treats plated holes as solid terminals. It does not measure impedance, thermal capacity or actual voltage drop.",
        "",
        "The JSON also lists opposite-layer trace midpoints without plane coverage. This check samples straight segments of at least 3 mm and width up to 0.25 mm. Use it to prioritize visual inspection of return paths.",
        "",
        "Bypass distances are pad-center distances to position 20. The pad gap is a conservative bounding-box estimate before mask expansion. DRC checks actual clearances. Fitted counts exclude holes, solder bridges and DNP parts. See the JSON for individual pad families, trace widths, text sizes and small fill regions.",
        "",
        "## Findings",
        "",
    ]
    return (
        "\n".join(
            result + ["- " + v for v in s["findings"] or ["No threshold violations."]]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    b, fp, s = measure(args.board)
    feed = logic_patch(fp, s)
    s["feed_width"] = min(
        mm(t.GetWidth()) for t in b.GetTracks() if t.GetNetname() in feed
    )
    old = json.loads(args.baseline.read_text()) if args.baseline else None
    issues = []
    for key, limit in {
        "min_track": 0.25,
        "feed_width": 0.55,
        "edge_rule": 0.5,
        "netclass_gap": 0.2,
        "min_silk": 0.8,
        "min_ring": 0.2,
    }.items():
        if s[key] < limit:
            issues.append(f"FAIL {key} below {limit}")
    if set(s["planes"]) != {"/VCC", "/GND"}:
        issues.append("FAIL missing or unexpected planes")
    if s["post_gap"] is None or s["post_gap"] < 0.1:
        issues.append("FAIL mounting post clearance")
    if old and (
        s["same_blocks"] != old["same_blocks"]
        or any(a > b for a, b in zip(s["bypass_mm"], old["bypass_mm"], strict=True))
    ):
        issues.append("FAIL socket or bypass placement regression")
    for rail, p in s["planes"].items():
        if p["outside_main"] or p["copper_components"] != 1:
            issues.append(f"FAIL {rail} copper split")
        if p["lost_at_027mm"]:
            issues.append(f"WARN {rail} check narrow paths")
    for key in ("duplicates", "switch_pitch_error"):
        if s[key]:
            issues.append(f"WARN review {key}")
    if not s["same_blocks"]:
        issues.append("FAIL inconsistent socket blocks")
    if s["min_ring"] < 0.35:
        issues.append("WARN inspect pads below the 0.35 mm preferred ring")
    if old and old["populated"] - s["populated"] < 5:
        issues.append("FAIL fewer than five parts saved")
    s["findings"] = issues
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.with_suffix(".json").write_text(
        json.dumps(s, sort_keys=True, indent=2) + "\n"
    )
    args.output.with_suffix(".md").write_text(report(s, old))
    print(*issues or ["Board audit passed"], sep="\n")
    if any(i.startswith("FAIL") for i in issues):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
