"""Plan slices of the potter_engineering dry-run geometry (no Blender; uses dryrun_build's stubs).

usage: python geo_slice.py <wc> <out.png> x0 y0 x1 y1 z1[,z2,...] [px_per_m] [--tools <dir with dryrun_build.py>]
Builds the modules in <wc>/modular/buildings/second_pass exactly as dryrun_build.py does (clip + resolve + compact),
cuts every face with the horizontal planes z1, z2, ... and draws the cut segments in the window x0..x1, y0..y1
(one panel per z, north up, coloured by material). Also prints, per z, the distinct x of cut segments that run
along y (|dx| < 1 mm) inside the window, with their materials.
"""
import os
import sys

from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:]]
tools = None
if "--tools" in args:
    i = args.index("--tools")
    tools = args[i + 1]
    del args[i:i + 2]
wc, out = args[0], args[1]
X0, Y0, X1, Y1 = (float(v) for v in args[2:6])
ZS = [float(z) for z in args[6].split(",")]
PPM = float(args[7]) if len(args) > 7 else 40.0
sys.path.insert(0, tools or os.path.join(wc, "audit", "potter_engineering", "second_pass", "tools"))
import dryrun_build as dr  # noqa: E402

sys.path.insert(0, os.path.join(wc, "modular", "buildings", "second_pass"))
dr.install_stubs()
import build_potter_engineering_lib as lib  # noqa: E402
from build_potter_engineering_ext_a import build_facades, build_towers  # noqa: E402
from build_potter_engineering_ext_b import build_ext_b  # noqa: E402
from build_potter_engineering_int_a import build_int_a  # noqa: E402
from build_potter_engineering_int_b import build_int_b  # noqa: E402
from build_potter_engineering_int_c import build_int_c  # noqa: E402

lib.make_materials()
build_facades()
tw = build_towers()
build_ext_b()
build_int_a(tw)
build_int_b()
build_int_c()
lib.clip_below_grade()
lib.resolve_coplanar()
comp = {n: lib._compact(a) for n, a in lib.BUCKETS.items()}


def colour(m):
    for key, c in (("Glass", (70, 130, 200)), ("Frame", (30, 30, 30)), ("Coping", (120, 110, 90)),
                   ("Precast", (215, 190, 120)), ("Brick", (170, 60, 35)), ("Interior_Wall", (140, 140, 140)),
                   ("Foundation", (90, 90, 90)), ("Concrete", (110, 110, 110))):
        if key in m:
            return c
    return (0, 150, 0)


W, H = int((X1 - X0) * PPM), int((Y1 - Y0) * PPM)
img = Image.new("RGB", (W * len(ZS) + 10 * (len(ZS) - 1), H + 20), (255, 255, 255))
dw = ImageDraw.Draw(img)
for k, zc in enumerate(ZS):
    ox = k * (W + 10)
    dw.text((ox + 4, H + 4), "z %.2f" % zc, fill=(0, 0, 0))
    for gx in range(int(X0), int(X1) + 1):  # 1 m grid
        dw.line([(ox + (gx - X0) * PPM, 0), (ox + (gx - X0) * PPM, H)], fill=(235, 235, 235))
    for gy in range(int(Y0), int(Y1) + 1):
        dw.line([(ox, (Y1 - gy) * PPM), (ox + W, (Y1 - gy) * PPM)], fill=(235, 235, 235))
    xs = {}
    for name, (verts, faces, fmats, _uv) in comp.items():
        for f, m in zip(faces, fmats):
            p = [verts[i] for i in f]
            zl, zh = min(q[2] for q in p), max(q[2] for q in p)
            if not (zl < zc < zh):
                continue
            cut = []
            for a, b in zip(p, p[1:] + p[:1]):
                if (a[2] - zc) * (b[2] - zc) < 0:
                    t = (zc - a[2]) / (b[2] - a[2])
                    cut.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if len(cut) < 2:
                continue
            (ax, ay), (bx, by) = cut[0], cut[1]
            if max(ax, bx) < X0 or min(ax, bx) > X1 or max(ay, by) < Y0 or min(ay, by) > Y1:
                continue
            dw.line([(ox + (ax - X0) * PPM, (Y1 - ay) * PPM), (ox + (bx - X0) * PPM, (Y1 - by) * PPM)],
                    fill=colour(m), width=2)
            if abs(ax - bx) < 1e-3 and X0 <= ax <= X1:
                key = round(ax, 3)
                xs.setdefault(key, set()).add(m.replace("POTR_SP_", ""))
    print("z %.2f: x of y-running cuts in the window:" % zc)
    for x in sorted(xs):
        print("   x %.3f  %s" % (x, ", ".join(sorted(xs[x]))))
img.save(out)
print("wrote", out, img.size)
