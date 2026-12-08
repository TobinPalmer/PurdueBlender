"""sw_h1d.py: 1D projective check of the SW-wall window positions in PTF p01 (camera-independent up to 2 dof).

Fits x = (a s + b) / (c s + 1) to (s along the wall from the SW corner, photo x) pairs and prints residuals.
Vertical lines in PTF p01 are close to vertical (architectural shift lens), so photo x of each jamb is used as
its intersection with a horizontal transversal.
"""
import sys

import numpy as np

pts = [(0.0, 1338.0), (5.435, 1133.0), (8.465, 1037.0), (10.835, 997.0), (13.865, 910.0), (16.235, 874.0),
       (19.265, 795.0)]


def fit(P):
    A = np.array([[s, 1.0, -s * x] for s, x in P])
    y = np.array([x for s, x in P])
    sol, *_ = np.linalg.lstsq(A, y, rcond=None)
    return sol


def ev(sol, s):
    a, b, c = sol
    return (a * s + b) / (c * s + 1)


def inv(sol, x):
    a, b, c = sol
    return (x - b) / (a - c * x)


sol = fit(pts)
print('fit a b c', np.round(sol, 5))
for s, x in pts:
    print('s %6.3f x %6.1f pred %7.1f res %+5.1f' % (s, x, ev(sol, s), x - ev(sol, s)))
for x in [float(v) for v in sys.argv[1:]]:
    print('x %.1f -> s %.3f' % (x, inv(sol, x)))
# scale test: positions scaled by k fit equally well (projective freedom); report the implied s of the
# brick north end for two candidate wall lengths
print('s at x 625 (brick north end in photo): %.3f' % inv(sol, 625.0))
