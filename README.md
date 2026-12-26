# Logic Patch

A 100 × 100 mm, two-layer patch board for experimenting with 74HC logic. Configure each of four sockets independently. The same bare board can hold gates, adders, registers or a mix of all three.

**Revision B is an unbuilt prototype.** It runs standalone. Electrical compatibility with the [Logic Trainer](https://lectronz.com/products/logic-trainer-digital-electronics-learning-kit) is unverified. Keep the two boards disconnected during bring-up.

[KiCad project](logic-patch.kicad_pro) · [Layout](logic-patch.kicad_pcb) · [Schematic](logic-patch.kicad_sch) · [BOM](bom.csv) · [Placement reference](logic-patch.csv) · [Back view](back.png)

![KiCad render of Logic Patch with four socket bays, an LED monitor and a row of slide switches](front.png)

## First assembly

Use the render and placement CSV together. The silkscreen prioritizes patch numbers over component references. Coordinates in the CSV are board coordinates in mm, measured from the top left as viewed from the front. They are footprint origins, which can differ from part centroids.

1. Fit SMD parts before sockets. The four banks use 1 kΩ series resistors on the front and 100 kΩ pull-downs on the back. The monitor has 2.2 kΩ LED resistors and 100 kΩ input pull-downs. Use high-efficiency red LEDs, cathode on pad 1 toward the right. Fit 100 nF ceramic bypass capacitors and a 10 µF ceramic reservoir rated for the supply.
2. Fit five narrow 7.62 mm DIP-20 sockets with notches toward the title. U5 is the top center socket. Its [SN74HC541N](https://www.ti.com/lit/ds/symlink/sn74hc541.pdf) is a separate purchase in addition to the socket. Choose the U1–U4 ICs per experiment. For a cheaper first build, leave unused socket blocks entirely empty.
3. Fit vertical male 2.54 mm patch headers for female-to-female leads and C&K OS102011MS2Q slide switches. Check actual lead fit and switch orientation before buying a batch. J21 is the exception, a keyed 2 mm JST PH battery connector. Add one insulated 2.54 mm shunt for J22. The loose shunt, cables, battery holder and plug are accessories outside the PCB BOM.
4. Configure power with the board disconnected and ICs removed. For each occupied block bridge **V and exactly one size** on the [back](back.png). Leave all other bridges open. Check continuity to the intended IC rail pins and check for a supply short before inserting any ICs.

### Socket numbering

Use only narrow DIP devices whose datasheet matches this supply arrangement. Align pin 1 at the upper left even with a shorter IC. **The printed numbers are socket positions.** The left column matches the IC. Add the offset below to each right-column IC pin.

| DIP | Back links | Ground position | VCC position | Right-column offset |
|---|---|---:|---:|---:|
| 14 | V and 14 | 7 | 20 | +6 |
| 16 | V and 16 | 8 | 20 | +4 |
| 18 | V and 18 | 9 | 20 | +2 |
| 20 | V and 20 | 10 | 20 | 0 |

Changing size requires reworking the ground bridge. A wrong link can ground an output. The two pins alongside each printed number are common, behind a single 1 kΩ resistor. Never use these holes to power a chip. Pull-downs provide a default low for HC inputs. Set active-low controls explicitly. This scheme is intended for slow CMOS experiments. Check fan-out, edge rates and timing before using long leads or fast clocks.

## Power and first test

The top edge reads BAT, B–V–E, EXT, then GND from left to right. **Use one supply.** Remove power before moving the selector or changing connections. The selector switches positive only. Grounds are common.

| Connection | Pins from left to right | Use |
|---|---|---|
| J21 BAT | 1 negative, 2 positive | Optional off-board switched AAA holder with a PHR-2 plug |
| J22 B–V–E | Battery, board VCC, external | One shunt across B–V for battery or V–E for external |
| J23 EXT | 1 positive, 2 negative | Regulated current-limited supply |
| J24 GND | Four common ground pins | External reference and meter return |

Start with a current-limited 3.3 V supply on EXT and V–E selected. With the ICs out, confirm the voltage at U5 pins 20 and 10 and each configured socket. Install U5 with power off. Patch switch 0 to IN 0, power up and verify the corresponding LED follows the switch. Repeat on all channels. Switch outputs have 1 kΩ series resistors and two common pins each. Switches are not debounced.

For portable **standalone** use, choose a protected external holder, for example three AAA alkaline cells in series with an inline fuse and switch. Check plug polarity with a meter and verify the full battery voltage range against every installed IC. The battery feeds VCC directly when selected. The board has no regulator, fuse, reverse-polarity protection or isolation. Cover unused power pins and have an adult handle power and configuration.

**Never fit a shunt across EXT or bus power and ground.** The exposed rails are unprotected. Removing the J22 shunt disconnects BAT and EXT positives, but bus power or a driven signal can still backfeed the board. Disconnect all cables for servicing.

## Clock and optional interface buffer

The center headers run top to bottom. Each row connects horizontally except for the adapter supply link.

| Pin | J18 and J19 BUS | J20 ADP |
|---|---|---|
| 1 | GND | GND |
| 2 | VCC | ADP_V, disconnected until JP1 is bridged |
| 3–10 | D0–D7 | D0–D7 |
| 11 | CLK | CLK |
| 12 | RST | RST |

J25 is the upper pair marked CLK, with GND above the input. The input has a 100 kΩ pull-down and feeds CLK through 1 kΩ. J26 is the lower pair marked O. Both pins are passive copies of CLK, shared with the three headers. Use one driver only. For a static test patch switch 0 to I and either O to monitor input 0. For counting use a clean, debounced source. Check rise time and logic levels under load. There is no onboard oscillator or clock buffer.

Use J20 with a 1×12 female cable to a separate buffer or level translator. Route trainer signals through that adapter, then patch D0–D7 from J18 or J19 to the required socket pins. A clock driven via J20 must leave J25 input unused. The board supplies no signal translation itself. The adapter needs its own direction and voltage configuration. Leave the rear PWR jumper JP1 open unless the adapter specifically needs board VCC as a supply or reference. Never use it to parallel supplies.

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
make check       # audit the result
make render      # front and back PNGs
make fab         # run checks, then export review Gerbers and drill under build/fab
~~~

Edit [design.py](design.py) before regeneration. Building overwrites generated KiCad files. [pcbkit.py](pcbkit.py) contains the reusable placement, routing, plane and export functions. [schematic.py](schematic.py) generates a grouped pin and net reference with passive symbols. The repeated geometry uses explicit routes, so rebuilding requires no autorouter or saved routing session.

[verify.py](verify.py) independently reads the saved board and checks the outline, layers, component values, connector orientation and numbered pad nets. KiCad checks ERC, refilled copper, unconnected pads and schematic parity. Passive symbols cannot detect contention or confirm individual IC functions. Fabrication output still needs CAM review and the hardware needs bench testing.

## License

Original design and tooling are [MIT licensed](LICENSE). KiCad library content remains under its [own terms](https://www.kicad.org/libraries/license/).
