# Logic Patch

A 100 × 100 mm, two-layer patch board for experimenting with 74HC logic. Configure each of four sockets independently. The same bare board can hold gates, adders, registers or a mix of all three.

**Revision F is an unbuilt prototype.** It runs standalone. Electrical compatibility with the [Logic Trainer](https://lectronz.com/products/logic-trainer-digital-electronics-learning-kit) is unverified. Keep the two boards disconnected during bring-up.

[KiCad project](logic-patch.kicad_pro) · [Layout](logic-patch.kicad_pcb) · [Schematic](logic-patch.kicad_sch) · [BOM](bom.csv) · [Placement reference](logic-patch.csv) · [3D preview](angle.png) · [Back view](back.png)

![KiCad render of Logic Patch with four socket bays, an LED monitor and a row of slide switches](front.png)

[Printable pin overlays](overlays/logic-patch.pdf) · [Chip diagrams and SVGs](overlays/) · [Printable base and instructions](enclosure/) · [First-article checklist](BRINGUP.md)

![Rev F open-top assembly preview](enclosure/closed.png)

Rev F uses a single protected input for either battery or bench power. The standard build fits 162 parts, five fewer than Rev D. Two bus headers are populated and the optional third position accepts a matching 1×12 header. The [Rev D design](https://github.com/ddanila/logic-patch/tree/dc0bddd) remains available for boards with separate BAT and EXT connectors. The base, mounting centers, battery cable exit and chip overlays fit both revisions.

[Rev D comparison](reports/comparison.md) · [Manufacturing review](reports/README.md)

## One PCB, four builds

Rev F keeps [Rev E](https://github.com/ddanila/logic-patch/tree/1517c0d) copper, holes and enclosure geometry. Only the revision marking changes on the PCB. Order the same bare board for every build. Choose which parts to fit at the bench.

| Assembly map | BOM | Switches | Monitor LEDs | Placements | Boards |
|---|---|---:|---:|---:|---:|
| [Full](assembly/full.svg) | [CSV](assembly/full.csv) | 8 | 8 | 162 | 1 |
| [Logic](assembly/logic.svg) | [CSV](assembly/logic.csv) | 0 | 0 | 118 | 2 |
| [Display](assembly/display.svg) | [CSV](assembly/display.csv) | 0 | 8 | 138 | 1 |
| [Input](assembly/input.svg) | [CSV](assembly/input.csv) | 8 | 0 | 142 | 1 |

[Shopping list](assembly/shopping.csv) · [Loose ICs and accessories](assembly/extras.csv) · [Fabrication ZIP](fabrication/logic-patch-rev-f.zip) · [Ordering and resistor assessment](reports/README.md)

The five-board mix saves 132 placements (678 vs 810). Shopping columns include the quantity of boards shown above. Counts include sockets, exclude removable chips, holes and solder bridges, and leave J20 empty. Each build has both bus headers, clock distribution, its own protected J21 input, SW10 and D11. Keep JP1–JP3 open. Never power a board through the patch bus.

Edit [variants.json](variants.json) and run `make shopping` to refresh everything in one pass. Each entry selects a list of unique socket numbers in `banks`, two booleans for `inputs` and `monitor`, and an integer `quantity` (zero keeps the drawing without buying parts). For example, changing Logic to `"banks": [1, 3]` saves another 52 placements per Logic board. Keep all links open on omitted banks. The root KiCad BOM remains the full design reference.

For an upgrade, disconnect power and patch cables, remove the ICs and compare the old and new maps. Fit the complete added group, including bypass capacitors and pull-downs, and inspect both sides. Configure the new socket links only after choosing the chip. Repeat the [first-article checks](BRINGUP.md) before reconnecting other boards.


## First assembly

Follow your variant map and BOM throughout. Skip omitted groups, including their ICs. Use the render and placement CSV together. The silkscreen prioritizes patch numbers over component references. Coordinates in the CSV are board coordinates in mm, measured from the top left as viewed from the front. They are footprint origins, which can differ from part centroids.

### Resistors for hand assembly

All fitted parts are through-hole. Only the configuration bridges on the rear need solder across surface pads. The full board uses 99 individual resistors and nine networks. The networks replace 88 individual pull-downs, saving 79 placements and 79 solder joints.

| Quantity | Value and package | Location |
|---:|---|---|
| 8 | 10 × 100 kΩ bussed SIP-11, e.g. Bourns 4611X-101-104LF | RN1–RN8, two per universal socket |
| 1 | 8 × 100 kΩ bussed SIP-9, e.g. Bourns 4609X-101-104LF | RN9 beside the monitor input |
| 89 | 1 kΩ axial | 80 patch lines, 8 switches and clock input R1 |
| 9 | 2.2 kΩ axial | LED current limiting including R4 for power |
| 1 | 100 kΩ axial | Clock pull-down R2, right of R1 |

Use 2.54 mm pitch **bussed** networks with pin 1 common. Align the marked end with G and the square pad. On the eight horizontal strips this is the right end. On RN9 it is the top. Check loose packs with a meter before soldering. Expect about 100 kΩ from common to each tap and 200 kΩ between taps. An isolated network has a different pinout. The series resistors stay independent so separate signals cannot couple through a common terminal.

Choose miniature DIN 0204 axial parts with bodies up to 3.6 × 1.6 mm and leads suitable for 0.7 mm holes. Stand them upright at 2.54 mm lead pitch. The socket banks have only 2.54 mm between adjacent resistor centers. Check actual dimensions before ordering. Larger quarter-watt bodies can interfere. A simple sequence is to form a row of ten, tack one lead per part, straighten the row, then finish the joints. Power and ground planes use thermal reliefs.

### Assembly order

1. Start with the low-profile parts. Fit the selected networks, miniature upright resistors and ceramics. Fit taller C6 after the sockets. C1–C5 are 100 nF ceramics on 2.5 mm pitch with a 3.8 × 2.6 mm body envelope. C6 is a polarized 10 µF radial capacitor, 5 mm diameter, 2 mm pitch, positive on the left. Choose voltage ratings above the maximum supply. Use high-efficiency rectangular red LEDs with 3.9 × 1.8 mm bodies and 2.54 mm lead pitch. Cathode is pad 1 toward the right.
2. Fit the selected narrow 7.62 mm DIP-20 sockets. **U1–U4 face right and U5 faces up.** U5 is the top center socket. Its [SN74HC541N](https://www.ti.com/lit/ds/symlink/sn74hc541.pdf) is a separate purchase in addition to the socket. Choose the U1–U4 ICs per experiment. For a cheaper first build, leave unused socket blocks entirely empty.
3. Fit vertical male 2.54 mm patch headers for female-to-female leads and C&K OS102011MS2Q slide switches. Check actual lead fit and switch orientation before buying a batch. SW10 switches power. Leave J20 marked OPT empty unless you need a third cable or local patch access. J21 takes a vertical JST PH B2B-PH-K connector. The two alternative supply cables, matching PHR-2 plugs, battery holder and mechanical hardware are separate accessories.
4. Fit F1 with 5.1 mm lead spacing. Mount D9 upright, bending the banded cathode lead into the square K pad on the right, toward SW10. The 3 mm power LED D11 has its cathode on the left. The rear silkscreen identifies component banks, jumper assignments and power polarity.
5. Configure power with the board disconnected and ICs removed. For each occupied block bridge **V and exactly one size** on the [back](back.png). Leave all other bridges open. Check continuity to the intended IC rail pins and check for a supply short before inserting any ICs.

### Socket numbering

Use only narrow DIP devices whose datasheet matches this supply arrangement. With the switches along the bottom, align each U1–U4 chip against the right end of its socket, with pin 1 at the upper right. Short chips leave vacant positions on the left. **The printed numbers are socket positions.** The upper row matches the IC. Add the offset below to each lower-row IC pin.

| DIP | Back links | Ground position | VCC position | Lower-row offset |
|---|---|---:|---:|---:|
| 14 | V and 14 | 7 | 20 | +6 |
| 16 | V and 16 | 8 | 20 | +4 |
| 18 | V and 18 | 9 | 20 | +2 |
| 20 | V and 20 | 10 | 20 | 0 |

Changing size requires reworking the ground bridge. A wrong link can ground an output. The two pins alongside each printed number are common, behind a single 1 kΩ resistor. Never use these holes to power a chip. Pull-downs provide a default low for HC inputs. Set active-low controls explicitly. This scheme is intended for slow CMOS experiments. Check fan-out, edge rates and timing before using long leads or fast clocks.

### Pin cards and header colours

Print the [A4 sheet](overlays/logic-patch.pdf) at actual size, check the calibration line, then cut on the thin outlines. Center a single card on a **fitted** IC between the two male headers. Use a removable nonconductive adhesive dot on top of the package. Align the rightmost columns even for a shorter IC. The little numbers on the card are chip pins. The PCB numbers remain socket positions. Each card is 26.4 × 26.46 mm. The upright parts below it may require a thicker adhesive dot. Remove the card before extracting the IC.

Use black for socket patches, green for switch signals, yellow for monitor inputs, blue for clock and reset, grey for ground and red for optional supply. J18–J20 can use single-row breakaway sections in order grey, red, eight black, two blue. On J25 use grey then blue. Black equivalents are fine. Colour is an assembly choice. KiCad renders use the standard header models. The enclosure preview illustrates the colour layout.

## Power and first test

With the eight switches nearest you, the single power inlet J21 is at the top, beside the upper-left mounting hole. Use a wired 3 × AAA holder or a regulated, current-limited 3.3–5 V DC supply with a matching plug. **J21 pin 1 is negative on the left and pin 2 is positive on the right.** Check the cable with a meter before insertion. J24 below the bus has four common ground pins.

Slide SW10 left for ON and right for OFF. Switch off before exchanging cables. Unplug the source and all patch leads before assembly or rewiring. The switch opens the positive feed. A signal or deliberately linked bus can still backfeed a powered-down board.

J21 feeds F1, a [Bourns MF-R010](https://www.bourns.com/docs/product-datasheets/mfr.pdf) resettable fuse, then D9, a [Vishay 1N5817](https://www.vishay.com/docs/88525/1n5817.pdf) series diode, then SW10. VCC is unregulated and follows input minus fuse, diode, switch and wiring drops. Measure it across C6 with the intended load.

For planning at 23 °C, the fuse has 100 mA hold and 200 mA trip ratings. At a 20 mA example load its 2.5–4.5 Ω initial resistance costs 50–90 mV and dissipates about 1–1.8 mW. Allowing 0.45 V for the diode gives roughly 2.76 V from 3.3 V, 3.96 V from 4.5 V or 4.46 V from 5 V before switch and cable losses at the high end of initial fuse resistance. This is a conservative illustration using the diode's 1 A test value. The actual low-current drop depends on load and temperature. Fuse resistance may rise after tripping. The fuse can take seconds to trip and can get hot. Avoid intentional shorts, overvoltage and reverse connection. Keep batteries and controls under adult supervision.

Start with a current-limited bench supply set to 3.3 V. Follow the [bring-up checklist](BRINGUP.md) before installing the experiment ICs. D11 indicates switched supply. The two patch pins for each source are common and share a 1 kΩ resistor. Switches are not debounced.

## Clock and optional interface buffer

The center headers run top to bottom. J18 and J19 are interchangeable. Pin 2 is separate on each header. All other rows are common across the three positions.

| Pin | J18 and J19 BUS | J20 OPT |
|---|---|---|
| 1 | GND | GND |
| 2 | Separate outputs via JP2 (J18) and JP3 (J19) | ADP_V via JP1 |
| 3–10 | D0–D7 | D0–D7 |
| 11 | CLK | CLK |
| 12 | RST | RST |

All three pin-2 paths are open by default. The rear marks V1, V2 and V3 correspond to JP1, JP2 and JP3. Only bridge a link for a known compatible load. A closed link goes directly to VCC with no independent fuse. Never join supply outputs or inject power through these pins.

J25 is the upper pair marked CLK, with GND above the input. The input has a 100 kΩ pull-down and feeds CLK through 1 kΩ. J26 is the lower pair marked O. Both pins are passive copies of CLK, shared with the three headers. Use one driver only. For a static test patch switch 0 to I and either O to monitor input 0. For counting use a clean, debounced source. Check rise time and logic levels under load. There is no onboard oscillator or clock buffer.

Connect a buffer or level translator to either fitted header using a 1×12 female cable. Patch D0–D7 from the other header to the socket pins. If both headers carry cables, fit J20 to keep local access. Its optional header is excluded from the standard BOM and marked DNP in the placement CSV. When driving CLK via a bus port leave J25 input unused. The board supplies no translation. The adapter needs its own direction and voltage configuration. Leave its power link open unless the adapter specifically needs board VCC.

Before connecting the [trainer](https://logicgat.es/product/logic-learner), identify a verified ground point, check connector pitch and measure levels and loading in both directions across the battery range. Confirm a usable clock output separately. Keep the two positive rails separate. Only connect J24 to a confirmed common reference for a non-isolated interface. Check power sequencing and the need for translation first. The trainer's stepped gate behavior does not carry over to ordinary combinational HC chips.

## First experiment · add two four-bit numbers

Fit a [CD74HC283E](https://www.ti.com/lit/ds/symlink/cd74hc283.pdf) in U1 with V and 16 bridged. Leave position 7 unpatched for carry-in low via the onboard pull-down. Read left to right in each row, least significant bit first.

| Signal | Switch or monitor channel | U1 printed positions |
|---|---|---|
| A0–A3 | Switches 0, 1, 2, 3 | 5, 3, 18, 16 |
| B0–B3 | Switches 4, 5, 6, 7 | 6, 2, 19, 15 |
| S0–S3 | IN 0, 1, 2, 3 | 4, 1, 17, 14 |
| Carry out | IN 4 | 13 |

Try 3 + 5. Turn on switches 0, 1, 4 and 6. Only LED 3 should light. For 15 + 1, turn on switches 0 through 4. Only LED 4 should light.

## Rebuild and verify

Tested on Linux with KiCad 10.0.9, its stock footprint and 3D libraries, GNU Make and system Python 3.14 with pcbnew. Use Python 3.12 or newer with matching KiCad bindings. Set KICAD10_FOOTPRINT_DIR if the libraries are outside /usr/share/kicad/footprints.

~~~sh
make check       # inspect the checked-in design
make build       # regenerate PCB, schematic, symbols, placement and BOM
make check       # verify electrical and mechanical assignments
make audit       # measure copper, pads, clearances and layout
make compare     # compare against Rev D and check regression limits
make render      # angled, front and back PNGs
make variants    # assembly maps and BOMs under assembly/
make shopping    # refresh consolidated shopping and extras with the maps
make test        # variant and manufacturing regression tests
make jlc-check   # export and validate the board and manufacturing files
make fab         # same checks and build/logic-patch.zip

# Additional deliverables use a separate virtual environment.
python3 -m venv build/env
build/env/bin/python -m pip install -r requirements.txt
make overlays TOOLS=build/env/bin/python
make enclosure TOOLS=build/env/bin/python
make complete TOOLS=build/env/bin/python
~~~

The complete build also needs OpenSCAD (tested with 2021.01) and xvfb-run for headless previews. Set SCAD to an alternate executable or DISPLAY_RUN to an empty value on a desktop. The enclosure derives its dimensions and positions from the shared layout and generated placement CSV. The two local VRML bodies are simplified visual aids. The electrical design, printable mesh checks and printable layouts do not rely on the visual models.

Edit [design.py](design.py) before regeneration. Building overwrites generated KiCad files. [pcbkit.py](pcbkit.py) contains the reusable placement, routing, plane and export functions. [schematic.py](schematic.py) generates a grouped pin and net reference with passive symbols. The repeated geometry uses explicit routes, so rebuilding requires no autorouter or saved routing session.

[verify.py](verify.py) independently reads the saved board and checks the outline, layers, through-hole pads, component values, network and connector orientation and numbered pad nets. KiCad checks ERC, refilled copper, unconnected pads and schematic parity. Passive symbols cannot detect contention or confirm individual IC functions. Fabrication output still needs CAM review and the hardware needs bench testing.

## License

Original design and tooling are [MIT licensed](LICENSE). KiCad library content remains under its [own terms](https://www.kicad.org/libraries/license/).
