# Rev E manufacturing review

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
