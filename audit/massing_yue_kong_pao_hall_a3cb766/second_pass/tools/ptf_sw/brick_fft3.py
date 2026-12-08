"""brick_fft3.py: refined running-bond lattice period (zero-padded 2D FFT, peak near the expected lattice point).

usage: python brick_fft3.py img xv yv x0 x1 y0 y1 [...more patches as x0 x1 y0 y1]
(xv, yv) = vanishing point of the brick courses (wall horizontals); each patch is sheared so its courses are level
(slope taken at the patch centre). Prints, per patch: course period Tc (px), head-joint period Tx (px, = 1 brick
module along the course), and Tx/Tc.
"""
import sys

import numpy as np
from PIL import Image

img = sys.argv[1]
xv, yv = float(sys.argv[2]), float(sys.argv[3])
vals = list(map(int, sys.argv[4:]))
A = np.asarray(Image.open(img).convert('L'), dtype=float)
N = 1024


def patch(x0, x1, y0, y1):
    W, H = x1 - x0, y1 - y0
    xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    tilt = (yv - yc) / (xv - xc)
    P = np.zeros((H, W))
    for i in range(W):
        x = x0 + i
        ys = y0 + np.arange(H) + tilt * (x - xc)
        yi = np.floor(ys).astype(int)
        f = ys - yi
        P[:, i] = A[yi, x] * (1 - f) + A[yi + 1, x] * f
    P -= P.mean()
    P *= np.outer(np.hanning(H), np.hanning(W))
    F = np.abs(np.fft.fft2(P, s=(N, N))) ** 2
    f = np.fft.fftfreq(N)
    return F, f, tilt


def peak(F, f, fy_lo, fy_hi, fx_lo, fx_hi):
    my = (np.abs(f) >= fy_lo) & (np.abs(f) <= fy_hi)
    mx = (f >= fx_lo) & (f <= fx_hi)
    sub = F[np.ix_(my, mx)]
    k = np.unravel_index(np.argmax(sub), sub.shape)
    return abs(f[my][k[0]]), f[mx][k[1]], sub[k]


for j in range(0, len(vals), 4):
    x0, x1, y0, y1 = vals[j:j + 4]
    F, f, tilt = patch(x0, x1, y0, y1)
    fc, fxc, pc = peak(F, f, 0.22, 0.45, -0.02, 0.02)            # course line (fx ~ 0)
    fl, fxl, pl = peak(F, f, 0.4 * fc, 0.6 * fc, 0.06, 0.40)      # lattice: fy = course/2, fx = 1/module
    print('patch x %d-%d y %d-%d tilt %+.3f: Tc %.3f px  lattice fy %.4f (2Tc %.3f)  Tx %.3f px  Tx/Tc %.3f  '
          'lattice/course power %.2f' % (x0, x1, y0, y1, tilt, 1 / fc, fl, 1 / fl, 1 / fxl, (1 / fxl) / (1 / fc),
                                         pl / pc))
