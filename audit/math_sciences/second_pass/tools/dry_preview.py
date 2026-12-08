# Z-buffer preview of the dry-run mesh (no Blender): orthographic elevations and axonometric views, flat colours from
# the builder's material base colours (linear -> sRGB) with simple sun shading. A geometry sanity check only; it is
# NOT a render and never counts as review evidence.
# Usage: DRY_MESH_OUT=<mesh.json> python dry_run_builder.py <dry.json>; then python dry_preview.py <mesh.json> <out_dir>
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw

MESH, OUT = sys.argv[1], sys.argv[2]
PX = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0  # pixels per metre
os.makedirs(OUT, exist_ok=True)
LIN = {"brick": (0.27, 0.12, 0.08), "white": (0.84, 0.75, 0.645), "frame": (0.80, 0.80, 0.78), "glass": (0.05, 0.06, 0.07),
       "spandrel": (0.016, 0.016, 0.015), "hopper": (0.10, 0.11, 0.12), "silver": (0.62, 0.63, 0.64),
       "screen_silver": (0.60, 0.67, 0.76), "coping_metal": (0.33, 0.34, 0.35), "metal_dark": (0.10, 0.10, 0.11),
       "steel": (0.45, 0.46, 0.46), "downlight": (1.0, 0.93, 0.80), "louvre": (0.025, 0.025, 0.028),
       "louvre_slat": (0.10, 0.10, 0.10), "membrane": (0.085, 0.085, 0.09), "membrane_light": (0.25, 0.25, 0.25),
       "curb": (0.55, 0.55, 0.53), "metal": (0.50, 0.51, 0.52), "hvac": (0.70, 0.71, 0.71), "hvac_dark": (0.12, 0.12, 0.13),
       "bronze": (0.055, 0.042, 0.032), "soffit": (0.72, 0.69, 0.64), "paving": (0.42, 0.41, 0.39),
       "terrazzo": (0.48, 0.46, 0.43), "joint": (0.10, 0.07, 0.06), "int_wall": (0.60, 0.58, 0.54),
       "int_ceiling": (0.70, 0.70, 0.68), "blind": (0.62, 0.62, 0.60)}
SUN = np.array([-0.45, -0.55, 0.70]); SUN /= np.linalg.norm(SUN)


def srgb(c):
    return [12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in c]


def matkey(nm):
    best = ""
    for k in LIN:
        if nm.endswith("_" + k) and len(k) > len(best):
            best = k
    return best or "white"


mesh = json.load(open(MESH, encoding="utf-8"))
TRIS, COLS, NRM = [], [], []
for nm, (v, f) in mesh.items():
    V = np.array(v, dtype=float)
    base = np.array(srgb(LIN[matkey(nm)]))
    for fc in f:
        P = V[fc]
        n = np.zeros(3)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
        L = np.linalg.norm(n)
        if L < 1e-9:
            continue
        n /= L
        for i in range(1, len(P) - 1):
            TRIS.append((P[0], P[i], P[i + 1])); COLS.append(base); NRM.append(n)
TRIS = np.array(TRIS); COLS = np.array(COLS); NRM = np.array(NRM)
print("PREVIEW tris", len(TRIS))


def view(name, d, crop=None):
    d = np.array(d, float); d /= np.linalg.norm(d)
    up0 = np.array([0, 0, 1.0]) if abs(d[2]) < 0.99 else np.array([0, 1.0, 0])
    r = np.cross(d, up0); r /= np.linalg.norm(r); u = np.cross(r, d)
    X = TRIS @ r; Y = TRIS @ u; Z = TRIS @ d
    x0, x1, y0, y1 = (X.min(), X.max(), Y.min(), Y.max()) if crop is None else crop
    W = int((x1 - x0) * PX) + 20; H = int((y1 - y0) * PX) + 20
    zb = np.full((H, W), np.inf); img = np.full((H, W, 3), 0.80)
    sx = (X - x0) * PX + 10; sy = (y1 - Y) * PX + 10
    nd = NRM @ d
    sh = np.abs(NRM @ SUN) * np.where((NRM @ SUN) * nd < 0, 1.0, 0.25)  # lit side faces the camera and the sun
    shade = 0.42 + 0.58 * sh
    for t in range(len(TRIS)):
        ax, bx, cx = sx[t]; ay, by, cy = sy[t]
        mnx, mxx = int(max(0, math.floor(min(ax, bx, cx)))), int(min(W - 1, math.ceil(max(ax, bx, cx))))
        mny, mxy = int(max(0, math.floor(min(ay, by, cy)))), int(min(H - 1, math.ceil(max(ay, by, cy))))
        if mnx > mxx or mny > mxy:
            continue
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(mnx, mxx + 1) + 0.5, np.arange(mny, mxy + 1) + 0.5)
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any():
            continue
        z = w0 * Z[t, 0] + w1 * Z[t, 1] + w2 * Z[t, 2]
        sub = zb[mny:mxy + 1, mnx:mxx + 1]
        m &= z < sub - 1e-4
        sub[m] = z[m]
        img[mny:mxy + 1, mnx:mxx + 1][m] = COLS[t] * shade[t]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    if crop is None and abs(d[2]) < 0.2:  # elevation: 1 m ticks every 5 m on the left edge
        for zz in range(0, 45, 5):
            yy = (y1 - zz) * PX + 10
            dr.line([(0, yy), (8, yy)], fill=(255, 0, 0)); dr.text((10, yy - 6), str(zz), fill=(255, 0, 0))
    im.save(os.path.join(OUT, name + ".png"))
    print("PREVIEW_VIEW", name, im.size)


VIEWS = (("W", (1, 0, 0)), ("E", (-1, 0, 0)), ("S", (0, 1, 0)), ("N", (0, -1, 0)),
         ("SE", (-1, 1, -0.55)), ("NW", (1, -1, -0.55)), ("SW", (1, 1, -0.55)), ("NE", (-1, -1, -0.55)),
         ("roof", (0.0001, 0.0001, -1)))
if len(sys.argv) > 4:  # crops: "name:dx,dy,dz:u0,u1,v0,v1;..." in screen metres (W view: u=-y, v=z)
    for spec in sys.argv[4].split(";"):
        nm, dd, cr = spec.split(":")
        view(nm, [float(c) for c in dd.split(",")], [float(c) for c in cr.split(",")])
else:
    for nm, d in VIEWS:
        view(nm, d)
