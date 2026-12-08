"""cam_fit.py <points.json> <out_dir> [view ...]
Fit a pinhole camera (Blender convention) to hand-picked photo correspondences and draw an overlay.

points.json: {"views": {name: {"image": ABS path, "size": [W, H], "init": [x, y, z, hdg, pitch, roll, lens],
              "fixed": [param names], "points": [[label, u, v, z, px, py], ...]}}}
  u, v, z = building grid frame (builder / render_matched UV()); v = "arc" -> on the south arc at u;
  px, py = pixels in the image at `size`.
Camera: location (x, y, z) campus local; rotation = Rz(-hdg) Rx(90 + pitch) Rz(roll) (deg; hdg 0 = +y, 90 = +x);
sensor fit horizontal, 36 mm; optional lens shift sx, sy (Blender shift_x / shift_y, fitted only when `init` has
9 values). Fit = Levenberg-Marquardt on pixel residuals (numeric Jacobian).
Writes <out_dir>/<view>_overlay.jpg (photo + projected model lines; red = picked, green = projected points)
and <out_dir>/camera_fit.json (parameters, rms and per-point residuals). Read-only on the photos.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

T = math.radians(-1.968)
CT, ST = math.cos(T), math.sin(T)
CEN, RAD = (45.675, -267.390), 273.434
NAMES = ['x', 'y', 'z', 'hdg', 'pitch', 'roll', 'lens', 'sx', 'sy']


def UV(u, v, z):
    return np.array([14.0 + CT * u - ST * v, -570.0 + ST * u + CT * v, z])


def v_arc(u):
    return CEN[1] + math.sqrt(RAD * RAD - (u - CEN[0]) ** 2)


def rot(h, p, r):
    h, p, r = (math.radians(a) for a in (h, p, r))
    rz = np.array([[math.cos(-h), -math.sin(-h), 0], [math.sin(-h), math.cos(-h), 0], [0, 0, 1]])
    a = math.radians(90.0) + p
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    rr = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return rz @ rx @ rr


def project(prm, P, W, H):
    """P: (n, 3) campus local -> (n, 2) pixels; points behind the camera -> nan."""
    R = rot(prm[3], prm[4], prm[5])
    pc = (np.asarray(P) - prm[:3]) @ R          # rows: R^T (P - C)
    f = prm[6] / 36.0 * W
    d = -pc[:, 2]
    sx, sy = (prm[7], prm[8]) if len(prm) > 8 else (0.0, 0.0)
    out = np.stack([W / 2 + f * pc[:, 0] / d - sx * W, H / 2 - f * pc[:, 1] / d + sy * W], axis=1)
    out[d <= 0.1] = np.nan
    return out


def fit(init, fixed, P, obs, W, H, iters=200):
    p = np.array(list(init) + [0.0] * (len(NAMES) - len(init)), float)
    fixed = list(fixed) + [n for n in ('sx', 'sy') if len(init) <= NAMES.index(n)]
    free = [i for i, n in enumerate(NAMES) if n not in fixed]
    lam = 1e-3

    def res(q):
        return (project(q, P, W, H) - obs).ravel()

    r = res(p)
    for _ in range(iters):
        J = np.zeros((r.size, len(free)))
        for j, i in enumerate(free):
            dq = p.copy()
            step = 1e-4 * max(1.0, abs(p[i]))
            dq[i] += step
            J[:, j] = (res(dq) - r) / step
        A, g = J.T @ J, J.T @ r
        while True:
            delta = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            q = p.copy()
            q[free] += delta
            rq = res(q)
            if np.all(np.isfinite(rq)) and rq @ rq < r @ r:
                p, r, lam = q, rq, lam * 0.3
                break
            lam *= 10
            if lam > 1e8:
                return p, r
        if np.max(np.abs(delta)) < 1e-7:
            break
    return p, r


def model_lines():
    """Key edges of the r01 massing (grid frame): list of (rgb, [(u, v, z), ...]). Hidden lines are drawn too."""
    L = []
    S, BAY, SIDE, LET = (0, 255, 255), (0, 200, 0), (255, 140, 0), (255, 255, 255)
    br = [7.062, 10.8, 14.3, 18.078, 22.334, 26.59, 28.9, 31.2, 35.102, 39.358, 43.614, 47.87, 52.126, 56.382,
          60.3, 62.584, 64.894, 69.15, 73.406, 77.184, 80.684, 84.849]
    for z in (0.0, 12.55):
        L.append((S, [(3.35, 24.4, z)] + [(u, v_arc(u), z) for u in br] + [(88.588, 24.4, z)]))
    for u in (7.062, 84.849):
        L.append((S, [(u, v_arc(u), 0.0), (u, v_arc(u), 12.55)]))
    for k in range(7):                                       # tall bays + door-head band
        c = 32.974 + 4.256 * k
        u0, u1 = c - 1.42, c + 1.42
        L.append((BAY, [(u0, v_arc(u0), 0.15), (u0, v_arc(u0), 10.2), (u1, v_arc(u1), 10.2), (u1, v_arc(u1), 0.15)]))
        L.append((BAY, [(u0, v_arc(u0), 2.6), (u1, v_arc(u1), 2.6)]))
    for c in (15.950, 20.206, 24.462, 67.022, 71.278, 75.534):        # side bays (modeler_measurements.md 8)
        u0, u1 = c - 1.42, c + 1.42
        L.append((SIDE, [(u0, v_arc(u0), 0.0), (u0, v_arc(u0), 5.25), (u1, v_arc(u1), 5.25), (u1, v_arc(u1), 0.0)]))
    L.append((LET, [(35.8, v_arc(35.8), 10.62), (55.7, v_arc(55.7), 10.62), (55.7, v_arc(55.7), 11.06),
                    (35.8, v_arc(35.8), 11.06), (35.8, v_arc(35.8), 10.62)]))
    boxes = [((16.25, 24.38, 59.7, 37.45), 16.3, 21.4, (255, 255, 0)), ((59.5, 24.38, 85.65, 37.6), 16.3, 24.5,
             (255, 0, 255)), ((62.0, 6.65, 85.0, 24.6), 12.55, 13.92, (160, 160, 255)),
             ((-0.936, 28.8, 4.166, 39.25), 0.0, 15.0, (255, 80, 80)), ((87.55, 28.7, 92.73, 39.0), 0.0, 15.0,
                                                                        (255, 80, 80))]
    for (a, b, c, d), z0, z1, col in boxes:
        ring = [(a, b), (c, b), (c, d), (a, d), (a, b)]
        L.append((col, [(x, y, z1) for x, y in ring]))
        for x, y in ring[:4]:
            L.append((col, [(x, y, z0), (x, y, z1)]))
    L.append(((230, 230, 230), [(3.35, 24.4, 16.3), (88.588, 24.4, 16.3), (89.141, 27.534, 16.3)]))
    return L


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    want = sys.argv[3:] or list(cfg['views'])
    jpath = os.path.join(out, 'camera_fit.json')
    allres = json.load(open(jpath)) if os.path.exists(jpath) else {}
    for name in want:
        V = cfg['views'][name]
        W, H = V['size']
        pts = V['points']
        P = np.array([UV(u, v_arc(u) if v == 'arc' else v, z) for _, u, v, z, _, _ in pts])
        obs = np.array([[px, py] for *_, px, py in pts], float)
        p, r = fit(V['init'], V.get('fixed', []), P, obs, W, H)
        rr = r.reshape(-1, 2)
        rms = float(math.sqrt(np.mean(np.sum(rr ** 2, axis=1))))
        allres[name] = {'params': dict(zip(NAMES, [round(float(a), 4) for a in p])), 'rms_px': round(rms, 2),
                        'n_points': len(pts), 'fixed': V.get('fixed', []), 'image': os.path.basename(V['image']),
                        'size': [W, H],
                        'residuals_px': {pts[i][0]: [round(float(a), 1) for a in rr[i]] for i in range(len(pts))}}
        print(name, 'rms %.2f px' % rms, ' '.join('%s=%.3f' % kv for kv in zip(NAMES, p)))
        for i in np.argsort(-np.hypot(rr[:, 0], rr[:, 1]))[:5]:
            print('   worst', pts[i][0], [round(float(a), 1) for a in rr[i]])
        im = Image.open(V['image']).convert('RGB').resize((W, H))
        dr = ImageDraw.Draw(im)
        for col, line in model_lines():
            q = project(p, np.array([UV(*t) for t in line]), W, H)
            for a, b in zip(q[:-1], q[1:]):
                if np.all(np.isfinite(a)) and np.all(np.isfinite(b)):
                    dr.line([tuple(a), tuple(b)], fill=col, width=2)
        for lab, u, v, z, px, py in V.get('checks', []):
            c = project(p, np.array([UV(u, v_arc(u) if v == 'arc' else v, z)]), W, H)[0]
            print('   check', lab, 'picked', (px, py), 'model', [round(float(a), 1) for a in c],
                  'diff', [round(float(c[0] - px), 1), round(float(c[1] - py), 1)] if px is not None else '')
            allres[name].setdefault('checks_px', {})[lab] = {'picked': [px, py],
                                                             'model': [round(float(a), 1) for a in c]}
            if px is not None:
                dr.rectangle([px - 5, py - 5, px + 5, py + 5], outline=(255, 0, 255), width=2)
        q = project(p, P, W, H)
        for (px, py), (qx, qy) in zip(obs, q):
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(255, 0, 0), width=2)
            dr.ellipse([qx - 2, qy - 2, qx + 2, qy + 2], fill=(0, 255, 0))
        im.save(os.path.join(out, name + '_overlay.jpg'), quality=88)
    json.dump(allres, open(jpath, 'w'), indent=1)


if __name__ == '__main__':
    main()
