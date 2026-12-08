import sys, numpy as np
exec(open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766\scratch\ptf_aspect_fit.py').read().split("report('current")[0])
off2 = off + [('boxA_SW_top', 16.25, 24.38, 21.4, 858, 60), ('MAIN_SW_top', 3.35, 24.4, 16.3, 700, 114)]
OP2 = [(u, v, z) for _, u, v, z, _, _ in off2]; OO2 = np.array([[px, py] for *_, px, py in off2], float)
for tag, free in [('a=1 +boxA', [0,1,2,3,6,8]), ('a free +boxA', [0,1,2,3,6,8,9]), ('a,sx,pitch,roll +boxA', [0,1,2,3,6,8,9,7,4,5])]:
    q = lm(q0, free, [(WP, WO, 1.0), (OP2, OO2, 1.0)])
    rw = proj(q, WP) - WO; ro = proj(q, OP2) - OO2
    print('%-24s wall rms %.2f off: %s | lens %.1f a %.3f sx %.3f pitch %.2f roll %.2f hdg %.2f cam (%.1f, %.1f, %.2f)' % (
        tag, np.sqrt(np.mean(np.sum(rw**2, 1))), ' '.join('%+.0f,%+.0f' % tuple(e) for e in ro), q[6], q[9], q[7], q[4], q[5], q[3], q[0], q[1], q[2]))
