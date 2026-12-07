"""Contact sheet: python make_sheet.py <out.jpg> <max_width> <cols> <img1> [img2 ...] (globs allowed).

Labels each tile with its file stem. Output JPEG q=88, width <= max_width.
"""
import glob
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, maxw, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = []
for a in sys.argv[4:]:
    g = sorted(glob.glob(a))
    files += g if g else [a]
files = [f for f in files if Path(f).is_file()]
if not files:
    raise SystemExit('no images')
tw = maxw // cols
tiles = []
for f in files:
    im = Image.open(f).convert('RGB')
    im = im.resize((tw, max(1, round(im.height * tw / im.width))), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, tw, 14], fill=(0, 0, 0))
    d.text((3, 1), Path(f).stem[:60], fill=(255, 255, 255))
    tiles.append(im)
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
H = sum(max(t.height for t in r) for r in rows)
sheet = Image.new('RGB', (tw * cols, H), (40, 40, 40))
y = 0
for r in rows:
    for c, t in enumerate(r):
        sheet.paste(t, (c * tw, y))
    y += max(t.height for t in r)
Path(out).parent.mkdir(parents=True, exist_ok=True)
sheet.save(out, quality=88)
print('SHEET', out, sheet.size, len(files))
