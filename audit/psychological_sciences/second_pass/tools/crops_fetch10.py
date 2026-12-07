# crops_fetch10.py: zoom crops of the Purdue Events PSYC place photo (and the Peirce photo's
# left edge) for face registration. Writes to the cache only; prints the crop files.
import os
from PIL import Image

C = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research\fetch10'
psyc = Image.open(os.path.join(C, 'p39874616875585.jpg')).convert('RGB')
peir = Image.open(os.path.join(C, 'p39874616847933.jpg')).convert('RGB')
jobs = [
    (psyc, (560, 0, 750, 563), 2, 'z_psyc_right_brick.jpg'),
    (psyc, (180, 0, 700, 70), 2, 'z_psyc_top_band.jpg'),
    (psyc, (560, 380, 750, 563), 3, 'z_psyc_bottom_right.jpg'),
    (psyc, (250, 110, 450, 350), 3, 'z_psyc_windows.jpg'),
    (psyc, (0, 100, 250, 563), 2, 'z_psyc_left.jpg'),
    (peir, (0, 60, 230, 330), 3, 'z_peirce_left.jpg'),
]
for im, box, z, name in jobs:
    c = im.crop(box)
    c = c.resize((c.width * z, c.height * z), Image.LANCZOS)
    p = os.path.join(C, name)
    c.save(p, quality=92)
    print('CROP', p, c.size)
# image column profile: mean brightness per x in the precast zone (y 40..420) to locate joints
g = psyc.convert('L')
w, h = g.size
cols = []
for x in range(w):
    s = 0
    for y in range(40, 120):
        s += g.getpixel((x, y))
    cols.append(s / 80.0)
dark = [x for x in range(1, w - 1) if cols[x] < cols[x - 1] - 0 and cols[x] < cols[x + 1] and cols[x] < 150]
print('PARAPET_ZONE_LOCAL_MINIMA', dark)
print('CROPS_OK')
