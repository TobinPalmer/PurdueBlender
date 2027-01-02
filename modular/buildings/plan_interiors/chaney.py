"""Chaney-Hale Hall of Science from Ennead's colour-coded floor plans. python3 chaney.py out.json
Rooms are colour fills, so walls = borders between fills; thin darker lines inside a room = benches."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from planlib import Scene
from raster import cells, merge
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/chaney_hale_hall_of_science_chas/references/')
E1, E2 = (0.645, -0.764), (0.764, 0.645)                  # plan right / plan up in world metres
A0, A1, B0, B1 = -226.3, -162.0, -65.5, -13.0             # footprint extent in that frame
ENV = [(-226.0, -65.2), (-190.5, -65.2), (-190.5, -32.4), (-162.3, -32.4), (-162.3, -13.3), (-226.0, -13.3)]
PAL = np.array([(255,255,255),(232,228,212),(240,95,80),(238,55,38),(255,210,90),(248,182,28),(172,210,105),
                (155,152,145),(222,224,226),(92,180,170),(30,125,160),(232,155,102)], float)
def load(n): return np.array(Image.open(R + f'chaney-hale_level_{n}_plan.jpg').convert('RGB'), float)
def bbox(a):
    m = (a.sum(2) < 720); m[:160] = False
    lab, _ = ndimage.label(ndimage.binary_closing(m, np.ones((5, 5))))
    s = max(ndimage.find_objects(lab), key=lambda s: (s[0].stop - s[0].start) * (s[1].stop - s[1].start))
    return s[1].start, s[1].stop, s[0].start, s[0].stop
U0, U1, V0, V1 = bbox(load(2))
def ab(u, v): return (A0 + (u - U0) / (U1 - U0) * (A1 - A0), B1 - (v - V0) / (V1 - V0) * (B1 - B0))
def box(u0, v0, u1, v1):
    p, q = ab(u0, v0), ab(u1, v1); return (p[0], q[1], q[0], p[1])
def within(k, r):
    x, y = (k[0] + .5) * .1, (k[1] + .5) * .1
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]
sc = Scene()
STAIRS = [box(1041, 355, 1085, 446), box(616, 1060, 776, 1143)]
LIFT = box(574, 645, 668, 702)
Z = {0: -4.0, 1: 0.05, 2: 4.0, 3: 8.0, 4: 12.0}
for n, z in Z.items():
    a = load(n)
    lum = a @ [.3, .59, .11]
    smooth = ndimage.median_filter(a, size=(7, 7, 1))
    cls = ((smooth[..., None, :] - PAL) ** 2).sum(3).argmin(2)
    wall = (ndimage.maximum_filter(cls, 3) != ndimage.minimum_filter(cls, 3)) | (a.max(2) < 110)
    dark = (smooth @ [.3, .59, .11] - lum > 18) & ~ndimage.binary_dilation(wall, iterations=5) & ~np.isin(cls, [0, 1])
    for m in (wall, dark):
        m[:160] = False
        lab, _ = ndimage.label(m, np.ones((3, 3)))
        keep = np.array([False] + [max(s[0].stop - s[0].start, s[1].stop - s[1].start) >= 14 for s in ndimage.find_objects(lab)])
        m[:] = keep[lab]
    skip = STAIRS + [LIFT]
    for m, h, mat, grp in ((wall, 3.6, 'wall', 'Walls'), (dark, 0.9, 'desk', 'Benches')):
        cs = {k for k in cells(m, ab, ENV) if not any(within(k, r) for r in skip)}
        for r in merge(cs): sc.rect(*r, z, z + h, mat, f'CHAS_Plan_L{n}_{grp}')
    sc.slab(ENV, [], z - 0.2, z, 'slab', f'CHAS_Plan_L{n}_Slab')
    if n == 0:
        for p, q in zip(ENV, ENV[1:] + ENV[:1]): sc.wall(p, q, z, -0.2, 'core', 0.3, 'CHAS_Plan_L0_Perimeter')
for r in STAIRS:
    for n in range(4):
        sc.switchback(r, 'x' if r[2] - r[0] > r[3] - r[1] else 'y', True, Z[n], Z[n + 1], f'CHAS_Plan_Stair_L{n}')
sc.elevator(LIFT, list(Z.values()), -4.0, 15.6, 'N', 'CHAS_Plan_Elevators')
w = lambda p: [round(p[0] * E1[0] + p[1] * E2[0], 3), round(p[0] * E1[1] + p[1] * E2[1], 3)]
for b in sc.boxes: b['a'], b['b'] = w(b['a']), w(b['b'])
for p in sc.polys: p['outer'] = [w(q) for q in p['outer']]
sc.dump(sys.argv[1], delete=r'CHAS_Plan_')
print('plan bbox', U0, U1, V0, V1)
