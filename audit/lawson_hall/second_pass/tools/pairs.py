# Side-by-side comparison rows (reference | render), each pair scaled to a common row height.
# python pairs.py <out.jpg> <row_height> <ref1> <render1> [<ref2> <render2> ...]
import sys, os
from PIL import Image, ImageDraw

out, rh = sys.argv[1], int(sys.argv[2]); files = sys.argv[3:]
rows = []
for i in range(0, len(files) - 1, 2):
    pair = []
    for p in files[i:i + 2]:
        im = Image.open(p).convert("RGB"); w = int(im.width * rh / im.height)
        pair.append((os.path.basename(p), im.resize((w, rh), Image.LANCZOS)))
    rows.append(pair)
W = max(sum(im.width for _, im in r) + 8 for r in rows)
sheet = Image.new("RGB", (W, len(rows) * (rh + 18)), (255, 255, 255)); d = ImageDraw.Draw(sheet)
for k, r in enumerate(rows):
    x = 0; y = k * (rh + 18)
    for n, im in r:
        sheet.paste(im, (x, y + 18)); d.text((x + 4, y + 3), n, fill=(0, 0, 0)); x += im.width + 8
sheet.save(out, quality=86)
print("pairs", out, sheet.size)
