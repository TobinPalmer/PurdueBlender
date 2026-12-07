"""Sample P1 colours (brick, stone, frames) and write zoomed crops of the P1 ground row and SW low-zone screen.
usage: python p1_sample.py <P1.jpg> <out_dir>"""
import json
import sys
from pathlib import Path

from PIL import Image
import numpy as np

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(float)


def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


regions = {
    # (x0, y0, x1, y1) in P1 px; brick areas between openings, coping, base, top window frames
    "brick_between_top_groups": (196, 40, 210, 70),
    "brick_left_pier": (106, 60, 125, 150),
    "brick_right_pier": (365, 60, 386, 150),
    "brick_mid_band": (130, 145, 380, 160),
    "coping": (110, 22, 380, 26),
    "base_course": (130, 192, 380, 196),
    "middle_panel_recess": (130, 95, 145, 135),
}
res = {}
for k, (x0, y0, x1, y1) in regions.items():
    px = a[y0:y1, x0:x1].reshape(-1, 3)
    med = np.median(px, axis=0)
    res[k] = {"srgb_median": [round(float(v), 1) for v in med],
              "linear_median": [round(float(v), 4) for v in lin(med)],
              "box": [x0, y0, x1, y1]}
(out / "p1_colour_samples.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=1))


def zoom(box, scale, name):
    c = im.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.save(out / name, quality=90)


zoom((100, 150, 400, 205), 4, "p1_zoom_ground_row.jpg")
zoom((370, 130, 478, 210), 5, "p1_zoom_sw_low_zone.jpg")
zoom((100, 15, 400, 60), 4, "p1_zoom_top_row.jpg")
print("ok")
