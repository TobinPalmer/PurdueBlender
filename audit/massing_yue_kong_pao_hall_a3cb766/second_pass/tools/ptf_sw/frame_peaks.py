import numpy as np
from PIL import Image
A = np.asarray(Image.open(r"refs\sheets\PTF_p01_cover_west_twilight.jpg").convert("L"), dtype=float)
for y0, y1 in ((420, 440), (520, 545), (300, 312)):
    p = A[y0:y1, 770:1160].mean(axis=0)
    b = np.convolve(np.pad(p, 7, mode="edge"), np.ones(15) / 15, mode="valid")
    pk = [770 + i for i in range(2, len(p) - 2) if p[i] == p[i - 2:i + 3].max() and p[i] - b[i] > 18]
    print("y %d-%d peaks:" % (y0, y1), pk)
