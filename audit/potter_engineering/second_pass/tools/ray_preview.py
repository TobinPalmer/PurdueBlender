"""ray_preview.py - z-buffer composition preview of render_details.py cameras from the potter_engineering
dry-run geometry (no Blender; uses dryrun_build's stubs, like geo_slice.py). Flat colours by material keyword,
simple normal shading. A preview of composition and occlusion only - not a render, not evidence of looks.

usage: python ray_preview.py <wc> <out_dir> <cam1,cam2|all_int|all_glz> [W] [--cam name=lx,ly,lz:tx,ty,tz:lens ...]
       [--tools <dir with dryrun_build.py>]
"""
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image

args = sys.argv[1:]
tools, extra = None, {}
while "--tools" in args:
    i = args.index("--tools")
    tools = args[i + 1]
    del args[i:i + 2]
while "--cam" in args:
    i = args.index("--cam")
    nm, spec = args[i + 1].split("=")
    l, t, ln = spec.split(":")
    extra[nm] = (tuple(map(float, l.split(","))), tuple(map(float, t.split(","))), float(ln))
    del args[i:i + 2]
wc, out = args[0], args[1]
want = args[2]
W = int(args[3]) if len(args) > 3 else 440
H = int(round(W * 0.62))
os.makedirs(out, exist_ok=True)

rd = open(os.path.join(wc, "audit", "potter_engineering", "second_pass", "tools", "render_details.py"),
          encoding="utf-8").read()
ns = {}
exec(rd[rd.index("COLL ="):rd.index("def parse")], ns)
cams = {}
if want in ("all_int", "all"):
    cams.update({k: v[:3] for k, v in ns["INTERIORS"].items()})
if want in ("all_glz", "all"):
    cams.update(ns["GLAZING"])
for k in want.split(","):
    if k in ns["INTERIORS"]:
        cams[k] = ns["INTERIORS"][k][:3]
    elif k in ns["GLAZING"]:
        cams[k] = ns["GLAZING"][k]
cams.update(extra)
if not cams:
    sys.exit("no cameras")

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

KEYS = [("Net", (20, 20, 20)), ("Glass", (150, 185, 215)), ("Water", (90, 150, 205)), ("Liner", (140, 185, 225)),
        ("Pool", (215, 215, 220)), ("Carpet", (150, 125, 95)), ("Tan", (150, 125, 95)), ("Terrazzo", (195, 188, 175)),
        ("Light", (255, 255, 235)), ("Ceiling", (232, 232, 228)), ("Whiteboard", (245, 245, 245)),
        ("Cubicle", (125, 128, 140)), ("Wood", (150, 105, 65)), ("Brick", (150, 72, 52)), ("Precast", (214, 196, 152)),
        ("Exposed", (175, 165, 150)), ("Stair", (170, 168, 160)), ("Dark", (45, 45, 50)), ("Frame", (40, 40, 45)),
        ("Metal", (90, 92, 98)), ("Concrete", (160, 160, 158)), ("Wall", (215, 205, 182)), ("Grass", (90, 130, 70))]


def colour(m):
    for k, c in KEYS:
        if k.lower() in m.lower():
            return c
    h = zlib.crc32(m.encode("utf-8")) % 997  # stable across runs (str hash is salted per process)
    return (80 + h % 150, 80 + (h // 7) % 150, 80 + (h // 49) % 150)


mats, tris, tm = {}, [], []
for name, (verts, faces, fmats, _uv) in comp.items():
    for f, m in zip(faces, fmats):
        mi = mats.setdefault(str(m), len(mats))
        p = [verts[i] for i in f]
        for k in range(1, len(p) - 1):
            tris.append((p[0], p[k], p[k + 1]))
            tm.append(mi)
T = np.asarray(tris, dtype=np.float64)  # (n, 3, 3)
TM = np.asarray(tm)
pal = np.zeros((len(mats) + 1, 3))
for m, i in mats.items():
    pal[i] = colour(m)
nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
print("triangles", len(T), "materials", len(mats), flush=True)


def render(name, loc, tgt, lens):
    loc, tgt = np.array(loc, float), np.array(tgt, float)
    f = tgt - loc
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    th = 18.0 / lens  # tan(hfov/2), 36 mm horizontal sensor
    fpx = (W / 2) / th
    P = T - loc
    cx, cy, cz = P @ r, P @ u, P @ f  # (n, 3)
    near = 0.05
    keep = (cz.max(1) > near) & (np.linalg.norm(P, axis=2).min(1) < 90)
    zbuf = np.full((H, W), np.inf)
    img = np.zeros((H, W, 3))
    img[:] = (205, 222, 240)
    shade = 0.5 + 0.3 * np.abs(nrm @ f) + 0.2 * np.abs(nrm[:, 2])
    jj, ii = np.mgrid[0:H, 0:W]
    pxc, pyc = ii + 0.5, jj + 0.5
    for t in np.nonzero(keep)[0]:
        v = list(zip(cx[t], cy[t], cz[t]))
        if min(q[2] for q in v) < near:  # clip against the near plane
            o = []
            for a, b in zip(v, v[1:] + v[:1]):
                if a[2] >= near:
                    o.append(a)
                if (a[2] - near) * (b[2] - near) < 0:
                    s = (near - a[2]) / (b[2] - a[2])
                    o.append(tuple(a[k] + s * (b[k] - a[k]) for k in range(3)))
            v = o
        if len(v) < 3:
            continue
        sx = [W / 2 + q[0] / q[2] * fpx for q in v]
        sy = [H / 2 - q[1] / q[2] * fpx for q in v]
        x0, x1 = max(int(min(sx)), 0), min(int(max(sx)) + 1, W)
        y0, y1 = max(int(min(sy)), 0), min(int(max(sy)) + 1, H)
        if x0 >= x1 or y0 >= y1:
            continue
        iz = [1.0 / q[2] for q in v]
        col = pal[TM[t]] * shade[t]
        for k in range(1, len(v) - 1):
            ax, ay, bx, by, qx, qy = sx[0], sy[0], sx[k], sy[k], sx[k + 1], sy[k + 1]
            den = (by - qy) * (ax - qx) + (qx - bx) * (ay - qy)
            if abs(den) < 1e-9:
                continue
            X, Y = pxc[y0:y1, x0:x1], pyc[y0:y1, x0:x1]
            w0 = ((by - qy) * (X - qx) + (qx - bx) * (Y - qy)) / den
            w1 = ((qy - ay) * (X - qx) + (ax - qx) * (Y - qy)) / den
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not ins.any():
                continue
            z = 1.0 / (w0 * iz[0] + w1 * iz[k] + w2 * iz[k + 1])
            zb = zbuf[y0:y1, x0:x1]
            upd = ins & (z < zb)
            zb[upd] = z[upd]
            img[y0:y1, x0:x1][upd] = col
    fog = np.clip((np.where(np.isinf(zbuf), 0, zbuf) - 25) / 80, 0, 0.5)[..., None]
    img = img * (1 - fog) + np.array([205, 222, 240]) * fog
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W * 2, H * 2), Image.NEAREST).save(
        os.path.join(out, name + "_preview.png"))
    print("wrote", name, "candidates", int(keep.sum()), flush=True)


for name, (loc, tgt, lens) in cams.items():
    render(name, loc, tgt, lens)
