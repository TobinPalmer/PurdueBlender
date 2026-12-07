"""Camera fits for the 2007 aerial obliques of PSYC (research lead's crops in
audit/psychological_sciences/second_pass/sources/), for matched views in render_matched.py.

Step 'crops': gridded zooms (10 px grid, labels every 50 px, crop-pixel coordinates) of chosen regions, for reading
known building points by hand -> <cache>/research/aerial_fit/.
Step 'solve': least-squares pinhole camera per image (principal point at the crop centre, no distortion, roll fitted)
from hand-read pixels of known model points (GIS ring corners, LiDAR heights, measured window rows); prints the
Blender camera (loc, target, lens for a 36 mm sensor width, roll) and per-point residuals ->
audit/psychological_sciences/second_pass/research/aerial_cam_fits.json.
The fitted cameras are ESTIMATES (hand-read pixels +-3 px on 2x-3.5x upscaled crops).
Usage: python fit_aerial_cams.py crops|solve
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(__file__).resolve().parents[4]
SRC = WC / 'audit/psychological_sciences/second_pass/sources'
RES = WC / 'audit/psychological_sciences/second_pass/research'
CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences')
OUT = CACHE / 'research' / 'aerial_fit'

IMAGES = {
    'EARCH-2618': 'EARCH-2618_2007_psyc_sw2_crop_x3p5.jpg',
    'EARCH-2621': 'EARCH-2621_psyc_ne_crop_x2.jpg',
    'EARCH-2617': 'EARCH-2617_psyc_south_courtyard_crop_x3.jpg',
}
REGIONS = {
    'EARCH-2618': [((820, 440, 1040, 660), 3), ((150, 420, 430, 660), 3), ((380, 520, 860, 660), 2)],
    'EARCH-2621': [((500, 380, 960, 680), 2), ((640, 180, 1040, 480), 2), ((1000, 120, 1440, 360), 2)],
    'EARCH-2617': [],
}


def grid_crop(im, box, name, z):
    x0, y0, x1, y1 = box
    c = im.crop(box).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for x in range(x0 - x0 % 10, x1 + 1, 10):
        if x < x0:
            continue
        X = (x - x0) * z
        d.line([(X, 0), (X, c.height)], fill=(255, 0, 255) if x % 50 == 0 else (0, 200, 255), width=1)
        if x % 50 == 0:
            d.text((X + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(y0 - y0 % 10, y1 + 1, 10):
        if y < y0:
            continue
        Y = (y - y0) * z
        d.line([(0, Y), (c.width, Y)], fill=(255, 0, 255) if y % 50 == 0 else (0, 200, 255), width=1)
        if y % 50 == 0:
            d.text((2, Y + 2), str(y), fill=(255, 255, 0))
    c.save(OUT / name, quality=90)


def crops():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, fn in IMAGES.items():
        im = Image.open(SRC / fn).convert('RGB')
        print(key, fn, im.size)
        for k, (box, z) in enumerate(REGIONS.get(key, [])):
            nm = f'{key}_g{k}_{box[0]}_{box[1]}_{box[2]}_{box[3]}.jpg'
            grid_crop(im, box, nm, z)
            print('  wrote', nm)
    print('CROPS_OK')


# ---------------- solve ----------------
# Hand-read crop pixels (u, v) of model points (x, y, z) in the asset frame: GIS ring corners, LiDAR-fitted heights
# (main parapet 13.2, NE strip 16.4, 4th-floor coping 17.5, penthouse 20.31), measured window rows (glass centres
# 5.70 / 9.86, S-face windows x = 0.427 + 3.27 k).  sigma = reading uncertainty in crop px.
FITS = {
    'EARCH-2618': {
        'size': (1190, 770), 'init': dict(target=(16.0, 2.0, 10.0), az=180.0, dep=22.0, D=500.0, s=15.9),
        'pts': [
            (457, 680, 3.697, -3.2547, 9.86, 3, 'S face upper-row window k=1'),
            (665, 680, 16.777, -3.2830, 9.86, 3, 'S face upper-row window k=5'),
            (925, 680, 33.127, -3.3109, 9.86, 3, 'S face upper-row window k=10'),
            (456, 740, 3.697, -3.2547, 5.70, 3, 'S face lower-row window k=1'),
            (923, 740, 33.127, -3.3109, 5.70, 3, 'S face lower-row window k=10'),
            (1020, 499, 38.85, 16.53, 16.40, 4, 'NE strip SE top corner'),
            (845, 537, 28.6, 0.4, 17.5, 4, '4th floor SE top corner'),
            (963, 548, 35.395, 16.537, 13.2, 5, 'main roof NE inner corner (E parapet meets NE strip)'),
            (962, 637, 35.357, -3.324, 13.2, 5, 'S face SE top corner'),
        ]},
    'EARCH-2621': {
        'size': (1440, 980), 'init': dict(target=(14.0, 8.0, 12.0), az=50.0, dep=15.0, D=500.0, s=18.7),
        'pts': [
            (520, 427, 35.357, -3.324, 13.2, 4, 'E face SE top corner'),
            (737.5, 452.5, 38.858, 16.53, 16.4, 4, 'NE strip SE top corner'),
            (798.5, 462.5, 38.858, 20.76, 16.4, 6, 'NE strip NE top corner'),
            (670, 326.5, 28.6, 0.4, 17.5, 4, '4th floor SE top corner'),
            (1042.5, 147.5, -2.94, -1.0, 20.31, 4, 'penthouse SE top corner'),
            (1150, 157.5, -2.94, 7.6, 20.31, 5, 'penthouse NE top corner'),
            (1200, 151, -7.75, 7.6, 20.31, 5, 'penthouse NW top corner'),
            (1150, 217.5, -2.94, 7.6, 17.0, 6, 'penthouse NE corner at the 4th-floor deck'),
            (1310, 251.5, -3.0, 19.3, 17.5, 6, '4th floor east part NW top corner (brick west part starts)'),
        ]},
}
F4 = [(-13.02, -7.6), (-3.0, -7.6), (-3.0, 0.4), (28.6, 0.4), (28.6, 19.95), (5.5, 19.95), (5.5, 19.3), (-3.0, 19.3),
      (-3.0, 20.94), (-13.02, 20.94)]
LINES = ([[(x, y, 17.5) for x, y in F4 + F4[:1]],
          [(x, y, 20.31) for x, y in [(-7.75, -1.0), (-2.94, -1.0), (-2.94, 7.6), (-7.75, 7.6), (-7.75, -1.0)]],
          [(x, y, 16.4) for x, y in [(28.1, 16.53), (38.858, 16.53), (38.858, 20.76), (28.1, 20.76), (28.1, 16.53)]],
          [(-3.06, -3.25, 13.2), (35.357, -3.324, 13.2), (35.395, 16.537, 13.2)],
          [(38.858, 16.53, 16.4), (38.858, 16.53, 2.5)], [(-2.94, 7.6, 20.31), (-2.94, 7.6, 17.0)]]
         + [[(-3.06, -3.25, z), (35.357, -3.324, z), (35.395, 16.537, z)] for z in (5.70, 9.86, 2.49)])


def basis(yaw, pitch, roll):
    """yaw = view bearing (deg, 0 = +y north, 90 = +x east), pitch (deg, <0 down), roll about the view axis
    (deg, = Blender local-Z rotation applied after sp_render.cam_at)."""
    a, b, t = map(math.radians, (yaw, pitch, roll))
    F = np.array([math.cos(b) * math.sin(a), math.cos(b) * math.cos(a), math.sin(b)])
    R0 = np.cross(F, [0.0, 0.0, 1.0])
    R0 /= np.linalg.norm(R0)
    U0 = np.cross(R0, F)
    return F, math.cos(t) * R0 + math.sin(t) * U0, -math.sin(t) * R0 + math.cos(t) * U0


def project(p, P, W, H):
    F, R, U = basis(p[3], p[4], p[5])
    d = np.asarray(P, float) - p[:3]
    zc = d @ F
    return np.stack([W / 2 + p[6] * (d @ R) / zc, H / 2 - p[6] * (d @ U) / zc], 1)


def lm(p, mask, P, obs, sig, W, H, it=400):
    scale = np.array([5.0, 5.0, 5.0, 0.05, 0.05, 0.05, 50.0])
    idx = np.where(mask)[0]

    def res(q):
        return ((project(q, P, W, H) - obs) / sig[:, None]).ravel()
    r = res(p)
    cost, lam = r @ r, 1e-2
    for _ in range(it):
        J = np.zeros((r.size, idx.size))
        for j, k in enumerate(idx):
            dq = np.zeros(7)
            dq[k] = scale[k] * 1e-3
            J[:, j] = (res(p + dq) - res(p - dq)) / (2 * dq[k]) * scale[k]
        A, g = J.T @ J, J.T @ r
        improved = False
        while lam < 1e10:
            step = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), g) * scale[idx]
            q = p.copy()
            q[idx] += step
            rq = res(q)
            if rq @ rq < cost:
                p, r, cost, lam, improved = q, rq, rq @ rq, max(lam / 3, 1e-12), True
                break
            lam *= 4
        if not improved or np.abs(step / scale[idx]).max() < 1e-10:
            break
    return p


def solve():
    RES.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out = {'method': 'fit_aerial_cams.py solve: pinhole, principal point at the crop centre, no distortion, '
                     'Levenberg-Marquardt on hand-read crop pixels (sigma-weighted); ESTIMATE', 'fits': {}}
    for key, spec in FITS.items():
        W, H = spec['size']
        pts = spec['pts']
        obs = np.array([[q[0], q[1]] for q in pts], float)
        P = np.array([[q[2], q[3], q[4]] for q in pts], float)
        sig = np.array([q[5] for q in pts], float)
        ini = spec['init']
        T = np.array(ini['target'])
        az, dep = math.radians(ini['az']), math.radians(ini['dep'])
        C = T + ini['D'] * np.array([math.sin(az) * math.cos(dep), math.cos(az) * math.cos(dep), math.sin(dep)])
        p = np.array([*C, (ini['az'] + 180.0) % 360.0, -ini['dep'], 0.0, ini['s'] * ini['D']])
        for m in ([0, 0, 0, 1, 1, 0, 0], [0, 0, 0, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1]):
            p = lm(p, np.array(m, bool), P, obs, sig, W, H)
        uv = project(p, P, W, H)
        d = uv - obs
        rms = float(np.sqrt((d ** 2).sum(1).mean()))
        F, R, U = basis(p[3], p[4], p[5])
        dist = float(np.linalg.norm(P.mean(0) - p[:3]))
        rec = {'image': IMAGES[key], 'size': [W, H], 'n_points': len(pts), 'rms_px': round(rms, 2),
               'max_px': round(float(np.sqrt((d ** 2).sum(1)).max()), 2),
               'loc': [round(float(v), 3) for v in p[:3]],
               'target': [round(float(v), 3) for v in p[:3] + F * dist],
               'lens_mm_36w': round(float(p[6]) * 36.0 / W, 3), 'f_px': round(float(p[6]), 1),
               'yaw_deg': round(float(p[3]), 3), 'pitch_deg': round(float(p[4]), 3), 'roll_deg': round(float(p[5]), 3),
               'distance_m': round(dist, 1),
               'points': [{'label': q[6], 'obs': [q[0], q[1]], 'xyz': [q[2], q[3], q[4]], 'sigma': q[5],
                           'fit': [round(float(a), 1) for a in uv[i]], 'res_px': round(float(np.hypot(*d[i])), 2)}
                          for i, q in enumerate(pts)]}
        out['fits'][key] = rec
        print(key, 'rms', rec['rms_px'], 'max', rec['max_px'], 'loc', rec['loc'], 'target', rec['target'],
              'lens', rec['lens_mm_36w'], 'roll', rec['roll_deg'], 'dist', rec['distance_m'])
        for q in rec['points']:
            print('   %6.2f px  %s' % (q['res_px'], q['label']))
        im = Image.open(SRC / IMAGES[key]).convert('RGB')
        dr = ImageDraw.Draw(im)
        for ln in LINES:
            xy = project(p, ln, W, H)
            dr.line([tuple(v) for v in xy], fill=(255, 40, 40), width=1)
        for i in range(len(pts)):
            x, y = obs[i]
            dr.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(0, 255, 0), width=2)
            x, y = uv[i]
            dr.line([(x - 6, y), (x + 6, y)], fill=(255, 255, 0), width=2)
            dr.line([(x, y - 6), (x, y + 6)], fill=(255, 255, 0), width=2)
        im.save(OUT / f'{key}_fit_overlay.jpg', quality=90)
    (RES / 'aerial_cam_fits.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('SOLVE_OK', len(out['fits']))


if __name__ == '__main__':
    {'crops': crops, 'solve': solve}[sys.argv[1]]()
