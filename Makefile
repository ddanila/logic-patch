PYTHON ?= /usr/bin/python3
CLI ?= kicad-cli
NAME = logic-patch
PCB = $(NAME).kicad_pcb
SCH = $(NAME).kicad_sch
.PHONY: build check render fab

build:
	$(PYTHON) design.py
	$(CLI) sch export bom --exclude-dnp --group-by Value,Footprint -o bom.csv $(SCH)

check:
	mkdir -p build
	$(PYTHON) verify.py
	$(CLI) sch erc --exit-code-violations -o build/erc.txt $(SCH)
	$(CLI) pcb drc --refill-zones --schematic-parity --exit-code-violations -o build/drc.txt $(PCB)

render:
	$(CLI) pcb render -w 2000 -h 1550 --rotate '-32,0,-12' --zoom .76 --perspective --quality high --background opaque -o angle.png $(PCB)
	$(CLI) pcb render -w 1500 -h 1500 --zoom .9 -o front.png $(PCB)
	$(CLI) pcb render -w 1500 -h 1500 --zoom .9 --side bottom -o back.png $(PCB)

.PHONY: variants shopping jlc-check test
variants shopping &:
	$(PYTHON) variants.py

test: variants
	$(PYTHON) -m unittest -v

fab: jlc-check

jlc-check: check
	mkdir -p build/fab
	$(CLI) pcb export gerbers -o build/fab/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts $(PCB)
	$(CLI) pcb export drill -o build/fab/ $(PCB)
	$(PYTHON) fabrication.py $(PCB) build/fab jlc.json

TOOLS ?= python3
SCAD ?= openscad
DISPLAY_RUN ?= xvfb-run -a
.PHONY: overlays enclosure preview complete

overlays:
	$(TOOLS) overlays.py

enclosure:
	$(PYTHON) geometry.py
	$(SCAD) --export-format binstl -o enclosure/model.stl enclosure/model.scad
	$(SCAD) --export-format binstl -o enclosure/part-tray.stl enclosure/part-tray.scad
	$(SCAD) --export-format binstl -o enclosure/part-lid.stl enclosure/part-lid.scad
	$(TOOLS) fit.py

preview: enclosure
	$(DISPLAY_RUN) $(SCAD) --imgsize=1200,1200 --camera=50,75,10,35,0,20,535 --projection=o --colorscheme=Tomorrow -D exploded=true -o enclosure/preview.png enclosure/assembly.scad
	$(DISPLAY_RUN) $(SCAD) --imgsize=1200,1200 --camera=50,75,10,35,0,20,535 --projection=o --colorscheme=Tomorrow -D exploded=false -o enclosure/closed.png enclosure/assembly.scad

complete: build
	$(MAKE) fab compare test
	$(MAKE) overlays preview render

.PHONY: audit compare
audit:
	$(PYTHON) audit.py $(PCB) build/audit

compare:
	$(PYTHON) audit.py $(PCB) reports/comparison --baseline reports/rev-d.json
