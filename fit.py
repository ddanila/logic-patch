"""Check the printable meshes in assembled coordinates, in millimetres."""

from itertools import combinations

import trimesh as tm

from layout import BATTERY, MOUNTS, SIZE


def piece(name, z):
    mesh = tm.load_mesh("enclosure/" + name + ".stl")
    assert mesh.is_volume and mesh.body_count == 1, name
    assert abs(mesh.bounds[0, 2]) < 0.001
    return mesh.apply_translation([0, 0, z])


def box(size, center):
    return tm.creation.box(size).apply_translation(center)


def rod(x, y, z, r, h):
    return tm.creation.cylinder(radius=r, height=h, sections=48).apply_translation(
        [x, y, z + h / 2]
    )


def clear(a, b, description):
    overlap = tm.boolean.intersection([a, b], engine="manifold")
    assert abs(overlap.volume) < 0.001, (description, overlap.volume)


mounts = [(x, SIZE - y) for x, y in MOUNTS]
base = piece("model", 0)
lid = piece("part-lid", 21)
tray = piece("part-tray", 3)
pcb = box([SIZE, SIZE, 1.6], [SIZE / 2, SIZE / 2, 10.8])
# Include allowance around the nominal Keystone 2480 body.
holder = box([53.7, 38.5, 14.4], [50, 128.5, 12.2])
objects = {"base": base, "lid": lid, "tray": tray, "board": pcb, "holder": holder}
for a, b in combinations(objects, 2):
    clear(objects[a], objects[b], a + " vs " + b)
for x, y in mounts:
    clear(base, rod(x, y, 0, 1.5, 10), "M3 shaft")
    clear(base, rod(x, y, 0, 3, 2), "button head")
for x in [16, 84]:
    clear(lid, rod(x, 128.5, 21, 1.5, 3), "lid screw")
for name in ["lid", "base", "tray"]:
    clear(
        objects[name], box([7, 10, 5], [BATTERY[0] + 1, 105, 16]), "cable exit " + name
    )
print(
    "Three watertight single-body prints. Board, holder, cable exit and hardware envelopes clear."
)
