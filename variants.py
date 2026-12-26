"""Generate assembly options from the placement export and actual through-hole pads."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pcbnew as k

OUT = Path("assembly")
COLORS = {
    "core": "#263d5a",
    "socket": "#087768",
    "monitor": "#7245a3",
    "inputs": "#ad490c",
    "skip": "#dce1e6",
}


def groups():
    blocks = {
        "core": {
            "J18",
            "J19",
            "J21",
            "J24",
            "J25",
            "J26",
            "F1",
            "D9",
            "SW10",
            "D11",
            "R4",
            "C6",
            "R1",
            "R2",
        },
        "monitor": {"C5", "U5", "RN9", "J9"},
        "inputs": set(),
    }
    for i in range(8):
        blocks["monitor"].update([f"D{i + 1}", f"R9{i}2"])
        blocks["inputs"].update([f"SW{i + 1}", f"R9{i}3", f"J{i + 10}"])
    for n in range(1, 5):
        blocks[n] = {
            f"U{n}",
            f"C{n}",
            *(f"R{n}{p:02}" for p in range(1, 21)),
            *(f"{prefix}{i}" for i in (2 * n - 1, 2 * n) for prefix in ("J", "RN")),
        }
    return blocks


def select(banks, monitor, inputs, quantity):
    if (
        type(quantity) is not int
        or quantity < 0
        or type(monitor) is not bool
        or type(inputs) is not bool
        or not isinstance(banks, list)
        or any(type(n) is not int or n not in range(1, 5) for n in banks)
        or len(set(banks)) != len(banks)
    ):
        raise ValueError("Check quantity, options and socket numbers in variants.json")
    blocks = groups()
    return {
        r: ("socket" if isinstance(g, int) else g)
        for g, refs in blocks.items()
        if g == "core"
        or g in banks
        or (g == "monitor" and monitor)
        or (g == "inputs" and inputs)
        for r in refs
    }


def save(path, rows):
    with path.open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def drawing(name, fit, parts):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1440" viewBox="-4 -15 108 129.6" font-family="DejaVu Sans,sans-serif" text-anchor="middle">',
        '<rect x="-4" y="-15" width="108" height="130" fill="white"/>',
        '<rect width="100" height="100" fill="#f7fafb" stroke="#64748b" stroke-width=".2"/>',
    ]

    def label(x, y, s, size=1.2, color="#263d5a", angle=0):
        svg.append(
            f'<text transform="translate({x:g} {y:g}) rotate({angle})" y="{size * 0.35:g}" fill="{color}" font-weight="bold" font-size="{size}">{s}</text>'
        )

    label(50, -10, f"Logic Patch   /   {name.title()}   /   {len(fit)} parts", 3.7)
    for i, (group, c) in enumerate(COLORS.items()):
        x = 3 + i * 20
        svg.append(f'<rect x="{x}" y="-5.5" width="3" height="3" rx=".5" fill="{c}"/>')
        label(x + 10, -4, group.title(), 1.85)
    for ref, fp in sorted(parts.items()):
        if ref.startswith("JP"):
            continue
        pads = [tuple(k.ToMM(p.GetPosition())) for p in fp.Pads()]
        xs, ys = zip(*pads)
        x, y = min(xs), min(ys)
        w, h = max(xs) - x, max(ys) - y
        if ref.startswith("H"):
            svg.append(
                f'<circle cx="{x}" cy="{y}" r="1.6" fill="white" stroke="#8495a4" stroke-width=".15"/>'
            )
            continue
        c = COLORS[fit.get(ref, "skip")]
        txt = "white" if ref in fit else "#687788"
        svg.append(
            f'<rect x="{x - 1:g}" y="{y - 1:g}" width="{w + 2:g}" height="{h + 2:g}" rx=".6" fill="{c}"/>'
        )
        marked = ref.startswith(("U", "RN", "D", "J", "C6"))
        small = marked and max(w, h) < 4
        dx, dy = k.ToMM(fp.FindPadByNumber("1").GetPosition()) if small else (0, 0)
        label(
            x + w / 2 + (0.53 * (x + w / 2 - dx) / max(1, w / 2) if small else 0),
            y + h / 2 + (0.53 * (y + h / 2 - dy) / max(1, h / 2) if small else 0),
            ref,
            min(1.6, (max(w, h) + (0.25 if small else 1.4)) / (0.79 * len(ref))),
            txt,
            90 if h > w else 0,
        )
        if marked:
            p = fp.FindPadByNumber("1")
            a, b = k.ToMM(p.GetPosition())
            svg.append(
                f'<circle cx="{a:g}" cy="{b:g}" r=".32" fill="#ffdb72" stroke="#29344d" stroke-width=".09"/>'
            )
    label(
        50,
        104,
        "FRONT    /    REV F    •    Gold dot = pad 1    •    Grey = leave empty",
        2,
    )
    label(50, 108, "U1–U4 notch right    /    U5 notch up    /    RN common on 1", 1.75)
    label(50, 111.5, "D cathode on 1    /    C6 + on 1    /    J21 negative on 1", 1.75)
    (OUT / f"{name}.svg").write_text("\n".join(svg + ["</svg>", ""]))


def main():
    variants = json.loads(Path("variants.json").read_text())
    board = k.LoadBoard("logic-patch.kicad_pcb")
    parts = {fp.GetReference(): fp for fp in board.GetFootprints()}
    with open("logic-patch.csv") as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if not r["DNP"] and not r["Reference"].startswith(("H", "JP"))
        ]
    items = {r["Reference"]: (r["Value"], r["Footprint"]) for r in rows}
    refs = [r for group in groups().values() for r in group]
    if Counter(refs) != Counter(items.keys()) or len(rows) != len(items):
        raise ValueError(
            "Assembly groups must cover every fitted reference exactly once"
        )
    for r, (value, footprint) in items.items():
        fp = parts[r]
        if fp.GetValue() != value or fp.GetFPIDAsString() != footprint or fp.IsDNP():
            raise ValueError(f"Stale placement data for {r}")
    OUT.mkdir(exist_ok=True)
    shopping = defaultdict(Counter)
    count = chips = 0
    for name, options in variants.items():
        if not re.fullmatch("[a-z][a-z0-9-]*", name):
            raise ValueError(name)
        fit = select(**options)
        qty = options["quantity"]
        count += qty
        chips += qty * options["monitor"]
        bom = defaultdict(list)
        for ref in sorted(
            fit, key=lambda r: (r.rstrip("0123456789"), int(re.search(r"\d+$", r)[0]))
        ):
            value, footprint = items[ref]
            bom[value, footprint].append(ref)
            shopping[
                (
                    "DIP-20 socket"
                    if ref.startswith("U")
                    else footprint.split("_")[-3] + " male header"
                    if ref.startswith("J") and ref != "J21"
                    else value
                ),
                footprint,
            ][name] += qty
        save(
            OUT / f"{name}.csv",
            [["Refs", "Value", "Footprint", "Qty"]]
            + [[" ".join(rr), v, f, len(rr)] for (v, f), rr in sorted(bom.items())],
        )
        drawing(name, fit, parts)
        print(name, len(fit), "placements ×", qty)
    save(
        OUT / "shopping.csv",
        [["Item", "Footprint", *variants, "Total"]]
        + [
            [v, f, *(q[n] for n in variants), q.total()]
            for (v, f), q in sorted(shopping.items())
            if q.total()
        ],
    )
    save(
        OUT / "extras.csv",
        [
            ["Item", "Quantity"],
            ["Bare PCB", count],
            ["SN74HC541N", chips],
            ["Power cable with PHR-2 plug", count],
            ["U1-U4 ICs", "Per experiment"],
            ["Female-female patch leads", "Per experiment"],
            ["Battery holders and enclosure hardware", "Optional per board"],
        ],
    )
    print(sum(q.total() for q in shopping.values()), "placements")


if __name__ == "__main__":
    main()
