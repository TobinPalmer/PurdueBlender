import numpy as np
from PIL import Image
A = np.asarray(Image.open(r"refs\sheets\PTF_p01_cover_west_twilight.jpg").convert("RGB"), dtype=float)
for y0, y1 in ((180, 260), (300, 420), (560, 640)):
    seg = A[y0:y1, 1310:1376].mean(axis=0)
    print("y %d-%d" % (y0, y1), " ".join("%d:%d/%d/%d" % (1310 + i, *seg[i]) for i in range(0, 66, 3)))
