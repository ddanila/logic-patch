# Rev F first-article checks

Record the PCB revision, component substitutions, instruments and measurements with each build. These checks are pending physical hardware. Keep the trainer unplugged until the final section.

## Cold checks

- [ ] Review the fabrication plots, drill sizes and the supplier drawings for the switches, connectors, MF-R010, diodes, LEDs and holder. Print the overlay sheet at 100% and verify the 50 mm line.
- [ ] Inspect each joint and remove debris. Verify diode bands, electrolytic polarity and SIP common pins. Use bare pads for omitted sockets. Check C6 positive to U5 pin 20 and C6 negative to U5 pin 10. Verify no persistent short between rails.
- [ ] With all ICs removed check each configured socket's V and ground links against its actual datasheet. Confirm all three bus power links are open. Check J18, J19 and J20 pin 2 individually for isolation from VCC and from each other.
- [ ] Verify SW10 off disconnects D9 from VCC. Confirm the battery lead and bench lead both use pin 1 negative and pin 2 positive. Check that unplugging either cable leaves the PCB stable and the plug accessible with the enclosure lid fitted.
- [ ] Inspect J21's enlarged pads and the gaps between switch tabs and signal pads under magnification. Fit one DIN 0204 resistor bank first and check iron access, bend clearance and the readability of adjacent rear labels before populating all four blocks.

## Power and logic

- [ ] Use a current-limited bench supply first. Start at 3.3 V and 25 mA on J21 with no ICs fitted. Confirm OFF extinguishes D11 and VCC discharges. ON should light D11. Record the input voltage, the drops across F1 and D9, C6 voltage and supply current. Stop on unexpected heating or current limiting.
- [ ] Repeat at 5 V. Use a removable 220 Ω, 0.25 W test load across C6 with power off during connection changes. Record the loaded rail voltage and check the measured diode and fuse drops against the design budget. Verify reverse blocking only on an empty board with a low-current instrument. Do not short a battery to test a fuse.
- [ ] Power down and remove the load. For Full, fit U5. Patch each switch to its corresponding monitor input. Record the all-off and all-on current and voltage. Check for cross-talk or dim indicators. Repeat on the battery pack after checking the plug and cable.
- [ ] On Display fit U5 with power off, then test each J9 input from the local ground and VCC through a 1 kΩ resistor. On Input measure each switch output at its header in both positions. On Logic skip both tests. Check that empty socket banks have all rear links open.
- [ ] Patch a clean compatible 1 Hz source into CLK I. Check both O pins and J18 and J19 CLK pins and J20 pad 11 with a scope. Check edge quality again with the planned fan-out. A switch is suitable for the static level test only.
- [ ] On Full, run the 74HC283 exercise in the README. On all variants verify populated socket bays with a known IC, correct rear links and the matching overlay. Record any alignment, contact or insertion issues.
- [ ] Test-fit the printed base and battery tray. Check solder-tail, nut, tie and lead clearance, lid retention, switch access and battery removal.

## Trainer interface

- [ ] Identify actual trainer ground, output voltage swing, input thresholds, source impedance, connector fit and any accessible clock. Check both boards at the extremes of normal battery voltage.
- [ ] Compare measured levels with each receiving device's datasheet and supply range, including the state with either board powered down. If compatibility is uncertain, keep them disconnected and qualify an appropriate adapter first.
- [ ] With independent positive rails, connect a verified common ground for a non-isolated interface. Begin with one compatible unidirectional signal into the monitor. Test the reverse direction separately. Check a stepped combinational path before trying sequential feedback.
