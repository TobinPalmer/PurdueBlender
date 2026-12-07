"""gis_ring_uv.py <gis_raw.json> [tol]
Print the Purdue GIS FID 72 ring in the building grid frame (u, v) as a Python literal:
  RING_UV  - Douglas-Peucker simplified ring (tol, default 0.12 m), CCW
  SOUTH_UV - raw ring vertices on the south (plaza) edge, for the arc fit
Frame (modeler_measurements.md section 1): t=-1.968 deg, O=(14,-570)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_footprint import gis_ring

tol = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12
ring = gis_ring(sys.argv[1])
t = math.radians(-1.968)
eu = (math.cos(t), math.sin(t)); ev = (-math.sin(t), math.cos(t))
uv = [((px - 14.0) * eu[0] + (py + 570.0) * eu[1], (px - 14.0) * ev[0] + (py + 570.0) * ev[1]) for px, py in ring]
if uv[0] == uv[-1]:
    uv.pop()

def dp(pts, tol):
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    dm, im = -1, 0
    for i, (px, py) in enumerate(pts[1:-1], 1):
        dd = abs((bx - ax) * (ay - py) - (ax - px) * (by - ay)) / L
        if dd > dm:
            dm, im = dd, i
    if dm > tol:
        return dp(pts[:im + 1], tol)[:-1] + dp(pts[im:], tol)
    return [pts[0], pts[-1]]

k0 = min(range(len(uv)), key=lambda i: uv[i][0] + uv[i][1])
rr = uv[k0:] + uv[:k0]
k1 = max(range(len(rr)), key=lambda i: math.dist(rr[0], rr[i]))
simp = dp(rr[:k1 + 1], tol)[:-1] + dp(rr[k1:] + [rr[0]], tol)[:-1]
area = 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(simp, simp[1:] + simp[:1]))
if area < 0:
    simp = simp[::-1]
print('# %d raw -> %d simplified, area %.1f m2' % (len(uv), len(simp), abs(area)))
print('RING_UV = [' + ', '.join('(%.3f, %.3f)' % p for p in simp) + ']')
south = sorted([p for p in uv if p[1] < 7.0 and 6.0 < p[0] < 86.0])
print('SOUTH_UV = [' + ', '.join('(%.3f, %.3f)' % p for p in south) + ']')
