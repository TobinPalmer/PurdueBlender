"""Stem-width / cap-height ratio of dark letters in an image region.
usage: python stem_measure.py <image> <x0> <y0> <x1> <y1> [thresh]
Finds the letter band (rows with dark pixels), then on scanlines at 35/50/65 % of the
band height measures dark run lengths; prints cap height, run lengths and ratios."""
import sys
import numpy as np
from PIL import Image

img, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
th = float(sys.argv[6]) if len(sys.argv) > 6 else 0.30
a = np.asarray(Image.open(img).convert('L'), dtype=float)[y0:y1, x0:x1] / 255.0
dark = a < th
rows = np.where(dark.sum(1) > 0.02 * dark.shape[1])[0]
top, bot = rows.min(), rows.max()
cap = bot - top + 1
print('band rows %d..%d cap %d px (region %dx%d)' % (top + y0, bot + y0, cap, a.shape[1], a.shape[0]))
for f in (0.35, 0.50, 0.65):
    r = int(top + f * cap)
    line = dark[r]
    runs, start = [], None
    for i, v in enumerate(line):
        if v and start is None:
            start = i
        if not v and start is not None:
            runs.append((start + x0, i - start))
            start = None
    if start is not None:
        runs.append((start + x0, len(line) - start))
    lens = [L for _, L in runs if L >= 2]
    print('f=%.2f y=%d runs=%s' % (f, r + y0, [(s, L) for s, L in runs if L >= 2]))
    if lens:
        print('   median run %.1f px -> ratio %.3f; min %d max %d' % (np.median(lens), np.median(lens) / cap, min(lens), max(lens)))
