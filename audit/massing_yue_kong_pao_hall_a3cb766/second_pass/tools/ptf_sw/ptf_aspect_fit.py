"""ptf_aspect_fit.py: joint fit of the m_ptf01 camera to SW-wall points + off-plane points, with an optional
pixel-aspect factor a (x' = cx + a (x - cx)). Tests whether one pinhole camera fits the wall and the west face."""
import json, sys
import numpy as np
sys.path.insert(0, r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools')
import cam_fit as CF
V = json.load(open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\camera_fit\points.json'))['views']['m_ptf01']
W, H = V['size']
wall = [(u, v, z, px, py) for _, u, v, z, px, py in V['points']]
off = [('towNW_top', -0.936, 39.25, 15.0, 340, 210), ('towSW_top', -0.936, 28.8, 15.0, 516, 148),
       ('MAIN_NW_top', -0.932, 50.95, 16.3, 195, 228), ('NW_SW_top', -0.93, 50.75, 12.45, 195, 345),
       ('NW_NW_top', -0.93, 61.37, 12.45, 90, 370)]
def proj(q, pts):
    p9, a = q[:9], q[9]
    P = np.array([CF.UV(u, v, z) for u, v, z in pts])
    xy = CF.project(p9, P, W, H)
    cx = W / 2.0 - p9[7] * W
    xy[:, 0] = cx + a * (xy[:, 0] - cx)
    return xy
def resid(q, free_idx, q0, sets):
    qq = q0.copy(); qq[free_idx] = q
    r = []
    for pts, obs, w in sets:
        r.append(((proj(qq, pts) - obs) * w).ravel())
    return np.concatenate(r)
def lm(q0, free, sets, it=300):
    idx = np.array(free); q = q0[idx].copy(); lam = 1e-3
    r = resid(q, idx, q0, sets); cost = r @ r
    for _ in range(it):
        J = np.zeros((len(r), len(q)))
        for j in range(len(q)):
            h = 1e-5 * max(1.0, abs(q[j])); dq = q.copy(); dq[j] += h
            J[:, j] = (resid(dq, idx, q0, sets) - r) / h
        A = J.T @ J; g = J.T @ r
        while True:
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            r2 = resid(q + step, idx, q0, sets); c2 = r2 @ r2
            if c2 < cost: q, r, cost, lam = q + step, r2, c2, lam * 0.3; break
            lam *= 10
            if lam > 1e9: break
        if lam > 1e9 or np.linalg.norm(step) < 1e-9: break
    out = q0.copy(); out[idx] = q
    return out
q0 = np.array(list(V.get('fit', V['init'])[:9]) + [1.0]) if 'fit' in V else np.array(list(V['init']) + [1.0])
q0 = np.array([-20.995, -612.512, 1.604, 32.390, 0.0, 0.0, 66.273, 0.0, 0.154, 1.0])
WP = [(u, v, z) for u, v, z, _, _ in wall]; WO = np.array([[px, py] for *_, px, py in wall], float)
OP = [(u, v, z) for _, u, v, z, _, _ in off]; OO = np.array([[px, py] for *_, px, py in off], float)
def report(tag, q):
    rw = proj(q, WP) - WO; ro = proj(q, OP) - OO
    print('%-28s wall rms %.2f | off: %s | lens %.1f a %.3f sx %.3f sy %.3f cam (%.2f, %.2f, %.2f) hdg %.2f' % (
        tag, np.sqrt(np.mean(np.sum(rw**2, 1))), ' '.join('%+.0f,%+.0f' % tuple(e) for e in ro),
        q[6], q[9], q[7], q[8], q[0], q[1], q[2], q[3]))
report('current (wall only)', q0)
F = {'x':0,'y':1,'z':2,'hdg':3,'pitch':4,'roll':5,'lens':6,'sx':7,'sy':8,'a':9}
for tag, free in [('joint, a=1, sx=0', ['x','y','z','hdg','lens','sy']),
                  ('joint, a=1, sx free', ['x','y','z','hdg','lens','sy','sx']),
                  ('joint, a free, sx=0', ['x','y','z','hdg','lens','sy','a']),
                  ('joint, a free, sx free', ['x','y','z','hdg','lens','sy','sx','a']),
                  ('joint, a,sx,pitch,roll', ['x','y','z','hdg','lens','sy','sx','a','pitch','roll'])]:
    q = lm(q0, [F[k] for k in free], [(WP, WO, 1.0), (OP, OO, 1.0)])
    report(tag, q)
