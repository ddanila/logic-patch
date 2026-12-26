"""Small KiCad 10 board builder. All distances in mm."""

import csv
import itertools
import os
import uuid
from pathlib import Path

import pcbnew as k


def pt(x, y):
    return k.VECTOR2I(round(x * 1e6), round(y * 1e6))


class Board:
    def __init__(self, name, w, h):
        self.name = name
        self.b = k.BOARD()
        self.parts = {}
        self.nets = {}
        self.corners = [(0, 0), (w, 0), (w, h), (0, h)]
        for a, b in zip(self.corners, self.corners[1:] + self.corners[:1]):
            self.line(a, b, k.Edge_Cuts, 0.05)

    def uid(self, key):
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.name}/sch/{key}"))

    def stamp(self, obj, key):
        obj.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.name}/{key}"))))

    def add(self, obj, key):
        self.stamp(obj, key)
        self.b.Add(obj)

    def net(self, n):
        if n not in self.nets:
            self.nets[n] = k.NETINFO_ITEM(
                self.b, n if n.startswith("unconnected-") else "/" + n
            )
            self.b.Add(self.nets[n])
        return self.nets[n]

    def part(self, ref, value, lib, x, y, nets, angle=0, back=False):
        if ref in self.parts:
            raise ValueError(ref)
        group, part = lib.split(":")
        root = Path(
            os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
        )
        if group == "Patch":
            root = Path.cwd()
        f = k.FootprintLoad(str(root / (group + ".pretty")), part)
        if not f:
            raise ValueError(lib)
        f.SetFPID(k.LIB_ID(group, part))
        f.SetReference(ref)
        f.SetValue(value)
        f.SetPosition(pt(x, y))
        self.add(f, ref)
        path = k.KIID_PATH()
        path.append(k.KIID(self.uid(ref)))
        f.SetPath(path)
        if back:
            f.Flip(pt(x, y), k.FLIP_DIRECTION_TOP_BOTTOM)
        f.SetOrientationDegrees(angle)
        for kind, items in [
            ("field", f.GetFields()),
            ("graphic", f.GraphicalItems()),
            ("pad", f.Pads()),
        ]:
            for i, item in enumerate(items):
                self.stamp(item, f"{ref}/{kind}/{i}")
        f.Reference().SetVisible(False)
        f.Value().SetVisible(False)
        pins = {}
        for p in f.Pads():
            if not p.GetNumber():
                continue
            j = int(p.GetNumber())
            p.SetNet(self.net(nets[j - 1]))
            pins[j] = p
        if set(pins) != set(range(1, len(nets) + 1)):
            raise ValueError(ref)
        self.parts[ref] = f
        return pins

    def line(self, a, b, layer=k.F_SilkS, width=0.16):
        s = k.PCB_SHAPE()
        s.SetShape(k.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetWidth(k.FromMM(width))
        s.SetLayer(layer)
        self.add(s, f"line/{layer}/{a}/{b}")

    def label(self, msg, x, y, size=1, back=False):
        t = k.PCB_TEXT(self.b)
        t.SetText(str(msg))
        t.SetPosition(pt(x, y))
        t.SetTextSize(pt(size, size))
        t.SetTextThickness(k.FromMM(max(0.12, size * 0.15)))
        t.SetLayer(k.B_SilkS if back else k.F_SilkS)
        t.SetMirrored(back)
        self.add(t, f"label/{back}/{x}/{y}")

    def wire(self, a, b, back=False, width=0.25):
        if a.GetNetname() != b.GetNetname():
            raise ValueError((a.GetNetname(), b.GetNetname()))
        t = k.PCB_TRACK(self.b)
        t.SetStart(a.GetPosition())
        t.SetEnd(b.GetPosition())
        t.SetNet(a.GetNet())
        t.SetWidth(k.FromMM(width))
        t.SetLayer(k.B_Cu if back else k.F_Cu)
        self.add(t, f"track/{back}/{t.GetStart()}/{t.GetEnd()}")

    def path(self, a, b, bends, back=False, width=0.25):
        assert a.GetNetname() == b.GetNetname()
        points = [a.GetPosition(), *[pt(*xy) for xy in bends], b.GetPosition()]
        for start, end in itertools.pairwise(points):
            t = k.PCB_TRACK(self.b)
            t.SetStart(start)
            t.SetEnd(end)
            t.SetWidth(k.FromMM(width))
            t.SetNet(a.GetNet())
            t.SetLayer(k.B_Cu if back else k.F_Cu)
            self.add(t, f"track/{back}/{start}/{end}")

    def via(self, p, x, y, back=False):
        v = k.PCB_VIA(self.b)
        v.SetPosition(pt(x, y))
        v.SetWidth(k.FromMM(0.65))
        v.SetDrill(k.FromMM(0.3))
        v.SetLayerPair(k.F_Cu, k.B_Cu)
        v.SetNet(p.GetNet())
        self.add(v, f"via/{x}/{y}")
        self.wire(p, v, back)

    def plane(self, net, layer):
        z = k.ZONE(self.b)
        z.SetLayer(layer)
        z.SetNet(self.net(net))
        z.SetLocalClearance(k.FromMM(0.25))
        z.SetPadConnection(k.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(k.FromMM(0.25))
        z.SetThermalReliefSpokeWidth(k.FromMM(0.3))
        o = z.Outline()
        o.NewOutline()
        for x, y in self.corners:
            o.Append(round(x * 1e6), round(y * 1e6))
        self.add(z, f"plane/{layer}")

    def save(self):
        self.b.BuildConnectivity()
        k.ZONE_FILLER(self.b).Fill(self.b.Zones())
        k.SaveBoard(self.name + ".kicad_pcb", self.b)
        self.normalize_points()
        with open(self.name + ".csv", "w") as stream:
            out = csv.writer(stream, lineterminator="\n")
            out.writerow(
                [
                    "Reference",
                    "Value",
                    "Footprint",
                    "Side",
                    "X_mm",
                    "Y_mm",
                    "Degrees",
                    "DNP",
                ]
            )
            for ref, f in sorted(self.parts.items()):
                out.writerow(
                    [
                        ref,
                        f.GetValue(),
                        f.GetFPIDAsString(),
                        f.GetLayerName(),
                        *k.ToMM(f.GetPosition()),
                        f.GetOrientationDegrees(),
                        "yes" if f.IsDNP() else "",
                    ]
                )

    def normalize_points(self):
        # KiCad 10's SWIG bindings expose fab anchor points as opaque pointers.
        import re

        file = Path(self.name + ".kicad_pcb")
        ids = itertools.count()
        file.write_text(
            re.sub(
                r'(\(point\n[^()]*\(at [^)]*\)\s*\(size [^)]*\)\s*\(layer [^)]*\)\s*\(uuid ")[^"]+',
                lambda m: m[1] + self.uid(f"point/{next(ids)}"),
                file.read_text(),
            )
        )
