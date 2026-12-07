# Grid crops for reading pixel coordinates off a reference photo (plain Python + PIL).
# usage: python grid_crops.py <src.jpg> <out_prefix> x0,y0,x1,y1[,scale[,step]] [...]
# Coordinates are in ORIGINAL image pixels; labels show original pixel coordinates.
import sys
from PIL import Image, ImageDraw, ImageFont

src, prefix = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
print("source size", im.size)
try:
    font = ImageFont.truetype("arial.ttf", 14)
except Exception:
    font = ImageFont.load_default()
for k, spec in enumerate(sys.argv[3:]):
    v = [float(t) for t in spec.split(",")]
    x0, y0, x1, y1 = [int(t) for t in v[:4]]
    sc = v[4] if len(v) > 4 else 1.6
    step = int(v[5]) if len(v) > 5 else 25
    cr = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS)
    pad = 34
    out = Image.new("RGB", (cr.width + pad, cr.height + pad), (255, 255, 255))
    out.paste(cr, (pad, pad))
    d = ImageDraw.Draw(out, "RGBA")
    gx = (x0 // step + 1) * step
    while gx < x1:
        X = pad + (gx - x0) * sc
        major = gx % (step * 2) == 0
        d.line([(X, pad), (X, out.height)], fill=(0, 255, 255, 150 if major else 70), width=1)
        if major:
            d.text((X - 12, 2), str(gx), fill=(0, 0, 0), font=font)
        gx += step
    gy = (y0 // step + 1) * step
    while gy < y1:
        Y = pad + (gy - y0) * sc
        major = gy % (step * 2) == 0
        d.line([(pad, Y), (out.width, Y)], fill=(255, 255, 0, 150 if major else 70), width=1)
        if major:
            d.text((1, Y - 8), str(gy), fill=(0, 0, 0), font=font)
        gy += step
    p = "%s_%d.jpg" % (prefix, k)
    out.save(p, quality=85)
    print("wrote", p, out.size)
