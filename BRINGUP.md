# Rev D first-article checks

Record the PCB revision, component substitutions, instruments and measurements with each build. These checks are pending physical hardware. Keep the trainer unplugged until the final section.

## Cold checks

- [ ] Review the fabrication plots, drill sizes and the supplier drawings for the switches, connectors, MF-R010, diodes, LEDs and holder. Print the overlay sheet at 100% and verify the 50 mm line.
- [ ] Inspect each joint and remove debris. Verify diode bands, electrolytic polarity and SIP common pins. Check C6 positive to U5 pin 20 and C6 negative to U5 pin 10. Verify no persistent short between rails.
- [ ] With all ICs removed check each configured socket's V and ground links against its actual datasheet. Confirm all three bus power links are open. Check J18, J19 and J20 pin 2 individually for isolation from VCC and from each other.
- [ ] Confirm SW9 connects common to just the selected diode cathode at each detent. Verify SW10 off disconnects the selected source. Identify pin 1 of both input cables by continuity and confirm the supply polarity on a meter.

## Power and logic

- [ ] Use a current-limited bench supply first. Start at 3.3 V and 25 mA, one connector at a time, no ICs fitted. Confirm OFF extinguishes D11 and VCC discharges. ON should light D11 only with the matching input selected. Measure both input pins, voltage across each protection device, C6 voltage and supply current. Stop on unexpected heating, current limiting or a powered unused cable.
- [ ] Repeat at 5 V. Use a removable 220 Ω, 0.25 W test load across C6 with power off during connection changes. Record the loaded rail voltage and check the measured diode and fuse drops against the design budget. Verify reverse blocking only on an empty board with a low-current instrument. Do not short a battery to test a fuse.
- [ ] Power down, remove the load and fit U5. Patch each switch to its corresponding monitor input. Record the all-off and all-on current and voltage. Check for cross-talk or dim indicators. Repeat on the battery pack after checking the plug and cable.
- [ ] Patch a clean compatible 1 Hz source into CLK I. Check both O pins and all three CLK rows with a scope. Check edge quality again with the planned fan-out. A switch is suitable for the static level test only.
- [ ] Run the 74HC283 exercise in the README. Verify the four socket bays with a known IC, correct rear links and the matching overlay. Record any alignment, contact or insertion issues.
- [ ] Test-fit the printed base and battery tray. Check solder-tail, nut, tie and lead clearance, lid retention, switch access and battery removal.

## Trainer interface

- [ ] Identify actual trainer ground, output voltage swing, input thresholds, source impedance, connector fit and any accessible clock. Check both boards at the extremes of normal battery voltage.
- [ ] Compare measured levels with each receiving device's datasheet and supply range, including the state with either board powered down. If compatibility is uncertain, keep them disconnected and qualify an appropriate adapter first.
- [ ] With independent positive rails, connect a verified common ground for a non-isolated interface. Begin with one compatible unidirectional signal into the monitor. Test the reverse direction separately. Check a stepped combinational path before trying sequential feedback.
