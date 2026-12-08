"""Photo-match helper for MTHW (numpy + PIL only, no Blender).

  python match_tool.py grid <photo> <out.jpg> [width]        photo resized to <width> px with a labelled 50 px grid
  python match_tool.py fit <spec.json>                        fit a Blender-style camera (no roll) to point picks,
                                                              write an overlay jpg and print a views_match entry
spec.json: {"photo": abs path, "width": analysis width px (picks are in these px), "out": overlay jpg,
            "init": [X, Y, Z, heading_deg, pitch_deg, lens_mm], "fix": ["Z"...] (optional),
            "points": [["S:u:z:d", px, py], ...]}
Point names: "<F>:u:z:d" = brick face F (S, E, N, W in DRIP edge order S=SW->SE, E=SE->NE, N=NE->NW, W=NW->SW),
u metres from the face's start corner, z above grade, d metres outward from the brick face.
"XYZ:x:y:z" = raw world point.  Camera = sp_render.cam_at (to_track_quat('-Z','Y'), sensor 36 mm, fit AUTO).
"""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

BRICK = [(-239.045, -331.656), (-215.338, -331.379), (-215.411, -275.098), (-239.349, -275.274)]
DRIP = [(-240.089, -332.718), (-214.287, -332.417), (-214.362, -274.041), (-240.405, -274.232)]
FACE = {'S': 0, 'E': 1, 'N': 2, 'W': 3}
Z = dict(wt=1.40, f1=(1.40, 3.79), belt=(5.13, 5.73), f2=(5.73, 8.40), band3=(10.08, 10.31), f3=(10.31, 12.81),
         bed=(13.42, 13.66), eave=14.31, deck=17.91)
S_C = 11.854
S_BAYS = [S_C - 7.98, S_C - 3.99, S_C, S_C + 3.99, S_C + 7.98]
S_POR = (S_C - 4.31, S_C + 4.31)
E_S = [3.32 + 3.35 * k for k in range(6)]
E_P = 25.16
E_N = [30.25 + 3.35 * k for k in range(8)]


def face_frame(F):
    k = FACE[F]
    a, b = np.array(BRICK[k]), np.array(BRICK[(k + 1) % 4])
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([t[1], -t[0]])                     # outward for the ccw ring
    return a, t, n


def P(name):
    p = name.split(':')
    if p[0] == 'XYZ':
        return np.array([float(p[1]), float(p[2]), float(p[3])])
    a, t, n = face_frame(p[0])
    u, z, d = float(p[1]), float(p[2]), float(p[3]) if len(p) > 3 else 0.0
    xy = a + t * u + n * d
    return np.array([xy[0], xy[1], z])


def cam_basis(heading, pitch):
    h, p = math.radians(heading), math.radians(pitch)
    fwd = np.array([math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p)])
    right = np.array([math.cos(h), -math.sin(h), 0.0])
    up = np.cross(right, fwd)
    return fwd, right, up


def project(X, cam, W, H):
    x, y, z, hd, pt, lens = cam
    fwd, right, up = cam_basis(hd, pt)
    f = lens / 36.0 * max(W, H)
    d = np.atleast_2d(X) - np.array([x, y, z])
    zc = d @ fwd
    u = W / 2 + f * (d @ right) / zc
    v = H / 2 - f * (d @ up) / zc
    return np.stack([u, v], 1), zc


