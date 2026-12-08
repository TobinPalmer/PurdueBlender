"""ptf_vp.py: vanishing point of a family of parallel horizontal lines (siding, coursing) in PTF p01.

For a polygon region of the photo, every candidate vanishing point (xv, yv) maps each pixel to the slope
t = (y - yv) / (x - xv) of the ray through it. Luminance binned by t gives a profile that is sharpest when
(xv, yv) is the true vanishing point of the lines in the region. Prints the best xv for yv = 662 (horizon
from the SW-wall joints) and the best (xv, yv) of a 2-D search.

usage: python ptf_vp.py <img> <name> x1,y1 x2,y2 x3,y3 [...] --xv a:b[:step] [--yv c:d[:step]]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw

args = sys.argv[1:]
img, name = args[0], args[1]
poly, xr, yr = [], None, None
i = 2
while i < len(args):
    if args[i] == '--xv':
        xr = [float(t) for t in args[i + 1].split(':')]; i += 2
    elif args[i] == '--yv':
        yr = [float(t) for t in args[i + 1].split(':')]; i += 2
    else:
        poly.append(tuple(float(t) for t in args[i].split(','))); i += 1
G = np.asarray(Image.open(img).convert('L'), dtype=float)
mask = Image.new('L', (G.shape[1], G.shape[0]), 0)
ImageDraw.Draw(mask).polygon(poly, fill=1)
m = np.asarray(mask, dtype=bool)
ys, xs = np.nonzero(m)
L = G[ys, xs]
# remove the slow shading: subtract a 9-px vertical running mean
k = 9
pad = np.pad(G, ((k, k), (0, 0)), mode='edge')
cs = np.cumsum(pad, axis=0)
loc = (cs[2 * k:, :] - cs[:-2 * k, :])[:G.shape[0]] / (2 * k)
L = L - loc[ys, xs]
xc = xs.mean()


def score(xv, yv):
    t = (ys - yv) / (xs - xv)
    dt = 0.5 / abs(xc - xv)                       # half a pixel at the region centre
    b = np.floor((t - t.min()) / dt).astype(int)
    n = np.bincount(b)
    s = np.bincount(b, weights=L)
    ok = n > 3
    mu = s[ok] / n[ok]
    return float(np.sum(n[ok] * mu * mu) / np.sum(n[ok]))


def rng(r, default_step):
    st = r[2] if len(r) > 2 else default_step
    return np.arange(r[0], r[1] + st / 2, st)


X = rng(xr, 10.0)
s662 = np.array([score(x, 662.0) for x in X])
j = int(np.argmax(s662))
half = s662[j] - 0.5 * (s662[j] - np.median(s662))
inside = X[s662 >= half]
print('%s: n_px %d  yv=662: best xv %.0f (score %.2f, median %.2f; above-half range %.0f..%.0f)' % (
    name, len(L), X[j], s662[j], np.median(s662), inside.min(), inside.max()))
if yr is not None:
    best = (-1, None, None)
    for yv in rng(yr, 10.0):
        for x in X:
            sc = score(x, yv)
            if sc > best[0]:
                best = (sc, x, yv)
    print('%s: 2-D best xv %.0f yv %.0f (score %.2f)' % (name, best[1], best[2], best[0]))
