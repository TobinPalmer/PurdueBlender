"""Refit the three west dormer profiles to the shallow arches in chapter photo C."""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    "fe797301f73fe5d917d0b72d8c397f5f6590fd53b385a7e0f4c13c77997b7ec9"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
glass = bpy.data.objects["PKP_ExtTrim_Glass"]
centers = [glass.matrix_world @ glass.data.polygons[i].center for i in (284, 290, 296)]
# The photograph suggests about 6 pixels of rise across a 50 pixel face.
# Keep the apex and rear roof junction fixed. Lift the front spring line,
# including the ends of the cheek walls, lining and metal edge strips.
for name in (
    "PKP_ExtTrim_LimestoneTrim",
    "PKP_ExtTrim_DarkTrim",
    "PKP_ExtRoof_RoofShingle",
    "PKP_IntWall_Plaster",
):
    obj = bpy.data.objects[name]
    inverse = obj.matrix_world.inverted()
    changed = [0, 0, 0]
    for vertex in obj.data.vertices:
        point = obj.matrix_world @ vertex.co
        # The plaster cheeks split midway along the sloping ceiling.
        # Carry the revised pitch across both halves at their common seam.
        if name == "PKP_IntWall_Plaster" and 303.18 < point.x < 303.30:
            if abs(point.z - 8.75) < 0.001 and any(
                0.61 < abs(point.y - c.y) < 0.76 for c in centers
            ):
                point.z = 8.825
                vertex.co = inverse @ point
        if not (300.9 < point.x < 302 and 8.65 < point.z < 9.18):
            continue
        for i, center in enumerate(centers):
            if abs(point.y - center.y) < 0.88:
                point.z = 9.105 + 0.48 * (point.z - 9.105)
                vertex.co = inverse @ point
                changed[i] += 1
                break
    assert min(changed) > 0 and len(set(changed)) == 1, changed
    print(name, changed)
    obj.data.update()
    assert not obj.data.validate()

bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
