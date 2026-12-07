"""Fit a level matched camera (pitch 0, roll 0, lens shift) to image/model point pairs.

usage: python camfit2.py <spec.json> [--overlay <photo> <out.jpg>]

spec: {"W": 2000, "H": 1128, "pts": [[u, v, X, Y, Z, weight?, "label"?], ...],
       "init": {"x": [lo, hi], "y": [lo, hi], "z": [lo, hi], "heading": [lo, hi], "hfov": [lo, hi]},
       "fix": {"z": 1.7}}   # optional fixed parameters
Model points in research-local metres (x east, y north, z up). Projection (Blender, sensor fit
horizontal): u = W/2 + f*xc/zc, v = H/2 + shift_y*W - f*yc/zc.
Prints the best solution and residuals; writes <spec>_fit.json next to the spec.
"""
import json
import math
import sys

import numpy as np

NAMES = ['x', 'y', 'z', 'heading', 'f', 'shift_y']


def project(p, P, W, H):
    x, y, z, hd, f, s = p
    b = math.radians(hd)
    F = np.array([math.sin(b), math.cos(b), 0.0])
    R = np.array([math.cos(b), -math.sin(b), 0.0])
    d = P - np.array([x, y, z])
    zc = d @ F
    xc = d @ R
    yc = d[:, 2]
    zc = np.where(np.abs(zc) < 1e-6, 1e-6, zc)
    return np.stack([W / 2 + f * xc / zc, H / 2 + s * W - f * yc / zc], 1), zc


def resid(p, P, UV, w, W, H):
    q, zc = project(p, P, W, H)
    r = (q - UV) * w[:, None]
    pen = np.where(zc < 1.0, 1e4, 0.0)
    return np.concatenate([r.ravel(), pen])


def lm(p0, free, P, UV, w, W, H, iters=200):
    p = p0.copy()
    lam = 1e-2
    r = resid(p, P, UV, w, W, H)
    c = r @ r
    for _ in range(iters):
        J = np.zeros((len(r), len(free)))
        for j, k in enumerate(free):
            h = 1e-4 * max(1.0, abs(p[k]))
            pp = p.copy()
            pp[k] += h
            J[:, j] = (resid(pp, P, UV, w, W, H) - r) / h
        A = J.T @ J
        g = J.T @ r
        improved = False
        for _ in range(10):
            try:
                dp = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g)
            except np.linalg.LinAlgError:
                lam *= 10
                continue
            pn = p.copy()
            pn[free] += dp
            rn = resid(pn, P, UV, w, W, H)
            cn = rn @ rn
            if cn < c:
                p, r, c = pn, rn, cn
                lam = max(lam / 3, 1e-9)
                improved = True
                break
            lam *= 10
        if not improved or np.abs(dp).max() < 1e-7:
            break
    return p, c


def main():
    spec_path = sys.argv[1]
    S = json.load(open(spec_path))
    W, H = S['W'], S['H']
    pts = S['pts']
    UV = np.array([[q[0], q[1]] for q in pts], float)
    P = np.array([[q[2], q[3], q[4]] for q in pts], float)
    w = np.array([q[5] if len(q) > 5 and not isinstance(q[5], str) else 1.0 for q in pts], float)
    labels = [q[-1] if isinstance(q[-1], str) else str(i) for i, q in enumerate(pts)]
    ini = S['init']
    fix = S.get('fix', {})
    rng = np.random.default_rng(1)
    best = None
    for _ in range(S.get('restarts', 400)):
        hf = rng.uniform(*ini['hfov'])
        p0 = np.array([rng.uniform(*ini['x']), rng.uniform(*ini['y']), rng.uniform(*ini['z']),
                       rng.uniform(*ini['heading']), W / 2 / math.tan(math.radians(hf) / 2),
                       rng.uniform(-0.15, 0.25)])
        for k, v in fix.items():
            p0[NAMES.index(k)] = v
        free = [i for i, n in enumerate(NAMES) if n not in fix]
        p, c = lm(p0, free, P, UV, w, W, H)
        if best is None or c < best[1]:
            best = (p, c)
    p, c = best
    q, zc = project(p, P, W, H)
    err = np.linalg.norm(q - UV, axis=1)
    hfov = math.degrees(2 * math.atan(W / 2 / p[4]))
    out = dict(zip(NAMES, [round(float(v), 4) for v in p]))
    out.update(hfov=round(hfov, 3), aspect=H / W, rms_px=round(float(np.sqrt((err ** 2).mean())), 2),
               residuals={labels[i]: [round(float(q[i, 0]), 1), round(float(q[i, 1]), 1),
                                      round(float(err[i]), 1)] for i in range(len(pts))})
    if S.get('check'):
        Qc, _ = project(p, np.array([e[:3] for e in S['check']], float), W, H)
        out['check'] = {(e[3] if len(e) > 3 else str(i)): [round(float(Qc[i, 0]), 1), round(float(Qc[i, 1]), 1)]
                        for i, e in enumerate(S['check'])}
    print(json.dumps(out, indent=1))
    json.dump(out, open(spec_path.replace('.json', '_fit.json'), 'w'), indent=1)
    if '--overlay' in sys.argv:
        from PIL import Image, ImageDraw
        i = sys.argv.index('--overlay')
        im = Image.open(sys.argv[i + 1]).convert('RGB').resize((W, H))
        dr = ImageDraw.Draw(im)
        extra = S.get('check', [])
        if extra:
            Q, _ = project(p, np.array([e[:3] for e in extra], float), W, H)
            for (u, v), e in zip(Q, extra):
                dr.ellipse((u - 6, v - 6, u + 6, v + 6), outline=(0, 255, 255), width=3)
                dr.text((u + 8, v - 8), e[3] if len(e) > 3 else '', fill=(0, 255, 255))
        for (u, v), (pu, pv), lab in zip(UV, q, labels):
            dr.ellipse((u - 7, v - 7, u + 7, v + 7), outline=(255, 0, 0), width=3)
            dr.line((u, v, pu, pv), fill=(255, 255, 0), width=2)
            dr.ellipse((pu - 4, pv - 4, pu + 4, pv + 4), fill=(0, 255, 0))
            dr.text((u + 9, v + 4), lab, fill=(255, 255, 255))
        im.save(sys.argv[i + 2], quality=88)


if __name__ == '__main__':
    main()
