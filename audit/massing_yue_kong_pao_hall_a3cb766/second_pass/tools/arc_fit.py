"""arc_fit.py - least-squares circle (Kasa) fit to the GIS south-edge vertices (u, v), vestibule vertices
excluded; prints centre, radius, apex and residuals. Input: ring_uv.txt from gis_ring_uv.py."""
import sys, re, math
import numpy as np
raw = open(sys.argv[1], 'rb').read()
txt = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8')
south = eval(re.search(r'SOUTH_UV = (\[.*\])', txt).group(1))
pts = [p for p in south if not ((31.4 < p[0] < 34.5 or 56.9 < p[0] < 60.0) and p[1] < 5.5)]
pts = [p for p in pts if p[0] > 7.0]  # drop the SW corner vertex (corner, not arc)
pts = [p for p in pts if p[0] < 84.8]  # and the SE corner vertex
P = np.array(pts)
A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
b = (P ** 2).sum(1)
cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
R = math.sqrt(c + cx * cx + cy * cy)
res = np.hypot(P[:, 0] - cx, P[:, 1] - cy) - R
print('n %d centre (%.3f, %.3f) R %.3f  apex v %.3f at u %.3f' % (len(P), cx, cy, R, cy + R, cx))
print('residual rms %.4f max %.4f' % (math.sqrt((res ** 2).mean()), abs(res).max()))
for (u, v), r in zip(pts, res):
    if abs(r) > 0.03:
        print('  big residual u %.3f v %.3f r %.3f' % (u, v, r))
for u in (7.062, 19.115, 31.55, 34.395, 45.74, 57.09, 59.93, 71.842, 84.849):
    print('  arc v at u %.3f = %.3f' % (u, cy + math.sqrt(R * R - (u - cx) ** 2)))
