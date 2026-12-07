"""Side-by-side comparison sheets (JPEG).
usage: python compare_sheet.py <out.jpg> <height> <label1>=<img1> <label2>=<img2> [...]
Each image is scaled to <height> px tall, placed left to right with a label bar on top.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

out, H = Path(sys.argv[1]), int(sys.argv[2])
items = []
for arg in sys.argv[3:]:
    label, path = arg.split("=", 1)
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w = int(round(im.width * H / im.height))
    items.append((label, im.resize((w, H), Image.LANCZOS)))
bar = 34
W = sum(im.width for _, im in items) + 10 * (len(items) - 1)
sheet = Image.new("RGB", (W, H + bar), (255, 255, 255))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("arial.ttf", 20)
except Exception:
    font = ImageFont.load_default()
x = 0
for label, im in items:
    sheet.paste(im, (x, bar))
    d.text((x + 6, 6), label, fill=(0, 0, 0), font=font)
    x += im.width + 10
out.parent.mkdir(parents=True, exist_ok=True)
if sheet.width > 2048:
    k = 2048 / sheet.width
    sheet = sheet.resize((2048, int(sheet.height * k)), Image.LANCZOS)
sheet.save(out, quality=88)
print("wrote", out, sheet.size)
