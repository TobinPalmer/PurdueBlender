"""Measure the PSYC main-block east face in the 2022 Purdue Events place photo (EVENTS-PSYC-2022).

Step 'crops': gridded 3x zoom crops for reading key pixels + automatic dark-window detection (column/row
intensity runs) + an annotated copy.  Step 'solve': least-squares pinhole camera (no lens distortion,
principal point at the image centre) from hand-read edge pixels with known world geometry (GIS ring corner,
LiDAR coping), then rays through detected window/recess edges are intersected with the east-face plane.
Outputs go to <cache>/research/measure_e/ and audit/psychological_sciences/second_pass/research/.
Usage: python measure_events_e.py crops|solve
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences')
PHOTO = CACHE / 'research' / 'fetch10' / 'p39874616875585.jpg'
OUT = CACHE / 'research' / 'measure_e'
WC = Path(__file__).resolve().parents[4]
RES = WC / 'audit/psychological_sciences/second_pass/research'
W, H = 750, 563
CX, CY = W / 2.0, H / 2.0
# east face of the main block (GIS ring): south end -> north end
E0, E1 = np.array([35.357, -3.324]), np.array([35.395, 16.537])


def grid_crop(im, box, name, z=3):
    x0, y0, x1, y1 = box
    c = im.crop(box).resize(((x1 - x0) * z, (y1 - y0) * z), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for x in range(x0 - x0 % 10, x1 + 1, 10):
        if x < x0:
            continue
        X = (x - x0) * z
        d.line([(X, 0), (X, c.height)], fill=(255, 0, 255) if x % 50 == 0 else (0, 200, 255), width=1)
        if x % 50 == 0:
            d.text((X + 2, 2), str(x), fill=(255, 0, 255))
    for y in range(y0 - y0 % 10, y1 + 1, 10):
        if y < y0:
            continue
        Y = (y - y0) * z
        d.line([(0, Y), (c.width, Y)], fill=(255, 0, 255) if y % 50 == 0 else (0, 200, 255), width=1)
        if y % 50 == 0:
            d.text((2, Y + 2), str(y), fill=(255, 0, 255))
    c.save(OUT / name, quality=90)


def runs(mask, minlen):
    out, s = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and s is None:
            s = i
        elif not m and s is not None:
            if i - s >= minlen:
                out.append((s, i - 1))
            s = None
    return out


def detect_windows(g):
    """Dark narrow windows in the two precast rows: column runs darker than 0.62 x band median."""
    found = []
    for name, (va, vb) in (('upper', (112, 192)), ('lower', (258, 342))):
        band = g[va:vb, :720]
        col = np.percentile(band, 30, axis=0)
        med = np.median(col)
        for a, b in runs(col < 0.62 * med, 8):
            if b - a > 40:
                continue
            core = g[va:vb, a + 2:b - 1].mean(axis=1)
            rr = runs(core < 0.62 * med, 15)
            if not rr:
                continue
            t, btm = max(rr, key=lambda r: r[1] - r[0])
            found.append({'row': name, 'u0': a, 'u1': b, 'v0': va + t, 'v1': va + btm,
                          'uc': (a + b) / 2.0, 'dark_ratio': round(float(core.min() / med), 2)})
    return found


def crops():
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.open(PHOTO).convert('RGB')
    assert im.size == (W, H), im.size
    g = np.asarray(im).astype(float).mean(axis=2)
    for box, nm in (((560, 0, 750, 140), 'g_top_right.jpg'), ((560, 380, 750, 563), 'g_bottom_right.jpg'),
                    ((0, 20, 250, 140), 'g_top_left.jpg'), ((560, 100, 750, 360), 'g_rows_right.jpg'),
                    ((150, 100, 560, 360), 'g_rows_mid.jpg'), ((120, 380, 330, 470), 'g_bottom_mid.jpg'),
                    ((0, 100, 160, 360), 'g_rows_left.jpg')):
        grid_crop(im, box, nm, z=3 if box[2] - box[0] <= 260 else 2)
    for box, nm in (((630, 0, 710, 45), 'g4_ne_top.jpg'), ((0, 40, 50, 150), 'g4_se_top.jpg'),
                    ((200, 15, 280, 60), 'g4_f4_left.jpg')):
        grid_crop(im, box, nm, z=6)
    win = detect_windows(g)
    a = im.copy()
    d = ImageDraw.Draw(a)
    for w in win:
        d.rectangle([w['u0'], w['v0'], w['u1'], w['v1']], outline=(255, 0, 0))
    a.resize((W * 2, H * 2), Image.LANCZOS).save(OUT / 'annot_windows.jpg', quality=88)
    rep = {'photo': str(PHOTO), 'size': [W, H], 'windows': win}
    (OUT / 'detect.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    print('DETECT_OK', len(win))
    for w in win:
        print(w)


# ----------------------------------------------------------------------------- camera solve
ZC = 13.2   # coping top (LiDAR 2018 coping 13.0-13.3 over the main block, research/lidar_analysis.json)
# hand-read pixels (g4_*/g_* gridded crops of the 750x563 photo, +-2 px)
PTS = [((35.357, -3.324, ZC), (7.0, 64.5)),        # SE corner, coping top (g4_se_top)
       ((35.395, 16.537, ZC), (686.0, 25.0)),      # NE corner, coping top (g4_ne_top)
       ((35.395, 16.537, 0.0), (724.0, 521.0))]    # NE corner at grade (g_bottom_right, lean-extrapolated)
EDGES = [((35.357, -3.324), [(8.0, 69.0), (1.0, 147.0)]),                           # SE vertical edge
         ((35.395, 16.537), [(686.0, 32.0), (687.0, 45.0), (716.0, 410.0), (717.0, 419.0)])]   # NE edge
# face features to measure: window outer edges (L/R at mid-row), glass top/bottom, blank recesses, joints
MEAS = {
    'U_W0_L': (59, 165), 'U_W0_R': (80, 165),
    'U_W1_L': (161, 160), 'U_W1_R': (185, 160), 'U_W1_top': (176, 137.5), 'U_W1_bot': (176, 187.5),
    'U_W2_L': (272, 157), 'U_W2_R': (297, 157), 'U_W2_top': (287, 132.5), 'U_W2_bot': (287, 182.5),
    'U_W3_L': (390, 150), 'U_W3_R': (415, 150), 'U_W3_top': (403, 126), 'U_W3_bot': (403, 178.5),
    'U_W4_L': (510, 147), 'U_W4_R': (535, 147), 'U_W4_top': (523, 121), 'U_W4_bot': (523, 174),
    'U_W5_L': (631, 145), 'U_W5_R': (657, 145), 'U_W5_frametop': (644, 118), 'U_W5_glasstop': (644, 128),
    'U_W5_glassbot': (644, 169), 'U_W5_recessbot': (644, 178),
    'U_Rs_L': (15, 165), 'U_Rs_R': (58, 165), 'U_R1_L': (88, 165), 'U_R1_R': (153, 165),
    'U_R2_L': (192, 160), 'U_R2_R': (265, 160), 'U_R3_L': (305, 155), 'U_R3_R': (380, 155),
    'U_R4_L': (422, 150), 'U_R4_R': (500, 150), 'U_R5_L': (545, 147), 'U_R5_R': (622, 147),
    'U_Rn_L': (665, 145), 'U_Rn_R': (690, 145), 'U_R_top_600': (600, 118), 'U_R_bot_600': (600, 175),
    'J_268': (268, 230), 'J_300': (300, 230), 'J_386': (386, 230), 'J_420': (420, 230), 'J_505': (505, 230),
    'J_540': (540, 230), 'J_630': (630, 230), 'J_662': (662, 230),
    'L_W2_L': (268, 303), 'L_W2_R': (295, 303), 'L_W2_top': (281, 276), 'L_W2_bot': (281, 330),
    'L_W3_top': (403, 272.5), 'L_W4_top': (528, 270), 'L_W5_top': (655, 272), 'L_W5_bot': (655, 323),
    'L_R_top_600': (600, 268), 'L_R_bot_600': (600, 333),
    'PC_bot_600': (600, 419), 'PC_bot_716': (716, 419),
    'F1win_L': (653, 455), 'F1win_R': (672, 455), 'F1win_top': (662, 428), 'F1win_bot': (662, 480),
    'box_top': (705, 483), 'box_bot': (705, 495),
}


def cam_axes(p):
    X, Y, Z, yaw, pitch, roll, f, k1 = p
    ps, pt, pr = math.radians(yaw), math.radians(pitch), math.radians(roll)
    F = np.array([math.cos(pt) * math.cos(ps), math.cos(pt) * math.sin(ps), math.sin(pt)])
    R = np.array([math.sin(ps), -math.cos(ps), 0.0])
    U = np.cross(R, F)
    R2 = R * math.cos(pr) + U * math.sin(pr)
    U2 = U * math.cos(pr) - R * math.sin(pr)
    return np.array([X, Y, Z]), F, R2, U2, f, k1


def project(p, P):
    C, F, R, U, f, k1 = cam_axes(p)
    d = np.asarray(P, float) - C
    xu, yu = d @ R / (d @ F), d @ U / (d @ F)
    s = 1 + k1 * (xu * xu + yu * yu)
    return CX + f * xu * s, CY - f * yu * s


def ray(p, u, v):
    C, F, R, U, f, k1 = cam_axes(p)
    xd, yd = (u - CX) / f, (CY - v) / f
    xu, yu = xd, yd
    for _ in range(20):
        s = 1 + k1 * (xu * xu + yu * yu)
        xu, yu = xd / s, yd / s
    return C, F + xu * R + yu * U


def on_face(p, u, v):
    """(s along the face from the south end, z) where the ray through pixel (u, v) meets the east-face plane."""
    C, D = ray(p, u, v)
    t = (E1 - E0) / np.linalg.norm(E1 - E0)
    n = np.array([t[1], -t[0]])
    lam = ((E0 - C[:2]) @ n) / (D[:2] @ n)
    Q = C + lam * D
    return float((Q[:2] - E0) @ t), float(Q[2])


def residuals(p):
    r = []
    for P, (u, v) in PTS:
        pu, pv = project(p, P)
        r += [pu - u, pv - v]
    zs = np.linspace(-3, 20, 93)
    for (x, y), obs in EDGES:
        uv = np.array([project(p, (x, y, z)) for z in zs])
        for u, v in obs:
            r.append(float(np.interp(v, uv[::-1, 1], uv[::-1, 0])) - u)
    return np.array(r)


def solve():
    OUT.mkdir(parents=True, exist_ok=True)
    p = np.array([58.5, 13.0, 1.6, 190.0, 11.0, 0.0, 900.0, 0.0])
    fixed = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else set()
    names = ['X', 'Y', 'Z', 'yaw', 'pitch', 'roll', 'f', 'k1']
    free = [i for i, nm in enumerate(names) if nm not in fixed]
    lam = 1e-2
    for it in range(200):
        r0 = residuals(p)
        J = np.zeros((len(r0), len(free)))
        for j, i in enumerate(free):
            h = 1e-4 * max(1.0, abs(p[i]))
            q = p.copy()
            q[i] += h
            J[:, j] = (residuals(q) - r0) / h
        A = J.T @ J
        step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -J.T @ r0)
        q = p.copy()
        q[free] += step
        if np.sum(residuals(q) ** 2) < np.sum(r0 ** 2):
            p, lam = q, lam * 0.3
        else:
            lam *= 10
        if np.linalg.norm(step) < 1e-7:
            break
    r = residuals(p)
    cam = dict(zip(names, [round(float(x), 4) for x in p]))
    C, F, R, U, f, k1 = cam_axes(p)
    tgt = C + 25.0 * F
    out = {'camera': cam, 'free': [names[i] for i in free], 'rms_px': round(float(np.sqrt(np.mean(r ** 2))), 2),
           'residuals_px': [round(float(x), 2) for x in r], 'blender': {
               'loc': [round(float(x), 3) for x in C], 'target': [round(float(x), 3) for x in tgt],
               'lens_mm_36': round(float(f) * 36.0 / W, 2), 'roll_deg': cam['roll']}}
    meas = {}
    for key, (u, v) in MEAS.items():
        s, z = on_face(p, u, v)
        meas[key] = {'px': [u, v], 's_from_south_m': round(s, 3), 'z_m': round(z, 3)}
    out['face_points'] = meas
    tag = 'solve' + ('_fix_' + '_'.join(sorted(fixed)) if fixed else '')
    (OUT / (tag + '.json')).write_text(json.dumps(out, indent=1), encoding='utf-8')
    RES.mkdir(parents=True, exist_ok=True)
    (RES / ('events_e_' + tag + '.json')).write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('SOLVE_OK', tag, json.dumps({k: out[k] for k in ('camera', 'rms_px', 'blender')}))
    print(json.dumps(out['residuals_px']))
    for k, m in meas.items():
        print(k, m['s_from_south_m'], m['z_m'])


if __name__ == '__main__':
    {'crops': crops, 'solve': solve}[sys.argv[1]]()
