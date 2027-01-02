"""KRAN: ground + basement from CAD sheets, floors 4-6 offices from scans. python3 krannert.py out.json"""
import os, sys, json
from planlib import Scene, inpoly
from raster import ink, cells, merge
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/krannert_building/references/')

def xform(uL, uR, vT, vB):
    """Sheet px at 100 dpi (up = east, right = south) -> model metres."""
    sx, sy = 58.8 / (vB - vT), 39.1 / (uR - uL)
    f = lambda u, v, k=0.5: (32.4 - (v * k - vT) * sx, 16.9 - (u * k - uL) * sy)
    def pt(u, v): return f(u, v, 1)
    def box(u0, v0, u1, v1):
        a, b = pt(u0, v0), pt(u1, v1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
    return f, pt, box

def within(k, r):
    x, y = (k[0] + .5) * .1, (k[1] + .5) * .1
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]

sc = Scene(); CUTS = []
def add(cs, z0, z1, mat, group):
    for x0, y0, x1, y1 in merge(cs): sc.rect(x0, y0, x1, y1, z0, z1, mat, group)

def stair(b, z0, z1, group):
    ax = 'x' if b[2] - b[0] > b[3] - b[1] else 'y'
    sc.switchback(b, ax, True, z0, z1, group)

# ---- floors 4-6 (scans). Existing stair and elevator cores stay.
CORES = [(-4.5, -3.8, -0.2, -0.5), (32.6, 9.1, 36.0, 14.8), (32.6, -1.4, 36.0, 4.2), (-26.1, -22.1, -21.2, -19.2),
         ]
ENV = [(-26.2, 16.7), (32.4, 16.7), (32.4, -3.6), (-4.2, -3.6), (-4.2, -22.0), (-26.2, -22.0)]
for fl, z, fr in ((4, 13.45, (50, 423, 70, 626)), (5, 17.85, (24, 399, 84, 640)), (6, 22.25, (24, 399, 56, 614))):
    f, pt, box = xform(*fr)
    cs = cells(ink(R + f'kran-{fl}.pdf'), f, ENV)
    cs = {k for k in cs if not any(within(k, c) for c in CORES)}
    add(cs, z, z + 4.1, 'wall', f'KRAN_Int_F{fl}_Plan_Walls')

# ---- ground and basement (CAD)
def d(*a): return [x / 0.784 for x in a]          # read off the 0.784x preview
def g(x0, y0, x1, y1): return (x0 / .784 - 850, y0 / .784, x1 / .784 - 850, y1 / .784)
B_FR, G_FR = (154, 722, 87, 939), (159, 689, 161, 955)
B_ENV_PX = [(154, 87), (462, 87), (462, 507), (722, 507), (722, 939), (154, 939)]
G_ENV_PX = [(159, 104), (405, 104), (405, 161), (447, 161), (447, 552), (689, 552), (689, 955), (159, 955)]
floors = [
 ('B', -9.0, -4.5, 'kran-b.pdf', B_FR, B_ENV_PX, [d(170, 27, 238, 46), d(297, 487, 366, 529), d(505, 706, 561, 734)], []),
 ('G', -4.5, 0.0, 'kran-gr.pdf', G_FR, G_ENV_PX, [g(812, 89, 900, 123), g(931, 89, 972, 123), g(952, 517, 1015, 556), g(1144, 720, 1190, 748)],
  [g(*r) for r in ((802, 134, 894, 238), (802, 250, 894, 355), (802, 368, 894, 471), (802, 482, 894, 588), (916, 647, 1004, 743), (1028, 647, 1112, 743))]),
]
for name, z0, z1, pdf, fr, envpx, stairs, halls in floors:
    f, pt, box = xform(*fr)
    env = [pt(*p) for p in envpx]
    cs = cells(ink(R + pdf, open3=True), f, env)
    sb = [box(*s) for s in stairs]; hb = [box(*h) for h in halls]
    cs = {k for k in cs if not any(within(k, b) for b in sb)}
    seats = {k for k in cs if any(within(k, h) for h in hb)}
    add(cs - seats, z0, z1 - 0.2, 'wall', f'KRAN_Int_{name}_Walls')
    add(seats, z0, z0 + 0.85, 'desk', f'KRAN_Int_{name}_HallDesks')
    sc.slab(env, [], z0 - 0.2, z0, 'slab', f'KRAN_Int_{name}_Slab')
    # perimeter retaining wall
    for a, b in zip(env, env[1:] + env[:1]): sc.wall(a, b, z0, z1 - 0.2, 'core', 0.3, f'KRAN_Int_{name}_Perimeter')
    for s in sb:
        stair(s, z0, z1, f'KRAN_Int_{name}_Stairs')
        if name == 'G': CUTS.append(s)
sc.dump(sys.argv[1], cuts=CUTS, delete=r'KRAN_Int_(F[456]_(Furn|Door|Glass|Frame|Rest|int_white)|[456]F_)')
