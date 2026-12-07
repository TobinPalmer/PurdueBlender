"""Contact sheet: python contact_sheet.py <out.jpg> <cols> <cell_w> <img1> [<img2> ...]  (labels = file stems)
Use NAME=path to override a label. Output JPEG q88, width = cols*cell_w (keep <= 1600)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(sys.argv[1])
cols = int(sys.argv[2])
cw = int(sys.argv[3])
items = []
for a in sys.argv[4:]:
    if "=" in a and not Path(a).exists():
        lab, p = a.split("=", 1)
    else:
        lab, p = Path(a).stem, a
    items.append((lab, Path(p)))
thumbs = []
for lab, p in items:
    im = Image.open(p).convert("RGB")
    h = int(im.height * cw / im.width)
    thumbs.append((lab, im.resize((cw, h), Image.LANCZOS)))
rows = (len(thumbs) + cols - 1) // cols
ch = max(t.height for _, t in thumbs)
sheet = Image.new("RGB", (cols * cw, rows * (ch + 18)), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, (lab, t) in enumerate(thumbs):
    x = (i % cols) * cw
    y = (i // cols) * (ch + 18)
    sheet.paste(t, (x, y + 18))
    d.text((x + 4, y + 3), lab, fill=(0, 0, 0))
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out, quality=88)
print(out, sheet.size)
