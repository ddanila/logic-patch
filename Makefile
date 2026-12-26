PYTHON ?= /usr/bin/python3
CLI ?= kicad-cli
NAME = logic-patch
PCB = $(NAME).kicad_pcb
SCH = $(NAME).kicad_sch
.PHONY: build check render fab

build:
	$(PYTHON) design.py
	$(CLI) sch export bom --group-by Value,Footprint -o bom.csv $(SCH)

check:
	mkdir -p build
	$(PYTHON) verify.py
	$(CLI) sch erc --exit-code-violations -o build/erc.txt $(SCH)
	$(CLI) pcb drc --refill-zones --schematic-parity --exit-code-violations -o build/drc.txt $(PCB)

render:
	$(CLI) pcb render -w 2000 -h 1550 --rotate '-32,0,-12' --zoom .76 --perspective --quality high --background opaque -o angle.png $(PCB)
	$(CLI) pcb render -w 1500 -h 1500 --zoom .9 -o front.png $(PCB)
	$(CLI) pcb render -w 1500 -h 1500 --zoom .9 --side bottom -o back.png $(PCB)

fab: check
	mkdir -p build/fab
	$(CLI) pcb export gerbers -o build/fab/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,F.Paste,B.Paste $(PCB)
	$(CLI) pcb export drill -o build/fab/ $(PCB)
