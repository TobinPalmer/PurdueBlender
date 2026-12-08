import sys
import numpy as np
from PIL import Image
A = np.asarray(Image.open(sys.argv[1]).convert('L'), dtype=float)
XV = -1674.0
def k(x): return 46.56 * (x - XV) / 2909.0
for xc in [float(a) for a in sys.argv[2:]]:
    # profile along y in a 6 px wide band, sheared so wall horizontals are level (slope through VP (XV, 662))
    ys = np.arange(250, 640)
    vals = []
    for y in ys:
        row = []
        for dx in range(-3, 4):
            x = xc + dx
            yy = 662 + (y - 662) * (x - XV) / (xc - XV)
            row.append(A[int(round(yy)), int(round(x))])
        vals.append(np.mean(row))
    v = np.array(vals)
    b = np.convolve(np.pad(v, 6, mode='edge'), np.ones(13) / 13, mode='valid')
    pk = [(int(ys[i]), round(v[i] - b[i], 1)) for i in range(2, len(v) - 2) if v[i] == v[i - 2:i + 3].max() and v[i] - b[i] > 12]
    print('x %.0f k %.2f peaks' % (xc, k(xc)), ' '.join('%d(z%.2f,%+.0f)' % (y, 1.625 + (662 - y) / k(xc), d) for y, d in pk))
