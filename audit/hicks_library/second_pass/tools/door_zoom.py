# Contrast-stretched zoom of the PHYS23 E-recess storefront with metric ticks on the storefront plane (box frame).
# python door_zoom.py PHOTO OUT.jpg [DR] [lo hi]
import sys, math
import numpy as np
from PIL import Image, ImageDraw
PH, OUT = sys.argv[1], sys.argv[2]
DR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.75
lo, hi = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 60.0)
im = Image.open(PH).convert('RGB'); W0, H0 = im.size
f = 253.47 * W0 / 616.0; K1 = 0.21917233392660534; cx, cy = W0 / 2.0, H0 / 2.0
C = np.array((16.7506, 9.797, 0.7765)); ea, eb, eg = 1.6928096676614828, -0.0012843262622767686, 2.3479911006190566
def rot(ax, t):
    c, s = math.cos(t), math.sin(t)
    return {'x': np.array(((1, 0, 0), (0, c, -s), (0, s, c))), 'y': np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))),
            'z': np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))}[ax]
R = rot('z', eg) @ rot('y', eb) @ rot('x', ea)
def pj(P):
    q = R.T @ (np.array(P, float) - C); xu, yu = q[0] / -q[2], q[1] / -q[2]; k = 1 + K1 * (xu * xu + yu * yu)
    return cx + f * xu * k, cy - f * yu * k
l, t, r, b, up = 540, 560, 800, 720, 5
a = np.asarray(im.crop((l, t, r, b))).astype(np.float32)
a = np.clip((a - lo) / (hi - lo), 0, 1) ** 0.8 * 255
cr = Image.fromarray(a.astype(np.uint8)).resize(((r - l) * up, (b - t) * up), Image.LANCZOS)
d = ImageDraw.Draw(cr); X = 13.13 - DR
tr = lambda p: ((p[0] - l) * up, (p[1] - t) * up)
for k in range(-25, 46):
    y = k * 0.1; big = k % 5 == 0
    for z0, z1 in ((2.22, 2.30 if not big else 2.36), (0.9, 1.0 if not big else 1.1)):
        p0, p1 = tr(pj((X, y, z0))), tr(pj((X, y, z1)))
        d.line([p0, p1], fill=(255, 230, 0) if big else (0, 230, 230), width=1)
        if big and z0 > 2:
            d.text((p1[0] - 8, p1[1] - 12), '%.1f' % y, fill=(255, 230, 0))
for z in (2.44, 2.13, 0.10):
    d.line([tr(pj((X, y_ / 10.0, z))) for y_ in range(-24, 46)], fill=(60, 255, 60), width=1)
for u in range(l + 20, r, 20):
    d.line([((u - l) * up, 0), ((u - l) * up, 6)], fill=(255, 255, 255)); d.text(((u - l) * up + 1, 6), str(u), fill=(255, 255, 255))
cr.save(OUT, quality=92)
print('DOOR_ZOOM', OUT, 'DR', DR)
