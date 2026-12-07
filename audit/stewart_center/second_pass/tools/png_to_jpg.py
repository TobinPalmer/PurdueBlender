"""Copy a render folder into the audit tree as JPEG (keeps the repo light; PNG masters stay in the cache).

python audit/stewart_center/second_pass/tools/png_to_jpg.py <src dir with *.png> <dst dir> [quality=90]
Also copies any *.json (render metadata) unchanged.
"""
import os
import shutil
import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
q = int(sys.argv[3]) if len(sys.argv) > 3 else 90
os.makedirs(dst, exist_ok=True)
n = 0
for fn in sorted(os.listdir(src)):
    p = os.path.join(src, fn)
    if fn.lower().endswith('.png'):
        Image.open(p).convert('RGB').save(os.path.join(dst, fn[:-4] + '.jpg'), quality=q)
        n += 1
    elif fn.lower().endswith('.json'):
        shutil.copy2(p, os.path.join(dst, fn))
print('JPG', n, '->', dst)
