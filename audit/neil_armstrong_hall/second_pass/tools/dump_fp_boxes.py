"""Print world bounding boxes of selected first-pass objects (r8 asset), one line per object.
Usage: blender -b <asset> --python dump_fp_boxes.py -- <prefix> [<prefix> ...]"""
import bpy, sys
from mathutils import Vector

pre = tuple(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else ("ARMS_Aud1010",)
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    if not ob.name.startswith(pre):
        continue
    if ob.type == "MESH":
        P = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    else:
        P = [ob.matrix_world.translation]
    lo = [min(p[i] for p in P) for i in range(3)]
    hi = [max(p[i] for p in P) for i in range(3)]
    print("FPBOX %-38s %-5s (%.2f,%.2f,%.2f)-(%.2f,%.2f,%.2f) par=%s" % (ob.name, ob.type, *lo, *hi,
          ob.parent.name if ob.parent else None))
