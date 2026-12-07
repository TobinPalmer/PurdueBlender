"""Side-by-side sheet: rows of (A | B) images, downscaled. Usage: python sheet2.py out.jpg width A1 B1 [A2 B2 ...]"""
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; W = int(sys.argv[2]); ps = sys.argv[3:]
rows = []
for i in range(0, len(ps), 2):
    ims = []
    for p in ps[i:i + 2]:
        im = Image.open(p).convert("RGB"); h = int(im.height * (W / 2) / im.width)
        ims.append(im.resize((W // 2, h)))
    h = max(im.height for im in ims); row = Image.new("RGB", (W, h + 14), "white"); d = ImageDraw.Draw(row)
    for k, im in enumerate(ims):
        row.paste(im, (k * W // 2, 14)); d.text((k * W // 2 + 3, 1), ps[i + k].replace("\\", "/").split("/")[-1][:60], fill="black")
    rows.append(row)
H = sum(r.height for r in rows); sh = Image.new("RGB", (W, H), "white"); y = 0
for r in rows:
    sh.paste(r, (0, y)); y += r.height
sh.save(out, quality=85); print("sheet", out, sh.size)
