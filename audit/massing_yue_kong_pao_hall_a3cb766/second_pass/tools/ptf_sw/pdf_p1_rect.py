import numpy as np
from PIL import Image
im = np.asarray(Image.open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766\refs\helper_arch\PurdueTheatreFacilities_p1.png').convert('RGB')).astype(int)
def runs(v, thr=245):
    nw = (v < thr).any(axis=-1)
    idx = np.flatnonzero(nw)
    return idx.min(), idx.max()
for y in (560, 600, 700, 800):
    print('row', y, 'non-white x range', runs(im[y]))
for x in (1345, 1355):
    col = im[:, x]
    nw = np.flatnonzero((col < 245).any(axis=-1))
    print('col', x, 'non-white y ranges', nw.min(), nw.max(), 'gaps', [(int(a), int(b)) for a, b in zip(nw[:-1], nw[1:]) if b - a > 1][:5])
