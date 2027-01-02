"""Hansen Life Sciences: B and floors 1-4 from drive_hans-*.pdf vector sheets. python3 hansen.py out.json"""
import os, sys
from sheetfloors import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/hansen_life_sciences/references/')
SX, SY = 59.8 / 1219, 46.0 / 1004                       # sheets 1, 3, 4 fitted to the exterior shell
F_big = frame(267, -22.8, 21, 25.2, SX, SY)
F_2 = frame(172, -22.8, 89, 25.2, 59.8 / 761, 46.0 / 634)
F_B = frame(933, 37.0, 90, 25.2, 59.8 / 761, 46.0 / 634)
_, box = F_big
RECTS = [(390, 90, 1364, 956), (764, 22, 880, 90), (880, 956, 990, 1024), (270, 248, 390, 376), (270, 668, 390, 800),
         (1364, 248, 1484, 376), (1364, 668, 1484, 800)]
ENV = [box(*r) for r in RECTS]
STAIRS = [box(1040, 96, 1144, 250), box(612, 796, 712, 956)]
LIFTS = [box(1044, 258, 1096, 302), box(644, 742, 700, 786)]
Z = {'b': -4.0, '1': 0.05, '2': 4.2, '3': 8.4, '4': 12.6}
def inside(k, rs): return any(within(k, r) for r in rs)
def cellset(r): return {(i, j) for i in range(int(r[0] * 10) - 1, int(r[2] * 10) + 2) for j in range(int(r[1] * 10) - 1, int(r[3] * 10) + 2) if within((i, j), r)}
AREA = set().union(*(cellset(r) for r in ENV))
BIG = [(-30, -30), (45, -30), (45, 30), (-30, 30)]
sc = Scene()
for n, z in Z.items():
    xf = {'b': F_B, '2': F_2}.get(n, F_big)[0]
    import raster
    p = raster.ink(R + f'drive_hans-{n}.pdf', threshold=235 if n in '134' else 150, min_dim=34)
    cs = {k for k in cells(p, xf, BIG) if k in AREA and not inside(k, STAIRS + LIFTS)}
    for r in merge(cs): sc.rect(*r, z, z + 3.8, 'wall', f'HANS_Plan_L{n}_Walls')
    slab = {k for k in AREA if n == 'b' or not inside(k, STAIRS)}
    for r in merge(slab): sc.rect(*r, z - 0.2, z, 'slab', f'HANS_Plan_L{n}_Slab')
for i, r in enumerate(STAIRS): stairs(sc, f'HANS_Plan_Stair{i}', r, list(Z.values()))
for i, r in enumerate(LIFTS): sc.elevator(r, list(Z.values()), -4.0, 16.4, 'S' if i == 0 else 'N', f'HANS_Plan_Lift{i}')
sc.dump(sys.argv[1], delete=r'(HANS_Int_|HANS_Plan_)')
