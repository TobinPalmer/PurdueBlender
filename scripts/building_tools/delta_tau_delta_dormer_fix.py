"""Lift the ten dormers on the 1970 north addition so the roof slab stops burying them.
Usage: blender -b delta_tau_delta_e06b0b5.blend -P delta_tau_delta_dormer_fix.py -- out.blend
"""
import bpy, bmesh, sys

LIFT = 0.38
BANDS = ((94.35, 95.52), (102.08, 103.25))   # south and north slopes (world Y)
OBJECTS = ("Ext_Copper", "Ext_Glass", "Ext_WinFrames", "Ext_RoofSlate", "Ext_Limestone", "Ext_Hardware")

total = 0
for name in OBJECTS:
    o = bpy.data.objects.get(name)
    if o is None:
        continue
    mw, inv = o.matrix_world, o.matrix_world.inverted()
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen, moved = set(), 0
    for start in bm.verts:
        if start in seen:
            continue
        stack, part = [start], []
        seen.add(start)
        while stack:
            v = stack.pop(); part.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w); stack.append(w)
        co = [mw @ v.co for v in part]
        lo = [min(c[i] for c in co) for i in range(3)]
        hi = [max(c[i] for c in co) for i in range(3)]
        in_band = any(lo[1] >= a and hi[1] <= b for a, b in BANDS)
        if in_band and lo[2] > 8.7 and hi[2] < 10.15 and hi[0] - lo[0] < 2.2 and 314 < lo[0] and hi[0] < 331.5:
            for v, c in zip(part, co):
                c.z += LIFT
                v.co = inv @ c
            moved += 1
    if moved:
        bm.to_mesh(o.data); o.data.update()
    bm.free()
    print("FIX", name, moved)
    total += moved
print("FIX total", total)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True)
