"""Camera fits for the 2007 aerial obliques of PSYC (research lead's crops in
audit/psychological_sciences/second_pass/sources/), for matched views in render_matched.py.

Step 'crops': gridded zooms (10 px grid, labels every 50 px, crop-pixel coordinates) of chosen regions, for reading
known building points by hand -> <cache>/research/aerial_fit/.
Step 'solve': least-squares pinhole camera per image (principal point at the crop centre, no distortion, roll fitted)
from hand-read pixels of known model points (GIS ring corners, LiDAR heights, measured window rows); prints the
Blender camera (loc, target, lens for a 36 mm sensor width, roll) and per-point residuals ->
audit/psychological_sciences/second_pass/research/aerial_cam_fits.json.
The fitted cameras are ESTIMATES (hand-read pixels +-3 px on 2x-3.5x upscaled crops).
Usage: python fit_aerial_cams.py crops|solve
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(__file__).resolve().parents[4]
SRC = WC / 'audit/psychological_sciences/second_pass/sources'
RES = WC / 'audit/psychological_sciences/second_pass/research'
CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences')
OUT = CACHE / 'research' / 'aerial_fit'

IMAGES = {
    'EARCH-2618': 'EARCH-2618_2007_psyc_sw2_crop_x3p5.jpg',
    'EARCH-2621': 'EARCH-2621_psyc_ne_crop_x2.jpg',
    'EARCH-2617': 'EARCH-2617_psyc_south_courtyard_crop_x3.jpg',
}
REGIONS = {
    'EARCH-2618': [((820, 440, 1040, 660), 3), ((150, 420, 430, 660), 3), ((380, 520, 860, 660), 2)],
    'EARCH-2621': [((500, 380, 960, 680), 2), ((640, 180, 1040, 480), 2), ((1000, 120, 1440, 360), 2)],
    'EARCH-2617': [],
}


def grid_crop(im, box, name, z):
    x0, y0, x1, y1 = box
    c = im.crop(box).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for x in range(x0 - x0 % 10, x1 + 1, 10):
        if x < x0:
            continue
        X = (x - x0) * z
        d.line([(X, 0), (X, c.height)], fill=(255, 0, 255) if x % 50 == 0 else (0, 200, 255), width=1)
        if x % 50 == 0:
            d.text((X + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(y0 - y0 % 10, y1 + 1, 10):
        if y < y0:
            continue
        Y = (y - y0) * z
        d.line([(0, Y), (c.width, Y)], fill=(255, 0, 255) if y % 50 == 0 else (0, 200, 255), width=1)
        if y % 50 == 0:
            d.text((2, Y + 2), str(y), fill=(255, 255, 0))
    c.save(OUT / name, quality=90)


def crops():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, fn in IMAGES.items():
        im = Image.open(SRC / fn).convert('RGB')
        print(key, fn, im.size)
        for k, (box, z) in enumerate(REGIONS.get(key, [])):
            nm = f'{key}_g{k}_{box[0]}_{box[1]}_{box[2]}_{box[3]}.jpg'
            grid_crop(im, box, nm, z)
            print('  wrote', nm)
    print('CROPS_OK')


if __name__ == '__main__':
    {'crops': crops}[sys.argv[1]]()
