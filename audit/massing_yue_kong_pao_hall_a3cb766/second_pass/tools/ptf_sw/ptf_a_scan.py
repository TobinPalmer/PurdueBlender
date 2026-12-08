import sys, numpy as np
sys.path.insert(0, r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools\ptf_sw')
import ptf_aspect_fit3 as A3
F = {'x': 0, 'y': 1, 'z': 2, 'hdg': 3, 'pitch': 4, 'roll': 5, 'lens': 6, 'sx': 7, 'sy': 8, 'a': 9}
free = [F[k] for k in ['x', 'y', 'z', 'hdg', 'lens', 'sy', 'sx']]
for a in (0.70, 0.737, 0.76, 0.78, 0.80, 0.822, 0.85):
    q0 = np.array([-18.4, -573.7, 1.6, 54.75, 0.0, 0.0, 39.3, 0.0, 0.154, a])
    q = A3.lm(q0, free, True, True)
    r = A3.resid(q[free], np.array(free), q, True, True)
    A3.report('a fixed %.3f cost %.0f' % (a, r @ r), q)
