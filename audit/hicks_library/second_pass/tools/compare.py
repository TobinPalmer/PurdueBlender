# Hicks Library second pass - photo vs matched render comparison (PIL + numpy).
# The photo is left untouched; the pinhole render is warped into the photo's radial geometry
# (fit radial_zb: f 253.47 px, k1 0.21917, principal point at image centre, 616x409).
# python compare.py PHOTO RENDER OUT.jpg [--label TEXT] [--up 2]
import sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('photo'); ap.add_argument('render'); ap.add_argument('out')
ap.add_argument('--f', type=float, default=253.47); ap.add_argument('--k1', type=float, default=0.21917233392660534)
ap.add_argument('--up', type=int, default=2); ap.add_argument('--label', default='')
a = ap.parse_args()

ph = Image.open(a.photo).convert('RGB'); W0, H0 = ph.size
rd = Image.open(a.render).convert('RGB'); s = rd.size[0] / float(W0)
R = np.asarray(rd).astype(np.float32)
cx, cy = W0 / 2.0, H0 / 2.0
uu, vv = np.meshgrid(np.arange(W0) + 0.5, np.arange(H0) + 0.5)
xo = (uu - cx) / a.f; yo = (cy - vv) / a.f; ro = np.sqrt(xo ** 2 + yo ** 2)
ri = ro.copy()
for _ in range(8):
    g = ri + a.k1 * ri ** 3 - ro; ri = ri - g / (1 + 3 * a.k1 * ri ** 2)
sc = np.where(ro > 1e-9, ri / np.maximum(ro, 1e-9), 1.0)
xi, yi = xo * sc, yo * sc
ur = (cx + a.f * xi) * s - 0.5; vr = (cy - a.f * yi) * s - 0.5
x0 = np.clip(np.floor(ur).astype(int), 0, R.shape[1] - 2); y0 = np.clip(np.floor(vr).astype(int), 0, R.shape[0] - 2)
fx = np.clip(ur - x0, 0, 1)[..., None]; fy = np.clip(vr - y0, 0, 1)[..., None]
Wp = (R[y0, x0] * (1 - fx) * (1 - fy) + R[y0, x0 + 1] * fx * (1 - fy) + R[y0 + 1, x0] * (1 - fx) * fy
      + R[y0 + 1, x0 + 1] * fx * fy)
warped = Image.fromarray(np.clip(Wp, 0, 255).astype(np.uint8))
up = a.up
P2 = ph.resize((W0 * up, H0 * up), Image.LANCZOS); R2 = warped.resize((W0 * up, H0 * up), Image.LANCZOS)
blend = Image.blend(P2, R2, 0.5)
edges = R2.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
ov = P2.copy(); red = Image.new('RGB', ov.size, (255, 30, 30)); ov.paste(red, (0, 0), edges)
Wt, Ht = P2.size
sheet = Image.new('RGB', (Wt * 2 + 10, Ht * 2 + 40), (20, 20, 20))
for im, (x, y), t in ((P2, (0, 40), 'PHYS23 photo (unaltered)'), (R2, (Wt + 10, 40), 'render warped to photo lens (k1)'),
                      (blend, (0, Ht + 40), '50% blend'), (ov, (Wt + 10, Ht + 40), 'render edges on photo')):
    sheet.paste(im, (x, y)); ImageDraw.Draw(sheet).text((x + 6, y + 6), t, fill=(255, 255, 0))
ImageDraw.Draw(sheet).text((6, 10), a.label, fill=(255, 255, 255))
if sheet.size[0] > 2048:
    k = 2048.0 / sheet.size[0]; sheet = sheet.resize((2048, int(sheet.size[1] * k)), Image.LANCZOS)
sheet.save(a.out, quality=88)
def mean(img, box):
    return [round(float(v), 1) for v in np.asarray(img.crop(box)).reshape(-1, 3).mean(0)]
stats = {'wall_left': [mean(ph, (175, 95, 280, 160)), mean(warped, (175, 95, 280, 160))],
         'wall_right': [mean(ph, (340, 70, 470, 150)), mean(warped, (340, 70, 470, 150))],
         'berm_left': [mean(ph, (190, 250, 270, 300)), mean(warped, (190, 250, 270, 300))],
         'berm_right': [mean(ph, (360, 250, 450, 300)), mean(warped, (360, 250, 450, 300))],
         'lawn': [mean(ph, (20, 330, 120, 400)), mean(warped, (20, 330, 120, 400))]}
print('COMPARE_STATS photo/render', stats)
