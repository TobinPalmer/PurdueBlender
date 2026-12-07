"""Zoomed crop of the +-30 m Esri z20 mosaic (local frame, north up) with a metre grid and model outlines.

python aerial_zoom.py RAW.jpg OUT.jpg x0 x1 y0 y1 [--scale 3] [--step 1] [--half 30]
       [--rects "x0,x1,y0,y1;..."] [--poly "x,y;x,y;..."] [--label TEXT]
RAW covers [-half, half] m in x and y (aerial_z20_meta.json half_m), +X east, +Y north.
Rects (e.g. the builder's PAVE list) are drawn in cyan, the polygon (e.g. RING) in yellow, grid every
`step` m (every 5 m thicker, labelled).
"""
import argparse
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('raw'); ap.add_argument('out')
ap.add_argument('x0', type=float); ap.add_argument('x1', type=float)
ap.add_argument('y0', type=float); ap.add_argument('y1', type=float)
ap.add_argument('--scale', type=float, default=3.0)
ap.add_argument('--step', type=float, default=1.0)
ap.add_argument('--half', type=float, default=30.0)
ap.add_argument('--rects', default='')
ap.add_argument('--poly', default='')
ap.add_argument('--label', default='')
a = ap.parse_args()

im = Image.open(a.raw).convert('RGB')
W, H = im.size
ppm_x, ppm_y = W / (2 * a.half), H / (2 * a.half)


def px(x, y):
    return (x + a.half) * ppm_x, (a.half - y) * ppm_y


cx0, cy0 = px(a.x0, a.y1)
cx1, cy1 = px(a.x1, a.y0)
crop = im.crop((int(cx0), int(cy0), int(cx1 + 0.999), int(cy1 + 0.999)))
ox, oy = int(cx0), int(cy0)
s = a.scale
crop = crop.resize((int(crop.width * s), int(crop.height * s)), Image.LANCZOS)
d = ImageDraw.Draw(crop)


def cp(x, y):
    u, v = px(x, y)
    return (u - ox) * s, (v - oy) * s


k = int(a.x0 // a.step)
while k * a.step <= a.x1:
    gx = k * a.step
    major = abs(gx / 5 - round(gx / 5)) < 1e-6
    d.line([cp(gx, a.y0), cp(gx, a.y1)], fill=(0, 140, 255) if major else (90, 90, 160), width=2 if major else 1)
    if major:
        d.text((cp(gx, a.y0)[0] + 2, crop.height - 12), '%g' % gx, fill=(255, 255, 0))
    k += 1
k = int(a.y0 // a.step)
while k * a.step <= a.y1:
    gy = k * a.step
    major = abs(gy / 5 - round(gy / 5)) < 1e-6
    d.line([cp(a.x0, gy), cp(a.x1, gy)], fill=(0, 140, 255) if major else (90, 90, 160), width=2 if major else 1)
    if major:
        d.text((2, cp(a.x0, gy)[1] + 1), '%g' % gy, fill=(255, 255, 0))
    k += 1
for r in [t for t in a.rects.split(';') if t.strip()]:
    x0, x1, y0, y1 = (float(v) for v in r.split(','))
    pts = [cp(x0, y0), cp(x1, y0), cp(x1, y1), cp(x0, y1)]
    d.line(pts + [pts[0]], fill=(0, 255, 255), width=2)
if a.poly.strip():
    pts = [cp(*(float(v) for v in t.split(','))) for t in a.poly.split(';') if t.strip()]
    d.line(pts + [pts[0]], fill=(255, 230, 0), width=2)
if a.label:
    d.rectangle([0, 0, 8 * len(a.label) + 8, 14], fill=(0, 0, 0))
    d.text((4, 1), a.label, fill=(255, 255, 255))
crop.save(a.out, quality=90)
print('wrote', a.out, crop.size, 'px/m', round(ppm_x * s, 2))
