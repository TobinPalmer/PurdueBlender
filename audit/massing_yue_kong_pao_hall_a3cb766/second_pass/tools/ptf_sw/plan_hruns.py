import sys
from PIL import Image
import numpy as np
im = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
def runs(row, x0, x1, thr=140):
    c = im[row-1:row+2, x0:x1].min(axis=0)
    out = []; start = None
    for i, val in enumerate(c):
        if val < thr and start is None: start = i
        if val >= thr and start is not None:
            out.append((x0+start, x0+i-1, int(c[start:i].min()))); start = None
    return out
for row in [int(a) for a in sys.argv[2].split(',')]:
    r = runs(row, int(sys.argv[3]), int(sys.argv[4]))
    print('row', row, ' '.join('%d-%d(%d)' % t for t in r))
