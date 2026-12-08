"""vjoint_prof.py: column-mean luminance (high-passed) over a brick patch, to look for vertical control joints.

usage: python vjoint_prof.py img x0 x1 y0 y1
Prints the 8 deepest minima (x, value) of (3 px mean - 25 px mean) and the profile std.
"""
import sys

import numpy as np
from PIL import Image

img, x0, x1, y0, y1 = sys.argv[1], *map(int, sys.argv[2:6])
A = np.asarray(Image.open(img).convert('L'), dtype=float)
p = A[y0:y1, x0:x1].mean(axis=0)


def rmean(a, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(a, n // 2, mode='edge'), k, mode='valid')[:len(a)]


hp = rmean(p, 3) - rmean(p, 25)
xs = np.arange(x0, x1)
mins = [i for i in range(2, len(hp) - 2) if hp[i] == hp[i - 2:i + 3].min()]
mins.sort(key=lambda i: hp[i])
print('std %.2f' % hp.std(), ' minima:', ', '.join('%d %.1f' % (xs[i], hp[i]) for i in mins[:8]))
