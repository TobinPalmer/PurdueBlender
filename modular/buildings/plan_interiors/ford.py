"""Ford Dining Court from its CAD sheets. python3 ford.py out.json
Coordinates below are 'sheet units' (100 dpi px / 1.805); sheets 1-3 share one frame."""
import os, sys
from planlib import Scene, inpoly
from raster import ink, cells, merge
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/massing_ford_dining_court_71eede4/references/')
K = 1.805 * 2   # sheet units -> 200 dpi px
SX, SY = 41.4 / (334 - 115), 96.6 / (548 - 9)
def pt(x, y): return (-20.7 + (x - 115) * SX, 48.3 - (y - 9) * SY)
def from_b(x, y): return (155 + (x - 19) * .446, 38 + (y - 90) * .446)   # basement sheet -> frame (estimated fit)
def xf_main(u, v): return pt(u / K, v / K)
def xf_base(u, v): return pt(*from_b(u / K, v / K))
def box(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
def within(k, r):
    x, y = (k[0] + .5) * .1, (k[1] + .5) * .1
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]
sc = Scene()
def add(cs, z0, z1, mat, group):
    for r in merge(cs): sc.rect(*r, z0, z1, mat, group)

E1F = [(134, 38), (340, 38), (340, 462), (300, 490), (243, 525), (190, 478), (134, 232)]
E2F = [(224, 118), (333, 118), (333, 430), (300, 462), (222, 462), (222, 348), (172, 348), (172, 231), (224, 231)]
MZ = [(236, 228), (309, 228), (309, 350), (236, 350)]
EB = [from_b(*p) for p in ((19, 128), (148, 128), (200, 215), (310, 90), (434, 90), (438, 442), (19, 442))]
SERVE = [(200, 140), (338, 140), (338, 445), (262, 445), (200, 420)]
# (rect in sheet units, z0, z1, group)
STAIRS = [((212, 295, 226, 338), 0.5, 5.1, 'FORD_Plan_Stair_Central'),
          ((308, 438, 338, 462), 0.5, 5.1, 'FORD_Plan_Stair_SE'),
          ((142, 214, 166, 232), -3.5, 0.5, 'FORD_Plan_Stair_W'),
          ((142, 214, 166, 232), 0.5, 5.1, 'FORD_Plan_Stair_W2'),
          (from_b(40, 446) + from_b(115, 478), -3.5, 0.5, 'FORD_Plan_Stair_BS03')]
LIFT = (218, 249, 231, 265)
def sbox(r): return box(pt(r[0], r[1]), pt(r[2], r[3]))
skip = [sbox(s[0]) for s in STAIRS] + [sbox(LIFT)]

for n, z0, z1, env in ((1, 0.5, 4.9, E1F), (2, 5.1, 9.8, E2F), (3, 8.4, 9.9, MZ)):
    e = [pt(*p) for p in env]; pdf = R + f'ford-{n}.pdf'
    thick = cells(ink(pdf, open3=True, min_dim=24), xf_main, e)
    thick = {k for k in thick if not any(within(k, b) for b in skip)}
    add(thick, z0, z1, 'wall', f'FORD_Plan_L{n}_Walls')
    if n == 1:
        s = [pt(*p) for p in SERVE]
        thin = cells(ink(pdf, min_dim=30), xf_main, s) - thick
        thin = {k for k in thin if not any(within(k, b) for b in skip)}
        add(thin, z0, z0 + 1.05, 'desk', 'FORD_Plan_L1_Counters_Fixtures')
eb = [pt(*p) for p in EB]
b = cells(ink(R + 'ford-b.pdf', min_dim=40), xf_base, eb)
b = {k for k in b if not any(within(k, r) for r in skip)}
add(b, -3.5, -0.05, 'wall', 'FORD_Plan_B_Walls')
sc.slab(eb, [], -3.7, -3.5, 'slab', 'FORD_Plan_B_Slab')
for a, c in zip(eb, eb[1:] + eb[:1]): sc.wall(a, c, -3.5, 0.0, 'core', 0.3, 'FORD_Plan_B_Perimeter')
sc.slab([pt(*p) for p in E2F], [], 4.9, 5.1, 'slab', 'FORD_Plan_L2_Slab')
sc.slab([pt(*p) for p in MZ], [], 8.25, 8.4, 'slab', 'FORD_Plan_Mezz_Slab')
for r, z0, z1, g in STAIRS:
    q = sbox(r); sc.switchback(q, 'x' if q[2] - q[0] > q[3] - q[1] else 'y', True, z0, z1, g)
sc.elevator(sbox(LIFT), [0.5, 5.1], 0.5, 9.9, 'S', 'FORD_Plan_Elevator')
sc.elevator(box(pt(*from_b(269, 185)), pt(*from_b(299, 215))), [-3.5], -3.5, 0.4, 'S', 'FORD_Plan_B_Elevator')
sc.dump(sys.argv[1], delete=r'(Schematic interior floor plate 02|FORD_DINING_COURT \| schematic (interior|vestibule)|Two-storey glass dining atrium)')
