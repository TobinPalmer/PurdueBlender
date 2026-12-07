"""Before/after sheets: for every image name present in both folders, write <out>/ba_<name>.jpg
(left = before, right = after), each panel scaled to fit, total width <= 1600 px.

python before_after.py BEFORE_DIR AFTER_DIR OUT_DIR --before-label "baseline" --after-label "r01"
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('before'); ap.add_argument('after'); ap.add_argument('out')
ap.add_argument('--before-label', default='before'); ap.add_argument('--after-label', default='after')
ap.add_argument('--width', type=int, default=1600)
a = ap.parse_args()
B, A, O = Path(a.before), Path(a.after), Path(a.out)
O.mkdir(parents=True, exist_ok=True)
names = sorted(p.stem for p in A.iterdir() if p.suffix.lower() in ('.png', '.jpg'))
made = []
for n in names:
    pb = next((B / (n + s) for s in ('.png', '.jpg') if (B / (n + s)).exists()), None)
    pa = next((A / (n + s) for s in ('.png', '.jpg') if (A / (n + s)).exists()), None)
    if not pb or not pa:
        continue
    ib, ia = Image.open(pb).convert('RGB'), Image.open(pa).convert('RGB')
    pw = a.width // 2
    ib.thumbnail((pw, 2000)); ia.thumbnail((pw, 2000))
    h = max(ib.height, ia.height) + 20
    sh = Image.new('RGB', (2 * pw, h), (20, 20, 20))
    sh.paste(ib, (0, 20)); sh.paste(ia, (pw, 20))
    d = ImageDraw.Draw(sh)
    d.text((6, 4), '%s: %s' % (a.before_label, pb.name), fill=(255, 255, 0))
    d.text((pw + 6, 4), '%s: %s' % (a.after_label, pa.name), fill=(255, 255, 0))
    out = O / ('ba_%s.jpg' % n)
    sh.save(out, quality=85)
    made.append(out.name)
print('BEFORE_AFTER', len(made), made)
