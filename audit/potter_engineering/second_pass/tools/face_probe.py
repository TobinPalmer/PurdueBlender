"""Print mesh faces near a point with a given normal (diagnostic for coplanar-overlap reports).

usage: run_blender.py --building potter_engineering -- <asset.blend> --python face_probe.py -- x y z radius nx ny nz [plane_tol]
Lists every face (world space) whose plane passes within plane_tol of the point, whose normal matches (dot > 0.999)
and whose bounding box comes within `radius` of the point.
"""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
p = Vector([float(v) for v in argv[0:3]])
rad = float(argv[3])
nq = Vector([float(v) for v in argv[4:7]]).normalized()
ptol = float(argv[7]) if len(argv) > 7 else 1e-3
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    mw = ob.matrix_world
    me = ob.data
    for poly in me.polygons:
        n = (mw.to_3x3() @ poly.normal).normalized()
        if n.dot(nq) < 0.999:
            continue
        vs = [mw @ me.vertices[i].co for i in poly.vertices]
        if abs(n.dot(vs[0] - p)) > ptol:
            continue
        lo = Vector([min(v[k] for v in vs) for k in range(3)])
        hi = Vector([max(v[k] for v in vs) for k in range(3)])
        d = Vector([max(lo[k] - p[k], 0.0, p[k] - hi[k]) for k in range(3)]).length
        if d > rad:
            continue
        mat = me.materials[poly.material_index].name if me.materials else ""
        print("PROBE", ob.name, mat, poly.index, "n", tuple(round(c, 6) for c in n), "off", repr(n.dot(vs[0])),
              [tuple(round(c, 5) for c in v) for v in vs])
