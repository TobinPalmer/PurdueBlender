import sys
import numpy as np
sys.path.insert(0, r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools')
import cam_fit as CF
p = np.array([-20.995, -612.512, 1.604, 32.390, 0.0, 0.0, 66.273, 0.0, 0.154])
Q = [('MAIN_NW_top', -0.932, 50.95, 16.3), ('MAIN_W_at_tower_top', -0.935, 39.25, 16.3), ('NW_SW_top', -0.93, 50.75, 12.45),
     ('NW_NW_top', -0.93, 61.37, 12.45), ('towNW_top', -0.936, 39.25, 15.0), ('towSW_top', -0.936, 28.8, 15.0),
     ('towSE_top', 4.166, 28.8, 15.0), ('boxA_SW_top', 16.25, 24.38, 21.4), ('boxA_NW_top', 16.25, 41.0, 21.4),
     ('boxA_SW_at12.55', 16.25, 24.38, 12.55), ('fly_SW_top', 59.5, 24.38, 24.5), ('MAIN_SWnotch_top', 4.166, 27.5, 16.3),
     ('MAIN_S_top_u10', 10.0, 24.4, 16.3), ('MAIN_S_top_u16', 16.25, 24.4, 16.3)]
q = CF.project(p, np.array([CF.UV(u, v, z) for _, u, v, z in Q]), 1600, 833)
for (n, u, v, z), (a, b) in zip(Q, q):
    print('%-20s (%7.2f %6.2f %5.2f) -> (%.0f, %.0f)' % (n, u, v, z, a, b))
