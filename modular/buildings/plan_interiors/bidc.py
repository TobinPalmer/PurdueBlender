"""Bechtel Innovation Design Center: B, 1, 2 from BIDC-*_1_.pdf vector sheets. python3 bidc.py out.json"""
import os, sys
from sheetfloors import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/bechtel_innovation_design_center_bidc/references/')
S = 0.0176
def px(x, y, off): return ((x - off) * 5.097, y * 5.097)         # preview coords -> 100 dpi sheet px
xf, box = frame(1776, -0.25, 1220, -0.35, S, S, dpi=100)
def pt(x, y, off):
    u, v = px(x, y, off); return xf(u, v)
def rect(x0, y0, x1, y1, off): return box(*px(x0, y0, off), *px(x1, y1, off))
sc = Scene()
ENV = [(-17.6, -16.2), (17.3, -16.2), (17.3, 15.5), (-17.6, 15.5)]
Z = {'B': -4.0, '1': 0.05, '2': 4.0}
PERIM = {'B': True, '1': False, '2': False}
side = [rect(1170, 86, 1208, 133, 667), rect(525, 24, 548, 86, 0)]
lift = rect(1164, 154, 1206, 186, 667)
MAIN = [((920, 338), (962, 292), 667), ((240, 326), (278, 272), 0)]      # open feature stair, bottom -> top
def diag(a, b, off):
    p, q = pt(*a, off), pt(*b, off)
    return (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))
skip = side + [lift] + [diag(*m) for m in MAIN]
VOID = [pt(x, y, 1333) for x, y in ((1588, 300), (1625, 232), (1760, 232), (1760, 292), (1650, 300))]
for n, z in Z.items():
    floor(sc, f'BIDC_Plan_L{n}', R + f'BIDC-{n}_1_.pdf', xf, ENV, z, z + 3.5, skip + ([(-16.0, 7.4, 3.3, 15.6)] if n == '2' else []), slab=False, perimeter=PERIM[n],   # L2 skip box = mechanical room ductwork, not walls
         
          dpi=100, min_dim=30, threshold=235, text=(32, 120))
    from raster import merge
    from planlib import inpoly
    cs = {(i, j) for i in range(-177, 174) for j in range(-163, 156)
          if inpoly(((i + .5) * .1, (j + .5) * .1), ENV) and not (n != 'B' and any(within((i, j), r) for r in side))
          and not (n == '2' and inpoly(((i + .5) * .1, (j + .5) * .1), VOID))}
    for r in merge(cs): sc.rect(*r, z - 0.2, z, 'slab', f'BIDC_Plan_L{n}_Slab')
for i, r in enumerate(side): stairs(sc, f'BIDC_Plan_Stair{i}', r, [-4.0, 0.05, 4.0])
a, b = pt(920, 338, 667), pt(962, 292, 667)
sc.flight(a, b, 2.2, 0.05, 4.0, 'BIDC_Plan_FeatureStair_1')
sc.flight(a, b, 2.2, -4.0, 0.05, 'BIDC_Plan_FeatureStair_B')
sc.elevator(lift, [-4.0, 0.05, 4.0], -4.0, 7.8, 'S', 'BIDC_Plan_Lift')
sc.dump(sys.argv[1], delete=r'(BIDC_Interior_|BIDC_Plan_)')
