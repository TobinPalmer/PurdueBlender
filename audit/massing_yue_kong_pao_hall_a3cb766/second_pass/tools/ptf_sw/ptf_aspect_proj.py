import sys, numpy as np
sys.argv = ['x']
exec(open(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766\scratch\ptf_aspect_fit.py').read().split("report('current")[0])
qa = lm(q0, [F[k] for k in ['x','y','z','hdg','lens','sy','a']] if 'F' in dir() else [0,1,2,3,6,8,9], [(WP, WO, 1.0), (OP, OO, 1.0)])
Q = [('towSE_top', 4.166, 28.8, 15.0), ('MAIN_SW_top', 3.35, 24.4, 16.3), ('MAIN_notch_top', 4.166, 27.5, 16.3),
     ('MAIN_S_top_u10', 10.0, 24.4, 16.3), ('MAIN_S_top_u16', 16.25, 24.4, 16.3),
     ('boxA_SW_top', 16.25, 24.38, 21.4), ('boxA_W_v30', 16.25, 30.0, 21.4), ('boxA_NW_top', 16.25, 41.0, 21.4),
     ('boxA_SE_top', 59.7, 24.38, 21.4), ('boxA_S_u30', 30.0, 24.38, 21.4), ('fly_SW_top', 59.5, 24.38, 24.5),
     ('SWwall_top_brickend', 2.784, 27.618, 12.55), ('SW_corner_top', 7.062, 3.3, 12.55), ('SW_corner_base', 7.062, 3.3, 0.0)]
xy = proj(qa, [(u, v, z) for _, u, v, z in Q])
for (n, u, v, z), (a, b) in zip(Q, xy):
    print('%-20s (%6.2f %6.2f %5.2f) -> (%.0f, %.0f)' % (n, u, v, z, a, b))
print('params', ' '.join('%.4f' % t for t in qa))
