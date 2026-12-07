# Hicks Library second pass - hi-res PHYS23 photo vs matched render, aligned detail pairs (PIL + numpy).
# The photo is left untouched. The pinhole render (phys23 view, any scale) is warped into the photo's radial
# geometry: the radial_zb fit (f 253.47 px, k1 0.21917 at 616x409) scaled to the photo width (x3.117 for 1920 px).
# python hires_pairs.py PHOTO RENDER OUT_DIR [--tag r02] [--k1 0.21917]
import os, argparse
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('photo'); ap.add_argument('render'); ap.add_argument('out_dir')
ap.add_argument('--f616', type=float, default=253.47); ap.add_argument('--k1', type=float, default=0.21917233392660534)
ap.add_argument('--tag', default='')
a = ap.parse_args()
os.makedirs(a.out_dir, exist_ok=True)
ph = Image.open(a.photo).convert('RGB'); W0, H0 = ph.size
f = a.f616 * W0 / 616.0
rd = Image.open(a.render).convert('RGB'); s = rd.size[0] / float(W0)
R = np.asarray(rd).astype(np.float32)
cx, cy = W0 / 2.0, H0 / 2.0
uu, vv = np.meshgrid(np.arange(W0) + 0.5, np.arange(H0) + 0.5)
xo = (uu - cx) / f; yo = (cy - vv) / f; ro = np.sqrt(xo ** 2 + yo ** 2)
ri = ro.copy()
for _ in range(8):
    g = ri + a.k1 * ri ** 3 - ro; ri = ri - g / (1 + 3 * a.k1 * ri ** 2)
sc = np.where(ro > 1e-9, ri / np.maximum(ro, 1e-9), 1.0)
ur = (cx + f * xo * sc) * s - 0.5; vr = (cy - f * yo * sc) * s - 0.5
x0 = np.clip(np.floor(ur).astype(int), 0, R.shape[1] - 2); y0 = np.clip(np.floor(vr).astype(int), 0, R.shape[0] - 2)
fx = np.clip(ur - x0, 0, 1)[..., None]; fy = np.clip(vr - y0, 0, 1)[..., None]
Wp = (R[y0, x0] * (1 - fx) * (1 - fy) + R[y0, x0 + 1] * fx * (1 - fy) + R[y0 + 1, x0] * (1 - fx) * fy
      + R[y0 + 1, x0 + 1] * fx * fy)
warped = Image.fromarray(np.clip(Wp, 0, 255).astype(np.uint8))
warped.save(os.path.join(a.out_dir, 'warped_full.jpg'), quality=88)
bl = Image.blend(ph, warped, 0.5); bl.thumbnail((1600, 1600)); bl.save(os.path.join(a.out_dir, 'blend_full.jpg'), quality=85)
# detail boxes in hi-res photo pixels (1920x1278), same boxes as the r02 research crops
BOX = {'toecap': (860, 1060, 1080, 1270, 4), 'hipmid': (800, 760, 1140, 1010, 3), 'hiptop': (880, 540, 1070, 700, 4),
       'eslot': (380, 560, 580, 720, 4), 'nface': (960, 500, 1420, 720, 2), 'edoor': (540, 500, 850, 780, 3),
       'toe_left': (340, 860, 700, 1060, 3), 'toe_right': (1250, 840, 1680, 1060, 3), 'ecorner_top': (380, 420, 620, 640, 4)}
for tag, (l, t, r, b, up) in BOX.items():
    up = min(up, max(1, int(1000 // (r - l))))
    pc = ph.crop((l, t, r, b)); rc = warped.crop((l, t, r, b))
    pc = pc.resize((pc.width * up, pc.height * up), Image.LANCZOS); rc = rc.resize((rc.width * up, rc.height * up), Image.LANCZOS)
    sh = Image.new('RGB', (pc.width * 2 + 8, pc.height + 22), (20, 20, 20))
    sh.paste(pc, (0, 22)); sh.paste(rc, (pc.width + 8, 22))
    d = ImageDraw.Draw(sh)
    d.text((4, 4), 'PHYS23 hi-res photo %s box %s' % (tag, (l, t, r, b)), fill=(255, 255, 0))
    d.text((pc.width + 12, 4), 'render %s warped to photo lens' % a.tag, fill=(255, 255, 0))
    sh.save(os.path.join(a.out_dir, 'hp_%s.jpg' % tag), quality=90)
print('HIRES_PAIRS_DONE', a.out_dir, 'f', round(f, 2), 'scale', round(s, 4))
