"""Grid overlay and zooms of the PHYS23_NE photo, to read pixel coordinates for the camera fit.

python photo_grid.py <photo> <out_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

src = Image.open(sys.argv[1]).convert("RGB")
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
W, H = src.size
S = 2
g = src.resize((W * S, H * S), Image.LANCZOS)
d = ImageDraw.Draw(g)
for x in range(0, W, 25):
    col = (255, 255, 0) if x % 50 == 0 else (0, 255, 255)
    d.line([(x * S, 0), (x * S, H * S)], fill=col, width=1)
    if x % 50 == 0:
        d.text((x * S + 2, 2), str(x), fill=(255, 255, 0))
        d.text((x * S + 2, H * S - 12), str(x), fill=(255, 255, 0))
for y in range(0, H, 25):
    col = (255, 255, 0) if y % 50 == 0 else (0, 255, 255)
    d.line([(0, y * S), (W * S, y * S)], fill=col, width=1)
    if y % 50 == 0:
        d.text((2, y * S + 2), str(y), fill=(255, 255, 0))
        d.text((W * S - 26, y * S + 2), str(y), fill=(255, 255, 0))
g.save(out / "phys_grid.jpg", quality=88)


def zoom(box, k, name):
    c = src.crop(box)
    c = ImageEnhance.Brightness(c).enhance(1.8)
    c = ImageEnhance.Contrast(c).enhance(1.3)
    c = c.resize(((box[2] - box[0]) * k, (box[3] - box[1]) * k), Image.LANCZOS)
    dd = ImageDraw.Draw(c)
    for x in range(box[0] - box[0] % 10 + 10, box[2], 10):
        if x % 50 == 0:
            dd.line([((x - box[0]) * k, 0), ((x - box[0]) * k, 8)], fill=(255, 255, 0), width=2)
            dd.text(((x - box[0]) * k + 2, 10), str(x), fill=(255, 255, 0))
        else:
            dd.line([((x - box[0]) * k, 0), ((x - box[0]) * k, 5)], fill=(0, 255, 255), width=1)
    for y in range(box[1] - box[1] % 10 + 10, box[3], 10):
        if y % 50 == 0:
            dd.line([(0, (y - box[1]) * k), (8, (y - box[1]) * k)], fill=(255, 255, 0), width=2)
            dd.text((10, (y - box[1]) * k + 2), str(y), fill=(255, 255, 0))
        else:
            dd.line([(0, (y - box[1]) * k), (5, (y - box[1]) * k)], fill=(0, 255, 255), width=1)
    c.save(out / name, quality=88)


zoom((95, 160, 290, 290), 5, "phys_zoom_east.jpg")
zoom((395, 165, 600, 285), 5, "phys_zoom_north.jpg")
print("ok", W, H)
