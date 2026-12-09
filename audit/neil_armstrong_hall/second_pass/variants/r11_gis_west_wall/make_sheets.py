"""Side-by-side sheets: main r11 (renders_main/) vs GIS variant (renders/), same cameras (cams_variant.json).

python make_sheets.py   (run from anywhere; writes comparisons/*.jpg)
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "comparisons")
os.makedirs(OUT, exist_ok=True)
cams = [c["name"] for c in json.load(open(os.path.join(HERE, "cams_variant.json")))]
try:
    font = ImageFont.truetype("arial.ttf", 20)
except OSError:
    font = ImageFont.load_default()
H = 520
for n in cams:
    a, b = os.path.join(HERE, "renders_main", n + ".png"), os.path.join(HERE, "renders", n + ".png")
    if not (os.path.exists(a) and os.path.exists(b)):
        print("SKIP", n)
        continue
    ims = []
    for p in (a, b):
        im = Image.open(p).convert("RGB")
        ims.append(im.resize((int(im.width * H / im.height), H)))
    W = sum(i.width for i in ims) + 8
    sheet = Image.new("RGB", (W, H + 30), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    x = 0
    for im, lab in zip(ims, ("main r11 (user's 45-degree west wall)", "variant r11_gis (GIS-aligned west wall)")):
        sheet.paste(im, (x, 30))
        d.text((x + 6, 4), "%s - %s" % (lab, n), fill=(255, 230, 120), font=font)
        x += im.width + 8
    f = os.path.join(OUT, "cmp_%s.jpg" % n)
    sheet.save(f, quality=86)
    print("SHEET", f, os.path.getsize(f))
