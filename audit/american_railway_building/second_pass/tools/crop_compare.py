# Side-by-side crop comparison: reference | render | render edges over reference (same crop box).
# usage: python crop_compare.py <ref.jpg> <render.png> <out.jpg> x0,y0,x1,y1 [zoom] [label]
#   the box is in reference pixels; the render is resized to the reference size first.
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ref_p, ren_p, out_p, box = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
label = sys.argv[6] if len(sys.argv) > 6 else ""
ref = Image.open(ref_p).convert("RGB")
ren = Image.open(ren_p).convert("RGB").resize(ref.size, Image.LANCZOS)
x0, y0, x1, y1 = [int(float(v)) for v in box.split(",")]
rc, nc = ref.crop((x0, y0, x1, y1)), ren.crop((x0, y0, x1, y1))
g = nc.convert("L").filter(ImageFilter.FIND_EDGES)
mask = g.point(lambda v: 255 if v > 38 else 0)
red = Image.new("RGB", rc.size, (255, 0, 0))
ov = rc.copy()
ov.paste(red, (0, 0), mask)
w, h = rc.size
W2, H2 = int(w * zoom), int(h * zoom)
sheet = Image.new("RGB", (3 * W2 + 20, H2 + 24), (255, 255, 255))
for k, (im, t) in enumerate(((rc, "reference"), (nc, "render"), (ov, "render edges on reference"))):
    sheet.paste(im.resize((W2, H2), Image.LANCZOS), (k * (W2 + 10), 24))
    ImageDraw.Draw(sheet).text((k * (W2 + 10) + 4, 5), (label + " " if label else "") + t, fill=(0, 0, 0))
sheet.save(out_p, quality=88)
print("wrote", out_p, sheet.size)
