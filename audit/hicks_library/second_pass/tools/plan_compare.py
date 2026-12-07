"""Plan comparison: orthophoto (+-30 m mosaic, north up) | ortho top render of the same extent | 50 % blend.

python plan_compare.py AERIAL_RAW.jpg PLAN_RENDER.jpg OUT.jpg [--label TEXT] [--panel 533]
The render must come from match_render.py view 'plan' (ortho_scale 60 m centred on the local origin).
A 10 m grid (local frame) is drawn on all panels.
"""
import argparse
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('aerial'); ap.add_argument('render'); ap.add_argument('out')
ap.add_argument('--label', default='')
ap.add_argument('--panel', type=int, default=533)
a = ap.parse_args()
P = a.panel
ia = Image.open(a.aerial).convert('RGB').resize((P, P), Image.LANCZOS)
ir = Image.open(a.render).convert('RGB').resize((P, P), Image.LANCZOS)
ib = Image.blend(ia, ir, 0.5)
sheet = Image.new('RGB', (3 * P, P + 18), (15, 15, 15))
for k, (im, cap) in enumerate(((ia, 'Esri/IndianaMap orthophoto 2023-02-11 (z20, +-30 m)'),
                               (ir, 'model: ortho top render, same extent'), (ib, '50% blend'))):
    d = ImageDraw.Draw(im)
    for g in range(-20, 30, 10):
        p = (g + 30) / 60.0 * P
        d.line([(p, 0), (p, P)], fill=(0, 160, 255) if g else (0, 255, 0), width=1)
        d.line([(0, P - p), (P, P - p)], fill=(0, 160, 255) if g else (0, 255, 0), width=1)
    sheet.paste(im, (k * P, 18))
    ImageDraw.Draw(sheet).text((k * P + 4, 3), cap, fill=(255, 255, 0))
if a.label:
    ImageDraw.Draw(sheet).text((3 * P - 8 * len(a.label) - 6, 3), a.label, fill=(255, 255, 255))
sheet.save(a.out, quality=88)
print('PLAN_COMPARE wrote', a.out, sheet.size)
