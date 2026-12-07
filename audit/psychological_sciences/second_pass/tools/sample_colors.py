"""Median sRGB / linear colour of hand-picked patches in the EVENTS-PSYC-2022 photo (reference only).

Usage: python sample_colors.py <photo.jpg> <out.json>
Patches are (x0, y0, x1, y1) pixel boxes on the 750x563 image, chosen clear of trees, glass and shadow.
"""
import json
import sys

from PIL import Image

PATCHES = {
    'precast_top_mid': (300, 62, 370, 112),
    'precast_top_right': (560, 70, 620, 112),
    'precast_between_rows': (300, 200, 370, 262),
    'precast_lower_right': (590, 345, 640, 405),
    'brick_ne_strip_east': (724, 70, 748, 400),
    'brick_f1_right': (676, 430, 698, 470),
}


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def median(v):
    v = sorted(v)
    return v[len(v) // 2]


im = Image.open(sys.argv[1]).convert('RGB')
out = {'image': sys.argv[1], 'size': im.size, 'patches': {}}
for k, (x0, y0, x1, y1) in PATCHES.items():
    px = list(im.crop((x0, y0, x1, y1)).getdata())
    s = [median([p[c] for p in px]) for c in range(3)]
    li = [round(lin(c), 4) for c in s]
    out['patches'][k] = {'box': [x0, y0, x1, y1], 'srgb_median': s, 'linear': li,
                         'ratio_g_b_to_r': [round(li[1] / li[0], 3), round(li[2] / li[0], 3)]}
    print(k, s, li, out['patches'][k]['ratio_g_b_to_r'])
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
print('SAMPLE_OK', len(PATCHES))
