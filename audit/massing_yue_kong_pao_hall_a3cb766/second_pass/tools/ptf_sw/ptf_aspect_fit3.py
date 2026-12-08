"""ptf_aspect_fit3.py: PTF p01 camera with a horizontal pixel-aspect factor a (x_photo = cx + a (x_model - cx)),
fitted to the SW-wall points, the west-face points (GIS plane u = -0.93) and the two vanishing points measured
on box A's siding (ptf_vp.py: u-lines 1690, v-lines -900 at y 662). Box A's corner and the main band's SW corner
are held out as checks. Prints a table of fits for a few point sets."""
import json, sys
import numpy as np
sys.path.insert(0, r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools')
import cam_fit as CF
V = json.load(open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\camera_fit\points.json'))['views']['m_ptf01']
W, H = V['size']
WALL = [(u, v, z, px, py) for _, u, v, z, px, py in V['points']]
WEST = [('towNW_top', -0.936, 39.25, 15.0, 340, 210), ('towSW_top', -0.936, 28.8, 15.0, 517, 147),
        ('MAIN_NW_top', -0.932, 50.95, 16.3, 195, 228), ('NW_SW_top', -0.93, 50.75, 12.45, 195, 345),
        ('NW_NW_top', -0.93, 61.37, 12.45, 90, 370)]
CHECK = [('boxA_SW_top', 16.25, 24.38, 21.4, 858, 62), ('MAIN_SW_top', 3.35, 24.4, 16.3, 693, 118)]
VPS = [('vp_u', 90.0, 1690.0, 0.18), ('vp_v', 0.0, -900.0, 0.09)]   # (name, heading in uv, observed x, px weight)
ROT = 1.968                                                          # world heading = uv heading + ROT


def proj(q, pts):
    p9, a = q[:9], q[9]
    P = np.array([CF.UV(u, v, z) for u, v, z in pts])
    xy = CF.project(p9, P, W, H)
    cx = W / 2.0 - p9[7] * W
    xy[:, 0] = cx + a * (xy[:, 0] - cx)
    return xy


def vp_x(q, hdg_uv):
    """Image x of the vanishing point of a horizontal direction (uv heading), via a point 1e6 m away."""
    h = np.radians(hdg_uv + ROT)
    cam = np.array(q[:3])
    far = cam + 1e6 * np.array([np.sin(h), np.cos(h), 0.0])
    p9, a = q[:9], q[9]
    xy = CF.project(p9, far[None, :], W, H)
    cx = W / 2.0 - p9[7] * W
    return cx + a * (xy[0, 0] - cx)


def resid(qf, idx, q0, use_west, use_vp):
    q = q0.copy(); q[idx] = qf
    r = [(proj(q, [w[:3] for w in WALL]) - np.array([w[3:] for w in WALL], float)).ravel()]
    if use_west:
        r.append((proj(q, [w[1:4] for w in WEST]) - np.array([w[4:] for w in WEST], float)).ravel())
    if use_vp:
        r.append(np.array([(vp_x(q, h) - x) * wt for _, h, x, wt in VPS]))
    return np.concatenate(r)


def lm(q0, free, use_west, use_vp, it=400):
    idx = np.array(free); q = q0[idx].copy(); lam = 1e-3
    r = resid(q, idx, q0, use_west, use_vp); cost = r @ r
    for _ in range(it):
        J = np.zeros((len(r), len(q)))
        for j in range(len(q)):
            h = 1e-5 * max(1.0, abs(q[j])); dq = q.copy(); dq[j] += h
            J[:, j] = (resid(dq, idx, q0, use_west, use_vp) - r) / h
        A = J.T @ J; g = J.T @ r; step = None
        while True:
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            r2 = resid(q + step, idx, q0, use_west, use_vp); c2 = r2 @ r2
            if c2 < cost:
                q, r, cost, lam = q + step, r2, c2, lam * 0.3; break
            lam *= 10
            if lam > 1e9: break
        if lam > 1e9 or np.linalg.norm(step) < 1e-10: break
    out = q0.copy(); out[idx] = q
    return out


def report(tag, q):
    rw = proj(q, [w[:3] for w in WALL]) - np.array([w[3:] for w in WALL], float)
    ro = proj(q, [w[1:4] for w in WEST]) - np.array([w[4:] for w in WEST], float)
    rc = proj(q, [w[1:4] for w in CHECK]) - np.array([w[4:] for w in CHECK], float)
    vps = ' '.join('%s %.0f' % (n, vp_x(q, h)) for n, h, _, _ in VPS)
    print('%-26s a %.3f | wall rms %.2f | west %s | checks %s | %s' % (
        tag, q[9], np.sqrt(np.mean(np.sum(rw ** 2, 1))), ' '.join('%+.0f,%+.0f' % tuple(e) for e in ro),
        ' '.join('%+.0f,%+.0f' % tuple(e) for e in rc), vps))
    print('%-26s cam (%.2f, %.2f, %.2f) hdg %.2f lens %.2f sx %.4f sy %.4f' % ('', q[0], q[1], q[2], q[3], q[6], q[7], q[8]))


if __name__ == '__main__':
    F = {'x': 0, 'y': 1, 'z': 2, 'hdg': 3, 'pitch': 4, 'roll': 5, 'lens': 6, 'sx': 7, 'sy': 8, 'a': 9}
    q0 = np.array([-18.4, -573.7, 1.6, 54.75, 0.0, 0.0, 39.3, 0.0, 0.154, 0.715])
    base = ['x', 'y', 'z', 'hdg', 'lens', 'sy']
    runs = [('wall+VP, a free, sx free', base + ['a', 'sx'], False, True),
            ('wall+west, a free, sx=0', base + ['a'], True, False),
            ('wall+west+VP, a, sx free', base + ['a', 'sx'], True, True),
            ('wall+west+VP, a=1, sx free', base + ['sx'], True, True)]
    for tag, free, uw, uv in runs:
        qs = q0.copy()
        if 'a=1' in tag:
            qs[9] = 1.0; qs[6] = 66.27; qs[0], qs[1], qs[3] = -20.99, -612.5, 32.39
        q = lm(qs, [F[k] for k in free], uw, uv)
        report(tag, q)
        if len(sys.argv) > 1 and sys.argv[1] == tag.split(',')[0]:
            print('PARAMS', json.dumps([round(float(t), 5) for t in q]))
