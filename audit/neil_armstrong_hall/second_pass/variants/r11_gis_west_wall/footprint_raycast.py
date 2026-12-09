"""Blender: rasterise the asset's ground footprint by ray casting (run on an opened asset).

blender -b <asset.blend> --python footprint_raycast.py -- <out.pgm> [--step 0.25]

A cell counts as building when a ray cast DOWN from z = 1.5 m hits non-ground geometry above z = -0.06 within 1.6 m
AND a ray cast UP from z = 1.5 m hits something within 30 m (slab, ceiling or roof above). Open paving has nothing
above it; the only false positives are pads under deep canopies / the red roof overhang. Grid covers local
x -100..95, y -60..40 (same frame as the GIS overlay); PGM 255 = building.
"""
import sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
step = float(argv[argv.index("--step") + 1]) if "--step" in argv else 0.25
X0, X1, Y0, Y1 = -100.0, 95.0, -60.0, 40.0
nx, ny = int((X1 - X0) / step), int((Y1 - Y0) / step)
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
for ob in bpy.data.objects:   # the ground plane is not building
    if "Ground" in ob.name and ob.type == "MESH":
        ob.hide_viewport = True
dg.update()
rows = bytearray()
cnt = 0
for j in range(ny):
    y = Y1 - (j + 0.5) * step
    for i in range(nx):
        x = X0 + (i + 0.5) * step
        o = Vector((x, y, 1.5))
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=1.6)
        v = 0
        if hit and loc.z > -0.06:
            up = sc.ray_cast(dg, o, Vector((0, 0, 1)), distance=30.0)[0]
            if up:
                v = 255
                cnt += 1
        rows.append(v)
with open(out, "wb") as f:
    f.write(b"P5\n%d %d\n255\n" % (nx, ny))
    f.write(bytes(rows))
print("FOOTPRINT_DONE", out, nx, ny, "cells", cnt, "area_m2", round(cnt * step * step, 1))
