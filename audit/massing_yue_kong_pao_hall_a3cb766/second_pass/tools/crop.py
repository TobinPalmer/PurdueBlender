"""crop.py <in> <out> <l> <t> <r> <b> [max_w]
Coordinates as fractions (0..1) of the image size if all <= 1, else pixels.
Prints the source size and the crop box in pixels."""
import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
l, t, r, b = [float(a) for a in sys.argv[3:7]]
max_w = int(sys.argv[7]) if len(sys.argv) > 7 else 1600
im = Image.open(src).convert('RGB')
W, H = im.size
if max(l, t, r, b) <= 1.0:
    l, r = l * W, r * W
    t, b = t * H, b * H
box = tuple(int(round(v)) for v in (l, t, r, b))
c = im.crop(box)
if c.width > max_w:
    c = c.resize((max_w, int(c.height * max_w / c.width)), Image.LANCZOS)
c.save(out, quality=90)
print('src', W, H, 'box', box, 'out', c.size)
