"""Generate a grouped pin and net reference with embedded passive symbols."""

from pathlib import Path


def schematic(b, groups):
    uid = b.uid
    root = uid("root")
    library = {}
    sheet = []
    seen = set()
    font = "(effects (font (size 1.1 1.1)))"
    for title, x, y, columns in groups:
        sheet.append(
            f'(text "{title}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)) (uuid "{uid(title)}"))'
        )
        for col, refs in enumerate(columns):
            xx = x + col * 38.1 + 7.62
            yy = y + 10.16
            for ref in refs:
                assert ref not in seen
                seen.add(ref)
                f = b.parts[ref]
                nets = {
                    int(p.GetNumber()): p.GetNetname()
                    for p in f.Pads()
                    if p.GetNumber()
                }
                count = len(nets)
                name = f"Pins{count}"
                h = max(count, 1) * 2.54
                pins = "".join(
                    f'(pin passive line (at 7.62 {-2.54 * i:.2f} 180) (length 2.54) (name "~" {font}) (number "{i + 1}" {font}))'
                    for i in range(count)
                )
                library[
                    name
                ] = f'''(symbol "Patch:{name}" (pin_names (offset 0.254)) (exclude_from_sim no) (in_bom yes) (on_board yes)
     (property "Reference" "X" (at 0 5.08 0) {font})
     (property "Value" "{name}" (at 0 2.54 0) {font})
     (symbol "{name}_1_1" (rectangle (start -5.08 1.27) (end 5.08 {1.27 - h:.2f}) (stroke (width 0.254) (type default)) (fill (type background))) {pins}))'''
                sheet.append(f'''(symbol (lib_id "Patch:{name}") (at {xx:.2f} {yy:.2f} 0) (unit 1)
      (exclude_from_sim no) (in_bom {"no" if f.IsExcludedFromBOM() else "yes"}) (on_board yes) (dnp {"yes" if f.IsDNP() else "no"}) (uuid "{uid(ref)}")
      (property "Reference" "{ref}" (at {xx:.2f} {yy - 5.08:.2f} 0) {font})
      (property "Value" "{f.GetValue()}" (at {xx:.2f} {yy - 2.54:.2f} 0) {font})
      (property "Footprint" "{f.GetFPIDAsString()}" (at {xx:.2f} {yy:.2f} 0) (effects (font (size 1 1)) hide))
      (instances (project "{b.name}" (path "/{root}" (reference "{ref}") (unit 1)))))''')
                for num, net in sorted(nets.items()):
                    key = f"{ref}/{num}"
                    pos = f"{yy + 2.54 * (num - 1):.2f}"
                    if net.startswith("unconnected-"):
                        sheet.append(
                            f'(no_connect (at {xx + 7.62:.2f} {pos}) (uuid "{uid(key)}"))'
                        )
                        continue
                    sheet.append(
                        f'(wire (pts (xy {xx + 7.62:.2f} {pos}) (xy {xx + 10.16:.2f} {pos})) (stroke (width 0) (type default)) (uuid "{uid(key)}"))'
                    )
                    sheet.append(
                        f'(label "{net[1:]}" (at {xx + 10.16:.2f} {pos} 0) (effects (font (size 1.1 1.1)) (justify left bottom)) (uuid "{uid(key + "label")}"))'
                    )
                yy += h + 7.62
    assert seen == set(b.parts)
    Path(b.name + ".kicad_sch").write_text(
        "\n".join(
            [
                f'(kicad_sch (version 20231120) (generator "pcbkit") (uuid "{root}") (paper "A1") (lib_symbols',
                *library.values(),
                ")",
                *sheet,
                ")",
            ]
        )
    )
    Path("Patch.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20231120) (generator "pcbkit")\n'
        + "\n".join(library.values()).replace('"Patch:Pins', '"Pins')
        + "\n)\n"
    )
