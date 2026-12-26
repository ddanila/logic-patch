# Rev D and E protective base

![Assembly with cover raised](preview.png)

[Base](model.stl) · [Lift-out tray](part-tray.stl) · [Cover](part-lid.stl) · [Closed view](closed.png)

The three STLs use millimetres. Print each as exported, flat side down. Start with a 0.4 mm nozzle, 0.20 mm layers, four perimeters and no supports. The largest part is 106 × 157 mm. Check hole fit with your printer before making the whole set. The preview uses simplified component bodies and shows the holder envelope in grey.

## Assembly

- Fit four adhesive rubber feet up to 10 mm diameter into the shallow recesses underneath.
- Use four M3 × 14 mm button-head screws from underneath with heads no larger than 6 × 2 mm. Fit low-profile M3 nylon nuts above the PCB. The heads sit in 6.6 mm counterbores. The board sits on 10 mm tall integral posts with 7 mm of clearance above the inside floor. Trim solder tails to 2 mm or less. Check every screw for clearance before tightening.
- Use a [Keystone 2480 wired holder](https://media.digikey.com/pdf/Data%20Sheets/Keystone%20Electronics%20PDFs/2479%28RB%29%2C%202480%20Mounting.pdf) for three AAA cells. The tray pocket is 55 × 40 mm. Test-fit the empty holder first. The wire exit should face the power connector. Use thin removable mounting tape if needed. No cells are supplied by the PCB design.
- Loop a narrow cable tie through both front slots around the insulated lead pair. Keep the tie head away from the holder and the lid. Route through the open notch with slack above the tray wall. Terminate with a JST PHR-2 housing and matching contacts, negative on pin 1. Check polarity before plugging into J21. The shallow lower guide posts locate the tray. Lift it vertically after unplugging the leads and removing the lid.
- Use two M3 × 12 mm pan-head screws in the cover. The bosses have 2.5 mm pilot holes. Tap them for M3 before assembly. Check the lid closes without pinching the leads. Remove the PCB to change underside solder links.

The board mounting centers in mm from its upper-left corner are (33.7, 4), (66.3, 4), (4, 96) and (96, 96). Rev C's upper holes differ. Future boards using this base should share the Rev D and E pattern. OpenSCAD uses the lower left of the PCB as its origin.

The mesh checks cover ideal dimensions, the solid PCB envelope, holder allowance, screw paths and the cable opening. They cannot establish printed tolerances, cable bend radius, screw strength, cell retention or actual child safety. Keep small parts and batteries under adult control.
