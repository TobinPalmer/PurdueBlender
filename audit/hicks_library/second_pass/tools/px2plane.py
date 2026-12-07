# Inverse of the CAM08 radial_zb fit: photo pixel (hi-res 1920 px) -> point on a box-frame plane.
# python px2plane.py x|y VALUE u,v [u,v ...]
import sys, math
import numpy as np
W0, H0 = 1920, 1278
f = 253.47 * W0 / 616.0; K1 = 0.21917233392660534; cx, cy = W0 / 2.0, H0 / 2.0
C = np.array((16.7506, 9.797, 0.7765)); ea, eb, eg = 1.6928096676614828, -0.0012843262622767686, 2.3479911006190566
def rot(ax, t):
    c, s = math.cos(t), math.sin(t)
    return {'x': np.array(((1, 0, 0), (0, c, -s), (0, s, c))), 'y': np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))),
            'z': np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))}[ax]
R = rot('z', eg) @ rot('y', eb) @ rot('x', ea)
ax, val = sys.argv[1], float(sys.argv[2]); ai = {'x': 0, 'y': 1, 'z': 2}[ax]
for tok in sys.argv[3:]:
    u, v = (float(t) for t in tok.split(','))
    xo, yo = (u + 0.5 - cx) / f, (cy - v - 0.5) / f; ro = math.hypot(xo, yo); ri = ro
    for _ in range(10):
        ri -= (ri + K1 * ri ** 3 - ro) / (1 + 3 * K1 * ri ** 2)
    s = ri / ro if ro > 1e-9 else 1.0
    d = R @ np.array((xo * s, yo * s, -1.0)); t = (val - C[ai]) / d[ai]; P = C + t * d
    print('%s -> (%.3f, %.3f, %.3f)' % (tok, P[0], P[1], P[2]))
