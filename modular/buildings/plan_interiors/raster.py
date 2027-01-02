"""Scanned/raster floor sheets -> interior walls. Dark ink is kept where it forms large connected
linework (walls, curved halls, fixtures); small components (room numbers) are dropped."""
import numpy as np, pymupdf
from scipy import ndimage
from planlib import inpoly

def ink(pdf, dpi=200, open3=False, min_dim=30, threshold=150, text=None):
    p = pymupdf.open(pdf)[0].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    a = np.frombuffer(p.samples, np.uint8).reshape(p.height, p.stride)[:, :p.width] < threshold
    if open3: a = ndimage.binary_opening(a, np.ones((3, 3)))
    lab, n = ndimage.label(a, np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    for i, s in enumerate(ndimage.find_objects(lab)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        keep[i + 1] = max(h, w) >= min_dim and not (text and h <= text[0] and w <= text[1])
    return keep[lab]

def cells(mask, xf, envelope, cell=0.1):
    """mask pixels -> set of (i,j) model-grid cells inside envelope. xf(u, v) -> (X, Y)."""
    v, u = np.nonzero(mask)
    X, Y = xf(u.astype(float), v.astype(float))
    c = set(zip(np.floor(X / cell).astype(int).tolist(), np.floor(Y / cell).astype(int).tolist()))
    return {k for k in c if inpoly(((k[0] + .5) * cell, (k[1] + .5) * cell), envelope)}

def merge(cs, cell=0.1):
    """Greedy rectangles covering the cells: [(x0, y0, x1, y1)]."""
    left = set(cs); out = []
    for i, j in sorted(cs, key=lambda k: (k[1], k[0])):
        if (i, j) not in left: continue
        w = 1
        while (i + w, j) in left: w += 1
        h = 1
        while all((i + k, j + h) in left for k in range(w)): h += 1
        for dj in range(h):
            for di in range(w): left.discard((i + di, j + dj))
        out.append((round(i * cell, 2), round(j * cell, 2), round((i + w) * cell, 2), round((j + h) * cell, 2)))
    return out
