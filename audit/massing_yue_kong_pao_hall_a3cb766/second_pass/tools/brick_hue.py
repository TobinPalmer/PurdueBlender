"""brick_hue.py <img> [<img> ...]
Median sRGB of 'brick-like' pixels (R>G>B, R-B>25, 60<R<235) per photo, plus the pixel share.
Rough cross-photo comparison only (white balance differs per photo)."""
import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > g) & (g > b) & (r - b > 25) & (r > 60) & (r < 235)
    sel = a[m]
    if len(sel) == 0:
        print(p, 'none'); continue
    med = np.median(sel, axis=0)
    print('%-60s share %.2f median sRGB %s' % (p.split('\\')[-1].split('/')[-1][:60], m.mean(), med.astype(int).tolist()))
