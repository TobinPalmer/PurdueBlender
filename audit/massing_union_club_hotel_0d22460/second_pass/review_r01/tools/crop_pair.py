"""Zoomed reference|render pair for one region of a matched view.

python crop_pair.py <ref.jpg> <render.png> x0 y0 x1 y1 <out.jpg> [width]
Region is in reference pixels; the render (same aspect, any size) is scaled
to the reference size first.  Output is a stacked pair (ref on top) with a
10-px grid tick ruler every 100 ref px along the top edge of each panel.
"""
import sys

from PIL import Image, ImageDraw

ref_p, ren_p = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
out = sys.argv[7]
width = int(sys.argv[8]) if len(sys.argv) > 8 else 1800
ref = Image.open(ref_p).convert('RGB')
ren = Image.open(ren_p).convert('RGB').resize(ref.size, Image.LANCZOS)
a = ref.crop((x0, y0, x1, y1))
b = ren.crop((x0, y0, x1, y1))
s = width / float(a.width)
size = (width, int(a.height * s))
a = a.resize(size, Image.LANCZOS)
b = b.resize(size, Image.LANCZOS)
sheet = Image.new('RGB', (width, size[1] * 2 + 6), (255, 255, 255))
sheet.paste(a, (0, 0))
sheet.paste(b, (0, size[1] + 6))
d = ImageDraw.Draw(sheet)
for top in (0, size[1] + 6):
    for xr in range((x0 // 50 + 1) * 50, x1, 50):
        u = int((xr - x0) * s)
        ln = 14 if xr % 100 == 0 else 7
        d.line([(u, top), (u, top + ln)], fill=(255, 255, 0), width=2)
        if xr % 100 == 0:
            d.text((u + 2, top + 2), str(xr), fill=(255, 255, 0))
sheet.save(out, quality=88)
print('wrote', out, sheet.size)
