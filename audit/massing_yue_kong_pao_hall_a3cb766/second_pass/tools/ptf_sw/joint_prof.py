"""joint_prof.py: sheared vertical luminance profile of a brick patch, high-passed, to look for control joints.

usage: python joint_prof.py img xv yv x0 x1 y0 y1 [expected_y ...]
Averages each brick course line (lines through the vanishing point (xv, yv)) over x0..x1, then subtracts a
running mean over 9 px (removes shading) and a running mean over 3 px is kept (removes the 3 px coursing).
Prints the 8 deepest local minima and the value at each expected y (+-6 px window minimum).
"""
import sys

import numpy as np
from PIL import Image

img = sys.argv[1]
xv, yv = float(sys.argv[2]), float(sys.argv[3])
x0, x1, y0, y1 = map(int, sys.argv[4:8])
exp = [float(v) for v in sys.argv[8:]]
A = np.asarray(Image.open(img).convert('L'), dtype=float)
xr = 0.5 * (x0 + x1)                       # profile y is measured on the column x = xr
prof = []
for y in range(y0, y1):
    # course line through (xr, y) and the vanishing point
    t = (yv - y) / (xv - xr)
    xs = np.arange(x0, x1)
    ys = y + t * (xs - xr)
    yi = np.floor(ys).astype(int)
    f = ys - yi
    prof.append(np.mean(A[yi, xs] * (1 - f) + A[yi + 1, xs] * f))
p = np.array(prof)


def rmean(a, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(a, n // 2, mode='edge'), k, mode='valid')[:len(a)]


hp = rmean(p, 3) - rmean(p, 31)
ys = np.arange(y0, y1)
mins = [i for i in range(2, len(hp) - 2) if hp[i] == hp[i - 2:i + 3].min()]
mins.sort(key=lambda i: hp[i])
print('std %.2f' % hp.std())
print('deepest minima (y, value):', ', '.join('%d %.1f' % (ys[i], hp[i]) for i in mins[:10]))
for e in exp:
    lo, hi = int(e - 6 - y0), int(e + 7 - y0)
    if 0 <= lo < hi <= len(hp):
        k = lo + int(np.argmin(hp[lo:hi]))
        print('expected y %.0f: min %.1f at y %d' % (e, hp[k], ys[k]))