def wire():
    L = []
    for ring, zs in ((BRICK, (0.0, Z['wt'], Z['belt'][0], Z['belt'][1], Z['band3'][0], Z['bed'][0], 14.17)),
                     (DRIP, (Z['eave'],))):
        for z in zs:
            for k in range(4):
                a, b = ring[k], ring[(k + 1) % 4]
                L.append(((a[0], a[1], z), (b[0], b[1], z), 'y'))
    for k in range(4):
        a = BRICK[k]
        L.append(((a[0], a[1], 0.0), (a[0], a[1], 14.17), 'y'))
    c = np.mean(np.array(DRIP), 0)
    deck = [tuple(c + (np.array(p) - c) * 0.0) for p in DRIP]
    # hip roof: deck = drip inset by 6.55 (rectangular approx)
    xs = sorted([p[0] for p in DRIP]); ys = sorted([p[1] for p in DRIP])
    x0, x1, y0, y1 = (xs[0] + xs[1]) / 2 + 6.55, (xs[2] + xs[3]) / 2 - 6.55, (ys[0] + ys[1]) / 2 + 6.55, (ys[2] + ys[3]) / 2 - 6.55
    deck = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        a, b = deck[k], deck[(k + 1) % 4]
        L.append(((a[0], a[1], Z['deck']), (b[0], b[1], Z['deck']), 'c'))
        L.append(((DRIP[k][0], DRIP[k][1], Z['eave']), (deck[k][0], deck[k][1], Z['deck']), 'c'))

    def rect(F, u0, u1, z0, z1, d=0.0, col='r'):
        q = [P('%s:%f:%f:%f' % (F, u, z, d)) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
        for i in range(4):
            L.append((tuple(q[i]), tuple(q[(i + 1) % 4]), col))
    for b in S_BAYS:
        for k in ('f2', 'f3'):
            rect('S', b - 0.945, b + 0.945, Z[k][0], Z[k][1])
    for b in (S_BAYS[0], S_BAYS[4]):
        rect('S', b - 0.945, b + 0.945, Z['f1'][0], Z['f1'][1])
    rect('S', S_POR[0], S_POR[1], 0.0, 5.73, 2.15, 'm')
    rect('S', S_POR[0], S_POR[1], 3.62, 4.08, 2.15, 'm')
    for b in E_S + E_N:
        for k in ('f2', 'f3'):
            rect('E', b - 0.84, b + 0.84, Z[k][0], Z[k][1])
    rect('E', E_P - 1.5, E_P + 1.5, 0.0, 5.73, 0.3, 'm')
    return L


COLS = {'y': (255, 230, 0), 'r': (255, 40, 40), 'm': (255, 0, 255), 'c': (0, 230, 255)}


def grid(src, out, width=1200):
    im = Image.open(src).convert('RGB')
    s = width / im.width
    im = im.resize((width, round(im.height * s)))
    d = ImageDraw.Draw(im)
    for x in range(0, im.width, 50):
        d.line([(x, 0), (x, im.height)], fill=(0, 255, 255) if x % 100 == 0 else (0, 120, 160), width=1)
        if x % 100 == 0:
            d.text((x + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(0, im.height, 50):
        d.line([(0, y), (im.width, y)], fill=(0, 255, 255) if y % 100 == 0 else (0, 120, 160), width=1)
        if y % 100 == 0:
            d.text((2, y + 2), str(y), fill=(255, 255, 0))
    im.save(out, quality=88)
    print('grid', out, im.size, 'scale', s)


def fit(spec_path):
    sp = json.load(open(spec_path, encoding='utf-8'))
    im = Image.open(sp['photo']).convert('RGB')
    W = int(sp['width']); H = round(im.height * W / im.width)
    im = im.resize((W, H))
    names = [p[0] for p in sp['points']]
    X = np.array([P(n) for n in names])
    obs = np.array([[p[1], p[2]] for p in sp['points']], float)
    keys = ['X', 'Y', 'Z', 'heading', 'pitch', 'lens']
    fix = set(sp.get('fix', []))
    free = [i for i, k in enumerate(keys) if k not in fix]
    cam = np.array(sp['init'], float)

    def res(c):
        uv, zc = project(X, c, W, H)
        return (uv - obs).ravel()
    for it in range(200):
        r = res(cam)
        J = np.zeros((len(r), len(free)))
        for j, i in enumerate(free):
            dc = np.zeros(6); dc[i] = 1e-4 * max(1.0, abs(cam[i])) if i < 3 else 1e-4
            J[:, j] = (res(cam + dc) - r) / dc[i]
        lam = 1e-3 * np.trace(J.T @ J) / len(free)
        step = np.linalg.solve(J.T @ J + lam * np.eye(len(free)), -J.T @ r)
        cam[free] += step
        if np.linalg.norm(step) < 1e-7:
            break
    r = res(cam).reshape(-1, 2)
    print('fit', dict(zip(keys, np.round(cam, 3))), 'rms %.1f px' % float(np.sqrt(np.mean(np.sum(r ** 2, 1)))))
    for n, e in zip(names, r):
        print('  %-26s err (%.1f, %.1f)' % (n, e[0], e[1]))
    d = ImageDraw.Draw(im)
    for a, b, col in wire():
        uv, zc = project(np.array([a, b]), cam, W, H)
        if (zc > 0.5).all():
            d.line([tuple(uv[0]), tuple(uv[1])], fill=COLS[col], width=1)
    uvp, _ = project(X, cam, W, H)
    for (u, v), (ou, ov) in zip(uvp, obs):
        d.ellipse([ou - 4, ov - 4, ou + 4, ov + 4], outline=(0, 255, 0), width=2)
        d.line([(ou, ov), (u, v)], fill=(0, 255, 0), width=2)
    im.save(sp['out'], quality=88)
    fwd, _, _ = cam_basis(cam[3], cam[4])
    loc = cam[:3]; tgt = loc + fwd * 20.0
    rw = min(1100, W) if W >= H else round(1100 * W / H)
    rh = round(rw * H / W)
    print(json.dumps({'loc': [round(float(v), 3) for v in loc], 'target': [round(float(v), 3) for v in tgt],
                      'lens': round(float(cam[5]), 2), 'res': [rw, rh]}))


if __name__ == '__main__':
    if sys.argv[1] == 'grid':
        grid(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1200)
    else:
        fit(sys.argv[2])
