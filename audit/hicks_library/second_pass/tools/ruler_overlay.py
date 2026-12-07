# Hicks Library second pass - metric rulers (box frame) projected into the hi-res PHYS23 photo through the CAM08
# radial_zb fit (f 253.47 px @616, k1 0.21917), to read depths / door edges / bay mullions / slot heights in metres.
# python ruler_overlay.py PHOTO OUT_DIR [dE dN ng]
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
PH, OUT = sys.argv[1], sys.argv[2]
dE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
dN = float(sys.argv[4]) if len(sys.argv) > 4 else 1.15
ng = float(sys.argv[5]) if len(sys.argv) > 5 else 0.32
os.makedirs(OUT, exist_ok=True)
im = Image.open(PH).convert('RGB'); W0, H0 = im.size
f = 253.47 * W0 / 616.0; K1 = 0.21917233392660534; cx, cy = W0 / 2.0, H0 / 2.0
C = np.array((16.7506, 9.797, 0.7765)); ea, eb, eg = 1.6928096676614828, -0.0012843262622767686, 2.3479911006190566

def rx(t):
    c, s = math.cos(t), math.sin(t); return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))
def ry(t):
    c, s = math.cos(t), math.sin(t); return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
def rz(t):
    c, s = math.cos(t), math.sin(t); return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
R = rz(eg) @ ry(eb) @ rx(ea)

def pj(P):
    q = R.T @ (np.array(P, float) - C)
    if q[2] > -1e-6:
        return None
    xu, yu = q[0] / -q[2], q[1] / -q[2]; k = 1 + K1 * (xu * xu + yu * yu)
    return (cx + f * xu * k, cy - f * yu * k)

E, W, S, N = 13.13, -13.08, -7.55, 6.35
Y, CY, RD, GR, MG, BL, WH = (255, 230, 0), (0, 230, 230), (255, 60, 60), (60, 255, 60), (255, 0, 255), (90, 140, 255), (255, 255, 255)

def view(tag, box, up, lines):
    l, t, r, b = box
    cr = im.crop(box).resize(((r - l) * up, (b - t) * up), Image.LANCZOS); d = ImageDraw.Draw(cr)
    tr = lambda p: ((p[0] - l) * up, (p[1] - t) * up)
    for P0, P1, col, lab in lines:
        P0, P1 = np.array(P0, float), np.array(P1, float)
        pts = [pj(P0 + (P1 - P0) * k / 30.0) for k in range(31)]
        pts = [tr(p) for p in pts if p is not None]
        if len(pts) > 1:
            d.line(pts, fill=col, width=1)
            if lab:
                d.text((pts[-1][0] + 2, pts[-1][1] - 10), lab, fill=col)
    # photo pixel ticks along the top/left edges
    for u in range(l - l % 20 + 20, r, 20):
        d.line([((u - l) * up, 0), ((u - l) * up, 6)], fill=WH); d.text(((u - l) * up + 1, 6), str(u), fill=WH)
    for v in range(t - t % 20 + 20, b, 20):
        d.line([(0, (v - t) * up), (6, (v - t) * up)], fill=WH); d.text((8, (v - t) * up - 5), str(v), fill=WH)
    cr.save(os.path.join(OUT, 'ru_%s.jpg' % tag), quality=90)
    return tag

done = []
# E recess: storefront plane x = E - dE, verticals every 0.25 m of y (labels = y), head/transom lines, face-plane
# fascia candidates, and the S-jamb junction for alternative depths
x0 = E - dE; L = []
yy = -2.42
while yy < 4.76:
    L.append(((x0, yy, 0.0), (x0, yy, 2.4), Y if abs((yy + 2.42) / 0.5 - round((yy + 2.42) / 0.5)) < 1e-6 else CY,
              '%.2f' % yy if abs((yy + 2.42) / 0.5 - round((yy + 2.42) / 0.5)) < 1e-6 else ''))
    yy = round(yy + 0.25, 3)
for z, lab in ((2.34, 'head 2.34'), (2.13, 'tr 2.13'), (0.10, '0.10')):
    L.append(((x0, -2.42, z), (x0, 4.755, z), GR, lab))
for z, lab in ((2.40, 'f2.40'), (2.50, 'f2.50'), (2.65, 'f2.65'), (2.80, 'f2.80')):
    L.append(((E, -2.42, z), (E, 4.755, z), MG, lab))
for d_, col in ((0.6, RD), (1.0, BL), (1.6, WH)):
    L.append(((E - d_, -2.42, 0.0), (E - d_, -2.42, 2.4), col, 'd%.1f' % d_))
done.append(view('erecess', (500, 470, 900, 760), 3, L))
# N recess: storefront plane y = N - dN, verticals every 0.5 m of x (labels = x), piers on the face, W junctions
y0 = N - dN; L = []
for k in range(-17, 18):
    xx = k * 0.5
    L.append(((xx, y0, 0.0), (xx, y0, 2.4), Y if k % 2 == 0 else CY, '%g' % xx if k % 2 == 0 else ''))
for pc in (3.37, -3.44):
    for e_ in (-0.275, 0.275):
        L.append(((pc + e_, N, 0.0), (pc + e_, N, 2.4), RD, ''))
for z, lab in ((2.34, 'head'), ):
    L.append(((-8.567, y0, z), (8.503, y0, z), GR, lab))
for z, lab in ((2.40, 'f2.40'), (2.65, 'f2.65')):
    L.append(((-8.567, N, z), (8.503, N, z), MG, lab))
for d_, col in ((0.8, RD), (1.15, GR), (1.6, WH)):
    L.append(((-8.567, N - d_, 0.0), (-8.567, N - d_, 2.4), col, 'd%.2f' % d_))
done.append(view('nrecess', (880, 470, 1560, 740), 2, L))
# E slot on the face plane x = E: verticals every 0.25 m (labels = y), heights, glass sill at depth ng
L = []
yy = -6.5
while yy <= -2.99:
    L.append(((E, yy, 1.5), (E, yy, 2.9), Y if abs(yy * 2 - round(yy * 2)) < 1e-6 else CY,
              '%.2f' % yy if abs(yy * 2 - round(yy * 2)) < 1e-6 else ''))
    yy = round(yy + 0.25, 3)
for z in (1.75, 2.0, 2.25, 2.5, 2.65):
    L.append(((E, -6.6, z), (E, -2.9, z), MG, '%.2f' % z))
for z, col in ((1.99, RD), (1.90, BL)):
    L.append(((E - ng, -5.95, z), (E - ng, -3.60, z), col, 'g%.2f' % z))
done.append(view('eslot', (360, 520, 640, 740), 4, L))
print('RULERS_DONE', done, 'f', round(f, 2))
