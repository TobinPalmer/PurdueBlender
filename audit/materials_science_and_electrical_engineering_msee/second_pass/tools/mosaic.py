"""Mosaic Esri tiles (tiles.json from tiles.py) into a north-up campus-XY image and draw overlays.

python mosaic.py <tiles.json> <out.jpg> <m_per_px> [--origin ox oy] [--ring ring.json ...] [--box xmin ymin xmax ymax]
ring json: {"name":..., "pts":[[x,y],...], "color":[r,g,b], "local":true}
"""
import json, sys, math, argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('tiles'); ap.add_argument('out'); ap.add_argument('mpp', type=float)
ap.add_argument('--origin', nargs=2, type=float, default=[87.421, 215.992])
ap.add_argument('--ring', action='append', default=[])
ap.add_argument('--box', nargs=4, type=float, default=None)
ap.add_argument('--grid', type=float, default=0)
ap.add_argument('--local_box', nargs=4, type=float, default=None)
a = ap.parse_args()
meta = json.loads(Path(a.tiles).read_text())
tdir = Path(a.tiles).parent
ox, oy = a.origin
if a.local_box:
    bx = [a.local_box[0] + ox, a.local_box[1] + oy, a.local_box[2] + ox, a.local_box[3] + oy]
elif a.box:
    bx = a.box
else:
    bx = meta['box_campus_xy']
W = int((bx[2] - bx[0]) / a.mpp); H = int((bx[3] - bx[1]) / a.mpp)
canvas = Image.new('RGB', (W, H), (40, 40, 40))
def px(x, y):
    return ((x - bx[0]) / a.mpp, (bx[3] - y) / a.mpp)
for t in meta['tiles']:
    x0, y0 = px(t['x_min'], t['y_max']); x1, y1 = px(t['x_max'], t['y_min'])
    if x1 < 0 or y1 < 0 or x0 > W or y0 > H:
        continue
    im = Image.open(tdir / t['file']).convert('RGB')
    w = max(1, int(round(x1 - x0))); h = max(1, int(round(y1 - y0)))
    im = im.resize((w, h), Image.LANCZOS)
    canvas.paste(im, (int(round(x0)), int(round(y0))))
d = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype('arial.ttf', max(12, int(1.2 / a.mpp)))
except Exception:
    font = ImageFont.load_default()
if a.grid:
    g = a.grid
    import numpy as np
    xs = math.floor((bx[0] - ox) / g) * g
    while xs + ox <= bx[2]:
        X = px(xs + ox, 0)[0]
        d.line([(X, 0), (X, H)], fill=(255, 255, 255), width=1)
        d.text((X + 2, 2), f'{xs:+.0f}', fill=(255, 255, 0), font=font)
        xs += g
    ys = math.floor((bx[1] - oy) / g) * g
    while ys + oy <= bx[3]:
        Y = px(0, ys + oy)[1]
        d.line([(0, Y), (W, Y)], fill=(255, 255, 255), width=1)
        d.text((2, Y + 2), f'{ys:+.0f}', fill=(255, 255, 0), font=font)
        ys += g
for rp in a.ring:
    r = json.loads(Path(rp).read_text())
    rings = r if isinstance(r, list) else [r]
    for rr in rings:
        pts = rr['pts']
        if rr.get('local', True):
            pts = [(p[0] + ox, p[1] + oy) for p in pts]
        P = [px(*p) for p in pts]
        col = tuple(rr.get('color', [255, 30, 30]))
        if rr.get('closed', True):
            P = P + [P[0]]
        d.line(P, fill=col, width=rr.get('width', 2))
        if rr.get('labels', False):
            for i in range(len(pts)):
                d.text(P[i], str(i), fill=(255, 255, 0), font=font)
        if rr.get('name'):
            d.text(P[0], rr['name'], fill=col, font=font)
# north arrow
d.text((W - 40, 10), 'N^', fill=(255, 255, 255), font=font)
canvas.save(a.out, quality=88)
print('saved', a.out, W, H)
