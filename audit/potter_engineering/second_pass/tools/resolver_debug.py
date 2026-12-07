"""Debug the coplanar resolver on freshly built buckets (no save).

usage: run_blender.py --building potter_engineering -- <base.blend> --python resolver_debug.py -- <wc> x y z nx ny nz
"""
import sys
from pathlib import Path

argv = sys.argv[sys.argv.index("--") + 1:]
wc = Path(argv[0])
px, py, pz, nx, ny, nz = [float(v) for v in argv[1:7]]
sys.path.insert(0, str(wc / "modular" / "buildings" / "second_pass"))
from mathutils import Vector  # noqa: E402

import build_potter_engineering_lib as lib  # noqa: E402
from build_potter_engineering_ext_a import build_facades, build_towers  # noqa: E402
from build_potter_engineering_ext_b import build_ext_b  # noqa: E402
from build_potter_engineering_int_a import build_int_a  # noqa: E402
from build_potter_engineering_int_b import build_int_b  # noqa: E402
from build_potter_engineering_int_c import build_int_c  # noqa: E402

lib.make_materials()
build_facades()
towers = build_towers()
build_ext_b()
build_int_a(towers)
build_int_b()
build_int_c()
nq = Vector((nx, ny, nz))
found = []
for bname, acc in lib.BUCKETS.items():
    for fi, f in enumerate(acc.faces):
        pts = [Vector(acc.verts[i]) for i in f]
        nw = lib.newell(pts)
        if nw.length < 1e-12:
            continue
        n = nw.normalized()
        if n.dot(nq) < 0.999:
            continue
        if abs(n.dot(pts[0]) - nq.dot(Vector((px, py, pz)))) > 1e-3:
            continue
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        d = sum(max(lo[k] - c, 0.0, c - hi[k]) ** 2 for k, c in enumerate((px, py, pz))) ** 0.5
        if d > 0.25:
            continue
        key = (round(n.x, 3), round(n.y, 3), round(n.z, 3))
        found.append((bname, fi))
        print("DBG face", bname, fi, acc.fmat[fi], "rank", lib._rank(bname, acc.fmat[fi]), "key", key,
              "off", repr(n.dot(pts[0])), "nverts", len(f), [tuple(round(c, 4) for c in p) for p in pts])
st = lib.resolve_coplanar()
print("DBG stats", st)
for bname, fi in found:
    print("DBG after", bname, fi, "->", "REMOVED/CLIPPED" if lib.BUCKETS[bname].faces[fi] is None else "UNCHANGED")
