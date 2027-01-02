"""ABE from Purdue's 2026 emergency-plan floor images (B, 1, 2, 3). python3 abe.py out.json"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from planlib import Scene, inpoly
from raster import cells, merge
from sheetfloors import within, stairs
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/agricultural_and_biological_engineering_abe/references/Agricultural_and_Biological_Engineering_floor_plan_undated_0')
# floor-1 image px -> model: building outline u 117..798, v 15..522 onto the exterior shell
SX, SY = 69.6 / 681, 54.2 / 507
def model(u, v): return (-35.9 + (u - 117) * SX, 26.9 - (v - 15) * SY)
OFF = {'1': (0, 0), '2': (75, -15), '3': (47, -12), 'B': (120, 77)}   # registered on the restroom core
IMG = {'B': '1', '1': '2', '2': '3', '3': '4'}
def ink(n):
    a = np.array(Image.open(R + IMG[n] + '.png').convert('RGB'))[:, :, 0] < 150
    lab, _ = ndimage.label(a, np.ones((3, 3)))
    keep = [False]
    for s in ndimage.find_objects(lab):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        keep.append(max(h, w) >= 14 and not (h <= 11 and w <= 45))
    m = np.array(keep)[lab]
    # title block and north arrow sit right of / below the plan
    if n == 'B': m[:, 660:] = False
    else: m[:, 822 - OFF[n][0]:] = False
    ax, ay = {'B': (45, 243), '1': (790, 362), '2': (65, 787), '3': (775, 788)}[n]
    x, y = px(ax, ay, *{'B': (0, 0), '1': (1, 0), '2': (0, 1), '3': (1, 1)}[n])
    m[max(0, int(y) - 40):int(y) + 40, max(0, int(x) - 30):int(x) + 30] = False   # north arrow
    return m
def px(x, y, col, row): return (x / 0.722 - col * 950, y / 0.722 - row * 580)   # preview coords -> image px
def rect(x0, y0, x1, y1):
    a, b = model(*px(x0, y0, 1, 0)), model(*px(x1, y1, 1, 0))
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
STAIRS = [rect(818, 55, 841, 90), rect(905, 243, 926, 281), rect(1090, 231, 1129, 250)]
ENV = [(-36.0, -27.4), (33.7, -27.4), (33.7, 27.0), (-36.0, 27.0)]
Z = {'B': -4.0, '1': 0.1, '2': 3.9, '3': 7.7}
sc = Scene()
for n, z in Z.items():
    du, dv = OFF[n]
    cs = cells(ink(n), lambda u, v: model(u + du, v + dv), ENV)
    cs = {k for k in cs if not any(within(k, r) for r in STAIRS)}
    for r in merge(cs): sc.rect(*r, z, z + 3.5, 'wall', f'ABE_Plan_L{n}_Walls')
    if cs:
        xs = [k[0] for k in cs]; ys = [k[1] for k in cs]
        area = {(i, j) for i in range(min(xs), max(xs) + 1) for j in range(min(ys), max(ys) + 1)}
        # slab: fill each grid row between its outermost walls
        rows = {}
        for i, j in cs: rows.setdefault(j, []).append(i)
        area = {(i, j) for j, v in rows.items() for i in range(min(v), max(v) + 1)}
        if n != 'B': area = {k for k in area if not any(within(k, r) for r in STAIRS)}
        for r in merge(area): sc.rect(*r, z - 0.2, z, 'slab', f'ABE_Plan_L{n}_Slab')
for i, r in enumerate(STAIRS): stairs(sc, f'ABE_Plan_Stair{i}', r, list(Z.values()))
for i, r in enumerate((rect(929, 233, 953, 248), rect(1122, 258, 1140, 273))):
    sc.elevator(r, list(Z.values()), -4.0, 11.2, 'S', f'ABE_Plan_Lift{i}')
sc.dump(sys.argv[1], delete=r'(ABE_Interior_|ABE_Plan_)')
