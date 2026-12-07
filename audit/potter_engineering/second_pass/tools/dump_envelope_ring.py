"""Dump the unique plan vertices (lowest ring) of the first-pass GIS envelope object.

blender -b <base.blend> --python dump_envelope_ring.py -- <out.json>
"""
import json
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
ob = bpy.data.objects["POTR_Official_864_Structural_Envelope"]
mw = ob.matrix_world
pts = [mw @ v.co for v in ob.data.vertices]
zmin = min(p.z for p in pts)
ring = []
for p in pts:
    if abs(p.z - zmin) < 1e-3:
        q = (round(p.x, 3), round(p.y, 3))
        if q not in ring:
            ring.append(q)
# order: keep mesh order of the bottom face if present
faces = [f for f in ob.data.polygons if all(abs((mw @ ob.data.vertices[i].co).z - zmin) < 1e-3 for i in f.vertices)]
ordered = []
if faces:
    f = max(faces, key=lambda f: len(f.vertices))
    ordered = [(round((mw @ ob.data.vertices[i].co).x, 3), round((mw @ ob.data.vertices[i].co).y, 3)) for i in f.vertices]
open(out, "w").write(json.dumps({"n": len(ring), "ring_unordered": ring, "bottom_face_ordered": ordered}, indent=0))
print("RING", len(ring), "ORDERED", len(ordered))
print(ordered if ordered else ring)
