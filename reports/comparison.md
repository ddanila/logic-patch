# Board audit

Measurements are informational unless listed as findings. Generated from saved copper, including optional footprints.

| Metric | Rev D | Current |
|---|---:|---:|
| PCB footprints | 194 | 190 |
| Default fitted parts | 167 | 162 |
| Trace segments | 473 | 461 |
| Total trace length (mm) | 1429.57 | 1379.9 |
| Vias | 7 | 7 |
| Duplicate segments | 0 | 0 |
| Minimum trace (mm) | 0.25 | 0.25 |
| Minimum supply trace (mm) | 0.55 | 0.55 |
| Copper edge rule (mm) | 0.5 | 0.5 |
| Net class clearance (mm) | 0.2 | 0.2 |
| Minimum annular ring (mm) | 0.225 | 0.35 |
| JST annular ring (mm) | 0.225 | 0.375 |
| Minimum through-hole pad box gap (mm) | 0.25 | 0.25 |
| Through-hole pad to mounting post gap (mm) | 0.761 | 1.004 |
| Board labels below 1 mm | 157 | 65 |
| Minimum board text (mm) | 0.8 | 0.8 |
| Matching socket placement | True | True |
| Switch pitch deviation from 4 × 2.54 mm | 0.34 | 0.0 |
| Bypass distances U1–U5 (mm) | [3.65, 3.65, 3.65, 3.65, 3.3] | [3.65, 3.65, 3.65, 3.65, 3.3] |

## Plane review

| Revision | Rail | Fill | Fill regions | Joined regions | Pads outside main | Pads lost after inset | Spoke / gap (mm) |
|---|---|---:|---:|---:|---:|---:|---|
| Rev D | /GND | 68.994% | 8 | 1 | 0 | 0 | 0.3 / 0.25 |
| Rev D | /VCC | 67.448% | 1 | 1 | 0 | 0 | 0.3 / 0.25 |
| Current | /GND | 69.911% | 8 | 1 | 0 | 0 | 0.3 / 0.25 |
| Current | /VCC | 68.195% | 1 | 1 | 0 | 0 | 0.3 / 0.25 |

Each plane is joined with same-net pads and traces on its layer. The inset test removes 0.135 mm from every boundary and checks which pad centers lose contact with the largest region. This screens for necks below approximately 0.27 mm. It treats plated holes as solid terminals. It does not measure impedance, thermal capacity or actual voltage drop.

The JSON also lists opposite-layer trace midpoints without plane coverage. This check samples straight segments of at least 3 mm and width up to 0.25 mm. Use it to prioritize visual inspection of return paths.

Bypass distances are pad-center distances to position 20. The pad gap is a conservative bounding-box estimate before mask expansion. DRC checks actual clearances. Fitted counts exclude holes, solder bridges and DNP parts. See the JSON for individual pad families, trace widths, text sizes and small fill regions.

## Findings

- No threshold violations.
