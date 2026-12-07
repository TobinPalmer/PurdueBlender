"""lidar_roof_objects.py <npz> [step]
Find rooftop objects (equipment, hatches, ducts) on each roof of Yue-Kong Pao Hall from the 2018 3DEP LiDAR crop.
Method: max first-return height above grade (187.334 m) in step-m cells; for each roof polygon (builder grid
frame, shrunk 0.8 m so parapets are excluded, minus higher roofs inside it) mark cells higher than deck + 0.5 m;
4-connected clusters of >= 2 cells are printed (u/v cell-edge ranges, max and median height, cell count).
Frame: local = O + u e_u + v e_v, O = (14, -570), t = -1.968 deg (modeler_measurements.md section 1).
"""
import math
import sys

import numpy as np

d = np.load(sys.argv[1])
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
t = math.radians(-1.968)
dx, dy = d['x'] - 14.0, d['y'] + 570.0
U = dx * math.cos(t) + dy * math.sin(t)
V = -dx * math.sin(t) + dy * math.cos(t)
Hh = d['z_m'] - 187.334
U0, U1, V0, V1 = -4.0, 96.0, -2.0, 70.0
nu, nv = int((U1 - U0) / step), int((V1 - V0) / step)
iu, iv = np.floor((U - U0) / step).astype(int), np.floor((V - V0) / step).astype(int)
m = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
G = np.full((nv, nu), -99.0)
np.maximum.at(G, (iv[m], iu[m]), Hh[m])

CEN, RAD = (45.675, -267.390), 273.434
BREAKS = [7.062, 9.5, 14.475, 19.87, 24.9, 28.2, 31.2, 35.102, 39.358, 43.614, 47.87, 52.126, 56.382,
          60.3, 63.85, 67.0, 71.74, 76.79, 81.5, 84.849]
ARC = [(u, CEN[1] + math.sqrt(RAD * RAD - (u - CEN[0]) ** 2)) for u in BREAKS]
P = dict(
    south=(ARC + [(88.588, 24.4), (3.350, 24.4)], 10.71),
    main=([(3.350, 24.4), (88.588, 24.4), (89.141, 27.534), (87.55, 27.534), (87.55, 39.0), (92.71, 39.0),
           (92.70, 50.95), (-0.932, 50.95), (-0.935, 39.25), (4.166, 39.25), (4.166, 27.5), (2.784, 27.618)], 15.59),
    boxa=([(16.25, 24.38), (59.7, 24.38), (59.7, 37.9), (32.0, 37.9), (32.0, 41.0), (16.25, 41.0)], 21.0),
    fly=([(59.5, 24.38), (86.1, 24.38), (86.1, 37.9), (59.5, 37.9)], 23.5),
    boxc=([(62.0, 7.0), (85.0, 7.0), (85.0, 24.6), (62.0, 24.6)], 13.48),
    tower_w=([(-0.936, 28.8), (4.166, 28.8), (4.166, 39.25), (-0.936, 39.25)], 14.72),
    tower_e=([(87.55, 28.7), (92.73, 28.7), (92.73, 39.0), (87.55, 39.0)], 14.72),
    nw=([(-0.93, 50.75), (8.69, 50.75), (8.69, 61.37), (-0.93, 61.37)], 10.7),
    ne=([(50.93, 50.75), (92.69, 50.75), (92.69, 63.98), (75.30, 63.98), (75.2, 59.52), (50.93, 59.52)], 10.75),
)


def pip(poly, u, v):
    inside = False
    for k in range(len(poly)):
        (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % len(poly)]
        if (y0 > v) != (y1 > v) and u < x0 + (v - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def edge_dist(poly, u, v):
    best = 1e9
    for k in range(len(poly)):
        (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % len(poly)]
        ex, ey = x1 - x0, y1 - y0
        s = max(0.0, min(1.0, ((u - x0) * ex + (v - y0) * ey) / (ex * ex + ey * ey)))
        best = min(best, math.hypot(u - x0 - s * ex, v - y0 - s * ey))
    return best


for name, (poly, deck) in P.items():
    higher = [q for n2, (q, d2) in P.items() if n2 != name and d2 > deck]
    hit = np.zeros((nv, nu), bool)
    us = [p[0] for p in poly]
    vs = [p[1] for p in poly]
    for a in range(max(0, int((min(vs) - V0) / step)), min(nv, int((max(vs) - V0) / step) + 1)):
        for b in range(max(0, int((min(us) - U0) / step)), min(nu, int((max(us) - U0) / step) + 1)):
            cu, cv = U0 + (b + 0.5) * step, V0 + (a + 0.5) * step
            if G[a, b] > deck + 0.5 and pip(poly, cu, cv) and edge_dist(poly, cu, cv) > 0.8 \
                    and not any(pip(q, cu, cv) for q in higher):
                hit[a, b] = True
    seen = np.zeros_like(hit)
    out = []
    for a, b in zip(*np.nonzero(hit)):
        if seen[a, b]:
            continue
        stack, cells = [(a, b)], []
        seen[a, b] = True
        while stack:
            p, q = stack.pop()
            cells.append((p, q))
            for r, s in ((p + 1, q), (p - 1, q), (p, q + 1), (p, q - 1)):
                if 0 <= r < nv and 0 <= s < nu and hit[r, s] and not seen[r, s]:
                    seen[r, s] = True
                    stack.append((r, s))
        if len(cells) >= 2:
            rs, qs = [c[0] for c in cells], [c[1] for c in cells]
            hs = [G[c] for c in cells]
            out.append((U0 + min(qs) * step, U0 + (max(qs) + 1) * step, V0 + min(rs) * step,
                        V0 + (max(rs) + 1) * step, max(hs), float(np.median(hs)), len(cells)))
    print('ROOF %s deck %.2f clusters %d' % (name, deck, len(out)))
    for o in sorted(out):
        print('  u %6.1f-%6.1f  v %5.1f-%5.1f  max %5.2f  med %5.2f  n %d' % o)
