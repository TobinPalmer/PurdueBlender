import json, sys
import numpy as np
sys.path.insert(0, r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools')
import cam_fit as CF
V = json.load(open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\camera_fit\points.json'))['views']['m_ptf01']
pts = V['points']; W, H = V['size']
P = np.array([CF.UV(u, v, z) for _, u, v, z, _, _ in pts]); obs = np.array([[a[4], a[5]] for a in pts], float)
TW = [('towSW', -0.936, 28.8, 15.0, 516, 146), ('flySW', 59.5, 24.38, 24.5, 858, 62)]
for sx0 in (-1.0, -0.6, -0.3, 0.0, 0.3, 0.6, 1.0):
    init = list(V['init']); init[7] = sx0
    p, r = CF.fit(init, ['pitch', 'roll', 'sx'], P, obs, W, H)
    rms = float(np.sqrt(np.mean(np.sum(r.reshape(-1, 2) ** 2, axis=1))))
    q = CF.project(p, np.array([CF.UV(u, v, z) for _, u, v, z, _, _ in TW]), W, H)
    print('sx %+.1f rms %.2f lens %6.1f cam (%6.1f, %6.1f) hdg %6.2f' % (sx0, rms, p[6], p[0], p[1], p[3]),
          ' '.join('%s(%.0f,%.0f vs %d,%d)' % (TW[i][0], q[i][0], q[i][1], TW[i][4], TW[i][5]) for i in range(2)))
