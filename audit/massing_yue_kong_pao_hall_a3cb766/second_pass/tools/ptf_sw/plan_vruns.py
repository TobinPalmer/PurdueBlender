import sys
from PIL import Image
import numpy as np
im = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
def runs(col, y0, y1, thr=140):
    c = im[y0:y1, col-1:col+2].min(axis=1)
    out = []; start = None
    for i, val in enumerate(c):
        if val < thr and start is None: start = i
        if val >= thr and start is not None:
            out.append((y0+start, y0+i-1, int(c[start:i].min()))); start = None
    return out
for col in [int(a) for a in sys.argv[2].split(',')]:
    r = runs(col, 300, 800)
    print('col', col, ' '.join('%d-%d(%d)' % t for t in r))
