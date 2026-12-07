"""Print LiDAR DSM profiles and save a labelled height map (Stewart Center roof design aid).

DSM: cache/stewart_center/lidar2017_zoom_dsm.npy (or cache/lidar2017_zoom_dsm.npy), x0=-82, y1=58, cell 0.5 m,
rows go south from y1, cols go east from x0. Heights are metres above local z=0.
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center'
cands = [os.path.join(CACHE, 'lidar2017_zoom_dsm.npy'), os.path.join(CACHE, '..', 'lidar2017_zoom_dsm.npy')]
path = next(p for p in cands if os.path.exists(p))
D = np.load(path)
X0, Y1, C = -82.0, 58.0, 0.5
H, W = D.shape
print('dsm', path, D.shape, 'nan', int(np.isnan(D).sum()))


def h(x, y, r=1):
    c = int((x - X0) / C); rr = int((Y1 - y) / C)
    win = D[max(0, rr - r):rr + r + 1, max(0, c - r):c + r + 1]
    return float(np.nanmedian(win)) if win.size else float('nan')


def prof(label, axis, fixed, a, b, step=1.0):
    vals = []
    t = a
    while t <= b + 1e-6:
        vals.append(h(fixed, t) if axis == 'y' else h(t, fixed))
        t += step
    print(f'{label}: {axis} {a}..{b} step {step}')
    print('  ' + ' '.join(f'{v:4.1f}' for v in vals))


P = [
    ('X=-50 (main S edge over Fowler)', 'y', -50, -40, -16),
    ('X=-55 (main W hip)', 'y', -55, -40, 10),
    ('X=-30', 'y', -30, -52, 44),
    ('X=0', 'y', 0, -52, 24),
    ('X=20 (NE wing W)', 'y', 20, -52, 36),
    ('X=30', 'y', 30, -52, 38),
    ('X=44 (NE wing E)', 'y', 44, -50, 34),
    ('X=56', 'y', 56, -50, -16),
    ('Y=-10', 'x', -10, -76, 54),
    ('Y=0', 'x', 0, -76, 54),
    ('Y=10', 'x', 10, -76, 54),
    ('Y=22', 'x', 22, -76, 54),
    ('Y=34', 'x', 34, -76, 54),
    ('Y=-24', 'x', -24, -72, 62),
    ('Y=-40', 'x', -40, -72, 66),
    ('Y=-47.5', 'x', -47.5, -72, 62),
]
for p in P:
    prof(*p)

# labelled height map, 4 px per cell
S = 4
img = np.clip(np.nan_to_num(D, nan=0.0) / 24.0, 0, 1)
# colour ramp: 0 black -> 5 blue -> 9.5 green -> 13 yellow -> 16 orange -> 24 white
stops = [(0.0, (0, 0, 0)), (5 / 24, (40, 60, 200)), (9.5 / 24, (40, 170, 60)), (13 / 24, (230, 220, 40)),
         (16 / 24, (240, 120, 30)), (20 / 24, (200, 40, 40)), (1.0, (255, 255, 255))]
rgb = np.zeros(D.shape + (3,), dtype=np.float32)
for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
    m = (img >= a) & (img <= b)
    t = ((img - a) / max(b - a, 1e-6))[m]
    for k in range(3):
        rgb[..., k][m] = ca[k] + (cb[k] - ca[k]) * t
im = Image.fromarray(rgb.astype(np.uint8)).resize((W * S, H * S), Image.NEAREST)
dr = ImageDraw.Draw(im)
for gx in range(-80, 81, 10):
    px = (gx - X0) / C * S
    dr.line([(px, 0), (px, H * S)], fill=(255, 255, 255) if gx == 0 else (120, 120, 120), width=1)
    dr.text((px + 2, 2), str(gx), fill=(255, 255, 255))
for gy in range(-60, 51, 10):
    py = (Y1 - gy) / C * S
    dr.line([(0, py), (W * S, py)], fill=(255, 255, 255) if gy == 0 else (120, 120, 120), width=1)
    dr.text((2, py + 2), str(gy), fill=(255, 255, 255))
out = os.path.join(CACHE, 'tmp_lidar_hmap_labelled.png')
im.save(out)
print('saved', out, im.size)
