# Rev F manufacturing review

[Comparison](comparison.md) · [Current measurements](comparison.json) · [Rev D baseline](rev-d.json)

## Decisions

- The single keyed input removes the second JST connector, F2, D10 and SW9. SW10 remains the power switch. The board keeps J20 as an optional patch port. Excluding J20 from the default assembly saves one more placement. This reduces 167 fitted parts to 162, counting sockets and excluding loose ICs, holes and solder bridges.
- J21 keeps its 2 mm pitch and 0.75 mm drills. Increasing both pad widths from 1.20 to 1.50 mm gives 0.375 mm nominal annular rings and 0.50 mm between pad edges. Check the mating cable, especially the latch orientation and polarity. The existing switch pads have the tightest through-hole spacing at 0.25 mm. Enlarging them would sacrifice space between the tab and the nearest signal joint. Keep the existing mask settings and ask the fabricator to confirm its finished-hole tolerance and mask registration.
- Keep the 0.30 mm thermal spokes and 0.25 mm relief gaps. Check iron access on the first assembled row, especially at the SIP common, the switch tabs and the upright resistor bends. The switch centers are now 10.16 mm apart. Their paired source headers are offset by 5.08 mm. All socket banks use one local placement pattern. The bypass capacitors retain their short pad-to-pad distances.
- All seven vias carry VCC between the rear links and the front plane. Removing one would require rerouting a link. The short supply path now uses three 0.55 mm segments. Most repeated signal segments terminate at intermediate pads. Those connections are intentional.
- The seven small ground fill polygons along the LED cathodes near x = 64 mm are each about 0.518 mm². Joining the filled copper to same-net pads produces one ground region. Retain the copper. Both rails pass the 0.135 mm inset screen. None of the 139 front signal midpoints sampled over GND or eight rear midpoints over VCC fell outside reference copper. Midpoint sampling cannot prove continuous return paths along entire traces.
- The Rev D base, mounting centers, cable exit and printable solids still fit the model. The printed fit, connector access, voltage under load and signal compatibility remain subject to the [first-article checks](../BRINGUP.md).

## Reproduce

Run `make audit` for current measurements in `build/audit.json` and `build/audit.md`. Run `make compare` to refresh the tracked comparison against the archived Rev D JSON. Failures exit nonzero. Warnings require review. The board-specific rules are separate from the geometry measurements in `copper.py`, which assume rectangular, through-hole boards with plated circular drills and one filled zone per rail. Refill and save before auditing edited boards. Run `make check` separately to enforce KiCad rules.

To verify the baseline with KiCad 10.0.9 from the repository root, use the saved files from [dc0bddd](https://github.com/ddanila/logic-patch/tree/dc0bddd).

~~~sh
mkdir -p build
git show dc0bddd:logic-patch.kicad_pcb > build/rev-d.kicad_pcb
git show dc0bddd:logic-patch.kicad_pro > build/rev-d.kicad_pro
/usr/bin/python3 audit.py build/rev-d.kicad_pcb build/reference
cmp reports/rev-d.json build/reference.json
~~~

The baseline intentionally reports the earlier switch pitch and narrow connector rings. Preserve this reference when comparing future changes.

## Rev F ordering

Use the [single fabrication archive](../fabrication/logic-patch-rev-f.zip) for all builds. Run `make fab` to regenerate `build/logic-patch.zip` and `build/jlc-check.txt`. Recheck the archive and refresh the published copies after design changes. The ZIP contains copper, solder mask and silkscreen for both faces, one outline and one combined plated/non-plated drill file. Old plots and solder paste layers are excluded.

1. Upload the ZIP to the [JLCPCB calculator](https://jlcpcb.com/quote). Confirm one design, single PCB delivery, five copies, 100 × 100 mm, two layers, FR-4, 1.6 mm and 1 oz outer copper. Use standard tolerances, green mask, white legend and lead-free HASL. Leave assembly, stencil, panelization, routing between boards and special processes off. Review the actual price, delivery and tax before ordering.
2. Check both faces in the CAM viewer. Confirm that holes align, mounting holes are unplated, the rear solder bridges are exposed, the order number avoids labels and the outline is one square. KiCad's job metadata includes the 0.05 mm drawing stroke. The cut centerline measures 100 mm on each axis.
3. Review the [preflight results](jlc-check.txt). The [project profile](../jlc.json) sets conservative project rules. JLCPCB lists [extra fees](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra) for small holes and densities above 150,000/m², and describes [panelization](https://jlcpcb.com/help/article/different-design-in-your-pcb-files) separately. At 0.01 m² the density threshold is 1,500 holes. Rev F uses 715. Pricing can change.

The checker targets KiCad 10 metric exports from rectangular two-layer designs. It compares all round drill hits and outline segments to the board, checks the job stackup and file set, and checks routed widths and project net class clearances alongside KiCad DRC. Arcs, extra cut lines and drill slots fail this profile. Visual CAM review remains necessary for markings, mask registration and any perforations intended for separation.

## Socket resistor options

Rev F retains 80 individually replaceable vertical DIN 0204 parts. An alternative would need 16 isolated five-resistor SIP-10 networks, reducing Full to 98 placements. Both choices require 160 solder joints. The bussed RN1–RN9 parts cannot substitute for isolated series elements.

Indicative distributor listings checked 26 December 2026 for five boards, socket lines only, before shipping and without normalizing taxes or local discounts:

| Part | Quantity | Listed unit price | Extended |
|---|---:|---:|---:|
| [Vishay MBA02040C1001FCT00, Reichelt](https://www.reichelt.de/de/de/shop/produkt/duennschichtwiderstand_axial_0_4_w_1_kohm_1_-233621) | 400 | €0.063 | €25.20 |
| [Bourns 4610X-102-102LF, Mouser](https://lv.mouser.com/en/ProductDetail/Bourns/4610X-102-102LF?qs=Rl1knRB2A4tCodRie8H8UQ%3D%3D) | 80 | €0.181 | €14.48 |

Both listings indicated stock. Compare local quotes and actual component dimensions before buying. The SIP breaks even at €0.0362 per axial at this pack price. The 25.35 × 2.49 mm SIP body leaves only 0.05 mm nominal space at 2.54 mm row pitch. KiCad's 3.12 mm courtyard overlaps the adjacent row. The existing resistor pairs run between rows, while the isolated SIP connects adjacent pins along each row. Installing one directly would couple unrelated signals. A new layout would need interleaved routes, more clearance and a ten-lead repair for one failed channel. Keep the existing footprint and individually repairable parts.
